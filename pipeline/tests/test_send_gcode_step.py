"""
pipeline/tests/test_send_gcode_step.py - Unit tests for SendGcodeStep

Focus: the success / failure signalling added on top of pygrbl_streamer
(which never raises on a GRBL error / alarm itself).
"""

from __future__ import annotations

import sys
import threading
import types

import pytest

from pipeline.core.base import ImageContext
from pipeline.steps import send_gcode_step
from pipeline.steps.send_gcode_step import SendGcodeStep


def _ctx(lines: list[str]) -> ImageContext:
    return ImageContext(intermediates={"gcode_lines": lines})


# ---------------------------------------------------------------------------
# dry-run never touches a port
# ---------------------------------------------------------------------------

def test_dry_run_returns_ok_without_serial():
    step = SendGcodeStep({"dry_run": True})
    out = step.process(_ctx(["G21", "G90", "M5"]))
    assert out.intermediates["gcode_lines"] == ["G21", "G90", "M5"]


# ---------------------------------------------------------------------------
# fake pygrbl_streamer for the real path
# ---------------------------------------------------------------------------

class _FakeStreamerBase:
    """Stand-in for pygrbl_streamer.GrblStreamer.

    Subclasses (the step's _LoggingStreamer) override *_callback methods.
    `scenario` decides what send_file simulates.
    """

    scenario = "ok"
    idle_response = "<Idle|MPos:0.000,0.000,0.000|FS:0,0>"

    written: list = []  # raw bytes and lines, over all instances

    def __init__(self, port: str = "", baudrate: int = 115200) -> None:
        self.port = port
        self.running = True
        self.serial = types.SimpleNamespace(flush=lambda: None)

    def open(self) -> None:  # noqa: D401
        pass

    def close(self) -> None:
        pass

    def send_file(self, path: str, completion_timeout: int = 300) -> None:
        if self.scenario == "alarm":
            self.alarm_callback("ALARM:1")
        elif self.scenario == "alarm_then_more":
            # like the library: $X from the read thread, then the next line
            self.write_line("$X")
            self.write_line("G1 X10")
        elif self.scenario == "lost":
            self.running = False
            self.read_line_blocking()
        elif self.scenario == "crash":
            raise OSError("write timeout")
        elif self.scenario == "stream":
            self.write_line("G1 X10")
        elif self.scenario == "error":
            self.error_callback("error:9")
        elif self.scenario == "disconnect":
            self.error_callback("DEVICE_DISCONNECTED")

    def write(self, data) -> None:
        self.written.append(data)

    def write_line(self, line: str) -> None:
        self.write(line)

    def read_line_blocking(self):
        return self.idle_response


@pytest.fixture
def fake_streamer(monkeypatch):
    """Install a fake `pygrbl_streamer` module and return its base class."""
    monkeypatch.setattr(send_gcode_step, "_SETTLE_S", 0)
    _FakeStreamerBase.written = []
    _FakeStreamerBase.scenario = "ok"
    _FakeStreamerBase.idle_response = "<Idle|MPos:0.000,0.000,0.000|FS:0,0>"
    mod = types.ModuleType("pygrbl_streamer")
    mod.GrblStreamer = _FakeStreamerBase
    monkeypatch.setitem(sys.modules, "pygrbl_streamer", mod)
    return _FakeStreamerBase


def test_success_when_grbl_reaches_idle(fake_streamer):
    fake_streamer.scenario = "ok"
    SendGcodeStep({"port": "x"}).process(_ctx(["G21", "M5"]))  # no raise


@pytest.mark.parametrize("scenario", ["alarm", "error", "disconnect"])
def test_raises_on_grbl_problem(fake_streamer, scenario):
    fake_streamer.scenario = scenario
    with pytest.raises(RuntimeError, match="send_gcode failed"):
        SendGcodeStep({"port": "x"}).process(_ctx(["G21", "M5"]))


def test_refuses_to_plot_when_y_is_not_zero(fake_streamer):
    """Y keeps its position after a cancelled plot if the Arduino was not reset."""
    fake_streamer.scenario = "stream"
    fake_streamer.idle_response = "<Idle|MPos:0.000,120.000,0.000|FS:0,0>"
    with pytest.raises(RuntimeError, match="Y is at 120.0 mm"):
        SendGcodeStep({"port": "x"}).process(_ctx(["G1 X10", "M5"]))
    assert "G1 X10" not in fake_streamer.written


def test_raises_when_not_idle_afterwards(fake_streamer):
    # send_file runs clean, but the ? status query never shows Idle
    fake_streamer.idle_response = "<Run|MPos:1.000,0.000,0.000>"
    with pytest.raises(RuntimeError, match="did not report Idle"):
        SendGcodeStep({"port": "x"}).process(_ctx(["G21", "M5"]))


# ---------------------------------------------------------------------------
# the solenoid must be off afterwards, streaming must stop on a problem
# ---------------------------------------------------------------------------

def test_solenoid_off_after_success(fake_streamer):
    SendGcodeStep({"port": "x"}).process(_ctx(["G21"]))
    assert fake_streamer.written[-1] == b"M5\n"


@pytest.mark.parametrize("scenario", ["alarm", "alarm_then_more", "error", "lost", "crash"])
def test_soft_reset_after_problem(fake_streamer, scenario):
    fake_streamer.scenario = scenario
    with pytest.raises((RuntimeError, OSError)):
        SendGcodeStep({"port": "x"}).process(_ctx(["G21"]))
    assert fake_streamer.written[-1] == b"\x18"


def test_alarm_stops_streaming_and_keeps_grbl_locked(fake_streamer):
    fake_streamer.scenario = "alarm_then_more"
    with pytest.raises(RuntimeError, match="GRBL alarm"):
        SendGcodeStep({"port": "x"}).process(_ctx(["G21"]))
    assert fake_streamer.written == ["?", b"\x18"]  # "?": position before the start


def test_cancel_stops_streaming(fake_streamer):
    fake_streamer.scenario = "stream"
    ctx = _ctx(["G21"])
    ctx.metadata["cancel_event"] = threading.Event()
    ctx.metadata["cancel_event"].set()
    with pytest.raises(RuntimeError, match="cancelled by user"):
        SendGcodeStep({"port": "x"}).process(ctx)
    assert fake_streamer.written == ["?", b"\x18"]  # "?": position before the start
