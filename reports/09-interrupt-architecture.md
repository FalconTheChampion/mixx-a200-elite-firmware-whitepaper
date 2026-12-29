# 09 — Interrupt Architecture

> **Evidence limitation:** This chapter preserves the previous analysis’ interpretation of controller registers, table slots and module associations. The raw dump is absent from the audit inputs, and no SC6531DA hardware manual was supplied. The offsets and functions below are candidates, not a silicon-confirmed interrupt-controller specification.

## Controller

The earlier analysis placed a candidate primary interrupt controller in the
AHB bridge block at `0x20500000` and interpreted it as having two 32-line banks:

| Register | Function |
|---|---|
| `0x20500020` / `0x20500030` | enable set / clear — bank 0 (IRQ 0–31) |
| `0x20500040` | pending/status bank 0 |
| `0x20500060` / `0x20500070` | enable set / clear — bank 1 (IRQ 32–63) |
| `0x20500080` | raw/force bank 0 |
| `0x205000C4` | priority/mask configuration |

The earlier disassembly report identified a set of small enable/disable functions
(`0x19C00–0x19E60`) that appeared to write a single bit. The mapping between those functions,
controller bits and device-table rows still requires independent instruction
tracing before it can be treated as a verified bit-to-module assignment.

## The 48-entry interrupt-name table

The earlier analysis reports a 48-entry name table at flash `0x42568` (`data/irq_name_table.csv`). The CSV now calls these positions **table slots**, not confirmed silicon IRQ numbers. The ordering below reproduces the previous interpretation:

```
 0 SPECIAL              24 TB_SYST_INT
 1 TB_SOFT_INT          25 TB_SPI0_INT
 2 TB_COMMRX_INT        26 TB_SPI1_INT
 3 TB_COMMTX_INT        27 TB_BM0_INT
 4 TB_TIMER0_INT        28 TB_BM1_INT
 5 TB_TIMER1_INT        29 TB_BM2_INT
 6 TB_TIMER2_INT        30 TB_BM3_INT
 7 TB_TIMER3_INT        31 TB_DMA_INT
 8 TB_TIMER4_INT        32 NO_DEFINE_INT
 9 TB_TIMER5_INT        33 TB_VBC_INT        (voiceband codec)
10 TB_GPIO_EICDBC_INT   34 TB_ADI_INT        (analog-die bus)
11 TB_EIC_SYNC_ASYNC    35 TB_ANA_INT        (analog die events)
12 TB_KPD_INT           36 TB_USB_INT
13 TB_I2C0_INT          37 TB_DCAM_INT
14 TB_I2C1_INT          38 TB_IIS_INT
15 TB_I2C2_INT          39 TB_SDIO_INT
16 TB_AUD_INT           40 TB_ARM7_INT       (DSP core)
17 TB_SIM0_INT          41 TB_ARM7_TIMER_INT
18 TB_UART0_INT         42 TB_MIDI_INT
19 TB_UART1_INT         43 TB_FM_INT
20 TB_UART2_INT         44 TB_ZIP0_INT       (deflate engine 0)
21 TB_DSP_INT           45 TB_ZIP1_INT       (deflate engine 1)
22 TB_LCDC_INT          46 TB_SFC_INT        (flash controller)
23 TB_GEA_INT           47 ARM7_WDG_INT
```

The earlier notes also mention a separate FDL1 interrupt-registration table and different engine indices. The relationship between these two tables is not resolved here. Do not merge their indexes or treat the table slot numbers as silicon IRQ numbers without tracing the relevant mask and dispatch code.

## Device tree with ISR addresses

The previous analysis interprets a boot-block table around flash `0x308C4` as a 50-record driver/module registry. Its candidate parse is published as `data/device_registry_candidates.csv`; it is not asserted to be a complete or vendor-authoritative device tree:

```
record = { parent_ptr, name[8], …, parent_bus[8], …, enable_fn, isr, isr_ack }
```

Extracted tree (parent buses in parentheses):

```
ARM
└─ AHB
   └─ APB
      ├─ ADI (analog die)
      │  ├─ WATCHDOG   TPC   ADC   CHGRWDG   RTC
      ├─ GPIO_A (EIC_A)   GPIO_D (EIC_D)
      ├─ TMR   TMRBK   SYSCOUNT   KEYPAD
      ├─ SIM0  SIM1  GEA  SPI1  SPI0
      ├─ UART0  UART1  UART2
      ├─ PWM   PIN   PCM   AUX0
      ├─ I2C0  I2C1  I2C2
      ├─ AUDIO (CCIR)  DCAM  SDIO0  EMC  USB  DMA
      ├─ BUSMONITOR0/1/2
      ├─ LZMA  LZMA1
      ├─ ROTA  TIC  VSP  LCDC (LCM)
      └─ SFC
```

Some entries contain fields interpreted as ISR or acknowledge-function offsets. Those fields are candidates, not verified ISR entry points, until each pointer is checked against valid code and the dispatch path.

## Nested-controller hypotheses

* **EIC candidate** (`0x8A0010A0`): the earlier report interpreted a two-bank,
  eight-line external-interrupt controller and a handler table near
  `0x04370378`. This needs confirmation from the consuming instructions and
  a hardware source.
* **ADI/ANA candidate** (`0x8B000080` region): the previous analysis associated
  this address range with analog-die event routing. The aperture, bit meanings
  and forwarding relationship to `TB_ANA_INT`/`TB_ADI_INT` are unverified.
* DSP mailbox references were associated with `TB_ARM7_INT`/`TB_DSP_INT`;
  the exact interrupt-generation mechanism remains unresolved.

## IRQ-flow hypothesis in FDL1

The earlier analysis interpreted the vector table's IRQ handler (`0x2BA50` area) → IRQ-mode stack switch →
`0x19FC7`-family dispatchers as writing `0x20500040` to latch pending, reading an enabled/pending
intersection and calling a candidate device ISR. The acknowledge and mask
operations require revalidation from the raw code and bus behavior. The
`hisr0/hisr1/hisr2` strings show a ThreadX-style 3-level deferred-interrupt
(software interrupt) mechanism for bottom halves.


All numeric “IRQ” labels elsewhere in this whitepaper refer to earlier table indices unless a separate mapping is established. The register values and controller model above remain candidates. No silicon manual was available to confirm the controller layout or naming convention.
