"""
pipeline/steps/send_gcode_step.py - GRBL transmission via pygrbl_streamer

Uses the ``pygrbl_streamer`` library (GrblStreamer) for
communication with GRBL firmware.

Advantages over manual pyserial implementation:
  - Intelligent buffer management (127-byte GRBL limit)
  - Progress callbacks
  - Disconnect detection

Installation:
  pip install git+https://github.com/offerrall/PyGrbl_Streamer.git

Data transport via ImageContext
--------------------------------
Reads   ctx.intermediates["gcode_lines"] - List of GCode lines
Writes  nothing - pure side effect (serial port / dry-run log)
"""

from __future__ import annotations

import logging
import re
import tempfile
import time
from pathlib import Path

from pipeline.core.base import ImageContext, PipelineStep
# filter_gcode logically lives in gcode_gen_step; re-exported for backward compatibility
from pipeline.steps.gcode_gen_step import filter_gcode as _filter_gcode  # noqa: F401

logger = logging.getLogger(__name__)

_START_Y_TOLERANCE_MM = 0.5
# $130 and $131 of the plotter. The board can have other values, but this file is their reference.
_SETTINGS_FILE = Path(__file__).parents[2] / "firmware" / "grbl_settings.txt"
# G-codes that do not change what X and Y mean (absolute, mm, straight lines)
_CHECKABLE_G = {0, 1, 4, 17, 21, 40, 49, 54, 80, 90, 94}
_SETTLE_S = 0.2  # time for GRBL to act on the last command before the port closes

_INSTALL_HINT = (
    "pygrbl_streamer is not installed.\n"
    "Install it with:\n"
    "  pip install git+https://github.com/offerrall/PyGrbl_Streamer.git"
)


