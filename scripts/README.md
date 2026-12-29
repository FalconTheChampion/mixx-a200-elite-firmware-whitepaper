<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Supported analysis scripts

All input dumps and generated firmware outputs must remain outside this repository. Do not add raw dumps, decompressed images, filesystem contents, NV payloads or personal device data to Git.

## Supported scripts

- `reproduce_from_raw.py`: reproduce the nine image/segment outputs from a 4 MiB raw dump or a 16 MiB probe consisting of four identical 4 MiB quarters. Requires Python 3.10+ and a C11 compiler (`gcc` or `clang`). The decoder is built in a temporary directory and removed after the run.
- `analyze_raw_flash.py`: regenerate the raw CAPN chunk index, selected marker observations, input hashes and FAT12 BPB summary. It never exports root-directory entries or user-file content.
- `verify_release.py`: validate the private-image manifest and public-package hygiene.
- `legacy-exploratory/`: historical scripts retained for provenance. They are not part of the supported reproducible pipeline.

## Example

```bash
python scripts/reproduce_from_raw.py /path/to/flash-4MiB.bin \
  --output-dir /path/outside/repository/mixx-private-images

python scripts/analyze_raw_flash.py /path/to/flash-4MiB.bin \
  --output-dir /path/outside/repository/mixx-raw-analysis

python scripts/verify_release.py --repo . \
  --images-dir /path/outside/repository/mixx-private-images
```

Use `--verify-against /path/to/existing-private-images` with the reproducer to compare all nine outputs byte-for-byte against a prior private extraction.

## Licensing

The Python scripts in this directory are GPL-3.0-or-later except for the separately licensed `vendor/spreadtrum_lzma_sprd.c` decoder adaptation, which is marked Unlicense and accompanied by `vendor/UNLICENSE`. See the root `LICENSE-GUIDE.md` and `THIRD_PARTY_NOTICES.md`.
