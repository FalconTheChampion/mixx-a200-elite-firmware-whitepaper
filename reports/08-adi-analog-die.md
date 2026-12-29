# 08 — Analog-Die and System-Register Window: Candidate Findings

## Background

The prior analysis interpreted several firmware labels and address-like constants as evidence of an analog-die subsystem. The general term **ADI** (Analog-Die Interface) is used in Spreadtrum-family documentation and community tooling, but the supplied archives do not include an official SC6531DA register manual or board schematic. The detailed subsystem placement below is therefore a set of research hypotheses, not a verified die-level hardware map. The earlier analysis associated these labels with:

* the **watchdog** and the **charger watchdog** (`WATCHDOG`, `CHGRWDG` in
  the device tree — both children of `ADI`)
* the **RTC**
* the **TPC** (touch-panel controller)
* the **SADC** front-end / battery measurements
* the **LDO regulators** (e.g. `LDO_VDD33` — "SET_LDO_LDO_VDD33 : b_on"
  log string in kern.bin)
* the **backlight driver** (`GPIO_LCDBackLight_Power` log string;
  brightness PWM)
* the **bandgap/reference**
* the **PLL configuration readout** (clock-class bits read from
  `0x8B00004C`)

The earlier analysis transcribed labels `TB_ADI_INT` and `TB_ANA_INT` from a 48-slot name table. The numbers 34 and 35 are table ordinals from that transcription; they are **not confirmed silicon IRQ numbers**. The alleged mask address and bit operation at `0x8B000080+0x20/+0x24` also remain unverified until the raw dump, instructions and bus mapping are independently rechecked.

## Candidate access model

The earlier analysis reported address-like constants in the `0x8B000000` range. The revised CSV preserves only those candidate values and source offsets; the arithmetic word displacement is provided for sorting convenience only. It is **not** a vendor-defined ADI register number. The current upload does not permit verification of the instructions that consume these constants, so none is asserted to be a confirmed PMIC register.

The table below reproduces selected interpretations from the earlier draft to preserve research history. They are provisional hypotheses only; none should be used as a hardware programming reference without primary-source documentation or runtime corroboration:

| Candidate address | Arithmetic word offset | Earlier reported usage (not reverified) | Earlier interpretation (hypothesis) |
|---|---|---|---|
| `0x8B000040` | 16 (0x10) | read at boot for **PLL/clock class** (bits [1:0] → 104/208/249.6/312 MHz); bits [30] → 104 MHz class | PLL/clock-mode register |
| `0x8B00004C` | 19 | second clock-class read (`0x4C08`) | PLL status |
| `0x8B000080` | 32 (0x20) | analog-die IRQ mask **set** (`+0x20`) / **clear** (`+0x24`), bit 17 | ADI/ANA interrupt router |
| `0x8B0000A4` | 41 (0x29) | backlight brightness / WHT-LED control (written by the backlight driver at FDL1 `0x13F0A/0x13F2E`) | backlight PWM |
| `0x8B000140` | 80 (0x50) | referenced by both ps and user images (8+3 refs) | analog config block |
| `0x8B000180` | 96 (0x60) | ps+user | analog config block |
| `0x8B0001C0` | 112 (0x70) | 19 refs in FDL1 — module **enable bits**: `|= 0xFF` observed when enabling GPIO banks (code `0x280F4`) | module clock/enable (GR-style) |
| `0x8B0001E4` | 121 | kern | — |
| `0x8B000200` | 128 (0x80) | 15 refs ps + 5 kern | analog config block |
| `0x8B000240` | 144 (0x90) | ps | — |

## Power-management indicators (unverified interpretation)

The prior notes interpreted strings and code offsets as an application-facing power-management interface that may be id-based rather than address-based. That interpretation has not been re-derived in this audit. kern.bin implements a small dispatcher
(calls at `0x5A40`/`0x5A10` with numeric IDs `0x03, 0x0B, 0x1E, 0x22, 0x23,
0x26`) that resolves `id → {GPIO|LDO}` from a table
(`ldrh [entry+0xA]` = pin/reg id) and then either drives a GPIO bank or
performs the ADI read-modify-write. The log strings name the visible
functions:

* `GPIO_LCDBackLight_Power 1 b_on = %d`
* `SET_LDO_LDO_VDD33 : b_on = %d`

The `user.bin` MMI adds higher-level policies: charge-current selection,
battery-voltage polling (`Battery Voltage :`, `<Charge Current>` debug
menus), headset detection (`Headset is in`), and the
`MMISET_SET_BACKLIGHT_WIN_ID` settings screen.

## Charging and battery path

* Battery voltage / charge current measurements flow through the SADC
  (`0x82000000`) front-end (drivers `0x109A6`/`0x10A26` — the two most
  called functions in FDL1: 198/220 call sites).
* The analog die raises `TB_ANA_INT` on charger events; the kernel's
  charger manager tasks `Q_CHGMNG_SRV` / `CHGMNG_SRV` with timers
  `CHGTIMER`, `OVPTIMERDECT` (over-voltage protection), `SEARCHCHGCUR`
  (charge-current search) implement the policy.
* Factory calibration for all of this lives in the NV audio/charger
  profiles (chapter 13).

## What is *not* recovered

The vendor's symbolic names for the analog-die register file (the
"ANA_REG" list used inside Spreadtrum's SDK) are not present in the dump;
the identifications in the table above are semantic (derived from driver
behavior) and interpretations from the earlier analysis. Register numbers 0x50/0x60/0x80
blocks are used heavily but their bitfields would require dynamic
instrumentation to fully name — an obvious follow-up task for the
community, aided by `data/system_window_candidates.csv` (offsets are reported by the earlier extraction and still require raw-dump validation).


**Terminology:** ADI is retained as a suspected subsystem label, not a claim that all `0x8B000000` references are PMIC registers. In particular, `0x8B0001C0` may belong to a broader system/clock-enable register bank. It must not be presented as a proven analog-die register without additional evidence.
