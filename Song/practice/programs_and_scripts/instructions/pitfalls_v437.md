# 12-Tone Torus — Engineering & AI Pitfalls Document (`v437`)

**Baseline:** `generate_12_tone_torus-v437-cc0.py` (`12t437.asm` -> `12t437.bin`)  
**Purpose:** Prevent regressions, context-window hallucinations, hardware-specific YM2612/Z80 bugs, and patching errors in future development sessions.

---

## 1. AI & Context-Window Pitfalls (Process Rules)

1. **Never Trust Memory-Based Code Audits on 12,000+ Line Generators:**
   * Large generator scripts exceed reliable recall in long chat threads. Any AI asked to audit or guess bugs without reading exact lines will hallucinate non-existent bugs (e.g., falsely claiming `addq.b #1,d1` is missing in `.PmmvPreKo` or claiming `ScaleTable` indexing is broken).
   * **Rule:** Always extract the exact 10–25 lines via `grep -n -C 12 "<label>" generate_12_tone_torus-v437-cc0.py` (or upload split parts) before diagnosing or patching.
2. **Never Use Inline `python3 -c` Regex One-Liners or Triple-Quoted Strings to Patch:**
   * Regex replacements fail silently on whitespace/tab variations, and triple-quoted strings corrupt emitted 68k assembly lists.
   * **Rule:** Always write a standalone `make_vXXXa_N.py` script using `B_MK`/`E_MK` hard fences, `rep_once(s, old, new, label)` (`assert cnt == 1`), single-line double-quoted assembly strings, and `compile(out, DST, "exec")` validation.
3. **Never Alter Non-6-Voice Code Paths Unintentionally:**
   * Any new 6-voice (`POLY6`) logic **must** be strictly gated on `RAM_POLY_VOICES_6VOICE_FM_CH6` (`$FFAE4A == 1`) so 3-, 4-, and 5-voice modes and non-`[POLY]` articulations retain 100% parity.

---

## 2. YM2612 Hardware & Ch6 (`POLY6`) Pitfalls

1. **YM2612 Register `$28` Channel Gap (`$03` is Invalid):**
   * YM2612 Key-On/Off register `$28` maps channels `0..2` to `$00..$02` (Bank 0 Ch1–Ch3) and channels `3..5` to **`$04, $05, $06`** (Bank 1 Ch4–Ch6)—skipping `$03`.
   * Any slot-to-channel conversion for register `$28` **must** add `1` when `slot >= 3` (`3->$04`, `4->$05`, `5->$06`).
2. **YM2612 Register `$2B` (DAC Enable) vs. Ch6 FM:**
   * Setting `$2B = $80` routes Ch6 to the Z80 DAC and mutes Ch6 FM output (though Ch6 FM envelopes continue running internally).
   * In `v437`, `SendDrumToZ80` sets `$2B = $80` on Kick/Snare hits (`RAM_DAC_REM = 3` frames / ~50 ms), and `.JamNoTail` restores `$2B = $00` (FM mode) as soon as `RAM_DAC_REM` hits `0`.
   * **Pitfall:** Never remove the `$2B = $00` restoration in `.JamNoTail` or `.PmmvLoadB1`, or Ch6 FM will stay permanently muted after the first 808 drum hit. Conversely, never remove `.PmmvSkipCh6` (`tst.w RAM_DAC_REM`), or Ch6 FM key-ons will overwrite active drum DAC output mid-transient.
3. **Slot 5 (`RAM_PV6_BTN5` / `RAM_PV6_AGE5`) Non-Contiguous RAM Layout:**
   * Slots `0..4` live contiguously in `RAM_PV5_BTNS` (`$FFAE2A..$FFAE33`) and `RAM_PV5_AGES` (`$FFAE34..$FFAE3D`), while **Slot 5 (Ch6)** lives separately at **`RAM_PV6_BTN5` (`$FFAE4C`)** and **`RAM_PV6_AGE5` (`$FFAE4E`)** to preserve `v432a` RAM layout parity.
   * **Pitfall:** Any loop scanning all 6 voice slots (`0..5`) **must** explicitly redirect `a2`/`a0` to `RAM_PV6_BTN5` (`$FFAE4C`) or `RAM_PV6_AGE5` (`$FFAE4E`) when `slot == 5`—incrementing past slot 4 (`$FFAE34`) reads `RAM_PV5_AGES[0]` instead of Slot 5!
