PATCHING_AND_68K_ENGINEERING_RULES.md

Sega Genesis / Mega Drive ROM Generator (12_tone_torus) \u2014 Engineering & Patching Manual

Purpose: This document is a mandatory onboarding manual and engineering contract for any AI assistant or developer writing Python patchers (make_vXXX.py) or 68000 assembly for generate_12_tone_torus-v429-cc0.py and beyond. Follow every rule strictly. Do not take shortcuts, do not guess line contents or Work RAM addresses, and do not touch unrelated subsystems.

1. Core Philosophy & Workflow Discipline

1. Incremental, Single-Purpose Sub-Versions (v429a, v429b, ...):
	\u2022 Never dump multiple unrelated features or large rewrites into a single patch script.
	\u2022 Split complex features into small, testable steps (e.g., Step 1: Work RAM equates, boot defaults, and Settings menu UI; Step 2: Core 68000 audio/gameplay logic).
	\u2022 Build, assemble with vasmm68k_mot, run verify_rom.py, and test in BlastEm after every step before moving to the next.
	\u2022 Promote to a clean integer version (v430) only after all sub-versions are verified on emulator/hardware.
2. Strict Isolation ("Do Not Touch What We Are Not Editing"):
	\u2022 Keep new code self-contained inside its own subroutines and data tables.
	\u2022 Never modify MainLoop, StepSoundEngines, ReadJoypad, YMWrite0/YMWrite1, Z80DriverBin, [DUAL]/[POLY]/[HARM]/[TRIPL], or Master/Slave Link routines unless the user explicitly asks to edit those exact systems.
	\u2022 When an active loop (such as PlayScale) needs UI or sound engine access while running, call the existing routines (StepSoundEngines, HandleSettingsInput, StepScaleByOrder, DrawScreen) from inside the active subroutine while saving/restoring loop registers (movem.l d5-d7/a4,-(sp)), rather than re-entering MainLoop or overloading existing state variables.
3. Reversible Feature Flags in Work RAM:
	\u2022 Every new behavioral change MUST be gated behind an explicit 16-bit Work RAM flag (initialized to its new default 1 at boot in EntryPoint), such that poking 0 in BlastEm immediately reverts to the exact prior version's behavior (e.g., RAM_RUN_MENU_KEEP at $FFAD7C, RAM_RUN_JAM_ON at $FFAD7E).
4. Never Reuse Existing State Variables for New Meanings:
	\u2022 Do not overload live synth variables (like RAM_LEAD_PC, RAM_VBL_CNT, or RAM_ACTIVE_MASK) to track UI/loop states. RAM_LEAD_PC changes between $0000..$000B and $FFFF during [DUAL] and MIDI play; overloading it causes stray rts crashes and hung notes. Always allocate a dedicated, verified-free Work RAM word.

2. Python Patcher Rules (make_vXXX.py)

1. Standalone, Deterministic Patch Scripts Only:
	\u2022 Always deliver a complete, self-contained Python script (make_v430a.py) that reads SRC_FILE (utf-8) and writes DST_FILE (utf-8). Never use fragile shell one-liners.
	\u2022 If a script is long, split it cleanly into two cat << 'EOF' blocks (create + append) so response generation never truncates mid-script.
2. Exact rep_once() Anchor Matching (assert count == 1):
	\u2022 Every single search-and-replace operation MUST go through a strict helper:python
def rep_once(text, old, new, label):
    cnt = text.count(old)
    assert cnt == 1, "Anchor mismatch [%s]: expected 1, got %d" % (label, cnt)
    return text.replace(old, new, 1)
Use code with caution.
	\u2022 Never guess indentation, comments, or instruction operands in old anchors. Copy exact verbatim lines from the user's current generate_12_tone_torus-vXXX-cc0.py file.
	\u2022 Include 2\u20134 lines of surrounding context in old so cnt == 1 is guaranteed unique across the entire ROM generator.
3. Mandatory Section Boundary & Parity Assertions:
	\u2022 Every patcher MUST split the source file on the exact section markers:python
BEGIN_MARK = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
END_MARK = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
Use code with caution.
	\u2022 Perform all assembly edits only inside rom_sec.
	\u2022 Before writing DST_FILE, assert byte-for-byte parity on both outer sections:python
out = pre_rom + BEGIN_MARK + rom_sec + END_MARK + post_rom
assert out.split(BEGIN_MARK, 1)[0] == orig_pre, "v413 PDF/Book parity check failed"
assert out.split(END_MARK, 1)[1] == orig_post, "CLI/Main parity check failed"
Use code with caution.
	\u2022 Never modify the PDF/WeasyPrint book generator above BEGIN_MARK or the CLI argument parser below END_MARK unless explicitly requested.

