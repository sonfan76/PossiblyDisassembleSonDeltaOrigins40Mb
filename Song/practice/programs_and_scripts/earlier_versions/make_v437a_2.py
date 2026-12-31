#!/usr/bin/env python3
"""
Patch generate_12_tone_torus-v437a1-cc0.py -> generate_12_tone_torus-v437a2-cc0.py
Fixes:
1. AtlasCheckExactSemi: In 6-voice MIDI mode (RAM_MIDI_6VOICE_FM_CH6 == 1),
   checks RAM_MIDI_NOTE5 ($FFAE52) after scanning RAM_MIDI_NOTES[0..4] so the
   6th MIDI voice highlights on the Guitar Atlas fretboard.
2. .DgksChkLive: Checks RAM_MIDI_NOTE5 ($FFAE52) when RAM_MIDI_6VOICE_FM_CH6 == 1
   so the 6th MIDI voice highlights on the Scale Detector keyboard.
3. DetectResetBuffer: Clears RAM_MIDI_NOTE5 ($FFAE52) to $FFFF on MIDI Panic.
4. DetectCollectNotes: Includes RAM_MIDI_NOTE5 ($FFAE52) in the Scale Detector
   held pitch-class mask and lowest-bass check when RAM_MIDI_6VOICE_FM_CH6 == 1.
"""

SRC = "generate_12_tone_torus-v437a1-cc0.py"
DST = "generate_12_tone_torus-v437a2-cc0.py"
B_MK = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
E_MK = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"


def rep_once(txt, old, new, label):
    cnt = txt.count(old)
    assert cnt == 1, f"Anchor mismatch ({cnt}x): {label}"
    return txt.replace(old, new, 1)


