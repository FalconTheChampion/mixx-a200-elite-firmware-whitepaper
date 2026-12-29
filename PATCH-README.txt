MIXX A200 Elite — Raw Image Audit Corrections
================================================

This ZIP contains replacement text/CSV files for the existing local repository.
It does not contain firmware dumps, decompressed firmware images, NV payloads,
user files, private identifiers, Git metadata, or commits.

Apply it manually in your local working copy:

PowerShell:
  $Repo = "$HOME\Documents\GitHub\mixx-a200-elite-firmware-whitepaper"
  $Patch = "$HOME\Downloads\mixx-a200-elite-firmware-whitepaper-raw-audit-patch.zip"
  Expand-Archive -LiteralPath $Patch -DestinationPath $Repo -Force
  Set-Location $Repo
  git status --short
  git diff --stat

Inspect all changes before staging or committing. Do not commit or push until you
have reviewed the updated reports and CSVs. The patch does not run Git commands.

Main corrections:
- Independently verified 4 MiB raw dump and 16 MiB fourfold mirror.
- Validated all 1,173 CAPN chunk offsets and recorded header fields against raw bytes.
- Corrected the flash layout to non-overlapping block/payload/directory ranges.
- Corrected the 24-entry NOR parameter-table CSV (32-byte record stride).
- Corrected the JEDEC C8-60-16 part-family description to GD25LQ32 family candidate.
- Corrected the FAT12 BPB start and geometry.
- Reclassified NV/tail regions conservatively and kept all payload/user data private.
- Updated validation records and references.

Important limitation:
This patch does not regenerate the decompressed firmware using fphelper/LZMA-SPRD.
The raw chunk offsets and metadata are validated, but a clean raw-to-output decoding
run remains a future reproducibility task. The repository must remain a Research Draft.
