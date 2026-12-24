import hashlib
import io
import json
import zipfile

import pytest

from scripts.auto_update import (
    REQUIRED_FILES,
    UpdateError,
    download_release,
    isolated_environment,
    safe_extract,
    select_asset,
    validate_tag,
    verify_sha256,
)


def test_validate_tag() -> None:
    assert validate_tag(" v0.2.0 ") == "v0.2.0"
    with pytest.raises(UpdateError, match="invalid release tag"):
        validate_tag("latest")


def test_select_asset_requires_a_verified_digest() -> None:
    release = {
        "assets": [
            {
                "name": "teluguvoice-x.zip",
                "digest": f"sha256:{'a' * 64}",
                "browser_download_url": "https://example.invalid/release.zip",
            }
        ]
    }
    asset, digest = select_asset(release)
    assert asset["name"] == "teluguvoice-x.zip"
    assert digest == "a" * 64
    release["assets"][0]["digest"] = None
    with pytest.raises(UpdateError, match="SHA-256"):
        select_asset(release)


def test_verify_sha256(tmp_path) -> None:
    archive = tmp_path / "release.zip"
    archive.write_bytes(b"release")
    assert verify_sha256(archive, hashlib.sha256(b"release").hexdigest())
    assert not verify_sha256(archive, "0" * 64)


def test_safe_extract_extracts_regular_files(tmp_path) -> None:
    archive = tmp_path / "release.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("folder/file.txt", "content")
    destination = tmp_path / "output"
    safe_extract(archive, destination)
    assert (destination / "folder" / "file.txt").read_text() == "content"


def test_safe_extract_rejects_parent_paths(tmp_path) -> None:
    archive = tmp_path / "release.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("../escape.txt", "bad")
    with pytest.raises(UpdateError, match="unsafe archive path"):
        safe_extract(archive, tmp_path / "output")
    assert not (tmp_path / "escape.txt").exists()


def test_isolated_environment_keeps_caches_inside_release(tmp_path) -> None:
    environment = isolated_environment(tmp_path)
    assert environment["PIP_CACHE_DIR"].startswith(str(tmp_path))
    assert environment["npm_config_cache"].startswith(str(tmp_path))
    assert environment["HF_HOME"].startswith(str(tmp_path))


def test_download_release_uses_verified_archive(tmp_path, monkeypatch) -> None:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as bundle:
        for relative in REQUIRED_FILES:
            bundle.writestr(relative, "test")
    payload = buffer.getvalue()
    expected = hashlib.sha256(payload).hexdigest()
    release = {
        "tag_name": "v0.2.0",
        "assets": [
            {
                "name": "teluguvoice-x.zip",
                "digest": f"sha256:{expected}",
                "browser_download_url": "https://example.invalid/release.zip",
            }
        ],
    }

    def fake_download(url, destination):
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)

    monkeypatch.setattr("scripts.auto_update.download_file", fake_download)
    package = download_release(release, tmp_path / "updates")
    assert package.tag == "v0.2.0"
    assert package.sha256 == expected
    assert (package.directory / "scripts" / "bootstrap.py").is_file()
    marker = json.loads((package.directory / ".auto-update-release.json").read_text())
    assert marker == {"tag": "v0.2.0", "sha256": expected}