class SendGcodeStep(PipelineStep):
    """
    GRBL transmission step via pygrbl_streamer - GCode lines → serial port.

    Pure side effect: writes nothing back to ctx.

    How it works:
      - GCode lines are written to a temporary file
      - pygrbl_streamer opens the port, initializes GRBL, and sends
        the file with intelligent buffer management (127-byte limit)
      - Progress is output via logger

    Success / failure
    -----------------
    ``pygrbl_streamer`` never raises on a GRBL ``error:``/``ALARM:``. After
    an alarm it sends ``$X`` and goes on, after a disconnect it waits forever.
    This step stops streaming at once on an alarm, a disconnect or a cancel
    (``ctx.metadata["cancel_event"]``, set by the GUI). It **raises
    ``RuntimeError``** then, and also if GRBL reported an error or is not back
    in ``Idle`` afterwards. The runner aborts and the failure propagates to
    the CLI / GUI like any other step error.

    A drawing that leaves the travel of the plotter is refused before the port
    is opened, also with ``dry_run``.

    Solenoid
    --------
    The coil of the pen lift must not stay energized. Whatever happens, the
    step switches it off before it closes the port: ``M5`` after a complete
    plot, a GRBL soft reset otherwise. Without a connection the
    step can only log a warning.

    config keys                 Default                   Corresponds to CLI flag
    ---------------------------------------------------------------------------
    port                        "/dev/tty.usbmodem1101"   --port
    baud                        115200                     --baud
    dry_run                     False                      --dry-run
    completion_timeout          300                        (internal, seconds)
    """

    name = "Send G-code to plotter"

    def requires(self) -> list[str]:
        return ["intermediates.gcode_lines"]

    def process(self, ctx: ImageContext) -> ImageContext:
        c = self.config
        port: str = str(c.get("port", "/dev/tty.usbmodem1101"))
        baud: int = int(c.get("baud", 115200))
        dry_run: bool = bool(c.get("dry_run", False))
        completion_timeout: int = int(c.get("completion_timeout", 300))
        logger.info("SendGCodeStep — port=%s, baud=%d, dry_run=%s", port, baud, dry_run)

        gcode_lines: list[str] = ctx.intermediates["gcode_lines"]
        logger.info("GCode lines to send: %d", len(gcode_lines))
        _check_size(gcode_lines)

        if dry_run:
            logger.info("[DRY-RUN] No port opened. Following lines would be sent:")
            for line in gcode_lines:
                logger.info("  > %s", line)
            return ctx

        try:
            from pygrbl_streamer import GrblStreamer  # type: ignore[import]
        except ImportError as exc:
            raise ImportError(_INSTALL_HINT) from exc

        # Write GCode to temporary file - GrblStreamer expects a file path
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".gcode", delete=False, encoding="ascii"
        ) as tmp:
            tmp_path = Path(tmp.name)
            tmp.write("\n".join(gcode_lines))

        logger.info("Opening serial port %s @ %d baud …", port, baud)

        cancel_event = ctx.metadata.get("cancel_event")
        alarms: list[str] = []
        errors: list[str] = []
        disconnects: list[str] = []

        class _LoggingStreamer(GrblStreamer):
            """GrblStreamer subclass: log callbacks, record problems, stop on alarm."""

            streaming = False
            alarmed = False

            def _stop_reason(self) -> str | None:
                if self.alarmed or alarms:
                    return "GRBL alarm"
                if disconnects or not getattr(self, "running", True):
                    return "connection to the device lost"
                if cancel_event is not None and cancel_event.is_set():
                    return "cancelled by user"
                return None

            def _check_stop(self) -> None:
                reason = self._stop_reason() if self.streaming else None
                if reason:
                    raise _StreamStopped(reason)

            def write_line(self, text: str) -> None:
                # The library unlocks GRBL from its read thread after an alarm
                # and would go on with the file. Keep GRBL locked instead.
                if self.streaming and text.strip() == "$X":
                    self.alarmed = True
                    return
                self._check_stop()
                super().write_line(text)

            def read_line_blocking(self) -> str | None:
                self._check_stop()
                line = super().read_line_blocking()
                self._check_stop()
                return line

            def progress_callback(self, percent: int, command: str) -> None:
                logger.info("[GRBL] Progress: %d%%  — %s", percent, command)

            def alarm_callback(self, line: str) -> None:
                alarms.append(line)
                logger.error("[GRBL] ALARM, streaming stops: %s", line)

            def error_callback(self, line: str) -> None:
                if "DEVICE_DISCONNECTED" in line:
                    disconnects.append(line)
                    logger.error("[GRBL] Connection to device lost: %s", line)
                else:
                    errors.append(line)
                    logger.error("[GRBL] Error: %s", line)

        streamer = _LoggingStreamer(port=port, baudrate=baud)
        completed = False
        try:
            streamer.open()
            logger.info("Connection opened - sending %d GCode lines …", len(gcode_lines))
            _check_start_y(streamer)
            t0 = time.monotonic()
            problems: list[str] = []
            streamer.streaming = True
            try:
                streamer.send_file(str(tmp_path), completion_timeout=completion_timeout)
            except _StreamStopped as exc:
                problems.append(f"stopped: {exc}")
            finally:
                streamer.streaming = False
            elapsed = time.monotonic() - t0

            if alarms:
                problems.append(f"{len(alarms)} GRBL alarm(s), last: {alarms[-1]!r}")
            if errors:
                problems.append(f"{len(errors)} GRBL error(s), last: {errors[-1]!r}")
            if disconnects:
                problems.append("device disconnected during streaming")
            if not problems and not _grbl_reached_idle(streamer):
                problems.append(
                    f"GRBL did not report Idle after streaming "
                    f"(completion_timeout={completion_timeout}s) — the plot may be incomplete"
                )

            if problems:
                raise RuntimeError("send_gcode failed: " + "; ".join(problems))

            completed = True
            logger.info("GCode sent successfully (%d lines, %.0fs).",
                        len(gcode_lines), elapsed)
        finally:
            try:
                _solenoid_off(streamer, reset=not completed)
            finally:
                streamer.close()
                tmp_path.unlink(missing_ok=True)

        return ctx


class _StreamStopped(Exception):
    """Streaming was stopped on purpose (alarm, disconnect, cancel)."""


