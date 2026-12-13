#!/usr/bin/env python3
import os, py_compile

SRC_PY, DST_PY, REF_271 = "generate_12_tone_torus-v378-cc0.py", "generate_12_tone_torus-v379-cc0.py", "generate_12_tone_torus-v271-cc0.py"
code = open(SRC_PY, "r", encoding="utf-8").read()

def rep(t, old, new):
    assert t.count(old) == 1, f"Missing anchor:\n{old[:80]}"
    return t.replace(old, new, 1)

code = rep(code,
    '        "    addq.w  #2,d0               ; Options: 0=WOPN, 1..N=Packs, N+1=RANDOM MIX!      ; [GM-v378]",\n',
    '        "    addq.w  #5,d0               ; 0=WOPN, 1..N=Packs, N+1..N+4=Random modes!      ; [GM-v379]",\n')

code = rep(code,
    '        "    cmpi.w  #GM_TFI_BANKS+1,d1  ; Is RANDOM MIX selected?                             ; [GM-v378]",\n'
    '        "    beq.w   .HsiRedraw          ; RANDOM MIX picks per-note in ResolveMidiSlotInst!   ; [GM-v378]",\n',
    '        "    cmpi.w  #GM_TFI_BANKS+2,d1  ; Is RANDOM CH (N+2) selected?                        ; [GM-v379]",\n'
    '        "    beq.w   .EgbRndCh           ; Roll one random GM bank per MIDI channel (0..15)!   ; [GM-v379]",\n'
    '        "    cmpi.w  #GM_TFI_BANKS+1,d1  ; Any other random mode (MIX / BAR / CHAOS)?          ; [GM-v379]",\n'
    '        "    bge.w   .HsiRedraw          ; Handled dynamically in ResolveMidiSlotInst!         ; [GM-v379]",\n')

code = rep(code,
    '        "    bra.w   .HsiRedraw          ; Redraw Settings Overlay                             ; [GM-v377]",\n',
    '        "    bra.w   .HsiRedraw          ; Redraw Settings Overlay                             ; [GM-v377]",\n'
    '        ".EgbRndCh: lea RAM_GM_CH_INST,a0",\n        "    moveq   #15,d2",\n'
    '        ".EgbRcLp:  bsr RollRandomGmBank",\n        "    move.w  (a0),d0",\n'
    '        "    andi.w  #$007F,d0",\n        "    bsr     MapGmProgToBank",\n'
    '        "    move.w  d0,(a0)+",\n        "    dbf     d2,.EgbRcLp",\n'
    '        "    bra.w   .HsiRedraw",\n')

code = rep(code,
    '        "GmBankNames:     dc.b \'WOPN (128)   \'" + ("".join(f",\'{lbl}\'" for lbl, _ in _gm_tfi_banks)) + ",\'RANDOM MIX   \'",\n',
    '        "GmBankNames:     dc.b \'WOPN (128)   \'" + ("".join(f",\'{lbl}\'" for lbl, _ in _gm_tfi_banks)) + ",\'RANDOM MIX   \',\'RANDOM CH    \',\'RANDOM BAR   \',\'CHAOS FULL   \'",\n')

code = rep(code,
    '        "    move.w  RAM_GM_BANK_SEL,d3  ; Load selected GM BANK (0=WOPN, 1..N=TFI pack)  ; [GM-v370]",\n'
    '        "    beq.w   .PmbGmUseWopn       ; 0 -> standard WOPN 128..255                    ; [GM-v370]",\n',
    '        "    move.w  RAM_GM_BANK_SEL,d3",\n        "    cmpi.w  #GM_TFI_BANKS+1,d3",\n        "    blt.w   .PmbGmFixed",\n'
    '        "    bsr     RollRandomGmBank",\n        "    bsr     MapGmProgToBank",\n        "    bra.w   .PmbGmStoreCh",\n'
    '        ".PmbGmFixed: tst.w d3",\n        "    beq.w   .PmbGmUseWopn",\n')

