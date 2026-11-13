"""A changed upstream snapshot must not silently replace the study's input data."""
import hashlib
import io
import json

import pytest

from scripts import download_data as download


def setup(monkeypatch, tmp_path):
    monkeypatch.setattr(download, "RAW", tmp_path)
    monkeypatch.setattr(download, "TABLES", ["games"])
    manifest = {"downloaded_at": "2026-11-01T00:00:00Z", "files": {
        "games": {"sha256": hashlib.sha256(b"original").hexdigest()}}}
    (tmp_path / "MANIFEST.json").write_text(json.dumps(manifest))
    return manifest


def test_changed_download_preserves_manifest(monkeypatch, tmp_path):
    before = setup(monkeypatch, tmp_path)
    monkeypatch.setattr(download.urllib.request, "urlopen", lambda *a, **kw: io.BytesIO(b"changed"))
    with pytest.raises(ValueError, match="checksum changed"):
        download.main()
    assert json.loads((tmp_path / "MANIFEST.json").read_text()) == before
    assert not (tmp_path / "games.csv.gz").exists()
    assert not list(tmp_path.glob("*.part"))


def test_matching_local_inputs_do_not_download(monkeypatch, tmp_path):
    before = setup(monkeypatch, tmp_path)
    (tmp_path / "games.csv.gz").write_bytes(b"original")
    def unexpected(*a, **kw):
        raise AssertionError("download not required")
    monkeypatch.setattr(download.urllib.request, "urlopen", unexpected)
    download.main()
    assert json.loads((tmp_path / "MANIFEST.json").read_text())["downloaded_at"] == before["downloaded_at"]


def test_downloader_covers_database_inputs():
    from scout.db import RAW_TABLES
    assert set(RAW_TABLES) <= set(download.TABLES)
