# 07 — Address-Reference Map (MMIO Candidates)

The earlier analysis reported 619 address-like literal-pool candidates in
`data/mmio_address_candidates.csv`, with per-image reference counts and source
offsets. A literal-pool load is evidence that code references a constant; it
does **not** by itself prove that the value is an MMIO address, that a live
read/write reaches that address, or that a proposed register meaning is
correct. The current audit did not re-run disassembly against the absent raw
dump. All bank labels and register semantics in this chapter are provisional
interpretations to be checked against instruction-level data flow and primary
hardware documentation.

## Bank summary

| Bank | Module | Evidence |
|---|---|---|
| `0x20500000–0x205003FF` | AHB bridge / IRQ controller / chip ID | IRQ enable code (`0x19Cxx–0x19Exx`), chip detect at `0x4B8A` |
| `0x40000000+` | DSP mailbox | init seg 3, FDL1 `0x1FCBE` |
| `0x81000000+` | System counter (SYST) | 64-bit free-running timer read at `0x132D4` (read-twice loop on `+0x24/+0x28`) |
| `0x81021000+` | UART0–2 | baud driver `0x1F94A` (divisor = speed-class « 11), control words `0x00A0744F`, `0x00A0202A`, `0x00501015` |
| `0x82000000+` | SADC sigma-delta ADC | channel select `+0x18`, data `+0x1C` (16-bit), status `+0x20` (bit 8/9 = ready), used by battery/thermal/strap reads (`0x109A6`, `0x10A26`) |
| `0x82000800–0x82001Cxx` | timers / PWM / PIN / keypad / misc APB | see below |
| `0x82001600+` | LZMA HW engine | chapter 05 |
| `0x82003000+` | GPIO banks (set/clear data style) | driver at `0x28000–0x28110` (`orrs/bics` to `+0/+4` after base−0x10/-0x18 math) |
| `0x83000000+` | Watchdog (WDG) | programmed in BSL loop entry (`0x13C76`): `+0x10` clear, `+0x18` load `0x1C`, `+0x24/+0x28` count, enable bit |
| `0x88002000+` | SFC (serial NOR flash controller) | CFI/JEDEC parsing at `0x2313A+`: `+0x24` cmd, `+0x28` addr mode, `+0x30` bit-19/28 status, `+0x38` dummy, `+0x3C` size, `+0x40` flags; descriptor writes around `0x23C98` |
| `0x8A0010A0+` | EIC external interrupt controller | 2 banks of 8 lines; handler dispatch at `0x22C70` with RAM table `0x04370378` |
| `0x8B000000+` | system-register/address window; ADI association unconfirmed | chapter 08 |
| `0x8C000240+` | USB device controller | endpoint config (ep1–ep4 bulk strings) |

## Individual registers of note

### AHB / IRQ controller (`0x20500000`)

| Register | Function |
|---|---|
| `0x20500020` | IRQ enable **set**, bank 0 (IRQ 0–31) — write-1-to-enable |
| `0x20500030` | IRQ enable **clear**, bank 0 |
| `0x20500040` | IRQ status/pending, bank 0 |
| `0x20500060` / `0x20500070` | enable set/clear, bank 1 (IRQ 32–63) |
| `0x20500080` | IRQ raw/force, bank 0 |
| `0x205000C4` | interrupt priority/mask (`|= 0x101020` seen at boot) |
| `0x205003C0+0x3C` | **chip ID** (`0x65310001` on this device) |

### System counter (`0x81000000`)

| Register | Function |
|---|---|
| `+0x24` / `+0x28` | 64-bit timestamp halves (read low twice until stable — code at `0x132D4`) |

### ADC (`0x82000000`)

| Register | Function |
|---|---|
| `+0x10` | config / interrupt clear |
| `+0x18` | channel select |
| `+0x1C` | conversion result (s16) |
| `+0x20` | status: bit 8 = data valid (poll), bit 9 = busy |

### Watchdog (`0x83000000`)

Programmed at BSL entry: `[+0x10] = 0` (unlock/clear),
`[+0x18] = 0x1C` (load), `[+0x24] = timeout_lo`, `[+0x28] = timeout_hi`,
`[+0x1C] = [+0x20] = 0`, plus the analog-die watchdog registers via the
ADI window for the charger watchdog (`CHGRWDG`).

### SFC (`0x88002000`) — the NOR flash driver

The driver builds per-chip descriptors at `0x2313A` from the chip table:
command word `+0x24` (bits [3:0]), address mode `+0x28` (bits [10:8]),
status `+0x30` (bits [19:16] → data width, [31:28] → mode), dummy cycles
`+0x38` (÷2), capacity `+0x3C` (bits [15:0]), flags `+0x40` (bits [8:0]).
Command sequences are issued via `0x88002010`/`0x88002080` FIFOs.

### GPIO (`0x82003000`, `0x82001680`, `0x82001870`, `0x82001100`, `0x820010E0` …)

Multiple banks, each exposing DATA/DATA_SET/DATA_CLR-style adjacent
registers (`[base]` and `[base+4]` used with `orrs`/`bics` in the driver
at `0x28000`). Direction & pull configuration goes through the PIN module
records (`0x54DE/0x54CA/0x5516/0x545E`) and the pinmux table at `0x2FFCC`.

## How to read `data/mmio_address_candidates.csv`

* One row per (address, image) pair; `reference_count` = number of distinct
  code sites loading that constant; `code_refs_offsets` = up to 12 code
  offsets (hex) inside the image.
* Images: `ps` (FDL1, XIP base 0 — offsets are absolute flash addresses),
  `kern`, `user` (offsets are file offsets; load bases in chapter 06).
* The register file was extracted by a *union* ARM+Thumb literal-pool scan
  (both 16-bit `LDR r,[PC,#imm]` and 32-bit `LDR.W` forms plus ARM-mode
  literal loads), which is why it is robust against the mixed-mode code.
* References that are clearly data constants rather than addresses (e.g.
  the mask `0x40000002` in the DSP mailbox range) are retained but flagged
  by implausible alignment/low bit patterns — treat single-ref odd
  addresses with care.

## Evidence labels

* **Earlier-analysis interpretation** — the previous project report assigned
  a peripheral/function label based on static disassembly. That analysis was
  not independently reproduced in this archive audit.
* **Candidate address** — a literal-pool constant was reported at one or more
  code offsets; no register semantics are implied.
* **Unresolved** — the address range or proposed function needs instruction
  tracing, a primary hardware source, or runtime corroboration.


**Important:** no complete vendor register map or bitfield specification was available. This chapter is a reverse-engineering index to guide future investigation, not a silicon reference manual. See chapter 16 for the confidence scale.
