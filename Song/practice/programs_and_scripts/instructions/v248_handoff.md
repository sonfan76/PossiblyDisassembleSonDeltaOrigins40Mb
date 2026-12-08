# 12-Tone Torus & M68K Free the Software Album ROM \u2014 Technical Handoff Document (`v246`)

**Date:** December 7, 2026  
**License:** CC0 1.0 Universal (Public Domain Dedication)  
**Target Platforms:** Devuan Linux (Python 3 + WeasyPrint + `vasmm68k_mot`) & Sega Genesis / Mega Drive (`68000` + `YM2612` + `SN76489` + `Z80`)  
**Current Verified Milestone:** `generate_12_tone_torus-v246-cc0.py` (`63/63` automated tests passing, `0` failures)

---

## 1. Executive Summary & Release Status

`v246` represents a verified, self-contained release of the **12-Tone Torus & Dual-Instrument Loop Compendium** and its accompanying **Sega Genesis / Mega Drive 68000 ROM generator**.

* **Exhaustive Regression Suite (`run_exhaustive_tests_v246.py`):** **63 / 63 tests passed (`0` failures)** across all 14 PDF themes, front/back cover layouts, `.pk3`/`.zip`/CSS custom fonts, 12 nut bar presets, SVG exports, multi-instrument 24-fret atlases, transition playbooks, and 68000 assembly generation.
* **Sega Genesis / Mega Drive ROM (`12_tone_torus_v246_album.bin` & `12_tone_torus_v246_noalbum.bin`):**
  * **4-Mode Guitar Nut Bar (`RAM_NUT_STYLE` `$FF0140`):** `0 = NONE`, `1 = SIDES ONLY`, `2 = ACROSS ONLY`, `3 = SIDES+ACROSS` (default), plus customizable 12-bit CRAM color (`RAM_NUT_COLOR` `$FF0142`, default `$0AAA` neutral grey). Automatically suppressed in `[PNO]` (`RAM_MODE = 1`), `[ALB]` (`RAM_MODE = 3`), and `CLASSIC BLKS` (`RAM_VIS_STYLE = 3`).
  * **4-Mode Visual Presentation (`RAM_VIS_STYLE` `$FF00FE`):**
    * `0 = BOOK LARGE`: Unbroken `128×128 px` circular torus rendered on Plane B (`BookPlaneBXLTiles`, `$0230..$0464`, `565/672` tiles) paired with a vertically centered `160×32 px` 16-cell single-sprite strip (`Y_sprite = 208`, screen `Y = 80..112`, midline `Y = 96`) and `8×40 px` (`32+8 px` dual-sprite) nut bar at `X = 281`.
    * `1 = BOOK MEDIUM`: Single-cell `16×32` (`$0700`) sprite architecture (`BookMedSingleTiles`, `80` tiles at `$0465..$04B4`) with zero pair approximations across all 48 scales and all 12 `[PNO]` keys. Frets `0..11` render at sleek `28 px` height with the nut bar on Fret `0`; Frets `12..15` step up to full `32 px` `BOOK LARGE` height (`$0200..$022F`) in `[GTR]`/`[PCM]`.
    * `2 = BOOK SMALL`: Compact `92×92 px` 12-wedge sprite torus + `128×24 px` 16-cell strip.
    * `3 = CLASSIC BLKS`: Legacy Plane A 2×2 torus blocks and 1×3 vertical strip bars with sprites disabled.
  * **Settings Menu (`Mode + Start`):** `NUT BAR    :` wired at **Row 14** directly above `RESET ALL` (**Row 15**) and `EXIT MENU` (**Row 16**), leaving Rows `0..13` untouched.

---

## 2. Work RAM Map (`$FF0000\u2013$FF0200`)

