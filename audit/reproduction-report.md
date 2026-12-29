# Raw-to-image reproduction report

Audit date: 30 December 2026
Repository baseline used to prepare this update: `24d2824`
Purpose: document an independently rerunnable extraction of the nine private image/segment files from the supplied raw flash image, without publishing either raw or decoded firmware.

## Inputs

| Input | Bytes | SHA-256 | Result |
|---|---:|---|---|
| `flash-4MiB.bin` | 4,194,304 | `24083962dda13e813cffef08fb1fe6eb732206cdbaf3e40194051f32172ff6a4` | accepted |
| `flash-16MiB.bin` | 16,777,216 | `1768dc560eaa341c70b707037ae12c84eddb0c250df12cb997ec742c9a1b31b4` | accepted; four identical 4 MiB quarters |

The 16 MiB probe is exactly four byte-identical repetitions of the 4 MiB input. The pipeline rejects a 16 MiB file if any quarter differs. The unique image used for decoding is 4,194,304 bytes.

## Reproduction procedure

The repository's `scripts/reproduce_from_raw.py` performs the following bounded operations:

1. Hash and size-check the raw input. For a 16 MiB probe, verify all four 4 MiB quarters are byte-identical.
2. Copy the boot block and three known init-area segments from their validated raw ranges.
3. Decode the boot-init LZDEC3 stream to its declared output length.
4. Build a temporary C11 helper from `scripts/vendor/spreadtrum_lzma_sprd.c` in the system temporary directory.
5. Decode the 856-chunk user CAPN container, the 317-chunk rSso resource CAPN container, and the single IMAG kernel LZMA-SPRD block.
6. Extract the 128-byte keymap slice from the decoded kernel image.
7. Verify every output's exact size and SHA-256 against `extracted/manifest.txt`.
8. Optionally compare each generated output byte-for-byte with a separate private extraction directory using `--verify-against`.

The LZMA-SPRD helper is adapted from `ilyakurdyukov/spreadtrum_flash/fphelper/lzmadec.h`, with source provenance and the upstream Unlicense retained separately in `scripts/vendor/UNLICENSE`. It is not part of the repository's GPL-3.0-or-later scope. See `REFERENCES.md` [R1, R18] and `LICENSE-GUIDE.md`.

## Reproduction commands

Run from a clean checkout with Python 3.10+ and a C11 compiler (GCC or Clang). Keep input and output paths outside the repository:

```bash
python scripts/reproduce_from_raw.py /path/to/flash-4MiB.bin \
  --output-dir /path/outside/repository/mixx-images-4m \
  --verify-against /path/to/private/decompressed-images

python scripts/reproduce_from_raw.py /path/to/flash-16MiB.bin \
  --output-dir /path/outside/repository/mixx-images-16m \
  --verify-against /path/to/private/decompressed-images

python scripts/analyze_raw_flash.py /path/to/flash-4MiB.bin \
  --output-dir /path/outside/repository/mixx-raw-analysis

python scripts/verify_release.py --repo . \
  --images-dir /path/outside/repository/mixx-images-4m
```

## Output verification

Both raw input sizes reproduced the same nine outputs. Each output passed its pinned size and SHA-256 check and also matched the previously supplied private extraction byte-for-byte.

| Output | Bytes | SHA-256 |
|---|---:|---|
| `ps.bin` | 272,752 | `887d650403a8b78b1f0f3610c3f1399eb343a1a4979cbbcd94ff237c345696e2` |
| `kern.bin` | 699,392 | `c24c29a4ad9121e9f7b36726fd49b77cbfdfc7c6fcf972773f585ac8fff5c10f` |
| `user.bin` | 3,504,272 | `9db208b65951364e602f2fdfc7b414aa02ed65c402f75ebe2fa0dc61b88a139e` |
| `rsrc.bin` | 1,296,724 | `f4759aee0f33a886c57ea0037a9e926d015556ccba59ba71ecef866dfdf0e77b` |
| `keymap.bin` | 128 | `c49210bce1a1d990ae4fb3bd1914e31468de17f3ab5263b14dc4ed761095913d` |
| `init_04000000.bin` | 16 | `7be69ff4474bce28a45592eaf071200519b0eb28bbf51ebde752a1339fe913d8` |
| `init_040b0000.bin` | 24,108 | `81e7a6ae25dc9f7b91a3bacc30210ca2dd3248c43556154934fadce694871f4f` |
| `init_042e4a2c.bin` | 50,796 | `3ffb2a8f22c0080e3c325e7a39343527ee31cb413aaae5cc56ecdffa5b4b9841` |
| `init_40000000.bin` | 1,512 | `e70186f08798e6c7f17fe75e2db3a3feeaa0c18e970d821fce056af118dcf70f` |

## Raw-derived dataset regeneration

`scripts/analyze_raw_flash.py` regenerated the following privacy-minimized outputs from the 4 MiB raw input:

- `compression_chunks.csv`: 1,173 rows (856 user and 317 rSso). The file records the CAPN-relative offsets, decoder input, four range-coder initialization bytes, compressed-payload offset, declared output size and chunk end.
- `raw_flash_metadata.csv`: raw input size and hashes, with mirror status.
- `raw_flash_markers.csv`: selected structural marker observations at known offsets.
- `fat12_bpb.json`: FAT12 BPB geometry only; no root directory entries or user filenames are read or emitted.
- `raw_flash_analysis.json`: aggregate counts, checks and privacy notes.

The regenerated `compression_chunks.csv` was byte-identical to the checked-in generated file. The raw parser does not regenerate the interpretive ADI/MMIO, interrupt, device-registry, RTOS or LCD candidate tables. Those still require separately reviewed evidence extraction.

## Validation environment and tests

- Python: 3.13.5
- C compiler: GCC 14.2.0
- Python syntax compilation: passed
- Python unit tests: 7 passed
- C11 helper syntax check with `-Wall -Wextra`: passed
- Full 4 MiB extraction: 9/9 outputs matched
- Full 16 MiB mirror extraction: 9/9 outputs matched
- Public package verifier: passed (all 18 CSVs at baseline, plus generated raw-analysis CSVs; 619 MMIO candidate rows and 48 interrupt-name table slots retained)

The generated binary images and raw dumps were stored outside the repository and are not included in the public package.

## Scope and limitations

This report demonstrates reproducibility of the nine image/segment outputs and selected raw-derived datasets for this exact raw image. It does not make the firmware source code available, validate every peripheral's silicon semantics, prove the exact NOR package marking, establish the historical RTOS license, or provide legal clearance for redistributing every firmware-derived fact. ADI/MMIO, interrupt, device-registry, RTOS and LCD interpretations remain candidates pending independent embedded-systems review. The repository should remain labelled **Research Draft**.
