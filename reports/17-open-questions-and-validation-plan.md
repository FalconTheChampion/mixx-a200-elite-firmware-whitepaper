# 17 — Open Questions and Validation Plan

This chapter records the work needed to turn the current research draft into a dependable technical reference. It deliberately does not fill gaps with guesses.

## Source artifacts

1. Obtain the original 4 MiB flash dump and the 16 MiB address-space probe from the maintainer's private archive.
2. Record SHA-256, file size, dump tool version, FDL hash, host OS and exact command history.
3. Compare the four 4 MiB windows of the 16 MiB probe byte-for-byte; do not rely only on a narrative claim.
4. Keep a sealed, unmodified copy of the source files and perform analysis on working copies.

## Container and decompression

1. Pin the exact `spreadtrum_flash` revision and `fphelper` build used for the successful extraction.
2. Record the build flags and any `LZMA_SPRD_HACK` selection.
3. Re-run unpacking from raw input and compare all nine output hashes.
4. Independently validate each chunk's start, length, output length, padding and trailer.
5. Determine whether the three trailer bytes include a checksum, flags or padding; validate the checksum algorithm with known-answer tests.
6. Compare the extracted layout with `bzpwork` and `UniFlash` without copying their code.

## CPU and firmware layout

1. Identify instruction-set architecture features and core revision from reliable instructions or a silicon manual.
2. Establish image load addresses from the init table and hand-off code with code/data boundary validation.
3. Confirm the DSP architecture, mailbox layout and the source of DSP code.
4. Reconcile the reported `IMAG` packed range and uncompressed image length.

## Registers, ADI and interrupts

1. Obtain an SC6531DA/SC6531 family technical reference manual, if one is publicly available.
2. Trace address references to actual LDR/STR operations and classify base pointers separately from register offsets.
3. Separate the ADI aperture from general-register/clock-control windows.
4. Decode the device registry and interrupt-name arrays using verified record sizes and endianness.
5. Trace the enable function and ISR fields to real code entry points and verify ARM/Thumb state bits.
6. Reconcile FDL1 and main-image interrupt tables before publishing canonical IRQ numbers.

## RTOS and application

1. Confirm the ThreadX release and OEM patch status.
2. Locate task/mutex/queue/timer creation calls and their control blocks.
3. Build a symbol map with exact image base and function-state annotations.
4. Separate static resource strings from user data and application-resident provisioning records.

## NV and filesystem

1. Redesign the NV parser to avoid scanning false-positive record patterns inside erased data.
2. Identify each partition boundary from validated checksums, headers or firmware references.
3. Keep raw NV payloads private; publish only sanitized aggregate statistics.
4. Parse the FAT-like volume with a standard parser; do not publish names, timestamps or contents from user data.
5. Document the sanitization method and test it with seeded synthetic records before use on real dumps.

## Security

1. Distinguish external-flash loader code from immutable BootROM behavior.
2. Confirm authentication and image-validation behavior using a controlled lab test and primary technical references.
3. Do not claim absence of secure boot, cryptographic verification or data encryption from string absence alone.
4. Have vulnerability statements reviewed by an embedded-security specialist before publication.

## Release gates

A future version should not be labelled “complete” until raw-input provenance, decompression determinism, dataset regeneration, privacy review, third-party license inventory and independent technical review are all documented.
