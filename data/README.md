# Data directory guide

The CSVs are evidence indexes, not vendor specifications. Read each `status`, `confidence_note`, and the relevant report before interpreting any value. The raw dumps and decompressed firmware images are intentionally excluded from this public repository.

Original, licensable dataset compilations are intended to be shared under CC BY-SA 4.0 only where the maintainer has the rights to license them. This does not relicense firmware-derived material or third-party content; see the root `LICENSE-GUIDE.md` and `NOTICE`.

| File | Contents | Evidence status / caveat |
|---|---|---|
| `flash_layout.csv` | Non-overlapping regions of the 4 MiB raw dump | Ranges were rechecked against the uploaded raw dump; NV-like regions remain provisional |
| `stone_image_structure.csv` | Container markers, headers, tables and offsets | Major DRPS/CAPN table offsets were checked against raw bytes |
| `compression_chunks.csv` | 1,173 user/resource chunk records | All 1,173 relative offsets and all recorded header fields match raw bytes; terminal chunk spans are derived to offset-table starts |
| `flash_chips_supported.csv` | 24 NOR parameter-table records | Raw 32-byte records are decoded as raw fields; only the selected JEDEC triplet is interpreted |
| `build_info.csv` | Short build and board descriptors | Derived from raw or decompressed image evidence; some platform interpretation remains tentative |
| `fat_volume_summary.csv` | FAT12 BPB geometry only | BPB start, geometry and 0x55AA signature verified; no filenames, directory entries or file content |
| `nv_region_summary.csv` | Privacy-minimized NV/configuration candidate regions | Raw spans were rechecked, but item-level records and copy relationships are not established |
| `memory_map.csv` | Reported memory ranges | Not a verified silicon address map |
| `mmio_address_candidates.csv` | Literal-pool-derived address-like constants | Not necessarily registers or live MMIO accesses |
| `system_window_candidates.csv` | Selected references in the `0x8B000000` address range | The full window is not proven to be ADI/PMIC space |
| `device_registry_candidates.csv` | Candidate module/device table records | Parent and ISR semantics require corroboration |
| `irq_name_table.csv` | 48 ordered interrupt-name labels | `table_slot` is not confirmed silicon IRQ number |
| `boot_init_segments_provisional.csv` | Seven rows transcribed from earlier report interpretation | Raw dump is now available, but table decoding remains provisional |
| `lcd_panels.csv` | Reported LCD/controller identifiers | Not proof of panel hardware fitted in this handset |
| `clock_tree.csv` | Reported clock names/frequency calculations | Firmware constants are not runtime frequency measurements |
| `bsl_protocol.csv` | Provisional BSL command/state notes | Static interpretation; not a protocol conformance test |
| `rtos_name_candidates.csv` | Short selected RTOS-like names | String tokens are not confirmed runtime object instances |
| `string_evidence.csv` | Short technical strings only | Complete string exports intentionally excluded |

## Privacy and publication minimization

The public package excludes raw NV records, complete firmware string inventories, user-volume filenames, directory entries, file contents and paired-device artifacts. Do not add such material without a separate rights and privacy review.

## Removed from the original draft

The previous `strings_*.csv` files, `nv_items.csv`, `fat_filesystem.csv` and broad `rtos_objects.csv` were removed because they contained extensive firmware-derived text, raw configuration bytes, user filesystem metadata, and heuristic counts not validated as runtime objects.
