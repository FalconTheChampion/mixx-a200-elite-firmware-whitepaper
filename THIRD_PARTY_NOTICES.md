# Third-party notices

This repository references external tools and projects. It includes one explicitly separated adaptation of the LZMA-SPRD decoder from `fphelper/lzmadec.h`; that file retains its upstream Unlicense notice. Its license does not become the license of this repository, and the repository's GPL/CC licenses do not relicense third-party material.

| Project | License status identified in this audit | Bundled? | Notice |
|---|---|---:|---|
| `spreadtrum_flash` / `fphelper/lzmadec.h` | The Unlicense, as declared by upstream `LICENSE` | Decoder adaptation only | `scripts/vendor/spreadtrum_lzma_sprd.c` is adapted from `fphelper/lzmadec.h`; full notice at `scripts/vendor/UNLICENSE`; upstream link in `CREDITS.md` |
| `bzpwork` | GPL-3.0, as shown by GitHub repository metadata | No | Attribution and upstream link in `CREDITS.md` |
| `UniFlash` | Upstream project includes an `UNLICENSE` file | No | Attribution and project link in `CREDITS.md` |
| `sprdproto` | MIT, as shown by GitHub repository metadata | No | Attribution and upstream link in `CREDITS.md` |
| `fpdoom` | The Unlicense, as shown by GitHub repository metadata | No | Related platform research only; not used as an unpacker or source dependency |
| Capstone | BSD license; exact upstream license text must accompany redistribution | No | Link to upstream license in `REFERENCES.md` |
| Python | PSF License Version 2 for the Python implementation | No | Link to Python licensing page in `REFERENCES.md` |
| XZ Utils | Component licensing varies by project component; not redistributed here | No | Link to XZ Utils manual in `REFERENCES.md` |

The decoder helper is intentionally excluded from the root GPL scope: its SPDX tag is `Unlicense`, and its notice is stored alongside it. The Python scripts and reports remain under their stated repository licenses. Before copying or vendoring any other external source, re-check the exact file-level license and include its full license notice. Repository-level license badges are not a substitute for reviewing actual source files and license texts.
