# HANDOFF DOCUMENT \u2014 12-Tone Torus & Harmonic Atlas (Sega Genesis / Mega Drive)
**Current Verified Build:** `v432a3` (`generate_12_tone_torus-v432a3-cc0.py` -> `12ttest432a3.bin`)  
**Next Release Target:** `v433` (`generate_12_tone_torus-v433-cc0.py` -> `12_tone_torus_v433.bin`)  
**Baseline Anchor:** `generate_12_tone_torus-v432-cc0.py` (60 scales, 80 modulations, Plane B XL 565/672 tiles at `$0230..$0464`, Z80 hash `1807f3dfd530`, `PCMWaveBank=$002000`)

---

## 1. What Was Built & Verified in `v432a1` -> `v432a3`

### A. Page 2 Setting ID `60`: `POLY VOICES : ` (`RAM_POLY_VOICES` @ `$FFAE28`)
* **Menu Location:** Settings Overlay -> Page 2 (`MenuPage2IDs`, count `18`), Row 16 (`ID 60`), right below Row 15 `PAD SUSTAIN : ` (`ID 59`).
* **6 Symmetrical Modes (`ValPolyVoicesNames`, 13 bytes each):**
  * `0`: `'3-VOICE (DEF)'` \u2014 Default at boot & `RESET ALL`. 100% bypasses all new multi-voice code so v432 `[POLY]` behavior runs byte-for-byte untouched.
  * `1`: `'5-VOICE STEAL'` \u2014 Up to 5 simultaneous YM2612 FM voices (`Ch1\u2013Ch3` Bank 0 + `Ch4\u2013Ch5` Bank 1), oldest-note stealing when > 5 notes are pressed.
  * `2`: `'4-VOICE STEAL'` \u2014 Up to 4 simultaneous FM voices (`Ch1\u2013Ch4`), oldest-note stealing when > 4 notes are pressed (`Ch5` remains free for Delay Tap 2).
  * `3`: `'3-VOICE STEAL'` \u2014 Up to 3 simultaneous FM voices (`Ch1\u2013Ch3`), oldest-note stealing when > 3 notes are pressed (`Ch4\u2013Ch5` remain free for Stereo Delay).
  * `4`: `'4-VOICE HOLD '` \u2014 Up to 4 simultaneous FM voices (`Ch1\u2013Ch4`), ignores 5th+ notes until a held key is released.
  * `5`: `'5-VOICE HOLD '` \u2014 Up to 5 simultaneous FM voices (`Ch1\u2013Ch5`), ignores 6th+ notes until a held key is released.

### B. Dedicated Work RAM Block (`$FFAE28..$FFAE41`, Word-Aligned)
* `RAM_POLY_VOICES` (`$FFAE28`, 1W): Active mode (`0..5`, default `0`).
* `RAM_PV5_BTNS` (`$FFAE2A..$FFAE33`, 5W): Active button index (`0..11`, or `$FFFF` if free) per FM slot `0..4`.
* `RAM_PV5_AGES` (`$FFAE34..$FFAE3D`, 5W): Monotonic attack timestamp per FM slot `0..4` for oldest-note stealing.
* `RAM_PV5_TICK` (`$FFAE3E`, 1W): Monotonic age counter incremented on each note attack.
* `RAM_PV5_OLD_D4` (`$FFAE40`, 1W): Previous frame's 12-bit held mask `d4`, used to isolate newly pressed rising-edge buttons (`new_d4 = d4 & ~RAM_PV5_OLD_D4`).

