#!/usr/bin/env python3
"""
make_v437a_1.py
Generates generate_12_tone_torus-v437a1-cc0.py from generate_12_tone_torus-v437-cc0.py.

Step 1 of 2 for v438 (6-Voice MIDI / 12-Voice Dual-Link):
  - Allocates Work RAM $FFAE50..$FFAE56 (next free even = $FFAE58):
      RAM_MIDI_6VOICE_FM_CH6 ($FFAE50), RAM_MIDI_NOTE5 ($FFAE52),
      RAM_MIDI_AGE5 ($FFAE54), RAM_MIDI_SUSTMR5 ($FFAE56).
  - Expands Page 2 ID 23 (MIDI MODE) to 4 modes:
      0 = SYNTH (14), 1 = 5-VOICE POLY, 2 = GM MULTI, 3 = 6-VOICE POLY.
  - Auto-selects 6-VOICE POLY (3) when LINK ROLE enters SLAVE (RX) from SYNTH (14).
  - Adds YM2612 Ch6 ($06/$F6, Bank 1 Ch2, $2B=$00) support across MIDI allocation,
    release, sustain, panic, live pitch bend, auto-vibrato, and 808 drum restore.
  - Preserves 100% v437 parity for Modes 0..2, controller modes, Z80 DAC, and PDF/Book.
"""

import os
import sys

SRC_FILE = "generate_12_tone_torus-v437-cc0.py"
DST_FILE = "generate_12_tone_torus-v437a1-cc0.py"


def rep_once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise RuntimeError(f"[{label}] Expected 1 match, found {n}")
    return text.replace(old, new, 1)


