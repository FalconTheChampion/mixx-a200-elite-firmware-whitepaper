# Legacy exploratory scripts

These scripts are preserved for research provenance. They were copied from the original public archive and moved here without representing them as a clean, portable analysis pipeline. Several contain absolute temporary-workspace paths, heuristic parsers or assumptions that did not match the checked-in CSV outputs. They may require editing and the original raw dump/image paths. Use `../verify_release.py` only for the limited manifest and package-hygiene checks it documents.

Do not treat their output as authoritative until each parser has been reviewed, corrected, tested against a known input and accompanied by test fixtures.

## Superseded raw-layout assumptions

The historical parser `08_structured_csvs.py` contains pre-audit flash-range and NOR-part labels that were corrected after the original 4 MiB dump became available. In particular, do not reuse its overlapping resource/kernel ranges, its earlier FAT offset, or its `GD25Q16CS` string. The authoritative, raw-checked replacements are the CSVs under `data/` and the follow-up results in `audit/validation-report.md`. The old scripts are preserved for provenance and are not suitable for regenerating current datasets.
