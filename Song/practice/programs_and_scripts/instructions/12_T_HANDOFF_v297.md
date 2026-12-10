# Project Handoff Document: 12-Tone Torus & M68K Free the Software ROM (`v297-cc0`)

**Date:** December 10, 2026  
**Active Baseline:** `generate_12_tone_torus-v297-cc0.py` (`12_tone_torus_v297_cc0.bin`)  
**Invariant Reference:** `generate_12_tone_torus-v271-cc0.py` (PDF/Book & CLI parity baseline)  
**Target Platform:** Devuan Linux (Python 3.9, `vasmm68k_mot` 2.0+, WeasyPrint, BlastEm) / Sega Genesis & Mega Drive (Motorola 68000 + YM2612 + SN76489 + Z80)

---

## 1. Current Milestone Summary (`v297`)

`generate_12_tone_torus-v297-cc0.py` is tested, verified (`verify_rom.py` passing), and locks in the complete external MIDI synthesis expansion alongside a spacious 40-column hybrid Settings overlay while preserving 100% parity with `v271` PDF/Book generation and `v291` Sega controller playback.

### Key Features Completed Through `v297`
1. **Spacious 40-Column (`320px`) Hybrid Settings Menu (`v293`):**
   - Centered vertically on **VDP Rows `1..26`** with unobstructed 16x16 Sonic & Tails emblems on the Row 2 title bar (`Y = 128+16`).
   - **Rows `0..16` & Row `27` (`EXIT MENU`):** Restore `v291`'s exact full-width 14-char labels and 13-char values (including `PCM TUNE K : 206 (NTSC)` and `EXIT MENU : [PRESS L/R/B]`).
   - **Rows `17..26`:** Pair 5 consecutive setting pairs (`17|18`, `19|20`, `21|22`, `23|24`, `25|26`) in exact sequential order (`0..27` indices unchanged).
2. **All-14-Mode Live MIDI Router (`MIDI MOD: SYNTH 14` vs. `5-V POLY`) (`v292–v297`):**
   - **`SYNTH 14` (Default, `0`):** Routes external MIDI notes through all 14 HUD synth modes (`[POLY]`, `[LEGA]`, `[HARM]`, `[DUAL]`, `[DUAL+]`, `[P+ARP]`, `[D+ARP]`, `[TRIPL]`, `[TRPL+]`, `[T+ARP]`, `[T+HRM]`, `[TARPH]`, `[ARPH]`, `[ARP]`).
   - **`5-V POLY` (`1`):** Forces 5-voice YM2612 polyphony (`Ch0..Ch4`) across all modes.
   - **Joypad-Idle Guard (`v294`):** Skips `.DispatchJoyArt` in `UpdateLiveScaleSynth` when Joypad buttons are idle (`d4 == 0`) while a MIDI key is held (`RAM_MIDI_LAST >= 0`), preventing idle joypad cleanup from choking MIDI voices or resetting `RAM_ARP_TIMER`.
   - **Octave Lock & Stagger Bloom Timers (`v295`):** Locks `MidiNoteToPitch16` to `RAM_LIVE_OCT` (`(d1 - 60) + RAM_LIVE_OCT * 12`), sets `TriggerMidiHarmVoice` sub-bass drop to `-192` (`-1` octave), and ticks `DUAL+` (`$FF00BC`) and `TRPL+` (`RAM_DP_T2`) bloom timers in `TickMidiArp`.
   - **`SyncModeSlots` `d1` Preservation (`v296`):** Saves/restores MIDI note `d1` across `jsr SyncModeSlots` inside `TriggerMidiHarmVoice` and `TriggerMidiDualVoice`.
   - **Pure `[PCM]` Wavetable Sync in MIDI Poly (`v297`):** Routes `RAM_MODE == 2` (`[PCM]`) in `.MPoly5Voice` directly to `.MPcmDirect` (`SyncModeSlots` -> `MidiNoteToPitch16` -> `TriggerPCMWave`) without firing FM patches `00..07`.
3. **4 MIDI Keyboard Quantizers (`MIDI KEY`, Row 24):**
   - `0 = CHROMATIC` (1:1 MIDI pitch)
   - `1 = SCL SNAP` (snaps off-scale keys to nearest active scale tone)
   - `2 = WHT-DEG` (white keys map to scale degrees, black keys ignored)
   - `3 = CHR-DEG` (all 12 chromatic keys map sequentially to scale degrees)
4. **Port 2 Mode Selector (`PORT2 MD`, Row 25):**
   - `0 = AUTO` (normal Pad 2 controller until 3-frame alternating DE-9 MIDI handshake)
   - `1 = PAD ONLY` (locks Port 2 to standard controller)
   - `2 = MIDI LOCK` (locks Port 2 to `TH`-clocked 4-bit nibble MIDI polling)

---

## 2. Work RAM Allocation Map (`$FF0156..$FF0191`)

