12-Tone Torus & M68K Free the Software Album ROM \u2014 Engineering Pitfalls (v432)

This document captures the exact hardware, voice-allocation, and UI traps encountered during v431a\u2013v432 development so future contributors and AI assistants never repeat them.

1. Upstream Button-Mask Faking vs. .PolyMode Voice Allocation

\u2022 The Trap: .PolyMode allocates at most 3 FM voices (Ch0, Ch1, Ch2) by scanning the 12-bit controller mask d4 strictly from Bit 0 upward to Bit 11, stopping as soon as 3 active bits are assigned.
\u2022 What Goes Wrong: If an upstream sustain routine leaves 4 or more bits lit in d4 (such as 3 low sustaining notes + 1 newly pressed high note), .PolyMode assigns all 3 voices to the lowest 3 bits and completely ignores the newly pressed higher buttons\u2014making upper melody notes go silent.
\u2022 The Rule: Any timed multi-note sustain on controller buttons must enforce a voice-cap trim (TrimPadSusToVoices: 3 in [POLY]/[P+ARP], 2 in [DUAL]/[TRIPL], 1 in mono modes) by expiring the unheld bit with the smallest remaining timer (oldest tail) so new presses always win a voice.

2. Shared Countdown Timers in Timed Poly Sustain

\u2022 The Trap: Using a single shared release timer (RAM_PAD_SUS_TMR) while OR-ing new button presses (or.w d4,RAM_PAD_SUS_MASK) in timed modes (0.5S\u20136.0S).
\u2022 What Goes Wrong: Every new tap resets the timer for all previously played notes, preventing older notes from ever decaying and turning fast playing into a muddy cluster.
\u2022 The Rule: Timed modes (1..4) must use independent per-button countdown timers (RAM_PAD_SUS_TMRS at $FFAE10..$FFAE27, 12 words), while 1-CHORD LATCH (Mode 5) uses the shared chord latch (RAM_PAD_SUS_TMR at $FFAE08).

3. Sticky Melody Notes in 1-CHORD LATCH While Holding a Bass Note

\u2022 The Trap: Unconditionally executing or.w d4,RAM_PAD_SUS_MASK whenever d4 != 0 in Mode 5 (1-CHORD LATCH).
\u2022 What Goes Wrong: If the player holds a low bass button (X) and taps/releases upper melody buttons (Y, Z) on top, d4 never hits 0, so every tapped melody button gets permanently glued into RAM_PAD_SUS_MASK alongside the held bass note.
\u2022 The Rule: In .ApsMergeHeld, check d5 & ~d4 (buttons lifted during the current frame while other buttons remain held). If non-zero, sync RAM_PAD_SUS_MASK = d4 so lifted melody keys release immediately while the held bass key stays active.

4. Register Clobbers & Loops Inside UpdateLiveScaleSynth

\u2022 The Trap: Clobbering d6 or d7 inside subroutines called from UpdateLiveScaleSynth (such as ApplyPadSustain) without saving/restoring them, or leaving RAM_PAD_SUS_TMR stuck at $FFFF while looping.
\u2022 What Goes Wrong: Corrupts caller loop state in UpdateLiveScaleSynth and causes .PolyMode -> DrawScreen to flood VDP writes every VBlank frame, starving HandleSettingsInput and ReadPort2AutoMIDI (freezing both the Settings menu and MIDI input).
\u2022 The Rule: Keep sustain subroutines loop-bounded, preserve caller registers (d6/d7 when used by callers), and never leave $FFFF armed when transitioning into a fresh chord press.

5. Blocking ApplyPadSustain When RAM_MENU_OPEN != 0
