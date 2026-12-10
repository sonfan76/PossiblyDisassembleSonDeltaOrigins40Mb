#!/usr/bin/env python3
from pathlib import Path

SRC = Path("generate_12_tone_torus-v297-cc0.py")
DST = Path("generate_12_tone_torus-v298-cc0.py")
V271 = Path("generate_12_tone_torus-v271-cc0.py")
F0 = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
F1 = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"

def sub1(text: str, old: str, new: str, tag: str) -> str:
    if text.count(old) != 1:
        raise AssertionError(f"{tag}: expected 1 match, got {text.count(old)}")
    return text.replace(old, new, 1)

def main():
    out = SRC.read_text(encoding="utf-8")

    out = sub1(
        out,
        r'''";  37. Pure [PCM] Wavetable Slot Sync & Octave Lock in MIDI Poly Mode (v297):",''',
        r'''";  38. Pitch-Tracked 5-Voice Piano Stereo Panning (STEREO PAN = PIANO 5-V) (v298):",
";      - WHAT: Adds Mode 3 (PIANO 5-V) to RAM_STEREO_MODE ($FF00F4) at Settings Row 9.",
";      - HOW: WriteVoicePitch pushes integer semitone (d4 >> 4) on stack and tail-calls",
";        ApplyPianoPan0/1, panning <C3 Left ($80), C3..B4 Center ($C0), >=C5 Right ($40).",
";      - WHY: Simulates left-to-right acoustic piano soundboard width across all 5 FM",
";        voices without channel stealing or altering Modes 0..2 (NORMAL/OB-XA/PING-PONG).",
";  37. Pure [PCM] Wavetable Slot Sync & Octave Lock in MIDI Poly Mode (v297):",''',
        "archival_note",
    )

    out = sub1(
        out,
        r'''        ";   2 = PING-PONG  (alternates each note attack between Hard Left $80 and Hard Right $40)",
        "RAM_STEREO_MODE  equ $FF00F4    ; word: Voice stereo spread (0=NORMAL, 1=OB-XA WIDE, 2=PING-PONG)",''',
        r'''        ";   2 = PING-PONG  (alternates each note attack between Hard Left $80 and Hard Right $40)",
        ";   3 = PIANO 5-V  (pitch-tracked L/C/R spread across 5 voices: <C3 L, C3..B4 C, >=C5 R)",
        "RAM_STEREO_MODE  equ $FF00F4    ; word: Voice stereo spread (0=NORM, 1=OB-XA, 2=PING-PONG, 3=PIANO 5-V)",''',
        "ram_stereo_doc",
    )

    out = sub1(
        out,
        r'''        "    move.w  d4,d0",
        "    lsr.w   #4,d0",''',
        r'''        "    move.w  d4,d0",
        "    lsr.w   #4,d0",
        "    move.w  d0,-(sp)            ; Push integer semitone (0..95) onto 68k stack before d0 is divided by 12",''',
        "wvp_save",
    )

    out = sub1(
        out,
        r'''        "    move.b  #$A0,d0",
        "    add.b   d5,d0",
        "    move.b  d3,d1",
        "    jsr     YMWrite0",
        "    rts",
        ".Bank1Pitch:",
        "    subq.w  #3,d5",
        "    move.b  #$A4,d0",
        "    add.b   d5,d0",
        "    jsr     YMWrite1",
        "    move.b  #$A0,d0",
        "    add.b   d5,d0",
        "    move.b  d3,d1",
        "    jsr     YMWrite1",
        "    rts",''',
        r'''        "    move.b  #$A0,d0",
        "    add.b   d5,d0",
        "    move.b  d3,d1",
        "    jsr     YMWrite0",
        "    move.w  (sp)+,d4            ; Pop saved semitone (0..95) into d4 so stack stays balanced",
        "    jmp     ApplyPianoPan0      ; Tail-call Bank 0 stereo panner (updates YM2612 $B4..$B6 if Mode 3)",
        ".Bank1Pitch:",
        "    subq.w  #3,d5",
        "    move.b  #$A4,d0",
        "    add.b   d5,d0",
        "    jsr     YMWrite1",
        "    move.b  #$A0,d0",
        "    add.b   d5,d0",
        "    move.b  d3,d1",
        "    jsr     YMWrite1",
        "    move.w  (sp)+,d4            ; Pop saved semitone (0..95) into d4 so stack stays balanced",
        "    jmp     ApplyPianoPan1      ; Tail-call Bank 1 stereo panner (updates YM2612 $B4..$B5 if Mode 3)",''',
        "wvp_call",
    )
    out = sub1(
        out,
        r'''        "    move.w  RAM_STEREO_MODE,d2  ; 0=NORMAL, 1=OB-XA WIDE (L/R/C), 2=PING-PONG (L<->R)",
        "    beq.w   .NormPan0",
        "    andi.b  #$3F,d1             ; Keep AMS/PMS LFO sensitivity bits, clear L/R bits",
        "    cmpi.w  #2,d2",
        "    beq.w   .PingPongPan",''',
        r'''        "    move.w  RAM_STEREO_MODE,d2  ; 0=NORMAL, 1=OB-XA WIDE, 2=PING-PONG, 3=PIANO 5-V",
        "    beq.w   .NormPan0",
        "    andi.b  #$3F,d1             ; Keep AMS/PMS LFO sensitivity bits, clear L/R bits",
        "    cmpi.w  #3,d2               ; Is STEREO PAN set to Mode 3 (PIANO 5-V)?",
        "    beq.w   .ObCh3              ; Yes: default $B4 to Center ($C0) until WriteVoicePitch pans by pitch",
        "    cmpi.w  #2,d2",
        "    beq.w   .PingPongPan",''',
        "lfp0_init",
    )

    out = sub1(
        out,
        r'''        ".EditStereoMode:",
        "    add.w   d3,RAM_STEREO_MODE",
        "    bpl.w   .EsmMax",
        "    move.w  #2,RAM_STEREO_MODE",
        "    bra.w   .HsiRedraw",
        ".EsmMax:",
        "    cmpi.w  #3,RAM_STEREO_MODE",
        "    blt.w   .HsiRedraw",
        "    clr.w   RAM_STEREO_MODE",
        "    bra.w   .HsiRedraw",''',
        r'''        ".EditStereoMode:                  ; Cycle STEREO PAN across 0=NORM, 1=OB-XA, 2=PING-PONG, 3=PIANO 5-V",
        "    add.w   d3,RAM_STEREO_MODE",
        "    bpl.w   .EsmMax",
        "    move.w  #3,RAM_STEREO_MODE    ; Wrap below 0 -> Mode 3 (PIANO 5-V)",
        "    bra.w   .HsiRedraw",
        ".EsmMax:",
        "    cmpi.w  #4,RAM_STEREO_MODE    ; 4 stereo modes total (0..3), wrap 4 -> 0",
        "    blt.w   .HsiRedraw",
        "    clr.w   RAM_STEREO_MODE",
        "    bra.w   .HsiRedraw",''',
        "edit_stereo",
    )

    out = sub1(
        out,
        r'''        "ValStereoNames: dc.b 'NORMAL       ','OB-XA WIDE   ','PING-PONG    '"''',
        r'''        "ValStereoNames: dc.b 'NORMAL       ','OB-XA WIDE   ','PING-PONG    ','PIANO 5-V    '"''',
        "val_stereo",
    )

    out = sub1(
        out,
        r'''        "ApplyAutoVibB4:",''',
        r'''        "; WHY & HOW PIANO 5-V STEREO PANNING WORKS (v298):",
        "; - Acoustic pianos radiate bass notes from the left side of the soundboard, mid notes",
        ";   from the center, and treble notes from the right across all played voices.",
        "; - ApplyPianoPan0 (Bank 0 Ch0..2) and ApplyPianoPan1 (Bank 1 Ch3..4) run at the end of",
        ";   WriteVoicePitch when RAM_STEREO_MODE == 3, leaving Modes 0..2 untouched (instant rts).",
        "; - CalcPianoPanB4 preserves the active patch AMS/PMS LFO bits (&$3F), sets $80 (<C3),",
        ";   $C0 (C3..B4), or $40 (>=C5), and chains into ApplyAutoVibB4 so AUTO VIBRATO still works.",
        "ApplyPianoPan0:                   ; Bank 0 (Ch1..Ch3) PIANO 5-V stereo panner (d4=semi, d5=0..2)",
        "    cmpi.w  #3,RAM_STEREO_MODE  ; Check if STEREO PAN == PIANO 5-V (Mode 3)",
        "    bne.w   .App0Ret            ; Not Mode 3: return immediately with zero audio changes",
        "    move.w  d5,d2               ; Copy Bank 0 channel index (0..2) into d2 for ApplyAutoVibB4",
        "    jsr     CalcPianoPanB4      ; Build YM2612 $B4 byte in d1 from semitone d4",
        "    move.b  #$B4,d0             ; Base YM2612 stereo/LFO register ($B4=Ch1, $B5=Ch2, $B6=Ch3)",
        "    add.b   d5,d0               ; Offset $B4 by Bank 0 channel index (0..2)",
        "    jmp     YMWrite0            ; Write stereo/LFO register to YM2612 Bank 0 and return",
        ".App0Ret:                         ; Fast exit for Bank 0 when STEREO PAN != PIANO 5-V",
        "    rts                         ; Return cleanly to caller of WriteVoicePitch",
        "ApplyPianoPan1:                   ; Bank 1 (Ch4..Ch5) PIANO 5-V stereo panner (d4=semi, d5=0..1)",
        "    cmpi.w  #3,RAM_STEREO_MODE  ; Check if STEREO PAN == PIANO 5-V (Mode 3)",
        "    bne.w   .AppRet             ; Not Mode 3: return immediately with zero audio changes",
        "    move.w  d5,d2               ; Copy Bank 1 channel index (0..1) into d2",
        "    addq.w  #3,d2               ; Convert to global channel index (3..4) for ApplyAutoVibB4",
        "    jsr     CalcPianoPanB4      ; Build YM2612 $B4 byte in d1 from semitone d4",
        "    move.b  #$B4,d0             ; Base YM2612 stereo/LFO register ($B4=Ch4, $B5=Ch5)",
        "    add.b   d5,d0               ; Offset $B4 by Bank 1 channel index (0..1)",
        "    jmp     YMWrite1            ; Write stereo/LFO register to YM2612 Bank 1 and return",
        ".AppRet:                          ; Fast exit when STEREO PAN is NORMAL, OB-XA WIDE, or PING-PONG",
        "    rts                         ; Return cleanly to caller of WriteVoicePitch",
        "CalcPianoPanB4:                   ; Computes YM2612 $B4 byte in d1: bits 7-6=L/R, bits 5-0=LFO",
        "    move.w  RAM_INST_IDX,d0     ; Load active FM instrument index (0..255)",
        "    mulu.w  #26,d0              ; Multiply by 26 bytes per FMPatchBank entry",
        "    lea     FMPatchBank,a0      ; Point a0 to start of FM instrument bank",
        "    adda.w  d0,a0               ; Advance a0 to active instrument record",
        "    move.b  25(a0),d1           ; Read patch byte 25 (default $B4 Stereo/AMS/PMS byte)",
        "    andi.b  #$3F,d1             ; Mask off top 2 L/R bits ($C0), keeping AMS/PMS LFO bits",
        "    cmpi.w  #36,d4              ; Compare note semitone d4 against C3 (semitone 36)",
        "    bge.w   .CppHi              ; >= C3: check whether note belongs in Center or Right zone",
        "    ori.b   #$80,d1             ; Bass (< C3): set bit 7 ($80) = Hard Left speaker only",
        "    bra.w   ApplyAutoVibB4      ; Merge opt-in AUTO VIBRATO bits before returning",
        ".CppHi:                           ; Note is >= C3 (semitone >= 36)",
        "    cmpi.w  #60,d4              ; Compare note semitone d4 against C5 (semitone 60)",
        "    blt.w   .CppMid             ; C3..B4 (36..59): branch to Center pan",
        "    ori.b   #$40,d1             ; Treble (>= C5): set bit 6 ($40) = Hard Right speaker only",
        "    bra.w   ApplyAutoVibB4      ; Merge opt-in AUTO VIBRATO bits before returning",
        ".CppMid:                          ; Middle register (C3..B4, semitones 36..59)",
        "    ori.b   #$C0,d1             ; Set bits 7 & 6 ($C0) = Both Left + Right speakers (Center)",
        "    bra.w   ApplyAutoVibB4      ; Merge opt-in AUTO VIBRATO bits before returning",
        "ApplyAutoVibB4:",''',
        "piano_pan_sub",
    )

    if V271.is_file():
        ref = V271.read_text(encoding="utf-8")
        assert out[:out.index(F0)] == ref[:ref.index(F0)]
        assert out[out.index(F1):] == ref[ref.index(F1):]

    DST.write_text(out, encoding="utf-8")
    print(f"Wrote {DST}")

if __name__ == "__main__":
    main()
