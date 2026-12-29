#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Simon Gerlach
"""Write the GRBL settings of grbl_settings.txt to the board.

Shows what differs, asks, writes only these values and reads them back.

    pio run -t settings                       # from firmware/, uses upload_port if set
    python3 apply_settings.py [--port PORT]   # needs pyserial
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

import serial
from serial.tools import list_ports

SETTINGS_FILE = Path(__file__).with_name("grbl_settings.txt")
_SETTING = re.compile(r"\$(\d+)=([\d.]+)")
_TOLERANCE = 0.0006  # GRBL prints three decimals


def parse(lines: list[str]) -> dict[int, float]:
    """Return the ``$n=value`` lines as {n: value}, everything else is ignored."""
    return {int(m[1]): float(m[2]) for line in lines if (m := _SETTING.match(line.strip()))}


def differences(target: dict[int, float], board: dict[int, float]) -> dict[int, float]:
    """Return the target values that are not on the board yet, in the order of the file."""
    return {n: v for n, v in target.items() if n not in board or abs(board[n] - v) > _TOLERANCE}


def find_port() -> str:
    """Return the only USB serial port, exit if there is none or more than one."""
    ports = [p.device for p in list_ports.comports() if p.vid is not None]
    if len(ports) != 1:
        sys.exit(f"Found {len(ports)} USB serial ports {ports}. Connect the plotter or use --port.")
    return ports[0]


def _wait_for_banner(board: serial.Serial, seconds: float) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if board.readline().startswith(b"Grbl 1.1"):
            return True
    return False


def start(board: serial.Serial) -> None:
    """Wait until GRBL is ready. Opening the port normally resets the Arduino."""
    if not _wait_for_banner(board, 4):
        board.write(b"\x18")
        if not _wait_for_banner(board, 4):
            sys.exit("GRBL does not answer. Is the firmware flashed, is another program using the port?")


def command(board: serial.Serial, line: str) -> list[str]:
    """Send one line and return the answer up to ``ok``, exit on an error."""
    board.write(line.encode("ascii") + b"\n")
    answer: list[str] = []
    end = time.monotonic() + 5
    while time.monotonic() < end:
        text = board.readline().decode("ascii", "replace").strip()
        if text == "ok":
            return answer
        if text.startswith("error"):
            sys.exit(f"GRBL refuses {line}: {text}")
        if text:
            answer.append(text)
    sys.exit(f"No answer to {line}.")


def check_firmware(board: serial.Serial) -> None:
    """Exit if the firmware has the old zero point: these settings do not fit to it."""
    options = next((a for a in command(board, "$I") if a.startswith("[OPT:")), "")
    if "Z" not in options.split(",")[0]:
        sys.exit("The firmware on the board is not the current one of this repository. Flash it first:\n"
                 "  pio run -t clean && pio run -t upload")


def apply(board: serial.Serial, target: dict[int, float]) -> None:
    """Compare, ask, write and verify."""
    start(board)
    check_firmware(board)
    before = parse(command(board, "$$"))
    todo = differences(target, before)
    if not todo:
        print("All settings are already on the board.")
        return
    print("Setting     board      file")
    for n, value in todo.items():
        print(f"  ${n:<5} {before.get(n, float('nan')):>8g}  {value:>8g}")
    try:
        # PlatformIO only shows complete lines, so the question must not wait in an unfinished one
        print("Write the values of the file to the board? Type y and press Enter, or only Enter to cancel.", flush=True)
        answer = input()
    except EOFError:
        answer = ""
    if answer.strip().lower() not in ("y", "yes"):
        sys.exit("Nothing changed. To keep a value of the board, enter it in grbl_settings.txt.")
    for n, value in todo.items():
        command(board, f"${n}={value:g}")
    board.write(b"\x18")  # some settings only work after a reset
    if not _wait_for_banner(board, 4):
        sys.exit("The values are sent, but GRBL did not restart. Run the script again to check them.")
    wrong = differences(target, parse(command(board, "$$")))
    if wrong:
        sys.exit("Not stored: " + ", ".join(f"${n}" for n in wrong))
    print(f"{len(todo)} settings written and checked. Home the plotter with $H before you go on.")


def main() -> None:
    """Command line entry point."""
    parser = argparse.ArgumentParser(description="Write the GRBL settings of the plotter to the board.")
    parser.add_argument("--port", help="serial port, default: the only USB serial port")
    port = parser.parse_args().port or find_port()
    target = parse(SETTINGS_FILE.read_text(encoding="utf-8").splitlines())
    print(f"Port {port}")
    try:
        with serial.Serial(port, 115200, timeout=0.2) as board:
            apply(board, target)
    except serial.SerialException as exc:
        sys.exit(f"Serial port: {exc}")


if __name__ == "__main__":
    main()
