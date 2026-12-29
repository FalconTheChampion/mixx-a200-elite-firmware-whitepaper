# 16 — Evidence Model and Confidence Rubric

## Why the evidence label matters

Firmware analysis easily turns a plausible constant or string into an overconfident hardware claim. This project therefore separates what was directly observed in the supplied artifacts from an interpretation about what the device does.

## Evidence classes

| Class | Meaning | Example in this report |
|---|---|---|
| E1 — file-integrity verified | exact file bytes hashed and matched to a manifest | nine decompressed image/segment files |
| E2 — byte-level observation | a specific marker, field or string is present at a recorded offset | `TRAPGAMI`, `CAPN`, short boot banner |
| E3 — static code reference | an instruction or literal pool appears to reference a value | candidate MMIO/address references |
| E4 — structural interpretation | a sequence is interpreted as a table, header, chunk directory or state machine | device registry and interrupt-name table |
| E5 — semantic inference | a label or code path is assigned a hardware/software meaning | an ADI/PMIC function, ISR role or BSL behavior |
| E6 — runtime validated | behavior observed on a controlled physical device or traced bus | none established by this audit |
| E7 — vendor-confirmed | matches an official datasheet, SDK header or vendor specification | none supplied for the SC6531DA register map |

## Confidence terms

- **High within the supplied artifact:** deterministic file hashes or visible byte strings. This says nothing about how the silicon behaves.
- **Moderate:** structure is supported by multiple independent clues and agrees with an upstream tool's format description.
- **Low / provisional:** meaning is inferred from names, code shape or a single reference.
- **Unknown:** raw input, primary documentation or runtime evidence is unavailable.

## Applying the model

### Compression container

The 1,173-row chunk table is regenerated from the raw CAPN offset tables. All chunk headers were checked field-by-field, all 1,173 chunks decoded to their declared output lengths, and the resulting user/resource outputs match the private archive byte-for-byte. The nine image/segment outputs all match their pinned SHA-256 manifest entries. The earlier three-byte “trailer” column was a misclassification: the LZMA header contains a zero sentinel at `+0x0D` and four range-coder initialization bytes at `+0x0E..+0x11`; the range-coded payload follows at `+0x12`. No separate per-chunk checksum algorithm is claimed.

### Address and register candidates

A literal-pool constant located in a memory-looking address range is an address candidate, not necessarily a register. The strongest proof requires at least: (1) valid instruction decoding at the reference site; (2) a load/store path using the value; (3) consistent offset usage across a driver; (4) agreement with another module's interrupt or device record; and ideally (5) vendor or runtime corroboration.

### ADI and PMIC

A value in the `0x8B000000` region does not prove it is an analog-die register. The project must identify bridge semantics and distinguish ADI aperture, general register (GR) block and clock/power-control fields.

### RTOS object names

A string that looks like `TASK`, `MUTEX` or `TIMER` may be a log label or unused feature. A true object inventory requires a control-block parse or code-level creation call.

### Security properties

The absence of a marker in external NOR does not establish that immutable BootROM performs no check. Static evidence and runtime behavior must be kept separate.

## Evidence logging template

For every future claim, record:

```text
Claim:
Source file and SHA-256:
Raw offset / image-relative offset:
Bytes or instruction sequence:
Disassembly mode and tool version:
Cross-references:
Alternative explanations:
Confidence class:
Independent corroboration:
Reviewer and review date:
```
