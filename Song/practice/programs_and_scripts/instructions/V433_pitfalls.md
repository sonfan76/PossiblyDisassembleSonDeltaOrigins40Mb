# PITFALLS & LESSONS LEARNED \u2014 12-Tone Torus & Harmonic Atlas (`v432a1` -> `v432a3`)

---

## 1. `vasmm68k_mot` `.local` Label Scope Rules (CRITICAL)
* **Pitfall:** In `vasmm68k_mot` (Motorola syntax), any label **without** a leading dot (e.g., `PolyModeMultiVoice:` or `PolyMaxVoicesTbl:`) opens a **new global label scope** and immediately terminates the `.local` scope of the subroutine above it.
  * Inserting a global label inside `UpdateLiveScaleSynth:` (between `.PolyMode:` and `.PolyDirectPCM:`) blinds `UpdateLiveScaleSynth` to `.PolyDirectPCM`, `.ArpMode`, `.PArpMode`, `.DualMode`, and `.KillAllLive` below it\u2014and blinds the new routine to `.PolyMode` above it.
  * Conversely, giving a lookup table a leading dot (`.PolyMaxVoicesTbl:`) inside `UpdateLiveScaleSynth` hides it from external global routines (`TrimPadSusToVoices`, `ForwardJoypadLink`).
  * Calling a `.local` label belonging to another routine (e.g., `jsr .KillAllLive` inside `HandleSettingsInput`) fails with `error 3007: undefined symbol`.
* **Rule:**
  1. Any helper label added *inside* an existing routine (`UpdateLiveScaleSynth`, `HandleSettingsInput`, `UpdateDelayPedal`) **must** start with `.` (e.g., `.PolyModeMultiVoice:`).
  2. Any shared global subroutine or lookup table (`ClearPoly5Voices:`, `PolyMaxVoicesTbl:`, `PolyStealModeTbl:`) **must** be placed *after* the final `rts` of `UpdateLiveScaleSynth` (outside any `.local` scope) and followed by `even` if it contains `dc.b` tables.

---

## 2. 60 Hz Round-Robin Voice-Stealing Loop When `held_buttons > max_voices`
* **Pitfall:** Scanning the full currently-held 12-bit button mask `d4` during voice allocation in `STEAL` modes (`5-VOICE STEAL`, `4-VOICE STEAL`, `3-VOICE STEAL`) causes an infinite 60 Hz round-robin voice-steal loop whenever the player holds more keys than `max_voices` (e.g., 6 keys in 5-voice mode). On Frame 1, key 6 steals slot 0 (evicting key 1); on Frame 2, key 1 is still `1` in `d4` and steals slot 1 (evicting key 2), creating an unintended 60 Hz mandolin tremolo.
* **Rule:**
  1. Keep the **Release pass** scanning full `d4` so lifting any held button immediately releases its slot.
  2. Filter the **Allocation / Steal pass** to **rising-edge presses only** via `RAM_PV5_OLD_D4` (`$FFAE40`): `new_d4 = d4 & ~RAM_PV5_OLD_D4`.
  3. **Mandolin Compatibility:** Because `ApplyMandolinXYZ` runs *before* `.PolyModeMultiVoice` and alternates Pad 2 X/Y/Z bits (`$01C0`) between `1` and `0` on ON/OFF half-cycles, `RAM_PV5_OLD_D4` naturally sees a fresh `1` edge on every ON half-cycle without breaking the Row 23 Mandolin effect.

---

## 3. Exact Indentation & String Anchors in `generate_12_tone_torus-v432-cc0.py`
* **Pitfall:** Not every 68000 label line in the Python generator string list has 8 leading spaces inside its quotes. Specifically, `".UdpChkDual:",` has **0 leading spaces** (`'".UdpChkDual:",'`), whereas most labels have 8 (`'        ".PolyMode:",'`).
* **Rule:** Always read and verify exact anchor lines directly from the target `.py` source before writing `rep_once` blocks, and never use triple-quoted strings (`"""` or `'''`) inside ASM replacement literals.

---

## 4. `tar` Archive Extraction & Shell Quoting
* **Pitfall:** `archive_old_subdirs.tar.xz` stores paths with a leading `./` (`./patches/`, `./guide/`) and contains filenames with spaces and brackets (`002 [GYB] fmmidi.wopn`, `Tiny Toon Adventures.wopn`).
* **Rule:** Always inspect with `tar -tf archive_old_subdirs.tar.xz` first and extract targeted subtrees using the exact `./` prefix (`tar -xvf archive_old_subdirs.tar.xz ./patches`) rather than unpacking stale directories over active work files.

---

## 5. Non-Negotiable Codebase & Build Guardrails
* **Gated Defaults:** Any new Page 2 setting (such as ID `60` `POLY VOICES`) **must** default to `0` (`3-VOICE (DEF)`) at boot and `RESET ALL`, and every hook must check `RAM_POLY_VOICES == 0` first so default behavior is 100% untouched.
* **PDF/Book & CLI Parity:** Never alter anything outside `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`; always assert `out_pre == orig_pre` and `out_post == orig_post`.
* **ROM Verification:** Every compiled `.bin` must pass `python3 verify_rom.py <rom.bin>` (`LINEAR (0.25 MiB, end=$0003FFFF)`, exact Z80 hash, `PCMWaveBank=$002000`).
* **Patcher Delivery Size:** Keep individual patcher scripts or copy-paste boxes strictly under **~75 lines** so chat UI blocks never truncate mid-file.