| Address | Symbol | Size | Description & Valid Values |
| :--- | :--- | :--- | :--- |
| `$FF0000` | `RAM_SCALE_IDX` | Word | Active scale index (`0..47`) |
| `$FF0002` | `RAM_MODE` | Word | Active slot (`0 = [GTR]`, `1 = [PNO]`, `2 = [PCM]`, `3 = [ALB]`) |
| `$FF0004` | `RAM_KEY_ROOT` | Word | Root transpose index (`0..11`) |
| `$FF0006` | `RAM_PAL_IDX` | Word | Active CRAM palette (`0..4`) |
| `$FF0018` | `RAM_ACTIVE_MASK` | Word | Live 12-bit pitch-class bitmask for torus & strip lighting |
| `$FF001A` | `RAM_LEAD_PC` | Word | Live lead pitch class (`0..11`, or `$FFFF` when idle) |
| `$FF0050` | `RAM_INST_IDX` | Word | Active FM patch (`0..35` built-in CC0; `128..255` optional `.wopn`) or PCM wave (`0..7`) |
| `$FF0066` | `RAM_LIVE_OCT` | Word | Active playable octave (`1..7`, default `4`) |
| `$FF006A` | `RAM_TUNING_IDX` | Word | Concert pitch (`0 = 440HZ`, `1 = 432HZ`, `2 = 444HZ`, `3 = 415HZ`) |
| `$FF006C` | `RAM_ARTIC_MODE` | Word | Articulation (`0..13`: `POLY`, `LEGA`, `HARM`, `DUAL`, `DUAL+`, `P+ARP`, `D+ARP`, `TRIPL`, `TRPL+`, `T+ARP`, `T+HRM`, `TARPH`, `ARPH`, `ARP`) |
| `$FF00DC` | `RAM_PCM_TUNE_K` | Word | Z80 DAC concert-pitch multiplier (`206` NTSC 60Hz, `208` PAL 50Hz) |
| `$FF00DE` | `RAM_IS_PAL` | Word | Hardware TV standard detected from VDP status bit 0 (`0 = NTSC`, `1 = PAL`) |
| `$FF00E6` | `RAM_ROOT_HILITE` | Word | Root 0 highlight target (`0 = BOTH`, `1 = STRIP` default, `2 = OFF`) |
| `$FF00E8` | `RAM_MENU_OPEN` | Word | Settings overlay flag (`0 = closed`, `1 = open`) |
| `$FF00EA` | `RAM_MENU_ROW` | Word | Settings cursor row (`0..16`: `0..13` core, `14 = NUT BAR`, `15 = RESET ALL`, `16 = EXIT MENU`) |
| `$FF00F8` | `RAM_TEMPERAMENT` | Word | Tuning system (`0 = EQUAL 12-TET`, `1 = RAMEAU 1726` / custom `.scl`) |
| `$FF00FA` | `RAM_TEMP_ROT` | Word | Temperament anchor (`0 = FIXED C`, `1 = FOLLOW ROOT`) |
| `$FF00FE` | `RAM_VIS_STYLE` | Word | Visual mode (`0 = BOOK LARGE`, `1 = BOOK MEDIUM`, `2 = BOOK SMALL`, `3 = CLASSIC BLKS`) |
| `$FF0120` | `RAM_ROT_FNUM` | 13 Words | Cached tonic-rotated YM2612 F-Number table (`C..C'`) |
| `$FF0140` | `RAM_NUT_STYLE` | Word | Guitar nut bar style (`0 = NONE`, `1 = SIDES ONLY`, `2 = ACROSS ONLY`, `3 = SIDES+ACROSS` default) |
| `$FF0142` | `RAM_NUT_COLOR` | Word | 12-bit CRAM `0BGR` color for guitar nut bar (`$0AAA` neutral grey default) |

---

## 3. VDP VRAM Allocation & Hardware Invariants

**Critical Hardware Rules (Verified in `v246`):**
1. **HScroll Protection (`$FC00\u2013$FFFF`):** `VDP Reg $0D = $3F` places the Horizontal Scroll Table at `VRAM $FC00`. Never DMA tile data at or above `$FC00` (`$7C000003`); `LoadTiles` explicitly zeroes `$FC00..$FFFF` at boot so Plane A and Plane B X-scroll remain `0`.
2. **16KB VRAM Bank Boundary (`$4000`):** Multi-tile sprites cannot straddle `VRAM $3FFF -> $4000` (`tile $01FF -> $0200`). `BookSpriteTiles` stops at 315 tiles (`$00C0..$01FA`), placing Wedge 11 lit (`9` tiles) contiguously at `$0001..$0009`.
3. **VDP Max Sprite Height (`32 px`):** Genesis VDP sprites cap at `32 px` height (`$0300 = 8×32`). `BOOK LARGE`'s `40 px` nut bar uses two stacked sprites (`8×32` at `Y = 204` + `8×8` at `Y = 236`).
4. **H40 Scanline Limits:** Genesis VDP caps each scanline at `20` sprites and `320` sprite pixels.

