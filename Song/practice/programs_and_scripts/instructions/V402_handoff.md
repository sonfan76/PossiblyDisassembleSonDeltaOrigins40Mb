# 12-Tone Torus & M68K Free The Software \u2014 Engineering Handoff (`v402`)

**Current Baseline:** `generate_12_tone_torus-v402-cc0.py` (`986,453` bytes)  
**Audio Baseline Reference:** `generate_12_tone_torus-v155-cc0.py`  
**PDF/Book & Standard ROM Parity Baseline:** `generate_12_tone_torus-v398-cc0.py`  
**Assembler & Verifier:** `/opt/BIN/vasmm68k_mot -Fbin` + `python3 verify_rom.py <rom.bin>`

---

## 1. Completed & Verified Architecture (`v398` -> `v402`)

| Version | Feature | Gate / CLI Flag | Verified Status |
| :--- | :--- | :--- | :--- |
| **`v398`** | Z80 SRAM WAV staging (`$A00B00..$A00EFF`) + `$A00F0B=$FF` cache invalidation | Default | Baseline (`PARITY OK`) |
| **`v399`** | Expanded 8-bit SSF2 (`48..127.94 MiB`, Pages `7..255`, up to `127,488` PCM waves) | `HAS_EXP_32BIT_SSF2` (`--max-rom-mb > 32`) | Verified (`EXP-8BIT-SSF2`) |
| **`v400`** | Slot 6 (`$A130FD` -> `$300000..$37FFFF`) 32-bit FM patch banking (`9,709` patches/page, up to `2,418,053` patches; shrinks Bank 0 to `~184\u2013277 KiB`) | `HAS_FM32_BANK` (`--ssf2-fm-bank` or auto when patches overflow Bank 0) | Verified (`FM32-Slot6-Pages=4`) |
| **`v401`** | `XTE-EXPERIMENTAL` 16-bit SSF2 word page mapper (`$A130F0..$A130FE`, `255.94..4095.94 MiB`, Pages `7..8191`, max `.bin` ceiling `$FFFEFFFF` = `4,095.94 MiB`) | `HAS_XTE_EXPERIMENTAL` (`--xte-experimental` or `--max-rom-mb > 128`, `0` by default) | Verified (`255.94 MiB` builds cleanly) |
| **`v402`** | Slot 7 (`$A130FE/$FF`) PCM page offset `7 + FM32_PAGE_CNT` in **both** `<=32MB` (`HAS_EXP_32BIT_SSF2=0`) and `>32MB` (`HAS_EXP_32BIT_SSF2=1`) `.SbExtWave` paths so `ExtPCMWaveBank` maps past Slot 6 FM pages | Gated inside `ifne HAS_FM32_BANK` | Verified smooth `AKWF` PCM playback in BlastEm |

### Verified SHA-256 Parity & Invariants (`v402`)
* **PDF/Book Generator Parity:** Byte-for-byte identical above `# === BEGIN SEGA GENESIS` to `v398`\u2013`v401`.
* **Standard `6.94 MiB` X3 (`HAS_FM32_BANK=0`, `HAS_XTE_EXPERIMENTAL=0`):** `1b94aa423e8366ffe62f4f507ce368187db179928a4ff98da21683c0ac0adcc9` (`v398 == v402`).
* **Standard `31.94 MiB` Pro (`HAS_FM32_BANK=0`, `HAS_XTE_EXPERIMENTAL=0`):** `f5377a7f2f647d3d94b3c730b643d388f825e126245a77819ea3a2d299d9f968` (`v398 == v402`).
* **Z80 Driver & Built-in PCM Anchor:** `Z80=1807f3dfd530 | PCMWaveBank=$002000` preserved across every build tier.
* **Navigation & Controls:** Untouched across `v398`\u2013`v402`.

## 3. Critical Assembly Equates, RAM Variables & Anchors in `v402`

