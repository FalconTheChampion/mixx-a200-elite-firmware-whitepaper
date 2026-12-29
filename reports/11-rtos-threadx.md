# 11 — RTOS Indicators and Runtime Services

## Identification evidence

The decompressed firmware reportedly contains `TX_*` state/object names and source-path-like strings containing ThreadX-related filenames. These markers are consistent with a ThreadX-family or ThreadX-derived RTOS integration. This is a static identification, not a license or provenance determination. The original 2013 firmware's exact ThreadX release, patch level, vendor modifications and governing license have not been identified.

The current Eclipse ThreadX project explains the later stewardship history of the ThreadX ecosystem [R10]. That current project is **not** evidence that the historical firmware binary is licensed under the current Eclipse ThreadX license.

## Diagnostic-shell indicators

The firmware includes a diagnostic/assert-menu text region. The earlier analysis reports menu categories for task statistics, register state, memory maps, mutexes, semaphores, timers, event lists and NV diagnostics. The full extracted menu text has intentionally been omitted from this public repository to avoid reproducing a large body of firmware text.

A string indicating a diagnostic command does not establish that the command is reachable on retail devices, enabled in production builds, or callable without an authorized service path. Those questions need device-level validation.

## Candidate task and service names

`data/rtos_name_candidates.csv` contains a short, privacy-minimized list of names selected from the earlier string analysis. Labels such as `task-like`, `mutex-like` or `timer-like` describe the name pattern only. They do not prove that an object instance exists in the running system.

The previous project stated that it found 941/942 RTOS objects by keyword-filtering printable strings. That count was not sufficiently validated as a runtime object count, and the broad CSV has been removed. A reliable object inventory would require parsing the relevant ThreadX control blocks or their initialization tables, not simply classifying strings.

## Memory management and scheduling

Strings referring to named memory spaces and allocator statistics suggest a multi-region memory manager. These labels are evidence of concepts used by the firmware, not a complete allocator model. Likewise, `hisr0`, `hisr1` and `hisr2` are retained as deferred-interrupt-work indicators; the exact scheduling/priority semantics are unconfirmed.

## What would establish a stronger conclusion

- identify the precise ThreadX version and vendor patch set;
- locate object creation calls and prove that candidate names are attached to control blocks;
- recover task stacks, priorities and entry points with correct code/data boundaries;
- validate diagnostic-shell availability on a test device, without accessing another person's data;
- identify the license terms applicable to the exact firmware copy separately from the license of current upstream ThreadX releases.
