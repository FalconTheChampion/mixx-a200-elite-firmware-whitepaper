#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Reproduce the nine private MIXX A200 firmware images from a raw flash dump.

Requires Python 3.10+ and a C11 compiler (GCC or Clang). The bundled
Spreadtrum LZMA-SPRD decoder is separately licensed under The Unlicense.
Raw dumps and generated binaries must be kept outside the public repository.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FLASH_SIZE = 0x400000
MIRROR_SIZE = 0x1000000
EXPECTED = {
    "ps.bin": (272752, "887d650403a8b78b1f0f3610c3f1399eb343a1a4979cbbcd94ff237c345696e2"),
    "kern.bin": (699392, "c24c29a4ad9121e9f7b36726fd49b77cbfdfc7c6fcf972773f585ac8fff5c10f"),
    "user.bin": (3504272, "9db208b65951364e602f2fdfc7b414aa02ed65c402f75ebe2fa0dc61b88a139e"),
    "rsrc.bin": (1296724, "f4759aee0f33a886c57ea0037a9e926d015556ccba59ba71ecef866dfdf0e77b"),
    "keymap.bin": (128, "c49210bce1a1d990ae4fb3bd1914e31468de17f3ab5263b14dc4ed761095913d"),
    "init_04000000.bin": (16, "7be69ff4474bce28a45592eaf071200519b0eb28bbf51ebde752a1339fe913d8"),
    "init_040b0000.bin": (24108, "81e7a6ae25dc9f7b91a3bacc30210ca2dd3248c43556154934fadce694871f4f"),
    "init_042e4a2c.bin": (50796, "3ffb2a8f22c0080e3c325e7a39343527ee31cb413aaae5cc56ecdffa5b4b9841"),
    "init_40000000.bin": (1512, "e70186f08798e6c7f17fe75e2db3a3feeaa0c18e970d821fce056af118dcf70f"),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def decode_lzdec3(src: bytes, expected_size: int) -> bytes:
    """Decode the small Spreadtrum LZDEC3 stream used by the boot init table."""
    out = bytearray()
    pos = 0

    def take_byte(label: str) -> int:
        nonlocal pos
        if pos >= len(src):
            raise ValueError(f"LZDEC3 input ended while reading {label} at 0x{pos:x}")
        value = src[pos]
        pos += 1
        return value

    while len(out) < expected_size:
        code = take_byte("opcode")
        skip = code & 7
        if skip == 0:
            skip = take_byte("extended literal count")
            if skip == 0:
                raise ValueError(f"invalid zero LZDEC3 literal count at 0x{pos - 1:x}")
        length = code >> 4
        if length == 0:
            length = take_byte("extended length")

        for _ in range(skip - 1):
            out.append(take_byte("literal"))
            if len(out) > expected_size:
                raise ValueError("LZDEC3 output exceeded expected size")

        if code & 8:
            length += 1
            distance = take_byte("back-reference distance")
            if distance > len(out):
                raise ValueError(f"invalid LZDEC3 distance {distance} at output 0x{len(out):x}")
            # The upstream decoder uses do { OUT(dst[-dist]); } while (len--),
            # which emits length+1 bytes. A zero distance is a zero-fill edge case.
            for _ in range(length + 1):
                out.append(out[-distance] if distance else 0)
                if len(out) > expected_size:
                    raise ValueError("LZDEC3 back-reference exceeded expected size")
        else:
            out.extend(b"\0" * length)
            if len(out) > expected_size:
                raise ValueError("LZDEC3 zero run exceeded expected size")

    return bytes(out)


def compiler_command() -> str:
    configured = os.environ.get("CC")
    if configured:
        return configured
    for name in ("cc", "gcc", "clang"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("No C compiler found. Install GCC/Clang or set CC to its executable.")


def verify_expected(output_dir: Path) -> list[dict[str, object]]:
    results = []
    for filename, (expected_size, expected_hash) in EXPECTED.items():
        file_path = output_dir / filename
        if not file_path.is_file():
            raise RuntimeError(f"reproduction did not create {filename}")
        data = file_path.read_bytes()
        digest = sha256(data)
        ok = len(data) == expected_size and digest == expected_hash
        results.append({"file": filename, "size": len(data), "sha256": digest, "matches_reference_manifest": ok})
        print(f"{'OK' if ok else 'FAIL'} {filename}: {len(data)} bytes SHA-256 {digest}")
        if not ok:
            raise RuntimeError(f"{filename} does not match the archived private-image manifest")
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_dump", type=Path, help="raw 4 MiB dump or 16 MiB fourfold probe")
    parser.add_argument("--output-dir", type=Path, required=True, help="private output directory outside the public repository")
    parser.add_argument("--verify-against", type=Path, help="optional directory containing the nine previously extracted images")
    args = parser.parse_args()

    raw_path = args.raw_dump.resolve()
    output_dir = args.output_dir.resolve()
    repo_root = Path(__file__).resolve().parents[1]
    if output_dir == repo_root or repo_root in output_dir.parents:
        raise RuntimeError("output directory must be outside the public repository")
    raw = raw_path.read_bytes()
    input_hash = sha256(raw)
    print(f"Input: {raw_path} ({len(raw)} bytes) SHA-256 {input_hash}")

    if len(raw) == MIRROR_SIZE:
        quarters = [raw[i * FLASH_SIZE:(i + 1) * FLASH_SIZE] for i in range(4)]
        if not all(part == quarters[0] for part in quarters[1:]):
            raise RuntimeError("16 MiB input is not four identical 4 MiB quarters")
        raw = quarters[0]
        print("16 MiB probe: four identical 4 MiB quarters confirmed; using one unique image.")
    elif len(raw) != FLASH_SIZE:
        raise RuntimeError(f"expected a {FLASH_SIZE}-byte dump or {MIRROR_SIZE}-byte fourfold probe")

    output_dir.mkdir(parents=True, exist_ok=True)
    # Direct-copy segments whose raw boundaries are established by the boot image.
    direct = {
        "ps.bin": (0x000000, 0x042970),
        "init_04000000.bin": (0x042970, 0x042980),
        "init_040b0000.bin": (0x042980, 0x0487AC),
        "init_40000000.bin": (0x04D048, 0x04D630),
    }
    for filename, (start, end) in direct.items():
        (output_dir / filename).write_bytes(raw[start:end])
        print(f"COPY {filename}: 0x{start:06x}..0x{end:06x} ({end-start} bytes)")

    # This LZDEC3 operation and output size are recorded in the boot init table.
    init_out = decode_lzdec3(raw[0x0487AC:0x04D048], 0xC66C)
    (output_dir / "init_042e4a2c.bin").write_bytes(init_out)
    print(f"LZDEC3 init_042e4a2c.bin: {len(init_out)} bytes")

    decoder_src = Path(__file__).resolve().parent / "vendor" / "spreadtrum_lzma_sprd.c"
    cc = compiler_command()
    with tempfile.TemporaryDirectory(prefix="mixx-lzma-sprd-") as td:
        helper = Path(td) / ("lzma_sprd.exe" if os.name == "nt" else "lzma_sprd")
        build = [cc, "-O2", "-std=c11", "-Wall", "-Wextra", str(decoder_src), "-o", str(helper)]
        print("Building decoder:", " ".join(build))
        subprocess.run(build, check=True)
        subprocess.run([str(helper), "capn", str(raw_path), "0x4D640", str(output_dir / "user.bin")], check=True)
        subprocess.run([str(helper), "capn", str(raw_path), "0x2889DC", str(output_dir / "rsrc.bin")], check=True)
        subprocess.run([str(helper), "raw", str(raw_path), "0x323D9C", "0x5DF64", "0xAAC00", str(output_dir / "kern.bin")], check=True)

    # keymap.bin is a 128-byte table inside the decoded kernel image.
    kernel = (output_dir / "kern.bin").read_bytes()
    keymap_offset = 0x99CCC
    if keymap_offset + 128 > len(kernel):
        raise RuntimeError("keymap range lies outside decoded kernel")
    (output_dir / "keymap.bin").write_bytes(kernel[keymap_offset:keymap_offset + 128])
    print(f"EXTRACT keymap.bin: kern.bin + 0x{keymap_offset:x}, 128 bytes")

    result_rows = verify_expected(output_dir)
    manifest_lines = [f"{row['sha256']}  {row['file']}" for row in result_rows]
    (output_dir / "manifest.txt").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    report = {
        "raw_input": str(raw_path),
        "raw_input_sha256": input_hash,
        "unique_flash_image_size": FLASH_SIZE,
        "mirror_probe_verified": len(raw_path.read_bytes()) == MIRROR_SIZE,
        "decoder": "spreadtrum_flash fphelper LZMA-SPRD decoder logic (Unlicense), standalone wrapper",
        "lzdec3": "local decoder based on the documented LZDEC3 token format",
        "outputs": result_rows,
        "all_reference_hashes_match": True,
    }
    (output_dir / "reproduction.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.verify_against:
        reference = args.verify_against.resolve()
        for filename in EXPECTED:
            candidate = reference / filename
            if not candidate.is_file() or candidate.read_bytes() != (output_dir / filename).read_bytes():
                raise RuntimeError(f"byte-for-byte comparison failed against --verify-against for {filename}")
        print(f"PASS: all nine outputs are byte-identical to {reference}")

    print("PASS: all nine firmware images/segments reproduced and SHA-256 matched.")
    print(f"Private outputs written to: {output_dir}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.CalledProcessError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
