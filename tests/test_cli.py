import pytest

from calculator.cli import main


def test_cli_add(capsys):
    assert main(["add", "2", "3"]) == 0
    assert capsys.readouterr().out.strip() == "5"


def test_cli_float(capsys):
    assert main(["multiply", "1.5", "2"]) == 0
    assert capsys.readouterr().out.strip() == "3.0"


def test_cli_divide_by_zero(capsys):
    assert main(["divide", "1", "0"]) == 1
    assert "Cannot divide by zero" in capsys.readouterr().err


def test_cli_bad_number():
    with pytest.raises(SystemExit) as exc:
        main(["add", "two", "3"])
    assert exc.value.code == 2


def test_cli_unknown_operation():
    with pytest.raises(SystemExit):
        main(["modulo", "1", "2"])


def test_module_entry_point():
    import subprocess
    import sys

    out = subprocess.run(
        [sys.executable, "-m", "calculator", "power", "2", "8"],
        capture_output=True, text=True, check=True,
    )
    assert out.stdout.strip() == "256"