3. vasmm68k_mot Assembler Rules & Traps

1. 16-Bit Branches (.w) Over 8-Bit Short Branches (.s):
	\u2022 vasm enforces strict [-128, +127] byte range limits on .s branches (bra.s, beq.s, bne.s, bmi.s, bpl.s, blt.s, bge.s, blo.s). Adding even a few instructions inside a routine frequently pushes .s targets out of range (error 2029: branch destination out of range).
	\u2022 Rule: Default to .w branches (bra.w, beq.w, bne.w, bmi.w, bpl.w, blt.w, bge.w, blo.w) for anything jumping more than 10\u201315 instructions. Use .s only for tight 2\u20135 instruction micro-loops.
2. Local Label Scoping (.label vs GlobalLabel:):
	\u2022 In vasm Motorola syntax, any non-dotted label (MyHelper:) opens a new local-label scope, breaking all .local label references above and below it within the surrounding function (error 3007: undefined symbol <MainLoop .JukeboxInput>).
	\u2022 Rule: Never insert a global label (Label:) inside an existing routine (MainLoop, HandleSettingsInput, DrawSettingsOverlay, PlayScale, etc.). Place new global subroutines at the end of a logical block (e.g., right before InitYM2612: or SilenceRunStepGate:), and use .dotted labels inside them.
3. Word Alignment (even) After Byte Tables:
	\u2022 Odd-length dc.b string or pattern tables misalign subsequent dc.w / dc.l tables and 68000 instructions, causing an immediate 68000 Address Error crash (IntReturn freeze) when accessed with move.w or move.l.
	\u2022 Rule: Always place "    even" immediately after every dc.b data block.
