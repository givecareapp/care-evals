#!/usr/bin/env python3
"""Regenerate data/all.jsonl from the four canonical gold-case splits.

Validates the split files in canonical order and replaces ``data/all.jsonl``
with their exact bytes. Run this after editing a split
file, inspect the diff, then commit on `main`.

Consumers never run this script. They pin the committed bytes through the
workspace `projection-ref` command and verify the digest.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from validate import DATA, validate_source_splits


def main() -> None:
    record_count, merged = validate_source_splits()
    target = DATA / "all.jsonl"
    with tempfile.TemporaryDirectory(dir=DATA) as staging:
        staged = Path(staging) / target.name
        staged.write_bytes(merged)
        staged.replace(target)
    print(f"ok: wrote {target} ({record_count} records)")


if __name__ == "__main__":
    main()
