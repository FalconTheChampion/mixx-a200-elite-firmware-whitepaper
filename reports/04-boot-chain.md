# 04 — Boot Chain

## Overview

```
ARM core reset
   │  (vectors at 0x00000000 — NOR window / remapped IRAM)
   ▼
FDL1  "Spreadtrum Boot Block v3.0"   [flash 0x0–0x42970]
   │  XIP from NOR (also copied to IRAM 0x00400000 which is remapped to 0)
   │  1. stack setup for SVC/IRQ/ABT/UND/FIQ modes
   │  2. chip detection (0x205003FC + ADC strap at 0x82001000/04)
   │  3. GPIO/pinmux init (table @0x2FFCC), boot-mode ADC read
   │  4. init segments (copy / lzdec3-HW-decompress / zero)  ← table @0x554
   │  5. UART + USB (BSL) bring-up, DSP mailbox boot command
   ▼
kernel (IMAG block → kern.bin) loaded to PSRAM ~0x04000100, entry ~0x04000100
   │  ARM-mode entry stub, then Thumb C code
   │  RTOS = ThreadX; brings up protocol stack, BML partitions, DSP
   ▼
application (user block → user.bin) — MMI/UI, loaded in PSRAM above kernel
   │
   └── resources (rsrc.bin) mounted for menus/strings/images/tones
```

## Reset path (recovered from disassembly)

The vector table at flash `0x0` contains eight `LDR PC, [PC, #0x18]` stubs
whose targets live at `0x20`: reset → `0x2B960`, with the IRQ/undefined/etc.
handlers around `0x2BA50–0x2BEA0`. The reset handler:

1. reads two MMIO registers (analog-die ID / PLL status) and stores the
   boot-strap state;
2. installs stacks for all ARM modes (`0x2B824`, stack tops from the
   descriptor block at `0x2DD40`);
3. drops into the C runtime scatter initialization (the
   `__main` stub at `0x518` walks the init table at RAM `0x004027CC`
   — note this equals flash offset `0x27CC`, proving the **IRAM base is
   `0x00400000` and the running image is the flash image copied there**);
4. `main()` at `0x13234` runs the board bring-up:
   `bl 0x4B8A` (chip detect) → `bl 0x4D3C` (normal-boot path: ADC
   boot-strap, GPIO table apply, flag clear) → `bl 0x4BD6` (always 0) →
   `bl 0x1C63C` (system services: DSP mail + UART baud) → tail call.

The **download-mode** entry (`0x4D14` → BSL loop at `0x13C76`) is reached
when the boot ROM / strap selects it (USB `VID_1782&PID_4D00` enumeration).

## The init-segment table (flash `0x554`)

The earlier analysis recorded a seven-entry init-segment interpretation. The old CSV was malformed and has been replaced by `data/boot_init_segments_provisional.csv`. The raw 4 MiB dump is now available, but this follow-up has not yet independently resolved the init-table code path and every row remains provisional:

| # | src (flash) | dst | len | op |
|---|---|---|---|---|
| 0 | `0x42970` | `0x04000000` | 0x10 | copy — 16-byte **vector stub** to PSRAM base |
| 1 | `0x42980` | `0x040B0000` | 0x5E2C | copy — 24 KiB kernel head |
| 2 | `0x487AC` | `0x042E4A2C` | 0xC66C | **lzdec3** — HW-deflate blob → FDL1 runtime data (LCD tables, FAT config, keymap…) |
| 3 | `0x4D048` | `0x40000000` | 0x5E8 | copy — DSP mailbox image |
| 4 | `0x4D048` | `0x042F1098` | 0x98C7C | zero — .bss |
| 5 | `0x4D630` | `0x400005E8` | 0x10D4 | zero |
| 6 | `0x4D630` | `0x40002000` | 0x8000 | zero — DSP window |

Operation IDs: `0x5B8` = memcpy, `0x55C` = lzdec3 (ZIP HW engine), `0x5E0` =
memset-0. The decompressed `lzdec3` blob (50,796 B) contains the
**LCD panel init sequences**, the **FAT configuration**, the **keypad
keymap** and the runtime GPIO tables — recovered as `init_042e4a2c.bin`.

## Raw-to-image reproduction checks

The raw ranges used for `ps.bin`, `init_04000000.bin`, `init_040b0000.bin` and `init_40000000.bin` match the private outputs byte-for-byte. The LZDEC3 payload at `0x487AC` through `0x4D048` produces `init_042e4a2c.bin` (50,796 bytes), matching its SHA-256 manifest entry. The extracted `keymap.bin` is 128 bytes at `kern.bin + 0x99CCC`; that slice also matches the private manifest. The validation procedure and its measured results are documented in `../audit/validation-report.md` and chapter 05.

## Kernel hand-off

* The prior analysis reports that the `IMAG` block metadata declares an uncompressed size of `0xAAC00`, which is 699,392 bytes and matches the supplied `kern.bin` length.
* FDL1's loader state machine (BSL, chapter 12) is reused for the normal
  boot: state 1 (`START_DATA`) stages the image, state 4 (`EXEC`) jumps
  through `0x2CF60` which disables IRQs and branches to the entry address.
* The first bytes of `kern.bin` are ARM-mode (`PUSH {r4,lr}`,
  `MSR CPSR_c #0xD3`, …) — a small entry shim before the Thumb C kernel.

## DSP boot

FDL1 writes a boot command to the **DSP mailbox at `0x400005E8`**
(function `0x1FCBE`): fields `(0, 3, 0, 1, 7, 2, 2)` and a command word
`0x90000000` at `+0`. The ARM7 DSP then boots from its code partition
("BML DSP Code Partition") with its memory windows at `0x08000000` /
`0x08500000`.

## Boot modes

* **Normal boot**: strap ADC reading selects normal path; kernel runs.
* **Download mode (BSL)**: USB `VID_1782&PID_4D00` or UART break —
  FDL1 stays in the BSL command loop (chapter 12).
* **SD-boot**: prior notes associate selected keymap values with an SD-boot option. The combination is incomplete/ambiguous in the report and is not reproduced as a user instruction; it needs a source-level recheck before publication as a definitive mapping.


The distinction between a BootROM reset path, FDL1, FDL2 and the later operating-system image matters: a dump of external NOR does not include the immutable BootROM. Claims about checks performed in BootROM therefore cannot be settled from this image alone.
