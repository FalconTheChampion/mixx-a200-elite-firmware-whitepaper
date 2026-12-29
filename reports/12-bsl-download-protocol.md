# 12 — BSL Download Protocol

The BSL (Bootdownloader) observations below are a static interpretation of the FDL1 code in the earlier analysis, cross-checked at a high level against public Spreadtrum tools [R1, R4–R5]. They are not a protocol specification and have not been validated with a packet capture in this audit. This chapter documents the
implementation recovered from FDL1's disassembly (state machine at
`0x13C76`, helpers at `0x13BD2` (send), `0x13C16` (recv, 0x40-byte
frames), `0x13D56` (data write), `0x13D48` (state), `0x2CF60` (exec)).

## Transport

* **UART**: auto-baud; host sends sync bytes; the state machine polls a
  byte-read helper (`0x2D5EC`) waiting for `0x7E`.
* **USB**: device mode `VID_1782 & PID_4D00`, bulk endpoints
  `ep1-bulk … ep4-bulk` (strings in FDL1); packet framing identical.

## Framing

* Sync byte `0x7E` (polled in a loop at `0x13CA4`).
* Packet headers of `0x40` bytes are read into stack buffers
  (`bl 0x13C16` with `r1 = 0x40`).
* Responses are written back with length `0x22`/`0x26` (CONNECT reply
  carries the 0x22-byte version blob sourced from flash `0x2FD10` —
  "Spreadtrum Boot Block version 3.0" + build info).

## State machine (recovered from `0x13C76`)

| State | BSL command | Behavior |
|---|---|---|
| 0 | `CONNECT` (0x00) | copy version blob into context `+4`, send 0x26-byte reply, then 0x40-byte packet read; status `0x80` = OK, `0x82` = error |
| 1 | `START_DATA` (0x01) | takes **dest address** (`[ctx+4]`) and **size** (`[ctx+8]`) — used to stage FDL2/kernel into PSRAM `0x0414DC00` |
| 2/3 | `MID_DATA` (0x02) | payload handler `0x13D56` writes bytes to the staged region |
| 4 | `END_DATA`/`EXEC` (0x04) | jumps to the staged image entry via `0x2CF60` (IRQs off, branch) — this is how a host flashes: download FDL2, EXEC, then FDL2 receives the real firmware and writes flash via SFC |

A failure at any step calls the assert loop (`0x143A`) after reporting
status `0x82`/`0x8B`.

## Version exchange

The CONNECT reply embeds:
* the banner `Spreadtrum Boot Block version 3.0`
* build date (FDL1 area shows `May 30 2013`)
* chip/board identification used by host tools (e.g. `spd_dump`) to adapt.

## Host-side tooling (open source)

* [ilyakurdyukov/spreadtrum_flash](https://github.com/ilyakurdyukov/spreadtrum_flash)
  (`spd_dump`) — read/write/erase over BSL with a custom FDL; this is what
  produced the analyzed dump (`nor_fdl1.bin`, `VID_1782&PID_4D00`).
* [fxsheep/sharkalaka](https://github.com/fxsheep/sharkalaka),
  [kagaimiq/sprdproto](https://github.com/kagaimiq/sprdproto) — protocol
  peers.
* [Luxferre/UniFlash](https://gitlab.com/Luxferre/UniFlash) — feature-phone
  flash reader/writer.

## Security-relevant observations

The prior disassembly suggests a download/execute state machine. That observation alone does not establish the absence of authentication, cryptographic checks in immutable BootROM, physical-presence requirements, or write-protection conditions. The host-side projects document their own supported workflows [R1, R4–R5]; they are not substitutes for a controlled security test on this exact handset.


The sources cited here describe related protocol tooling and other chipset targets. They should not be read as proof that every command, endpoint or state transition is identical on the MIXX A200 Elite.
