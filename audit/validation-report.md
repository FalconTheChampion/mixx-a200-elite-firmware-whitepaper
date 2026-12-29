# Validation report

Audit date: 30 December 2026

## Input archive hashes

- Public analysis archive: `42f57744044e14018ebc6aef37e41a359f2a185cccc79c9c5def6f3fee52df24`
- Private decompressed-image archive: `afa58b8927d1ed0b3e56a180251ab042306b4ea0e84b382dfae7e74cd3450bb5`

## Checks performed

- Inspected the complete ZIP entry lists for both archives.
- Extracted the private archive in a temporary audit workspace.
- Recomputed SHA-256 for all nine private binary image/segment files.
- Compared each hash with `extracted/manifest.txt`; all nine matched.
- Compared the public and private `compression_chunks.csv`; both are byte-identical (SHA-256 `f775706f9b8eeb888e895075de981eb30b03045947eb613036dbd19e073f52af`).
- Parsed the public CSV files and inspected representative rows and fields.
- Checked the original scripts for hard-coded temporary workspace paths.
- Reviewed technical claims, license attribution and obvious personal-data disclosures.

## Not checked / unavailable

- The original raw 4 MiB flash dump and 16 MiB probe were not present in either uploaded archive.
- No fresh decompression was run from raw flash.
- No runtime tests, hardware bus traces, silicon register manual or OEM flash datasheet were available.
- No legal opinion was obtained.

## Result

The decompressed files match the supplied SHA-256 manifest, and the duplicated chunk inventory is consistent between the two archives. Several original public datasets and claims were nevertheless overbroad or malformed; see chapter 18 for the changes and remaining blockers. This package should be treated as a cleaned-up research draft, not as legally cleared or technically complete.
