from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPOSITORY = "annagirimokshith7/TELUGUVOICE-X"
RELEASE_API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
ASSET_NAME = "teluguvoice-x.zip"
TAG_PATTERN = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")
REQUIRED_FILES = (
    "scripts/bootstrap.py",
    "backend/app/main.py",
    "frontend/package.json",
    "config/constraints.txt",
)


class UpdateError(RuntimeError):
    pass


@dataclass(frozen=True)
class ReleasePackage:
    tag: str
    directory: Path
    sha256: str


def validate_tag(value: Any) -> str:
    tag = str(value or "").strip()
    if not TAG_PATTERN.fullmatch(tag):
        raise UpdateError(f"invalid release tag: {tag!r}")
    return tag


def open_url(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "teluguvoice-x-auto-updater",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60)


def fetch_latest_release() -> dict[str, Any]:
    payload = None
    gh = shutil.which("gh")
    if gh:
        try:
            result = subprocess.run(
                [gh, "api", f"repos/{REPOSITORY}/releases/latest"],
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(result.stdout)
        except (subprocess.CalledProcessError, ValueError):
            payload = None
    if payload is None:
        with open_url(RELEASE_API) as response:
            payload = json.loads(response.read())
    if not isinstance(payload, dict) or not payload.get("tag_name"):
        raise UpdateError("GitHub returned an invalid latest-release response")
    return payload


def select_asset(release: dict[str, Any]) -> tuple[dict[str, Any], str]:
    assets = [asset for asset in release.get("assets", []) if asset.get("name") == ASSET_NAME]
    if len(assets) != 1:
        raise UpdateError(f"expected one {ASSET_NAME} asset")
    asset = assets[0]
    digest = str(asset.get("digest") or "")
    if not digest.startswith("sha256:"):
        raise UpdateError("release asset has no SHA-256 digest; refusing an unverified update")
    expected = digest.split(":", 1)[1].lower()
    if not SHA256_PATTERN.fullmatch(expected):
        raise UpdateError("release asset has an invalid SHA-256 digest")
    if not asset.get("browser_download_url"):
        raise UpdateError("release asset has no download URL")
    return asset, expected


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_sha256(path: Path, expected: str) -> bool:
    return path.exists() and sha256_file(path) == expected


def download_file(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(f"{destination.name}.part")
    with open_url(url) as response, partial.open("wb") as handle:
        shutil.copyfileobj(response, handle)
    partial.replace(destination)


def safe_extract(archive: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()
    with zipfile.ZipFile(archive) as bundle:
        for info in bundle.infolist():
            if stat.S_ISLNK(info.external_attr >> 16):
                raise UpdateError(f"refusing symbolic link in release archive: {info.filename}")
            target = (destination / info.filename).resolve()
            if target != root and root not in target.parents:
                raise UpdateError(f"refusing unsafe archive path: {info.filename}")
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(info) as source, target.open("wb") as output:
                shutil.copyfileobj(source, output)


def runtime_python(directory: Path) -> Path:
    if os.name == "nt":
        return directory / ".venv" / "Scripts" / "python.exe"
    return directory / ".venv" / "bin" / "python"


def release_marker(directory: Path) -> Path:
    return directory / ".auto-update-release.json"


def ready_marker(directory: Path) -> Path:
    return directory / ".auto-update-ready.json"


def marker_matches(path: Path, package: ReleasePackage) -> bool:
    if not path.exists():
        return False
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return data.get("tag") == package.tag and data.get("sha256") == package.sha256


def is_ready(package: ReleasePackage) -> bool:
    return (
        marker_matches(ready_marker(package.directory), package)
        and runtime_python(package.directory).exists()
        and (package.directory / "frontend" / "node_modules").exists()
    )


def download_release(release: dict[str, Any], update_root: Path) -> ReleasePackage:
    tag = validate_tag(release.get("tag_name"))
    asset, expected = select_asset(release)
    archive = update_root / "downloads" / f"{tag}-{ASSET_NAME}"
    if not verify_sha256(archive, expected):
        download_file(asset["browser_download_url"], archive)
    if not verify_sha256(archive, expected):
        raise UpdateError("downloaded release failed SHA-256 verification")
    directory = update_root / "releases" / tag
    package = ReleasePackage(tag=tag, directory=directory, sha256=expected)
    if marker_matches(release_marker(directory), package):
        return package
    temporary = update_root / "releases" / f".{tag}.tmp"
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir(parents=True)
    safe_extract(archive, temporary)
    for relative in REQUIRED_FILES:
        if not (temporary / relative).is_file():
            raise UpdateError(f"release is missing required file: {relative}")
    release_marker(temporary).write_text(
        json.dumps({"tag": tag, "sha256": expected}, indent=2) + "\n",
        encoding="utf-8",
    )
    if directory.exists():
        shutil.rmtree(directory)
    temporary.replace(directory)
    return package


def isolated_environment(directory: Path) -> dict[str, str]:
    environment = os.environ.copy()
    environment["PIP_CACHE_DIR"] = str(directory / ".cache" / "pip")
    environment["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
    environment["npm_config_cache"] = str(directory / ".cache" / "npm")
    environment["HF_HOME"] = str(directory / ".cache" / "huggingface")
    return environment


def prepare_release(package: ReleasePackage) -> None:
    if is_ready(package):
        return
    subprocess.run(
        [sys.executable, "scripts/bootstrap.py"],
        cwd=package.directory,
        env=isolated_environment(package.directory),
        check=True,
    )
    ready_marker(package.directory).write_text(
        json.dumps({"tag": package.tag, "sha256": package.sha256}, indent=2) + "\n",
        encoding="utf-8",
    )


def read_active_tag(update_root: Path) -> str | None:
    path = update_root / "active.json"
    if not path.exists():
        return None
    try:
        return validate_tag(json.loads(path.read_text(encoding="utf-8")).get("tag"))
    except (OSError, ValueError, UpdateError):
        return None


def write_active_tag(update_root: Path, tag: str) -> None:
    update_root.mkdir(parents=True, exist_ok=True)
    path = update_root / "active.json"
    temporary = update_root / "active.json.tmp"
    temporary.write_text(json.dumps({"tag": tag}, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def npm_command() -> list[str]:
    executable = shutil.which("npm") or shutil.which("npm.cmd")
    if not executable:
        raise UpdateError("Node.js and npm are required")
    if os.name == "nt" and executable.lower().endswith(".cmd"):
        return ["cmd.exe", "/d", "/c", executable]
    return [executable]


def stop_processes(processes: list[subprocess.Popen]) -> None:
    for process in processes:
        if process.poll() is None:
            process.terminate()
    for process in processes:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def start_application(package: ReleasePackage) -> list[subprocess.Popen]:
    python = runtime_python(package.directory)
    if not python.exists():
        raise UpdateError("release runtime is not prepared")
    environment = isolated_environment(package.directory)
    environment["VITE_API_URL"] = "http://127.0.0.1:8000"
    processes: list[subprocess.Popen] = []
    try:
        processes.append(
            subprocess.Popen(
                [str(python), "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000"],
                cwd=package.directory,
                env=environment,
            )
        )
        processes.append(
            subprocess.Popen(
                npm_command() + ["run", "dev", "--", "--host", "127.0.0.1", "--port", "5173", "--strictPort"],
                cwd=package.directory / "frontend",
                env=environment,
            )
        )
    except Exception:
        stop_processes(processes)
        raise
    time.sleep(2)
    failed = [process for process in processes if process.poll() is not None]
    if failed:
        stop_processes(processes)
        raise UpdateError("application process exited during startup")
    print("API: http://127.0.0.1:8000/docs")
    print("Dashboard: http://127.0.0.1:5173")
    return processes


def main() -> int:
    parser = argparse.ArgumentParser(description="Check, install, and start TELUGUVOICE-X in an isolated folder")
    parser.add_argument("--check-only", action="store_true", help="only print the latest and active release tags")
    parser.add_argument("--interval", type=float, default=300.0, help="seconds between update checks")
    arguments = parser.parse_args()
    if arguments.interval < 1:
        parser.error("--interval must be at least 1 second")
    update_root = Path(__file__).resolve().parents[1] / ".auto-update"
    if arguments.check_only:
        try:
            release = fetch_latest_release()
            print(f"latest={validate_tag(release.get('tag_name'))}")
            print(f"active={read_active_tag(update_root) or 'none'}")
        except Exception as error:
            print(f"Update check failed: {error}")
            return 1
        return 0
    active_tag = read_active_tag(update_root)
    processes: list[subprocess.Popen] = []
    try:
        while True:
            try:
                if processes and not all(process.poll() is None for process in processes):
                    stop_processes(processes)
                    processes = []
                release = fetch_latest_release()
                package = download_release(release, update_root)
                needs_update = package.tag != active_tag or not is_ready(package)
                if needs_update:
                    print(f"Preparing release {package.tag} in {package.directory}")
                    prepare_release(package)
                if needs_update and processes:
                    stop_processes(processes)
                    processes = []
                if not processes:
                    processes = start_application(package)
                    active_tag = package.tag
                    write_active_tag(update_root, active_tag)
                    print(f"Started release {active_tag}")
                print(f"Next update check in {arguments.interval:g} seconds")
            except Exception as error:
                print(f"Update/startup failed: {error}")
                if processes:
                    print("The previous application is still running")
                else:
                    print("The application is not running; retrying on the next check")
            time.sleep(arguments.interval)
    except KeyboardInterrupt:
        print("Stopping TELUGUVOICE-X")
    finally:
        stop_processes(processes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