def main():
    if not os.path.isfile(SRC_FILE):
        sys.exit(f"ERROR: Missing {SRC_FILE}")
    with open(SRC_FILE, "r", encoding="utf-8") as fh:
        src = fh.read()

    B_MK = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
    E_MK = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
    pdf_before, cli_after = src.split(B_MK, 1)[0], src.split(E_MK, 1)[1]
    out = src

    # 1. Header note
    out = rep_once(
        out,
        '"; ARCHIVAL ENGINEERING NOTE (v436a5 - 6-VOICE MASTER-SLAVE OVERFLOW & NO-STEAL GUARD)",',
        '"; ARCHIVAL ENGINEERING NOTE (v437a1 - 6-VOICE MIDI POLYPHONY & YM2612 CH6 FM EXPANDER)",\n'
        '";   - Adds Mode 3 (6-VOICE POLY) to Page 2 ID 23 (MIDI MODE) & SLAVE (RX) auto-default.",\n'
        '";   - Allocates $FFAE50..$FFAE56 (RAM_MIDI_6VOICE_FM_CH6, NOTE5, AGE5, SUSTMR5).",\n'
        '"; ARCHIVAL ENGINEERING NOTE (v436a5 - 6-VOICE MASTER-SLAVE OVERFLOW & NO-STEAL GUARD)",',
        "1_hdr",
    )

    # 2. Work RAM ($FFAE50..$FFAE56)
    out = rep_once(
        out,
        '"RAM_PV6_AGE5         equ $FFAE4E ; POLY6: 1W ($FFAE4E) monotonic age counter for Ch6 slot 5 ; [POLY6-v436a]",',
        '"RAM_PV6_AGE5         equ $FFAE4E ; POLY6: 1W ($FFAE4E) monotonic age counter for Ch6 slot 5 ; [POLY6-v436a]",\n'
        '"RAM_MIDI_6VOICE_FM_CH6 equ $FFAE50 ; MIDI6: 1W ($FFAE50) 1=6-voice MIDI Ch6 FM active, 0=off ; [MIDI6-v437a1]",\n'
        '"RAM_MIDI_NOTE5       equ $FFAE52 ; MIDI6: 1W ($FFAE52) MIDI note for Ch6 slot 5 ($FFFF=free) ; [MIDI6-v437a1]",\n'
        '"RAM_MIDI_AGE5        equ $FFAE54 ; MIDI6: 1W ($FFAE54) monotonic age counter for Ch6 slot 5 ; [MIDI6-v437a1]",\n'
        '"RAM_MIDI_SUSTMR5     equ $FFAE56 ; MIDI6: 1W ($FFAE56) sustain timer for Ch6 slot 5 ; [MIDI6-v437a1]",',
        "2_ram",
    )

    # 3. Boot init
    out = rep_once(
        out,
        '"    clr.w   RAM_PV6_AGE5        ; POLY6: slot 5 (Ch6 FM) age = 0 at boot               ; [POLY6-v436a]",',
        '"    clr.w   RAM_PV6_AGE5        ; POLY6: slot 5 (Ch6 FM) age = 0 at boot               ; [POLY6-v436a]",\n'
        '"    clr.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: default 0 at boot ; [MIDI6-v437a1]",\n'
        '"    move.w  #$FFFF,RAM_MIDI_NOTE5 ; MIDI6: slot 5 free at boot ; [MIDI6-v437a1]",\n'
        '"    clr.w   RAM_MIDI_AGE5       ; MIDI6: slot 5 age = 0 at boot ; [MIDI6-v437a1]",\n'
        '"    clr.w   RAM_MIDI_SUSTMR5    ; MIDI6: slot 5 sustain timer = 0 at boot ; [MIDI6-v437a1]",',
        "3_boot",
    )

        # 4. Page 2 MIDI MODE (0..3), SLAVE auto-default, RESET ALL, and label
    out = rep_once(
        out,
        '        ".EditMidiMode:                      ; Cycle 0=SYNTH 14, 1=5-V POLY, 2=GM MULTI ; [GM-v322]",\n'
        '        "    add.w   d3,RAM_MIDI_MODE    ; Step MIDI MODE by -1 or +1 ; [GM-v322]",\n'
        '        "    bpl.w   .EmmMax             ; >= 0 -> check upper bound ; [GM-v322]",\n'
        '        "    move.w  #2,RAM_MIDI_MODE    ; Wrap below 0 -> 2 (GM MULTI) ; [GM-v322]",\n'
        '        "    bra.w   .EmmSync            ; Check if GM MULTI was selected ; [GM-v322]",\n'
        '        ".EmmMax:                        ; Upper bound check for MIDI MODE ; [GM-v322]",\n'
        '        "    cmpi.w  #3,RAM_MIDI_MODE    ; 3 modes total (0..2) ; [GM-v322]",\n'
        '        "    blt.w   .EmmSync            ; Valid 0..2 ; [GM-v322]",\n'
        '        "    clr.w   RAM_MIDI_MODE       ; Wrap above 2 -> 0 (SYNTH 14) ; [GM-v322]",\n'
        '        ".EmmSync:                       ; Sync 16-ch table when entering GM MULTI ; [GM-v322]",\n'
        '        "    cmpi.w  #2,RAM_MIDI_MODE    ; Entered GM MULTI (2)? ; [GM-v322]",',
        '        ".EditMidiMode:                      ; Cycle 0=SYNTH 14, 1=5-V, 2=GM MULTI, 3=6-V POLY ; [MIDI6-v437a1]",\n'
        '        "    move.w  d3,-(sp)            ; MIDI6: preserve step delta (-1/+1) ; [MIDI6-v437a1]",\n'
        '        "    jsr     MidiAllNotesOff     ; MIDI6: silence held MIDI voices on mode switch ; [MIDI6-v437a1]",\n'
        '        "    move.w  (sp)+,d3            ; MIDI6: restore step delta ; [MIDI6-v437a1]",\n'
        '        "    add.w   d3,RAM_MIDI_MODE    ; Step MIDI MODE by -1 or +1 ; [GM-v322]",\n'
        '        "    bpl.w   .EmmMax             ; >= 0 -> check upper bound ; [GM-v322]",\n'
        '        "    move.w  #3,RAM_MIDI_MODE    ; Wrap below 0 -> 3 (6-VOICE POLY) ; [MIDI6-v437a1]",\n'
        '        "    bra.w   .EmmSync            ; Sync Ch6 flag & GM table ; [MIDI6-v437a1]",\n'
        '        ".EmmMax:                        ; Upper bound check for MIDI MODE ; [GM-v322]",\n'
        '        "    cmpi.w  #4,RAM_MIDI_MODE    ; 4 modes total (0..3) ; [MIDI6-v437a1]",\n'
        '        "    blt.w   .EmmSync            ; Valid 0..3 ; [MIDI6-v437a1]",\n'
        '        "    clr.w   RAM_MIDI_MODE       ; Wrap above 3 -> 0 (SYNTH 14) ; [GM-v322]",\n'
        '        ".EmmSync:                       ; Sync Ch6 flag & 16-ch GM table ; [MIDI6-v437a1]",\n'
        '        "    clr.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: default 0 for Modes 0..2 ; [MIDI6-v437a1]",\n'
        '        "    cmpi.w  #3,RAM_MIDI_MODE    ; Entered 6-VOICE POLY (3)? ; [MIDI6-v437a1]",\n'
        '        "    bne.s   .EmmChkGm           ; No -> check GM MULTI (2) ; [MIDI6-v437a1]",\n'
        '        "    move.w  #1,RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: enable 6-voice FM Ch6 ; [MIDI6-v437a1]",\n'
        '        "    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [MIDI6-v437a1]",\n'
        '        ".EmmChkGm:                      ; Check GM MULTI (2) ; [MIDI6-v437a1]",\n'
        '        "    cmpi.w  #2,RAM_MIDI_MODE    ; Entered GM MULTI (2)? ; [GM-v322]",',
        "4a_edit_mm",
    )

    out = rep_once(
        out,
        '        "    tst.w   RAM_MIDI_MODE       ; If Slave was in SYNTH (14), switch to 5-V POLY ; [LINK-v328]",\n'
        '        "    bne.w   .HsiFullRedraw      ; Already 5-V POLY or GM MULTI -> keep ; [LINK-v328]",\n'
        '        "    move.w  #1,RAM_MIDI_MODE    ; Auto-set Slave to 5-VOICE POLY expander ; [LINK-v328]",',
        '        "    tst.w   RAM_MIDI_MODE       ; If Slave was in SYNTH (14), switch to 6-V POLY ; [MIDI6-v437a1]",\n'
        '        "    bne.w   .HsiFullRedraw      ; Already 5-V / 6-V POLY or GM MULTI -> keep ; [MIDI6-v437a1]",\n'
        '        "    move.w  #3,RAM_MIDI_MODE    ; Auto-set Slave to 6-VOICE POLY expander ; [MIDI6-v437a1]",\n'
        '        "    move.w  #1,RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: enable 6-voice FM Ch6 on Slave ; [MIDI6-v437a1]",',
        "4b_slave_auto",
    )

    out = rep_once(
        out,
        '        "    clr.w   RAM_MIDI_MODE       ; ADDED FOR MIDI (v292)",',
        '        "    clr.w   RAM_MIDI_MODE       ; ADDED FOR MIDI (v292)",\n'
        '        "    clr.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: reset Ch6 FM flag to 0 on RESET ALL ; [MIDI6-v437a1]",\n'
        '        "    move.w  #$FFFF,RAM_MIDI_NOTE5 ; MIDI6: slot 5 free on RESET ALL ; [MIDI6-v437a1]",\n'
        '        "    clr.w   RAM_MIDI_AGE5       ; MIDI6: slot 5 age = 0 on RESET ALL ; [MIDI6-v437a1]",\n'
        '        "    clr.w   RAM_MIDI_SUSTMR5    ; MIDI6: slot 5 sustain timer = 0 on RESET ALL ; [MIDI6-v437a1]",',
        "4c_reset",
    )

    out = rep_once(
        out,
        '        ".ValMidiModeRow:                    ; Render ID 23 value (0..2) ; [GM-v322]",\n'
        '        "    move.w  RAM_MIDI_MODE,d0    ; Load MIDI MODE (0..2) ; [GM-v322]",\n'
        '        "    cmpi.w  #3,d0               ; Guard range 0..2 ; [GM-v322]",',
        '        ".ValMidiModeRow:                    ; Render ID 23 value (0..3) ; [MIDI6-v437a1]",\n'
        '        "    move.w  RAM_MIDI_MODE,d0    ; Load MIDI MODE (0..3) ; [MIDI6-v437a1]",\n'
        '        "    cmpi.w  #4,d0               ; Guard range 0..3 ; [MIDI6-v437a1]",',
        "4d_val_mm",
    )

    out = rep_once(
        out,
        '        "ValMidiModeNames:dc.b \'SYNTH (14)   \',\'5-VOICE POLY \',\'GM MULTI     \' ; [GM-v322]",',
        '        "ValMidiModeNames:dc.b \'SYNTH (14)   \',\'5-VOICE POLY \',\'GM MULTI     \',\'6-VOICE POLY \' ; [MIDI6-v437a1]",',
        "4e_lbl_mm",
    )

    # 5. Live Pitch Bend, Auto-Vibrato ($B6), and 808 Drum $2B=$00 restore
    out = rep_once(
        out,
        '        "    cmpi.w  #5,d5               ; Checked all 5 voices?",\n'
        '        "    blt.w   .RlbLp              ; Loop until d5 == 5",\n'
        '        "    jsr     UpdateLivePSGLayer    ; Re-sync PSG pitch to live pitch bend",',
        '        "    cmpi.w  #5,d5               ; Checked all 5 voices?",\n'
        '        "    blt.w   .RlbLp              ; Loop until d5 == 5",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: 6-voice MIDI Ch6 active? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .RlbPost6           ; MIDI6: 0 -> skip Ch6 bend ; [MIDI6-v437a1]",\n'
        '        "    move.w  RAM_MIDI_NOTE5,d4   ; MIDI6: load Ch6 MIDI note ; [MIDI6-v437a1]",\n'
        '        "    bmi.s   .RlbPost6           ; MIDI6: free -> skip ; [MIDI6-v437a1]",\n'
        '        "    subi.w  #12,d4              ; MIDI6: MIDI note -> semitone ; [MIDI6-v437a1]",\n'
        '        "    bpl.s   .Rlb6OK             ; MIDI6: >= 0 ; [MIDI6-v437a1]",\n'
        '        "    clr.w   d4                  ; MIDI6: floor 0 ; [MIDI6-v437a1]",\n'
        '        ".Rlb6OK:                        ; MIDI6: write Ch6 F-Num & Block ; [MIDI6-v437a1]",\n'
        '        "    lsl.w   #4,d4               ; MIDI6: pitch << 4 ; [MIDI6-v437a1]",\n'
        '        "    moveq   #5,d5               ; MIDI6: slot 5 = YM2612 Ch6 ; [MIDI6-v437a1]",\n'
        '        "    clr.w   d7                  ; MIDI6: zero detune ; [MIDI6-v437a1]",\n'
        '        "    jsr     WriteVoicePitch     ; MIDI6: update Ch6 pitch ; [MIDI6-v437a1]",\n'
        '        ".RlbPost6:                      ; Continue PSG/PCM sync ; [MIDI6-v437a1]",\n'
        '        "    jsr     UpdateLivePSGLayer    ; Re-sync PSG pitch to live pitch bend",',
        "5a_bend",
    )

    out = rep_once(
        out,
        '        "    move.b  #$B5,d0             ; YM2612 Bank 1 Ch4 Stereo/LFO register ($B5)",\n'
        '        "    jmp     YMWrite1            ; Write updated vibrato sensitivity to Ch4 and return",',
        '        "    move.b  #$B5,d0             ; YM2612 Bank 1 Ch4 Stereo/LFO register ($B5)",\n'
        '        "    jsr     YMWrite1            ; Write updated vibrato sensitivity to Ch4",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: 6-voice MIDI Ch6 active? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .RmavDone           ; MIDI6: 0 -> leave Bank 1 $B6 untouched ; [MIDI6-v437a1]",\n'
        '        "    move.b  d3,d1               ; MIDI6: copy $B4 byte for Bank 1 Ch6 ; [MIDI6-v437a1]",\n'
        '        "    moveq   #5,d2               ; MIDI6: channel index d2 = 5 (Ch6) ; [MIDI6-v437a1]",\n'
        '        "    jsr     ApplyAutoVibB4      ; MIDI6: merge RAM_AUTO_VIB ; [MIDI6-v437a1]",\n'
        '        "    move.b  #$B6,d0             ; MIDI6: Bank 1 Ch6 $B6 ; [MIDI6-v437a1]",\n'
        '        "    jmp     YMWrite1            ; MIDI6: write vibrato to Ch6 ; [MIDI6-v437a1]",\n'
        '        ".RmavDone:                      ; Return ; [MIDI6-v437a1]",\n'
        '        "    rts                         ; Return ; [MIDI6-v437a1]",',
        "5b_avib",
    )

    out = rep_once(
        out,
        '        "    tst.w   RAM_POLY_VOICES_6VOICE_FM_CH6 ; POLY6: 6-voice FM Ch6 active? ; [POLY6-v436a]",\n'
        '        "    beq.s   .JamNoTail          ; POLY6: no -> leave $2B=$80 DAC ready  ; [POLY6-v436a]",',
        '        "    move.w  RAM_POLY_VOICES_6VOICE_FM_CH6,d0 ; Check controller 6-voice FM Ch6 ; [MIDI6-v437a1]",\n'
        '        "    or.w    RAM_MIDI_6VOICE_FM_CH6,d0 ; MIDI6: also restore $2B=$00 if MIDI 6-voice active ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .JamNoTail          ; Neither active -> leave $2B=$80 DAC ready ; [MIDI6-v437a1]",',
        "6_jam",
    )

    # 6. Core 6-Slot MIDI Allocator & .MPolySoundSlot Ch6 FM
    out = rep_once(
        out,
        '        "    cmpi.w  #5,d5                                                ; [MIDI-v290]",\n'
        '        "    blt.w   .MFindSame                                           ; [MIDI-v290]",\n'
        '        "    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]",\n'
        '        "    moveq   #0,d5                                                ; [MIDI-v290]",\n'
        '        ".MFindFree:                                                      ; [MIDI-v290]",\n'
        '        "    tst.w   (a2)+                                                ; [MIDI-v290]",\n'
        '        "    bmi.w   .MGotVoice                                           ; [MIDI-v290]",\n'
        '        "    addq.w  #1,d5                                                ; [MIDI-v290]",\n'
        '        "    cmpi.w  #5,d5                                                ; [MIDI-v290]",\n'
        '        "    blt.w   .MFindFree                                           ; [MIDI-v290]",\n'
        '        "    cmpi.w  #2,RAM_LINK_SRC     ; Is LINK SOURCE == PAD ONLY (2)? ; [TAP-v334]",',
        '        "    cmpi.w  #5,d5                                                ; [MIDI-v290]",\n'
        '        "    blt.w   .MFindSame                                           ; [MIDI-v290]",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: check slot 5 ($FFAE52)? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .MFindFreeInit      ; MIDI6: 0 -> 5-voice search ; [MIDI6-v437a1]",\n'
        '        "    cmp.w   RAM_MIDI_NOTE5,d1   ; MIDI6: re-triggering Ch6 slot 5? ; [MIDI6-v437a1]",\n'
        '        "    beq.w   .MGotVoice          ; MIDI6: yes -> reuse slot 5! ; [MIDI6-v437a1]",\n'
        '        ".MFindFreeInit:                  ; Search free slots ; [MIDI6-v437a1]",\n'
        '        "    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]",\n'
        '        "    moveq   #0,d5                                                ; [MIDI-v290]",\n'
        '        ".MFindFree:                                                      ; [MIDI-v290]",\n'
        '        "    tst.w   (a2)+                                                ; [MIDI-v290]",\n'
        '        "    bmi.w   .MGotVoice                                           ; [MIDI-v290]",\n'
        '        "    addq.w  #1,d5                                                ; [MIDI-v290]",\n'
        '        "    cmpi.w  #5,d5                                                ; [MIDI-v290]",\n'
        '        "    blt.w   .MFindFree                                           ; [MIDI-v290]",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: check free Ch6 slot 5? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .MFullChkLink       ; MIDI6: 0 -> all 5 full ; [MIDI6-v437a1]",\n'
        '        "    tst.w   RAM_MIDI_NOTE5      ; MIDI6: is Ch6 slot 5 free ($FFFF)? ; [MIDI6-v437a1]",\n'
        '        "    bmi.w   .MGotVoice          ; MIDI6: yes -> assign slot 5! ; [MIDI6-v437a1]",\n'
        '        ".MFullChkLink:                   ; All local slots full ; [MIDI6-v437a1]",\n'
        '        "    cmpi.w  #2,RAM_LINK_SRC     ; Is LINK SOURCE == PAD ONLY (2)? ; [TAP-v334]",',
        "7a_find_slot",
    )

    out = rep_once(
        out,
        '        "    cmpi.w  #5,d2                                                ; [MIDI-v290]",\n'
        '        "    blt.w   .MStealLp                                            ; [MIDI-v290]",\n'
        '        ".MGotVoice:                                                      ; [MIDI-v290]",',
        '        "    cmpi.w  #5,d2                                                ; [MIDI-v290]",\n'
        '        "    blt.w   .MStealLp                                            ; [MIDI-v290]",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: check slot 5 age ($FFAE54)? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .MGotVoice          ; MIDI6: 0 -> keep 5-voice victim ; [MIDI6-v437a1]",\n'
        '        "    cmp.w   RAM_MIDI_AGE5,d3    ; MIDI6: is age older (< d3)? ; [MIDI6-v437a1]",\n'
        '        "    bls.s   .MGotVoice          ; MIDI6: no -> keep d5 ; [MIDI6-v437a1]",\n'
        '        "    moveq   #5,d5               ; MIDI6: steal Ch6 slot 5! ; [MIDI6-v437a1]",\n'
        '        ".MGotVoice:                                                      ; [MIDI-v290]",',
        "7b_steal5",
    )
    out = rep_once(
        out,
        '        "    lea     RAM_MIDI_SUSTMR,a2  ; Clear any pending sustain countdown on slot d5 ; [MIDI-v312]",\n'
        '        "    move.w  d5,d0",\n'
        '        "    add.w   d0,d0",\n'
        '        "    clr.w   (a2,d0.w)",\n'
        '        "    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]",\n'
        '        "    move.w  d5,d0                                                ; [MIDI-v290]",\n'
        '        "    add.w   d0,d0                                                ; [MIDI-v290]",\n'
        '        "    move.w  d1,(a2,d0.w)                                         ; [MIDI-v290]",\n'
        '        "    addq.w  #1,RAM_MIDI_TICK                                     ; [MIDI-v290]",\n'
        '        "    lea     RAM_MIDI_AGES,a2                                     ; [MIDI-v290]",\n'
        '        "    move.w  RAM_MIDI_TICK,(a2,d0.w)                              ; [MIDI-v290]",',
        '        "    addq.w  #1,RAM_MIDI_TICK                                     ; [MIDI-v290]",\n'
        '        "    cmpi.w  #5,d5               ; MIDI6: storing into Ch6 slot 5? ; [MIDI6-v437a1]",\n'
        '        "    bne.s   .MgvStore04         ; MIDI6: slots 0..4 -> standard arrays ; [MIDI6-v437a1]",\n'
        '        "    clr.w   RAM_MIDI_SUSTMR5    ; MIDI6: clear slot 5 sustain timer ; [MIDI6-v437a1]",\n'
        '        "    move.w  d1,RAM_MIDI_NOTE5   ; MIDI6: store note in $FFAE52 ; [MIDI6-v437a1]",\n'
        '        "    move.w  RAM_MIDI_TICK,RAM_MIDI_AGE5 ; MIDI6: timestamp $FFAE54 ; [MIDI6-v437a1]",\n'
        '        "    bra.s   .MgvStored          ; MIDI6: continue ; [MIDI6-v437a1]",\n'
        '        ".MgvStore04:                    ; Slots 0..4 storage ; [MIDI6-v437a1]",\n'
        '        "    lea     RAM_MIDI_SUSTMR,a2  ; Clear any pending sustain countdown on slot d5 ; [MIDI-v312]",\n'
        '        "    move.w  d5,d0",\n'
        '        "    add.w   d0,d0",\n'
        '        "    clr.w   (a2,d0.w)",\n'
        '        "    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]",\n'
        '        "    move.w  d5,d0                                                ; [MIDI-v290]",\n'
        '        "    add.w   d0,d0                                                ; [MIDI-v290]",\n'
        '        "    move.w  d1,(a2,d0.w)                                         ; [MIDI-v290]",\n'
        '        "    lea     RAM_MIDI_AGES,a2                                     ; [MIDI-v290]",\n'
        '        "    move.w  RAM_MIDI_TICK,(a2,d0.w)                              ; [MIDI-v290]",\n'
        '        ".MgvStored:                     ; Slot stored ; [MIDI6-v437a1]",',
        "7c_store5",
    )

    out = rep_once(
        out,
        '        "    move.w  d5,d0               ; Compute word offset (slot * 2) ; [GM-v322]",\n'
        '        "    add.w   d0,d0               ; Double d0 for word indexing ; [GM-v322]",\n'
        '        "    lea     RAM_SLIDE_CUR,a2    ; Point a2 to current slide array ; [GM-v322]",',
        '        "    cmpi.w  #5,d5               ; MIDI6: slot 5 has no RAM_SLIDE_CUR entry ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .MSkipSlide5        ; MIDI6: skip RAM_SLIDE_CUR/TGT ; [MIDI6-v437a1]",\n'
        '        "    move.w  d5,d0               ; Compute word offset (slot * 2) ; [GM-v322]",\n'
        '        "    add.w   d0,d0               ; Double d0 for word indexing ; [GM-v322]",\n'
        '        "    lea     RAM_SLIDE_CUR,a2    ; Point a2 to current slide array ; [GM-v322]",',
        "7d_slide_guard",
    )

    out = rep_once(
        out,
        '        "    move.w  (sp)+,d6            ; Pop Note-On velocity into d6 ; [GM-v322]",',
        '        ".MSkipSlide5:                   ; Continue Note-On setup ; [MIDI6-v437a1]",\n'
        '        "    move.w  (sp)+,d6            ; Pop Note-On velocity into d6 ; [GM-v322]",',
        "7e_slide_lbl",
    )

    out = rep_once(
        out,
        '        ".MLoadB1:                       ; Bank 1 patch loader ; [GM-v322]",\n'
        '        "    move.w  d5,d1               ; Copy slot 3..4 into d1 ; [GM-v322]",\n'
        '        "    subq.w  #3,d1               ; Map slot 3..4 -> Bank 1 ch 0..1 ; [GM-v322]",\n'
        '        "    jsr     LoadFMPatch1        ; Load FM patch onto Bank 1 ; [GM-v322]",',
        '        ".MLoadB1:                       ; Bank 1 patch loader (Ch4, Ch5, or Ch6) ; [MIDI6-v437a1]",\n'
        '        "    cmpi.w  #5,d5               ; MIDI6: slot 5 = YM2612 Ch6 FM? ; [MIDI6-v437a1]",\n'
        '        "    bne.s   .MLoadB1Go          ; MIDI6: slots 3..4 -> Bank 1 Ch0/Ch1 ; [MIDI6-v437a1]",\n'
        '        "    tst.w   RAM_DAC_REM         ; MIDI6: Z80 DAC streaming 808 drum? ; [MIDI6-v437a1]",\n'
        '        "    bne.w   .MSkipCh6Note       ; MIDI6: yes -> yield Ch6 to 808 drum! ; [MIDI6-v437a1]",\n'
        '        "    tst.w   RAM_PCM_ACTIVE      ; MIDI6: [PCM] hold active? ; [MIDI6-v437a1]",\n'
        '        "    bne.w   .MSkipCh6Note       ; MIDI6: yes -> yield Ch6 to [PCM]! ; [MIDI6-v437a1]",\n'
        '        "    cmpi.w  #2,RAM_MODE         ; MIDI6: [PCM] slot selected? ; [MIDI6-v437a1]",\n'
        '        "    beq.w   .MSkipCh6Note       ; MIDI6: yes -> yield Ch6 to [PCM]! ; [MIDI6-v437a1]",\n'
        '        "    move.b  #$2B,d0             ; MIDI6: YM2612 $2B DAC enable reg ; [MIDI6-v437a1]",\n'
        '        "    clr.b   d1                  ; MIDI6: $00 = enable FM Ch6 ; [MIDI6-v437a1]",\n'
        '        "    jsr     YMWrite0            ; MIDI6: switch Ch6 to FM mode ; [MIDI6-v437a1]",\n'
        '        "    move.w  (sp),d0             ; MIDI6: reload resolved patch index ; [MIDI6-v437a1]",\n'
        '        "    moveq   #2,d1               ; MIDI6: Bank 1 Ch2 (YM2612 Ch6) ; [MIDI6-v437a1]",\n'
        '        "    jsr     LoadFMPatch1        ; MIDI6: load FM patch onto Ch6 ; [MIDI6-v437a1]",\n'
        '        "    bra.s   .MPostPatch         ; MIDI6: write Ch6 pitch & Key-On $F6 ; [MIDI6-v437a1]",\n'
        '        ".MLoadB1Go:                     ; Bank 1 Ch4/Ch5 patch load ; [MIDI6-v437a1]",\n'
        '        "    move.w  d5,d1               ; Copy slot 3..4 into d1 ; [GM-v322]",\n'
        '        "    subq.w  #3,d1               ; Map slot 3..4 -> Bank 1 ch 0..1 ; [GM-v322]",\n'
        '        "    jsr     LoadFMPatch1        ; Load FM patch onto Bank 1 ; [GM-v322]",',
        "7f_load_ch6",
    )

    out = rep_once(
        out,
        '        "    jsr     MidiKeyOnCh         ; Key-On YM2612 channel d5 ; [GM-v322]",\n'
        '        "    movem.w (sp)+,d4-d6         ; Restore pitch, slot, velocity ; [GM-v322]",\n'
        '        "    rts                         ; Return from .MPolySoundSlot ; [GM-v322]",',
        '        "    jsr     MidiKeyOnCh         ; Key-On YM2612 channel d5 ; [GM-v322]",\n'
        '        "    movem.w (sp)+,d4-d6         ; Restore pitch, slot, velocity ; [GM-v322]",\n'
        '        "    rts                         ; Return from .MPolySoundSlot ; [GM-v322]",\n'
        '        ".MSkipCh6Note:                  ; MIDI6: exit cleanly if Ch6 yielded to DAC ; [MIDI6-v437a1]",\n'
        '        "    addq.l  #2,sp               ; MIDI6: pop saved patch index ; [MIDI6-v437a1]",\n'
        '        "    movem.w (sp)+,d4-d6         ; MIDI6: restore pitch, slot, velocity ; [MIDI6-v437a1]",\n'
        '        "    rts                         ; MIDI6: return from .MPolySoundSlot ; [MIDI6-v437a1]",',
        "7g_skip_ch6",
    )

    # 7. Note-Off, Sustain Flush, Timed Sustain Tick, Torus Rebuild & Panic
    out = rep_once(
        out,
        '        "    cmpi.w  #5,d5               ; Checked all 5 voice slots?",\n'
        '        "    blt.w   .MOffLp             ; Loop until d5 == 5",\n'
        '        "    tst.w   RAM_MIDI_SUSTAIN    ; If Sustain is holding notes, keep Torus & voices latched",',
        '        "    cmpi.w  #5,d5               ; Checked all 5 voice slots?",\n'
        '        "    blt.w   .MOffLp             ; Loop until d5 == 5",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: check Ch6 slot 5 on Note-Off? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .MOffChkSusHold     ; MIDI6: 0 -> skip slot 5 ; [MIDI6-v437a1]",\n'
        '        "    cmp.w   RAM_MIDI_NOTE5,d1   ; MIDI6: does Ch6 slot 5 hold released note d1? ; [MIDI6-v437a1]",\n'
        '        "    bne.s   .MOffChkSusHold     ; MIDI6: no -> skip ; [MIDI6-v437a1]",\n'
        '        "    bclr    #5,RAM_MIDI_HELD+1  ; MIDI6: clear bit 5 (key lifted) ; [MIDI6-v437a1]",\n'
        '        "    move.w  RAM_MIDI_SUSTAIN,d0 ; MIDI6: load sustain mode (0..6) ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .MOffDoRel5         ; MIDI6: 0 = OFF -> release Ch6 slot 5 now ; [MIDI6-v437a1]",\n'
        '        "    cmpi.w  #2,d0               ; MIDI6: Mode 1 (HOLD) -> keep indefinitely ; [MIDI6-v437a1]",\n'
        '        "    blt.s   .MOffChkSusHold     ; MIDI6: keep slot 5 sounding ; [MIDI6-v437a1]",\n'
        '        "    cmpi.w  #6,d0               ; MIDI6: Mode 6 (1-CHORD LATCH)? ; [MIDI6-v437a1]",\n'
        '        "    blt.s   .MOffTimed5         ; MIDI6: Modes 2..5 -> arm timer ; [MIDI6-v437a1]",\n'
        '        "    tst.w   RAM_LATCH_CAP       ; MIDI6: Mode 6 -> check 12s auto-fade cap ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .MOffChkSusHold     ; MIDI6: infinite latch -> keep ; [MIDI6-v437a1]",\n'
        '        ".MOffTimed5:                    ; MIDI6: arm RAM_MIDI_SUSTMR5 ($FFAE56) ; [MIDI6-v437a1]",\n'
        '        "    subq.w  #2,d0               ; MIDI6: map mode 2..6 -> index 0..4 ; [MIDI6-v437a1]",\n'
        '        "    add.w   d0,d0               ; MIDI6: word offset ; [MIDI6-v437a1]",\n'
        '        "    lea     MidiSusFramesTbl,a3 ; MIDI6: duration table ; [MIDI6-v437a1]",\n'
        '        "    move.w  (a3,d0.w),RAM_MIDI_SUSTMR5 ; MIDI6: arm slot 5 countdown ; [MIDI6-v437a1]",\n'
        '        "    bra.s   .MOffChkSusHold     ; MIDI6: leave sounding ; [MIDI6-v437a1]",\n'
        '        ".MOffDoRel5:                    ; MIDI6: release Ch6 slot 5 immediately ; [MIDI6-v437a1]",\n'
        '        "    move.w  #$FFFF,RAM_MIDI_NOTE5 ; MIDI6: mark Ch6 slot 5 free ($FFFF) ; [MIDI6-v437a1]",\n'
        '        "    moveq   #5,d5               ; MIDI6: slot 5 = YM2612 Ch6 ; [MIDI6-v437a1]",\n'
        '        "    jsr     MidiKeyOffCh        ; MIDI6: Key-Off $06 ; [MIDI6-v437a1]",\n'
        '        ".MOffChkSusHold:                ; Sustain hold check ; [MIDI6-v437a1]",\n'
        '        "    tst.w   RAM_MIDI_SUSTAIN    ; If Sustain is holding notes, keep Torus & voices latched",',
        "8a_note_off",
    )

    out = rep_once(
        out,
        '        "    cmpi.w  #5,d5               ; Checked all 5 slots?",\n'
        '        "    blt.w   .FmsLp              ; Loop until d5 == 5",\n'
        '        "    bra.w   MOffPostFlush       ; Update Torus, fall back mono/PCM if empty, and redraw",',
        '        "    cmpi.w  #5,d5               ; Checked all 5 slots?",\n'
        '        "    blt.w   .FmsLp              ; Loop until d5 == 5",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: check Ch6 slot 5 on sustain flush? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .FmsDone6           ; MIDI6: 0 -> skip slot 5 ; [MIDI6-v437a1]",\n'
        '        "    tst.w   RAM_MIDI_NOTE5      ; MIDI6: is Ch6 slot 5 active (>= 0)? ; [MIDI6-v437a1]",\n'
        '        "    bmi.s   .FmsDone6           ; MIDI6: free -> skip ; [MIDI6-v437a1]",\n'
        '        "    btst    #5,d4               ; MIDI6: finger still holding slot 5? ; [MIDI6-v437a1]",\n'
        '        "    bne.s   .FmsDone6           ; MIDI6: yes -> keep sounding ; [MIDI6-v437a1]",\n'
        '        "    move.w  #$FFFF,RAM_MIDI_NOTE5 ; MIDI6: free Ch6 slot 5 ; [MIDI6-v437a1]",\n'
        '        "    clr.w   RAM_MIDI_SUSTMR5    ; MIDI6: clear slot 5 timer ; [MIDI6-v437a1]",\n'
        '        "    moveq   #5,d5               ; MIDI6: slot 5 = YM2612 Ch6 ; [MIDI6-v437a1]",\n'
        '        "    jsr     MidiKeyOffCh        ; MIDI6: Key-Off YM2612 Ch6 ($06) ; [MIDI6-v437a1]",\n'
        '        ".FmsDone6:                      ; Continue post-flush cleanup ; [MIDI6-v437a1]",\n'
        '        "    bra.w   MOffPostFlush       ; Update Torus, fall back mono/PCM if empty, and redraw",',
        "8b_flush_sus",
    )

    out = rep_once(
        out,
        '        "    cmpi.w  #5,d5",\n'
        '        "    blt.w   .TmaSusLp",\n'
        '        "    tst.w   d6                  ; Did any timed sustain voice expire this tick?",',
        '        "    cmpi.w  #5,d5",\n'
        '        "    blt.w   .TmaSusLp",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: tick Ch6 slot 5 sustain timer? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .TmaSusChkDirty     ; MIDI6: 0 -> skip slot 5 ; [MIDI6-v437a1]",\n'
        '        "    tst.w   RAM_MIDI_SUSTMR5    ; MIDI6: is slot 5 sustain timer active? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .TmaSusChkDirty     ; MIDI6: 0 -> inactive ; [MIDI6-v437a1]",\n'
        '        "    subq.w  #1,RAM_MIDI_SUSTMR5 ; MIDI6: decrement slot 5 countdown ; [MIDI6-v437a1]",\n'
        '        "    bne.s   .TmaSusChkDirty     ; MIDI6: still counting -> keep sounding ; [MIDI6-v437a1]",\n'
        '        "    move.w  #$FFFF,RAM_MIDI_NOTE5 ; MIDI6: free Ch6 slot 5 ; [MIDI6-v437a1]",\n'
        '        "    move.w  d6,-(sp)            ; MIDI6: save dirty flag ; [MIDI6-v437a1]",\n'
        '        "    moveq   #5,d5               ; MIDI6: slot 5 = YM2612 Ch6 ; [MIDI6-v437a1]",\n'
        '        "    jsr     SoftenMidiVoiceRelease ; MIDI6: smooth RR fade-out on Ch6 ; [MIDI6-v437a1]",\n'
        '        "    moveq   #5,d5               ; MIDI6: reload slot 5 ; [MIDI6-v437a1]",\n'
        '        "    jsr     MidiKeyOffCh        ; MIDI6: Key-Off YM2612 Ch6 ($06) ; [MIDI6-v437a1]",\n'
        '        "    move.w  (sp)+,d6            ; MIDI6: restore dirty flag ; [MIDI6-v437a1]",\n'
        '        "    moveq   #1,d6               ; MIDI6: mark dirty for redraw ; [MIDI6-v437a1]",\n'
        '        ".TmaSusChkDirty:                ; Check dirty flag ; [MIDI6-v437a1]",\n'
        '        "    tst.w   d6                  ; Did any timed sustain voice expire this tick?",',
        "8c_tma_sus",
    )

    out = rep_once(
        out,
        '        "    dbf     d0,.RmtLp                                            ; [MIDI-v290]",\n'
        '        "    move.w  d2,RAM_ACTIVE_MASK                                   ; [MIDI-v290]",',
        '        "    dbf     d0,.RmtLp                                            ; [MIDI-v290]",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: include Ch6 slot 5 on Torus/Strip? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .RmtCommit          ; MIDI6: 0 -> skip slot 5 ; [MIDI6-v437a1]",\n'
        '        "    move.w  RAM_MIDI_NOTE5,d1   ; MIDI6: load Ch6 MIDI note ; [MIDI6-v437a1]",\n'
        '        "    bmi.s   .RmtCommit          ; MIDI6: empty -> skip ; [MIDI6-v437a1]",\n'
        '        "    sub.w   d4,d1               ; MIDI6: root-relative pitch class ; [MIDI6-v437a1]",\n'
        '        "    addi.w  #12,d1              ; MIDI6: +12 true root-relative offset ; [MIDI6-v437a1]",\n'
        '        "    tst.w   RAM_MIDI_TORUS_ATLAS_KYBD_FIX ; MIDI6: check legacy +5 flag ; [MIDI6-v437a1]",\n'
        '        "    bne.s   .Rmt5Mod            ; MIDI6: 1 -> keep +12 ; [MIDI6-v437a1]",\n'
        '        "    addq.w  #5,d1               ; MIDI6: 0 -> legacy +17 ; [MIDI6-v437a1]",\n'
        '        ".Rmt5Mod:                       ; MIDI6: modulo-12 wrap ; [MIDI6-v437a1]",\n'
        '        "    cmpi.w  #12,d1              ; MIDI6: >= 12? ; [MIDI6-v437a1]",\n'
        '        "    blt.s   .Rmt5Set            ; MIDI6: 0..11 ; [MIDI6-v437a1]",\n'
        '        "    subi.w  #12,d1              ; MIDI6: -12 ; [MIDI6-v437a1]",\n'
        '        "    bra.s   .Rmt5Mod            ; MIDI6: loop ; [MIDI6-v437a1]",\n'
        '        ".Rmt5Set:                       ; MIDI6: light slot 5 pitch class ; [MIDI6-v437a1]",\n'
        '        "    bset    d1,d2               ; MIDI6: set bit ; [MIDI6-v437a1]",\n'
        '        "    move.w  d1,d3               ; MIDI6: update lead PC ; [MIDI6-v437a1]",\n'
        '        ".RmtCommit:                     ; Commit updated mask ; [MIDI6-v437a1]",\n'
        '        "    move.w  d2,RAM_ACTIVE_MASK                                   ; [MIDI-v290]",',
        "8d_torus",
    )

    out = rep_once(
        out,
        '        "    cmpi.w  #5,d5                                                ; [MIDI-v290]",\n'
        '        "    blt.w   .ManLp                                               ; [MIDI-v290]",\n'
        '        "    clr.w   RAM_ACTIVE_MASK                                      ; [MIDI-v290]",',
        '        "    cmpi.w  #5,d5                                                ; [MIDI-v290]",\n'
        '        "    blt.w   .ManLp                                               ; [MIDI-v290]",\n'
        '        "    move.w  #$FFFF,RAM_MIDI_NOTE5 ; MIDI6: free Ch6 slot 5 on panic/reset ; [MIDI6-v437a1]",\n'
        '        "    clr.w   RAM_MIDI_AGE5       ; MIDI6: clear slot 5 age ; [MIDI6-v437a1]",\n'
        '        "    clr.w   RAM_MIDI_SUSTMR5    ; MIDI6: clear slot 5 sustain timer ; [MIDI6-v437a1]",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: 6-voice MIDI Ch6 active? ; [MIDI6-v437a1]",\n'
        '        "    beq.s   .ManPost6           ; MIDI6: 0 -> leave Ch6 untouched ; [MIDI6-v437a1]",\n'
        '        "    moveq   #5,d5               ; MIDI6: slot 5 = YM2612 Ch6 ; [MIDI6-v437a1]",\n'
        '        "    jsr     MidiKeyOffCh        ; MIDI6: Key-Off YM2612 Ch6 ($06) ; [MIDI6-v437a1]",\n'
        '        ".ManPost6:                      ; Continue panic cleanup ; [MIDI6-v437a1]",\n'
        '        "    clr.w   RAM_ACTIVE_MASK                                      ; [MIDI-v290]",',
        "8e_panic",
    )

    assert out.split(B_MK, 1)[0] == pdf_before, "INVARIANT VIOLATED: PDF/Book modified!"
    assert out.split(E_MK, 1)[1] == cli_after, "INVARIANT VIOLATED: CLI/Main modified!"
    with open(DST_FILE, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"SUCCESS: Wrote {DST_FILE} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
