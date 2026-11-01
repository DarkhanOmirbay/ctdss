"""Download the open Transfermarkt dataset (dcaribou/transfermarkt-datasets, CC0-1.0) into data/raw.

The files are written once and their size and SHA-256 are recorded in data/raw/MANIFEST.json, so a
run can be reproduced and a changed upstream file is noticed.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data"
TABLES = ["competitions", "clubs", "club_games", "players", "games", "appearances", "player_valuations", "transfers", "game_events"]
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(force: bool = False) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    manifest_path = RAW / "MANIFEST.json"
    previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    manifest = {"source": "https://github.com/dcaribou/transfermarkt-datasets", "license": "CC0-1.0", "files": {}}
    for table in TABLES:
        target = RAW / f"{table}.csv.gz"
        expected = previous.get("files", {}).get(table, {}).get("sha256")
        if force or not target.exists():
            print(f"downloading {table} ...", flush=True)
            # the host rejects Python's default user agent
            req = urllib.request.Request(f"{BASE_URL}/{table}.csv.gz", headers={"User-Agent": "moneyball-ai/1.0"})
            partial = target.with_suffix(target.suffix + ".part")
            try:
                with urllib.request.urlopen(req, timeout=120) as resp, partial.open("wb") as out:
                    shutil.copyfileobj(resp, out)
                actual = sha256(partial)
                if expected and actual != expected and not force:
                    raise ValueError(f"{table}: upstream checksum changed; original report cannot be reproduced. Use --force only to adopt new data and rerun the study.")
                partial.replace(target)
            finally:
                partial.unlink(missing_ok=True)
        actual = sha256(target)
        if expected and actual != expected and not force:
            raise ValueError(f"{table}: local checksum does not match MANIFEST.json")
        manifest["files"][table] = {"bytes": target.stat().st_size, "sha256": actual}
    manifest["downloaded_at"] = previous.get("downloaded_at") if previous and not force else datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: v["bytes"] for k, v in manifest["files"].items()}, indent=2))


if __name__ == "__main__":
    main(force="--force" in sys.argv)
