"""firmware/grbl_settings.txt and the script that writes it to the board."""

import importlib.util
import re
from pathlib import Path
from types import ModuleType

import pytest

FIRMWARE = Path(__file__).parents[2] / "firmware"


@pytest.fixture(scope="module")
def script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("apply_settings", FIRMWARE / "apply_settings.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeBoard:
    """Answers like GRBL 1.1h, ``broken`` settings are confirmed but not stored."""

    def __init__(self, options: str = "VZ", broken: tuple[int, ...] = ()) -> None:
        self.settings = {5: 0.0, 20: 0.0, 22: 0.0, 101: 250.0, 131: 200.0}
        self.options, self.broken = options, broken
        self.written: list[str] = []
        self.out = [b"Grbl 1.1h ['$' for help]\r\n"]

    def readline(self) -> bytes:
        return self.out.pop(0) if self.out else b""

    def write(self, data: bytes) -> None:
        line = data.decode().strip("\n")
        if line == "\x18":
            self.out = [b"Grbl 1.1h ['$' for help]\r\n"]
            return
        if line == "$I":
            self.out.append(f"[OPT:{self.options},15,128]\r\n".encode())
        elif line == "$$":
            self.out += [f"${n}={v:.3f}\r\n".encode() for n, v in self.settings.items()]
        else:
            self.written.append(line)
            n, value = line[1:].split("=")
            if n == "20" and float(value) and not self.settings[22]:
                self.out.append(b"error:10\r\n")
                return
            if int(n) not in self.broken:
                self.settings[int(n)] = float(value)
        self.out.append(b"ok\r\n")


TARGET = {101: 4.72, 131: 266.0, 5: 1.0, 22: 1.0, 20: 0.0}


def test_only_differences_are_written_and_a_second_run_has_nothing_to_do(script, monkeypatch, capsys):
    board = FakeBoard()
    monkeypatch.setattr("builtins.input", lambda: "y")
    script.apply(board, TARGET)
    assert board.written == ["$101=4.72", "$131=266", "$5=1", "$22=1"]
    board.write(b"\x18")
    script.apply(board, TARGET)
    assert len(board.written) == 4
    assert "already on the board" in capsys.readouterr().out


def test_nothing_is_written_without_a_yes(script, monkeypatch):
    board = FakeBoard()
    monkeypatch.setattr("builtins.input", lambda: "")
    with pytest.raises(SystemExit, match="Nothing changed"):
        script.apply(board, TARGET)
    assert board.written == []


def test_old_firmware_is_refused(script):
    board = FakeBoard(options="V")
    with pytest.raises(SystemExit, match="Flash it first"):
        script.apply(board, TARGET)
    assert board.written == []


def test_value_that_is_not_stored_is_reported(script, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda: "y")
    with pytest.raises(SystemExit, match=r"Not stored: \$131"):
        script.apply(FakeBoard(broken=(131,)), TARGET)


def test_error_of_grbl_stops_the_script(script, monkeypatch):
    """Soft limits before homing: GRBL answers error:10."""
    monkeypatch.setattr("builtins.input", lambda: "y")
    with pytest.raises(SystemExit, match="error:10"):
        script.apply(FakeBoard(), {20: 1.0, 22: 1.0})


def test_file_turns_homing_on_before_the_soft_limits(script):
    order = list(script.parse((FIRMWARE / "grbl_settings.txt").read_text().splitlines()))
    assert order.index(22) < order.index(20)


def test_table_in_grbl_md_has_the_same_values(script):
    target = script.parse((FIRMWARE / "grbl_settings.txt").read_text().splitlines())
    rows = re.findall(r"^\| `\$(\d+)` \|[^|]*\|[^|]*\| ([\d.]+)", (FIRMWARE / "GRBL.md").read_text(), re.M)
    table = {int(n): float(v) for n, v in rows}
    assert {n: table.get(n) for n in target} == target
