# 13 — NV Regions and User-Volume Findings

## Scope and privacy handling

The prior analysis reported non-volatile configuration/calibration areas in the tail of the flash image and a FAT12-like user volume. The old `nv_items.csv` included raw hexadecimal record data and numerous false-positive records caused by scanning through erased gaps. The old FAT listing also disclosed device-specific filenames, dates and file metadata. Both detailed tables have been removed from the public package.

No IMEI, IMSI, ICCID, phone number, contact, message, paired-device name, Wi-Fi credential, user file content or raw NV payload is intentionally reproduced in this release.

## NV region summary

`data/nv_region_summary.csv` now records two raw-verified, non-erased candidate spans (`0x3A8000–0x3D0000` and `0x3D0000–0x3E5000`) plus a separate unclassified tail area (`0x3E5000–0x3EC3D6`). These are range classifications only; no item-level parsing was done in this pass, and no byte-for-byte backup relationship is claimed. The record parser must validate each record's length, bounds, duplicate ID fields and checksum before any item-level dataset is released.

The previous analysis noted audio, charging, calibration and network-profile configuration strings. Specific APNs, IP addresses, URLs, service numbers and other configuration values have been omitted because they are unnecessary to explain the storage architecture and may be device- or region-specific.

## FAT-like user volume

The raw dump contains a FAT12 BPB beginning at `0x3EC3D6` (three bytes before the earlier reported offset). It has a valid `EB 3C 90` jump, `SPRD` OEM field and `0x55AA` boot signature. The BPB declares 512-byte sectors, one sector per cluster, one reserved sector, one FAT, 512 root entries, one sector per FAT and 154 total sectors. This yields a 78,848-byte volume ending at `0x3FF7D6`. The geometry is now recorded in `data/fat_volume_summary.csv`.

The original directory-entry table remains removed. No filenames, timestamps, file contents or personal records are published. The BPB is validated, but full directory and file-chain integrity has not been tested in this report.

## Keymap

The private image archive contains a 128-byte `keymap.bin`, whose hash is recorded in the private-image manifest. This public report does not publish inferred boot-key sequences. The keymap requires an explicit format parser and board-level verification before individual key values can be treated as user-facing facts.

## Forensic handling recommendations

- Keep the raw dump and decompressed images private unless redistribution rights are confirmed.
- Never publish identifiers or personal records from the NV/user-volume areas.
- If sharing a sanitized dataset, document the exact redaction process and preserve original evidence hashes privately.
- Do not infer ownership or identity from carrier provisioning, filenames or device configuration strings.
