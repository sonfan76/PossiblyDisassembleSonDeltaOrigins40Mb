# 12-Tone Torus & M68K Free the Software \u2014 Engineering Handoff (`v382` SuperWOPN)

## 1. Environment & Directory Layout (`~/test3/testmore/`)
* **Generator Script (Current Head):** `generate_12_tone_torus-v382-cc0.py`
* **PDF/Book Baseline Invariant:** `generate_12_tone_torus-v271-cc0.py`
* **Audio/Synth/Z80 Lodestone:** `generate_12_tone_torus-v155-cc0.py`
* **Assembler:** `/opt/BIN/vasmm68k_mot -Fbin -o <out.bin> <in.asm>`
* **ROM Verifier:** `python3 verify_rom.py <out.bin>`
* **Emulator:** `blastem <out.bin>`
* **MIDI Player:** `python3 play_mid.py <song.mid>` (requires `alsa_to_blastem3.py`; targets `$FF0160` Head, `$FF0162` Tail, `$FF0164..$FF0173` 16B FIFO)
* **Soundbanks (`./patches/`):**
  * `patches/gmpatches/xg.wopn` (default `--use-wopn` bank; 10 melodic banks `mb=10`: Bank 0 -> `INST 128..255`, Banks 1..9 sparse XG extras filtered & tagged `XG-034`..`XG-118`)
  * `patches/gmpatches/*.wopn` (`gm.wopn`, `gs-by-papiezak-and-sneakernets.wopn`, `Doom32x-fixx.wopn`, `gems-fmlib-gmize.wopn`, `FMTowns.wopn`, `Tomsoft.wopn`, `Nineko.wopn`)
  * `patches/tfi_patches_clean.zip` (42-byte `.tfi` library loaded at `512+`)
* **One-Command Build Script:** `./build_superwopn.sh [version]` (defaults to `381`; pass `382` for current head)

---

## 2. Hard Invariants (NEVER VIOLATE)
1. **`v271` PDF/Book Parity:**
   * Everything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` AND everything in `main()` below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR` (except CLI flags for ROM export) MUST remain 100% byte-for-byte identical to `generate_12_tone_torus-v271-cc0.py`.
2. **`v155` Audio, Synth & Z80 DAC Driver Invariant:**
   * `Z80DriverBin` (`$0000..$00B8`, 185 bytes) is a cycle-counted ~37.6 kHz phase-accumulator loop. **NEVER** modify its bytes or instruction count.
   * Keep `RAM_PCM_TUNE_K` (`$FF00DC`, NTSC=`206`, PAL=`208`), `FNumTables`, `PSGToneTables`, `FMPatchBank` (`0..35`), `PCMWaveBank` (`WAV 00..07`), `DACKickPCM`, and `DACSnarePCM` intact.
   * All post-`v155` synth features (`EXT INST`, `GTR/PNO WARP`, `AUTO VIBRATO`, `VOICE DETUNE`, `STEREO PAN`, `MIDI`, `DUAL-LINK`) MUST initialize to `0` (`OFF` / `NORMAL`) at boot and on `RESET ALL`.
3. **68000 Even-Address Alignment & 32-Bit Offsets:**
   * Always place `even` after odd-length `dc.b` tables before `.w`/`.l` tables (`ArpSpeedTable`, `HarmStepTable`, `NutColorPresets`, `ScaleColors`) to prevent 68000 Address Error (`AERR`) crashes.
   * Always use `mulu.w` + `adda.l` (32-bit) when indexing `FMPatchBank` (`* 26`) or `PatchNames` (`* 28`) because `.tfi` libraries exceed 64 KB (`> 2,520` patches).
