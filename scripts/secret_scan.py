from __future__ import annotations

import re
import sys
from pathlib import Path

PATTERNS = {
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "api_key": re.compile(r"\b(?:sk|pk)_[A-Za-z0-9]{20,}\b"),
    "github_token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
}
SKIPPED_DIRECTORIES = {".git", ".venv", "node_modules", "dist", "__pycache__"}


def scan_text(text: str) -> list[str]:
    return [name for name, pattern in PATTERNS.items() if pattern.search(text)]


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    findings: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file() or SKIPPED_DIRECTORIES.intersection(path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for name in scan_text(text):
            findings.append(f"{path}: {name}")
    if findings:
        print("\n".join(findings))
        return 1
    print("No secret patterns detected")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