### Compile-Time Equates Emitted by `export_genesis_asm`
* `HAS_SSF2`: `1` when `_end_addr > 0x003FFFFF` (`> 4 MiB`), else `0`.
* `HAS_EXP_32BIT_SSF2`: `1` when `_use_ssf2 and (_end_addr > 0x01FFFFFF)` (`> 32 MiB`, `48..128 MiB` 8-bit SSF2), else `0`.
* `HAS_XTE_EXPERIMENTAL`: `1` when `_use_ssf2 and (xte_experimental or (_end_addr > 0x07FFFFFF))` (`> 128 MiB` up to `4,095.94 MiB`, 16-bit word mapper `$A130F0..$A130FE`), else `0`.
* `HAS_FM32_BANK`: `1` when `--ssf2-fm-bank` is passed OR FM patch count overflows Bank 0 (`> ~49,400` patches), else `0`.
* `FM32_FIRST_PAGE equ 7` and `FM32_PAGE_CNT equ {len(_fm32_pages)}` (added in `v402`).

### Key Work RAM & Z80 Addresses
* `RAM_PCM_LOADED_WAV` (`$FF02C4`): Tracks currently cached `WAV 017+` index in `$A00B00`.
* `RAM_FM32_CUR_PAGE`: Caches active Slot 6 physical SSF2 page in Work RAM to avoid redundant `$A130FC/$FD` writes.
* `$A00B00..$A00EFF`: Free Z80 SRAM buffer holding the active `1,024`-byte external PCM waveform (`$A00F01=0`, `$A00F0C=$00`, `$A00F0D=$0B`, `$A00F0B=$FF`).

### Exact Assembly Routines & Anchor Labels (`generate_12_tone_torus-v402-cc0.py`)
1. **Boot SSF2/XTE Init:** Initializes `$A130F2..$A130FE` (`move.w #$0001..#$0007`) when `HAS_XTE_EXPERIMENTAL == 1`, or `$A130F3..$A130FF` (`move.b #$01..#$07`) when `HAS_XTE_EXPERIMENTAL == 0`.
2. **`FM32_SelectSlot6Page` (`v400`/`v401`):** Maps Slot 6 (`$300000`\u2013`$37FFFF`) via `move.w d1,$A130FC` (`HAS_XTE_EXPERIMENTAL == 1`) or `move.b d1,$A130FD` (`HAS_XTE_EXPERIMENTAL == 0`).
3. **`.SbExtWave:` (`v396`/`v398`/`v399`/`v401`/`v402`):** Contains **TWO** separate `HAS_SSF2` branches divided by `ifne HAS_EXP_32BIT_SSF2`:
   * **Top branch (`HAS_EXP_32BIT_SSF2 == 1`, `>32 MiB`):** Uses 32-bit `RAM_PCM_WAV_L` math; adds `#7+FM32_PAGE_CNT` when `HAS_FM32_BANK == 1`, else `#7` (`move.w d2,$A130FE` if `HAS_XTE_EXPERIMENTAL == 1`, else `move.b d2,$A130FF`).
   * **Bottom branch (`HAS_EXP_32BIT_SSF2 == 0`, `<=32 MiB`):** Uses 16-bit `d0.w` math; adds `#7+FM32_PAGE_CNT` when `HAS_FM32_BANK == 1`, else `#7` (`move.b d2,$A130FF`). *(`v402` fixed the `v401` bug where this bottom branch still added `#7`, causing `10 MiB` `fm_auto` to read Slot 6 FM data as buzzy PCM audio.)*

---

## 4. ROM Size Tiers, Scripts & Verified Build Matrix

| Tier / `--max-rom-mb` | `_end_addr` | Mapper Mode | Notes |
| :--- | :--- | :--- | :--- |
| `0.25` / `0.50` / `4.00` | `$0003FFFF`..`$003FFFFF` | `LINEAR` (`HAS_SSF2=0`) | Works on all flashcarts & stock emulators |
| `6.94` (`X3`) | `$006EFFFF` | `STD-SSF2` (6 full `512 KiB` pages: `7..12`) | Mega EverDrive X3 ceiling (`3,072` PCM waves w/ `--max-pcm-waves 28000`, or `4` FM pages + `1,024` PCM waves w/ `--ssf2-fm-bank`) |
| `31.94` (`Pro`) | `$01FEFFFF` | `STD-SSF2` (56 pages: `7..62`) | Mega EverDrive Pro ceiling (all `30,298` FM + all `4,353` `AKWF` waves through `AKWF_violin`) |
| `47.94`..`127.94` | `$02FEFFFF`..`$07FEFFFF` | `EXP-8BIT-SSF2` (`HAS_EXP_32BIT_SSF2=1`) | 8-bit SSF2 (`Pages 7..255`) |
| `255.94`..`4095.94` | `$0FFEFFFF`..`$FFFEFFFF` | `XTE-EXPERIMENTAL` (`HAS_XTE_EXPERIMENTAL=1`) | 16-bit word mapper (`$A130F0..$A130FE`, up to `4 GiB - 64 KiB` single `.bin` `vasm` ceiling) |

