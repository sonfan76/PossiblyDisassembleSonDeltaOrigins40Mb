# 12-Tone Torus (`v246`) \u2014 Controller, Audio & CLI Reference + Engineering Postmortem

**Date:** December 7, 2026  
**Project:** `generate_12_tone_torus-v246-cc0.py` (CC0 1.0 Public Domain)  
**Target Hardware:** Sega Genesis / Mega Drive (`68000` + `YM2612` + `SN76489` + `Z80`) & Python 3 / WeasyPrint

---

## Part I: Sega Genesis 6-Button Controller Reference

### 1. Live Screen Navigation & Performance Controls (`RAM_MENU_OPEN == 0`)

| Input | Action |
| :--- | :--- |
| **Pad 1 D-Pad Left / Right** | Step through the **48 scales** (`01/48` .. `48/48`) |
| **Pad 1 D-Pad Up / Down** | Transpose **Root Key** (`C` .. `B`, `12` semitones) |
| **Pad 1 `A`** | Cycle **Instrument / Wave** (`00..35` built-in FM patches, `128..255` custom `.wopn`, or `00..07` PCM waves) |
| **Pad 1 `B`** | Cycle **Playback Mode** (`[GTR]` Guitar -> `[PNO]` Piano -> `[PCM]` Z80 Wavetable -> `[ALB]` Album) |
| **Pad 1 `C`** | Cycle **CRAM Color Palette** (`0..4`) |
| **Pad 1 `Start`** | In `[ALB]`: toggle **Play / Pause**; in `[GTR]`/`[PNO]`/`[PCM]`: run **Scale Audition** (`PlayScale`) |
| **Pad 1 `Mode`** | Cycle **Articulation Engine** (`POLY`, `LEGA`, `HARM`, `DUAL`, `DUAL+`, `P+ARP`, `D+ARP`, `TRIPL`, `TRPL+`, `T+ARP`, `T+HRM`, `TARPH`, `ARPH`, `ARP`) |
| **Pad 1 `Mode + Start`** | Open / close the **Settings Overlay** (`DrawSettingsOverlay`) |
| **Pad 1 `Mode + Up / Down`** | Shift playable **Octave** (`OCT 1` .. `OCT 7`, default `OCT 4`) |
| **Pad 1 `X`, `Y`, `Z`** | Play **Scale Degrees 1, 2, 3** live (polyphonic or monophonic per articulation) |
| **Pad 2 `A`, `B`, `C`** | Play **Scale Degrees 4, 5, 6** live |
| **Pad 2 `X`, `Y`, `Z`** | Play **Scale Degree 7, Octave 1, Octave 2** live |
| **Pad 2 D-Pad Up / Down** | Cycle **Album Track** (`01..10`) when in `[ALB]` mode |

### 2. Settings Overlay Navigation (`Mode + Start`, `RAM_MENU_OPEN == 1`)

* **D-Pad Up / Down:** Move cursor across **Rows `0..16`** (`NUT BAR` at Row 14, `RESET ALL` at Row 15, `EXIT MENU` at Row 16).
* **D-Pad Left / Right / `A` / `B` / `C`:** Adjust the active setting (or trigger `RESET ALL` / `EXIT MENU`).
* **`Start` or `Mode + Start`:** Close the overlay immediately and return to live play.

---

## Part II: 9-Voice Hybrid Audio Architecture

The ROM drives all three Sega Genesis sound chips simultaneously from a 60 Hz (NTSC) / 50 Hz (PAL) VBlank interrupt loop:

1. **YM2612 4-Operator FM Synthesizer (`6` Channels, `$A04000\u2013$A04003`):**
   * **Channels 0\u20132 (Part I) & Channels 3\u20135 (Part II):** Allocated dynamically by the polyphonic voice allocator (`NoteOnPoly` / `ArpTick`), supporting up to 6 simultaneous FM voices in `POLY`, `DUAL`, `TRIPL`, and `ARP` modes.
   * **Patch Bank:** 36 built-in CC0 4-operator FM instruments (`00: SHRED` through `35: SUB BASS`), plus optional `.wopn` bank injection (`--wopn`) mapped into slots `128..255`.
