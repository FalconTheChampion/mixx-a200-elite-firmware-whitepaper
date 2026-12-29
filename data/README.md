# Research datasets

The files in this directory are supporting evidence for the MIXX A200 Elite firmware whitepaper.

They are research observations and interpretations, not vendor specifications. Read each file's status and confidence fields together with the corresponding report chapter.

Raw firmware dumps, decompressed firmware images, raw NV payloads, user-volume directory entries and personal data are intentionally excluded.

## Dataset index

| File | Contents | Evidence status / caveat |
|---|---|---|
| `flash_layout.csv` | Flash regions | Ranges checked against the supplied raw image; NV-like regions remain provisional |
| `stone_image_structure.csv` | Container markers, headers and offsets | Major DRPS/CAPN offsets checked against raw bytes |
| `compression_chunks.csv` | 1,173 user/resource chunk records | Raw offset and header fields checked |
| `flash_chips_supported.csv` | NOR parameter-table records | Raw records decoded; selected JEDEC identifier interpreted |
| `build_info.csv` | Build and board descriptors | Some platform interpretation remains tentative |
| `fat_volume_summary.csv` | FAT12 geometry summary | BPB geometry and signature verified; no user files included |
| `fat12_bpb.json` | Privacy-minimized BPB fields | Geometry only; excludes directory entries and user files |
| `raw_flash_metadata.csv` | Input size and hashes | File metadata and mirror facts only |
| `raw_flash_analysis.json` | Aggregate raw-layout observations | No raw payloads or user data |
| `raw_flash_markers.csv` | Selected marker observations | Marker matches do not prove surrounding semantics |
| `nv_region_summary.csv` | NV/configuration candidate regions | Item schemas and copy relationships remain unresolved |
| `memory_map.csv` | Reported memory ranges | Not a verified silicon address map |
| `mmio_address_candidates.csv` | Address-like constants | Not necessarily registers or live MMIO accesses |
| `system_window_candidates.csv` | System-window references | Full ADI/PMIC interpretation remains unconfirmed |
| `device_registry_candidates.csv` | Candidate device/module records | Parent and ISR semantics require corroboration |
| `irq_name_table.csv` | Interrupt-name table slots | Slots are not confirmed silicon IRQ numbers |
| `boot_init_segments_provisional.csv` | Init-segment interpretation | Table semantics remain provisional |
| `lcd_panels.csv` | LCD/controller identifiers | Not proof of the physical panel fitted |
| `clock_tree.csv` | Clock names and calculated frequencies | Not runtime frequency measurements |
| `bsl_protocol.csv` | BSL command/state observations | Static interpretation, not protocol conformance testing |
| `rtos_name_candidates.csv` | Selected RTOS-like names | Not confirmed runtime object instances |
| `string_evidence.csv` | Selected short technical strings | Complete firmware string inventories are excluded |

## Interpretation

A dataset entry should be treated according to its evidence level. For example, an address found in a literal pool is an address candidate, not automatically a confirmed peripheral register.

The raw-image validation findings and integrity checks are documented in `../audit/validation-report.md`.

## Privacy and publication minimization

The public research archive excludes raw NV records, complete firmware string inventories, user-volume filenames, directory entries, file contents and paired-device artifacts.

Do not interpret the absence of these materials as proof that the original firmware contained no personal or device-specific information.
