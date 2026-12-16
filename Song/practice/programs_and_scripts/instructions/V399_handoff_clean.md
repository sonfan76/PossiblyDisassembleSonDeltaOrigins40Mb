# HANDOFF: `generate_12_tone_torus-v399-cc0.py` (v399 Baseline -> v400+ Roadmap)

## 1. Current Verified Baseline (`v399`)
- **Active Unified Generator:** `generate_12_tone_torus-v399-cc0.py` (Python 3.9+ on Devuan Linux, generated from `v398` via `make_v399.py`).
- **Assembler:** `/opt/BIN/vasmm68k_mot -Fbin -o <out.bin> <in.asm>`
- **Verifier:** `verify_rom.py` (validates `LINEAR`, `STD-SSF2`, and `EXP-8BIT-SSF2` headers at `$0001A3`, `Z80DriverBin` SHA-256 `1807f3dfd530`, and Bank-0 `PCMWaveBank` alignment `$002000 < $008000`).
- **Build Scripts:**
  - `build_exp_ssf2.sh` (runs byte-for-byte SHA-256 parity check `v398 == v399` on `6.94 MiB` & `31.94 MiB` before building experimental `> 32 MiB` ROMs)
  - `build_x3_ssf2.sh`, `build_full_ssf2.sh`, `build_pro32_ssf2.sh`, `build_all_v398.sh` (pass `399` as `$1`, e.g. `./build_pro32_ssf2.sh 399`)
- **Archived `128M` Build:** `archive399_exp128.tar.zst` (`7.2 MiB`, verified with `zstd -t`).

## 2. What Changed in `v399` (Opt-In Experimental 8-Bit SSF2: `47.94`\u2013`128 MiB`)
- **Zero Impact on Standard Builds (`0.25`\u2013`32 MiB`):**
  - `HAS_EXP_32BIT_SSF2` evaluates to `0` whenever `_end_addr  ; [EXP-SSF2-v399]` inside `ifne HAS_EXP_32BIT_SSF2 ... else ... endc` so standard `<= 32 MiB` builds skip it completely.

## 3. Hard Invariants (DO NOT BREAK IN `v400+`)
1. **Z80 Audio Baseline (`v155` Parity):** `Z80DriverBin` (`$0000..$00B8`, 185 bytes, SHA-256 `1807f3dfd530`) is cycle-counted (~37.6 kHz). NEVER alter its byte count or instructions.
2. **Bank-0 Contiguous Audio (`< $008000`):** `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (`WAV 00..16`, `17,408 B`) MUST remain contiguous below `$008000` ahead of `PCMWaveNames` and `FMPatchBank`.
3. **Z80 SRAM Wave Staging (`$A00B00..$A00EFF`):** `WAV 017+` copy into Z80 SRAM once per wave change (`RAM_PCM_LOADED_WAV` `$FF02C4` / `RAM_PCM_LOADED_L` `$FF02CA`) and write `$FF` to `$A00F0B` so returning to `WAV 00..16` restores `PCMWaveBank`.
4. **Assembler Alignment Rule:** Inside `org $000200`, ALWAYS use `dcb.b ((*+$7FFF)&~$7FFF)-*,$00`\u2014NEVER `cnop 0,$8000` or `cnop 0,$2000`.
5. **PDF/Book Compendium Parity (`v398` Baseline):** Everything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` must remain byte-for-byte identical to `generate_12_tone_torus-v398-cc0.py` unless explicitly requested.
6. **Patcher Delivery Style:** Always deliver standalone Python 3.9+ patch scripts (`make_v400.py`, etc.) in fenced code blocks under ~95 lines per box for `nedit`, and NEVER run `vasm` inside the patcher script itself.
## 4. Planned Next-Session Features & Gating Blueprint (`v400+`)
Both planned features are **strictly opt-in** and must leave every existing build (`0.25`\u2013`32 MiB` standard AND `47.94`\u2013`128 MiB` `HAS_EXP_32BIT_SSF2`) **100% byte-for-byte identical** when their flags are off.

