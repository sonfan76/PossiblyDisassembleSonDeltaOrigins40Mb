# 12-Tone Torus & M68K Free the Software Album ROM (`v300-cc0`)
**Handoff Document, Architecture Manual & Engineering Pitfalls**  
**License:** CC0 1.0 Public Domain (`Dedicated in memory of Mircea Kitsune & Michael Jackson`)  
**Current Frozen Baseline:** `generate_12_tone_torus-v300-cc0.py` (built via standalone patcher `make_v300.py` from `generate_12_tone_torus-v297-cc0.py`)

---

## 1. Current State & Verified Artifacts (`v300`)

### Active Files in `/home/r00t/test3/testmore`
* **Generator Script:** `generate_12_tone_torus-v300-cc0.py`
* **Standalone Patcher:** `make_v300.py` (patches `generate_12_tone_torus-v297-cc0.py` -> `generate_12_tone_torus-v300-cc0.py` with `v271` boundary verification)
* **4 Verified ROM Variants:**
  1. `12_tone_torus_v300_cc0.bin` (`512 KB`, Scale ROM + CC0 `0..39` instruments)
  2. `12_tone_torus_album_v300_cc0.bin` (`4 MB`, 60 scales + 80 modulations + 35-track Album Jukebox, CC0 instruments)
  3. `12_tone_torus_v300_wopn.bin` (`512 KB`, Scale ROM + external `xg.wopn`/`gm.wopn` bank in `INST 128..255`)
  4. `12_tone_torus_album_v300_wopn.bin` (`4 MB`, Album ROM + external `xg.wopn`/`gm.wopn` bank in `INST 128..255`)
* **Launchers & Verifiers:**
  * `verify_rom.py`: Checks `Z80DriverBin` SHA-256 (`c4a8eaaa4e51`) and `$2000`-aligned `PCMWaveBank` boundary (`$004000`).
  * `run_blastem_pc.sh`: Launches BlastEm wired to PC ALSA MIDI (`JX-03` / `vkeybd`) via `aseqdump` + `alsa_to_blastem3.py`.
  * `run_blastem_midigeneric.sh`: Generic ALSA MIDI bridge launcher.

### Build & Verify Commands (One-at-a-Time)
```bash
python3 generate_12_tone_torus-v300-cc0.py --no-album --genesis-asm 12_tone_torus_v300_cc0.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v300_cc0.bin 12_tone_torus_v300_cc0.asm
python3 verify_rom.py 12_tone_torus_v300_cc0.bin
bash run_blastem_pc.sh 12_tone_torus_v300_cc0.bin
```

---

## 2. Engineering Manual (`v300` Architecture)

### A. Frozen Invariants (MUST NEVER BREAK)
1. **PDF/Book & CLI Parity (`v271`):**
   * Everything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` (`SCALES` 60-scale list, themes, SVG renderers, 24-fret atlas, 20-recipe modulation playbook, `build_html`) and everything below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR` (`parse_args`, `main`) MUST remain byte-for-byte identical to `generate_12_tone_torus-v271-cc0.py`.
2. **Z80 DAC Driver (`Z80DriverBin`, `$0000..$00B8`, 185 bytes):**
   * Cycle-counted `~37.6 kHz` software phase-accumulator loop (`SHA256=c4a8eaaa4e51`). Never alter its instruction count.
   * Preserves the `v155` `$00AB` `WriteSil` relative jump (`$79,$FE,$80,$28,$09` landing cleanly on `JP $000C` at `$00B6`).
   * `PCMWaveBank` (`8 KB` = `8 x 1,024B` wavetables) MUST remain aligned via `cnop 0,$2000` so Z80 `ADD HL,DE` never wraps across a `$8000` bank window.
   * `[PCM]` (`Bank 1 $B6` DAC) always stays centered (`$C0`) across all stereo modes so 808 Kick/Snare drums never jump left or right.
3. **16-Bit Alignment (`even`):**
   * All `dc.b` string tables (including `ValStereoNames`, `PatchNames`, `MenuLabels`) must keep even total byte lengths or be followed by `even` before any `dc.w`/`dc.l` word/longword table (`FNumTables`, `ArpSpeedTable`, `HarmStepTable`, `AlgoCarrierMaskTbl`). Odd addresses trigger 68000 Address Errors (`AERR`).
