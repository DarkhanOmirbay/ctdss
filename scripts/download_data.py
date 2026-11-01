"""Download the open Transfermarkt dataset (dcaribou/transfermarkt-datasets, CC0-1.0) into data/raw.

The files are written once and their size and SHA-256 are recorded in data/raw/MANIFEST.json, so a
run can be reproduced and a changed upstream file is noticed.
"""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data"
TABLES = ["competitions", "clubs", "club_games", "players", "games", "appearances", "player_valuations", "transfers"]
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(force: bool = False) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = {"source": "https://github.com/dcaribou/transfermarkt-datasets", "license": "CC0-1.0", "files": {}}
    for table in TABLES:
        target = RAW / f"{table}.csv.gz"
        if force or not target.exists():
            print(f"downloading {table} ...", flush=True)
            # the host rejects Python's default user agent
            req = urllib.request.Request(f"{BASE_URL}/{table}.csv.gz", headers={"User-Agent": "moneyball-ai/1.0"})
            with urllib.request.urlopen(req) as resp, target.open("wb") as out:
                out.write(resp.read())
        manifest["files"][table] = {"bytes": target.stat().st_size, "sha256": sha256(target)}
    manifest["downloaded_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (RAW / "MANIFEST.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps({k: v["bytes"] for k, v in manifest["files"].items()}, indent=2))


if __name__ == "__main__":
    main(force="--force" in sys.argv)
