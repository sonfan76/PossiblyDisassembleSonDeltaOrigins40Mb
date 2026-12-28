# 12-Tone Torus & M68K Free the Software \u2014 `v435` Engineering Handoff

**Current Baseline:** `generate_12_tone_torus-v435-cc0.py`  
**Previous Milestone:** `v434` (`generate_12_tone_torus-v434-cc0.py`)  
**Staged via:** `make_v434a_1.py` -> `make_v434a_2.py` -> `make_v434a_3.py` -> `make_v434a_5.py` -> promoted to `v435`  
**License:** CC0 1.0 Universal (Public Domain)  
**Target Hardware:** Sega Genesis / Mega Drive (Motorola 68000 @ 7.67 MHz, Yamaha YM2612, TI SN76489 PSG, Z80 @ 3.58 MHz, VDP)  
**Build Environment:** Devuan Linux (`/opt/BIN/vasmm68k_mot`, Python 3, `weasyprint`, `verify_rom.py`, BlastEm)

---

## 1. What Changed in `v435`

### A. `STEREO PAN` + `P1 A/B/C = 3 NOTES (-3)` Menu Guard (`$FFAE42`)
* **Problem Solved:** When `P1 A/B/C` (`RAM_P1_ABC_NOTES`, `$FF0144`) was set to `3 NOTES (-3)` (`1`) so Controller 1 plays 6 notes (`A/B/C` = `-3/-2/-1`, `X/Y/Z` = `1/2/3`) while highlighting **`STEREO PAN`** (`Page 1`, `Row 9`) inside the Settings Overlay, pressing `A` accidentally cycled `[GTR] -> [PNO] -> [PCM]` (`CycleLiveSlotInMenu`) and pressing `B` or `C` closed the menu (`.HsiClose`).
* **Fix (`HandleSettingsInput`):** When `RAM_MENU_STEREO_PAN_ABC_NOTES_SPECIALPLEADING` (`$FFAE42`, default `1`) is non-zero AND `RAM_P1_ABC_NOTES != 0` AND `RAM_MENU_PAGE == 0` AND `RAM_MENU_ROW == 9`, `HandleSettingsInput` sets `RAM_A_USED = 1` (if `A` was pressed) and masks `andi.w #$FF8F,d2` (clearing `A` bit 6, `C` bit 5, `B` bit 4) before `.HsiStdABC`.
* **Result:** All 6 buttons on Controller 1 (`A/B/C/X/Y/Z`) play notes `-3..-1, 1..3` cleanly while D-Pad Left/Right toggles `STEREO PAN` live. Every other row and tab in the menu behaves 100% identically to `v434`.

### B. Emergent Musical Feature \u2014 Persistent `RAM_PAN_FLIP` (`$FF00F6`) Stereo-Phase Latch & Auto-Reset (`$FFAE44` / `$FFAE46`)
* **How It Works:**
  * In `[POLY]` (`RAM_ARTIC_MODE == 0`), `LoadFMPatch0` executes **once** per note strike.
  * In `[HARM]` / `[T+HRM]` / `[ARPH]` / `[TARPH]` (`RAM_ARTIC_MODE != 0`), `LoadFMPatch0` executes **twice** per note strike (Ch 1 Lead, then Ch 2 Harmony), flipping `RAM_PAN_FLIP` (`$FF00F6`) twice and locking its stereo parity:
    * **Phase 0 (`RAM_PAN_FLIP == 0`):** Ch 1 Lead = Hard Left (`$80`), Ch 2 Harmony = Hard Right (`$40`) (matches `OB-XA WIDE`).
    * **Phase 1 (`RAM_PAN_FLIP == 1`):** Ch 1 Lead = Hard Right (`$40`), Ch 2 Harmony = Hard Left (`$80`). Switching between `NORMAL` (`Ch 1 = L+R $C0`, `Ch 2 = R $40`) and `PING-PONG` (`Ch 1 = R $40`, `Ch 2 = L $80`) in `[HARM]` swaps Lead & Harmony across stereo speakers and shifts L/R channel summing, producing an audible bar-to-bar harmonic voicing lift.