### B. Work RAM Map (`$FF0000..$FF0192`)
* **`$FF0000..$FF0154`:** Core UI, Scale/Playbook state, 5-voice slide/detune arrays (`RAM_SLIDE_CUR`, `RAM_SLIDE_TGT`, `RAM_SLIDE_DET`), `RAM_STEREO_MODE` (`$FF00F4`), `RAM_ROT_FNUM` (`$FF0120..$FF0139`, 13 words), `RAM_GTR_WARP` (`$FF0148`), `RAM_PNO_WARP` (`$FF014A`), `RAM_AUTO_VIB` (`$FF014C`), `RAM_VOICE_DETUNE` (`$FF014E`), `RAM_DRIFT_TICK` (`$FF0150`), `RAM_SCALE_ORDER` (`$FF0152`), `RAM_RND_SEED` (`$FF0154`).
* **`$FF0156..$FF0190`:** Standalone MIDI & ALSA FIFO state (`RAM_PORT2_MODE`, `RAM_PORT2_MIDI`, `RAM_MIDI_HANDSHK`, `RAM_MIDI_STATUS`, `RAM_MIDI_D1`, `RAM_MIDI_HEAD`, `RAM_MIDI_TAIL`, `RAM_MIDI_FIFO` 16B, `RAM_MIDI_NOTES` 5 words, `RAM_MIDI_AGES` 5 words, `RAM_MIDI_TICK`, `RAM_MIDI_LAST`, `RAM_MIDI_STEP`, `RAM_MIDI_MODE`, `RAM_MIDI_KEYS`).
* **Next Free Even Work RAM Word:** **`$FF0192`** (immediately after `RAM_MIDI_KEYS` at `$FF0190`).

### C. What `v300` Added (`STEREO PAN` Row 9 \u2014 `RAM_STEREO_MODE $FF00F4`)
`STEREO PAN` now cycles across 5 modes (`0..4`):
* **`0 = NORMAL`**, **`1 = OB-XA WIDE`**, **`2 = PING-PONG`:**
  * `WriteVoicePitch` pushes integer semitone (`d4 >> 4`) before dividing `d0` by 12 and pops it into **`d0`** (preserving caller `d4` 100% intact) before 32-bit `jmp ApplyPianoPan0` / `jmp ApplyPianoPan1`.
  * In Modes `0..2`, `ApplyPianoPan0` and `ApplyPianoPan1` immediately execute `rts`, giving **100% `v155`/`v297` register and audio parity**.
* **`3 = PIANO 5-V` (5-Voice Polyphonic L/C/R Soundboard Spread):**
  * `CalcPianoPanB4` preserves patch `AMS/PMS` LFO sensitivity bits (`andi.b #$3F,d1`), pans `< C3` (semitone `< 36`) Hard Left (`$80`), `C3..B4` (`36..59`) Center (`$C0`), and `>= C5` (`>= 60`) Hard Right (`$40`), and chains through `ApplyAutoVibB4` across all 5 FM voices (`Ch0..Ch4`).
* **`4 = PIANO 88(1-V)` (Continuous 88-Key Graduated L->R Crossfade):**
  * `ApplyPiano88Ch0` pairs **Bank 0 Ch0 (Hard Left `$80`) + Bank 0 Ch1 (Hard Right `$40`)** on single-voice play (`[LEGA]`, `[ARP]`, or 1-note `[POLY]`).
  * Maps semitone `d0` to `key_idx = clamp(d0 - 9, 0, 87)` (`A0 = 0` -> `100% L / 0% R`; `C8 = 87` -> `0% L / 100% R`). Notes below `A0` clamp to `0` (`100% Left`) and notes above `C8` clamp to `87` (`100% Right`)\u2014never snapping back to center.
  * Uses `AlgoCarrierMaskTbl` (`$08,$08,$08,$08,$0A,$0E,$0E,$0F`) so only carrier operators have Total Level (`TL`) attenuated (`Left TL + (idx >> 2)`, `Right TL + ((87 - idx) >> 2)`), keeping FM modulator timbre pure.
  * **Automatic Multi-Voice Safety:** If `RAM_PLAYING != 0` (`[ALB]`), `RAM_MIDI_MODE != 0` (`5-V POLY`), `[HARM]`, `[DUAL]`, `[TRIPL]`, or 2+ poly voices are held, `.App0Check88` automatically routes to `.App0FiveV` (`PIANO 5-V`) so `Ch1` is never stolen.
  * **Lockstep Ch1 Key-Off:** `YMWrite0` checks `cmpi.b #$28,d0` / `tst.b d1` (`Ch0` Key-Off) when `RAM_STEREO_MODE == 4` and tail-calls `YMWrite0` with `$28 = $01` so `Ch1` never rings after key release.

---

## 3. Critical Pitfalls & Rules for Future AI Agents

1. **68000 `>32KB` Branch Distance Across `PCMWaveBank`:**
   * `PCMWaveBank` (`8 KB` aligned to `$2000`) sits between `WriteVoicePitch` / `MainLoop` and subroutines placed near `ApplyAutoVibB4` / `DrawSettingsOverlay`.
   * **Pitfall:** Using `bra.w` or `bsr.w` across `PCMWaveBank` fails in `vasmm68k_mot` with `error 2029: branch destination out of range`.
   * **Rule:** Always use 32-bit **`jmp`** or **`jsr`** when calling across `PCMWaveBank`.
