# 12-Tone Torus (`v437a2` -> `v438`) — Engineering Handoff Document

**Date:** December 31, 2026  
**Baseline Verified Source:** `generate_12_tone_torus-v437a2-cc0.py`  
**Verified Builds:** `12ttest437a2.bin` (standard `--no-album`) & `12_tone_torus_v437a2_feverdream_5gb.bin` (`EXP-8BIT-SSF2`, 4095.94 MiB, `verify_rom.py` PASS)  
**Target Promotion Release:** `v438` (`generate_12_tone_torus-v438-cc0.py`, `12t438.bin`, `12t438.asm`, `12t438_ja_grimoire_pack.zip`)

---

## 1. Summary of Completed Work (`v437a1` + `v437a2`)

### Part 1 (`v437a1` — 6-Voice MIDI Polyphony & YM2612 Ch6 FM Expander)
* **Page 2 ID 23 (`MIDI MODE`, `RAM_MIDI_MODE` `$FF018E`):** Expanded from 3 modes to **4 modes**:
  * `0` = `SYNTH 14`
  * `1` = `5-V POLY`
  * `2` = `GM MULTI`
  * `3` = `6-V POLY` (enables YM2612 Channel 6 as a 6th FM voice when `RAM_GM_DRUMS_CH10 != 1`)
* **Work RAM Allocation (`$FFAE50..$FFAE56`):**
  * `RAM_MIDI_6VOICE_FM_CH6` (`$FFAE50`): `1` when `MIDI MODE == 3` (`6-V POLY`), `0` otherwise.
  * `RAM_MIDI_NOTE5` (`$FFAE52`): Active MIDI note (`0..127`, or `$FFFF` if free) for YM2612 Channel 6 (voice slot 5).
  * `RAM_MIDI_AGE5` (`$FFAE54`): Timestamp for slot 5 voice-stealing age comparison.
  * `RAM_MIDI_SUSTMR5` (`$FFAE56`): Sustain countdown timer for slot 5.
* **Torus & Dual-Link Integration:**
  * `RebuildMidiTorus` includes `RAM_MIDI_NOTE5` (`$FFAE52`) so all 6 active MIDI notes highlight on the 12-Tone Torus ring.
  * Entering `SLAVE (RX)` (`RAM_LINK_ROLE == 3`) from `SYNTH 14` (`0`) automatically sets `RAM_MIDI_MODE = 3` (`6-V POLY`) and `RAM_MIDI_6VOICE_FM_CH6 = 1`, enabling true **12-voice polyphony (`6 + 6`)** across Master + Slave.

### Part 2 (`v437a2` — Guitar Atlas & Scale Detector 6th MIDI Voice Support)
Created via `make_v437a_2.py` with `v413` outer byte-exact parity:
* **`AtlasCheckExactSemi`:** Checks `RAM_MIDI_NOTE5` (`$FFAE52`) when `RAM_MIDI_6VOICE_FM_CH6 == 1` after scanning `RAM_MIDI_NOTES[0..4]`, lighting up the **6th MIDI note on the Guitar Atlas (`[GTR]`) fretboard**.
* **`.DgksChkLive`:** Checks `RAM_MIDI_NOTE5` (`$FFAE52`) when `RAM_MIDI_6VOICE_FM_CH6 == 1` so the **6th MIDI note highlights on the Scale Detector piano keyboard**.
* **`DetectResetBuffer`:** Clears `RAM_MIDI_NOTE5` (`$FFAE52`) to `$FFFF` during MIDI Panic / buffer reset.
* **`DetectCollectNotes`:** Includes `RAM_MIDI_NOTE5` (`$FFAE52`) in the held pitch-class bitmask (`d4`) and lowest-bass check (`d5`) when `RAM_MIDI_6VOICE_FM_CH6 == 1`.
* **Non-6-Voice Parity:** All new slot-5 checks are strictly gated behind `tst.w RAM_MIDI_6VOICE_FM_CH6`, preserving 100% `v437` behavior in `SYNTH 14`, `5-V POLY`, and `GM MULTI`.