4. 32-Bit Table Indexing & Unsigned Bounds (>= 32,768):
	\u2022 adda.w wraps signed at ±32 KB. Always use adda.l when indexing ScaleTable, FMPatchBank, PatchNames, or PCMWaveNames.
	\u2022 On 32-bit FM/PCM builds (HAS_FM32_BANK=1, HAS_EXP_32BIT_SSF2=1), patch/wave indices exceed 32,767 ($8000+), which signed tst.w/bpl.w/ble.w treats as negative. Always use unsigned comparisons (bls.w, blo.w, bcc.w, bcs.w) and preserve the [PCM] Slot 6 guard (cmpi.w #2,RAM_MODE).

4. Work RAM Map & Collision Prevention ($FF0000..$FFFFF)

Rule: Never pick a Work RAM address without checking the exact size of every neighboring buffer!

Verified Occupied & Free Work RAM Regions (v429)


Address Range	Size	Owner / Contents	Notes
$FF0000..$FF02FF
	768 B	Core synth, MIDI, Link FIFOs, Atlas, FM32/PCM32 state	Packed; do not insert here
$FF0300..$FF1DFF
	6,912 B	RAM_USR_PATCH_BANK (128 × 54B user FM patches)	Reserved
$FF1E00..$FF1E0F
	16 B	FM Synth Editor state (RAM_USR_COUNT..RAM_FMSYN_STICKY)	Reserved
$FF2000..$FF9FFF
	32,768 B	RAM_USR_WAV_BANK (32 × 1,024B user WAVs; slot 31 = scratch)	Never store state vars inside
$FFA000..$FFA37F
	896 B	RAM_USR_WAV_NAMES (32 × 28B user WAV titles)	Reserved
$FFA400..$FFABFF
	2,048 B	RAM_WAVSYN_UNDO1 ($FFA400) & RAM_WAVSYN_UNDO2 ($FFA800)	Reserved
$FFAC00..$FFAC1F
	32 B	WAV Synth Editor state (RAM_USR_WAV_COUNT..RAM_WAVSYN_LY1)	Reserved
$FFAC20..$FFAD5B
	316 B	Scale Detector state & RAM_DETECT_KEY_CACHE	Reserved
$FFAD5C..$FFAD71
	22 B	Gen 2 Port 1 MIDI Relay (RAM_SLV_P1_BUF is 16B: $FFAD62..$FFAD71)	Ends at $FFAD71!
$FFAD70..$FFAD7F
	16 B	Scale Run config (START $70, PATTERN $72, SPEED $74, OCTAVES $76, LOOP $78, GATE $7A, MENU_KEEP $7C, JAM_ON $7E)	Even-aligned words
$FFAD80..$FFADFF
	128 B	RAM_RUN_BUF (expanded signed semitone offsets for active Scale Run)	Ends at $FFADFF!
$FFAE00..$FFAE01
	2 B	RAM_RUN_CUR_OCT (active Scale Run base octave 0..7)	Even-aligned word
$FFAE02..$FFFDFF
	~20 KB	FREE WORK RAM (Stack grows downward from $00FFFE00)	Allocate all new variables here (even addresses only!)


5. Settings Overlay & String Stride Rules

1. Exact Fixed-Width String Strides (No Off-By-One Characters!):
	\u2022 SingleMenuLabels: 14 bytes per entry ('LABEL NAME  : ').
	\u2022 All Settings Value Tables (ValRunPatternNames, ValRunSpeedNames, ValRunOctNames, ValRunLoopNames, ValRunGateNames, ValRunStartNames, etc.): 13 bytes per entry ('VALUE NAME   ').
	\u2022 PatchNames & PCMWaveNames: 28 bytes per entry (HUD prints 24 chars).
	\u2022 Rule: Count characters explicitly before adding any label or value entry. A 14-char value string in a 13-byte table shifts every subsequent option by +1 character!
2. Menu Page Row Limits:
	\u2022 Plane B overlay spans Rows 0..26 (Row 0 top border, Row 1 tabs, Rows 2..23 up to 22 settings rows, Row 24 RESET ALL, Row 25 EXIT MENU, Row 26 P1/P2 monitor footer).
	\u2022 When adding an ID to MenuPage1IDs, MenuPage2IDs, or MenuPage3IDs, update the row count moveq #N,d4 in GetMenuPageTable (.GmpP1/.GmpP2/.GmpP3) and clear the new variable in .HsiResetAll.
3. Register Preservation Across DrawScreen & HandleSettingsInput:
	\u2022 DrawScreen and DrawBookSprites clobber d0-d7 and a0-a5 (including a4!). Any loop calling DrawScreen or HandleSettingsInput MUST movem.l its live loop registers onto the stack before the call and reload pointer registers (lea RAM_RUN_BUF,a4) afterward.

6. YM2612, PSG & Z80 Hardware Invariants

1. YM2612 Channel Ownership:
	\u2022 Bank 0 Ch 0 ($00/$F0): Primary Lead ([POLY] v0, [LEGA], [HARM] lead, [DUAL]/[TRIPL] [GTR], [ARP], PlayScale).
	\u2022 Bank 0 Ch 1 ($01/$F1): [POLY] v1, [HARM] harmony, [DUAL]/[TRIPL] [PNO], PIANO 88 right partner.
	\u2022 Bank 0 Ch 2 ($02/$F2): [POLY] v2, [DUAL]/[TRIPL] 2nd chord, RingChime.
	\u2022 Bank 1 Ch 3 ($04/$F4): [HARM] sub-bass, [P+ARP] arp, Delay Tap 1.
	\u2022 Bank 1 Ch 4 ($05/$F5): Delay Tap 2, MIDI Voice 5.
	\u2022 Bank 1 Ch 5 ($06/$F6): Ch6 8-bit PCM DAC ($2B = $80 enabled, $00 disabled).
2. Z80 DAC Driver (Z80DriverBin at $0000..$00B8):
	\u2022 Cycle-counted ~37.6 kHz phase accumulator. NEVER modify Z80DriverBin.
	\u2022 DACKickPCM, DACSnarePCM, and PCMWaveBank MUST remain contiguous under $008000 (Bank 0).
	\u2022 Any routine that modifies Z80 SRAM $A00F0C/$A00F0D directly MUST write $FF to $A00F0B so .SbSetBaseAddr invalidates its bank cache when switching back to WAV 00..16.

7. Standard Devuan Build & Verification Pipeline

Run these four commands after generating any patcher (make_vXXX.py):
bash
python3 make_vXXX.py
python3 generate_12_tone_torus-vXXX-cc0.py --no-album --genesis-asm 12_tone_torus_vXXX.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_vXXX.bin 12_tone_torus_vXXX.asm
python3 verify_rom.py 12_tone_torus_vXXX.bin
Use code with caution.
A build is valid only when:
1. make_vXXX.py passes all rep_once (cnt == 1) and orig_pre / orig_post parity assertions.
2. vasmm68k_mot outputs zero errors and zero warnings.
3. verify_rom.py prints PASS (LINEAR or SSF2, valid Z80 hash, and PCMWaveBank alignment).
You can copy and save that straight as PATCHING_AND_68K_ENGINEERING_RULES.md in your project folder so any future session has the complete blueprint from day one!
