#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify the public package manifest against a separate private images directory."""
from __future__ import annotations
import argparse
import csv
import hashlib
import sys
from pathlib import Path

EXPECTED_PRIVATE = {
    "ps.bin", "kern.bin", "user.bin", "rsrc.bin", "keymap.bin",
    "init_04000000.bin", "init_040b0000.bin", "init_042e4a2c.bin",
    "init_40000000.bin",
}
FORBIDDEN_PUBLIC_SUFFIXES = {
    ".bin", ".pac", ".img", ".elf", ".rom", ".hex",
    ".raw", ".dump", ".flash", ".zip", ".7z", ".rar", ".tar", ".tgz",
}
FORBIDDEN_DATA_FILES = {"nv_items.csv", "fat_filesystem.csv", "strings_ps.csv",
                        "strings_kern.csv", "strings_user.csv", "strings_rsrc.csv"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--images-dir", type=Path, required=True,
                    help="directory containing the private decompressed images")
    args = ap.parse_args()
    repo = args.repo.resolve()
    images = args.images_dir.resolve()
    manifest = repo / "extracted" / "manifest.txt"
    errors: list[str] = []
    if not manifest.is_file():
        print(f"ERROR: manifest not found: {manifest}", file=sys.stderr)
        return 2

    entries: dict[str, str] = {}
    for number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        parts = line.split()
        if len(parts) != 2:
            errors.append(f"manifest line {number}: expected '<sha256> <filename>'")
            continue
        digest, filename = parts
        if len(digest) != 64 or any(c not in "0123456789abcdefABCDEF" for c in digest):
            errors.append(f"manifest line {number}: malformed SHA-256")
            continue
        if Path(filename).name != filename:
            errors.append(f"manifest line {number}: path traversal is not allowed")
            continue
        entries[filename] = digest.lower()

    if set(entries) != EXPECTED_PRIVATE:
        errors.append(f"manifest file set differs: expected {sorted(EXPECTED_PRIVATE)}, got {sorted(entries)}")

    for filename, expected in sorted(entries.items()):
        path = images / filename
        if not path.is_file():
            errors.append(f"missing private image: {path}")
            continue
        actual = sha256(path)
        if actual != expected:
            errors.append(f"hash mismatch: {filename}: expected {expected}, got {actual}")
        else:
            print(f"OK  {filename}  {actual}")

    for path in repo.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in FORBIDDEN_PUBLIC_SUFFIXES:
            errors.append(f"raw firmware, binary image or private archive should not be public: {path.relative_to(repo)}")
        if path.name in FORBIDDEN_DATA_FILES:
            errors.append(f"removed/private dataset is present: {path.relative_to(repo)}")

    # Parse all CSVs, check row shape, and enforce critical evidence-table fields.
    parsed: dict[str, list[dict[str, str]]] = {}
    for path in sorted((repo / "data").glob("*.csv")):
        try:
            with path.open(newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                header = reader.fieldnames
                if not header or any(not field.strip() for field in header):
                    errors.append(f"invalid/empty CSV header: {path.relative_to(repo)}")
                    continue
                if len(set(header)) != len(header):
                    errors.append(f"duplicate CSV header fields: {path.relative_to(repo)}")
                    continue
                rows = list(reader)
                if any(None in row or any(value is None for value in row.values()) for row in rows):
                    errors.append(f"ragged CSV row: {path.relative_to(repo)}")
                if any("\ufffd" in value or any(ord(ch) < 32 and ch not in "\t" for ch in value)
                       for row in rows for value in row.values()):
                    errors.append(f"replacement/control character in CSV: {path.relative_to(repo)}")
                parsed[path.name] = rows
                print(f"CSV {path.name}: {len(rows)} data rows")
        except (OSError, UnicodeError, csv.Error) as exc:
            errors.append(f"cannot parse CSV {path.relative_to(repo)}: {exc}")

    mmio = parsed.get("mmio_address_candidates.csv")
    if mmio is None or len(mmio) != 619 or any(not row.get("address_candidate", "").strip() for row in mmio):
        errors.append("mmio_address_candidates.csv must contain 619 populated address_candidate rows")
    irq = parsed.get("irq_name_table.csv")
    if (irq is None or len(irq) != 48
            or [row.get("table_slot") for row in irq] != [str(i) for i in range(48)]
            or any(not row.get("name_label", "").strip() for row in irq)):
        errors.append("irq_name_table.csv must contain 48 named, sequential table slots")

    if errors:
        print("\nFAILED:")
        for item in errors:
            print(f"- {item}")
        return 1
    print("\nPASS: manifest and public-package hygiene checks completed.")
    print("NOTE: this does not verify the raw dump, regenerate decompression, or prove technical/legal claims.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