### A. Optional SSF2 Slot 6 (`$A130FD`) FM Patch Banking (`HAS_SSF2_FM_BANK`)
- **Trigger Condition:** Enable ONLY when `_use_ssf2` is True AND explicit opt-in flag `--ssf2-fm-bank` (or `_tfi_total_cnt > 32256`) is active. Otherwise `HAS_SSF2_FM_BANK equ 0`.
- **Assembly Gating & Tags:** Wrap every added line in `ifne HAS_SSF2_FM_BANK ... else ... endc`, keeping the `else` branch verbatim from `v399` and prefixing every new ASM comment with `;OPT-FM-BANK <desc> ; [FM-SSF2-v400]`.
- **Memory & Mapper Layout (`$300000`\u2013`$37FFFF`, `512 KiB` Slot 6):**
  - Keep `INST 00..511` (`CC0 0..39` + `WOPN 128..255` + `WopnWarpBank`/`WopnAlienBank`) pinned linearly so existing `0..511` paths never bank-switch.
  - Place `ExtFMPatchBank` (`26 B`/patch) + `ExtPatchNames` (`28 B`/patch) on dedicated SSF2 pages mapped on-demand into **Slot 6 (`$A130FD` -> `$300000`\u2013`$37FFFF`)** (`9,481` patches × `54 B` per `512 KiB` page).
  - Allocate 32-bit Work RAM mirrors starting at `$FF02CE` (`RAM_INST_IDX_L`, `RAM_GTR_INST_L`, `RAM_PNO_INST_L`) and use pure 68000 32-bit shifts (`(idx << 5) - (idx << 2)` for `× 28`, `(idx << 4) + (idx << 3) + (idx << 1)` for `× 26`) in `LoadFMPatch0`, `LoadFMPatch1`, `DrawScreen`, and `DrawInstPage4Overlay`.
  - **Drum Safety:** Never write to `$A130FF` (Slot 7) or touch Bank 0 (`< $008000`), keeping Z80 drums and `WAV 00..16` 100% isolated.

### B. Opt-In `XTE_EXPERIMENTAL` 16-Bit Page Mapper (`> 128 MiB`, `4 GiB` / `32 GiB`)
- **Trigger Condition:** Enable ONLY when explicit `--xte-experimental` flag is passed AND `--max-rom-mb` is `> 128.0` (e.g., `256`, `512`, `1024`, `2048`, `4096` [`32 Gigabit`, 32-bit Linux kernel virtual address ceiling], up to `32768` [`32 GiB`]). Otherwise `HAS_XTE_EXP_MAPPER equ 0`.
- **Mandatory Comment Tag:** Every added assembly line MUST prefix its comment with `;XTE_EXPERIMENTAL <desc> ; [XTE-SSF2-v400]`, and `ifne HAS_XTE_EXP_MAPPER ... else ... endc` must leave the `else` branch (`v399`) completely untouched.
- **Hardware / Emulator Contract:**
  - Not supported on real Genesis consoles, flashcarts, or stock emulators (`<= 32 MiB` is the real hardware ceiling; `<= 128 MiB` is the 8-bit `$A130FF` ceiling).
  - Uses a 16-bit word page write (`move.w d2,$A130FE` or `$400000`) to map `512 KiB` pages `7..8191` (`4 GiB` / `32 Gigabit`) or `7..65535` (`32 GiB`) into Slot 7 (`$380000`\u2013`$3FFFFF`), intended for 64-bit Linux + custom source-patched open-source emulators (BlastEm / Genesis Plus GX / PicoDrive).

### C. Future Backlog \u2014 Embedded `play_mid`-Quality MIDI Streamer (`--midi-tracks`)
- Keep `album_tracks_v39.py` untouched for backward compatibility while optionally compiling raw `.mid` delta-tick byte streams (`$90`/`$80`/`$C0`/`$B0`/`$E0`) into SSF2 pages and feeding them straight into `ProcessMIDIByte` (`GM MULTI`) on VBlank.
