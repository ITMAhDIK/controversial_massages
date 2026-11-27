#!/usr/bin/env python3
"""Rebuild and extract the course project archive from its Base64 parts."""
from __future__ import annotations

import base64
import hashlib
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parent
PARTS_DIR = ROOT / "bundle_parts"
ARCHIVE = ROOT / "internet_discussions_project.tar.gz"
DESTINATION = ROOT
EXPECTED_SHA256 = "7ddb6accd58b0c65c661ab5b2d60e960340340447bea1741ce96c63f4303300f"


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
    # Guard extraction against path traversal, even though the archive is project-owned.
    with tarfile.open(ARCHIVE, mode="r:gz") as tar:
        base = DESTINATION.resolve()
        for member in tar.getmembers():
            target = (DESTINATION / member.name).resolve()
            if target != base and base not in target.parents:
                raise SystemExit(f"Unsafe archive path: {member.name}")
        tar.extractall(DESTINATION)

    print(f"Verified archive: {ARCHIVE.name}")
    print(f"SHA-256: {digest}")
    print(f"Project extracted to: {DESTINATION / 'internet_discussions_project'}")
    print("Next: cd internet_discussions_project && pip install -r requirements.txt && pytest -q")


if __name__ == "__main__":
    main()
