#!/usr/bin/env python3
"""Download and validate the course project's real discussion dataset."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

DATASET_URL = (
    "https://huggingface.co/datasets/datahiveai/"
    "Twitter-Conversations-Sentiment-Dataset/resolve/main/train.csv?download=true"
)
DATASET_PAGE = (
    "https://huggingface.co/datasets/datahiveai/"
    "Twitter-Conversations-Sentiment-Dataset"
)
LICENSE = "CC BY-NC 4.0"
VALID_LABELS = {"positive", "negative", "neutral"}


def download(url: str, destination: Path, retries: int = 4) -> bytes:
    request = Request(url, headers={"User-Agent": "internet-discussions-course-project/1.0"})
    last_error = None
    for attempt in range(retries):
        try:
            with urlopen(request, timeout=90) as response:
                payload = response.read()
                if response.status != 200:
                    raise RuntimeError(f"Unexpected HTTP status: {response.status}")
                if len(payload) < 50_000:
                    raise RuntimeError(f"Downloaded file is unexpectedly small ({len(payload)} bytes)")
                if payload.lstrip().startswith((b"<!DOCTYPE", b"<html", b"{")):
                    raise RuntimeError("The URL returned a web/error page, not a CSV file")
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(payload)
                return payload
        except Exception as exc:
            last_error = exc
            if attempt + 1 < retries:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Could not download dataset after {retries} attempts: {last_error}")


def validate_csv(path: Path) -> dict:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = set(reader.fieldnames or [])
        # The Hub's current CSV export uses id/sentiment. The dataset card
        # documents tweet_id/label; accept either, then report actual columns.
        text_col = "text"
        id_col = "id" if "id" in columns else "tweet_id"
        label_col = "sentiment" if "sentiment" in columns else "label"
        required = {text_col, id_col, "root_id", "parent_id", label_col}
        missing = required - columns
        if missing:
            raise RuntimeError(
                f"CSV schema mismatch. Columns found={sorted(columns)}; missing={sorted(missing)}"
            )

        total = 0
        blank_text = 0
        labels: Counter[str] = Counter()
        unique_ids: set[str] = set()
        thread_ids: set[str] = set()
        for row in reader:
            total += 1
            text_value = (row.get(text_col) or "").strip()
            if not text_value:
                blank_text += 1
            label = (row.get(label_col) or "").strip().lower()
            if label in VALID_LABELS:
                labels[label] += 1
            identifier = (row.get(id_col) or "").strip()
            if identifier:
                unique_ids.add(identifier)
            root = (row.get("root_id") or "").strip()
            if root:
                thread_ids.add(root)

    if total < 1_000:
        raise RuntimeError(f"Dataset too small for the assignment: {total} rows")
    if len(labels) != 3:
        raise RuntimeError(f"Expected three sentiment classes; found {dict(labels)}")
    if sum(labels.values()) < 500:
        raise RuntimeError(f"Too few labeled rows for classification: {sum(labels.values())}")
    usable_rows = total - blank_text
    if usable_rows < 1_000:
        raise RuntimeError(f"Too few rows remain after removing blank text: {usable_rows}")

    return {
        "source": DATASET_PAGE,
        "download_url": DATASET_URL,
        "license": LICENSE,
        "language": "English",
        "rows": total,
        "usable_rows_after_blank_text_filter": usable_rows,
        "blank_text_rows_removed_by_preprocessing": blank_text,
        "unique_ids": len(unique_ids),
        "conversation_threads": len(thread_ids),
        "labeled_rows": sum(labels.values()),
        "unlabeled_rows": total - sum(labels.values()),
        "sentiment_counts": dict(labels),
        "columns": sorted(columns),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "file_bytes": path.stat().st_size,
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "note": (
            "This is the openly available 6.2K-row sample described by the dataset card. "
            "The publisher states that its larger/full dataset requires contacting DataHive."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/raw/train.csv")
    args = parser.parse_args()
    output = Path(args.output)
    download(DATASET_URL, output)
    manifest = validate_csv(output)
    manifest_path = output.with_name("dataset_manifest.json")
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