2. **Never Clobber Caller `d4` in `WriteVoicePitch`:**
   * **Pitfall:** Popping a saved semitone into `d4` (`move.w (sp)+,d4`) at the end of `WriteVoicePitch` overwrites the caller's 16-bit `pitch << 4` register.
   * **Rule:** Always pop temporary values into `d0` (`move.w (sp)+,d0`) and preserve `d4` across any subroutine called from `WriteVoicePitch`.
3. **`vasm` Local Label Scoping:**
   * **Pitfall:** In `vasmm68k_mot`, local labels (`.Label`) are scoped strictly to the preceding non-local label (`GlobalLabel:`). Branching from `ApplyPianoPan0:` to `.AppRet` defined under `ApplyPianoPan1:` fails with `error 3007: undefined symbol`.
   * **Rule:** Give every global subroutine its own uniquely named local exit label (`.App0Ret`, `.AppRet`, `.Ap88Done`).
4. **Python Patcher String Escaping & Formatting:**
   * **Rule:** Use raw triple-quoted strings (`r'''...'''`) in standalone `make_v301.py` patchers so nested single/double quotes in 68000 string tables (`ValStereoNames`, `PatchNames`) never cause quote-escaping mismatches.
   * **Rule:** Keep code blocks concise (or split cleanly into parts) so chat UI renderers never overflow, and always give shell commands clearly without brittle one-line `python3 -c` mutations.
5. **Settings Grid Row Indices (`0..27`):**
   * Rows `0..16` are full-width (14-char label + 13-char value), Rows `17..26` are paired 2-column (`9-char label + 9-char value` each), and Row `27` is full-width `EXIT MENU`. Never insert a row in the middle of `0..27`; append any new setting or maintain the exact `28`-row table stride.
---

## 4. Addendum: User Workflow, MIDI Setup & Safe Expansion Rules

### A. Terminal & Code Delivery Conventions (Devuan Linux / Python 3.9)
* **Python Target:** Always write strict **Python 3.9\u2013compatible** code (no 3.10+ union types `X | Y` or `match`/`case`).
* **Patcher-First Discipline:** Always patch the standalone patcher script (`make_v301.py`) first, validate it cleanly, and run it\u2014never ask the user to hand-edit assembly or run brittle `python3 -c` one-liners.
* **Short, Non-Overflowing Code Blocks:** Keep every code block under ~75 lines (splitting into `Part 1`, `Part 2`, etc. when needed) so the chat syntax-highlighter never truncates or overflows the text box.
* **Single-Step Build Commands:** Present build/test commands clearly one step at a time (`make_v301.py` -> `--genesis-asm` -> `vasmm68k_mot` -> `verify_rom.py` -> `bash run_blastem_pc.sh ...`).
* **Full 68000 ASM Line-by-Line Comments:** Every added or hooked 68000 instruction in emitted `.asm` files must carry an inline `;` comment explaining **what** it does, **how** registers/stack stay balanced, and **why** it is there so anyone reading the assembly can learn from it.

### B. Hardware & Emulator MIDI Launching
* **Primary PC MIDI Launcher:** Use **`bash run_blastem_pc.sh <rom.bin>`** (routes Roland `JX-03` / `Boutiq` and `vkeybd` via `aseqdump` -> `alsa_to_blastem3.py` into BlastEm), rather than `run_blastem_midigeneric.sh`.
* **Audio Benchmark Reference:** **`v155`** is the canonical sound-engine benchmark. Any new audio feature (`v301+`) must exit immediately via `rts` when set to `OFF`/`NORMAL` so boot defaults keep `100%` register, cycle, and timbre parity with `v155`.

### C. Clean Next Expansion Hooks (`v301+`)
* **Next Free Even Work RAM Word:** **`$FF0192`** (immediately following `RAM_MIDI_KEYS` at `$FF0190`).
* **MIDI Program Change (`$C0`) & CC Map (`ProcessMIDIByte`):**
  * `CC 1` (Mod Wheel) -> `RAM_AUTO_VIB` (`0..8`) + `ApplyGlobalLFO`
  * `CC 74` (Cutoff/Brightness) -> `RAM_GTR_WARP` & `RAM_PNO_WARP` (`0..3`)
  * `CC 93` (Chorus/Detune) -> `RAM_VOICE_DETUNE` (`0..8`)
  * `CC 120` / `CC 123` -> `MidiAllNotesOff`
  * *Ready for `v301`:* `CC 7` (Channel Volume -> carrier `TL` scaling), `CC 10` (Pan -> `RAM_STEREO_MODE`), or `CC 64` (Sustain Pedal hold latch) using `$FF0192+`.
---

## 5. Quick-Reference Cheat Sheet & Release Checklist

