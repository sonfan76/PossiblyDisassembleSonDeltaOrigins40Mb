cat << 'EOF' > V434_handoff.md
# 12-Tone Torus \u2014 Complete Engineering Handoff (v434)

## 1. Release Identity & Verified Artifacts
* **Active Release Generator:** `generate_12_tone_torus-v434-cc0.py` (promoted from `v433a1`, built via `make_v433a_1.py` on `generate_12_tone_torus-v433-cc0.py`).
* **Previous Release:** `generate_12_tone_torus-v433-cc0.py` (`12t433.bin`).
* **License:** CC0 1.0 Universal (Public Domain \u2014 zero restrictions).
* **Assembler & Tooling:**
  * Assembler: `/opt/BIN/vasmm68k_mot -Fbin -o out.bin out.asm` (use `-L out.lst` for symbol/offset verification).
  * Verifier: `python3 verify_rom.py out.bin` (checks ROM header, checksum, Z80 driver integrity, vector table, and mapper geometry).
  * Emulator: `blastem` (`blastem out.bin`).
* **External Assets Directory (`~/test3/testmore/patches/`):**
  * `tfi_patches_clean.zip`, `gmpatches/*.wopn` (`xg.wopn`, `FMTowns.wopn`, etc.), `lucky_62586_bell_pluck.tfi`, and PCM wave archives.
  * Localization / Grimoire pack: `~/12t433_ja_grimoire_pack.zip`.

---

## 2. What Changed in v434 (Root-Cause Bug Fix)
* **Resolved Multi-Version `DRIFT` Bus Freeze (`$C56F9C..$DC6F9C` in `v433`, `$C86FA0` in `v433a1`, `$C5554C` in `v424`, `$D7C1E0` in `v382`):**
  * **Symptom:** During sustained play with `VOICE DETUNE` set to `SOFT DRIFT` (5), `WARM DRIFT` (6), `WILD DRIFT` (7), or `LUSH+DRIFT` (8), pressing a note intermittently caused a single low pitch glitch followed immediately by a BlastEm hard freeze (`machine freeze due to read from address XX6F9C`).
  * **Diagnostic Proof:** Adding 4 bytes (`movem.l`) in `v433a1` shifted the crash address by exact `+4` bytes (`$C86F9C` -> `$C86FA0`). Inspecting `vasmm68k_mot -L` confirmed `$00026FA0` is the exact ROM address of `ScaleTable`.
  * **Root Cause:** `CalcScaleDegreePitch` and `CalcScaleInterval` executed `move.w RAM_SCALE_IDX,d0` and `lsl.w #6,d0` (updating only bits `15..0` of `d0`), leaving dirty upper-word residue (`$00C3..$00DA`) in `d0.l` from `DRIFT` / VDP operations, and then added all 32 bits (`adda.l d0,a0`) onto `lea ScaleTable,a0` (`$00026FA0`), jumping `$00C60000` bytes into unmapped 68000 bus space (`$C86FA0`).
  * **Fix (`[DRIFT-FIX-v433a]`):**
    1. Replaced `adda.l d0,a0` with 16-bit sign-extended `adda.w d0,a0` in both `CalcScaleDegreePitch` and `CalcScaleInterval` (matching `DrawScreen`). `ScaleTable` is 60 scales × 64 bytes = 3,840 bytes (`$0F00` <= `$7FFF`), pinned in Bank 0 (`< $300000`), and `adda.w` performs a full 32-bit addition onto the 32-bit pointer in `a0`\u2014100% safe across all ROM sizes up to 2 TiB FEVERDREAM.
    2. Saved and restored `d5/a2/a4` across `jsr WriteVoicePitch` inside `.SustDriftLp` (`UpdateLiveScaleSynth`) so `ApplyAutoVibB4` (`lea AutoVibLeadTbl,a2`) can never overwrite `a2` mid-loop when `STEREO PAN` is `PIANO 5-V` or `PIANO 88(1-V)`.

---

## 3. Complete System Architecture & UI Map

### A. 5-Page Settings Overlay (`Page 0..4`, 60+ Parameters)
* **Page 0 (Core Synthesis & Scale Engine):** Scale selection (60 scales), Root note, Octave, Tuning (`A4=440Hz` / `432Hz` / `Pythagorean` / etc.), `VOICE DETUNE` (`0: OFF`, `1: SUBTLE`, `2: CHORUS`, `3: WIDE`, `4: LUSH`, `5: SOFT DRIFT`, `6: WARM DRIFT`, `7: WILD DRIFT`, `8: LUSH+DRIFT`), `AUTO VIBRATO`, `PORTAMENTO / SLIDE`, `STEREO PAN` (`NORMAL`, `WIDE`, `PING-PONG`, `PIANO 5-V`, `PIANO 88(1-V)`), `STEREO DELAY`.
* **Page 1 (Modulation, Envelopes, Arpeggiator & PSG Layer):** Pitch bend range, LFO rate/depth, Envelope attack/release shaping, Arpeggiator mode/rate, Dual-PSG harmonic layer (`Ch0..Ch2` square + noise), Velocity/Dynamics curves.
* **Page 2 (Polyphony, Sustain & Multi-Voice Allocation \u2014 `v432..v433`):**
  * `PAD SUSTAIN` (`$FFAE06`): Scales cleanly across 3-, 4-, and 5-voice polyphony.
  * `POLY VOICES` (`RAM_POLY_VOICES` @ `$FFAE28`, UI ID `60`):
    * `0: 3-VOICE (DEF)` \u2014 Classic 3-voice (`Ch0..Ch2`), `Ch3` bass/sub, `Ch4..Ch5` stereo delay.
    * `1: 5-VOICE STEAL` \u2014 5-voice (`Ch0..Ch4`), oldest-voice stealing, yields `Ch4` stereo delay dynamically.
    * `2: 4-VOICE STEAL` \u2014 4-voice (`Ch0..Ch3`), oldest-voice stealing, preserves `Ch4..Ch5` stereo delay.
    * `3: 3-VOICE STEAL` \u2014 3-voice (`Ch0..Ch2`) with explicit round-robin/oldest stealing.
    * `4: 4-VOICE HOLD` \u2014 4-voice (`Ch0..Ch3`), ignores 5th simultaneous note until a voice releases.
    * `5: 5-VOICE HOLD` \u2014 5-voice (`Ch0..Ch4`), ignores 6th simultaneous note until a voice releases.
  * **Dual-Genesis Link (`ForwardJoypadLink`):** Overflows notes beyond `max_voices + 1` (up to **11 simultaneous voices** across two linked Sega Genesis consoles via EXT port).