def _solenoid_off(streamer: "object", *, reset: bool) -> None:
    """Switch the pen-lift solenoid off. Never raises.

    ``reset`` sends a GRBL soft reset (0x18). It works in every state, also
    in an alarm or with moves left in the buffer, and stops the motors too.
    Otherwise ``M5`` is enough. ``close()`` of the library throws away unsent
    bytes, so wait until they have left the computer.
    """
    try:
        streamer.write(b"\x18" if reset else b"M5\n")  # type: ignore[attr-defined]
        port = getattr(streamer, "serial", None)
        if port is None:
            raise ConnectionError("serial port is not open")
        port.flush()
        time.sleep(_SETTLE_S)
        logger.info("Solenoid switched off (%s).", "soft reset" if reset else "M5")
    except Exception as exc:  # noqa: BLE001
        logger.error(
            "Could NOT switch the solenoid off (%s). Check the plotter: if the pen "
            "is still lifted, switch the 12 V supply off, the coil overheats.", exc
        )


def _travel() -> tuple[float, float] | None:
    """Return the travel in X and Y (``$130``, ``$131``) of grbl_settings.txt, None without the file."""
    try:
        text = _SETTINGS_FILE.read_text(encoding="utf-8")
    except OSError:
        return None
    found = dict(re.findall(r"^\$(130|131)=([\d.]+)", text, re.M))
    return (float(found["130"]), float(found["131"])) if len(found) == 2 else None


def _check_size(gcode_lines: list[str]) -> None:
    """Raise ``RuntimeError`` if a move leaves the travel of the plotter.

    GRBL itself only checks this with soft limits on (``$20=1``), and Y has no
    endstop: the sheet would leave the rollers.
    """
    travel = _travel()
    if travel is None:
        logger.warning("%s not found or incomplete, the drawing size is not checked.", _SETTINGS_FILE)
        return
    used: dict[str, list[float]] = {"X": [], "Y": []}
    for line in _filter_gcode(gcode_lines):
        code = re.sub(r"\(.*?\)", "", line).upper()
        if code.startswith("$"):
            continue
        for letter, number in re.findall(r"([A-Z])\s*([-+]?(?:\d+\.?\d*|\.\d+))", code):
            if letter in used:
                used[letter].append(float(number))
            elif letter == "G" and float(number) not in _CHECKABLE_G:
                logger.warning("G%s in the G-code, the drawing size is not checked.", number)
                return
    problems = [
        f"{axis} goes from {min(values):.1f} to {max(values):.1f} mm, allowed is 0 to {limit:g}"
        for (axis, values), limit in zip(used.items(), travel)
        if values and (min(values) < 0 or max(values) > limit)
    ]
    if problems:
        raise RuntimeError(
            f"send_gcode failed: the drawing is too large. {'; '.join(problems)}. "
            "Reduce target_width_mm or target_height_mm, or check offset_x and offset_y in the G-code profile."
        )


def _status(streamer: "object") -> str | None:
    """Ask GRBL for a status report (``?``) and return it, None without an answer."""
    streamer.write_line("?")  # type: ignore[attr-defined]
    for _ in range(6):
        line = streamer.read_line_blocking()  # type: ignore[attr-defined]
        if line is None:
            return None
        if line.startswith("<"):
            return line
    return None


def _check_start_y(streamer: "object") -> None:
    """Refuse to plot if Y is not 0, the position in which a sheet is loaded.

    Y has no endstop and only a reset of the Arduino clears it. Opening the port
    normally causes one. Without it Y still has the value of a plot that was
    stopped, and the first move would push the new sheet out of the rollers.
    """
    match = re.search(r"MPos:[-\d.]+,([-\d.]+)", _status(streamer) or "")
    if match is None:
        logger.warning("GRBL did not report its position, Y = 0 is not checked.")
    elif abs(y := float(match[1])) > _START_Y_TOLERANCE_MM:
        raise RuntimeError(
            f"send_gcode failed: Y is at {y:.1f} mm instead of 0. Home X, load "
            f"a sheet and press the reset button of the Arduino, then start again."
        )


def _grbl_reached_idle(streamer: "object", tries: int = 3) -> bool:
    """Return True if a ``?`` status query shows GRBL back in ``Idle``.

    ``send_file`` already polls for ``Idle`` but silently gives up on
    timeout, so re-check here. A missing / unparseable response is treated
    as "not Idle" only after ``tries`` attempts.
    """
    for _ in range(tries):
        try:
            line = _status(streamer)
        except Exception:  # noqa: BLE001
            return False
        if line is not None:
            return "Idle" in line
    return False