| VRAM Address | Tile IDs | Count | Purpose |
| :--- | :--- | :--- | :--- |
| `$0000` | `$0000` | 1 | Transparent tile |
| `$0020\u2013$037F` | `$0001\u2013$001B` | 27 | `BookSpriteExtraTiles` (Wedge 11 lit + `BOOK SMALL` `8×24` strip) |
| `$0400\u2013$0BFF` | `$0020\u2013$005F` | 64 | `Font1BPP` Plane A ASCII HUD font |
| `$0C00\u2013$0DFF` | `$0060\u2013$006F` | 16 | Solid blocks (`$60..$67`) + Settings overlay frame (`$68..$6F`) |
| `$0E00\u2013$15FF` | `$0070\u2013$00AF` | 64 | Opaque menu font (`MenuFont`) |
| `$1600\u2013$16FF` | `$00B0\u2013$00B7` | 8 | Sonic & Tails 16×16 menu emblems |
| `$1800\u2013$3F5F` | `$00C0\u2013$01FA` | 315 | `BookSpriteTiles` (`BOOK SMALL` 24×24 torus wedges) |
| `$4000\u2013$45FF` | `$0200\u2013$022F` | 48 | `BookStripLargeTiles` (`BOOK LARGE` & `BOOK MEDIUM` Frets 12..15) |
| `$4600\u2013$8C9F` | `$0230\u2013$0464` | 565 | `BookPlaneBXLTiles` (`BOOK LARGE` 128×128 Plane B torus) |
| `$8CA0\u2013$969F` | `$0465\u2013$04B4` | 80 | `BookMedSingleTiles` (`BOOK MEDIUM` single-cell 28px frets + nut) |
| `$98A0\u2013$99DF` | `$04C5\u2013$04CE` | 10 | `BookNutLgOut` & `BookNutLgFlu` (`BOOK LARGE` nut bar sprites) |
| `$9A00\u2013$BDFF` | `$04D0\u2013$05EF` | 288 | `BookMedWedgeTiles` (`BOOK MEDIUM` 32×32 torus wedges) |
| `$BF80\u2013$BFFF` | `$05FC\u2013$05FF` | 4 | `BookNutSmFlu` (`BOOK SMALL` flush nut bar) |
| `$C000\u2013$CFFF` | `$0600\u2013$067F` | \u2014 | Plane A Nametable (`64×32` cells) |
| `$D800\u2013$D9FF` | `$06C0\u2013$06CF` | \u2014 | Sprite Attribute Table (SAT) |
| `$E000\u2013$EFFF` | `$0700\u2013$077F` | \u2014 | Plane B Nametable (`64×32` cells) |
| `$FC00\u2013$FFFF` | \u2014 | \u2014 | Horizontal Scroll Table (zeroed at boot) |

---

## 4. Build, Verification & Deployment Commands

### Build Genesis ROMs (Album & No-Album) + Verify
```bash
cd ~/test3/testmore && \
python3 generate_12_tone_torus-v246-cc0.py --genesis-asm 12_tone_torus_v246_album.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v246_album.bin 12_tone_torus_v246_album.asm && \
python3 generate_12_tone_torus-v246-cc0.py --no-album --genesis-asm 12_tone_torus_v246_noalbum.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v246_noalbum.bin 12_tone_torus_v246_noalbum.asm && \
python3 verify_rom.py 12_tone_torus_v246_album.bin 12_tone_torus_v246_noalbum.bin
```

### Generate Master Grimoire PDF Compendium
```bash
python3 generate_12_tone_torus-v246-cc0.py --book --theme light --covers-theme grimoire -o 12_tone_torus_v246_grimoire.pdf
```

### Run Exhaustive 63-Test Regression Suite
```bash
cd ~/test3/extraextratests && python3 run_exhaustive_tests_v246.py
```

---

## 5. Recommended Next Milestones

1. **Menu-Selectable Nut Bar Color (`NUT COLOR`):** Add a row or sub-option cycling `RAM_NUT_COLOR` (`$FF0142`) through theme presets (`$0AAA` Grey, `$00EE` Gold, `$04AE` Brass, `$0EEE` Bone White, `$0EC0` Cyan) and calling `ApplyPalette` (`CRAM $C010`).
2. **Fretboard Inlay Dots (`0, 3, 5, 7, 9, 12`) & `12 | 13` Octave Marker:** Render subtle inlay markers below `BOOK LARGE` (`Y_screen = 114`) to match the PDF strip layout.
3. **SRAM Battery Save (`$200001`):** Persist `Mode + Start` Settings (`RAM_HARM_INT` through `RAM_NUT_STYLE`) across power cycles on flash carts and emulators.


