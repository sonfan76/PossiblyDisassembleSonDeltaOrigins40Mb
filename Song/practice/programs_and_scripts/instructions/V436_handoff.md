# 12-Tone Torus & M68K Free the Software Album ROM \u2014 `v436` Handoff

## 1. Current Promoted Baseline (`v436`)
* **Generator Script:** `generate_12_tone_torus-v436-cc0.py` (CC0 1.0 Public Domain)
* **Primary Staging / Verified ROM:** `12t436.bin` (with `12ttest435a.bin` promoted directly from `make_v435a_1.py`)
* **PDF / Book Compendium Invariant:** Byte-for-byte identical to `v413` (`60` scales/arpeggios, `20` modulation playbook chains, `--flyleaves`, `--section-breaks`, `--print-on-demand` paperback + hardcover, `--page-fill`).

## 2. What Changed in `v436` (from `v435` / `v435a`)
* **Restored Regular `[POLY]` + `PING-PONG` Left/Right Alternation (`LoadFMPatch0` -> `.PingPongPan`):**
  * In `v435`, setting `RAM_STEREO_PAN_PINGPONG_LATCH_ONLY_NORMAL_RESETS` (`$FFAE46`) to `1` forced `move.w #1,RAM_PAN_FLIP` in `[POLY]` (`RAM_ARTIC_MODE == 0`), locking every `[POLY] + PING-PONG` note (and external MIDI notes when `RAM_ARTIC_MODE == 0`) to Hard Left (`$80`) instead of alternating Left (`$80`) <-> Right (`$40`).
  * `v436` separates regular `[POLY]` Left/Right alternation (`RAM_PAN_FLIP` at `$FF00F6`) from the `[HARM]` stereo-phase latch (`RAM_HARM_PAN_PHASE` at `$FFAE48`):
    * **Regular `[POLY]` + `PING-PONG`:** Always toggles `eori.w #1,RAM_PAN_FLIP` on every note (restoring exact `v434` Left/Right bounce across Joypad `[POLY]` and MIDI), while simultaneously arming `move.w #1,RAM_HARM_PAN_PHASE` one-way.
    * **Inverted `[HARM]` Stereo Harmony Phase Latch:** In `[HARM]` / `[T+HRM]` / `[ARPH]` / `[TARPH]` (and all `RAM_ARTIC_MODE != 0` modes), `.PingPongPan` toggles `eori.w #1,RAM_HARM_PAN_PHASE` twice per note (`Ch1 Lead = Right $40`, `Ch2 Harmony = Left $80` when Phase 1 is armed), preserving the bar-to-bar `NORMAL <-> PING-PONG` twin-lead swap without disarming on subsequent `[POLY]` ping-pong notes.
    * **Auto-Reset on `[POLY]` + `NORMAL` (`$FFAE44 = 1`) or `RESET ALL`:** Playing 1 note in `[POLY]` + `NORMAL` (or triggering `RESET ALL`) clears both `RAM_PAN_FLIP` and `RAM_HARM_PAN_PHASE` back to `0`.
* **Preserved `v435` `STEREO PAN` Row 9 Menu Guard (`$FFAE42`):**
  * When `P1 A/B/C` (`$FF0144`) = `3 NOTES (-3)` AND the Settings Overlay highlights Page 1 Row 9 (`STEREO PAN`), Pad 1 `A/B/C` play notes `-3/-2/-1` live without cycling slots or closing the menu.

## 3. Work RAM Allocation Map (`$FFAE40..$FFAE48`)

| Address | Symbol | Size | Default | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `$FFAE42` | `RAM_MENU_STEREO_PAN_ABC_NOTES_SPECIALPLEADING` | 1W | `1` | `1` = Pad 1 A/B/C play notes `-3/-2/-1` when hovering on Page 1 Row 9 (`STEREO PAN`); `0` = legacy `v434` menu behavior |
| `$FFAE44` | `RAM_STEREO_PAN_POLY_NORMAL_RESET_PHASE_LATCH` | 1W | `1` | `1` = 1 note in `[POLY] + NORMAL` resets `RAM_PAN_FLIP` & `RAM_HARM_PAN_PHASE` to `0`; `0` = persistent latch |
| `$FFAE46` | `RAM_STEREO_PAN_PINGPONG_LATCH_ONLY_NORMAL_RESETS` | 1W | `1` | `1` = separate `[POLY]` `RAM_PAN_FLIP` L/R toggle + one-way `RAM_HARM_PAN_PHASE = 1` arm; `0` = legacy `v434c` shared `RAM_PAN_FLIP` |
| `$FFAE48` | `RAM_HARM_PAN_PHASE` | 1W | `0` | Dedicated `[HARM]` / multi-voice stereo phase latch (`0` = Ch1 L / Ch2 R; `1` = Ch1 R / Ch2 L) |
| **`$FFAE4A`** | *(Next Free Even Work RAM)* | \u2014 | \u2014 | **Next available even-aligned Work RAM address for `v436a+`** |

## 4. Verification Checklist & Build Commands
```bash
# 1. Generate 68k assembly & assemble primary v436 ROM
python3 generate_12_tone_torus-v436-cc0.py --genesis-asm 12t436.asm --no-album
/opt/BIN/vasmm68k_mot -Fbin -o 12t436.bin 12t436.asm
python3 verify_rom.py 12t436.bin

# 2. Build all 6 flashcart / emulator ROM tiers & pack JA grimoire bundle
./build_flashcarts.sh 436
```