* **Step-by-Step Usage:**
  1. **Arm (Enable Phase 1):** Select `[POLY]`, set `STEREO PAN` = `PING-PONG`, and play **1 note**. With `RAM_STEREO_PAN_PINGPONG_LATCH_ONLY_NORMAL_RESETS` (`$FFAE46`, default `1`), `[POLY] + PING-PONG` sets `move.w #1,RAM_PAN_FLIP` (one-way arm so playing multiple notes in `[POLY] + PING-PONG` never accidentally disarms it).
  2. **Jam:** Switch to `[HARM]` (with `STEREO PAN` highlighted and `P1 A/B/C = 3 NOTES (-3)`) and toggle `NORMAL <-> PING-PONG <-> PIANO 5-V` bar-to-bar.
  3. **Disarm (Return to Phase 0):** Switch back to `[POLY]` (`RAM_ARTIC_MODE == 0`), set `STEREO PAN` = `NORMAL` (`0`), and play **1 note** (`clr.w RAM_PAN_FLIP` via `$FFAE44`, default `1`), OR select **`RESET ALL`**.

---

## 2. Work RAM Allocation Map (`$FFAE42`\u2013`$FFAE47`)

| Symbol | Address | Size | Default | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `RAM_MENU_STEREO_PAN_ABC_NOTES_SPECIALPLEADING` | `$FFAE42` | Word (2B) | `1` | `1` = suppress `A`/`B`/`C` menu actions on Page 1 Row 9 (`STEREO PAN`) when `P1 A/B/C = 3 NOTES (-3)`; `0` = legacy `v434` behavior |
| `RAM_STEREO_PAN_POLY_NORMAL_RESET_PHASE_LATCH` | `$FFAE44` | Word (2B) | `1` | `1` = playing a note in `[POLY]` + `NORMAL` resets `RAM_PAN_FLIP` (`$FF00F6`) to `0`; `0` = keep persistent `v434b` latch |
| `RAM_STEREO_PAN_PINGPONG_LATCH_ONLY_NORMAL_RESETS` | `$FFAE46` | Word (2B) | `1` | `1` = `[POLY]` + `PING-PONG` only arms `0 -> 1` (only `[POLY] + NORMAL` or `RESET ALL` clears); `0` = legacy `0 <-> 1` toggle |
| **Next Free Even-Aligned Work RAM** | **`$FFAE48`** | \u2014 | \u2014 | **Start all `v435a`+ Work RAM allocations at `$FFAE48`** |

All three hidden Work RAM words are initialized to `1` in `EntryPoint` and restored to `1` in `.HsiResetAll`.

---

## 3. Build & Verification Commands (`v435`)

```bash
# 1. Baseline 512 KiB / 1 MiB ROM (--no-album)
python3 generate_12_tone_torus-v435-cc0.py --genesis-asm 12t435.asm --no-album
/opt/BIN/vasmm68k_mot -Fbin -o 12t435.bin 12t435.asm
python3 verify_rom.py 12t435.bin

# 2. Test in BlastEm
blastem 12t435.bin
```

---

## 4. Non-Negotiable Invariants for Future `v435a`+ Work

1. **Preserve `.NormPan0` & `.PingPongPan` Phase Latch:** Never unconditionally `clr.w RAM_PAN_FLIP` inside `.NormPan0` or `.ObCh3` when `RAM_ARTIC_MODE != 0`; doing so destroys the bar-to-bar `[HARM]` `NORMAL <-> PING-PONG` stereo voicing progression.
2. **Bank-1 Contiguous Z80 Audio Pinning:** `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (WAV 00..16) MUST remain contiguous below `$008000` (Bank 0).
3. **Z80 Cycle-Counted Driver (`$0000..$00B8`):** Never alter `Z80DriverBin` instruction counts.
4. **PDF/Book Compendium Parity (`v413`):** Never modify anything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` or below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`.
5. **No Triple Quotes in Emitted ASM:** Always write new 68k assembly lines as individual single-line double-quoted strings with inline `;` comments.