### Dual-Genesis Launcher Update (`start_dual_genesis_studio.py`)
* Updated `run_dual_link` to poke `RAM_MIDI_MODE` (`sb + 0x018E`) = `3` (`6-V POLY`) and `RAM_MIDI_6VOICE_FM_CH6` (`sb + 0xAE50`) = `1` on Window 1 (`SLAVE`), matching real-hardware behavior.
* Added `--slave-5v` CLI flag if legacy 5-voice + DAC drum mode is ever desired on launch.

---

## 2. Key Work RAM Map Reference

| Symbol | Address | Size | Purpose |
| :--- | :--- | :--- | :--- |
| `RAM_MIDI_NOTES` | `$FF0174` | 5 words | Active MIDI notes for voice slots `0..4` (`$FFFF` = free) |
| `RAM_MIDI_AGES` | `$FF017E` | 5 words | Voice age timestamps for slots `0..4` |
| `RAM_MIDI_MODE` | `$FF018E` | 1 word | `0=SYNTH 14`, `1=5-V POLY`, `2=GM MULTI`, `3=6-V POLY` |
| `RAM_LINK_ROLE` | `$FF0220` | 1 word | `0=OFF`, `1=MASTER (TX)`, `2=UNISON`, `3=SLAVE (RX)` |
| `RAM_POLY_VOICES` | `$FFAE28` | 1 word | Joypad `[POLY]` mode (`0..7`; modes `4` & `5` = 6-voice FM Ch6) |
| `RAM_POLY_VOICES_6VOICE_FM_CH6` | `$FFAE4A` | 1 word | `1` when Joypad 6-voice FM Ch6 is active |
| `RAM_MIDI_6VOICE_FM_CH6` | `$FFAE50` | 1 word | `1` when MIDI Mode `3` (`6-V POLY`) is active |
| `RAM_MIDI_NOTE5` | `$FFAE52` | 1 word | Active MIDI note for Ch6 slot 5 (`$FFFF` = free) |
| `RAM_MIDI_AGE5` | `$FFAE54` | 1 word | Voice age timestamp for Ch6 slot 5 |
| `RAM_MIDI_SUSTMR5` | `$FFAE56` | 1 word | Sustain timer for Ch6 slot 5 |

---

## 3. Next Steps to Promote & Ship `v438`

1. **Promote `v437a2` -> `v438`:**
   * Copy `generate_12_tone_torus-v437a2-cc0.py` to `generate_12_tone_torus-v438-cc0.py` and update version/banner strings (`v437` / `v437a2` -> `v438`, `12t437` -> `12t438`).
   * Add an Archival Engineering Note summarizing `v438` (6-voice MIDI polyphony, YM2612 Ch6 FM handoff, Guitar Atlas + Scale Detector 6th voice support, and 12-voice Master/Slave overflow).
2. **Build & Verify Release ROM (`12t438.bin`):**
   ```bash
   python3 generate_12_tone_torus-v438-cc0.py --no-album --genesis-asm 12t438.asm && \
   /opt/BIN/vasmm68k_mot -Fbin -o 12t438.bin 12t438.asm && \
   python3 verify_rom.py 12t438.bin
   ```
3. **Repack Japanese BOOTH Release (`12t438_ja_grimoire_pack.zip`):**
   * Update the Master Grimoire PDF (`12t438_ja_grimoire.pdf`) to document `MIDI MODE = 6-V POLY` (6-voice FM Ch6 + 12-voice dual-link polyphony).
   * Bundle `12t438.bin`, `12t438.asm`, `generate_12_tone_torus-v438-cc0.py`, `12t438_ja_grimoire.pdf`, and `start_dual_genesis_studio.py` into `12t438_ja_grimoire_pack.zip`.
4. **Future Backlog Idea (`CHAO-WRP` / Chromatic Easter Egg):**
   * On `60/60 CHROMATIC SCALE`, Joypad controller buttons `8..12` before a clean `RESET ALL` can produce a microtonal/warped pitch shift across scales that clears cleanly with `RESET ALL`. Consider exposing this intentionally as an optional Easter egg mode (alongside `RAM_MANDOLIN_XYZ`) if the Chromatic controller index is ever clamped.
