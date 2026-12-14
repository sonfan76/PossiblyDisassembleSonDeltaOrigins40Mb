# Trials, Tribulations, Red Herrings & Wins: The Complete `v383` \u2192 `v390` Postmortem
**Project:** 12-Tone Torus & M68K Free the Software Synthesizer / Compendium  
**Milestone:** `generate_12_tone_torus-v390-cc0.py` (`v271` PDF Parity + `v155` Audio Parity)  
**Target Hardware:** Sega Genesis / Mega Drive (Motorola 68000 + Z80 + YM2612 + SN76489 + VDP)  

---

## Part 1: Every False Start, Red Herring & Hardware Trap

### 1. The Z80 SRAM Streaming Trap & The "Higher Quality" Myth (`v398`/`v399`)
* **The False Start:** Earlier builds (`v398`/`v399`) introduced 9 new PCM wavetables (`WAV 32..40`, including `CHORUS PWM LEAD`) by rewiring `SyncPCMToZ80` to overwrite Z80 bank registers (`$A00F0A..$0F0D`) and stream 1,024 bytes from 68000 ROM into Z80 SRAM (`$A01000`) on every single note trigger\u2014under the false premise that this was a "higher quality" PCM engine.
* **Why It Failed:**
  * `Z80DriverBin` (`$0000..$00B8`) was the exact same 185-byte ~37.6 kHz software phase-accumulator reading the exact same 1,024-byte (`$02..$FD`) 8-bit format.
  * Streaming 1,024 bytes into Z80 SRAM on every note attack caused bus contention and audio dropouts, even though `PCMWaveBank`'s 32 KB Z80 bank (`32 × 1,024` bytes) already had **24 completely unused built-in slots (`WAV 08..31`)** sitting idle.

### 2. Putting Drums & Wavetables Behind the 1.6 MB FM Bank (`v384`\u2013`v385`)
* **The False Start:** Placing Section 5 (`DACKickPCM`, `DACSnarePCM`, `PCMWaveBank`) *after* `FMPatchBank` (`~1.6 MB` in SuperWOPN builds).
* **The Symptom:** The 512 KB CC0 ROM worked, while the 2 MB SuperWOPN ROM had sluggish drum timing and broken `[HARM]` harmony.
* **The Hardware Cause:** In the 2 MB ROM, `DACKickPCM` and `PCMWaveBank` landed in high, separate 32 KB Z80 banks (`> $1A0000`). Whenever drums played alongside `[PCM]` or `[HARM]`, `Z80DriverBin` had to bit-bang 9 serial writes to `$6000` **twice per audio sample** (~75,200 bank switches/sec), choking Z80 throughput and colliding with 68000 `YMWrite0` `$28`/`$2A` writes.

### 3. Static 256-Sample `math.sin` Loops vs. Saturated 1,024-Sample Evolving Waves (`v387`)
* **The False Start:** Our first synthesis pass for `WAV 08..16` generated linearly normalized `math.sin` tables locked to a static 256-sample cycle (`i / 256.0`), making `WAV 16: CHORUS PWM LEAD` sound weak compared to `v399`'s `WAV 40`.
* **The Hardware Cause:** `Z80DriverBin`'s phase accumulator traverses the **entire 1,024-byte window (`4` cycles)** before looping. `v399`'s `WAV 40` swept **16 hard-edged `$F6`/`$0A` PWM steps (`52`..`172` samples)** across all 1,024 samples at full DAC rail amplitude, while `WAV 32..39` used **2.2× wave-saturation (`_sat1024`)** and 1,024-sample chorus beat ratios (`255/256` and `257/256`).

### 4. The `600`-Sample Adventure Kid (`AKWF.zip`) Octave Mismatch (`v387` \u2192 `v388`)
* **The False Start:** `_resample_to_1024_pcm` originally checked `len(samples) <= 512` to decide whether a `.wav` file was a single-cycle waveform (`cycles = 4`) or an already-tiled 4-cycle wave (`cycles = 1`).
* **The Symptom:** Official CC0 Adventure Kid (`AKWF.zip`) single-cycle `.wav` files are **600 samples** long (`> 512`), so the resampler treated them as 4-cycle waves (`cycles = 1`)\u2014playing every AKWF waveform **2 octaves flat** relative to `WAV 00..16`.

### 5. The `cnop 0,$8000` Section-Alignment Red Herring (`v388` \u2192 `v389`)
* **The Red Herring:** When loading `2,048` AKWF waveforms (`2.32 MB` total ROM), drums, harmony, and `WAV 08..16` broke\u2014while a `1,500`-wave (`1.73 MB`) build worked. Initially, this looked like a 2 MB vs. 4 MB emulator mapper threshold.
* **The Real Hardware Cause:** Inspecting the compiled ROM revealed `cnop 0,$8000` before `DACKickPCM` + `ExtPCMWaveBank` forced `vasm` to align the entire `org0003` section to `32 KB` (`acrwx32768`), inserting 30 KB of padding that pushed `PCMWaveBank` (`WAV 00..16`) across `$010000` into **Bank 2** while leaving `DACKickPCM` in **Bank 1 (`$008000`)**\u2014re-introducing cross-bank `$6000` thrashing!
* **Secondary UI Leak:** External `WAV 017+` also appeared in `[PCM]` even when `EXT INST` was set to `OFF (CC0)`, unlike FM patches `128+` which stayed gated behind `RAM_EXT_INST_ON`.

