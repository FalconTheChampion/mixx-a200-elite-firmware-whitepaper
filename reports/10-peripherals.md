# 10 — Peripherals

A survey of peripheral-related labels and address candidates reported by the
earlier static analysis. Register references: `data/mmio_address_candidates.csv`;
device registry: `data/device_registry_candidates.csv`. The archives audited
here do not include the raw flash dumps, so the findings below are not
independently reproduced. IRQ numbers used in older notes are table ordinals
unless a separate hardware mapping is demonstrated; do not treat them as
confirmed silicon IRQ numbers.

## NOR flash — SFC (`0x88002000`)

* JEDEC-probed chip: **GigaDevice `0xC86016`** (GD25Q16 family), 4 MiB.
* Driver parses CFI-ish fields (`+0x24/+0x28/+0x30/+0x38/+0x3C/+0x40`) into
  a per-chip struct at RAM `0x043703F8` (stride 0x24), and issues
  command sequences through the `0x88002010`/`0x88002080` command ports.
* The 24-chip support table (flash `0x64`) covers GigaDevice, Macronix,
  Winbond, Fudan, ESMT, AMIC parts with two register layouts
  (`0x380`, `0x3B4`) — `data/flash_chips_supported.csv`.
* The earlier analysis reported 4 MiB wrapping in the 16 MiB probe. The raw
  probe was not supplied for this audit, so that observation remains reported
  rather than independently verified here.

## UART (`0x81021000+`)

* 3 controllers. Baud divisor = `speed_class << 11` with speed classes
  chosen from the PLL clock (< 133 MHz → 3, < 156 MHz → 4, else 5) —
  driver at FDL1 `0x1F94A`.
* Control words observed: `0x00A0744F`, `0x00A0202A`, `0x00501015`
  (parity/stop/flow bits per mode).
* UART0 doubles as the **BSL download** and debug-log port (assert dump
  shell with read/write memory commands).

## USB device (`0x8C000240+`)

* Bulk endpoints `ep1-bulk … ep4-bulk` (strings in FDL1).
* Download-mode enumeration `VID_1782 & PID_4D00` (from the phone's
  original dump logs) — the classic Spreadtrum BSL USB identity.
* Used by `spd_dump`-class host tools for full-flash read/write.

## GPIO / pinmux

* Banks at `0x82003000+` (set/clear data style), direction/pull through
  the PIN module; pinmux table at flash `0x2FFCC` (ends `0x3048C`),
  applied by `0x13DF0`/`0x13E28` at boot.
* Backlight-on-GPIO helper: `GPIO_LCDBackLight_Power` (kern).
* 96+ pins configured; the keymap (`keymap.bin`, boot key CENTER `0x0D`,
  SD-boot combo LEFT+UP+…) is matrix-scanned by the KPD controller
  (IRQ 12).

## EIC (`0x8A0010A0`)

* 2 banks × 8 lines; per-line enable/status/ack; handler table in RAM.
* Sources include headset-insert and the "EIC debounce" GPIO lines
  (`TB_GPIO_EICDBC_INT`).

## ADC — SADC (`0x82000000`)

* Sigma-delta ADC with channel-select/data/status registers (chapter 07).
* 198/220 call sites (the two hottest functions in FDL1): battery voltage,
  thermistors, charger current, and the **boot-strap** reading that
  selects download vs. normal boot.

## Display — LCDC + LCM

* Ten supported panels (`data/lcd_panels.csv`), panel ID probed then
  matched against init tables in RAM (`0x0409C5B0–0x0409C958`).
* Product line reports 240×320 (`CUSTOMER_…_240X320`).
* Async/sync operation semaphores (`LCDC OPERATION SEMAPHORE`,
  `LCD ASYNC OPERATION SEMAPHORE` strings, kern).

## Audio

* Voiceband codec (VBC, IRQ 33) + Spreadtrum codec task
  (`_SPRD_CODEC_TASK`, `_SPRD_CODEC_SM_TIMER/EVENT`,
  `_SPRD_CODEC_PGA_ADJ_TIMER/MUTEX`) in FDL1; audio HAL task
  (`Q_AUDIO_HAL_TASK`, `AUDIO_HAL_TASK`, `_WAIT_DSP_EVENT`) in the kernel;
  "CLONE_CODEC" in user.bin (the MMI-side codec abstraction).
* Audio path profiles in NV: `Headset / Handset / Handsfree / MP4HFTR /
  Record / EQ_*` with per-path gain tables (chapter 13).
* MIDI (IRQ 42) and FM radio (IRQ 43) blocks exist; `#!AMR` ringtone
  found in ps init data.

## Compression engines — LZMA ×2, ZIP ×2

See chapter 05 for the full register model of the LZMA engine and the
stream format. The ZIP engines implement the `lzdec2`/`lzdec3` deflate
variants (the boot-init blob is `lzdec3`).

## Timers / watchdog

* 6 OS timers (`TB_TIMER0–5`), backup timer `TMRBK`, system counter
  `SYSCOUNT` (64-bit @ `0x81000024/28`), PWM block.
* Two watchdogs: ARM-side (`0x83000000`) and charger-side (`CHGRWDG` on
  the analog die). Both feed the reset path; the assert shell prints
  `WatchdogReset:` with a date stamp.

## Storage cards — SDIO0 (reported table slot 39; mapping unverified)

* SD-card interface; the sdboot community ecosystem uses it to boot
  alternative payloads from card, gated by the SD-boot key combo.

## Connectivity

* GPRS modem with AT command channel (IDU "IDUA" registry at
  `0x04346530`), WAP browser (BRW_* strings), MMS.
* Bluetooth is suggested by connectivity-related firmware/NV context.
  Personal paired-device records have been deliberately excluded. The exact
  controller topology and transport path are not established by this audit.
