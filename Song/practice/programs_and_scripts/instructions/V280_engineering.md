# 12-Tone Torus (`v280`) \u2014 Architecture & Engineering Reference

## 1. System & Audio Engine Overview
- **Target Hardware:** Sega Genesis / Mega Drive (Motorola 68000 @ 7.67 MHz, Zilog Z80 @ 3.58 MHz, Yamaha YM2612 FM synth, TI SN76489 PSG, VDP 320x224 NTSC / 320x240 PAL).
- **Voice Allocation:**
  - `FM0..FM4` (`Ch 0..4`): 5 melodic FM channels (Lead, Harmony, Drone/Arp, Chord/Poly voices).
  - `FM5` (`Ch 5` DAC): Dedicated 22 kHz Z80 PCM wavetable + 808 drum channel (`Z80DriverBin`, 185 bytes, SHA256 prefix `c4a8eaaa4e51`).
  - `PSG0..PSG3`: SN76489 chord/bass accompaniment (`SubNames` octave/fifth/third intervals).
- **Code Layout in `generate_12_tone_torus-v280-cc0.py`:**
  - Lines above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===`: ReportLab PDF/Book compendium & scale/chord geometry engine (60 scales, 20 playbook recipes, SVG export, Scala `.scl` parser). **Must never be altered by ROM patches.**
  - Lines inside `BEGIN/END SEGA GENESIS`: 68000 assembly emitter + patch/PCM bank serializer.
  - Lines below `# === END SEGA GENESIS ===`: CLI argument parser & `main()`. **Must remain identical to `v271`.**

## 2. Work RAM Map (`$FF0000`\u2013`$FF0150`)
All multi-byte (`.w` / `.l`) variables in 68000 Work RAM **must sit on even addresses**:
- `$FF0000..$FF002E`: Core synth/UI state (`RAM_SCALE_IDX`, `RAM_ROOT_IDX`, `RAM_TEMPERAMENT`, `RAM_TEMP_KEY`, `RAM_MENU_OPEN`, `RAM_MENU_ROW`, etc.).
- `$FF0030..$FF0038`: `RAM_SLIDE_CUR` (`5 words`: live pitch `<< 4` for `FM0..FM4`; `$FFFF` = silent/inactive).
- `$FF0044..$FF004C`: `RAM_SLIDE_DET` (`5 words`: per-voice F-Number detune for `FM0..FM4`).
- `$FF0084`: `RAM_VBL_CNT` (word \u2014 VBlank handshake flag; cleared every frame by `WaitVBlankAndPumpDAC`).
- `$FF00AC` / `$FF00AE` / `$FF00C8`: `RAM_GTR_OCT`, `RAM_PNO_OCT`, `RAM_PCM_OCT` (per-slot octaves `1..7`).
- `$FF00EE`: `RAM_LFO_SPEED` (word \u2014 whammy bar LFO speed preset).
- `$FF0148`: `RAM_GTR_WARP` (word: `0=OFF, 1=MYST, 2=ALIEN, 3=DRIFT`).
- `$FF014A`: `RAM_PNO_WARP` (word: `0=OFF, 1=MYST, 2=ALIEN, 3=DRIFT`).
- **`$FF014C` (`v272`+):** `RAM_AUTO_VIB` (word: `0=OFF/WHAMMY, 1..4=SUBTLE..EXTREME, 5..8=UNI SUBTLE..UNI EXTREME`).
- **`$FF014E` (`v275`+):** `RAM_VOICE_DETUNE` (word: `0=OFF, 1..4=SUBTLE..HONKY-TONK, 5..7=SOFT/WARM/WILD DRIFT, 8=LUSH+DRIFT`).
- **`$FF0150` (`v280`):** `RAM_DRIFT_TICK` (word: free-running frame counter for sustained analog VCO drift).
- **`$FF0152`:** Next free even-aligned Work RAM address.

## 3. Signal Flow for `AUTO VIBRATO` & `VOICE DETUNE`
1. **Patch Load (`LoadFMPatch0` / `LoadFMPatch1`):**
   - Loads 26-byte patch (applying `MYST` / `ALIEN` / `DRIFT` warp if active), prepares `$B4 + ch` in `d0`, patch stereo+LFO byte in `d1`, and FM channel index (`0..4`) in `d2`.
   - Calls `ApplyAutoVibB4`:
     - If `RAM_AUTO_VIB == 0`: preserves `d1` verbatim (`v271` parity).
     - If `1..4` (Ensemble): preserves `$C0` stereo pan bits and applies `AutoVibLeadTbl` (`Ch0`), `AutoVibChordTbl` (`Ch1..3`), or `AutoVibBassTbl` (`Ch4`).
     - If `5..8` (Uniform): preserves `$C0` stereo pan bits and applies `AutoVibLeadTbl` across all channels `Ch0..Ch4`.
     - Restores `d0` (`$B4 + ch`) across **all** exit paths before `YMWrite0` / `YMWrite1`.
2. **Pitch Write (`WriteVoicePitch`):**
   - Computes tempered `Block` (`d2`) and 11-bit `F-Number` (`d3`) for channel `d5` (`0..4`).
   - Calls `ApplyVoiceDetune` before shifting `Block` (`lsl.w #3,d2`) and writing `$A4`/`$A0`:
     - Modes `1..4`: Adds static signed offset from `VoiceDetuneTbl[mode*5 + ch]`.
     - Modes `5..7`: Computes stateless LCG/XOR-shift drift from `(RAM_DRIFT_TICK >> 3)`, `d3`, and `d5`, scaling by `x1` (`SOFT`), `x2` (`WARM`), or `x4` (`WILD`) with tighter bounds on `Ch0`.
     - Mode `8` (`LUSH+DRIFT`): Combines Mode `2` static chorus (`±2/±4`) with Mode `6` `WARM DRIFT`.
     - Clamps 11-bit `F-Number` strictly to `$0001..$07FF` so `Block` (octave) never overflows.
3. **Frame Tick (`UpdateLiveScaleSynth` -> `.VibDone:`):**
   - When `RAM_VOICE_DETUNE >= 5`: increments `RAM_DRIFT_TICK` every frame; whenever `(RAM_DRIFT_TICK & 7) == 0` (~7.5 Hz) and `RAM_ACTIVE_MASK != 0`, loops through `RAM_SLIDE_CUR[0..4]` and refreshes active voices (`>= 0`) via `WriteVoicePitch`.