| Address | Symbol | Size | Purpose |
| :--- | :--- | :--- | :--- |
| `$FF0156` | `RAM_PORT2_MODE` | word | `0=AUTO`, `1=PAD ONLY`, `2=MIDI LOCK` |
| `$FF0158` | `RAM_PORT2_MIDI` | word | `0=Pad 2 active`, `1=Port 2 MIDI active` |
| `$FF015A` | `RAM_MIDI_HANDSHK` | word | 3-frame alternating handshake pulse counter |
| `$FF015C` | `RAM_MIDI_STATUS` | word | Running MIDI status byte (`$80..$EF`) |
| `$FF015E` | `RAM_MIDI_D1` | word | MIDI Data Byte 1 (`$FFFF` = empty) |
| `$FF0160` | `RAM_MIDI_HEAD` | word | Ring FIFO write index (`0..15`) |
| `$FF0162` | `RAM_MIDI_TAIL` | word | Ring FIFO read index (`0..15`) |
| `$FF0164` | `RAM_MIDI_FIFO` | 16 bytes | `$FF0164..$FF0173` incoming MIDI byte queue |
| `$FF0174` | `RAM_MIDI_NOTES` | 5 words | `$FF0174..$FF017D` active MIDI notes (`Ch0..4`) |
| `$FF017E` | `RAM_MIDI_AGES` | 5 words | `$FF017E..$FF0187` voice-stealing timestamps |
| `$FF0188` | `RAM_MIDI_TICK` | word | Monotonic note counter |
| `$FF018A` | `RAM_MIDI_LAST` | word | Most recent held MIDI note (`$FFFF` = none) |
| `$FF018C` | `RAM_MIDI_STEP` | word | Active MIDI arpeggiator step index |
| `$FF018E` | `RAM_MIDI_MODE` | word | `0=SYNTH 14`, `1=5-V POLY` |
| `$FF0190` | `RAM_MIDI_KEYS` | word | `0=CHROMATIC`, `1=SCL SNAP`, `2=WHT-DEG`, `3=CHR-DEG` |

*(Next free even Work RAM address for future features: **`$FF0192`**.)*

---

## 3. Build & Verification Commands

```bash
# 1. CC0 Scale ROM (512 KB)
python3 generate_12_tone_torus-v297-cc0.py --no-album --genesis-asm 12_tone_torus_v297_cc0.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v297_cc0.bin 12_tone_torus_v297_cc0.asm
python3 verify_rom.py 12_tone_torus_v297_cc0.bin

# 2. CC0 Full 35-Track Album + Scale ROM (4 MB)
python3 generate_12_tone_torus-v297-cc0.py --genesis-asm 12_tone_torus_album_v297_cc0.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_album_v297_cc0.bin 12_tone_torus_album_v297_cc0.asm
python3 verify_rom.py 12_tone_torus_album_v297_cc0.bin

# 3. Extended WOPN2 Scale ROM (512 KB, requires xg.wopn or gm.wopn)
python3 generate_12_tone_torus-v297-cc0.py --no-album --use-wopn --genesis-asm 12_tone_torus_v297_wopn.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v297_wopn.bin 12_tone_torus_v297_wopn.asm
python3 verify_rom.py 12_tone_torus_v297_wopn.bin

# 4. Extended WOPN2 Full 35-Track Album + Scale ROM (4 MB)
python3 generate_12_tone_torus-v297-cc0.py --use-wopn --genesis-asm 12_tone_torus_album_v297_wopn.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_album_v297_wopn.bin 12_tone_torus_album_v297_wopn.asm
python3 verify_rom.py 12_tone_torus_album_v297_wopn.bin

# 5. Run in BlastEm with PC ALSA MIDI bridge
./run_blastem_pc.sh 12_tone_torus_v297_cc0.bin
```

---

## 4. Critical Engineering Invariants (Do Not Break)

1. **Python 3.9 Environment:** All patch scripts must strictly target **Python 3.9** on Devuan Linux. Avoid multi-line triple-quoted string concatenations without outer parentheses and keep standalone patchers under ~100 lines.
2. **`v271` PDF/Book & CLI Parity:** Any future `v298+` generator must assert byte-for-byte equality with `generate_12_tone_torus-v271-cc0.py` above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`.
3. **Sega Controller Engine Isolation:** Do not modify `UpdateLiveScaleSynth`'s controller paths (`.PolyMode`, `.MonoArticMode`, `.DoHarmTrig`, `.DualMode`, `.PArpMode`, `.ArpMode`, `.DArpTrig`). Keep external MIDI logic isolated in `ReadPort2AutoMIDI`, `ProcessMIDIByte`, `TriggerMidiHarmVoice`, `TriggerMidiDualVoice`, `TickMidiArp`, and the `RAM_MIDI_LAST` guard.
4. **Z80 Driver & `PCMWaveBank` Alignment:** Never change instruction counts in `Z80DriverBin` (`$0000..$00B8`), and preserve `cnop 0,$2000` before `PCMWaveBank` so `verify_rom.py` passes (`PCMWaveBank` aligned to `$2000`, total binary padded to `$07FFFF` or `$3FFFFF`).
5. **Even Word Alignment:** Always place `even` after odd-length `dc.b` string tables before any word/longword data or 68000 instructions.

---

## 5. Planned / Optional Next Steps

- **Build All `v297` ROM Variants:** Run the `vasmm68k_mot` and `verify_rom.py` commands in Section 3 to produce the Album and `--use-wopn` binaries for `v297`.
- **Hardware DE-9 MIDI Adapter Build:** Flash `genesis_usb_midi_bridge.ino` or `genesis_din_midi_bridge.ino` (documented in `MIDI_HARDWARE_GUIDE.md` / `MIDI_HARDWARE_GUIDE.pdf`) onto an Arduino Pro Micro, Teensy, or Raspberry Pi Pico for real Sega Genesis / Mega Drive hardware testing (`PORT2 MD: MIDI LOCK`).
- **Future `MIDI PRT` Protocol Selector (`v298+`):** Optionally add `RAM_MIDI_PROTO` at `$FF0192` (`0=CC0 NIBBLE`, `1=GENMDM`, `2=EVERDRIVE USB`) inside `ReadPort2AutoMIDI` if commercial GenMDM or Mega EverDrive USB hardware compatibility is desired later.
