from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
VENV = ROOT / ".venv"
CONSTRAINTS = ROOT / "config" / "constraints.txt"
EXCLUDED_PACKAGES = {"setuptools", "wheel", "teluguvoice-x", "teluguvoice_x"}


def run(command: list[str], cwd: Path = ROOT) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def python_executable() -> Path:
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def npm_executable() -> str:
    executable = shutil.which("npm") or shutil.which("npm.cmd")
    if not executable:
        raise RuntimeError("Node.js and npm are required")
    return executable


def parse_node_version(output: str) -> tuple[int, int, int]:
    parts = output.strip().lstrip("v").split(".")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        raise ValueError(f"unsupported Node.js version: {output.strip()}")
    return int(parts[0]), int(parts[1]), int(parts[2])


def supports_node(version: tuple[int, int, int]) -> bool:
    major, minor, patch = version
    if major == 22:
        return (minor, patch) >= (22, 2)
    if major == 24:
        return (minor, patch) >= (15, 0)
    return major >= 26


def freeze_constraints(freeze_output: str, pip_version: str | None = None) -> str:
    lines: list[str] = []
    if pip_version:
        lines.append(f"pip=={pip_version}")
    for line in freeze_output.splitlines():
        name, separator, _ = line.partition("==")
        if not separator or name.lower() in EXCLUDED_PACKAGES:
            continue
        lines.append(line)
    return "\n".join(sorted(lines, key=str.lower)) + "\n"


def python_install_command(update: bool) -> list[str]:
    command = [str(python_executable()), "-m", "pip", "install"]
    if update:
        command.append("--upgrade")
    else:
        command.extend(["--constraint", str(CONSTRAINTS)])
    command.extend(["-e", ".[test,tts]", "pip-audit"])
    return command


def ensure_venv() -> None:
    if not python_executable().exists():
        run([sys.executable, "-m", "venv", str(VENV)])


def install_python(update: bool) -> None:
    ensure_venv()
    python = str(python_executable())
    pip_command = [python, "-m", "pip", "install", "--upgrade", "pip"]
    if not update:
        pip_command.extend(["--constraint", str(CONSTRAINTS)])
    run(pip_command)
    run(python_install_command(update))
    if update:
        result = subprocess.run([python, "-m", "pip", "freeze"], check=True, capture_output=True, text=True)
        pip_version = subprocess.run(
            [python, "-c", "import importlib.metadata; print(importlib.metadata.version('pip'))"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        CONSTRAINTS.write_text(freeze_constraints(result.stdout, pip_version), encoding="utf-8")


def install_frontend(update: bool) -> None:
    npm = npm_executable()
    node = subprocess.run(["node", "--version"], check=True, capture_output=True, text=True).stdout
    if not supports_node(parse_node_version(node)):
        raise RuntimeError(f"Node.js {node.strip()} is unsupported; use Node.js 22.22.2+, 24.15+, or 26+")
    run([npm, "update" if update else "ci"], cwd=FRONTEND)


def verify() -> None:
    python = str(python_executable())
    npm = npm_executable()
    run([python, "scripts/secret_scan.py", "."])
    run([python, "-m", "pytest"])
    run([python, "-m", "pip_audit"])
    run([npm, "test"], cwd=FRONTEND)
    run([npm, "audit"], cwd=FRONTEND)
    run([npm, "run", "build"], cwd=FRONTEND)


def main() -> None:
    parser = argparse.ArgumentParser(description="Install and verify TELUGUVOICE-X")
    parser.add_argument("--update", action="store_true", help="Upgrade dependencies and refresh constraints")
    parser.add_argument("--skip-verify", action="store_true", help="Install without running verification")
    arguments = parser.parse_args()
    install_python(arguments.update)
    install_frontend(arguments.update)
    if not arguments.skip_verify:
        verify()
    print("Bootstrap complete")


if __name__ == "__main__":
    main()
