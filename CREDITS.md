# Credits and acknowledgements

## Upstream projects and authors

- **ilyakurdyukov — `spreadtrum_flash`**: credit for `spd_dump` and `fphelper`, which the original analysis reports using for reading and unpacking Spreadtrum SC6531-family firmware. The reproducible pipeline adapts the LZMA-SPRD decoder logic from [`fphelper/lzmadec.h`](https://github.com/ilyakurdyukov/spreadtrum_flash/blob/main/fphelper/lzmadec.h). Repository: <https://github.com/ilyakurdyukov/spreadtrum_flash>. The upstream repository declares **The Unlicense**, not MIT. The decoder adaptation is included as `scripts/vendor/spreadtrum_lzma_sprd.c` with its own `scripts/vendor/UNLICENSE`; the rest of `fphelper` and `spd_dump` are not bundled.
- **ilyazx — `bzpwork`**: credit for the independent SC6530/SC6531 stone-image pack/unpack reference and LZMA-SPD support. Repository: <https://github.com/ilyazx/bzpwork>. GitHub identifies the project as **GPL-3.0**. No upstream source is included.
- **Luxferre — `UniFlash`**: credit for independent documentation of Spreadtrum/UNISOC feature-phone extraction and LZMA-SPD naming. Project: <https://code.luxferre.top/luxferre/uniflash>. No upstream source is included.
- **kagaimiq — `sprdproto`**: credit for a separate Spreadtrum/UNISOC download-protocol implementation that provides context for protocol terminology. Repository: <https://github.com/kagaimiq/sprdproto>. GitHub identifies the project as **MIT**. No upstream source is included.
- **fxsheep — `sharkalaka`**: credit for a related Spreadtrum/UNISOC download-mode communication project. Repository: <https://github.com/fxsheep/sharkalaka>. No source is included; check its current archived state and license before reuse.
- **ilyakurdyukov — `fpdoom`**: related SC6530/SC6531 feature-phone research consulted as platform context during exploration. Repository: <https://github.com/ilyakurdyukov/fpdoom>. The repository identifies The Unlicense. It was not used as the firmware unpacker for this analysis, and no source is included.
- **Capstone contributors**: credit for the ARM/Thumb disassembly framework. <https://github.com/capstone-engine/capstone>. BSD license; no Capstone source or binary is bundled.
- **Python Software Foundation and Python contributors**: credit for Python 3 used by the analysis scripts. <https://docs.python.org/3/license.html>.
- **GNU Compiler Collection contributors**: credit for GCC/C11 used to build the temporary decoder helper during validation (GCC 14.2.0). <https://gcc.gnu.org/>. No compiler binaries or source are bundled.
- **The Tukaani Project / XZ Utils contributors**: credit for the `lzcat` baseline tool used in the original exploration. <https://tukaani.org/xz/>.
- **Arm Ltd.**: credit for the ARM Architecture Reference Manual used as general instruction-set reference. <https://support.arm.com/documentation/ddi0100/latest>.
- **Eclipse Foundation / Eclipse ThreadX project**: credit for current ThreadX ecosystem background only. <https://github.com/eclipse-threadx>.

## Research assistance disclosure

The first-pass analysis and original draft whitepaper were assisted by **GLM 5.3 Max**, according to the project history supplied by the maintainer. The later archive audit, correction of attribution and licensing notes, privacy minimization and documentation revisions were assisted by **ChatGPT (GPT-6)** on 30 December 2026. These AI systems are acknowledged as writing/analysis assistants, not as primary sources or authors of silicon documentation. Maintainers must independently verify technical claims before relying on or publishing them.

## Hosting and research platform

GitHub was used as a repository hosting and source-browsing platform; the UniFlash project was also inspected through its upstream GitLab-hosted project page. GitHub and GitLab are hosting/browsing services, not the licensors of the upstream projects listed above.

## No endorsement

All product, company and project names are used for attribution or device identification. No endorsement, affiliation or warranty is implied by any credited individual or organization.