### 6. Assembler (`vasm`) Scope & Branch Traps (`v389`)
* **Trap A (`error 2029: branch destination out of range`):** Calling `bsr.w GetActivePcmMax` from `MainLoop` failed because `FMPatchBank` (`~1.6 MB`) sits between `MainLoop` and `GetActivePcmMax`, exceeding the 68000's `±32 KB` 16-bit relative branch range.
* **Trap B (`error 3007: undefined symbol <HandleSettingsInput .HsiFullRedraw>`):** Defining global label `GetActivePcmMax:` right above `.EditExtInst:` split `HandleSettingsInput`'s local `.label` scope in `vasm`.
* **Trap C (Duplicate Anchor Assertions in Python Patchers):** Shared assembly lines appearing in both `.AChkUPcm` and `.AChkDPcm` tripped strict `count == 1` string assertions until explicitly handled with `.replace(..., 2)`.

### 7. Backing Note Hijacking the Secret Mandolin in `[HARM]` (`v389` \u2192 `v390`)
* **The False Start:** On Settings Page 2 Row 23 (`[*]`, `[+]`, `[-]`), `ApplyMandolinXYZ` pulses Pad 2 `X/Y/Z` (`bits 6..8`) on and off every 1\u20133 frames. Holding a bass note + mandolin note worked in `[POLY]`, but in `[HARM]` / `[LEGA]` the backing note hijacked the voice after the first pluck.
* **The Root Cause:** During the OFF half of `ApplyMandolinXYZ`, `SelectMonoBtnByPrio` (`Last-Note Priority`) saw only the backing note held and overwrote `RAM_PCM_LAST_BTN` with the backing note. When the mandolin pulsed back ON, `RAM_PAD2_6NEW` was `0` (because the player's finger never lifted), locking the synth onto the backing note.

---

## Part 2: Every Solution That Won (`v386` \u2192 `v390`)

1. **Contiguous Bank-1 Audio Pinning (`< 64 KB`) (`v386` & `v389`):**
   * Moved Section 5 (`DACKickPCM`, `DACSnarePCM`, `PCMWaveBank`) ahead of `FMPatchBank` using `even` alignment (eliminating the duplicate `cnop 0,$8000`).
   * Kept all `19 KB` (`1 KB` kick + `1 KB` snare + `17 KB` `WAV 00..16`) inside **Bank 1 (`< $010000`)**, eliminating Z80 `$6000` bank switches during built-in PCM and drum playback.
   * Upgraded all cross-bank calls and pointers (`adda.l d0,a0`, `jsr GetActivePcmMax`, `jmp SyncPCMToZ80`) to 32-bit addressing and placed `GetActivePcmMax` cleanly above `ClearPlaneB:` outside local `.label` scopes.

2. **17 Built-In CC0 PCM Wavetables (`WAV 00..16`) (`v387`):**
   * Synthesized 9 saturated, evolving 1,024-byte CC0 wavetables (`DETUNED SUPERSAW`, `CHORUS PULSE PWM`, `CRYSTAL BELL TINE`, `ADDITIVE ORGAN`, `ENSEMBLE CHOIR II`, `RESONANT FILTER`, `SUB OCTAVE STACK`, `ANALOG BRASS II`, and exact 16-step `$F6`/`$0A` `CHORUS PWM LEAD`) directly in `PCMWaveBank`\u2014zero external files required, zero Z80 SRAM streaming.

3. **Automatic Single-Cycle & Zero-Crossing Detection (`v388`):**
   * Upgraded `_resample_to_1024_pcm` to check both sample length (`n <= 768`) and upward zero-crossings (`zc <= 2`), tiling 600-sample `AKWF.zip` single-cycle `.wav` files `4×` into exact unison pitch with `WAV 00..16`.

4. **`EXT INST` Gating for External PCM Wavetables (`v389`):**
   * Implemented `GetActivePcmMax` (`16` when `EXT INST` is `OFF`, `PCM_WAV_MAX` when `ON`) across `A+Left/Right`, `A+Up/Down`, and the Page 4 (`INST`) rolling wheel, clamping `RAM_PCM_WAV` / `RAM_INST_IDX` safely when `EXT INST` toggles off.

5. **Alternating Mandolin Counterpoint in `[HARM]` / `[LEGA]` (`v390`):**
   * Added pluck-edge synthesis for Pad 2 `X/Y/Z` (`or.w d0,d5`) during the mandolin ON half in `.MPick`, gated by `RAM_MANDO_KILL` (`$FF02C2`: `0 = Alternating Counterpoint` default, `1 = Legacy v389 Backing Priority`).

6. **Automated `build_megawopnwav.sh` 4.00 MiB Pipeline (`v390`):**
   * Delivered a repeatable one-command build (`./build_megawopnwav.sh 390`) packing **30,298 SuperWOPN `.wopn` + `.tfi` FM patches**, **17 built-in CC0 PCM wavetables**, and **2,100 AKWF `.wav` wavetables** into a verified `4,194,304`-byte (`4.00 MiB`) linear Genesis ROM running at 60 fps.

---

## Part 3: Next Victory \u2014 `v391` SSF2 Memory Mapper (`8 MB`\u2013`32 MB`)
* **Goal:** Break past the 4 MB (`$3FFFFF`) linear Genesis ceiling using the open-source **SSF2 Bank-Switching Mapper (`$A130F1`\u2013`$A130FF`)** so Slots `0..6` (`$000000..$37FFFF`, `3.5 MB` fixed) hold the engine, Bank-1 drums + `WAV 00..16`, full SuperWOPN `.wopn`/`.tfi`, and full 8-track CC0 Album, while Slot 7 (`$380000..$3FFFFF` via `$A130FF`) bank-switches through **all `4,300+` AKWF waveforms** in one 8 MB+ mega-cartridge.