2. **Z80 Software PCM & 808 Drum Driver (`~37.6 kHz`, `$A00000\u2013$A01FFF`):**
   * **Dedicated Z80 Loop:** Runs continuously out of Z80 SRAM (`$A00000`), streaming 8-bit unsigned samples to YM2612 Channel 6 DAC (`$2A`) with zero 68000 bus contention during VBlank.
   * **Dual-Channel Mixing (`[PCM]` & `[ALB]`):** Mixes a pitch-tracked melodic wavetable voice (`RAM_PCM_TUNE_K` = `206` NTSC / `208` PAL) with 808 kick (`DACKickPCM`) and snare (`DACSnarePCM`) percussion triggers.
3. **SN76489 Programmable Sound Generator (`3` Square + `1` Noise, `$C00011`):**
   * Provides harmonic sub-bass reinforcement (`Ch 0`), fifth/octave chime accents (`RING CHIME`, `Ch 1\u20132`), and hi-hat/percussion transients (`Ch 3` white noise) synchronized with the FM and Z80 engines.
4. **Microtonal & Historical Temperament Engine (`RAM_TEMPERAMENT` `$FF00F8`):**
   * **Equal 12-TET (`0`):** Standard `1200`-cent octave across `440 Hz`, `432 Hz`, `444 Hz`, and `415 Hz`.
   * **Rameau 1726 (`1`) / Custom Scala (`.scl`):** Recomputes the 13-entry `RAM_ROT_FNUM` (`$FF0120`) lookup table on the fly, supporting both **Fixed-C** and **Follow-Root** (`RAM_TEMP_ROT`) wolf-fifth anchoring.

---

## Part III: Python CLI Cheatsheet (`generate_12_tone_torus-v246-cc0.py`)

| Command / Flag | Output & Purpose |
| :--- | :--- |
| `--genesis-asm <out.asm>` | Export complete `vasmm68k_mot` 68000 source (with built-in 10-track album) |
| `--no-album --genesis-asm <out.asm>` | Export compact ROM without album sequence data |
| `--wopn <bank.wopn>` | Inject external OPN2/YM2612 `.wopn` patches into FM slots `128..255` |
| `--scl <tuning.scl>` | Load a custom Scala `.scl` tuning file into the secondary temperament slot |
| `--book --theme <name> -o <out.pdf>` | Generate the full 34-page 48-scale reference compendium |
| `--covers-theme <name>` | Set cover palette (`grimoire`, `light`, `dark`, `stained_glass`, `cathedral`, etc.) |
| `--front-cover-only` / `--back-cover-only` | Emit single-sided cover PDFs for print imposition |
| `--svg-dir <dir>` | Export standalone vector SVGs for every scale torus |
| `--nut-style <outside\|flush\|none>` | Set PDF fretboard nut bar rendering style |
| `--nut-color <preset_or_hex>` | Set PDF nut bar color (`grey`, `gold`, `brass`, `bone`, `priest`, `jp86`, etc.) |
| `--24frets` | Extend PDF guitar fretboard diagrams from 15 frets to 24 frets |
| `--atlas-1pp` / `--atlas-4pp` | Generate multi-instrument 1-page-per-scale or 4-pages-per-scale atlases |
| `--transitions-only` | Generate modal/chord transition playbook PDF |
| `--list-scales` / `--list-themes` | Print all 48 built-in scales or 14 themes to stdout |

---

## Part IV: Engineering Postmortem \u2014 What Went Wrong, Why, and Lessons Learned

Building a hardware-accurate Sega Genesis ROM alongside a 63-test PDF/SVG generator surfaced several subtle hardware traps and workflow pitfalls. Documenting them prevents repeating them in future milestones.

### 1. Where We Went Wrong & Root Causes

1. **Overwriting the VDP Horizontal Scroll Table (`VRAM $FC00`) in `v227`:**
   * **What happened:** When packing extra `BOOK MEDIUM` tile variants into the unused Window nametable (`$F000..$FBFF`), a manual hex calculation (`$07E0 * 32 = $FC00`) placed 24 tiles at `$7C000003` (`VRAM $FC00`). Because `VDP Reg $0D = $3F` puts the Horizontal Scroll Table at `$FC00`, writing sprite pixels there corrupted both Plane A (`$FC00`) and Plane B (`$FC02`) X-scroll offsets, shifting the entire left half of the screen off-edge.
   * **Root cause:** Computing VDP control port longwords (`$7C000003`) mentally in hex rather than enforcing strict `< $FC00` bounds checks and zeroing `$FC00..$FFFF` after DMA.
   * **Fix:** All tile loads were bounded strictly `< $FC00` (`$79000003` / `$70000003`), and `LoadTiles` now explicitly zeroes `$FC00..$FFFF` at boot.

