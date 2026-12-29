# 13 — NV Regions and User-Volume Findings

## Scope and privacy handling

The prior analysis reported non-volatile configuration/calibration areas in the tail of the flash image and a FAT12-like user volume. The old `nv_items.csv` included raw hexadecimal record data and numerous false-positive records caused by scanning through erased gaps. The old FAT listing also disclosed device-specific filenames, dates and file metadata. Both detailed tables have been removed from the public package.

No IMEI, IMSI, ICCID, phone number, contact, message, paired-device name, Wi-Fi credential, user file content or raw NV payload is intentionally reproduced in this release.

## NV region summary

`data/nv_region_summary.csv` preserves only broad ranges reported by the previous analysis. Those boundaries and the duplicate-copy relationships remain provisional because the original raw flash dump was not present in the audit uploads. The record parser must be redesigned to validate each record's length, bounds, duplicate ID fields and checksum before any item-level dataset is released.

The previous analysis noted audio, charging, calibration and network-profile configuration strings. Specific APNs, IP addresses, URLs, service numbers and other configuration values have been omitted because they are unnecessary to explain the storage architecture and may be device- or region-specific.

## FAT-like user volume

The prior analysis placed a FAT12-like user volume near flash offset `0x3EC3D9`, with an OEM string reported as `SPRD`. `data/fat_volume_summary.csv` records only this high-level observation. The original directory-entry table has been removed; it is not needed to establish that a user-data area was present.

No public claim is made here about the complete file tree, exact volume capacity, or filesystem integrity. These require a fresh parse of the raw flash with a standards-compliant FAT parser and comparison against the on-device volume structures.

## Keymap

The private image archive contains a 128-byte `keymap.bin`, whose hash is recorded in the private-image manifest. This public report does not publish inferred boot-key sequences. The keymap requires an explicit format parser and board-level verification before individual key values can be treated as user-facing facts.

## Forensic handling recommendations

- Keep the raw dump and decompressed images private unless redistribution rights are confirmed.
- Never publish identifiers or personal records from the NV/user-volume areas.
- If sharing a sanitized dataset, document the exact redaction process and preserve original evidence hashes privately.
- Do not infer ownership or identity from carrier provisioning, filenames or device configuration strings.
