# Data directory guide

Original, licensable dataset compilations are intended to be shared under CC BY-SA 4.0. This notice does not relicense firmware-derived material or third-party content where the project maintainer lacks the relevant rights; see the root `LICENSE-GUIDE.md` and `NOTICE`.

These CSVs are research indexes, not vendor specifications. The `confidence_note` or `status` field should be read before using a row. A file may preserve a value from the prior analysis without establishing its hardware meaning.

| File | Contents | Main caveat |
|---|---|---|
| `flash_layout.csv` | reported flash ranges and labels | raw dump unavailable in the audit upload; boundaries need recheck |
| `stone_image_structure.csv` | reported container marker locations | interpretation depends on the SC6531-family format and source image |
| `compression_chunks.csv` | 1,173 reported user/resource chunk rows | inventory not independently re-decompressed during this audit |
| `memory_map.csv` | reported address ranges | not a verified silicon address map |
| `mmio_address_candidates.csv` | literal-pool-derived address-like constants | not necessarily registers or live MMIO accesses |
| `system_window_candidates.csv` | selected references in the `0x8B000000` address range | the full window is not proven to be ADI/PMIC space |
| `device_registry_candidates.csv` | candidate module/device table records | parent and ISR semantics require corroboration |
| `irq_name_table.csv` | 48 ordered interrupt-name labels | `table_slot` is not confirmed silicon IRQ number |
| `boot_init_segments_provisional.csv` | seven rows transcribed from earlier report interpretation | provisional; raw flash table must be re-parsed |
| `flash_chips_supported.csv` | reported NOR-chip support table | JEDEC-to-part suffix mapping needs datasheet verification |
| `lcd_panels.csv` | reported LCD/controller identifiers | not proof of panel hardware fitted in this handset |
| `clock_tree.csv` | reported clock names/frequency calculations | firmware constants are not runtime frequency measurements |
| `build_info.csv` | short build/board descriptors | derived from earlier analysis; not all fields independently checked |
| `bsl_protocol.csv` | provisional BSL command/state notes | static interpretation; not a protocol conformance test |
| `rtos_name_candidates.csv` | short selected RTOS-like names | string tokens are not confirmed runtime object instances |
| `string_evidence.csv` | short technical strings only | complete strings exports intentionally excluded |
| `nv_region_summary.csv` | provisional broad NV area ranges | raw records and payloads intentionally excluded |
| `fat_volume_summary.csv` | one high-level user-volume observation | filenames and directory metadata intentionally excluded |

## Removed from the original draft

The previous `strings_*.csv` files, `nv_items.csv`, `fat_filesystem.csv` and broad `rtos_objects.csv` have been removed from this release. Reasons: extensive firmware-derived text, raw NV record bytes (including values that appeared to include user-specific content), user filesystem metadata, and heuristic counts that were not validated as object instances. The old `boot_init_segments.csv` was malformed and was replaced with a provisional transcription of the chapter's reported values.
