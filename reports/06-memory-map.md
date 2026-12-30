# 06 — Memory Map

The ranges below are **reported by the earlier static analysis** of the FDL1
descriptor table, boot-init data and address references. The follow-up audit included the original 4 MiB raw flash image and 16 MiB probe. Their hashes and fourfold mirror relationship were verified, and the extracted-image hashes were checked. However, the address analysis was not independently re-run in this audit. Treat ranges and aliases as
research candidates until a clean-room parser or runtime evidence confirms them.
`data/memory_map.csv` is a normalized transcription of the earlier report.

## Physical regions

| Region | Range | Size | Notes |
|---|---|---|---|
| NOR flash | `0x00000000–0x00400000` | 4 MiB | reported XIP window; the supplied 16 MiB probe was verified as four byte-identical copies of the 4 MiB image |
| IRAM | `0x00400000–0x00440000` | 256 KiB | remapped to `0x0` at boot; FDL1 executes here (scatter table @`0x004027CC` = flash `0x27CC`) |
| Boot SRAM | `0x01000000–0x01001000` | 4 KiB | BootROM handoff flags (`0x10000FDA` boot flag, `0x10000FE0` state) |
| PSRAM | `0x04000000–0x04400000` | 4 MiB | kernel @ `~0x04000100`, app above, FDL1 data `0x042E4A2C+` |
| — hole | `0x043C0000–0x043CB000` | 44 KiB | reserved |
| DSP window 1 | `0x08000000–0x08500000` | 5 MiB | maps physical `0x043CB000` |
| DSP window 2 | `0x08500000–0x08900000` | 4 MiB | maps physical `0x40002000` |
| DSP mailbox | `0x40000000–0x40003000` | 12 KiB | boot mail @`0x400005E8`, control @`0x40002000` |
| AHB/INTC | `0x20500000–0x20501000` | 4 KiB | IRQ controller + chip ID |
| Peripherals | `0x80000000+` | — | see chapter 07 |

## PSRAM layout (boot-time)

```
0x04000000  16-byte vector stub        (init seg 0)
0x04000100  kern.bin (entry)           (IMAG block, 699 KiB)
0x040B0000  kernel head / data         (init seg 1, 24 KiB)
   …       application (user.bin)      loaded by kernel
0x042E4A2C  FDL1 runtime data          (init seg 2, lzdec3 blob, 50 KiB)
0x042E50A4  chip-info struct           (chip id, ADC strap result)
0x042E6590  LZMA driver context
0x04317418  BSL state context
0x04346530  IDU/audio module registry  ("IDUA" magic)
0x0436FE68  system service context
0x042F1098  .bss zero range            (0x98C7C bytes)
0x043C0000  reserved hole → DSP window 1 physical base
```

## Notable fixed addresses in code

| Address | Meaning |
|---|---|
| `0x0414DC00` | FDL2/kernel staging area used by the BSL `START_DATA` command |
| `0x04097DB4–0x04097E34` | BootROM → FDL1 handoff parameter block |
| `0x0409C5B0–0x0409C958` | LCD panel init-sequence pointers (10 panels) |
| `0x04099DCC` | keypad keymap (128 B) |
| `0x042E4BF0+` | linked-list heads for flash-chip config blobs |
| `0x04370378` | EIC handler table (2 banks × 8 lines) |
| `0x043703F8` | SFC flash-info struct array (per-chip 0x24-B records) |

## Address-space quirks

* **Reported 16 MiB probe alias**: the prior analysis said that a 16 MiB
  readback consisted of four identical copies of the 4 MiB image. The 16 MiB
  raw probe was not supplied in the archives reviewed here, so that result was
  not independently re-hashed in this audit. Constants such as `0x01A90000`,
  `0x01AD0000` and `0x01C10000` are not sufficient by themselves to establish
  the flash capacity of other products.
* **Dual IRAM addressing**: code runs with vectors at `0x0` *and* literal
  pools referencing `0x0042xxxx` — the same SRAM visible at two bases.
* **DSP windows**: `0x08000000`/`0x08500000` are *virtual* windows into
  PSRAM-backed regions, configured by the memory-map descriptors (the
  descriptor's field 3 = physical alias, field 5 = window attributes).