### A. Live Controller & MIDI Cheat Sheet (`v300`)
* **Open / Close System Settings:** `Pad 1 Mode + Start` (rows `0..27`; `Pad 1 A` cycles `[GTR]` / `[PNO]` / `[PCM]` live inside menu).
* **Slot & Patch Navigation:**
  * `Pad 1 A` (tap): Cycle `[GTR]` -> `[PNO]` -> `[PCM]` -> `[ALB]`
  * `Pad 1 A + Left/Right`: Cycle `INST 00..39` (or `128..255` when `EXT INST` is `ON`) / `WAV 00..07` in `[PCM]`
  * `Pad 1 B` (or `A + B`): Transpose Root Key (`6-key circle` on scales, `+1 semitone` across all 12 keys in Playbook/Transitions)
  * `Pad 1 Mode` (hold): Whammy / Deep LFO Vibrato (`+ Up/Down` bends pitch)
* **Pad 2 Performance Controls:**
  * `Pad 2 Left/Right`: Cycle 14 Articulation Modes (`[POLY]`, `[LEGA]`, `[HARM]`, `[DUAL]`, `[DUAL+]`, `[P+ARP]`, `[D+ARP]`, `[TRIPL]`, `[TRPL+]`, `[T+ARP]`, `[T+HRM]`, `[TARPH]`, `[ARPH]`, `[ARP]`)
  * `Pad 2 Up/Down`: Octave `1..7` (or `Mode + Up/Down` for Stereo Delay `OFF/CHOR/SLAP/LONG`; `Mode + Left/Right` for PSG Sub/Harmony `0..10`)
  * `Pad 2 Start`: Cycle Concert Pitch (`440HZ / 432HZ / 444HZ / 415HZ`, or Arp Speed when in an Arp mode)
  * `Pad 2 Mode`: Cycle 808 Drum Grooves (`[OFF]`, `[ROC]`, `[DOM]`, `[FNK]`, `[GLP]`, `[PNK]`, `[HMR]`; hold `0.5s` for instant `[OFF]`)

### B. Release & Backup Hygiene
* **Keep Frozen Baselines Read-Only / Untouched:** Never overwrite `generate_12_tone_torus-v155-cc0.py`, `generate_12_tone_torus-v271-cc0.py`, `generate_12_tone_torus-v297-cc0.py`, or `generate_12_tone_torus-v300-cc0.py`. Every new version (`v301+`) must emit a new file via its own `make_v301.py` patcher.
* **Verify All 4 ROM Targets After Any Change:** Always run `verify_rom.py` on all 4 `.bin` outputs (`_cc0.bin`, `_album_..._cc0.bin`, `_wopn.bin`, `_album_..._wopn.bin`) to confirm `Z80 SHA256=c4a8eaaa4e51` and `PCMWaveBank=$004000` (or `$2000`-aligned boundary).
---

## 6. Session Troubleshooting & Sanity Checks

* **No Sound on Boot / Launch:**
  * Check desktop/ALSA mixer mute & volume first before suspecting the ROM.
  * In `Mode + Start` -> `STEREO PAN` (`Row 9`), `NORMAL` (`0`) centers all FM channels (`$C0`); `PIANO 5-V` (`3`) and `PIANO 88(1-V)` (`4`) pan bass hard left (`$80`) and treble hard right (`$40`), so verify both L/R stereo channels are active on your interface/speakers.
* **Note Sustains Forever After Switching Modes / Scales:**
  * Press `Pad 1 Start` (or send MIDI `CC 120` / `CC 123` All Notes Off) to run `StopAlbum` / `MidiAllNotesOff` and Key-Off all 5 FM channels (`$00..$05`) + PSG + `[PCM]`.
  * Check `GTR WARP` / `PNO WARP` (`Rows 17\u201318`): `MYST` (`1`) and `ALIEN` (`2`) intentionally swap operator release rates (`RR=0`) for 10+ second ambient/sci-fi tails\u2014set both back to `NORMAL` (`0`) for standard decay.
* **MIDI Keyboard Pitch / Mapping Check:**
  * If black keys are ignored or notes snap to the active scale, check `MIDI KEY` (`Row 24`): `CHROMATIC` (`0`) plays raw 12-tone MIDI notes, `SCL SNAP` (`1`) quantizes to the active scale, `WHT-DEG` (`2`) maps white keys to scale degrees, and `CHR-DEG` (`3`) maps every semitone to a scale degree.
  * `MIDI MOD` (`Row 23`): `SYNTH 14` (`0`) routes MIDI through all 14 HUD synth modes (`[POLY]`, `[LEGA]`, `[HARM]`, `[DUAL]`, `[TRIPL]`, `[ARP]`, etc.); `5-V POLY` (`1`) allocates up to 5 independent polyphonic voices (`Ch0..Ch4`).
