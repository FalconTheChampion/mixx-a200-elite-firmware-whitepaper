#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate reproducible, privacy-minimized raw-flash evidence CSVs."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import struct
from pathlib import Path

FLASH_SIZE = 0x400000
MARKERS = [
    (0x0003E8, "TRAPGAMI", b"TRAPGAMI", "download-file configuration marker"),
    (0x000468, "HGAM.CFS", b"HGAM.CFS", "NOR flash configuration identifier"),
    (0x04D630, "DRPS", b"DRPS", "user/resources archive header"),
    (0x04D640, "CAPN", b"CAPN", "user compressed container"),
    (0x2889DC, "CAPN", b"CAPN", "resource compressed container"),
    (0x323D8C, "DRPS", b"DRPS", "kernel archive header"),
    (0x3EC3D6, "FAT12-BPB jump", bytes.fromhex("EB3C90"), "user-volume BPB; no directory entries emitted"),
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def u16(buf: bytes, off: int) -> int:
    return struct.unpack_from("<H", buf, off)[0]


def u32(buf: bytes, off: int) -> int:
    return struct.unpack_from("<I", buf, off)[0]


def u64(buf: bytes, off: int) -> int:
    return struct.unpack_from("<Q", buf, off)[0]


def load_unique_flash(path: Path) -> tuple[bytes, dict[str, object]]:
    whole = path.read_bytes()
    digest = sha256(whole)
    mirrored = False
    if len(whole) == 0x1000000:
        quarters = [whole[i * FLASH_SIZE:(i + 1) * FLASH_SIZE] for i in range(4)]
        if not all(q == quarters[0] for q in quarters[1:]):
            raise ValueError("16 MiB probe is not four identical 4 MiB quarters")
        unique = quarters[0]
        mirrored = True
    elif len(whole) == FLASH_SIZE:
        unique = whole
    else:
        raise ValueError(f"expected 4 MiB or 16 MiB, got {len(whole)} bytes")
    record = {
        "input_filename": path.name,
        "input_size_bytes": len(whole),
        "input_sha256": digest,
        "unique_image_size_bytes": len(unique),
        "fourfold_mirror_confirmed": mirrored,
        "unique_image_sha256": sha256(unique),
    }
    return unique, record


def capn_rows(raw: bytes, name: str, base: int, expected_count: int) -> list[dict[str, object]]:
    magic, flags, data_size, count = struct.unpack_from("<4I", raw, base)
    if magic != 0x4E504143 or flags != 0 or count != expected_count:
        raise ValueError(f"unexpected CAPN header at 0x{base:x}")
    table = base + data_size
    table_end = table + count * 4
    if table_end > len(raw):
        raise ValueError(f"CAPN offset table at 0x{table:x} exceeds input")
    offsets = list(struct.unpack_from(f"<{count}I", raw, table))
    if not offsets or offsets[0] != 0x10 or offsets != sorted(offsets) or offsets[-1] >= data_size:
        raise ValueError(f"invalid CAPN offset table at 0x{table:x}")
    rows = []
    for index, relative in enumerate(offsets):
        next_relative = offsets[index + 1] if index + 1 < count else data_size
        if next_relative <= relative:
            raise ValueError(f"non-increasing CAPN offsets for {name} chunk {index}")
        chunk = base + relative
        end = base + next_relative
        if chunk + 18 > end:
            raise ValueError(f"short LZMA chunk {name}:{index}")
        props = raw[chunk]
        dictionary = u32(raw, chunk + 1)
        out_size = u64(raw, chunk + 5)
        sentinel = raw[chunk + 13]
        init_code = raw[chunk + 14:chunk + 18]
        if props != 0x5A or dictionary != 0x01000000 or sentinel != 0 or not out_size:
            raise ValueError(f"unexpected LZMA-SPRD header in {name} chunk {index}")
        rows.append({
            "container": name,
            "chunk_index": index,
            "capn_header_offset": f"0x{base:06X}",
            "capn_relative_offset": f"0x{relative:X}",
            "flash_offset": f"0x{chunk:06X}",
            "chunk_header_offset": f"0x{chunk:06X}",
            "lzma_decoder_input_offset": f"0x{chunk:06X}",
            "range_coder_init_offset": f"0x{chunk + 14:06X}",
            "compressed_stream_offset": f"0x{chunk + 18:06X}",
            "range_coded_payload_offset": f"0x{chunk + 18:06X}",
            "props_byte": f"0x{props:02X}",
            "dictionary_size": dictionary,
            "uncompressed_size": out_size,
            "header_sentinel": f"0x{sentinel:02X}",
            "range_coder_initial_bytes": init_code.hex(),
            "chunk_end_offset_exclusive": f"0x{end:06X}",
            "chunk_total_size": end - chunk,
        })
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("raw_dump", type=Path)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()
    raw, input_record = load_unique_flash(args.raw_dump.resolve())
    out = args.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)

    rows = capn_rows(raw, "user", 0x04D640, 856) + capn_rows(raw, "rSso", 0x2889DC, 317)
    for name, expected in (("user", 3504272), ("rSso", 1296724)):
        total = sum(int(r["uncompressed_size"]) for r in rows if r["container"] == name)
        if total != expected:
            raise ValueError(f"{name} chunk output-size sum {total} != {expected}")

    chunk_csv = out / "compression_chunks.csv"
    fields = list(rows[0].keys())
    with chunk_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    metadata_csv = out / "raw_flash_metadata.csv"
    with metadata_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(input_record.keys()))
        writer.writeheader()
        writer.writerow(input_record)

    structures = []
    for offset, marker, expected_bytes, note in MARKERS:
        observed = raw[offset:offset + len(expected_bytes)]
        structures.append({"flash_offset": f"0x{offset:06X}", "expected_marker": marker,
                           "observed_hex": observed.hex(), "matches": observed == expected_bytes,
                           "note": note})
    if not all(bool(row["matches"]) for row in structures):
        failed = [row for row in structures if not row["matches"]]
        raise ValueError(f"raw marker mismatch: {failed}")

    marker_csv = out / "raw_flash_markers.csv"
    with marker_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(structures[0].keys()))
        writer.writeheader()
        writer.writerows(structures)

    # FAT12 BPB only: intentionally do not enumerate root directory entries or files.
    b = 0x3EC3D6
    bpb = {
        "volume_start_offset": f"0x{b:06X}",
        "jump": raw[b:b + 3].hex(),
        "oem": raw[b + 3:b + 11].decode("ascii", "replace").strip(),
        "bytes_per_sector": u16(raw, b + 11),
        "sectors_per_cluster": raw[b + 13],
        "reserved_sectors": u16(raw, b + 14),
        "fat_count": raw[b + 16],
        "root_entries": u16(raw, b + 17),
        "total_sectors_16": u16(raw, b + 19),
        "media_descriptor": f"0x{raw[b + 21]:02X}",
        "sectors_per_fat": u16(raw, b + 22),
        "total_sectors_32": u32(raw, b + 32),
        "boot_signature": f"0x{u16(raw, b + 510):04X}",
    }
    bpb["total_sectors"] = bpb["total_sectors_16"] or bpb["total_sectors_32"]
    bpb["volume_size_bytes"] = bpb["bytes_per_sector"] * bpb["total_sectors"]
    bpb["volume_end_exclusive"] = f"0x{b + bpb['volume_size_bytes']:06X}"
    expected_bpb = {
        "jump": "eb3c90", "oem": "SPRD", "bytes_per_sector": 512,
        "sectors_per_cluster": 1, "reserved_sectors": 1, "fat_count": 1,
        "root_entries": 512, "sectors_per_fat": 1, "total_sectors": 154,
        "boot_signature": "0xAA55", "volume_end_exclusive": "0x3FF7D6",
    }
    mismatches = {key: (bpb.get(key), value) for key, value in expected_bpb.items()
                  if bpb.get(key) != value}
    if mismatches:
        raise ValueError(f"FAT12 BPB validation failed: {mismatches}")
    if not all(x == 0xFF for x in raw[0x382000:0x3A8000]):
        raise ValueError("expected erased range 0x382000..0x3A8000 is not all 0xFF")
    (out / "fat12_bpb.json").write_text(json.dumps(bpb, indent=2) + "\n", encoding="utf-8")

    report = {
        "input": input_record,
        "capn": {"user_chunks": 856, "rSso_chunks": 317, "total_chunks": len(rows),
                 "user_output_size_sum": 3504272, "rSso_output_size_sum": 1296724,
                 "all_chunk_headers_valid": True},
        "markers": structures,
        "erased_region_0x382000_0x3A8000_all_ff": all(x == 0xFF for x in raw[0x382000:0x3A8000]),
        "fat12_bpb": bpb,
        "privacy": "No NV payloads, root-directory entries, filenames, or user file contents are emitted.",
    }
    (out / "raw_flash_analysis.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Raw image SHA-256: {input_record['unique_image_sha256']}")
    print(f"CAPN chunks: {len(rows)} (user=856, rSso=317)")
    print(f"Generated {chunk_csv}, {metadata_csv}, {marker_csv}, fat12_bpb.json and raw_flash_analysis.json")
    print("PASS: raw offsets, CAPN chunk headers, output-size sums, marker bytes and FAT12 BPB parsed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