2. **Exceeding VDP Hardware Sprite & Scanline Limits (`32 px` Max Height, `20` Sprites/Line, `320 px`/Line):**
   * **What happened:**
     * Treating `$0300` as `8×40` (`1×5`) clipped the bottom `4 px` overhang tick of `BOOK LARGE`'s nut bar, because Genesis VDP sprites max out at `32 px` height (`$0300 = 8×32`).
     * Adding a standalone nut sprite onto `BOOK SMALL` (`4` torus wedges + `1` nut + `16` strip cells = `21` sprites on the same scanline) exceeded the VDP's `20`-sprite/scanline limit and clipped the middle scanlines of Fret 15.
     * Similarly, adding an `8 px` standalone nut sprite onto `BOOK MEDIUM` (`4 × 32 + 8 + 8 × 24 = 328 px > 320 px`) exceeded the H40 `320 px`/scanline pixel limit.
   * **Root cause:** Evaluating sprite counts per object rather than summing total active sprites and total sprite widths across every horizontal scanline (`Y`).
   * **Fix:** `BOOK LARGE`'s `40 px` nut bar was split into stacked `8×32` (`Y = 204`) + `8×8` (`Y = 236`) sprites; `BOOK MEDIUM`'s nut bar was baked directly into Fret 0's tile (`0` extra scanline sprites/pixels).

3. **Combinatorial Explosion in Paired Sprites (`BOOK MEDIUM` `v220\u2013v243`):**
   * **What happened:** Attempting to pack two frets per `24×32` sprite in `BOOK MEDIUM` required `6 × 6 = 36` `(left, right)` state combinations across `[GTR]`, `[PNO]`, `off`, `on`, and `live`. Subsetting those 36 pairs into 15\u201326 pairs inevitably caused adjacent out-of-scale notes to light up in scale colors on Whole-Tone, Phrygian Dominant, or `[PNO]` black keys, and caused Python `KeyError` crashes when dictionary fallbacks were pruned.
   * **Root cause:** Trying to compress a 36-state Cartesian product into a partial lookup table instead of testing whether single-cell sprites fit in VRAM.
   * **Fix (`v244`):** Switching `BOOK MEDIUM` to **10 single-cell `16×32` variants (`80` tiles at `$0465..$04B4`)** eliminated every lookup approximation and made all 48 scales and all 12 `[PNO]` keys 100% exact.

4. **Chat File Attachment Expiration & Clipboard Friction:**
   * **What happened:** Because uploaded `.py` and image files expire after each turn in this chat interface, intermediate patches occasionally referenced line snippets from an earlier revision or hit Firefox/X11 clipboard stalls after laptop suspend/resume.
   * **Fix:** Standardizing on self-contained Python patch scripts (`make_vXXX.py`) that read the previous `generate_12_tone_torus-vXXX-cc0.py` directly from disk, verify `py_compile`, assert byte-for-byte invariance on all audio/PDF sections, and immediately run `vasmm68k_mot` + `verify_rom.py`.

---

### 2. Core Takeaways for Future Milestones

* **Always Enforce Symbolic VRAM Boundaries:** Treat `$FC00` (HScroll), `$E000` (Plane B), `$D800` (SAT), `$C000` (Plane A), and `$4000` (16KB sprite bank boundary) as hard invariants checked in Python before emitting assembly.
* **Prefer Single-Cell State Machines Over Paired Lookup Tables:** Whenever VRAM allows (`80` tiles = `2.5 KB`), 1-sprite-per-cell eliminates `O(N²)` state-pair bugs and keeps assembly dispatch trivial.

* **Keep Regression Gates Automated: Running verify_rom.py (which locks Z80 SHA256 and PCMWaveBank alignment) alongside run_exhaustive_tests_v246.py (63/63 checks) guarantees visual tweaks never regress audio or print output.


