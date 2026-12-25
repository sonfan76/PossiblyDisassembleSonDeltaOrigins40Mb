12-Tone Torus & M68K Free the Software Album ROM \u2014 v432 Engineering Handoff


1. Release Summary

\u2022 Active ROM Generator: generate_12_tone_torus-v432-cc0.py (promoted from generate_12_tone_torus-v431a8-cc0.py)
\u2022 Target Binary: 12t432.bin (via vasmm68k_mot -Fbin -o 12t432.bin 12t432.asm)
\u2022 Primary Feature Added (v431a \u2192 v432): Dedicated Controller Pad Sustain (PAD SUSTAIN, Page 2 Setting ID 59) operating independently of MIDI Sustain (RAM_MIDI_SUSTAIN at $FF0194) without renumbering existing Settings IDs 0..58.

2. PAD SUSTAIN Architecture ($FFAE06..$FFAE27)

Located on Settings Page 2 immediately below MIDI SUSTAIN / LATCH CAP / SUS HUD (Setting ID 59).

Modes (RAM_PAD_SUSTAIN at $FFAE06)


Value	Label	Behavior
0
	OFF (Default)	100% bypassed at .DispatchArt (tst.w RAM_PAD_SUSTAIN \u2192 beq.w .SkipPadSus); zero cycle overhead and identical v431 controller behavior.
1
	QUICK (0.5S)	30-frame (60 Hz) per-button independent release tails via ApplyPadSustainTimed.
2
	SHORT (1.5S)	90-frame (60 Hz) per-button independent release tails via ApplyPadSustainTimed.
3
	MEDIUM (3.0S)	180-frame (60 Hz) per-button independent release tails via ApplyPadSustainTimed.
4
	LONG (6.0S)	360-frame (60 Hz) per-button independent release tails via ApplyPadSustainTimed.
5
	1-CHORD LATCH	Latches the active controller chord upon button lift ($FFFF infinite, or 720 frames / 12.0s when RAM_LATCH_CAP == 1).


Work RAM Map ($FFAE06..$FFAE27)

\u2022 RAM_PAD_SUSTAIN ($FFAE06, word): Active mode (0..5, default 0).
\u2022 RAM_PAD_SUS_TMR ($FFAE08, word): Shared countdown timer for Mode 5 (1-CHORD LATCH, $FFFF = infinite).
\u2022 RAM_PAD_SUS_MASK ($FFAE0A, word): Active 12-bit sustained controller button mask.
\u2022 RAM_PAD_SUS_RETRIG ($FFAE0C, word): Hidden retrigger gate (default 1 = 1-frame Key-Off edge pulse d4 & ~old_d4 on re-tapped sustaining keys; 0 = hold without retrigger).
\u2022 RAM_PAD_SUS_OLD ($FFAE0E, word): Previous frame's raw 12-bit button mask d4.
\u2022 RAM_PAD_SUS_TMRS ($FFAE10..$FFAE27, 12 words = 24 bytes): Independent per-button 60 Hz countdown timers for Timed Modes 1..4.

Key Behavioral Details

1. 3-Voice Oldest-Tail Stealing (TrimPadSusToVoices): In Timed Modes 1..4, each of the 12 buttons counts down independently in RAM_PAD_SUS_TMRS so Note 2 never deletes Note 1 while voices are free. When active bits exceed the active articulation's voice cap (3 in [POLY]/[P+ARP], 2 in [DUAL]/[TRIPL], 1 in mono modes), TrimPadSusToVoices expires the unheld bit with the smallest remaining timer (oldest tail) so new presses never lock out higher notes.
2. Non-Sticky Mode 5 (1-CHORD LATCH): While holding a bass note (RAM_PAD_SUS_TMR == 0), .ApsMergeHeld checks d5 & ~d4 (buttons lifted while holding) and syncs RAM_PAD_SUS_MASK = d4 so upper melody notes tapped over a held bass note release cleanly and never stick.
3. Clean State Resets (ClearPadSusTimers): Clears RAM_PAD_SUS_TMR, RAM_PAD_SUS_MASK, RAM_PAD_SUS_OLD, and RAM_PAD_SUS_TMRS at boot, RESET ALL, articulation mode change, slot switch ([GTR]/[PNO]/[PCM]), and when switching PAD SUSTAIN to OFF.

3. Verified Invariants (v413 PDF/Book & v155 Audio)

\u2022 PDF / Book Compendium (v413 Baseline): Everything above # === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (SCALES, THEMES, build_html, build_pod_cover_html, and POD_CALIPER) is 100% character-for-character invariant against v413/v429a.
\u2022 Z80 37.6 kHz DAC Driver (v155 Baseline): Z80DriverBin ($0000..$00B8, including the $00AB JR Z,+9 WriteSil fix) and Bank-0 contiguous audio layout (DACKickPCM, DACSnarePCM, PCMWaveBank strictly < $008000) are completely untouched.
\u2022 MIDI Sustain ($FF0194): Completely isolated from RAM_PAD_SUSTAIN ($FFAE06).

4. Build & Verification Commands

bash
python3 generate_12_tone_torus-v432-cc0.py --no-album --genesis-asm 12t432.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12t432.bin 12t432.asm
python3 verify_rom.py 12t432.bin
Use code with caution.

5. Rules for v433+ Development

1. Incremental Patchers Only: Build new features via standalone patcher scripts (make_v433_1.py, etc.) using rep_once assertions and compiling output with compile(out, DST, "exec").
2. Preserve v413 PDF Parity: Assert out.split(B_MK, 1)[0] == orig_pre and out.split(E_MK, 1)[1] == orig_post in every patcher.
3. Keep Next Free Work RAM Even-Aligned: Next available Work RAM address after RAM_PAD_SUS_TMRS ($FFAE10..$FFAE27) is $FFAE28.
