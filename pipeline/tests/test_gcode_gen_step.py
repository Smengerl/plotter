"""Unit tests for the legacy G-code step: pen commands, dwell and solenoid."""

from __future__ import annotations

import numpy as np

from pipeline.steps.gcode_gen_step import filter_gcode, generate_gcode


def _code(**kwargs) -> list[str]:
    path = np.array([[10, 10], [50, 10], [50, 50]])
    return list(filter_gcode(generate_gcode([path], (100, 100), **kwargs)))


def test_default_pen_commands_match_the_machine():
    code = _code()
    down = code.index("M5")
    assert code.index("M3 S1000") < down      # pen up before the first travel
    assert code[down + 1].startswith("G4")    # wait, then draw
    assert code[down + 4].startswith("G1 X")


def test_dwell_is_in_seconds():
    # GRBL reads the P value of G4 in seconds
    assert "G4 P0.1" in _code(pen_delay_ms=100)


def test_file_ends_with_solenoid_off():
    code = _code()
    assert code[-1] == "M5"
    assert code[-2].startswith("G1 X")        # paper advance with the pen still up
