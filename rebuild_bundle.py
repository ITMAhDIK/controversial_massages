#!/usr/bin/env python3
"""Rebuild the course project archive and inject the checked-in real dataset."""
from __future__ import annotations

import base64
import hashlib
import shutil
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parent
PARTS_DIR = ROOT / "bundle_parts"
ARCHIVE = ROOT / "internet_discussions_project.tar.gz"
DESTINATION = ROOT
EXPECTED_SHA256 = "7ddb6accd58b0c65c661ab5b2d60e960340340447bea1741ce96c63f4303300f"
DATASET = ROOT / "data" / "raw" / "train.csv"
PROJECT = ROOT / "internet_discussions_project"


def main() -> None:
    parts = sorted(PARTS_DIR.glob("project_bundle.tar.gz.b64.*"))
    if len(parts) != 7:
        raise SystemExit(f"Expected 7 archive parts, found {len(parts)} in {PARTS_DIR}")

    encoded = "".join(p.read_text(encoding="ascii").strip() for p in parts)
    archive_bytes = base64.b64decode(encoded, validate=True)
    digest = hashlib.sha256(archive_bytes).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(
            "Archive integrity check failed.\n"
            f"Expected SHA-256: {EXPECTED_SHA256}\n"
            f"Actual SHA-256:   {digest}"
        )

    ARCHIVE.write_bytes(archive_bytes)
    with tarfile.open(ARCHIVE, mode="r:gz") as tar:
        base = DESTINATION.resolve()
        for member in tar.getmembers():
            target = (DESTINATION / member.name).resolve()
            if target != base and base not in target.parents:
                raise SystemExit(f"Unsafe archive path: {member.name}")
        tar.extractall(DESTINATION)

    if DATASET.is_file():
        target = PROJECT / "data" / "raw" / "train.csv"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(DATASET, target)
        manifest = DATASET.with_name("dataset_manifest.json")
        if manifest.is_file():
            shutil.copy2(manifest, target.with_name("dataset_manifest.json"))
        print(f"Injected real dataset: {target} ({target.stat().st_size:,} bytes)")
    else:
        print("Dataset not yet downloaded; run: python scripts/fetch_dataset.py")

    print(f"Verified archive: {ARCHIVE.name}")
    print(f"SHA-256: {digest}")
    print(f"Project extracted to: {PROJECT}")
    print("Next: cd internet_discussions_project && pip install -r requirements.txt && python run_analysis.py")


if __name__ == "__main__":
    main()