* **Page 3 (Playback, Sequencer, Album & External Sync):** Built-in CC0 12-track procedural Album (`--no-album` to omit), Playbook demo patterns, Dual-Genesis Link master/slave sync, external MIDI / Serial bridge.
* **Page 4 (FM Instrument Wheel & PCM Drum/Wave Bank):**
  * Built-in 6-operator/4-operator YM2612 FM presets + external `.wopn` / `.tfi` bank loader (`--wopn-bank`, `--tfi-dir`, `--ssf2-fm-bank` FM32 Slot-6 bank).
  * Z80 8-bit PCM DAC driver (`Ch6` / YM2612 DAC `$2A`) with built-in kit + external `.wav` bank loader (`Slot 7` `$380000..$3FFFFF`).

### B. Work RAM Allocation Map (`$FF0000..$FFFFFF`)
* `$FF0000..$FFAE05`: Core synth state, scale index (`RAM_SCALE_IDX`), active voice pitch/slide/detune arrays (`RAM_SLIDE_CUR`, `RAM_SLIDE_DET`), PSG state, UI state, Joypad edge/hold buffers.
* `$FFAE06..$FFAE27`: `PAD SUSTAIN` (`$FFAE06`), `DRIFT` LFO counters (`RAM_DRIFT_TICK`), and `v425..v431` state variables.
* `$FFAE28..$FFAE41`: `v433` `POLY VOICES` block (`RAM_POLY_VOICES` @ `$FFAE28`, `RAM_PV5_OLD_D4`, voice age/note tracking words through `$FFAE40`).
* **Next Free Even-Aligned Work RAM Address:** **`$FFAE42`** *(CRITICAL: 68000 triggers Address Error on odd-byte `.w`/`.l` accesses; always advance by even byte counts).*

### C. Mapper & ROM Capacity Tiers (All 6 Verified in `v434`)
1. **Standard Flat ROM (`<= 4.0 MiB`):** Stock CC0 build with full 12-track Album (`generate_12_tone_torus-v434-cc0.py`).
2. **Standard SSF2 (`<= 6.94 MiB`):** `--max-rom-mb 6.94` (banks `$A130F3..$A130FF`, Slot 7 PCM waves at `$380000..$3FFFFF`).
3. **32-Bit FM32 Slot-6 Bank (`<= 31.94 MiB`):** `--ssf2-fm-bank --max-rom-mb 31.94` (Slot 6 FM patches at `$300000..$37FFFF`, Slot 7 PCM waves at `$380000..$3FFFFF`).
4. **Extended 8-Bit SSF2 (`<= 127.94 MiB`):** `--ssf2-fm-bank --max-rom-mb 127.94`.
5. **XTE-EXPERIMENTAL 16-Bit Word Mapper (`<= 511.94 MiB`):** `--ssf2-fm-bank --xte-experimental --max-rom-mb 511.94`.
6. **FEVERDREAM Sidecar Mapper (`5.0 GiB` to `2.0 TiB`):** `--ssf2-fm-bank --xte-experimental --feverdream-5gb-to-2tb-sidecar --max-rom-mb 5119.94` (Bank 0 `< $300000` pins all 68000 code + `ScaleTable` + UI; Slots 6 & 7 page-map multi-gigabyte/terabyte FM & PCM libraries).

---

## 4. Non-Negotiable Engineering Rules & Invariants
1. **Z80 / YM2612 Audio Timing (`v155` Parity):** Never modify Z80 driver machine code (`$0000..$00B8`, `Z80=1807f3dfd530`), `PCMWaveBank` (`$002000`), or `YMWrite0`/`YMWrite1` busy-wait loops.
2. **PDF / Book & CLI Parity (`v413`):** Every generator script contains three sections separated by `B_MK = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"` and `E_MK = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"`. Patchers must split on `B_MK`/`E_MK` and assert `out_pre == orig_pre` and `out_post == orig_post`.
3. **Standalone Patcher Workflow (`make_vXXXa_1.py`):**
   * Always patch cleanly from the latest verified release (`generate_12_tone_torus-v434-cc0.py`), **never** stacking a patch on top of a broken intermediate `.py` file.
   * Use `rep_once(s, old, new)` with `assert c == 1`.
   * Emit 68000 assembly lines strictly as **single-line double-quoted Python strings** (zero triple-quoted blocks).
   * Every added or modified assembly instruction **must** include an inline `;` comment and a `[FEATURE-vXXX]` version tag, plus an Archival Engineering Note header at the top of Section 1.
   * Validate syntax with `compile(out, DST, "exec")` before writing `DST`.
4. **Assembler (`vasmm68k_mot`) Discipline:**
   * Keep local labels (`.Label`) strictly scoped beneath non-local global labels (`GlobalLabel:`) so local scopes never collide across routines.
   * Use `-L file.lst` whenever diagnosing address offsets or bus faults.
EOF


