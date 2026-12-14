# 12-Tone Torus & M68K Free the Software Compendium \u2014 `v390` Handoff Document
**License:** CC0 1.0 Universal (Public Domain)  
**Primary Generator:** `generate_12_tone_torus-v390-cc0.py`  
**Verified Baselines:** `v271` (PDF/Book Compendium parity) & `v155` (Audio/Z80/YM2612 parity)  
**Target Hardware:** Sega Genesis / Mega Drive (Motorola 68000 + Yamaha YM2612 + TI SN76489 PSG + Z80 DAC Engine + VDP)  

---

## 1. Verified `v390` ROM Lineup & Build Commands
All five `v390` ROM configurations assemble with zero errors and pass `verify_rom.py` (`Z80 SHA256=1807f3dfd530`, `PCMWaveBank` pinned inside Bank 1 `< 64 KB`):

| Build Target | Binary Filename | Size (Bytes) | Contents |
| :--- | :--- | :--- | :--- |
| **CC0 Standalone** | `12_tone_torus_v390_cc0.bin` | `524,288` (`512 KiB`) | 40 CC0 FM patches (`00..39`) + 17 CC0 PCM wavetables (`WAV 00..16`) |
| **AKWF 2 MB** | `12_tone_torus_v390_akwf2mb.bin` | `2,097,152` (`2.00 MiB`) | 40 CC0 FM + 17 CC0 PCM + `1,500` external AKWF `.wav` waves (`WAV 017..1516`) |
| **AKWF 4 MB** | `12_tone_torus_v390_akwf4mb.bin` | `4,194,304` (`4.00 MiB`) | 40 CC0 FM + 17 CC0 PCM + `3,500` external AKWF `.wav` waves (`WAV 017..3516`) |
| **SuperWOPN + TFI** | `12_tone_torus_v390_superwopn_tfi.bin` | `2,097,152` (`2.00 MiB`) | 40 CC0 + 128 WOPN + `30,130` `.tfi`/`.wopn` FM patches + 17 CC0 PCM |
| **Mega 4 MB (All-In-One)** | `12_tone_torus_v390_mega4mb.bin` | `4,194,304` (`4.00 MiB`) | Full SuperWOPN `.wopn`+`.tfi` (`30,298` patches) + 17 CC0 PCM + `2,100` AKWF waves (`WAV 017..2116`) |

### Build Scripts & One-Liners
* **Mega 4 MB (`./build_megawopnwav.sh 390`):**
  ```bash
  chmod +x build_megawopnwav.sh && ./build_megawopnwav.sh 390
  ```
* **SuperWOPN + TFI (`./build_superwopn.sh 390`):**
  ```bash
  ./build_superwopn.sh 390
  ```
* **512 KB CC0 Standalone:**
  ```bash
  python3 generate_12_tone_torus-v390-cc0.py --no-album --genesis-asm 12_tone_torus_v390_cc0.asm && /opt/BIN/vasmm68k_mot -Fbin -o "12_tone_torus_v390_cc0.bin" "12_tone_torus_v390_cc0.asm"
  ```
* **PDF / Book Compendium (`v271` 100% Parity):**
  ```bash
  python3 generate_12_tone_torus-v390-cc0.py --book --theme light --covers-theme grimoire --atlas --transitions -o 12_tone_torus_compendium_v390.pdf
  ```

---

## 2. Key Architectural Changes Completed (`v383` -> `v390`)

### A. Bank 1 Pinning (`< 64 KB`) for Drums + Built-in Wavetables (`v386`\u2013`v389`)
* **Problem Solved:** Placing `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` *after* `FMPatchBank` (`~1.6 MB`) or aligning `PCMWaveBank` with a duplicate `cnop 0,$8000` split drums (`Bank 1`) and wavetables (`Bank 2+`) across 32 KB Z80 `$6000` banks, causing `$6000` bank thrashing (~75,200 switches/sec) that broke drum tempo and `[HARM]` harmony.
* **Solution:** Section 5 (`DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank`) is placed **before** Section 4 (`FMPatchBank`), aligned with `even` (no duplicate `cnop 0,$8000`), keeping all `19 KB` (`1 KB + 1 KB + 17 KB`) contiguous inside **Bank 1 (`< $010000`)**.
* **32-Bit Long Addressing:** All jumps/pointers crossing `FMPatchBank` (`adda.l d0,a0`, `jmp SyncPCMToZ80`, `jsr GetActivePcmMax`) use 32-bit addressing to prevent 16-bit `±32 KB` branch/offset wraps.

