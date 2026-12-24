from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_windows_scripts_have_crlf_and_expected_commands() -> None:
    scripts = {name: (ROOT / "scripts" / name).read_bytes() for name in ("bootstrap.bat", "start.bat", "update.bat")}
    for data in scripts.values():
        assert b"\r\n" in data
        assert b"\n" not in data.replace(b"\r\n", b"")
    assert b"scripts/bootstrap.py" in scripts["bootstrap.bat"]
    assert b"--update" in scripts["update.bat"]
    assert b"scripts/auto_update.py" in scripts["start.bat"]
    assert b"--reload" not in scripts["start.bat"]
    assert b"uvicorn" not in scripts["start.bat"]
