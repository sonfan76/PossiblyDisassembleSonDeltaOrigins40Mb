# 12-Tone Torus — Handoff Document (`v437`)

**Current Baseline:** `generate_12_tone_torus-v437-cc0.py` (promoted from `v436a5`)  
**Previous Staging:** `generate_12_tone_torus-v436a5-cc0.py` (`12ttest436a5.bin`)  
**Build & Release Artifact:** `12t437.asm` -> `12t437.bin`

---

## 1. Summary of Changes Promoted into `v437`

All 6-voice controller polyphony and Master-Slave handoff changes from `v436a5` are now promoted to the `v437` baseline, strictly gated on `RAM_POLY_VOICES_6VOICE_FM_CH6` (`$FFAE4A == 1`, active only when `RAM_POLY_VOICES` is `4` = `6-VOICE STEAL` or `5` = `6-VOICE HOLD`). All 3-, 4-, and 5-voice modes and all non-`[POLY]` articulations execute with 100% parity.

### A. Controller 6-Voice Master-Slave Overflow (`ForwardJoypadLink`)
* **Behavior:** When `RAM_POLY_VOICES_6VOICE_FM_CH6 != 0`, `ForwardJoypadLink` scans the 6 local Master voice slots (`RAM_PV5_BTNS[0..4]` at `$FFAE2A..$FFAE33` and `RAM_PV6_BTN5` at `$FFAE4C`) against the current held button mask `d7`. Overflow packets (`$90 note 110`) are transmitted to the Slave **only** when all 6 local Master slots are actively occupied (`d1 == 6`), preventing local notes from leaking to the Slave if an earlier key lifts while an overflow key is held.

### B. Master-Slave Link No-Steal Guard (`.PolyModeMultiVoice`)
* **Behavior:** When `RAM_POLY_VOICES_6VOICE_FM_CH6 != 0`, `RAM_LINK_ROLE == 1` (`MASTER TX`), and `RAM_LINK_SRC != 0` (`ALL` or `PAD`), `.PolyModeMultiVoice` skips local oldest-voice stealing once all 6 local slots are full (`bra.w .PmmvAllocDone`), keeping Voices 1–6 locked on the Master while the Slave plays Voices 7–12.

---

## 2. Verified Hardware & Emulator Behavior

1. **6-Voice Polyphony + 7th–12th Voice Slave Overflow:** Verified working in dual-instance BlastEm (`start_dual_genesis_studio.py` + non-ghosting keymap `blastem_poly6_test.cfg`).
2. **Dynamic 808 DAC / FM Ch6 Time-Sharing (`[ROC]` Groove):** Verified working. Kick (`d4 = 1`) and Snare (`d4 = 2`) assert `$2B = $80` via `SendDrumToZ80` for 3 VBlank frames (~50 ms), hi-hats (`d4 = 3`) run independently on SN76489 PSG Noise (`$E4`), and `.JamNoTail` restores `$2B = $00` (FM mode) immediately after the 3-frame drum transient so Ch6 FM resumes seamlessly.
3. **`VoiceDetuneTbl` Safety:** 25-byte table (`5 rows x 5 bytes`) is immediately followed by `even` (`$00` padding byte at index 25), so Voice 6 (`d5 = 5`) cleanly reads `0` static detune without out-of-bounds reads.

---

## 3. Patching & Build Rules (Mandatory Invariants)

1. **Incremental Generator Pattern:** Every patch script (`make_v437a_N.py` / `make_v438a_N.py`) reads `SRC` (`generate_12_tone_torus-v437-cc0.py`), mutates only the slice strictly between `B_MK = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"` and `E_MK = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"`, verifies `orig_pre` and `orig_post` byte-for-byte parity, runs `compile(out, DST, "exec")`, and writes `DST`.
2. **Assembly Formatting:** Emit every 68000 line as an individual single-line double-quoted string (`'        "    inst    args ; comment ; [TAG]",\n'`)—never use triple-quoted blocks inside emitted assembly lists.
3. **Protected Subsystems (Do Not Touch Without Explicit Request):**
   * Z80 DAC streaming driver (`v155`)
   * Stereo Pan latch RAM (`$FFAE42..$FFAE48`)
   * `v413` PDF / Book compendium sections outside `B_MK..E_MK`

### Standard Build & Verification Commands
```bash
python3 generate_12_tone_torus-v437-cc0.py --genesis-asm 12t437.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12t437.bin 12t437.asm
python3 verify_rom.py 12t437.bin
```

---

## 4. Next Candidate Tasks (Not Yet Started)

* **MIDI 6-Voice Master-Slave Overflow Audit:** Inspect `ForwardNoteOnToSlave` / `ForwardNoteOffToSlave` and MIDI poly voice allocation to verify parity with the Joypad 6-voice Master-Slave handoff (`6` local voices before overflowing 7th+ MIDI notes to Slave).
* **Optional `VoiceDetuneTbl` 6th Column:** Expand `VoiceDetuneTbl` from 5 bytes/row (`mulu.w #5,d0`) to 6 bytes/row (`mulu.w #6,d0`) if active chorus/honky-tonk detune offsets are desired on Voice 6 (`d5 = 5`).