### B. 17 Built-In CC0 PCM Wavetables (`WAV 00..16`) & AKWF Auto-Detection (`v387`\u2013`v388`)
* **`WAV 00..07`:** Original 8 CC0 wavetables (`FAIRLIGHT CHOIR` .. `SUB OCTAVE SINE`).
* **`WAV 08..16` (New Saturated & Evolving 1,024-Byte Wavetables):**
  * `WAV 08: DETUNED SUPERSAW` (3-oscillator saturated detuned saw)
  * `WAV 09: CHORUS PULSE PWM` (dual-comparator evolving PWM)
  * `WAV 10: CRYSTAL BELL TINE` (non-harmonic overtone chime)
  * `WAV 11: ADDITIVE ORGAN` (Hammond drawbar harmonic stack)
  * `WAV 12: ENSEMBLE CHOIR II` (formant chorus ensemble)
  * `WAV 13: RESONANT FILTER` (sweeping resonant peak filter)
  * `WAV 14: SUB OCTAVE STACK` (sub-octave + fundamental weight)
  * `WAV 15: ANALOG BRASS II` (saturated OB-style brass)
  * `WAV 16: CHORUS PWM LEAD` (exact 16-step hard-edged `$F6`/`$0A` PWM sweep)
* **External `--pcm-waves` (`WAV 017+`):**
  * `_resample_to_1024_pcm` auto-detects single-cycle `.wav` files (including 600-sample Adventure Kid `AKWF.zip` waveforms via `n <= 768` or upward zero-crossing count `zc <= 2`) and tiles them `4×` into unison pitch with `WAV 00..16`.
  * **Gated behind `EXT INST` (`RAM_EXT_INST_ON`):** `GetActivePcmMax` clamps `[PCM]` to `WAV 00..16` when `EXT INST` is `OFF (CC0)`, and unlocks `WAV 017..PCM_WAV_MAX` when `EXT INST` is `ON`.

### C. Secret Mandolin Counterpoint in `[HARM]` / `[LEGA]` (`v390`)
* In `.MPick`, when `RAM_MANDOLIN_XYZ != 0` (`[*]`, `[+]`, `[-]` on Settings Page 2 Row 23) and `RAM_MANDO_KILL == 0`, Pad 2 `X/Y/Z` (`d4 & $01C0`) synthesizes a fresh pluck edge on every ON half of `ApplyMandolinXYZ`, alternating cleanly between **mandolin plucks** and **held backing harmony notes** in `[HARM]` / `[T+HRM]` / `[LEGA]`.

---

## 3. Complete 68000 Work RAM Map (`$FF0000`\u2013`$FF02C3`)
* `$FF0000` `RAM_SCALE_IDX` (w): Active scale (`0..59`)
* `$FF0002` `RAM_MODE` (w): Active slot (`0=[GTR]`, `1=[PNO]`, `2=[PCM]`, `3=[ALB]`)
* `$FF0004` `RAM_KEY_ROOT` (w): Active root (`0..11`)
* `$FF0050` `RAM_INST_IDX` (w): Active patch/wave index (`0..39` CC0, `128..255` WOPN, `512+` TFI; `0..PCM_WAV_MAX` in `[PCM]`)
* `$FF0066` `RAM_LIVE_OCT` (w): Active octave (`1..7`)
* `$FF006A` `RAM_TUNING_IDX` (w): Concert pitch (`0=440HZ`, `1=432HZ`, `2=444HZ`, `3=415HZ`)
* `$FF006C` `RAM_ARTIC_MODE` (w): Articulation (`0..13`: `[POLY]`..`[ARP]`)
* `$FF007E` `RAM_JAM_GROOVE` (w): 808 drum pattern (`0=OFF`, `1..6`)
* `$FF0092` `RAM_SH1_SUB` (w): PSG layer mode (`0..10`)
* `$FF0094` `RAM_DLY_MODE` (w): Stereo delay (`0=OFF`, `1=CHOR`, `2=SLAP`, `3=LONG`)
* `$FF00C6` `RAM_PCM_WAV` (w): Saved `[PCM]` wavetable (`0..PCM_WAV_MAX`)
* `$FF00DC` `RAM_PCM_TUNE_K` (w): Z80 DAC pitch multiplier (`206` NTSC, `208` PAL)
* `$FF00E4` `RAM_HARM_INT` (w): Harmony interval (`0=3RD`, `1=5TH`, `2=6TH`, `3=OCT`, `4=2ND`)
* `$FF00F4` `RAM_STEREO_MODE` (w): Stereo pan (`0=NORM`, `1=OB-XA`, `2=PING-PONG`, `3=PIANO 5-V`, `4=PIANO 88`)
* `$FF00F8` `RAM_TEMPERAMENT` (w): Tuning system (`0=EQUAL 12-TET`, `1=RAMEAU 1726` / `.scl`)
* `$FF0120` `RAM_ROT_FNUM` (13w): Cached tonic-rotated YM2612 F-Numbers (`C..C'`)
* `$FF0146` `RAM_EXT_INST_ON` (w): `0=OFF (CC0)`, `1=ON` (unlocks FM `128+` & PCM `WAV 017+`)
* `$FF0148` `RAM_GTR_WARP` / `$FF014A` `RAM_PNO_WARP` (w): `0=OFF`, `1=MYST`, `2=ALIEN`, `3=DRIFT`
* `$FF014C` `RAM_AUTO_VIB` (w): Auto vibrato (`0..8`)
* `$FF014E` `RAM_VOICE_DETUNE` (w): Chorus / VCO drift (`0..8`)
* `$FF018E` `RAM_MIDI_MODE` (w): `0=SYNTH (14)`, `1=5-VOICE POLY`, `2=GM MULTI`
* `$FF0194` `RAM_MIDI_SUSTAIN` (w): `0=OFF`, `1=HOLD`, `2..5=TIMED`, `6=1-CHORD LATCH`
* `$FF021C` `RAM_MANDOLIN_XYZ` (w): Secret Row 23 Pad 2 `X/Y/Z` mandolin (`0=[ ]`, `1=[*]`, `2=[+]`, `3=[-]`)
* `$FF0220` `RAM_LINK_ROLE` (w): Dual-Genesis Link (`0=OFF`, `1=MSTR`, `2=UNIS`, `3=SLAV`)
* `$FF02BE` `RAM_GM_BANK_SEL` (w): Active GM MULTI bank (`0=WOPN`, `1..N=TFI Packs`, `N+1..N+4=Random`)
* `$FF02C2` `RAM_MANDO_KILL` (w): Mandolin `[HARM]` priority (`0=Alternate with backing` default, `1=Legacy v389 backing wins`)