code = rep(code,
    '        "    cmpi.w  #GM_TFI_BANKS+1,RAM_GM_BANK_SEL ; Is RANDOM MIX active? ; [GM-v378]",\n'
    '        "    bne.w   .RmsiRet            ; No -> return channel patch directly ; [GM-v378]",\n'
    '        "    andi.w  #$007F,d0           ; Keep exact 0..127 GM instrument # ; [GM-v378]",\n'
    '        "    move.w  RAM_RND_SEED,d1     ; Advance 16-bit LCG RNG seed       ; [GM-v378]",\n'
    '        "    mulu.w  #25173,d1           ; LCG multiplier                    ; [GM-v378]",\n'
    '        "    addi.w  #13849,d1           ; LCG increment                     ; [GM-v378]",\n'
    '        "    move.w  d1,RAM_RND_SEED     ; Save updated RNG seed             ; [GM-v378]",\n'
    '        "    lsr.w   #4,d1               ; Use upper entropy bits            ; [GM-v378]",\n'
    '        "    andi.l  #$00000FFF,d1       ; Zero-extend for 32-bit divu.w     ; [GM-v378]",\n'
    '        "    divu.w  #GM_TFI_BANKS+1,d1  ; Remainder in high word = 0..N     ; [GM-v378]",\n'
    '        "    swap    d1                  ; d1.w = random bank (0..GM_TFI_BANKS); [GM-v378]",\n'
    '        "    tst.w   d1                  ; 0 = WOPN (128), 1..N = TFI/WOPN   ; [GM-v378]",\n'
    '        "    beq.w   .RmsiRndWopn        ; 0 -> add 128                      ; [GM-v378]",\n'
    '        "    subq.w  #1,d1               ; Zero-base pack index (0..N-1)     ; [GM-v378]",\n'
    '        "    lsl.w   #7,d1               ; * 128 patches per bank            ; [GM-v378]",\n'
    '        "    addi.w  #512,d1             ; Base slot 512 + bank*128          ; [GM-v378]",\n'
    '        "    add.w   d1,d0               ; Map GM 0..127 -> random pack!     ; [GM-v378]",\n'
    '        "    rts                         ; Return randomized GM patch in d0  ; [GM-v378]",\n'
    '        ".RmsiRndWopn:                   ; Bank 0 -> WOPN (128..255)         ; [GM-v378]",\n'
    '        "    addi.w  #128,d0             ; Map GM 0..127 -> WOPN 128..255    ; [GM-v378]",\n'
    '        ".RmsiRet:                       ; Return resolved patch in d0 ; [GM-v322]",\n',
    '        "    move.w  RAM_GM_BANK_SEL,d1",\n        "    cmpi.w  #GM_TFI_BANKS+1,d1",\n        "    blt.w   .RmsiRet",\n'
    '        "    cmpi.w  #GM_TFI_BANKS+2,d1",\n        "    beq.w   .RmsiRet",\n'
    '        "    cmpi.w  #GM_TFI_BANKS+4,d1",\n        "    beq.w   .RmsiChaos",\n'
    '        "    andi.w  #$007F,d0",\n        "    cmpi.w  #GM_TFI_BANKS+3,d1",\n'
    '        "    beq.w   .RmsiBar",\n        "    bsr     RollRandomGmBank",\n        "    bra.w   MapGmProgToBank",\n'
    '        ".RmsiBar: move.w RAM_DRIFT_TICK,d1",\n        "    addq.w  #1,RAM_DRIFT_TICK",\n'
    '        "    lsr.w   #7,d1",\n        "    mulu.w  #25173,d1",\n'
    '        "    andi.l  #$00000FFF,d1",\n        "    divu.w  #GM_TFI_BANKS+1,d1",\n'
    '        "    swap    d1",\n        "    bra.w   MapGmProgToBank",\n'
    '        ".RmsiChaos: bsr RollRandomGmBank",\n        "    move.w  RAM_RND_SEED,d1",\n'
    '        "    andi.l  #$00007FFF,d1",\n        "    divu.w  #EXT_INST_MAX+1,d1",\n'
    '        "    swap    d1",\n        "    move.w  d1,d0",\n'
    '        "    cmpi.w  #40,d0",\n        "    blt.w   .RmsiRet",\n'
    '        "    cmpi.w  #128,d0",\n        "    bge.w   .RmsiC512",\n'
    '        "    addi.w  #88,d0",\n        "    rts",\n'
    '        ".RmsiC512: cmpi.w #256,d0",\n        "    blt.w   .RmsiRet",\n'
    '        "    cmpi.w  #512,d0",\n        "    bge.w   .RmsiRet",\n'
    '        "    andi.w  #$00FF,d0",\n'
    '        ".RmsiRet:                       ; Return resolved patch in d0 ; [GM-v322]",\n'
    '        "RollRandomGmBank: move.w RAM_RND_SEED,d1",\n        "    mulu.w  #25173,d1",\n'
    '        "    addi.w  #13849,d1",\n        "    move.w  d1,RAM_RND_SEED",\n'
    '        "    lsr.w   #4,d1",\n        "    andi.l  #$00000FFF,d1",\n'
    '        "    divu.w  #GM_TFI_BANKS+1,d1",\n        "    swap    d1",\n        "    rts",\n'
    '        "MapGmProgToBank: tst.w d1",\n        "    beq.w   .MgW",\n'
    '        "    subq.w  #1,d1",\n        "    lsl.w   #7,d1",\n'
    '        "    addi.w  #512,d1",\n        "    add.w   d1,d0",\n        "    rts",\n'
    '        ".MgW: addi.w #128,d0",\n        "    rts",\n')

m_begin = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
assert open(SRC_PY, "r", encoding="utf-8").read().split(m_begin)[0] == code.split(m_begin)[0]
open(DST_PY, "w", encoding="utf-8").write(code)
py_compile.compile(DST_PY, doraise=True)
print("Successfully generated and verified %s (py_compile OK)" % DST_PY)
