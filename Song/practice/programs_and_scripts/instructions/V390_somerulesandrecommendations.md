# Strict Engineering Rules & Guardrails for Future AI Sessions
**Project:** 12-Tone Torus & M68K Free the Software Synthesizer / Compendium  
**Current Verified Baseline:** `generate_12_tone_torus-v390-cc0.py` (`v271` PDF Parity + `v155` Audio Parity)  
**Target Hardware:** Sega Genesis / Mega Drive (`vasmm68k_mot`, BlastEm, EverDrive / MegaSD)  

---

## 1. Zero Bullshit & Honesty Rules
1. **Never fabricate hardware capabilities or "higher quality" modes:**
   * `Z80DriverBin` (`$0000..$00B8`) is a fixed 185-byte ~37.6 kHz software phase-accumulator reading 1,024-byte (`$02..$FD`) 8-bit wavetables.
   * Do **not** claim that streaming 1,024 bytes into Z80 SRAM (`$A01000`) per note or moving wavetables to another bank creates a "higher quality" engine. State the actual byte layout, cycle cost, and sample rate honestly.
2. **Never copy broken legacy code when clean math or exact offsets exist:**
   * Do not import architectural hacks from broken intermediate versions (`v398`/`v399`) when the clean `v390` Bank-1 / `ExtPCMWaveBank` architecture already handles it natively.
3. **Admit uncertainty immediately:**
   * If you have not checked an anchor count, byte offset, or branch distance against the uploaded source file, say so before writing code\u2014never guess.

---

## 2. Hard Sega Genesis & `vasm` Assembly Invariants
1. **Never modify `Z80DriverBin` (`$0000..$00B8`):**
   * It is a cycle-counted loop (`185` bytes). Changing a single instruction or byte length breaks sample timing and `SetPCMStepGlobal` concert pitch (`RAM_PCM_TUNE_K`: `206` NTSC / `208` PAL).
2. **Keep `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (`WAV 00..16`) pinned together in Bank 1 (`< $010000`):**
   * Section 5 **must** remain placed **before** Section 4 (`FMPatchBank`) using `even` alignment (never `cnop 0,$8000` before `DACKickPCM` or `PCMWaveBank`).
   * Splitting drums (`Bank 1`) and `PCMWaveBank` (`Bank 2+`) across a `$010000` boundary causes ~75,200 `$6000` bank switches/sec, destroying drum tempo and `[HARM]` harmony.
3. **Use 32-bit addressing (`jsr`, `jmp`, `adda.l`) across `FMPatchBank`:**
   * `FMPatchBank` can exceed `1.6 MB`. Any `bsr.w`, `bra.w`, or 16-bit `adda.w` crossing `FMPatchBank` causes `vasm error 2029` (branch out of range) or silent 64 KB pointer wrap-around.
4. **Never place a global label (`Label:`) inside a routine that uses local `.labels`:**
   * In `vasm`, defining a global label resets local `.label` scope, breaking subsequent `.local` branches (`error 3007: undefined symbol`). Always place new helper routines outside existing routines (e.g., right above `ClearPlaneB:`).
5. **Respect `RAM_EXT_INST_ON` (`EXT INST`) parity:**
   * External FM patches (`128+`) and external PCM wavetables (`WAV 017+`) must both stay hidden/clamped when `EXT INST` is `OFF (CC0)`, and unlock only when `EXT INST` is `ON`.

---

## 3. Python Patcher & Workflow Rules
1. **Always verify exact anchor counts in the uploaded Python source before generating a patch script:**
   * Never assume `t.count(old) == 1` without checking the actual source file first; if a snippet appears twice (e.g., `.AChkUPcm` and `.AChkDPcm`), handle it explicitly with `.replace(..., 2)`.
2. **Keep patcher scripts (`make_v391.py`, etc.) compact and self-contained:**
   * Format patch scripts in short, clean boxes (`~25\u201355` lines) that can be pasted into `nedit` without truncation.
   * Always assert 100% character-for-character parity above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` against both the source version and `v271` (PDF/Book baseline).
3. **Always provide build commands in the user's preferred order:**
   * Small CC0 ROM build line first on its own line (`--no-album`), followed by AKWF/Mega/SuperWOPN build commands (`./build_megawopnwav.sh`, `./build_superwopn.sh`).
4. **Preserve every existing feature and default (`v155` audio parity):**
   * Any new setting or behavior (such as the upcoming `v391` SSF2 mapper on `$A130F1`\u2013`$A130FF`, or `RAM_MANDO_KILL` `$FF02C2`) must leave standard `<= 4 MB` builds, MIDI (`v290`\u2013`v326`), Dual-Genesis Link (`v327`\u2013`v340`), and `v155` audio behavior 100% intact.

---

## 4. Next Session Starting Point (`v391` SSF2 Mapper)
* **Input files to load:** `generate_12_tone_torus-v390-cc0.py` + `HANDOFF_v390.md`.
* **Objective:** Implement the **SSF2 Memory Mapper (`$A130F1`\u2013`$A130FF`)** so Slots `0..6` (`$000000..$37FFFF`, `3.5 MB` fixed) hold the engine, Bank-1 drums + `WAV 00..16`, full SuperWOPN `.wopn`/`.tfi`, and full 8-track CC0 Album, while Slot 7 (`$380000..$3FFFFF` via `$A130FF`) bank-switches through **all `4,300+` AKWF waveforms** in one 8 MB+ mega-ROM.