---

## 4. Critical Hardware Invariants (Do Not Break)
1. **`Z80DriverBin` (`$0000..$00B8`):** Cycle-counted ~37.6 kHz phase-accumulator loop (`185` bytes). Never change its instruction count or byte length.
2. **Bank 1 Locality (`< $010000`):** `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (`WAV 00..16`) must remain together before `FMPatchBank` with `even` alignment so Z80 `$6000` bank switching never occurs during built-in PCM or drum playback.
3. **`v271` PDF Parity:** Never alter any code above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR`.

---

## 5. Next Milestone Blueprint: `v391` \u2014 SSF2 Memory Mapper (`8 MB`\u2013`32 MB`)
To pack **all `4,300+` AKWF waveforms (`~4.4 MB`) + full SuperWOPN `.wopn`/`.tfi` (`~1.7 MB`) + full 8-track CC0 Album (`~1.1 MB`) = `~7.3 MB`** into a single mega-cartridge:
1. **SSF2 Hardware Bank Registers (`$A130F1`\u2013`$A130FF`):**
   * Supported natively by BlastEm, EverDrive Pro, MegaSD, and MiSTer (`8 × 512 KB` slots covering `$000000..$3FFFFF`, up to 64 pages = `32 MB`).
   * At boot (`EntryPoint`), initialize SSF2 slots `0..6` linearly (`$A130F1=$00` or SRAM-safe, `$A130F3=$01`, `$A130F5=$02`, `$A130F7=$03`, `$A130F9=$04`, `$A130FB=$05`, `$A130FD=$06`) so `$000000..$37FFFF` (`3.5 MB` fixed) holds all code, Bank-1 drums + `WAV 00..16`, full `FMPatchBank`, and `AlbumData` without bank switching.
2. **Switchable Slot 7 (`$380000..$3FFFFF` via `$A130FF`):**
   * Place `ExtPCMWaveBank` (`WAV 017+`, up to `4,300+` waves) starting at `$380000` (SSF2 page `7+`).
   * Inside `SyncPCMToZ80` (`.SbExtWave:`), compute `page = 7 + (ext_wave_idx >> 9)` (`512` waves = `512 KB` per SSF2 page), write `move.b d2,$A130FF`, and pass `$380000 | ((ext_wave_idx & $1FF) << 10)` to `.SbSetBaseAddr` so the Z80 (`$6000`) reads any wave across all `8 MB`\u2013`32 MB` transparently.
3. **Optional Minor Cleanup:** Add `clr.w RAM_MANDO_KILL` to `.HsiResetAll`.