### C. Gated Engine & Subsystem Integrations (`100% bypassed when RAM_POLY_VOICES == 0`)
1. **`.PolyModeMultiVoice` (local subroutine inside `UpdateLiveScaleSynth`)**:
   * **Release pass**: Scans active slots `0..max_voices-1`; releases any slot whose button is no longer held in `d4` and sends YM2612 Key-Off (`$00..$02` for slots `0..2`, `$04..$05` for slots `3..4`).
   * **Edge-filtered allocation/steal pass**: Computes `new_d4 = d4 & ~RAM_PV5_OLD_D4` so only newly pressed buttons allocate or steal slots\u2014preventing 60 Hz round-robin voice stealing when `held_buttons > max_voices` while preserving the Row 23 Mandolin (`ApplyMandolinXYZ`) rising-edge pulses.
   * **Dynamic Delay Yield**: Claiming slot `3` (`Ch4`) clears `RAM_DLY_T1`/`R1`; claiming slot `4` (`Ch5`) clears `RAM_DLY_T2`/`R2`.
2. **`TrimPadSusToVoices`**: Scales `[POLY]` `PAD SUSTAIN` voice cap from `3` up to `PolyMaxVoicesTbl[mode]` (`3`, `4`, or `5` voices) so sustained chords hold all 4 or 5 notes.
3. **`UpdateDelayPedal`**: Dynamically yields Tap 1 (`Ch4`) only when `RAM_PV5_BTNS+6 >= 0` and Tap 2 (`Ch5`) only when `RAM_PV5_BTNS+8 >= 0`, allowing 1\u20133 note leads/triads to retain full stereo delay even in 5-voice mode.
4. **`ForwardJoypadLink` (Dual-Genesis Link)**: Dynamically sets Master overflow threshold to `max_voices + 1` (`4`, `5`, or `6`), routing notes `1..5` locally on Master and overflowing note `6+` across Port 2 to Slave (up to **11 FM voices total** across two consoles).
5. **Lifecycle Cleanup**: `ClearPoly5Voices` zeroes slots, ages, tick, and `RAM_PV5_OLD_D4` (and silences `Ch1..Ch5` when `RAM_POLY_VOICES != 0`) on boot, `RESET ALL`, `.KillAllLive` (articulation switch), `ResetLiveVoicesOnSlotSwitch`, and `.EditPolyVoices`.

---

## 2. Current Workspace Files (`~/test3/testmore/`)
* `generate_12_tone_torus-v432-cc0.py` \u2014 Clean v432 baseline
* `generate_12_tone_torus-v432a1-cc0.py` \u2014 Step 1 (RAM + Page 2 ID 60 UI + `ClearPoly5Voices`)
* `generate_12_tone_torus-v432a2-cc0.py` \u2014 Step 2 (`.PolyModeMultiVoice` + Sustain/Delay/Dual-Link hooks)
* `generate_12_tone_torus-v432a3-cc0.py` \u2014 Step 3 (`RAM_PV5_OLD_D4` edge-only allocation fix)
* `12ttest432a3.asm` / `12ttest432a3.bin` \u2014 Verified `--no-album` test ROM (`PASS` in `verify_rom.py`)
* `patches/` \u2014 Extracted from `archive_old_subdirs.tar.xz` (`tfi_patches_clean.zip`, `gmpatches/*.wopn`, `lucky_62586_bell_pluck.tfi`)

---

## 3. Immediate Next Steps (Rolling `v433`)
1. **Cut & Verify Clean `v433` Release (`--no-album` quick test or full album build)**:
   ```bash
   cp generate_12_tone_torus-v432a3-cc0.py generate_12_tone_torus-v433-cc0.py
   python3 generate_12_tone_torus-v433-cc0.py --genesis-asm 12_tone_torus_v433.asm
   /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v433.bin 12_tone_torus_v433.asm
   python3 verify_rom.py 12_tone_torus_v433.bin
   ```
2. **Optional Comment Hygiene Pass**: Expand any abbreviated inline comments in `PolyModeMultiVoice` / `TrimPadSusToVoices` / `UpdateDelayPedal` to full architectural style before archiving `v433`.
3. **Future Feature Backlog (Deferred)**:
   * Investigate advanced Dual-Link multi-console edge cases noted during testing.
   * Keep `PDF/Book` pre-section (`orig_pre`) and `CLI/Main` post-section (`orig_post`) byte-identical to `v413` / `v432`.