4. **Z80 24-Bit Bank Packing & 32 KB `PCMWaveBank` Alignment:**
   * When `_tfi_total_cnt > 0`, `PCMWaveBank` aligns via `cnop 0,$8000` (so `A15 == 0` and `ADD HL,DE` inside Z80 `$8000..$FFFF` never wraps).
   * In `InitZ80Driver` and `SendDrumToZ80`, `A15` MUST be placed in bit 7 of `$A00F0A` / `$A00F08` (for `Z80DriverBin`'s `RLCA`) and `A23..A16` via `swap d1` into `$A00F0B` / `$A00F09` (for `RRCA`). **Do NOT revert to `lsr.w #1,d1`**, which shifts `A20` into `A19` and destroys Fairlight Choir (`WAV 00`) whenever `PCMWaveBank >= $100000` (1 MB).
5. **Patch Script Architecture (`make_vNNN.py`):**
   * Always write small, incremental `make_vNNN.py` patchers that read `generate_12_tone_torus-v(NNN-1)-cc0.py`, verify exact `assert t.count(old) == n` anchors, check `v271` PDF parity, and run `py_compile.compile(..., doraise=True)`. Never rewrite the whole 1,600-line generator from scratch.

---

## 3. UI & VDP Layout Traps Already Solved (Do Not Re-Break)
* **`PrintMenuStr` Dimmed Sentinel (`$0001`, NOT `$8000`):**
  * `PrintMenuStr` branches to `.PrintMenuDim` (14-glyph `N/A` grey table) on `cmpi.w #$0001,d3`. Never change that sentinel back to `$8000`, because `$8000` is Palette 0 (`priority=1`, Crisp White `$0EEE` on Deep Navy `$0002`) used for the active `INST` tab, `RESET ALL`, and `EXIT MENU` on Page 4.
* **Settings Overlay Stride (`14` + `13` = `27` cols inside `Cols 4..35`):**
  * Every `SingleMenuLabels` entry (`IDs 0..43`) MUST be **exact 14 bytes** (`mulu.w #14,d0`), and every value table in `.ValJumpTable` MUST be **exact 13 bytes** (`mulu.w #13,d0`). An off-by-1 byte in any string shifts all subsequent labels (e.g., causing `: GM BANK` or misaligning the secret `[ ]` / `[*]` / `[+]` / `[-]` mandolin box at `Row 23 Col 17`, `(23*64+16)*2`).
* **Row 1 Tab Bar Width (`32` tiles across `Cols 4..35`):**
  * `PAGE 1  PAGE 2  PAGE 3  INST` has 2 spaces after `INST` (`Cols 33..34`) so the right border `$A06C` (`|`) sits cleanly at `Col 35` to the right of the Tails sprite (`Cols 33..34`).
* **Page 4 (`INST`) 3-Box Rolling Wheel (`Rows 2..22`):**
  * `PatchNames` and `PCMWaveNames` use a **28-byte even stride** (`27` visible chars in `Cols 8..34` on Page 4; `24` chars in `Cols 2..25` on the main HUD).
  * Only the focused box (`RAM_MENU_ROW == 0` GTR, `1` PNO, `2` PCM) draws with a pure-black (`$0000`) interior (`Pal 2`/`Pal 3`); the two unfocused boxes stay deep navy (`$0002`, `Pal 1`/`Pal 0`).

---

## 4. Work RAM Map Tail (`$FF02B0..$FF02C2`)
* `$FF02BA`: `RAM_EXP_LINK_ON` (`0=OFF`, `1=LATCH $400000`, `2=BUS HOLD YM`)
* `$FF02BC`: `RAM_A_UD_MODE` (`0=+-10 PATCHES`, `1=OFF`)
* `$FF02BE`: `RAM_GM_BANK_SEL` (`0=WOPN 128`, `1..GM_TFI_BANKS=Packs`, `N+1=RANDOM MIX`, `N+2=RANDOM CH`, `N+3=RANDOM BAR`, `N+4=CHAOS FULL`)
* `$FF02C0`: `RAM_GM_BANK_LIVE` (`1=Live mid-song GM BANK remap ON` [default], `0=Wait for next $C0`)
* Next free even Work RAM address: **`$FF02C2`**.

---

## 5. Planned Next Steps (When Resuming)
1. **Additional Randomizer Modes (User Interest):**
   * Per-Note Pitch/Octave Octave-Jump Roulette, Random Synth Articulation (`[POLY]`..`[ARP]`) per bar, or Random `GTR/PNO WARP` (`OFF/MYST/ALIEN/DRIFT`) per bar.
2. **Optional Multi-Format FM Importer (`fm_importers.py`):**
   * `.vgi`, `.dmp`, `.opm`, `.fui`, `.gyb`, `.eif`, `.y12`, `.ff` loaders when test sample files are available.
