# 12-Tone Torus ROM \u2014 `v436` Engineering Pitfalls & Invariants

1. **Never Share `RAM_PAN_FLIP` (`$FF00F6`) Between `[POLY]` L/R Bounce and `[HARM]` One-Way Latching:**
   * **What went wrong in `v435`:** Forcing `move.w #1,RAM_PAN_FLIP` in `.PingPongPan` when `RAM_ARTIC_MODE == 0` (`[POLY]`) prevented `RAM_PAN_FLIP` from toggling `0 <-> 1`, freezing regular `[POLY] + PING-PONG` (and external MIDI when `RAM_ARTIC_MODE == 0`) to Hard Left (`$80`).
   * **Invariant (`v436`):** Keep `RAM_PAN_FLIP` (`$FF00F6`) toggling `eori.w #1,RAM_PAN_FLIP` on every `[POLY]` note so regular ping-pong always alternates Left (`$80`) <-> Right (`$40`), while `RAM_HARM_PAN_PHASE` (`$FFAE48`) holds the one-way `[HARM]` phase latch.

2. **Keep `.NormPan0` Auto-Reset Gated on `RAM_ARTIC_MODE == 0` (`[POLY]`):**
   * In `[HARM]` (`RAM_ARTIC_MODE == 2`), players flip `STEREO PAN` between `NORMAL` and `PING-PONG` bar-to-bar while playing notes. `.NormPan0` MUST keep `tst.w RAM_ARTIC_MODE` -> `bne.w .NormPanKeepFlip` so playing notes in `[HARM] + NORMAL` never clears `RAM_HARM_PAN_PHASE`.

3. **Work RAM Even Alignment (`$FFAE4A` Next Free):**
   * The Motorola 68000 throws an Address Error exception (`RTE` -> `$DFFFFE` freeze) on any word/long access to an odd address. Next free even-aligned Work RAM address after `RAM_HARM_PAN_PHASE` (`$FFAE48`) is **`$FFAE4A`**.

4. **Bank 0 Z80 Contiguity & `ScaleTable` `adda.w` Invariants:**
   * Keep `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` contiguous under `$008000` (Bank 0) with zero variable-length tables inserted between them.
   * Always use 16-bit `adda.w d0,a0` (never `adda.l d0,a0` without clearing upper bits) when indexing `ScaleTable`.
   * Preserve the `v413` PDF/Book compendium section byte-for-byte in every ROM generator patcher.