def main():
    with open(SRC, "r", encoding="utf-8") as f:
        src = f.read()

    assert B_MK in src and E_MK in src, "Missing ROM generator markers!"
    b_idx = src.index(B_MK)
    e_idx = src.index(E_MK)
    orig_pre = src[:b_idx]
    rom_sec = src[b_idx:e_idx]
    orig_post = src[e_idx:]

    # 1. Archival Engineering Note (v437a2)
    old_note = '"; ARCHIVAL ENGINEERING NOTE (v437a1 - 6-VOICE MIDI POLYPHONY & YM2612 CH6 FM EXPANDER)",\n'
    new_note = (
        '"; ARCHIVAL ENGINEERING NOTE (v437a2 - GUITAR ATLAS & SCALE DETECTOR 6-VOICE MIDI SLOT 5)",\n'
        '";   - Gated strictly on RAM_MIDI_6VOICE_FM_CH6 ($FFAE50 == 1, Mode 3 6-V POLY); Modes 0..2",\n'
        '";     execute with 100% v437 parity.",\n'
        '";   - AtlasCheckExactSemi: Checks RAM_MIDI_NOTE5 ($FFAE52) so the 6th MIDI voice highlights",\n'
        '";     on the Guitar Atlas fretboard.",\n'
        '";   - .DgksChkLive / DetectCollectNotes / DetectResetBuffer: Includes RAM_MIDI_NOTE5 ($FFAE52)",\n'
        '";     in Scale Detector live key highlight, pitch-class mask, and MIDI Panic reset.",\n'
        + old_note
    )
    rom_sec = rep_once(rom_sec, old_note, new_note, "arch_note_a2")

    # 2. AtlasCheckExactSemi: check RAM_MIDI_NOTE5 ($FFAE52) when RAM_MIDI_6VOICE_FM_CH6 == 1
    old_aces = (
        '        ".AcesMidiNx:                    ; Next MIDI slot ; [ATLAS-v414dl]",\n'
        '        "    dbf     d2,.AcesMidiLp      ; Loop ; [ATLAS-v414dl]",\n'
        '        "    bra.w   .AcesMiss           ; No MIDI exact match ; [ATLAS-v414dl]",\n'
    )
    new_aces = (
        '        ".AcesMidiNx:                    ; Next MIDI slot ; [ATLAS-v414dl]",\n'
        '        "    dbf     d2,.AcesMidiLp      ; Loop ; [ATLAS-v414dl]",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: check Ch6 slot 5 on Atlas? ; [MIDI6-v437a2]",\n'
        '        "    beq.w   .AcesMiss           ; MIDI6: 0 -> no match ; [MIDI6-v437a2]",\n'
        '        "    move.w  RAM_MIDI_NOTE5,d1   ; MIDI6: load 6th MIDI note ($FFAE52) ; [MIDI6-v437a2]",\n'
        '        "    bmi.w   .AcesMiss           ; MIDI6: empty -> no match ; [MIDI6-v437a2]",\n'
        '        "    subi.w  #12,d1              ; MIDI6: MIDI 60 (C4) -> semi 48 (C4) ; [MIDI6-v437a2]",\n'
        '        "    cmp.w   d0,d1               ; MIDI6: exact concert pitch match? ; [MIDI6-v437a2]",\n'
        '        "    beq.w   .AcesHit            ; MIDI6: match! ; [MIDI6-v437a2]",\n'
        '        "    bra.w   .AcesMiss           ; No MIDI exact match ; [ATLAS-v414dl]",\n'
    )
    rom_sec = rep_once(rom_sec, old_aces, new_aces, "atlas_aces_midi6_a2")

    # 3. .DgksChkLive: check RAM_MIDI_NOTE5 ($FFAE52) on Scale Detector keyboard
    old_dgks = (
        '        "    cmp.w   (a0)+,d6            ; Exact MIDI note 0..127 match? ; [DET-v423c]",\n'
        '        "    beq.w   .DgksIsLive         ; Hit! ; [DET-v423c]",\n'
        '        "    dbf     d2,.DgksMidiLp      ; Loop ; [DET-v423c]",\n'
    )
    new_dgks = (
        '        "    cmp.w   (a0)+,d6            ; Exact MIDI note 0..127 match? ; [DET-v423c]",\n'
        '        "    beq.w   .DgksIsLive         ; Hit! ; [DET-v423c]",\n'
        '        "    dbf     d2,.DgksMidiLp      ; Loop ; [DET-v423c]",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: check Ch6 slot 5 on Detector? ; [MIDI6-v437a2]",\n'
        '        "    beq.s   .DgksChkPad         ; MIDI6: 0 -> check Joypad ; [MIDI6-v437a2]",\n'
        '        "    cmp.w   RAM_MIDI_NOTE5,d6   ; MIDI6: exact MIDI note match on slot 5? ; [MIDI6-v437a2]",\n'
        '        "    beq.w   .DgksIsLive         ; MIDI6: hit! ; [MIDI6-v437a2]",\n'
        '        ".DgksChkPad:                    ; MIDI6: check Joypad voices ; [MIDI6-v437a2]",\n'
    )
    rom_sec = rep_once(rom_sec, old_dgks, new_dgks, "det_dgks_midi6_a2")

    # 4. DetectResetBuffer: clear RAM_MIDI_NOTE5 ($FFAE52) on MIDI Panic
    old_drb = (
        '        "    move.w  #$FFFF,RAM_MIDI_NOTES+8 ; MIDI Panic: clear hung voice 4 ; [DET-v423p]",\n'
        '        "    move.w  #$FFFF,RAM_MIDI_LAST ; Clear active MIDI flag until next Note-On ; [DET-v423p]",\n'
    )
    new_drb = (
        '        "    move.w  #$FFFF,RAM_MIDI_NOTES+8 ; MIDI Panic: clear hung voice 4 ; [DET-v423p]",\n'
        '        "    move.w  #$FFFF,RAM_MIDI_NOTE5 ; MIDI Panic: clear hung voice 5 ($FFAE52) ; [MIDI6-v437a2]",\n'
        '        "    move.w  #$FFFF,RAM_MIDI_LAST ; Clear active MIDI flag until next Note-On ; [DET-v423p]",\n'
    )
    rom_sec = rep_once(rom_sec, old_drb, new_drb, "det_reset_midi6_a2")

    # 5. DetectCollectNotes: include RAM_MIDI_NOTE5 ($FFAE52) in held pitch-class mask
    old_dcn = (
        '        ".DcnMidiNx:                     ; Next MIDI slot ; [DET-v423o]",\n'
        '        "    dbf     d2,.DcnMidiLp       ; Loop ; [DET-v423o]",\n'
        '        "    tst.w   RAM_MIDI_LAST       ; External MIDI active (>=0)? ; [DET-v423o]",\n'
    )
    new_dcn = (
        '        ".DcnMidiNx:                     ; Next MIDI slot ; [DET-v423o]",\n'
        '        "    dbf     d2,.DcnMidiLp       ; Loop ; [DET-v423o]",\n'
        '        "    tst.w   RAM_MIDI_6VOICE_FM_CH6 ; MIDI6: include Ch6 slot 5 in Detector? ; [MIDI6-v437a2]",\n'
        '        "    beq.s   .DcnChkExtMidi      ; MIDI6: 0 -> check RAM_MIDI_LAST ; [MIDI6-v437a2]",\n'
        '        "    move.w  RAM_MIDI_NOTE5,d0   ; MIDI6: load 6th MIDI note ($FFAE52) ; [MIDI6-v437a2]",\n'
        '        "    bmi.s   .DcnChkExtMidi      ; MIDI6: empty -> skip ; [MIDI6-v437a2]",\n'
        '        "    cmp.w   d5,d0               ; MIDI6: lowest held MIDI note so far? ; [MIDI6-v437a2]",\n'
        '        "    bge.s   .DcnMod5            ; MIDI6: no ; [MIDI6-v437a2]",\n'
        '        "    move.w  d0,d5               ; MIDI6: save lowest held MIDI note in d5 ; [MIDI6-v437a2]",\n'
        '        ".DcnMod5:                       ; MIDI6: modulo 12 -> abs_pc (0..11) ; [MIDI6-v437a2]",\n'
        '        "    cmpi.w  #12,d0              ; MIDI6: >= 12? ; [MIDI6-v437a2]",\n'
        '        "    blt.s   .DcnBit5            ; MIDI6: 0..11 ; [MIDI6-v437a2]",\n'
        '        "    subi.w  #12,d0              ; MIDI6: -12 ; [MIDI6-v437a2]",\n'
        '        "    bra.s   .DcnMod5            ; MIDI6: loop ; [MIDI6-v437a2]",\n'
        '        ".DcnBit5:                       ; MIDI6: set bit d0 in held mask d4 ; [MIDI6-v437a2]",\n'
        '        "    bset    d0,d4               ; MIDI6: mark pitch class held ; [MIDI6-v437a2]",\n'
        '        ".DcnChkExtMidi:                 ; MIDI6: check external MIDI flag ; [MIDI6-v437a2]",\n'
        '        "    tst.w   RAM_MIDI_LAST       ; External MIDI active (>=0)? ; [DET-v423o]",\n'
    )
    rom_sec = rep_once(rom_sec, old_dcn, new_dcn, "det_collect_midi6_a2")

    out = orig_pre + rom_sec + orig_post
    assert out[:b_idx] == orig_pre and out[out.index(E_MK):] == orig_post, "v413 parity fail!"
    compile(out, DST, "exec")
    with open(DST, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"OK: wrote {DST} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
