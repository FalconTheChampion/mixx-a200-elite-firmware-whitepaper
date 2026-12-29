# 02 — Device and SoC: SC6531 Family

## Identification method

The raw 4 MiB image is now available and independently confirms the boot-image marker, code and device-table regions described by the earlier analysis. The reported SC6531-family identity is supported by the device/module table's `SC6531` label and a candidate code path comparing chip-ID value `0x65310001` at `0x205003FC`. The exact silicon stepping and vendor interpretation still require primary documentation.

The reported chip-ID mapping is `0x65310000` → SC6531 and `0x65310001` → SC6531DA. Treat that mapping as a finding of the original analysis, not a vendor-confirmed specification. No SC6531DA datasheet or vendor register manual was supplied.

## CPU instruction-set evidence

The boot image reportedly begins with ARM exception-vector style instructions and contains ARM/Thumb code patterns. This supports an ARM-family execution environment. The current evidence does **not** justify naming a specific CPU core model with confidence. A core such as ARM926EJ-S should be treated only as a hypothesis until corroborated by a silicon manual, instruction-feature tests, or runtime identification.

Related community projects targeting SC6530/SC6531 devices, such as FPDoom, provide additional platform context [R14], but do not substitute for vendor documentation. The presence of a separate DSP/ARM7-related subsystem is suggested by mailbox references, module labels and DSP-related strings. Its precise microarchitecture, memory protection model and execution topology are not established by the available artifacts.

## Clock and memory observations

`data/clock_tree.csv` and `data/memory_map.csv` preserve reported names, constants and candidate ranges. Frequencies calculated from constants are not the same as measured operating frequencies. Similarly, a memory-map descriptor is not proof that every mapped region is populated or accessible on the retail board.

The prior analysis reports a 4 MiB PSRAM region beginning at `0x04000000` and a 256 KiB IRAM region around `0x00400000`; these values should be checked against a primary SoC reference manual before using them for hardware work.

## Peripheral inventory

The boot/module strings and table records name typical feature-phone blocks, including UART, I²C, SPI, GPIO, external interrupts, keypad, audio, display, USB, SDIO, timers, watchdog and compression modules. See `data/device_registry_candidates.csv`.

The presence of a module name does not prove that the corresponding peripheral is bonded out, enabled in this handset, or implemented at a specific register address. A table may contain entries for a chip family or build configuration rather than this exact board revision.

## NOR chip identification

The raw `HGAM.CFS` record at `0x468` contains the three JEDEC bytes `C8-60-16` and a configured capacity field of `0x00400000` (4 MiB). The NOR parameter table at `0x60` contains a matching entry. U-Boot's SPI NOR ID table maps `0xC86016` to the GD25LQ32 family [R16], and GigaDevice identifies GD25LQ32D as a 32-Mbit device [R15]. The earlier `GD25Q16CS` label was incorrect. The raw identifier does not determine the exact suffix, package or physical marking, so the repository now says **GD25LQ32 family candidate**, not an exact part number.

## Display configurations

Ten panel/controller identifiers are listed in `data/lcd_panels.csv`. They are treated as firmware-supported configuration candidates, not proof that ten distinct panels were tested on the handset. The build token contains `240X320`; that token alone does not confirm the physical panel's timing, color depth or bus interface.

## Confidence summary

- **Higher confidence:** the raw 4 MiB file and four repeated 4 MiB quarters in the 16 MiB probe were verified; the `C8-60-16`/4 MiB flash descriptor and major container/chunk metadata are present in raw bytes.
- **Moderate confidence:** SC6531DA identity and the described memory/peripheral architecture, based on the previous raw-image analysis.
- **Open:** exact CPU core, full DSP architecture, flash suffix, peripheral bonding and board-specific electrical behavior.