### Working Directory Shell Scripts (Accept Version Arg, Default `401`)
* `./build_exp_ssf2.sh 402`: Runs `v398 == v402` SHA-256 parity checks (`6.94` & `31.94 MiB`) + builds `12_tone_torus_v402_exp_127_94mb.bin`.
* `bash build_normal_401.sh 402`: Builds `normal_cc0.bin` (`0.25 MiB` `--no-album`), `album_cc0.bin` (`0.50 MiB` 35-track album), `4mb.bin` (`4.00 MiB`), `x3_7mb.bin` (`6.94 MiB`), `complete_auto.bin` (`8.00 MiB` auto-sized), `pro32.bin` (`31.94 MiB`) + runs `verify_rom.py`.
* `bash build_test_401.sh 402`: Builds `test_slot6_fm_x3.bin` (`6.94 MiB`), `test_slot6_fm_auto.bin` (`10.00 MiB`), `test_nutso_xte_256mb.bin` (`255.94 MiB`) + runs `verify_rom.py`.

## 5. Planned Next Tasks (`v403+`)

### Priority 1 (`v403`): `>4 GiB` (`32 GiB` / `2 TiB`) `XTE-EXPERIMENTAL` Overflow Flags
* **Why needed:** A 16-bit page index in `$A130FC` / `$A130FE` addresses up to `32 GiB` (`65,536` x `512 KiB` pages, `$7FFFFFFFF`), and a 32-bit `move.l` page write addresses up to `2 TiB` (`4,194,304` x `512 KiB` pages), whereas both the Genesis ROM header (`$0001A4`) and `/opt/BIN/vasmm68k_mot -Fbin` cap a single assembled `.bin` at `$FFFEFFFF` (`4,095.94 MiB`, `8,192` pages).
* **Two Explicit CLI Flags (Both Gated Off by Default):**
  1. **`--xte-sidecar` (Sane Post-`vasm` Path):**
     * Caps the generated `.asm` cleanly at `$FFFEFFFF` (`4,095.94 MiB`) so `/opt/BIN/vasmm68k_mot` assembles without 32-bit `ORG` overflow.
     * Writes overflow `512 KiB` Slot 6 / Slot 7 pages (`Pages 8192..65535` for `32 GiB` 16-bit XTE, or up to `2 TiB` with 32-bit `move.l` page writes) into a sidecar binary file (e.g., `<out>.xte_pages.bin`).
     * Prints (`printf`-style at the end of generation) the exact Python / `cat` shell command to append the sidecar binary onto the compiled `.bin` after `vasmm68k_mot` runs.
  2. **`--vasm-insanity` (Raw `.asm` Stress-Test Path):**
     * Emits the full `>4 GiB` (`32 GiB` / `2 TiB`) `ORG` addresses directly into the `.asm` file without capping at `$FFFEFFFF` (for 64-bit custom assemblers / archival stress tests).
  3. **Extend `_caps` & Page Tier Logic in `export_genesis_asm`:**
     * Add `32767.94` (`32 GiB` 16-bit XTE ceiling) and `2097151.94` (`2 TiB` 32-bit XTE ceiling) tiers, keeping `HAS_XTE_EXPERIMENTAL = 0` on all `<= 128 MiB` builds so `v398`\u2013`v402` parity remains untouched.

### Priority 2 (Deferred \u2014 Do NOT Touch Until User Explicitly Requests):
* **`Chor` (`CHORUS`) First-Note Low Harmony Bug at `INST >= 32,000` (`>= 32,768` / Bit 15 Set):**
  * *Symptom:* Enabling `Chor` on FM patches `>= 32,000` (`$8000+`) causes the very first played note's harmony voice to sound pitched too low; subsequent notes play in tune.
  * *Suspected cause:* Signed 16-bit word operation (`ext.l` / `muls.w` instead of `andi.l #$FFFF` / `mulu.w`) or YM2612 frequency-before-patch-register write ordering on initial `Chor` voice allocation. Compare against `generate_12_tone_torus-v155-cc0.py` when ready.