4. **`VoiceDetuneTbl` Is 5 Bytes Wide (Not 6):**
   * `VoiceDetuneTbl` has `5 rows x 5 bytes = 25 bytes` (`mulu.w #5,d0`), followed immediately by `even` (`$00` padding byte at offset 25).
   * Voice 6 (`d5 = 5`) currently reads `0` static detune across all static modes (safe, center-anchored). If `VoiceDetuneTbl` is ever expanded to 6 columns in the future, **both** `mulu.w #5,d0` in `ApplyVoiceDetune` and all 5 `dc.b` rows **must** be updated together.

---

## 3. Master-Slave Dual-Genesis Link Pitfalls

1. **Overflow Must Check Occupied Local Slots, Not Raw Held Button Popcount:**
   * Counting raw held buttons (`d1 >= 7`) fails when a player holds 6 notes, overflows a 7th note to the Slave, releases one of the first 6 notes, and presses a new note—raw popcount is still `>= 7`, which falsely leaks the new local note onto the Slave.
   * **Rule (`v437`):** Always verify all 6 local slots (`RAM_PV5_BTNS[0..4]` + `RAM_PV6_BTN5`) are actively occupied (`d1 == 6`) before transmitting overflow notes to the Slave.
2. **Disable Local Voice-Stealing When `MASTER TX` Link Overflow Is Active:**
   * In `6-VOICE STEAL` (mode `4`), `PolyStealModeTbl` is `1`. Without the `RAM_LINK_ROLE == 1` (`MASTER TX`) + `RAM_LINK_SRC != 0` guard in `.PolyModeMultiVoice`, pressing a 7th+ button both forwards the note to the Slave **and** steals a local voice on the Master.
   * **Rule (`v437`):** Keep the no-steal guard in `.PolyModeMultiVoice` when `MASTER TX` Joypad forwarding is active.
3. **MIDI 6-Voice Handoff (`ForwardNoteOnToSlave` / `ForwardNoteOffToSlave`) Is Still Separate:**
   * `v437` fixed the **Joypad/Controller** 6-voice Master-Slave handoff (`ForwardJoypadLink` + `.PolyModeMultiVoice`). External MIDI input (`ProcessMIDIByte` -> `ForwardNoteOnToSlave`) has not yet been audited for 6-voice overflow parity.

---

## 4. Emulator & Testing Pitfalls (BlastEm)

1. **Keyboard Ghosting / Matrix Masking on 6+ Simultaneous Keys:**
   * Standard laptop/USB keyboards mask 3+ simultaneous letter keys on the same scan matrix, making it look like Voice 6 or 7th-button Slave overflow is broken when the OS never even sent the keypress.
   * **Rule:** Always test 6–7+ note chords using `blastem_poly6_test.cfg` (modifier keys `lshift`, `lctrl`, `lalt`, `space`, `ralt`, `rshift` for Pad 1 + `q`, `u`, `o`, `j`, `l`, `;` for Pad 2).
2. **Missing `up gamepads.1.up` in Custom BlastEm Configs:**
   * When editing `bindings -> keys` in BlastEm `.cfg` files, verify `up`, `down`, `left`, and `right` are all present for `gamepads.1`.
3. **Single-Instance BlastEm Cannot Play Overflow Audio:**
   * A single BlastEm window only emulates one YM2612 (6 FM channels max). Overflow notes `7..12` are transmitted out Controller Port 2 serial TX (`SendDualLink3B`) and require two linked BlastEm instances (`start_dual_genesis_studio.py -c blastem_poly6_test.cfg`) to hear Slave audio.
