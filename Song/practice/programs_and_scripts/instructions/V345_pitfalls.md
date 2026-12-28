# 12-Tone Torus & M68K Free the Software \u2014 `v435` Pitfalls & Guardrails

Critical lessons learned through `v435` so future patches never regress audio, hardware compatibility, or build integrity.

---

## 1. Stereo Pan & `RAM_PAN_FLIP` (`$FF00F6`) Pitfalls
* **NEVER unconditionally clear `RAM_PAN_FLIP` in `.NormPan0` or `.ObCh3`:**
  * In `[HARM]` / `[T+HRM]` / `[ARPH]` / `[TARPH]` (`RAM_ARTIC_MODE != 0`), `LoadFMPatch0` runs twice per note (Ch 1 Lead, then Ch 2 Harmony). When `RAM_PAN_FLIP == 1` (armed by 1 note in `[POLY] + PING-PONG`), Ch 1 Lead routes to Hard Right (`$40`) and Ch 2 Harmony routes to Hard Left (`$80`), swapping the stereo harmony image relative to `NORMAL` (`Ch 1 = L+R`, `Ch 2 = R`) and `OB-XA WIDE` (`Ch 1 = L`, `Ch 2 = R`).
  * `RAM_PAN_FLIP` must ONLY clear in `.NormPan0` when `RAM_STEREO_PAN_POLY_NORMAL_RESET_PHASE_LATCH` (`$FFAE44`) != 0 AND `RAM_ARTIC_MODE == 0` (`[POLY]`).
* **Keep `HandleSettingsInput` `STEREO PAN` guard strictly scoped:**
  * The `andi.w #$FF8F,d2` mask in `HandleSettingsInput` must ONLY trigger when `RAM_MENU_STEREO_PAN_ABC_NOTES_SPECIALPLEADING` (`$FFAE42`) != 0 AND `RAM_P1_ABC_NOTES != 0` AND `RAM_MENU_PAGE == 0` AND `RAM_MENU_ROW == 9`. Widening this guard to other rows would prevent `B`/`C` from closing the menu on normal rows.

## 2. 68000 Register & Addressing Pitfalls
* **Dirty 32-bit upper words in `ScaleTable` lookups (`v433a`):**
  * Always use `adda.w d0,a0` (not `adda.l d0,a0`) after `move.w RAM_SCALE_IDX,d0` / `lsl.w #6,d0`. Upper-word residue in `d0.l` shifts `a0` into unmapped 68000 address space and freezes BlastEm.
* **Unsigned patch/wave comparisons (`>= 32,768` / `$8000`):**
  * Never use signed `tst.w`, `bpl.w`, `ble.w`, or `blt.w` on ROM patch/wave indices that can reach `32,768..65,535` (`$8000..$FFFF`); use unsigned `cmpi.w` + `bls.w` / `blo.w` / `bcc.w` or 32-bit `move.l` / `cmpi.l`.
* **Even-word alignment:**
  * Always place `even` after odd-length `dc.b` string/pattern tables before any `dc.w` / `dc.l` table or 68000 code label (prevents 68000 Address Error exceptions).

## 3. Z80 & ROM Memory Layout Pitfalls
* **Bank-0 Z80 Audio Pinning (`< $008000`):**
  * `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (WAV 00..16) must stay contiguous under `$008000`. Place all name tables, patch banks, and `AlbumData` after `PCMWaveBank`, and place `ExtPCMWaveBank` at the end of ROM (`$380000+` in SSF2 mode).
* **Z80 SRAM Bank Cache Invalidation (`$A00F0B`):**
  * Any routine that writes `$A00F0C`/`$A00F0D` directly (such as `.SbExtWave` or `.SbUsrWav` staging into `$A00B00`) MUST also write `move.b #$FF,$A00F0B` so returning to WAV 00..16 forces `.SbBankChanged` to restore ROM bank pointers.
* **Z80 Driver Cycle Count (`Z80DriverBin`, `$0000..$00B8`):**
  * Never add or remove instructions inside `Z80DriverBin`; its sample rate (`~37.6 kHz`) is cycle-locked to `RAM_PCM_TUNE_K` (`NTSC=206`, `PAL=208`).

## 4. Python Patcher & Toolchain Pitfalls
* **Assembler Path:** `vasmm68k_mot` is installed at `/opt/BIN/vasmm68k_mot`.
* **No Triple Quotes:** Never emit `"""` inside generated ROM Python files; emit every 68k line as an individual single-line double-quoted string with inline `;` comments.
* **PDF/Book Invariant (`v413`):** Every patcher script must slice by `B_MK` and `E_MK` and assert `out[:i0] == orig_pre` and `out[out.index(E_MK):] == orig_post`, followed by `compile(out, DST, "exec")`.
* **Next Free Even Work RAM:** **`$FFAE48`**.
