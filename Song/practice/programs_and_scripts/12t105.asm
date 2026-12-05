; ============================================================================
; 12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM ROM (SEGA GENESIS / MEGA DRIVE)
; Dedicated in memory of Mircea Kitsune & Michael Jackson  *  CC0 1.0 Public Domain
; Build: vasmm68k_mot -Fbin -o 12_tone_torus_v105.bin 12_tone_torus_v105.asm
;
; ROM ARCHITECTURE OVERVIEW (MODULAR SECTIONS FOR EASY HACKING & EXPANSION):
;   SECTION 1 : Hardware I/O Equates & 68000 Work RAM Map ($FF0000-$FF0200)
;   SECTION 2 : Vector Table, TMSS Init & Dual-Mode Input Loop
;   SECTION 3 : 9-Voice Thunder Force IV-Style YM2612 + DAC + PSG Sequencer
;   SECTION 4 : 12-Patch YM2612 4-Operator Stereo FM Instrument Bank (FMPatchBank)
;   SECTION 5 : 8-Bit PCM Drum Sample Data (DACKickPCM, DACSnarePCM)
;   SECTION 6 : VDP Graphics, Tiles, Palettes & Live 12-Tone Torus Visualizer
;   SECTION 7 : 48-Scale Compendium Data (ScaleTable, ScaleColors)
;   SECTION 8 : 35-Track Transcribed Album Data (AlbumTable, AlbumData)
; ============================================================================

; ----------------------------------------------------------------------------
; SECTION 1: HARDWARE I/O EQUATES & WORK RAM MAP
; --- USER-TUNABLE LIVE SYNTH CONSTANTS (EDIT HERE TO CUSTOMIZE TIMING) ---
DUAL_PLUS_DELAY equ 6           ; [DUAL+] Layer 2 ([PNO]) stagger in 60Hz VBlank frames (6 = ~100ms bloom)
ARP_SPEED_COUNT equ 8           ; Live arpeggiator speed presets (0..7, editable in ArpSpeedTable)
; ArpSpeedTable (Section 6): 0:NRM=6, 1:FST=4, 2:SHD=3, 3:HYP=2, 4:60H=1, 5:XSL=18, 6:SLW=12, 7:MED=9

; ----------------------------------------------------------------------------
VDP_DATA        equ $C00000     ; VDP Data Port (16-bit)
VDP_CTRL        equ $C00004     ; VDP Control / Status Port
PSG_PORT        equ $C00011     ; SN76489 PSG Write Port (Ch0-2 Tone + Ch3 Noise)
YM_A0           equ $A04000     ; YM2612 Bank 0 Address (Global + FM Ch 1, 2, 3)
YM_D0           equ $A04001     ; YM2612 Bank 0 Data
YM_A1           equ $A04002     ; YM2612 Bank 1 Address (FM Ch 4, 5, 6 / DAC)
YM_D1           equ $A04003     ; YM2612 Bank 1 Data
Z80_BUSREQ      equ $A11100     ; Z80 Bus Request ($0100 = request)
Z80_RESET       equ $A11200     ; Z80 Reset ($0100 = release reset)
IO_CTRL1        equ $A10009     ; Controller Port 1 Direction Control
IO_DATA1        equ $A10003     ; Controller Port 1 Data
IO_CTRL2        equ $A1000B     ; Controller Port 2 Direction Control
IO_DATA2        equ $A10005     ; Controller Port 2 Data

RAM_SCALE_IDX   equ $FF0000     ; word: Active scale index (0..47)
RAM_MODE        equ $FF0002     ; word: 0=Guitar Scale, 1=Piano Scale, 2=Album Jukebox
RAM_KEY_ROOT    equ $FF0004     ; word: Root transpose index (0..5 -> C,F#,Bb,Eb,D,A)
RAM_PAL_IDX     equ $FF0006     ; word: CRAM palette index (0..3)
RAM_PAD_CUR     equ $FF0008     ; word: Current frame joypad buttons
RAM_PAD_OLD     equ $FF000A     ; word: Previous frame joypad buttons
RAM_PAD_NEW     equ $FF000C     ; word: Newly pressed edge bits
RAM_NOTE_CNT    equ $FF000E     ; word: Scale audition note count
RAM_TRACK_IDX   equ $FF0010     ; word: Active album track (0..34)
RAM_PLAYING     equ $FF0012     ; word: 1=Album Jukebox playing, 0=stopped
RAM_SONG_STEP   equ $FF0014     ; word: Current 16th-note step (0..1023)
RAM_TICK_CNT    equ $FF0016     ; word: VBlank countdown to next 16th-note step
RAM_ACTIVE_MASK equ $FF0018     ; word: Live 12-bit pitch mask for torus lighting
RAM_LEAD_PC     equ $FF001A     ; word: Live lead pitch class (0..11, or $FFFF)
RAM_DAC_PTR     equ $FF001C     ; long: Active 8-bit PCM drum sample pointer (0=idle)
RAM_DAC_REM     equ $FF0020     ; word: Remaining PCM bytes in active drum hit
RAM_SLIDE_CUR   equ $FF0030     ; 5 words: current pitch << 4
RAM_SLIDE_TGT   equ $FF003A     ; 5 words: target pitch << 4
RAM_SLIDE_DET   equ $FF0044     ; 5 words: F-Num detune
RAM_INST_IDX    equ $FF0050     ; word: Active Scale Audition FM patch (0..23)
RAM_A_USED      equ $FF0052     ; word: 1 if A+Left/Right used while A held
RAM_PAD1_6CUR   equ $FF0054     ; word: Pad 1 extra 6-btn (0=Z,1=Y,2=X,3=Mode)
RAM_PAD1_6OLD   equ $FF0056     ; word: Pad 1 previous 6-btn
RAM_PAD1_6NEW   equ $FF0058     ; word: Pad 1 newly pressed 6-btn
RAM_PAD2_CUR    equ $FF005A     ; word: Pad 2 3-btn state
RAM_PAD2_OLD    equ $FF005C     ; word: Pad 2 previous 3-btn
RAM_PAD2_NEW    equ $FF005E     ; word: Pad 2 newly pressed 3-btn
RAM_PAD2_6CUR   equ $FF0060     ; word: Pad 2 extra 6-btn (0=Z,1=Y,2=X,3=Mode)
RAM_PAD2_6OLD   equ $FF0062     ; word: Pad 2 previous 6-btn
RAM_PAD2_6NEW   equ $FF0064     ; word: Pad 2 newly pressed 6-btn
RAM_LIVE_OCT    equ $FF0066     ; word: Live playable octave (1..7, default 4)
RAM_ARP_IDX     equ $FF007A     ; word: Live [ARP] step index (0..2)
RAM_ARP_TIMER   equ $FF007C     ; word: Live [ARP] VBlank countdown
RAM_JAM_GROOVE  equ $FF007E     ; word: Live 808 drum groove (0=OFF,1=ROC,2=DOM,3=FNK)
RAM_JAM_STEP    equ $FF0080     ; word: Live 808 drum 16th step (0..15)
RAM_JAM_TIMER   equ $FF0082     ; word: Live 808 drum VBlank countdown
RAM_VBL_CNT     equ $FF0084     ; word: Hardware Level-6 VBlank frame counter
RAM_LIVE_BTN    equ $FF0068     ; word: Active held scale button (0..8, $FFFF=none)
RAM_TUNING_IDX  equ $FF006A     ; word: Master concert tuning (0=440,1=432,2=444,3=415)
RAM_ARTIC_MODE  equ $FF006C     ; word: Live articulation (0=POLY, 1=LEGA, 2=HARM)
RAM_POLY_BTNS   equ $FF006E     ; 3 words ($6E,$70,$72): held btn per voice ($FFFF=free)
RAM_POLY_PCS    equ $FF0074     ; 3 words ($74,$76,$78): active PC per voice ($FFFF=free)
RAM_VIB_HELD    equ $FF0086     ; word: 1 while Pad 1 Mode whammy vibrato is held
RAM_BEND_OFFSET equ $FF008A     ; word: Pitch-bend offset
RAM_PB_IDX      equ $FF008C     ; word: Active Modulation Playbook recipe (0..15, $FFFF=off)
RAM_PB_STAGE    equ $FF008E     ; word: Active stage within Playbook recipe (0..2)
RAM_PB_BASE     equ $FF0090     ; word: Base anchor root (0..11) for Playbook transposition
RAM_SH1_SUB     equ $FF0092     ; word: Master System PSG mode (0..10)
RAM_DLY_MODE    equ $FF0094     ; word: Stereo Delay/Chorus (0=OFF,1=CHOR,2=SLAP,3=LONG)
RAM_DLY_P1      equ $FF0096     ; word: Delay Tap 1 pitch << 4 (Ch4 Left)
RAM_DLY_T1      equ $FF0098     ; word: Delay Tap 1 countdown
RAM_DLY_P2      equ $FF009A     ; word: Delay Tap 2 pitch << 4 (Ch5 Right)
RAM_DLY_T2      equ $FF009C     ; word: Delay Tap 2 countdown
RAM_DLY_R1      equ $FF009E     ; word: Delay Tap 1 auto-release gate countdown
RAM_DLY_R2      equ $FF00A0     ; word: Delay Tap 2 auto-release gate countdown
RAM_DLY_C1      equ $FF00A2     ; word: Active Tap 1 channel ($02=Ch3 or $04=Ch4)
RAM_SONG_PTR    equ $FF00A4     ; long: 32-bit ROM stream pointer for active track
RAM_GTR_INST    equ $FF00A8     ; word: Saved [GTR] FM patch (0..31)
RAM_PNO_INST    equ $FF00AA     ; word: Saved [PNO] FM patch (0..31)
RAM_GTR_OCT     equ $FF00AC     ; word: Saved [GTR] octave (1..7)
RAM_PNO_OCT     equ $FF00AE     ; word: Saved [PNO] octave (1..7)
RAM_ARP_SPEED   equ $FF00C4     ; word: Active Arp speed preset (0..7 -> ArpSpeedTable)
RAM_JAM_HOLD    equ $FF0088     ; word: VBlank hold counter for Pad 2 Mode direct off
RAM_ARP_PHASE   equ $FF004E     ; word: PSG Ch2 3-voice arpeggiator phase
RAM_NOTE_BUF    equ $FF0100     ; 32-byte buffer for Scale audition notes

; ----------------------------------------------------------------------------
; SECTION 2: VECTOR TABLE, TMSS BOOT INIT & DUAL-MODE MAIN LOOP
; ----------------------------------------------------------------------------
    org $000000
    dc.l $00FFFE00,EntryPoint,IntReturn,IntReturn,IntReturn,IntReturn,IntReturn,IntReturn
    dcb.l 16,IntReturn
    dc.l IntReturn,IntReturn,IntReturn,IntReturn,VBlankInt,IntReturn,VBlankInt,IntReturn
    dcb.l 32,IntReturn
    org $000100
    dc.b 'SEGA MEGA DRIVE '                 ; 16 bytes ($100-$10F)
    dc.b '(C)CC0  2026.DEC'                 ; 16 bytes ($110-$11F)
    dc.b '12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM    ' ; 48 bytes ($120-$14F)
    dc.b '12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM    ' ; 48 bytes ($150-$17F)
    dc.b 'GM CC0-12TORUS-40'                ; 17 bytes ($180-$190)
    dc.w $0000                            ;  2 bytes ($191-$192)
    dc.b 'J               '                 ; 16 bytes ($193-$1A2)
    dc.l $00000000,$0007FFFF,$00FF0000,$00FFFFFF ; 16 bytes ($1A3-$1B2)
    dc.b '                     '            ; 21 bytes ($1B3-$1C7)
    dc.b 'DEDICATED TO MIRCEA KITSUNE & MJ  *  CC0' ; 40 bytes ($1C8-$1EF)
    dc.b 'JUE             '                 ; 16 bytes ($1F0-$1FF)
    org $000200
IntReturn:
    rte
VBlankInt:
    addq.w  #1,RAM_VBL_CNT
    rte

EntryPoint:
    move.w  #$2700,sr
    move.l  $A10008,d0
    or.w    $A1000C,d0
    bne.w   .SkipTMSS
    move.b  $A10001,d0
    andi.b  #$0F,d0
    beq.w   .SkipTMSS
    move.l  #'SEGA',$A14000
.SkipTMSS:
    move.w  #$0100,Z80_BUSREQ
    move.w  #$0100,Z80_RESET
.WaitZ80:
    btst    #0,Z80_BUSREQ
    bne.w   .WaitZ80
    move.b  #$40,IO_CTRL1
    move.b  #$40,IO_DATA1
    move.b  #$40,IO_CTRL2
    move.b  #$40,IO_DATA2
    lea     $FF0000,a0
    move.w  #$01FF,d0
.ClrRAM:
    clr.l   (a0)+
    dbf     d0,.ClrRAM
    move.w  #$FFFF,RAM_LEAD_PC
    move.w  #$FFFF,RAM_PB_IDX
    move.w  #$FFFF,RAM_LIVE_BTN
    move.l  #$FFFFFFFF,RAM_POLY_BTNS
    move.w  #$FFFF,RAM_POLY_BTNS+4
    move.l  #$FFFFFFFF,RAM_POLY_PCS
    move.w  #$FFFF,RAM_POLY_PCS+4
    move.w  #$FFFF,RAM_LIVE_BTN
    move.w  #4,RAM_LIVE_OCT
    move.w  #1,RAM_PNO_INST
    move.w  #4,RAM_GTR_OCT
    move.w  #4,RAM_PNO_OCT
    move.l  #$FFFFFFFF,RAM_SLIDE_CUR
    move.l  #$FFFFFFFF,RAM_SLIDE_CUR+4
    move.w  #$FFFF,RAM_SLIDE_CUR+8
    move.l  #$FFFFFFFF,RAM_POLY_BTNS
    move.w  #$FFFF,RAM_POLY_BTNS+4
    move.l  #$FFFFFFFF,RAM_POLY_PCS
    move.w  #$FFFF,RAM_POLY_PCS+4
    bsr.w   InitVDP
    bsr.w   InitYM2612
    bsr.w   SilencePSG
    bsr.w   LoadTiles
    bsr.w   ApplyPalette
    bsr.w   DrawScreen
    clr.w   RAM_VBL_CNT
    move.w  #$2000,sr

MainLoop:
    bsr.w   WaitVBlankAndPumpDAC
    bsr.w   ReadJoypad
    tst.w   RAM_PLAYING
    beq.w   .CheckInput
    bsr.w   UpdatePitchSlides
    bsr.w   TickAlbumPlayer
.CheckInput:
    cmpi.w  #2,RAM_MODE
    beq.w   .DoJukeChk
    cmpi.w  #1,RAM_ARTIC_MODE
    bne.w   .NoLiveSlide
    tst.w   RAM_PLAYING
    bne.w   .NoLiveSlide
    bsr.w   UpdatePitchSlides
.NoLiveSlide:
    bsr.w   UpdateLiveJamDrum
    bsr.w   UpdateDelayPedal
    bsr.w   UpdateLiveScaleSynth
    move.w  RAM_PAD_NEW,d2
    bra.w   .ScaleInputStart
.DoJukeChk:
    move.w  RAM_PAD_NEW,d2
    beq.w   MainLoop
    bra.w   .JukeboxInput
.ScaleInputStart:

    ; --- SCALE INPUT: Tap A = Mode, Hold A+L/R = 24 FM Patches ---
    btst    #6,d2
    beq.w   .ChkARel
    clr.w   RAM_A_USED
.ChkARel:
    btst    #6,RAM_PAD_OLD+1
    beq.w   .ChkAHold
    btst    #6,RAM_PAD_CUR+1
    bne.w   .ChkAHold
    tst.w   RAM_A_USED
    bne.w   MainLoop
    tst.w   RAM_PB_IDX
    bmi.w   .NormModeStep
    move.w  #$FFFF,RAM_PB_IDX
    bra.w   .SRedraw
.NormModeStep:
    move.w  RAM_INST_IDX,d0
    move.w  RAM_LIVE_OCT,d1
    tst.w   RAM_MODE
    bne.w   .SavePnoInst
    move.w  d0,RAM_GTR_INST
    move.w  d1,RAM_GTR_OCT
    bra.w   .DoModeInc
.SavePnoInst:
    move.w  d0,RAM_PNO_INST
    move.w  d1,RAM_PNO_OCT
.DoModeInc:
    addq.w  #1,RAM_MODE
    cmpi.w  #2,RAM_MODE
    blt.w   .SyncInst
    moveq   #ALBUM_COUNT,d0
    bne.w   .EnterAlb
    clr.w   RAM_MODE
.SyncInst:
    tst.w   RAM_MODE
    bne.w   .LoadPnoInst
    move.w  RAM_GTR_INST,RAM_INST_IDX
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
    bra.w   .SRedraw
.LoadPnoInst:
    move.w  RAM_PNO_INST,RAM_INST_IDX
    move.w  RAM_PNO_OCT,RAM_LIVE_OCT
    bra.w   .SRedraw
.EnterAlb:
    bsr.w   LoadTrackMeta
    bra.w   .SRedraw
.ChkAHold:
    btst    #6,RAM_PAD_CUR+1
    beq.w   .NoACombo
    btst    #2,d2
    beq.w   .AChkR
    move.w  #1,RAM_A_USED
    subq.w  #1,RAM_INST_IDX
    bpl.w   .SRedraw
    move.w  #31,RAM_INST_IDX
    bra.w   .SRedraw
.AChkR:
    btst    #3,d2
    beq.w   .AChkB
    move.w  #1,RAM_A_USED
    addq.w  #1,RAM_INST_IDX
    cmpi.w  #32,RAM_INST_IDX
    blt.w   .SRedraw
    clr.w   RAM_INST_IDX
    bra.w   .SRedraw
.AChkB:
    btst    #4,d2
    bne.w   .DoABKey
    btst    #6,d2
    beq.w   MainLoop
    btst    #4,RAM_PAD_CUR+1
    beq.w   MainLoop
.DoABKey:
    move.w  #1,RAM_A_USED
    bsr.w   AdvanceRootKey12
    bra.w   .SRedraw
.NoACombo:
    tst.w   RAM_PB_IDX
    bpl.w   .PlaybookInput
    btst    #2,d2
    beq.w   .SNoLeft
    subq.w  #1,RAM_SCALE_IDX
    bpl.w   .SRedraw
    move.w  #SCALE_COUNT-1,RAM_SCALE_IDX
    bra.w   .SRedraw
.SNoLeft:
    btst    #3,d2
    beq.w   .SNoRight
    addq.w  #1,RAM_SCALE_IDX
    cmpi.w  #SCALE_COUNT,RAM_SCALE_IDX
    blt.w   .SRedraw
    clr.w   RAM_SCALE_IDX
    bra.w   .SRedraw
.SNoRight:
    tst.w   RAM_VIB_HELD
    bne.w   .SNoDown
    btst    #0,d2
    beq.w   .SNoUp
    move.w  RAM_SCALE_IDX,d0
    subq.w  #7,d0
    bpl.w   .SSetU
    move.w  #PLAYBOOK_COUNT-1,RAM_PB_IDX
    clr.w   RAM_PB_STAGE
    move.w  RAM_KEY_ROOT,RAM_PB_BASE
    bsr.w   ApplyPlaybookStage
    bra.w   .SRedraw
.SSetU:
    move.w  d0,RAM_SCALE_IDX
    bra.w   .SRedraw
.SNoUp:
    btst    #1,d2
    beq.w   .SNoDown
    move.w  RAM_SCALE_IDX,d0
    addq.w  #7,d0
    cmpi.w  #SCALE_COUNT,d0
    blt.w   .SSetD
    clr.w   RAM_PB_IDX
    clr.w   RAM_PB_STAGE
    move.w  RAM_KEY_ROOT,RAM_PB_BASE
    bsr.w   ApplyPlaybookStage
    bra.w   .SRedraw
.SSetD:
    move.w  d0,RAM_SCALE_IDX
    bra.w   .SRedraw
.PlaybookInput:
    move.w  RAM_PB_IDX,d0
    mulu.w  #168,d0
    lea     PlaybookTable(pc),a0
    adda.w  d0,a0
    clr.w   d3
    move.b  30(a0),d3
    btst    #2,d2
    beq.w   .PBNoLeft
    subq.w  #1,RAM_PB_STAGE
    bpl.w   .PBApply
    subq.w  #1,d3
    move.w  d3,RAM_PB_STAGE
    bra.w   .PBApply
.PBNoLeft:
    btst    #3,d2
    beq.w   .PBNoRight
    addq.w  #1,RAM_PB_STAGE
    move.w  RAM_PB_STAGE,d0
    cmp.w   d3,d0
    blt.w   .PBApply
    clr.w   RAM_PB_STAGE
    bra.w   .PBApply
.PBNoRight:
    tst.w   RAM_VIB_HELD
    bne.w   .SNoDown
    btst    #0,d2               ; Up: Prev Recipe (exits to Scale 48 at top)
    beq.w   .PBNoUp
    subq.w  #1,RAM_PB_IDX
    bpl.w   .PBResetStg
    move.w  #$FFFF,RAM_PB_IDX
    move.w  RAM_PB_BASE,RAM_KEY_ROOT
    move.w  #SCALE_COUNT-1,RAM_SCALE_IDX
    bra.w   .SRedraw
.PBNoUp:
    btst    #1,d2               ; Down: Next Recipe (exits to Scale 01 at bottom)
    beq.w   .SNoDown
    addq.w  #1,RAM_PB_IDX
    cmpi.w  #PLAYBOOK_COUNT,RAM_PB_IDX
    blt.w   .PBResetStg
    move.w  #$FFFF,RAM_PB_IDX
    move.w  RAM_PB_BASE,RAM_KEY_ROOT
    clr.w   RAM_SCALE_IDX
    bra.w   .SRedraw
.PBResetStg:
    clr.w   RAM_PB_STAGE
.PBApply:
    bsr.w   ApplyPlaybookStage
    bra.w   .SRedraw
.SNoDown:
.SNoA:
    btst    #4,d2               ; Button B: Root Key (or Bend Up when holding notes)
    beq.w   .SNoB
    tst.w   RAM_ACTIVE_MASK
    bne.w   .SNoB
    bsr.w   AdvanceRootKey12
    bra.w   .SRedraw
.SNoB:
    btst    #5,d2               ; Button C: Color (or Dive-Bomb when holding notes)
    beq.w   .SNoC
    tst.w   RAM_ACTIVE_MASK
    bne.w   .SNoC
    addq.w  #1,RAM_PAL_IDX
    andi.w  #3,RAM_PAL_IDX
    bsr.w   ApplyPalette
    bra.w   .SRedraw
.SNoC:
    btst    #7,d2               ; Start: Audition Scale on YM2612
    beq.w   MainLoop
    bsr.w   PlayScale
.SRedraw:
    bsr.w   SyncModeSlots
    bsr.w   DrawScreen
    bra.w   MainLoop

    ; --- ALBUM JUKEBOX INPUT (RAM_MODE == 2) ---
.JukeboxInput:
    move.w  RAM_PAD1_6NEW,d0
    btst    #3,d0
    bne.w   .JCycleTune
    move.w  RAM_PAD2_NEW,d0
    btst    #7,d0
    beq.w   .JNoTune
.JCycleTune:
    addq.w  #1,RAM_TUNING_IDX
    andi.w  #3,RAM_TUNING_IDX
    bsr.w   DrawScreen
.JNoTune:
    tst.w   d2
    beq.w   MainLoop
    btst    #2,d2               ; Left: Prev Album Track
    beq.w   .JNoLeft
    subq.w  #1,RAM_TRACK_IDX
    bpl.w   .JSwitchTrk
    move.w  #ALBUM_COUNT-1,RAM_TRACK_IDX
    bra.w   .JSwitchTrk
.JNoLeft:
    btst    #3,d2               ; Right: Next Album Track
    beq.w   .JNoRight
    addq.w  #1,RAM_TRACK_IDX
    cmpi.w  #ALBUM_COUNT,RAM_TRACK_IDX
    blt.w   .JSwitchTrk
    clr.w   RAM_TRACK_IDX
    bra.w   .JSwitchTrk
.JNoRight:
    btst    #0,d2               ; Up: -5 Tracks
    beq.w   .JNoUp
    move.w  RAM_TRACK_IDX,d0
    subq.w  #5,d0
    bpl.w   .JSetU
    addi.w  #ALBUM_COUNT,d0
.JSetU:
    move.w  d0,RAM_TRACK_IDX
    bra.w   .JSwitchTrk
.JNoUp:
    btst    #1,d2               ; Down: +5 Tracks
    beq.w   .JNoDown
    move.w  RAM_TRACK_IDX,d0
    addq.w  #5,d0
    cmpi.w  #ALBUM_COUNT,d0
    blt.w   .JSetD
    subi.w  #ALBUM_COUNT,d0
.JSetD:
    move.w  d0,RAM_TRACK_IDX
    bra.w   .JSwitchTrk
.JNoDown:
    btst    #6,d2               ; Button A: Return to Guitar Scale Mode
    beq.w   .JNoA
    bsr.w   StopAlbum
    clr.w   RAM_MODE
    move.w  RAM_GTR_INST,RAM_INST_IDX
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
    move.w  #1,RAM_A_USED       ; Prevent Button A release from double-stepping [GTR]->[PNO]
    bsr.w   DrawScreen
    bra.w   MainLoop
.JNoA:
    btst    #4,d2               ; Button B: Transpose Song Key (6-Key Musical Cycle)
    beq.w   .JNoB
    lea     SixKeyNext(pc),a0
    move.w  RAM_KEY_ROOT,d0
    clr.w   d1
    move.b  (a0,d0.w),d1
    move.w  d1,RAM_KEY_ROOT
    bra.w   .JRedraw
.JNoB:
    btst    #5,d2               ; Button C: Color Palette
    beq.w   .JNoC
    addq.w  #1,RAM_PAL_IDX
    andi.w  #3,RAM_PAL_IDX
    bsr.w   ApplyPalette
    bra.w   .JRedraw
.JNoC:
    btst    #7,d2               ; Start: Play / Stop Transcribed Song
    beq.w   MainLoop
    tst.w   RAM_PLAYING
    beq.w   .JStartPlay
    bsr.w   StopAlbum
    bra.w   .JRedraw
.JStartPlay:
    bsr.w   StartAlbumTrack
    bra.w   MainLoop
.JSwitchTrk:
    bsr.w   LoadTrackMeta
    tst.w   RAM_PLAYING
    beq.w   .JRedraw
    bsr.w   StartAlbumTrack
    bra.w   MainLoop
.JRedraw:
    bsr.w   DrawScreen
    bra.w   MainLoop

; ----------------------------------------------------------------------------
; SECTION 3: 9-VOICE THUNDER FORCE IV-STYLE YM2612 + DAC + PSG SEQUENCER
;   - YM2612 Bank 0 ($A04000): Ch1 Lead 1, Ch2 Detuned Twin-Lead 2, Ch3 Rhythm
;   - YM2612 Bank 1 ($A04002): Ch4 FM Bass, Ch5 Sub-Octave Bass, Ch6 PCM DAC
;   - SN76489 PSG ($C00011)  : Ch0 Lead Shimmer, Ch1 Fifths, Ch3 Noise Hi-Hat
; ----------------------------------------------------------------------------
; AdvanceRootKey12: Context-sensitive Button B root transposition:
;   - Regular 48 scales (RAM_PB_IDX < 0): jumps the 6-key circle (C->F#->Bb->Eb->D->A->C).
;   - 64 Modulations (RAM_PB_IDX >= 0): steps anchor root RAM_PB_BASE by +1 semitone (all 12 keys).
AdvanceRootKey12:
    tst.w   RAM_PB_IDX
    bpl.w   .AdvPBBase
    lea     SixKeyNext(pc),a0
    move.w  RAM_KEY_ROOT,d0
    clr.w   d1
    move.b  (a0,d0.w),d1
    move.w  d1,RAM_KEY_ROOT
    rts
.AdvPBBase:
    addq.w  #1,RAM_PB_BASE        ; Step modulation anchor root by +1 semitone (0..11)
    cmpi.w  #12,RAM_PB_BASE
    blt.w   .PBBaseOK
    clr.w   RAM_PB_BASE
.PBBaseOK:
    bsr.w   ApplyPlaybookStage      ; Recompute active stage scale & transposed RAM_KEY_ROOT
    rts
SixKeyNext:   dc.b 6,6,9,2,6,6,10,6,10,0,3,0 ; C(0)->F#(6)->Bb(10)->Eb(3)->D(2)->A(9)->C(0)

ApplyPlaybookStage:
    move.w  RAM_PB_IDX,d0
    bmi.w   .PBDone
    mulu.w  #168,d0
    lea     PlaybookTable(pc),a0
    adda.w  d0,a0
    adda.w  #32,a0
    move.w  RAM_PB_STAGE,d1
    mulu.w  #34,d1              ; 34 bytes per stage (scale_idx.b, shift.b, label[32])
    adda.w  d1,a0
    clr.w   d2
    move.b  (a0)+,d2            ; Target scale index (0..47)
    move.w  d2,RAM_SCALE_IDX
    clr.w   d2
    move.b  (a0)+,d2            ; Stage semitone offset (0..11)
    add.w   RAM_PB_BASE,d2
.PBMod12:
    cmpi.w  #12,d2
    blt.w   .PBSetRoot
    subi.w  #12,d2
    bra.w   .PBMod12
.PBSetRoot:
    move.w  d2,RAM_KEY_ROOT
.PBDone:
    rts

LoadTrackMeta:
    moveq   #ALBUM_COUNT,d0
    beq.w   .NoAlbMeta
    move.w  RAM_TRACK_IDX,d0
    mulu.w  #70,d0              ; 70 bytes per AlbumTable entry (8 hdr + 30 title + 32 sub)
    lea     AlbumTable,a0
    adda.w  d0,a0
    clr.w   d1
    move.b  1(a0),d1            ; Associated 12-tone scale index
    move.w  d1,RAM_SCALE_IDX
    move.b  2(a0),d1            ; Associated CRAM palette index
    move.w  d1,RAM_PAL_IDX
    bsr.w   ApplyPalette
.NoAlbMeta:
    rts

StartAlbumTrack:
    moveq   #ALBUM_COUNT,d0
    beq.w   .NoAlbStart
    bsr.w   StopAlbum
    bsr.w   LoadTrackMeta
    move.w  RAM_TRACK_IDX,d0
    mulu.w  #70,d0
    lea     AlbumTable,a0
    adda.w  d0,a0
    ; Load Ch1 (Lead 1) & Ch2 (Detuned Twin-Lead) on YM2612 Bank 0
    clr.w   d0
    move.b  3(a0),d0            ; p1 = Lead patch
    moveq   #0,d1               ; Bank 0 Ch 1
    bsr.w   LoadFMPatch0
    clr.w   d0
    move.b  3(a0),d0            ; p1 = Twin-Lead patch
    moveq   #1,d1               ; Bank 0 Ch 2
    bsr.w   LoadFMPatch0
    ; Load Ch3 (Rhythm Guitar / Brass / Organ) on YM2612 Bank 0
    clr.w   d0
    move.b  4(a0),d0            ; p2 = Rhythm patch
    moveq   #2,d1               ; Bank 0 Ch 3
    bsr.w   LoadFMPatch0
    ; Load Ch4 (Slap/Pick Bass) & Ch5 (Sub-Octave Moog) on YM2612 Bank 1
    clr.w   d0
    move.b  5(a0),d0            ; p3 = Bass patch
    moveq   #0,d1               ; Bank 1 Ch 4
    bsr.w   LoadFMPatch1
    moveq   #9,d0               ; Patch 9 = Sub-Octave Moog Bass
    moveq   #1,d1               ; Bank 1 Ch 5
    bsr.w   LoadFMPatch1
    ; Enable YM2612 Ch6 8-Bit PCM DAC output ($2B = $80)
    move.b  #$2B,d0
    move.b  #$80,d1
    bsr.w   YMWrite0
    move.w  RAM_TRACK_IDX,d0
    lsl.w   #2,d0
    lea     AlbumPtrs,a0
    move.l  (a0,d0.w),RAM_SONG_PTR
    clr.w   RAM_SONG_STEP
    move.w  #1,RAM_TICK_CNT
    move.w  #1,RAM_PLAYING
.NoAlbStart:
    rts

StopAlbum:
    clr.w   RAM_PLAYING
    move.l  #$FFFFFFFF,RAM_SLIDE_CUR
    move.l  #$FFFFFFFF,RAM_SLIDE_CUR+4
    move.w  #$FFFF,RAM_SLIDE_CUR+8
    clr.w   RAM_ACTIVE_MASK
    clr.l   RAM_DAC_PTR
    clr.w   RAM_DAC_REM
    move.w  #$FFFF,RAM_LEAD_PC
    ; Key Off all 5 FM melody/rhythm/bass channels (Bank 0: 0,1,2 | Bank 1: 4,5)
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.b  #$01,d1
    bsr.w   YMWrite0
    move.b  #$02,d1
    bsr.w   YMWrite0
    move.b  #$04,d1
    bsr.w   YMWrite0
    move.b  #$05,d1
    bsr.w   YMWrite0
    bsr.w   SilencePSG
    rts

TickAlbumPlayer:
    subq.w  #1,RAM_TICK_CNT
    bgt.w   .TickDone
    movea.l RAM_SONG_PTR,a1
    clr.w   d7
.EvLoop:
    clr.w   d0
    move.b  (a1)+,d0
    bpl.w   .EvWait
    cmpi.b  #$FF,d0
    beq.w   .EvEndTrack
    cmpi.b  #$A0,d0
    beq.w   .EvDrum
    cmpi.b  #$90,d0
    bge.w   .EvNoteOff
    andi.w  #$0007,d0
    clr.w   d4
    move.b  (a1)+,d4
    clr.w   d1
    move.b  (a1)+,d1
    cmpi.w  #3,d0
    bge.w   .EvBassOn
    move.w  d0,-(sp)
    move.w  RAM_TRACK_IDX,d0
    mulu.w  #70,d0
    lea     AlbumTable,a0
    adda.w  d0,a0
    move.b  3(a0),d0
    cmpi.w  #2,(sp)
    bne.w   .ChkTLP
    move.b  4(a0),d0
.ChkTLP:
    cmpi.b  #128,d0
    bcc.w   .SkipTLWrite
    move.b  #$4C,d0
    add.b   1(sp),d0
    bsr.w   YMWrite0
    move.b  #$44,d0
    add.b   1(sp),d0
    bsr.w   YMWrite0
.SkipTLWrite:
    move.w  (sp)+,d5
    clr.w   d6
    tst.w   d5
    bne.w   .EvFmTr
    moveq   #1,d6
.EvFmTr:
    clr.w   d7
    cmpi.w  #1,d5
    bne.w   .EvFmGo
    moveq   #6,d7
.EvFmGo:
    bsr.w   TriggerFMNote0
    moveq   #1,d7
    bra.w   .EvLoop
.EvBassOn:
    bsr.w   TriggerBassPair1
    moveq   #1,d7
    bra.w   .EvLoop
.EvNoteOff:
    andi.w  #$0007,d0
    clr.w   RAM_ACTIVE_MASK
    tst.w   d0
    bne.w   .EvOffKeepLead
    move.w  #$FFFF,RAM_LEAD_PC
.EvOffKeepLead:
    move.b  #255,d4
    cmpi.w  #3,d0
    bge.w   .EvBassOff
    move.w  d0,d5
    clr.w   d6
    tst.w   d5
    bne.w   .EvFmOffGo
    moveq   #1,d6
.EvFmOffGo:
    bsr.w   TriggerFMNote0
    moveq   #1,d7
    bra.w   .EvLoop
.EvBassOff:
    bsr.w   TriggerBassPair1
    moveq   #1,d7
    bra.w   .EvLoop
.EvDrum:
    clr.w   d4
    move.b  (a1)+,d4
    bsr.w   StartDACDrum
    bra.w   .EvLoop
.EvWait:
    bne.w   .EvSaveWait
    moveq   #1,d0
.EvSaveWait:
    move.w  d0,RAM_TICK_CNT
    move.l  a1,RAM_SONG_PTR
    tst.w   d7
    beq.w   .TickDone
    bsr.w   DrawScreen
    bra.w   .TickDone
.EvEndTrack:
    move.w  RAM_TRACK_IDX,d0
    lsl.w   #2,d0
    lea     AlbumPtrs,a0
    move.l  (a0,d0.w),RAM_SONG_PTR
    move.w  #1,RAM_TICK_CNT
    clr.w   RAM_ACTIVE_MASK
    move.w  #$FFFF,RAM_LEAD_PC
    bsr.w   DrawScreen
.TickDone:
    rts

UpdatePSGArp:
    tst.w   RAM_LEAD_PC
    bmi.w   .MuteP2
    move.w  RAM_ARP_PHASE,d0
    addq.w  #1,d0
    cmpi.w  #6,d0
    blt.w   .ArpOK
    clr.w   d0
.ArpOK:
    move.w  d0,RAM_ARP_PHASE
    lsr.w   #1,d0
    add.w   d0,d0
    lea     RAM_SLIDE_CUR,a2
    move.w  (a2,d0.w),d4
    bmi.w   .MuteP2
    lsr.w   #4,d4
.ArpM12:
    cmpi.w  #12,d4
    blt.w   .ArpPC
    subi.w  #12,d4
    bra.w   .ArpM12
.ArpPC:
    lea     PSGToneTables(pc),a5
    move.w  RAM_TUNING_IDX,d1
    mulu.w  #24,d1
    adda.w  d1,a5
    add.w   d4,d4
    move.w  (a5,d4.w),d3
    ; Keep PSG Ch2 in warm mid-high octave
    move.b  d3,d1
    andi.b  #$0F,d1
    ori.b   #$C0,d1
    move.b  d1,PSG_PORT
    lsr.w   #4,d3
    andi.b  #$3F,d3
    move.b  d3,PSG_PORT
    move.b  #$DD,PSG_PORT         ; Subtle PSG Ch2 harmonic sheen
    rts
.MuteP2:
    move.b  #$DF,PSG_PORT
    rts

UpdatePitchSlides:
    lea     RAM_SLIDE_CUR,a2
    lea     RAM_SLIDE_TGT,a3
    lea     RAM_SLIDE_DET,a4
    moveq   #0,d6
.SlideLoop:
    move.w  (a2,d6.w),d4
    bmi.w   .NextSlide
    move.w  (a3,d6.w),d5
    bmi.w   .NextSlide
    cmp.w   d4,d5
    beq.w   .NextSlide
    sub.w   d4,d5
    move.w  d5,d0
    bpl.w   .AbsOK
    neg.w   d0
.AbsOK:
    cmpi.w  #48,d0              ; >= 3 semitones: snap cleanly (no siren sweep)
    blt.w   .DoGlide
    move.w  (a3,d6.w),d4
    bra.w   .WritePitch
.DoGlide:
    asr.w   #2,d5
    bne.w   .ApplyDelta
    move.w  (a3,d6.w),d4
    bra.w   .WritePitch
.ApplyDelta:
    add.w   d5,d4
.WritePitch:
    move.w  d4,(a2,d6.w)
    move.w  (a4,d6.w),d7
    move.w  d6,d5
    lsr.w   #1,d5
    bsr.w   WriteVoicePitch
.NextSlide:
    addq.w  #2,d6
    cmpi.w  #10,d6
    blt.w   .SlideLoop
    tst.w   RAM_PLAYING
    bne.w   .SlDone
    bsr.w   UpdateLivePSGLayer    ; Track [LEGA] portamento pitch slides on PSG
.SlDone:
    rts

WriteVoicePitch:
    cmpi.w  #3,d5
    bge.w   .WvpNoB
    tst.w   RAM_PLAYING
    bne.w   .WvpNoB
    add.w   RAM_BEND_OFFSET,d4
    bpl.w   .WvpNoB
    clr.w   d4
.WvpNoB:
    move.w  d4,d0
    lsr.w   #4,d0
    move.w  d4,d1
    andi.w  #$000F,d1
    clr.w   d2
.BlkLp:
    cmpi.w  #12,d0
    blt.w   .GotBlk
    subi.w  #12,d0
    addq.w  #1,d2
    bra.w   .BlkLp
.GotBlk:
    cmpi.w  #7,d2
    ble.w   .BlkMaxOK
    moveq   #7,d2
.BlkMaxOK:
    lea     FNumTables(pc),a5
    move.w  d1,-(sp)
    move.w  RAM_TUNING_IDX,d1
    mulu.w  #26,d1
    adda.w  d1,a5
    move.w  (sp)+,d1
    add.w   d0,d0
    move.w  (a5,d0.w),d3
    move.w  2(a5,d0.w),d0
    sub.w   d3,d0
    mulu.w  d1,d0
    lsr.w   #4,d0
    add.w   d0,d3
    add.w   d7,d3
    nop
    lsl.w   #3,d2
    move.w  d3,d1
    lsr.w   #8,d1
    or.b    d2,d1
    cmpi.w  #3,d5
    bge.w   .Bank1Pitch
    move.b  #$A4,d0
    add.b   d5,d0
    bsr.w   YMWrite0
    move.b  #$A0,d0
    add.b   d5,d0
    move.b  d3,d1
    bsr.w   YMWrite0
    rts
.Bank1Pitch:
    subq.w  #3,d5
    move.b  #$A4,d0
    add.b   d5,d0
    bsr.w   YMWrite1
    move.b  #$A0,d0
    add.b   d5,d0
    move.b  d3,d1
    bsr.w   YMWrite1
    rts

TriggerFMNote0:
    cmpi.b  #254,d4
    beq.w   .TFM0Done
    move.w  d5,d0
    add.w   d0,d0
    lea     RAM_SLIDE_CUR,a2
    lea     RAM_SLIDE_TGT,a3
    lea     RAM_SLIDE_DET,a4
    cmpi.b  #255,d4
    bne.w   .NotRest0
    move.w  #$FFFF,(a2,d0.w)
    move.w  #$FFFF,(a3,d0.w)
    move.b  #$28,d0
    move.b  d5,d1
    bsr.w   YMWrite0
    tst.w   d6
    beq.w   .TFM0Done
    move.b  #$9F,PSG_PORT
    bra.w   .TFM0Done
.NotRest0:
    move.w  RAM_KEY_ROOT,d1
    lea     RootShifts(pc),a5
    clr.w   d2
    move.b  (a5,d1.w),d2
    add.w   d2,d4
    move.w  d4,d1
    addi.w  #5,d1
.Mod12_0:
    cmpi.w  #12,d1
    blt.w   .GotPC0
    subi.w  #12,d1
    bra.w   .Mod12_0
.GotPC0:
    move.w  RAM_ACTIVE_MASK,d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    tst.w   d6
    beq.w   .SetTarget0
    move.w  d1,RAM_LEAD_PC
.SetTarget0:
    move.w  d4,d3
    ; Exact unison pitch mapping (semi = MIDI - 24 -> C1..C8)
    lsl.w   #4,d3
    move.w  d7,(a4,d0.w)
    move.w  d3,(a3,d0.w)
    move.w  d3,(a2,d0.w)
    move.w  d0,-(sp)
    move.b  #$28,d0
    move.b  d5,d1
    bsr.w   YMWrite0
    move.w  (sp)+,d0
    move.w  d3,d4
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    or.b    d5,d1
    bsr.w   YMWrite0
.TFM0Done:
    rts

TriggerBassPair1:
    cmpi.b  #254,d4
    beq.w   .BassDone
    lea     RAM_SLIDE_CUR,a2
    lea     RAM_SLIDE_TGT,a3
    lea     RAM_SLIDE_DET,a4
    cmpi.b  #255,d4
    bne.w   .NotBassRest
    move.w  #$FFFF,6(a2)
    move.w  #$FFFF,6(a3)
    move.w  #$FFFF,8(a2)
    move.w  #$FFFF,8(a3)
    move.b  #$28,d0
    move.b  #$04,d1
    bsr.w   YMWrite0
    move.b  #$28,d0
    move.b  #$05,d1
    bsr.w   YMWrite0
    bra.w   .BassDone
.NotBassRest:
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts(pc),a5
    clr.w   d1
    move.b  (a5,d0.w),d1
    add.w   d1,d4
    move.w  d4,d0
    addi.w  #5,d0
.BMod12:
    cmpi.w  #12,d0
    blt.w   .BGotPC
    subi.w  #12,d0
    bra.w   .BMod12
.BGotPC:
    move.w  RAM_ACTIVE_MASK,d1
    bset    d0,d1
    move.w  d1,RAM_ACTIVE_MASK
    move.w  d4,d3
    addi.w  #0,d3               ; True sub-bass range (C1..C5)
    lsl.w   #4,d3
    move.w  d3,d6
    subi.w  #192,d6
    bpl.w   .SubBlkOK
    clr.w   d6
.SubBlkOK:
    clr.w   6(a4)
    move.w  #2,8(a4)
    move.w  d3,6(a3)
    move.w  d6,8(a3)
    move.b  #$28,d0
    move.b  #$04,d1
    bsr.w   YMWrite0
    move.b  #$28,d0
    move.b  #$05,d1
    bsr.w   YMWrite0
    move.w  d3,6(a2)
    move.w  d6,8(a2)
    move.w  d3,d4
    moveq   #3,d5
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.w  d6,d4
    moveq   #4,d5
    moveq   #2,d7
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F4,d1
    bsr.w   YMWrite0
    move.b  #$28,d0
    move.b  #$F5,d1
    bsr.w   YMWrite0
.BassDone:
    rts

StartDACDrum:
    ; Non-blocking drum trigger: 808 PCM Kick/Snare on Ch6 DAC, subtle crisp hat ONLY on d4==3
    move.b  #$FF,PSG_PORT         ; Always mute PSG noise first so hiss never bleeds
    tst.w   d4
    beq.w   .ArmDone
    cmpi.w  #3,d4
    bne.w   .NotHat
    move.b  #$E4,PSG_PORT         ; Short crisp closed hi-hat tick
    move.b  #$FB,PSG_PORT
    bra.w   .ArmDone
.NotHat:
    lea     DACKickPCM(pc),a2
    cmpi.w  #1,d4
    beq.w   .SetPtr
    move.b  #$E5,PSG_PORT
    move.b  #$F6,PSG_PORT
    lea     DACSnarePCM(pc),a2
.SetPtr:
    move.l  a2,RAM_DAC_PTR
    move.w  #1024,RAM_DAC_REM     ; 1024-byte (65ms @ 15.7kHz) 808 kick/snare
.ArmDone:
    rts

; ----------------------------------------------------------------------------
; SECTION 4: SCALE AUDITIONER, DUAL-BANK YM2612 WRITERS & 12-PATCH FM BANK
; ----------------------------------------------------------------------------
PlayScale:
    bsr.w   StopAlbum
    move.b  #$2B,d0
    move.b  #$00,d1             ; Disable DAC mode for Scale audition
    bsr.w   YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch0
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0
    lea     ScaleTable(pc),a0
    adda.w  d0,a0
    move.w  (a0),d5
    lea     RAM_NOTE_BUF,a4
    clr.w   d7
    moveq   #0,d6
.BuildAsc:
    btst    d6,d5
    beq.w   .NextAsc
    move.b  d6,(a4,d7.w)
    addq.w  #1,d7
.NextAsc:
    addq.w  #1,d6
    cmpi.w  #12,d6
    blt.w   .BuildAsc
    move.b  #12,(a4,d7.w)
    addq.w  #1,d7
    move.w  d7,d6
    subq.w  #2,d6
.BuildDesc:
    bmi.w   .BuildDone
    move.b  (a4,d6.w),(a4,d7.w)
    addq.w  #1,d7
    subq.w  #1,d6
    bra.w   .BuildDesc
.BuildDone:
    move.w  d7,RAM_NOTE_CNT
    clr.w   d6
.PlayStep:
    cmp.w   RAM_NOTE_CNT,d6
    bge.w   .PlayFinish
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    clr.w   d4
    move.b  (a4,d6.w),d4
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts(pc),a0
    clr.w   d1
    move.b  (a0,d0.w),d1
    add.w   d1,d4
    move.w  #4,d2
    cmpi.w  #12,d4
    blt.w   .OctOK
    subi.w  #12,d4
    addq.w  #1,d2
.OctOK:
    lea     FNumTables(pc),a0
    move.w  RAM_TUNING_IDX,d1
    mulu.w  #26,d1
    adda.w  d1,a0
    add.w   d4,d4
    move.w  (a0,d4.w),d3
    lsl.w   #3,d2
    move.w  d3,d1
    lsr.w   #8,d1
    or.b    d2,d1
    move.b  #$A4,d0
    bsr.w   YMWrite0
    move.b  #$A0,d0
    move.b  d3,d1
    bsr.w   YMWrite0
    move.b  #$28,d0
    move.b  #$F0,d1
    bsr.w   YMWrite0
    clr.w   d0
    move.b  (a4,d6.w),d0
    cmpi.w  #12,d0
    blt.w   .LitOK
    subi.w  #12,d0
.LitOK:
    move.w  d0,RAM_LEAD_PC
    move.w  d6,-(sp)
    bsr.w   DrawScreen
    move.w  (sp)+,d6
    lea     RAM_NOTE_BUF,a4
    moveq   #10,d7
.HoldFrame:
    bsr.w   WaitVBlankAndPumpDAC
    bsr.w   ReadJoypad
    tst.w   RAM_PAD_NEW
    bne.w   .PlayAbort
    dbf     d7,.HoldFrame
    addq.w  #1,d6
    bra.w   .PlayStep
.PlayAbort:
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.w  #$FFFF,RAM_LEAD_PC
    rts
.PlayFinish:
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.w  #$FFFF,RAM_LEAD_PC
    rts

InitYM2612:
    move.b  #$22,d0
    move.b  #$0B,d1             ; Hardware LFO vibrato (~5.5 Hz)
    bsr.w   YMWrite0
    move.b  #$27,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    moveq   #0,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch0
    rts

LoadFMPatch0:
    move.w  d1,d4
    mulu.w  #26,d0
    lea     FMPatchBank(pc),a0
    adda.w  d0,a0
    lea     FMRegOffsets(pc),a1
    moveq   #23,d2
.Reg0Loop:
    move.b  (a1)+,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    bsr.w   YMWrite0
    dbf     d2,.Reg0Loop
    move.b  #$B0,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    bsr.w   YMWrite0
    move.b  #$B4,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    cmpi.b  #1,d4
    bne.w   .Pan0OK
    andi.b  #$7F,d1
.Pan0OK:
    bsr.w   YMWrite0
    rts

LoadFMPatch1:
    move.w  d1,d4
    mulu.w  #26,d0
    lea     FMPatchBank(pc),a0
    adda.w  d0,a0
    lea     FMRegOffsets(pc),a1
    moveq   #23,d2
.Reg1Loop:
    move.b  (a1)+,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    bsr.w   YMWrite1
    dbf     d2,.Reg1Loop
    move.b  #$B0,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    bsr.w   YMWrite1
    move.b  #$B4,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    bsr.w   YMWrite1
    rts

YMWrite0:
    btst    #7,YM_A0
    bne.w   YMWrite0
    move.b  d0,YM_A0
    nop
    nop
    move.b  d1,YM_D0
.Wait0:
    btst    #7,YM_A0
    bne.w   .Wait0
    rts

YMWrite1:
    btst    #7,YM_A0
    bne.w   YMWrite1
    move.b  d0,YM_A1
    nop
    nop
    move.b  d1,YM_D1
.Wait1:
    btst    #7,YM_A0
    bne.w   .Wait1
    rts

SilencePSG:
    move.b  #$9F,PSG_PORT
    move.b  #$BF,PSG_PORT
    move.b  #$DF,PSG_PORT
    move.b  #$FF,PSG_PORT
    rts

; YM2612 4-Operator Register Map (26 bytes per patch: 24 op regs + $B0 Algo/FB + $B4 Stereo/LFO)
FMRegOffsets:
    dc.b $30,$34,$38,$3C,$40,$44,$48,$4C,$50,$54,$58,$5C
    dc.b $60,$64,$68,$6C,$70,$74,$78,$7C,$80,$84,$88,$8C

FMPatchBank:
    ; Patch 0: Thunder Force IV High-Gain Shred Lead Guitar (Algo 2, FB 7, Singing Sustain)
    dc.b $71,$32,$01,$01,$16,$0E,$1A,$00,$5F,$5F,$5F,$5F
    dc.b $04,$03,$02,$02,$01,$01,$01,$01,$57,$57,$57,$67,$3A,$C0
    ; Patch 1: Yngwie / Baroque Scalloped Harpsichord Pluck (Algo 4, FB 6)
    dc.b $71,$32,$01,$01,$19,$16,$1D,$00,$5F,$5F,$5F,$5F
    dc.b $08,$07,$05,$06,$03,$02,$02,$03,$47,$47,$47,$57,$34,$C0
    ; Patch 2: 1986 Judas Priest / Outrun Detuned Synth-Brass (Algo 2, FB 6, LFO)
    dc.b $71,$31,$02,$01,$1A,$15,$14,$02,$9A,$96,$94,$98
    dc.b $04,$03,$03,$02,$01,$01,$01,$01,$56,$56,$56,$66,$32,$C9
    ; Patch 3: 1990s West Coast G-Funk Singing Sine-Whistle (Algo 7, FB 2, LFO)
    dc.b $02,$04,$01,$02,$18,$1C,$28,$02,$16,$14,$1F,$18
    dc.b $02,$02,$01,$01,$01,$01,$01,$01,$66,$66,$66,$76,$17,$CA
    ; Patch 4: Slap & Pick Punchy FM Bass (Algo 2, FB 6)
    dc.b $01,$02,$01,$01,$12,$18,$16,$00,$9F,$9F,$9F,$9F
    dc.b $08,$06,$05,$04,$02,$02,$01,$02,$57,$57,$57,$67,$32,$C0
    ; Patch 5: 1988 MJ Moonwalker / Dio Expressive Vox-Clav (Algo 4, FB 5, LFO)
    dc.b $72,$33,$01,$01,$18,$14,$1A,$02,$5F,$5F,$5F,$5F
    dc.b $05,$04,$03,$03,$02,$02,$01,$02,$57,$57,$57,$67,$2C,$C9
    ; Patch 6: Cathedral Pipe Organ / Analog Harmonic Stack (Algo 7, FB 4)
    dc.b $01,$02,$03,$04,$0E,$10,$14,$0A,$15,$15,$15,$15
    dc.b $01,$01,$01,$01,$01,$01,$01,$01,$76,$76,$76,$76,$27,$C0
    ; Patch 7: Clean Chorus Nylon Arpeggio Guitar (Algo 4, FB 3)
    dc.b $71,$32,$01,$01,$20,$22,$1E,$04,$5F,$5F,$5F,$5F
    dc.b $08,$07,$06,$06,$03,$02,$02,$03,$47,$47,$47,$57,$1C,$C0
    ; Patch 8: Palm-Muted Heavy Rhythm Chug Guitar (Algo 3, FB 7)
    dc.b $71,$31,$01,$01,$15,$13,$19,$02,$9F,$9F,$9F,$9F
    dc.b $0A,$09,$08,$08,$04,$03,$03,$04,$47,$47,$47,$57,$3B,$C0
    ; Patch 9: Sub-Octave Moog Bass Weight (Algo 1, FB 5)
    dc.b $01,$01,$01,$01,$16,$1A,$1E,$00,$9F,$9F,$9F,$9F
    dc.b $06,$05,$04,$03,$02,$02,$01,$02,$67,$67,$67,$77,$29,$C0
    ; Patch 10: FM Tubular Bell / Metallic Chime (Algo 5, FB 4)
    dc.b $03,$07,$01,$02,$16,$1A,$1E,$04,$5F,$5F,$5F,$5F
    dc.b $07,$06,$05,$05,$03,$02,$02,$03,$47,$47,$47,$57,$25,$C0
    ; Patch 11: 1980s Poly-Synth Strings Ensemble (Algo 6, FB 4, LFO)
    dc.b $01,$02,$01,$02,$14,$16,$18,$06,$12,$12,$12,$12
    dc.b $02,$02,$02,$02,$01,$01,$01,$01,$66,$66,$66,$66,$26,$C9

    ; Patch 12: Pinch-Harmonic Metal Squeal Lead
    dc.b $72,$34,$01,$01,$14,$0C,$18,$00,$5F,$5F,$5F,$5F
    dc.b $03,$02,$02,$01,$01,$01,$01,$01,$57,$57,$57,$67,$3A,$C9
    ; Patch 13: Fretless Singing Fusion Bass
    dc.b $01,$02,$01,$01,$18,$1C,$1A,$02,$5F,$5F,$5F,$5F
    dc.b $05,$04,$03,$03,$02,$02,$01,$02,$57,$57,$57,$67,$24,$C9
    ; Patch 14: 12-String Acoustic Steel Guitar
    dc.b $71,$32,$01,$02,$1C,$1E,$1A,$04,$9F,$9F,$9F,$9F
    dc.b $09,$08,$07,$07,$03,$03,$02,$03,$47,$47,$47,$57,$2C,$C0
    ; Patch 15: Gothic Cathedral Choir Pad
    dc.b $01,$02,$01,$02,$16,$18,$1A,$08,$10,$10,$10,$10
    dc.b $02,$02,$02,$02,$01,$01,$01,$01,$66,$66,$66,$66,$1F,$CA
    ; Patch 16: Funk Clavinet Bite
    dc.b $71,$33,$01,$01,$1A,$16,$1E,$02,$9F,$9F,$9F,$9F
    dc.b $0B,$09,$08,$08,$04,$03,$03,$04,$47,$47,$47,$57,$33,$C0
    ; Patch 17: Resonant Acid Synth Lead
    dc.b $71,$31,$02,$01,$12,$10,$16,$02,$9F,$9F,$9F,$9F
    dc.b $06,$05,$04,$04,$02,$02,$01,$02,$57,$57,$57,$67,$3A,$C0
    ; Patch 18: Celesta / Crystal Glockenspiel
    dc.b $04,$08,$01,$02,$1A,$1E,$22,$06,$9F,$9F,$9F,$9F
    dc.b $08,$07,$06,$06,$03,$03,$02,$03,$47,$47,$47,$57,$15,$C0
    ; Patch 19: Orchestral Horn Section Stab
    dc.b $71,$31,$01,$01,$18,$14,$16,$04,$5F,$5F,$5F,$5F
    dc.b $04,$03,$03,$02,$01,$01,$01,$01,$56,$56,$56,$66,$2A,$C0
    ; Patch 20: Heavy Doom Fuzz Guitar
    dc.b $71,$31,$01,$01,$10,$12,$14,$00,$5F,$5F,$5F,$5F
    dc.b $05,$04,$03,$03,$02,$02,$01,$02,$57,$57,$57,$67,$39,$C0
    ; Patch 21: Sharp Metallic Pick Bass
    dc.b $01,$03,$01,$01,$14,$18,$1C,$00,$9F,$9F,$9F,$9F
    dc.b $09,$07,$06,$05,$03,$02,$02,$03,$57,$57,$57,$67,$33,$C0
    ; Patch 22: Warm Analog Electric Piano
    dc.b $01,$02,$01,$01,$1C,$20,$1E,$04,$5F,$5F,$5F,$5F
    dc.b $06,$05,$04,$04,$02,$02,$01,$02,$47,$47,$47,$57,$1C,$C9
    ; Patch 23: Bright Euro-Synth Pluck
    dc.b $71,$32,$02,$01,$18,$1A,$1C,$02,$9F,$9F,$9F,$9F
    dc.b $0A,$08,$07,$07,$04,$03,$03,$04,$47,$47,$47,$57,$2D,$C0
    ; Patch 24: Japanese Koto Pluck (Algo 4, FB 6, Crisp String Snap)
    dc.b $71,$34,$01,$02,$18,$15,$1C,$00,$9F,$9F,$9F,$9F
    dc.b $0A,$08,$06,$07,$04,$03,$02,$04,$47,$47,$47,$57,$34,$C0
    ; Patch 25: 1980s FM Marimba (Algo 5, FB 3, Woody Mallet)
    dc.b $04,$01,$01,$03,$1C,$22,$24,$04,$9F,$9F,$9F,$9F
    dc.b $0C,$0A,$08,$09,$04,$03,$03,$04,$47,$47,$47,$57,$1D,$C0
    ; Patch 26: Oberheim Warm Brass Pad (Algo 6, FB 5, LFO)
    dc.b $71,$31,$01,$02,$16,$18,$18,$04,$14,$14,$14,$14
    dc.b $03,$02,$02,$02,$01,$01,$01,$01,$66,$66,$66,$66,$2E,$C9
    ; Patch 27: Talkbox / Vocal Formant Funk Lead (Algo 3, FB 7, LFO)
    dc.b $72,$33,$02,$01,$14,$12,$18,$00,$5F,$5F,$5F,$5F
    dc.b $05,$04,$03,$02,$01,$01,$01,$01,$57,$57,$57,$67,$3B,$C9
    ; Patch 28: 808 Sub-Bass Pure Sine Weight (Algo 7, FB 2)
    dc.b $01,$01,$02,$01,$24,$28,$2C,$00,$9F,$9F,$9F,$9F
    dc.b $08,$07,$06,$02,$03,$02,$02,$01,$67,$67,$67,$77,$17,$C0
    ; Patch 29: Gated 1980s Synth Stab (Algo 2, FB 6)
    dc.b $71,$32,$02,$01,$16,$14,$18,$00,$9F,$9F,$9F,$9F
    dc.b $08,$07,$06,$05,$02,$02,$01,$02,$57,$57,$57,$67,$32,$C0
    ; Patch 30: Crystal Music Box (Algo 5, FB 3)
    dc.b $08,$04,$01,$02,$1E,$22,$26,$06,$9F,$9F,$9F,$9F
    dc.b $09,$08,$07,$06,$03,$03,$02,$03,$47,$47,$47,$57,$15,$C0
    ; Patch 31: Overdriven Hammond B3 Organ (Algo 7, FB 6, LFO)
    dc.b $01,$02,$03,$06,$10,$12,$14,$06,$1F,$1F,$1F,$1F
    dc.b $01,$01,$01,$01,$01,$01,$01,$01,$77,$77,$77,$77,$37,$C9
    ; No external .wopn bank loaded: INST 128..255 remapped to CC0 bank (0..31)
FNumTables:
    ; 0: A=440 Hz Standard Concert Pitch
    dc.w 644,681,722,765,810,858,910,964,1021,1081,1146,1214,1288
    ; 1: A=432 Hz Verdi / Sabbath Warm Pitch (-31.8 cents)
    dc.w 632,669,709,751,796,843,893,946,1003,1062,1125,1192,1265
    ; 2: A=444 Hz Bright European Concert Pitch (+15.7 cents)
    dc.w 650,688,729,772,818,866,918,973,1030,1091,1156,1225,1300
    ; 3: A=415 Hz Historical Baroque Pitch (-100 cents)
    dc.w 608,644,681,722,765,810,858,910,964,1021,1081,1146,1216
PSGToneTables:
    ; 0: A=440 Hz
    dc.w 319,301,284,268,253,239,225,213,201,190,179,169
    ; 1: A=432 Hz
    dc.w 325,307,289,273,258,243,230,217,205,193,182,172
    ; 2: A=444 Hz
    dc.w 316,298,282,266,251,237,223,211,199,188,177,167
    ; 3: A=415 Hz
    dc.w 338,319,301,284,268,253,239,225,213,201,190,179

; ----------------------------------------------------------------------------
; SECTION 5: 8-BIT PCM DRUM SAMPLE DATA (256 BYTES EACH -> YM2612 $2A)
; ----------------------------------------------------------------------------
DACKickPCM:
    dc.b $80,$88,$91,$99,$A1,$A9,$B1,$B8,$BF,$C6,$CC,$D2,$D8,$DD,$E1,$E5
    dc.b $E9,$EC,$EF,$F1,$F3,$F4,$F4,$F5,$F4,$F4,$F2,$F1,$EF,$EC,$E9,$E6
    dc.b $E3,$DF,$DB,$D6,$D1,$CC,$C7,$C2,$BC,$B6,$B1,$AB,$A5,$9E,$98,$92
    dc.b $8C,$86,$7F,$79,$73,$6D,$68,$62,$5C,$57,$52,$4C,$48,$43,$3E,$3A
    dc.b $36,$32,$2E,$2B,$28,$25,$22,$20,$1E,$1C,$1A,$19,$18,$17,$16,$16
    dc.b $16,$16,$16,$17,$17,$18,$1A,$1B,$1D,$1E,$20,$22,$25,$27,$2A,$2C
    dc.b $2F,$32,$35,$38,$3C,$3F,$43,$46,$4A,$4E,$51,$55,$59,$5D,$61,$64
    dc.b $68,$6C,$70,$74,$78,$7C,$80,$83,$87,$8B,$8F,$92,$96,$99,$9D,$A0
    dc.b $A3,$A6,$AA,$AD,$B0,$B2,$B5,$B8,$BB,$BD,$BF,$C2,$C4,$C6,$C8,$CA
    dc.b $CC,$CD,$CF,$D1,$D2,$D3,$D4,$D5,$D6,$D7,$D8,$D9,$D9,$DA,$DA,$DA
    dc.b $DB,$DB,$DB,$DB,$DB,$DA,$DA,$DA,$D9,$D9,$D8,$D7,$D7,$D6,$D5,$D4
    dc.b $D3,$D2,$D0,$CF,$CE,$CD,$CB,$CA,$C8,$C7,$C5,$C4,$C2,$C0,$BF,$BD
    dc.b $BB,$B9,$B8,$B6,$B4,$B2,$B0,$AE,$AC,$AA,$A8,$A6,$A4,$A2,$A0,$9E
    dc.b $9C,$9A,$98,$96,$94,$92,$90,$8E,$8C,$8A,$89,$87,$85,$83,$81,$7F
    dc.b $7D,$7B,$79,$77,$76,$74,$72,$70,$6F,$6D,$6B,$6A,$68,$66,$65,$63
    dc.b $62,$60,$5F,$5D,$5C,$5A,$59,$58,$56,$55,$54,$53,$51,$50,$4F,$4E
    dc.b $4D,$4C,$4B,$4A,$49,$48,$47,$46,$45,$44,$44,$43,$42,$41,$41,$40
    dc.b $3F,$3F,$3E,$3E,$3D,$3D,$3C,$3C,$3B,$3B,$3B,$3A,$3A,$3A,$39,$39
    dc.b $39,$39,$39,$38,$38,$38,$38,$38,$38,$38,$38,$38,$38,$38,$38,$38
    dc.b $38,$39,$39,$39,$39,$39,$3A,$3A,$3A,$3A,$3B,$3B,$3B,$3C,$3C,$3C
    dc.b $3D,$3D,$3E,$3E,$3F,$3F,$3F,$40,$40,$41,$41,$42,$43,$43,$44,$44
    dc.b $45,$45,$46,$47,$47,$48,$48,$49,$4A,$4A,$4B,$4C,$4C,$4D,$4E,$4E
    dc.b $4F,$50,$50,$51,$52,$53,$53,$54,$55,$56,$56,$57,$58,$58,$59,$5A
    dc.b $5B,$5B,$5C,$5D,$5E,$5E,$5F,$60,$61,$62,$62,$63,$64,$65,$65,$66
    dc.b $67,$68,$68,$69,$6A,$6B,$6B,$6C,$6D,$6E,$6E,$6F,$70,$71,$71,$72
    dc.b $73,$74,$74,$75,$76,$77,$77,$78,$79,$7A,$7A,$7B,$7C,$7C,$7D,$7E
    dc.b $7E,$7F,$80,$81,$81,$82,$83,$83,$84,$85,$85,$86,$86,$87,$88,$88
    dc.b $89,$8A,$8A,$8B,$8B,$8C,$8D,$8D,$8E,$8E,$8F,$90,$90,$91,$91,$92
    dc.b $92,$93,$93,$94,$94,$95,$96,$96,$97,$97,$98,$98,$99,$99,$99,$9A
    dc.b $9A,$9B,$9B,$9C,$9C,$9D,$9D,$9D,$9E,$9E,$9F,$9F,$9F,$A0,$A0,$A1
    dc.b $A1,$A1,$A2,$A2,$A2,$A3,$A3,$A3,$A4,$A4,$A4,$A5,$A5,$A5,$A6,$A6
    dc.b $A6,$A6,$A7,$A7,$A7,$A7,$A8,$A8,$A8,$A8,$A9,$A9,$A9,$A9,$A9,$AA
    dc.b $AA,$AA,$AA,$AA,$AA,$AB,$AB,$AB,$AB,$AB,$AB,$AB,$AC,$AC,$AC,$AC
    dc.b $AC,$AC,$AC,$AC,$AC,$AC,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD
    dc.b $AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD
    dc.b $AD,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AB,$AB,$AB,$AB
    dc.b $AB,$AB,$AB,$AA,$AA,$AA,$AA,$AA,$AA,$AA,$A9,$A9,$A9,$A9,$A9,$A8
    dc.b $A8,$A8,$A8,$A8,$A7,$A7,$A7,$A7,$A6,$A6,$A6,$A6,$A6,$A5,$A5,$A5
    dc.b $A5,$A4,$A4,$A4,$A4,$A3,$A3,$A3,$A2,$A2,$A2,$A2,$A1,$A1,$A1,$A0
    dc.b $A0,$A0,$9F,$9F,$9F,$9F,$9E,$9E,$9E,$9D,$9D,$9D,$9C,$9C,$9C,$9B
    dc.b $9B,$9B,$9A,$9A,$9A,$99,$99,$99,$98,$98,$97,$97,$97,$96,$96,$96
    dc.b $95,$95,$95,$94,$94,$93,$93,$93,$92,$92,$92,$91,$91,$90,$90,$90
    dc.b $8F,$8F,$8F,$8E,$8E,$8D,$8D,$8D,$8C,$8C,$8B,$8B,$8B,$8A,$8A,$89
    dc.b $89,$89,$88,$88,$88,$87,$87,$86,$86,$86,$85,$85,$84,$84,$84,$83
    dc.b $83,$83,$82,$82,$81,$81,$81,$80,$80,$80,$7F,$7F,$7E,$7E,$7E,$7D
    dc.b $7D,$7D,$7C,$7C,$7B,$7B,$7B,$7A,$7A,$7A,$79,$79,$79,$78,$78,$78
    dc.b $77,$77,$77,$76,$76,$76,$75,$75,$75,$74,$74,$74,$73,$73,$73,$72
    dc.b $72,$72,$72,$71,$71,$71,$70,$70,$70,$70,$6F,$6F,$6F,$6E,$6E,$6E
    dc.b $6E,$6D,$6D,$6D,$6D,$6C,$6C,$6C,$6C,$6B,$6B,$6B,$6B,$6B,$6A,$6A
    dc.b $6A,$6A,$6A,$69,$69,$69,$69,$69,$68,$68,$68,$68,$68,$68,$67,$67
    dc.b $67,$67,$67,$67,$67,$66,$66,$66,$66,$66,$66,$66,$66,$65,$65,$65
    dc.b $65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$64,$64,$64,$64
    dc.b $64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64
    dc.b $65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$66
    dc.b $66,$66,$66,$66,$66,$66,$66,$66,$67,$67,$67,$67,$67,$67,$67,$68
    dc.b $68,$68,$68,$68,$68,$69,$69,$69,$69,$69,$69,$6A,$6A,$6A,$6A,$6A
    dc.b $6B,$6B,$6B,$6B,$6C,$6C,$6C,$6C,$6C,$6D,$6D,$6D,$6D,$6E,$6E,$6E
    dc.b $6E,$6F,$6F,$6F,$6F,$70,$70,$70,$70,$71,$71,$71,$71,$72,$72,$72
    dc.b $72,$73,$73,$73,$74,$74,$74,$74,$75,$75,$75,$76,$76,$76,$76,$77
    dc.b $77,$77,$78,$78,$78,$78,$79,$79,$79,$7A,$7A,$7A,$7A,$7B,$7B,$7B
    dc.b $7C,$7C,$7C,$7D,$7D,$7D,$7D,$7E,$7E,$7E,$7F,$7F,$7F,$7F,$80,$80
    dc.b $80,$81,$81,$81,$81,$82,$82,$82,$82,$83,$83,$83,$84,$84,$84,$84
    dc.b $85,$85,$85,$85,$86,$86,$86,$86,$87,$87,$87,$87,$88,$88,$88,$88
    dc.b $89,$89,$89,$89,$89,$8A,$8A,$8A,$8A,$8B,$8B,$8B,$8B,$8B,$8C,$8C
DACSnarePCM:
    dc.b $BD,$96,$3F,$CB,$43,$53,$D5,$B6,$7C,$56,$CB,$8E,$51,$DF,$B3,$DF
    dc.b $F1,$CD,$84,$A5,$86,$C2,$F3,$94,$C6,$EB,$75,$9A,$F4,$59,$FB,$58
    dc.b $8E,$AB,$77,$DB,$64,$50,$6E,$A7,$7E,$5D,$90,$52,$BD,$BB,$4A,$59
    dc.b $37,$34,$71,$30,$68,$8B,$1A,$A8,$58,$24,$3F,$90,$9E,$62,$2C,$71
    dc.b $2B,$7D,$16,$64,$48,$2B,$86,$A5,$26,$74,$8C,$A9,$8A,$44,$74,$59
    dc.b $7E,$AE,$81,$9C,$5F,$36,$70,$58,$5D,$8D,$48,$A0,$5C,$8F,$7B,$88
    dc.b $D7,$7B,$D8,$67,$CB,$8F,$D4,$7F,$B6,$72,$BD,$C6,$9C,$AA,$A6,$91
    dc.b $72,$64,$D0,$A1,$92,$56,$5A,$C3,$8F,$AB,$A1,$9D,$AE,$85,$C1,$8E
    dc.b $4F,$A6,$89,$A2,$7D,$B1,$75,$3A,$6E,$77,$2A,$35,$25,$5D,$92,$33
    dc.b $50,$37,$56,$43,$35,$5F,$77,$86,$1F,$2C,$34,$46,$36,$2E,$67,$29
    dc.b $7A,$A8,$83,$99,$9B,$6D,$74,$52,$70,$73,$44,$53,$6A,$6B,$54,$98
    dc.b $96,$70,$93,$71,$86,$CF,$92,$89,$C3,$90,$9A,$BE,$B4,$D7,$BB,$B3
    dc.b $A8,$AD,$AB,$B3,$D1,$97,$D1,$C1,$61,$61,$B6,$B9,$AF,$6A,$7D,$6C
    dc.b $68,$9D,$65,$7D,$6A,$73,$7E,$88,$68,$A5,$61,$58,$94,$69,$5B,$3C
    dc.b $7F,$96,$64,$3D,$3D,$46,$82,$7B,$60,$6B,$7A,$4A,$8C,$8B,$52,$86
    dc.b $81,$80,$70,$7C,$75,$4D,$4C,$95,$66,$7A,$64,$86,$A1,$78,$A0,$AF
    dc.b $6A,$A9,$90,$77,$B4,$67,$63,$5E,$8A,$B5,$87,$76,$91,$9F,$AD,$B6
    dc.b $BE,$86,$88,$98,$B1,$7B,$6E,$6A,$95,$AA,$BB,$BE,$B5,$91,$A4,$B5
    dc.b $82,$7A,$6D,$A4,$A0,$5C,$AD,$7E,$75,$6A,$78,$6D,$6B,$7F,$70,$81
    dc.b $96,$98,$54,$57,$67,$7E,$86,$6C,$56,$49,$5D,$42,$75,$8E,$59,$74
    dc.b $64,$5A,$86,$41,$68,$90,$6F,$69,$8B,$5D,$8C,$89,$92,$5D,$99,$9C
    dc.b $81,$A3,$82,$79,$62,$97,$8D,$A5,$A8,$96,$83,$B1,$A5,$70,$6C,$B0
    dc.b $A2,$9C,$8A,$87,$8B,$81,$9C,$B9,$A9,$B9,$A0,$97,$A9,$9F,$81,$AD
    dc.b $92,$A3,$A1,$AC,$8E,$A8,$85,$A6,$A2,$A5,$97,$97,$72,$A3,$86,$63
    dc.b $90,$96,$8A,$80,$8E,$6B,$7D,$55,$8A,$84,$70,$7A,$6B,$84,$5B,$77
    dc.b $7D,$63,$7D,$4E,$72,$59,$63,$83,$8E,$52,$86,$82,$8E,$6F,$7D,$6F
    dc.b $6E,$88,$76,$92,$87,$7D,$6F,$86,$85,$77,$7F,$63,$84,$9B,$85,$93
    dc.b $83,$75,$86,$9A,$A8,$93,$9B,$82,$89,$A5,$8A,$8F,$99,$7D,$94,$8D
    dc.b $78,$9E,$84,$88,$7F,$8F,$8A,$93,$73,$A2,$8C,$8F,$84,$84,$8C,$82
    dc.b $92,$88,$73,$78,$63,$93,$61,$71,$6D,$68,$6B,$64,$96,$5D,$8F,$58
    dc.b $5E,$73,$6D,$69,$70,$89,$7F,$85,$60,$7E,$5F,$6B,$7D,$86,$7D,$6C
    dc.b $61,$6B,$6F,$77,$76,$91,$87,$61,$91,$84,$8B,$6C,$7A,$92,$86,$7F
    dc.b $6A,$79,$9C,$93,$89,$8A,$7E,$77,$80,$6D,$9D,$93,$7B,$7A,$7C,$82
    dc.b $7F,$9A,$8D,$89,$8E,$A2,$72,$7D,$8D,$A1,$77,$9E,$71,$9D,$97,$86
    dc.b $9B,$6E,$8D,$77,$98,$9A,$6A,$6F,$72,$97,$93,$81,$7E,$63,$7E,$76
    dc.b $7D,$64,$63,$69,$61,$66,$7E,$69,$5F,$78,$77,$78,$62,$65,$71,$73
    dc.b $89,$7A,$6D,$88,$72,$68,$7E,$84,$65,$66,$7C,$84,$64,$6C,$74,$6A
    dc.b $71,$6F,$8E,$8B,$87,$97,$8C,$8A,$94,$87,$9A,$76,$75,$72,$9D,$87
    dc.b $9B,$97,$78,$8C,$89,$83,$93,$78,$99,$8D,$8E,$89,$84,$92,$7A,$89
    dc.b $9B,$94,$8A,$85,$82,$86,$7C,$8D,$70,$77,$75,$81,$87,$71,$7B,$6C
    dc.b $8E,$8A,$8D,$7E,$7B,$8D,$6A,$74,$71,$74,$8B,$86,$85,$73,$79,$8B
    dc.b $83,$7A,$81,$7C,$7C,$88,$74,$6F,$73,$80,$67,$7F,$8B,$77,$68,$71
    dc.b $68,$8D,$85,$7E,$78,$6E,$70,$76,$79,$7E,$85,$80,$7B,$71,$81,$8C
    dc.b $92,$8B,$8F,$82,$8E,$93,$97,$8A,$75,$84,$95,$8B,$78,$93,$8B,$8E
    dc.b $7A,$94,$7B,$8C,$92,$89,$8E,$84,$96,$82,$90,$92,$7F,$7E,$72,$7F
    dc.b $71,$91,$84,$89,$85,$72,$8C,$74,$7E,$8A,$88,$83,$77,$83,$84,$7E
    dc.b $7F,$71,$6C,$78,$6E,$7D,$74,$6F,$7F,$72,$89,$6A,$84,$71,$81,$6B
    dc.b $74,$79,$74,$6D,$87,$86,$86,$7B,$86,$75,$74,$83,$81,$77,$73,$80
    dc.b $72,$82,$8F,$91,$92,$7B,$89,$8A,$8D,$8D,$89,$76,$88,$8B,$79,$85
    dc.b $85,$84,$7A,$80,$82,$93,$8F,$91,$8A,$8E,$78,$8B,$7A,$83,$8F,$7C
    dc.b $86,$81,$76,$73,$77,$76,$82,$76,$78,$7B,$8A,$78,$76,$8B,$82,$74
    dc.b $7C,$87,$86,$7E,$86,$89,$72,$7B,$72,$88,$7D,$70,$85,$6E,$86,$87
    dc.b $79,$82,$84,$79,$79,$85,$86,$75,$79,$73,$7B,$7C,$87,$7D,$73,$8A
    dc.b $72,$7B,$88,$7E,$82,$74,$8D,$7C,$85,$7D,$80,$79,$7F,$81,$88,$80
    dc.b $81,$88,$87,$7B,$78,$86,$8B,$90,$89,$89,$7E,$84,$79,$83,$87,$84
    dc.b $7D,$7A,$80,$89,$88,$7C,$84,$79,$7E,$8C,$8C,$75,$76,$77,$7B,$85
    dc.b $7E,$88,$88,$7B,$83,$7F,$7A,$78,$82,$81,$76,$7A,$82,$7C,$77,$71
    dc.b $7A,$84,$7D,$86,$83,$77,$78,$84,$7B,$73,$78,$86,$76,$7B,$7E,$82
    dc.b $74,$87,$7F,$85,$78,$77,$83,$87,$77,$78,$89,$7E,$79,$86,$89,$89
    dc.b $7B,$7E,$87,$7B,$87,$7A,$80,$7F,$7B,$7C,$89,$87,$8A,$80,$7E,$84
    dc.b $88,$8D,$7B,$8A,$7A,$8B,$84,$7C,$86,$83,$7C,$86,$81,$7A,$88,$78
    dc.b $7B,$7C,$7F,$88,$80,$80,$81,$78,$7B,$83,$7B,$7B,$7A,$7B,$85,$84
    dc.b $78,$74,$79,$84,$7A,$76,$7D,$82,$7B,$7D,$85,$83,$7D,$79,$82,$78
    dc.b $7D,$82,$80,$7B,$7E,$7B,$80,$7F,$85,$81,$7B,$86,$83,$7F,$86,$81

; ----------------------------------------------------------------------------
; SECTION 6: NON-BLOCKING SCANLINE DAC PUMP, VDP GRAPHICS & TORUS VISUALIZER
; ----------------------------------------------------------------------------
WaitVBlankAndPumpDAC:
    ; Streams 8-bit PCM drum samples via read-only HV counter ($C00009) without touching VDP_CTRL
    clr.w   RAM_VBL_CNT             ; Always wait for a fresh 60 Hz VBlank edge
.WaitNextFrame:
    tst.w   RAM_VBL_CNT
    bne.w   .GotFrame
    tst.w   RAM_DAC_REM
    beq.w   .WaitNextFrame
.WaitHBLo:
    tst.w   RAM_VBL_CNT
    bne.w   .GotFrame
    move.b  $C00009,d0              ; Read-only horizontal beam counter (never clears VDP IRQ)
    bmi.w   .WaitHBLo
.WaitHBHi:
    tst.w   RAM_VBL_CNT
    bne.w   .GotFrame
    move.b  $C00009,d0
    bpl.w   .WaitHBHi
    movea.l RAM_DAC_PTR,a2
    move.b  #$2A,d0
    move.b  (a2)+,d1
    bsr.w   YMWrite0
    move.l  a2,RAM_DAC_PTR
    subq.w  #1,RAM_DAC_REM
    bne.w   .WaitNextFrame
    move.b  #$FF,PSG_PORT
    bra.w   .WaitNextFrame
.GotFrame:
    clr.w   RAM_VBL_CNT
    rts

ReadJoypad:
    ; --- Port 1 (Exact 4-cycle Sega 6-button TH handshake) ---
    move.b  #$40,IO_DATA1
    nop
    nop
    move.b  IO_DATA1,d0         ; Cycle 1 TH=1: 0 1 C B R L D U
    andi.b  #$3F,d0
    move.b  #$00,IO_DATA1
    nop
    nop
    move.b  IO_DATA1,d1         ; Cycle 1 TH=0: 0 0 Start A 0 0 D U
    andi.b  #$30,d1
    lsl.b   #2,d1
    or.b    d1,d0
    not.b   d0
    andi.w  #$00FF,d0
    move.w  RAM_PAD_CUR,d1
    move.w  d1,RAM_PAD_OLD
    move.w  d0,RAM_PAD_CUR
    eor.w   d0,d1
    and.w   d0,d1
    move.w  d1,RAM_PAD_NEW
    move.b  #$40,IO_DATA1       ; Cycle 2 TH=1
    nop
    nop
    move.b  #$00,IO_DATA1       ; Cycle 2 TH=0
    nop
    nop
    move.b  #$40,IO_DATA1       ; Cycle 3 TH=1
    nop
    nop
    move.b  #$00,IO_DATA1       ; Cycle 3 TH=0 (low 4 bits = 0000 on 6-btn)
    nop
    nop
    move.b  IO_DATA1,d3
    move.b  #$40,IO_DATA1       ; Cycle 4 TH=1 (low 4 bits = Mode X Y Z)
    nop
    nop
    move.b  IO_DATA1,d2
    andi.b  #$0F,d3
    bne.w   .No6Btn1
    not.b   d2
    andi.w  #$000F,d2
    bra.w   .Save6Btn1
.No6Btn1:
    clr.w   d2
.Save6Btn1:
    move.w  RAM_PAD1_6CUR,d1
    move.w  d1,RAM_PAD1_6OLD
    move.w  d2,RAM_PAD1_6CUR
    eor.w   d2,d1
    and.w   d2,d1
    move.w  d1,RAM_PAD1_6NEW

    ; --- Port 2 (Exact 4-cycle Sega 6-button TH handshake) ---
    move.b  #$40,IO_DATA2
    nop
    nop
    move.b  IO_DATA2,d0
    andi.b  #$3F,d0
    move.b  #$00,IO_DATA2
    nop
    nop
    move.b  IO_DATA2,d1
    andi.b  #$30,d1
    lsl.b   #2,d1
    or.b    d1,d0
    not.b   d0
    andi.w  #$00FF,d0
    move.w  RAM_PAD2_CUR,d1
    move.w  d1,RAM_PAD2_OLD
    move.w  d0,RAM_PAD2_CUR
    eor.w   d0,d1
    and.w   d0,d1
    move.w  d1,RAM_PAD2_NEW
    move.b  #$40,IO_DATA2
    nop
    nop
    move.b  #$00,IO_DATA2
    nop
    nop
    move.b  #$40,IO_DATA2
    nop
    nop
    move.b  #$00,IO_DATA2
    nop
    nop
    move.b  IO_DATA2,d3
    move.b  #$40,IO_DATA2
    nop
    nop
    move.b  IO_DATA2,d2
    andi.b  #$0F,d3
    bne.w   .No6Btn2
    not.b   d2
    andi.w  #$000F,d2
    bra.w   .Save6Btn2
.No6Btn2:
    clr.w   d2
.Save6Btn2:
    move.w  RAM_PAD2_6CUR,d1
    move.w  d1,RAM_PAD2_6OLD
    move.w  d2,RAM_PAD2_6CUR
    eor.w   d2,d1
    and.w   d2,d1
    move.w  d1,RAM_PAD2_6NEW
    rts

UpdateLiveScaleSynth:
    ; Pad 2 Start (bit 7 of RAM_PAD2_NEW) cycles Master Concert Tuning
    cmpi.w  #5,RAM_ARTIC_MODE
    blt.w   .ChkTuneBtn
    btst    #7,RAM_PAD2_CUR+1
    beq.w   .ChkTuneBtn
    btst    #3,RAM_PAD2_6NEW+1
    beq.w   .ChkTuneBtn
    subq.w  #1,RAM_ARP_SPEED
    bpl.w   .SpdBackOK
    move.w  #ARP_SPEED_COUNT-1,RAM_ARP_SPEED
.SpdBackOK:
    bsr.w   DrawScreen
    bra.w   .NoTuneChg
.ChkTuneBtn:
    move.w  RAM_PAD2_NEW,d0
    btst    #7,d0
    beq.w   .NoTuneChg
    cmpi.w  #5,RAM_ARTIC_MODE
    blt.w   .DoTuneChg
    addq.w  #1,RAM_ARP_SPEED
    cmpi.w  #ARP_SPEED_COUNT,RAM_ARP_SPEED
    blt.w   .SpdRedraw
    clr.w   RAM_ARP_SPEED
.SpdRedraw:
    bsr.w   DrawScreen
    bra.w   .NoTuneChg
.DoTuneChg:
    addq.w  #1,RAM_TUNING_IDX
    andi.w  #3,RAM_TUNING_IDX
    bsr.w   UpdateLivePSGLayer    ; Re-sync PSG pitch to new concert Hz
    bsr.w   DrawScreen
.NoTuneChg:
    tst.w   RAM_ACTIVE_MASK
    beq.w   .ChkModeWhammy
    btst    #5,RAM_PAD_CUR+1
    beq.w   .ChkPad1B
    move.w  RAM_BEND_OFFSET,d2
    subq.w  #8,d2
    cmpi.w  #-96,d2
    bge.w   .ApplyCtxBnd
    move.w  #-96,d2
    bra.w   .ApplyCtxBnd
.ChkPad1B:
    btst    #6,RAM_PAD_CUR+1
    bne.w   .ChkModeWhammy
    btst    #4,RAM_PAD_CUR+1
    beq.w   .ChkModeWhammy
    move.w  RAM_BEND_OFFSET,d2
    addq.w  #6,d2
    cmpi.w  #48,d2
    ble.w   .ApplyCtxBnd
    move.w  #48,d2
.ApplyCtxBnd:
    cmp.w   RAM_BEND_OFFSET,d2
    beq.w   .VibDone
    move.w  d2,RAM_BEND_OFFSET
    bsr.w   RefreshLiveBend
    bra.w   .VibDone
.ChkModeWhammy:
    ; Hold Pad 1 Mode (bit 3 of RAM_PAD1_6CUR) -> Whammy / Deep LFO Vibrato Swell
    move.w  RAM_PAD1_6CUR,d0
    btst    #3,d0
    beq.w   .ChkVibRel
    tst.w   RAM_VIB_HELD
    bne.w   .VibBend
    move.w  #1,RAM_VIB_HELD
    move.b  #$22,d0
    move.b  #$0E,d1
    bsr.w   YMWrite0
    move.b  #$B4,d0
    move.b  #$CE,d1
    bsr.w   YMWrite0
    move.b  #$B5,d0
    move.b  #$CE,d1
    bsr.w   YMWrite0
    move.b  #$B6,d0
    move.b  #$CE,d1
    bsr.w   YMWrite0
.VibBend:
    clr.w   d2
    move.w  RAM_PAD_CUR,d1
    btst    #0,d1
    beq.w   .BnD
    move.w  #48,d2
.BnD:
    btst    #1,d1
    beq.w   .BnS
    move.w  #-96,d2
.BnS:
    cmp.w   RAM_BEND_OFFSET,d2
    beq.w   .VibDone
    move.w  d2,RAM_BEND_OFFSET
    bsr.w   RefreshLiveBend
    bra.w   .VibDone
.ChkVibRel:
    move.w  RAM_BEND_OFFSET,d2
    beq.w   .NoBndClr
    bpl.w   .SprDn
    addi.w  #12,d2
    ble.w   .SprSt
    clr.w   d2
    bra.w   .SprSt
.SprDn:
    subi.w  #12,d2
    bge.w   .SprSt
    clr.w   d2
.SprSt:
    move.w  d2,RAM_BEND_OFFSET
    bsr.w   RefreshLiveBend
.NoBndClr:
    tst.w   RAM_VIB_HELD
    beq.w   .VibDone
    clr.w   RAM_VIB_HELD
    move.b  #$22,d0
    move.b  #$0B,d1
    bsr.w   YMWrite0
    move.w  RAM_INST_IDX,d0
    mulu.w  #26,d0
    lea     FMPatchBank(pc),a0
    adda.w  d0,a0
    move.b  25(a0),d1
    move.b  #$B4,d0
    bsr.w   YMWrite0
    move.b  #$B5,d0
    bsr.w   YMWrite0
    move.b  #$B6,d0
    bsr.w   YMWrite0
.VibDone:
    move.w RAM_PAD2_NEW,d0
    move.w RAM_PAD1_6CUR,d1
    btst #3,d1
    beq.w .ChkOctUD
    btst #0,d0
    beq.w .NoDlyU
    addq.w #1,RAM_DLY_MODE
    cmpi.w #4,RAM_DLY_MODE
    blt.w .DlyRedraw
    clr.w RAM_DLY_MODE
    bra.w .DlyRedraw
.NoDlyU:
    btst #1,d0
    beq.w .NoOctDn
    subq.w #1,RAM_DLY_MODE
    bpl.w .DlyRedraw
    move.w #3,RAM_DLY_MODE
.DlyRedraw:
    bsr.w DrawScreen
    bra.w .NoOctDn
.ChkOctUD:
    btst #0,d0
    beq.w .NoOctUp
    cmpi.w #7,RAM_LIVE_OCT
    bge.w .NoOctUp
    addq.w #1,RAM_LIVE_OCT
    bsr.w DrawScreen
.NoOctUp:
    move.w RAM_PAD2_NEW,d0
    btst #1,d0
    beq.w .NoOctDn
    cmpi.w #1,RAM_LIVE_OCT
    ble.w .NoOctDn
    subq.w #1,RAM_LIVE_OCT
    bsr.w DrawScreen
.NoOctDn:
    ; Controller 2 Left/Right cycles Articulation Mode: 0=POLY, 1=LEGA, 2=HARM
    move.w RAM_PAD2_NEW,d0
    move.w RAM_PAD1_6CUR,d1
    btst #3,d1
    beq.w .ChkArtLR
    btst #2,d0
    beq.w .NoSubL
    subq.w #1,RAM_SH1_SUB
    bpl.w .SubRedraw
    move.w #10,RAM_SH1_SUB
    bra.w .SubRedraw
    .NoSubL: btst #3,d0
    beq.w .BuildMask
    addq.w #1,RAM_SH1_SUB
    cmpi.w #11,RAM_SH1_SUB
    blt.w .SubRedraw
    clr.w RAM_SH1_SUB
    .SubRedraw: bsr.w UpdateLivePSGLayer
    bsr.w DrawScreen
    bra.w .BuildMask
.ChkArtLR:
    btst    #2,d0
    beq.w .NoArtL
    bsr.w   .KillAllLive
    subq.w  #1,RAM_ARTIC_MODE
    bpl.w   .ArtRedraw
    move.w  #8,RAM_ARTIC_MODE
    bra.w   .ArtRedraw
.NoArtL:
    btst    #3,d0
    beq.w   .BuildMask
    bsr.w   .KillAllLive
    addq.w  #1,RAM_ARTIC_MODE
    cmpi.w  #9,RAM_ARTIC_MODE
    blt.w   .ArtRedraw
    clr.w   RAM_ARTIC_MODE
.ArtRedraw:
    bsr.w   SyncModeSlots
    bsr.w   DrawScreen

.BuildMask:
    ; Build 9-bit held mask across Pad1(X,Y,Z) + Pad2(A,B,C,X,Y,Z)
    clr.w   d4
    move.w  RAM_PAD1_6CUR,d0
    btst    #2,d0               ; Pad 1 X -> Degree 1
    beq.w   .B1
    bset    #0,d4
.B1:
    btst    #1,d0               ; Pad 1 Y -> Degree 2
    beq.w   .B2
    bset    #1,d4
.B2:
    btst    #0,d0               ; Pad 1 Z -> Degree 3
    beq.w   .B3
    bset    #2,d4
.B3:
    move.w  RAM_PAD2_CUR,d0
    btst    #6,d0               ; Pad 2 A -> Degree 4
    beq.w   .B4
    bset    #3,d4
.B4:
    btst    #4,d0               ; Pad 2 B -> Degree 5
    beq.w   .B5
    bset    #4,d4
.B5:
    btst    #5,d0               ; Pad 2 C -> Degree 6
    beq.w   .B6
    bset    #5,d4
.B6:
    move.w  RAM_PAD2_6CUR,d0
    btst    #2,d0               ; Pad 2 X -> Degree 7
    beq.w   .B7
    bset    #6,d4
.B7:
    btst    #1,d0               ; Pad 2 Y -> Degree 8
    beq.w   .B8
    bset    #7,d4
.B8:
    btst    #0,d0               ; Pad 2 Z -> Degree 9
    beq.w   .DispatchArt
    bset    #8,d4

.DispatchArt:
    move.w  RAM_ARTIC_MODE,d0
    beq.w   .PolyMode
    cmpi.w  #3,d0
    beq.w   .DualMode
    cmpi.w  #4,d0
    beq.w   .DualMode
    cmpi.w  #5,d0
    beq.w   .PArpMode
    cmpi.w  #6,d0
    bge.w   .ArpMode
    bra.w   .MonoArticMode

; ----------------------------------------------------------------------------
; MODE 0: 3-VOICE POLYPHONIC CHORDS (YM2612 Bank 0 Ch1, Ch2, Ch3)
; ----------------------------------------------------------------------------
.PolyMode:
    move.w  d4,-(sp)            ; Save held 9-bit mask at (sp)
    ; 1) Release any voice whose assigned button is no longer held
    lea     RAM_POLY_BTNS,a2
    lea     RAM_POLY_PCS,a3
    clr.w   d5                  ; Voice index 0..2
    clr.w   d7                  ; Dirty redraw flag
.RelLoop:
    move.w  (a2),d6
    bmi.w   .RelNext
    btst    d6,d4
    bne.w   .RelNext
    move.w  #$FFFF,(a2)
    move.w  #$FFFF,(a3)
    lea     RAM_SLIDE_CUR,a0
    move.w  d5,d0
    add.w   d0,d0
    move.w  #$FFFF,(a0,d0.w)
    move.b  #$28,d0
    move.b  d5,d1               ; Key-Off voice d5 (0, 1, or 2)
    bsr.w   YMWrite0
    moveq   #1,d7
.RelNext:
    addq.l  #2,a2
    addq.l  #2,a3
    addq.w  #1,d5
    cmpi.w  #3,d5
    blt.w   .RelLoop

    ; 2) Scan buttons 0..8: allocate any newly held button not yet assigned
    move.w  (sp),d4
    moveq   #0,d6               ; Button index 0..8
.AllocScan:
    btst    d6,d4
    beq.w   .AllocNext
    lea     RAM_POLY_BTNS,a2
    cmp.w   0(a2),d6
    beq.w   .AllocNext
    cmp.w   2(a2),d6
    beq.w   .AllocNext
    cmp.w   4(a2),d6
    beq.w   .AllocNext
    moveq   #0,d5
.FindSlot:
    move.w  d5,d0
    add.w   d0,d0
    tst.w   (a2,d0.w)
    bmi.w   .GotSlot
    addq.w  #1,d5
    cmpi.w  #3,d5
    blt.w   .FindSlot
    bra.w   .AllocDone          ; All 3 voices busy
.GotSlot:
    move.w  d6,(a2,d0.w)
    move.w  d5,-(sp)
    move.w  d6,-(sp)
    bsr.w   CalcScaleDegreePitch ; Returns d4 = pitch << 4, d1 = pitch class 0..11
    move.w  (sp)+,d6
    move.w  (sp)+,d5
    lea     RAM_POLY_PCS,a3
    move.w  d5,d0
    add.w   d0,d0
    move.w  d1,(a3,d0.w)
    ; Preserve d4 (pitch<<4), d5 (voice 0..2), d6 (button 0..8) across YMWrite0/LoadFMPatch0
    move.w  d4,-(sp)
    move.w  d5,-(sp)
    move.w  d6,-(sp)
    move.b  #$28,d0
    move.b  2(sp),d1            ; Key-Off voice d5
    bsr.w   YMWrite0
    move.w  RAM_INST_IDX,d0
    move.w  2(sp),d1            ; Load active patch into voice d5 (0, 1, or 2)
    bsr.w   LoadFMPatch0
    move.w  2(sp),d5
    cmpi.w  #1,d5
    bne.w   .NoCh2PanFix
    move.w  RAM_INST_IDX,d0
    mulu.w  #26,d0
    lea     FMPatchBank(pc),a0
    adda.w  d0,a0
    move.b  25(a0),d1           ; Restore centered L+R stereo byte on Ch2
    move.b  #$B5,d0
    bsr.w   YMWrite0
.NoCh2PanFix:
    move.w  (sp)+,d6
    move.w  (sp)+,d5
    move.w  (sp)+,d4            ; Restore d4 = pitch << 4
    move.w  d5,-(sp)
    move.w  d6,-(sp)
    move.w  d7,-(sp)
    lea     RAM_SLIDE_CUR,a0
    move.w  d5,d0
    add.w   d0,d0
    move.w  d4,(a0,d0.w)
    clr.w   d7                  ; Detune = 0
    bsr.w   WriteVoicePitch     ; Sets F-Num & Block for voice d5 using pitch d4
    move.w  (sp)+,d7
    move.w  (sp)+,d6
    move.w  (sp)+,d5
    move.b  #$28,d0
    move.b  #$F0,d1
    or.b    d5,d1               ; Key-On all 4 operators of voice d5
    bsr.w   YMWrite0
    moveq   #1,d7
.AllocNext:
    move.w  (sp),d4
    addq.w  #1,d6
    cmpi.w  #9,d6
    blt.w   .AllocScan
.AllocDone:
    addq.l  #2,sp               ; Pop saved held mask
    clr.w   d2
    move.w  #$FFFF,d3
    lea     RAM_POLY_PCS,a3
    moveq   #2,d0
.MaskLp:
    move.w  (a3)+,d1
    bmi.w   .MaskNx
    bset    d1,d2
    move.w  d1,d3
.MaskNx:
    dbf     d0,.MaskLp
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d3,RAM_LEAD_PC
    bsr.w   UpdateLivePSGLayer
    tst.w   d7
    beq.w   .LiveDone
    bsr.w   TriggerDelayPedal
    tst.w   d7
    beq.w   .LiveDone
    bsr.w   DrawScreen
.LiveDone:
    rts

; ----------------------------------------------------------------------------
; MODES 1 & 2: LEGATO GLIDE (LEGA) & TWIN-LEAD AUTO-HARMONY (HARM)
; ----------------------------------------------------------------------------
.ArpMode:
    tst.w   d4
    bne.w   .ArpHeld
    cmpi.w  #$FFFF,RAM_LIVE_BTN
    beq.w   .LiveDone
    bsr.w   .KillAllLive
    bsr.w   DrawScreen
    rts
.ArpHeld:
    subq.w  #1,RAM_ARP_TIMER
    bgt.w   .LiveDone
    move.w  RAM_ARP_SPEED,d0
    add.w   d0,d0
    lea     ArpSpeedTable(pc),a0
    move.w  (a0,d0.w),RAM_ARP_TIMER
    lea     RAM_POLY_BTNS,a2
    clr.w   d5                  ; Count of held notes (1..3)
    moveq   #0,d6
.ArpScan:
    btst    d6,d4
    beq.w   .ArpNextB
    move.w  d5,d0
    add.w   d0,d0
    move.w  d6,(a2,d0.w)
    addq.w  #1,d5
    cmpi.w  #3,d5
    bge.w   .ArpGotList
.ArpNextB:
    addq.w  #1,d6
    cmpi.w  #9,d6
    blt.w   .ArpScan
.ArpGotList:
    move.w  RAM_ARP_IDX,d0
    cmp.w   d5,d0
    blt.w   .ArpIdxOK
    clr.w   d0
.ArpIdxOK:
    move.w  d0,d1
    addq.w  #1,d1
    cmp.w   d5,d1
    blt.w   .ArpSaveNext
    clr.w   d1
.ArpSaveNext:
    move.w  d1,RAM_ARP_IDX
    add.w   d0,d0
    move.w  (a2,d0.w),d6        ; Button index to sound on this arp tick
    move.w  d6,RAM_LIVE_BTN
    cmpi.w  #6,RAM_ARTIC_MODE
    beq.w   .DArpTrig
    cmpi.w  #7,RAM_ARTIC_MODE
    beq.w   .DoHarmTrig
    bsr.w   CalcScaleDegreePitch
    move.w  d1,RAM_LEAD_PC
    clr.w   d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d4,RAM_SLIDE_CUR
    move.w  d4,-(sp)
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch0
    move.w  (sp)+,d4
    moveq   #0,d5
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    bsr.w   YMWrite0
    bsr.w   UpdateLivePSGLayer
    bsr.w   TriggerDelayPedal
    bsr.w   DrawScreen
    rts

.MonoArticMode:
    tst.w   d4
    bne.w   .MonoHeld
    cmpi.w  #$FFFF,RAM_LIVE_BTN
    beq.w   .LiveDone
    bsr.w   .KillAllLive
    bsr.w   DrawScreen
    rts
.MonoHeld:
    clr.w   d5
    move.w  RAM_PAD1_6NEW,d0
    btst    #2,d0
    beq.w   .MN1
    bset    #0,d5
.MN1:
    btst    #1,d0
    beq.w   .MN2
    bset    #1,d5
.MN2:
    btst    #0,d0
    beq.w   .MN3
    bset    #2,d5
.MN3:
    move.w  RAM_PAD2_NEW,d0
    btst    #6,d0
    beq.w   .MN4
    bset    #3,d5
.MN4:
    btst    #4,d0
    beq.w   .MN5
    bset    #4,d5
.MN5:
    btst    #5,d0
    beq.w   .MN6
    bset    #5,d5
.MN6:
    move.w  RAM_PAD2_6NEW,d0
    btst    #2,d0
    beq.w   .MN7
    bset    #6,d5
.MN7:
    btst    #1,d0
    beq.w   .MN8
    bset    #7,d5
.MN8:
    btst    #0,d0
    beq.w   .MPick
    bset    #8,d5
.MPick:
    tst.w   d5
    bne.w   .MScan
    move.w  RAM_LIVE_BTN,d6
    bmi.w   .MScanHeld
    btst    d6,d4
    bne.w   .LiveDone
.MScanHeld:
    move.w  d4,d5
.MScan:
    moveq   #8,d6
.MBitLp:
    btst    d6,d5
    bne.w   .MTrig
    dbf     d6,.MBitLp
    rts
.MTrig:
    move.w  RAM_LIVE_BTN,d7     ; Previous button ($FFFF if fresh attack)
    move.w  d6,RAM_LIVE_BTN
    cmpi.w  #2,RAM_ARTIC_MODE
    beq.w   .DoHarmTrig

    ; --- MODE 1: LEGATO PORTAMENTO GLIDE ---
    move.w  d7,-(sp)
    bsr.w   CalcScaleDegreePitch
    move.w  (sp)+,d7
    move.w  d1,RAM_LEAD_PC
    clr.w   d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    tst.w   d7
    bpl.w   .LegaSlideOnly      ; Already holding a note -> glide without Key-Off!
    move.w  d4,RAM_SLIDE_CUR
    move.w  d4,RAM_SLIDE_TGT
    clr.w   RAM_SLIDE_DET
    move.w  d4,-(sp)
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch0
    move.w  (sp)+,d4
    moveq   #0,d5
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    bsr.w   YMWrite0
    bsr.w   TriggerDelayPedal
    bsr.w   DrawScreen
    rts
.LegaSlideOnly:
    move.w  d4,RAM_SLIDE_TGT    ; UpdatePitchSlides glides RAM_SLIDE_CUR -> RAM_SLIDE_TGT
    bsr.w   UpdateLivePSGLayer
    bsr.w   DrawScreen
    rts

    ; --- MODE 2: TWIN-LEAD AUTO-HARMONY (Ch1 Lead + Ch2 Scale 3rd + Ch4 Sub Bass) ---
.DoHarmTrig:
    move.w  d6,-(sp)
    bsr.w   CalcScaleDegreePitch
    move.w  (sp)+,d6
    move.w  d1,RAM_LEAD_PC
    clr.w   d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d4,-(sp)
    addq.w  #2,d6
    bsr.w   CalcScaleDegreePitch
    move.w  RAM_ACTIVE_MASK,d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d4,-(sp)
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.b  #$01,d1
    bsr.w   YMWrite0
    move.b  #$04,d1
    bsr.w   YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch0
    move.w  RAM_INST_IDX,d0
    moveq   #1,d1
    bsr.w   LoadFMPatch0
    moveq   #9,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch1
    move.w  (sp)+,d4
    move.w  d4,RAM_SLIDE_CUR+2
    moveq   #1,d5
    moveq   #5,d7
    bsr.w   WriteVoicePitch
    move.w  (sp)+,d4
    move.w  d4,RAM_SLIDE_CUR
    move.w  d4,-(sp)
    moveq   #0,d5
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.w  (sp)+,d4
    subi.w  #384,d4
    bpl.w   .HBassOK
    clr.w   d4
.HBassOK:
    moveq   #3,d5
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    bsr.w   YMWrite0
    move.b  #$F1,d1
    bsr.w   YMWrite0
    move.b  #$F4,d1
    bsr.w   YMWrite0
    bsr.w   UpdateLivePSGLayer
    bsr.w   TriggerDelayPedal
    bsr.w   DrawScreen
    rts

.DualMode:
    bsr.w   SyncModeSlots
    move.w  d4,-(sp)
    lea     RAM_POLY_BTNS,a2
    lea     RAM_POLY_PCS,a3
    clr.w   d5
    clr.w   d7
.DualRelLp:
    move.w  (a2),d6
    bmi.w   .DualRelNx
    btst    d6,d4
    bne.w   .DualRelNx
    move.w  #$FFFF,(a2)
    move.w  #$FFFF,(a3)
    lea     RAM_SLIDE_CUR,a0
    move.w  d5,d0
    lsl.w   #2,d0
    move.w  #$FFFF,(a0,d0.w)
    move.w  #$FFFF,2(a0,d0.w)
    tst.w   d5
    bne.w   .DualOffP1
    clr.w   $FF00BC
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.b  #$01,d1
    bsr.w   YMWrite0
    bra.w   .DualRelMk
.DualOffP1:
    clr.w   $FF00BE
    clr.w   RAM_DLY_T1
    clr.w   RAM_DLY_R1
    move.b  #$28,d0
    move.b  #$02,d1
    bsr.w   YMWrite0
    move.b  #$04,d1
    bsr.w   YMWrite0
.DualRelMk:
    moveq   #1,d7
.DualRelNx:
    addq.l  #2,a2
    addq.l  #2,a3
    addq.w  #1,d5
    cmpi.w  #2,d5
    blt.w   .DualRelLp
    move.w  (sp),d4
    moveq   #0,d6
.DualScan:
    btst    d6,d4
    beq.w   .DualNx
    lea     RAM_POLY_BTNS,a2
    cmp.w   0(a2),d6
    beq.w   .DualNx
    cmp.w   2(a2),d6
    beq.w   .DualNx
    moveq   #0,d5
.DualSlot:
    move.w  d5,d0
    add.w   d0,d0
    tst.w   (a2,d0.w)
    bmi.w   .DualGot
    addq.w  #1,d5
    cmpi.w  #2,d5
    blt.w   .DualSlot
    bra.w   .DualDone
.DualGot:
    move.w  d6,(a2,d0.w)
    move.w  d5,$FF00B0
    move.w  d6,$FF00B2
    move.w  RAM_LIVE_OCT,$FF00B8
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
    move.w  $FF00B2,d6
    bsr.w   CalcScaleDegreePitch
    move.w  d4,$FF00B4
    move.w  d1,$FF00BA
    move.w  RAM_PNO_OCT,RAM_LIVE_OCT
    move.w  $FF00B2,d6
    bsr.w   CalcScaleDegreePitch
    move.w  d4,$FF00B6
    move.w  $FF00B8,RAM_LIVE_OCT
    move.w  $FF00B0,d5
    move.w  $FF00BA,d1
    lea     RAM_POLY_PCS,a3
    move.w  d5,d0
    add.w   d0,d0
    move.w  d1,(a3,d0.w)
    lea     RAM_SLIDE_CUR,a0
    add.w   d0,d0
    move.w  $FF00B4,(a0,d0.w)
    move.w  $FF00B6,2(a0,d0.w)
    tst.w   $FF00B0
    bne.w   .DualTrigP1
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.b  #$01,d1
    bsr.w   YMWrite0
    move.w  RAM_GTR_INST,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    moveq   #1,d1
    bsr.w   LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    mulu.w  #26,d0
    lea     FMPatchBank(pc),a0
    adda.w  d0,a0
    move.b  25(a0),d1
    move.b  #$B5,d0
    bsr.w   YMWrite0
    move.w  $FF00B4,d4
    moveq   #0,d5
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.w  $FF00B6,d4
    moveq   #1,d5
    moveq   #3,d7
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    bsr.w   YMWrite0
    cmpi.w  #4,RAM_ARTIC_MODE
    bne.w   .Dual0Now
    move.w  #DUAL_PLUS_DELAY,$FF00BC
    bra.w   .DualPop
.Dual0Now:
    clr.w   $FF00BC
    move.b  #$F1,d1
    bsr.w   YMWrite0
    bra.w   .DualPop
.DualTrigP1:
    clr.w   RAM_DLY_T1
    clr.w   RAM_DLY_R1
    move.b  #$28,d0
    move.b  #$02,d1
    bsr.w   YMWrite0
    move.b  #$04,d1
    bsr.w   YMWrite0
    move.w  RAM_GTR_INST,d0
    moveq   #2,d1
    bsr.w   LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch1
    move.w  $FF00B4,d4
    moveq   #2,d5
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.w  $FF00B6,d4
    moveq   #3,d5
    moveq   #3,d7
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F2,d1
    bsr.w   YMWrite0
    cmpi.w  #4,RAM_ARTIC_MODE
    bne.w   .Dual1Now
    move.w  #DUAL_PLUS_DELAY,$FF00BE
    bra.w   .DualPop
.Dual1Now:
    clr.w   $FF00BE
    move.b  #$F4,d1
    bsr.w   YMWrite0
.DualPop:
    move.w  $FF00B2,d6
    moveq   #1,d7
.DualNx:
    move.w  (sp),d4
    addq.w  #1,d6
    cmpi.w  #9,d6
    blt.w   .DualScan
.DualDone:
    addq.l  #2,sp
    tst.w   $FF00BC
    beq.w   .ChkDpT1
    subq.w  #1,$FF00BC
    bne.w   .ChkDpT1
    move.b  #$28,d0
    move.b  #$F1,d1
    bsr.w   YMWrite0
.ChkDpT1:
    tst.w   $FF00BE
    beq.w   .DualMskStart
    subq.w  #1,$FF00BE
    bne.w   .DualMskStart
    move.b  #$28,d0
    move.b  #$F4,d1
    bsr.w   YMWrite0
.DualMskStart:
    clr.w   d2
    move.w  #$FFFF,d3
    lea     RAM_POLY_PCS,a3
    moveq   #1,d0
.DualMskLp:
    move.w  (a3)+,d1
    bmi.w   .DualMskNx
    bset    d1,d2
    move.w  d1,d3
.DualMskNx:
    dbf     d0,.DualMskLp
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d3,RAM_LEAD_PC
    bsr.w   UpdateLivePSGLayer
    tst.w   d7
    beq.w   .LiveDone
    bsr.w   TriggerDelayPedal
    bsr.w   DrawScreen
    rts
.PArpMode:
    bsr.w   SyncModeSlots
    move.w  d4,-(sp)
    lea     RAM_POLY_BTNS,a2
    lea     RAM_POLY_PCS,a3
    clr.w   d5
    clr.w   d7
.PaRelLp:
    move.w  (a2),d6
    bmi.w   .PaRelNx
    btst    d6,d4
    bne.w   .PaRelNx
    move.w  #$FFFF,(a2)
    move.w  #$FFFF,(a3)
    lea     RAM_SLIDE_CUR,a0
    move.w  d5,d0
    add.w   d0,d0
    move.w  #$FFFF,(a0,d0.w)
    move.b  #$28,d0
    move.b  d5,d1
    bsr.w   YMWrite0
    moveq   #1,d7
.PaRelNx:
    addq.l  #2,a2
    addq.l  #2,a3
    addq.w  #1,d5
    cmpi.w  #3,d5
    blt.w   .PaRelLp
    move.w  (sp),d4
    moveq   #0,d6
.PaAlcSc:
    btst    d6,d4
    beq.w   .PaAlcNx
    lea     RAM_POLY_BTNS,a2
    cmp.w   0(a2),d6
    beq.w   .PaAlcNx
    cmp.w   2(a2),d6
    beq.w   .PaAlcNx
    cmp.w   4(a2),d6
    beq.w   .PaAlcNx
    moveq   #0,d5
.PaFndSl:
    move.w  d5,d0
    add.w   d0,d0
    tst.w   (a2,d0.w)
    bmi.w   .PaGotSl
    addq.w  #1,d5
    cmpi.w  #3,d5
    blt.w   .PaFndSl
    bra.w   .PaAlcDn
.PaGotSl:
    move.w  d6,(a2,d0.w)
    move.w  d5,$FF00B0
    move.w  d6,$FF00B2
    bsr.w   CalcScaleDegreePitch
    move.w  d4,$FF00B4
    move.w  $FF00B0,d5
    lea     RAM_POLY_PCS,a3
    move.w  d5,d0
    add.w   d0,d0
    move.w  d1,(a3,d0.w)
    move.b  #$28,d0
    move.b  d5,d1
    bsr.w   YMWrite0
    move.w  RAM_INST_IDX,d0
    move.w  $FF00B0,d1
    bsr.w   LoadFMPatch0
    move.w  $FF00B0,d5
    cmpi.w  #1,d5
    bne.w   .PaPanOK
    move.w  RAM_INST_IDX,d0
    mulu.w  #26,d0
    lea     FMPatchBank(pc),a0
    adda.w  d0,a0
    move.b  25(a0),d1
    move.b  #$B5,d0
    bsr.w   YMWrite0
.PaPanOK:
    lea     RAM_SLIDE_CUR,a0
    move.w  $FF00B0,d5
    move.w  d5,d0
    add.w   d0,d0
    move.w  $FF00B4,d4
    move.w  d4,(a0,d0.w)
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    or.b    $FF00B0+1,d1
    bsr.w   YMWrite0
    move.w  $FF00B2,d6
    moveq   #1,d7
.PaAlcNx:
    move.w  (sp),d4
    addq.w  #1,d6
    cmpi.w  #9,d6
    blt.w   .PaAlcSc
.PaAlcDn:
    move.w  (sp)+,d4
    clr.w   d2
    move.w  #$FFFF,d3
    lea     RAM_POLY_PCS,a3
    moveq   #2,d0
.PaMskLp:
    move.w  (a3)+,d1
    bmi.w   .PaMskNx
    bset    d1,d2
    move.w  d1,d3
.PaMskNx:
    dbf     d0,.PaMskLp
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d3,RAM_LEAD_PC
    tst.w   d4
    bne.w   .PaTick
    move.b  #$28,d0
    move.b  #$04,d1
    bsr.w   YMWrite0
    clr.w   RAM_ARP_IDX
    clr.w   RAM_ARP_TIMER
    bra.w   .PaDone
.PaTick:
    subq.w  #1,RAM_ARP_TIMER
    bgt.w   .PaDone
    move.w  RAM_ARP_SPEED,d0
    add.w   d0,d0
    lea     ArpSpeedTable(pc),a0
    move.w  (a0,d0.w),RAM_ARP_TIMER
    lea     RAM_POLY_BTNS,a2
    clr.w   d5
    moveq   #0,d0
.PaCntLp:
    move.w  (a2,d0.w),d1
    bmi.w   .PaCntNx
    move.w  d5,d2
    add.w   d2,d2
    lea     RAM_NOTE_BUF+24,a0
    move.w  d1,(a0,d2.w)
    addq.w  #1,d5
.PaCntNx:
    addq.w  #2,d0
    cmpi.w  #6,d0
    blt.w   .PaCntLp
    tst.w   d5
    beq.w   .PaDone
    move.w  RAM_ARP_IDX,d0
    cmp.w   d5,d0
    blt.w   .PaIdxOK
    clr.w   d0
.PaIdxOK:
    move.w  d0,d1
    addq.w  #1,d1
    cmp.w   d5,d1
    blt.w   .PaSavNx
    clr.w   d1
.PaSavNx:
    move.w  d1,RAM_ARP_IDX
    add.w   d0,d0
    lea     RAM_NOTE_BUF+24,a0
    move.w  (a0,d0.w),d6
    move.w  RAM_LIVE_OCT,$FF00B8
    move.w  RAM_PNO_INST,$FF00B0
    move.w  RAM_PNO_OCT,RAM_LIVE_OCT
    tst.w   RAM_MODE
    beq.w   .PaSecOK
    move.w  RAM_GTR_INST,$FF00B0
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
.PaSecOK:
    bsr.w   CalcScaleDegreePitch
    move.w  $FF00B8,RAM_LIVE_OCT
    move.w  d4,$FF00B4
    move.b  #$28,d0
    move.b  #$04,d1
    bsr.w   YMWrite0
    move.w  $FF00B0,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch1
    move.w  $FF00B4,d4
    moveq   #3,d5
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F4,d1
    bsr.w   YMWrite0
    move.w  $FF00B4,RAM_DLY_P2
    tst.w   RAM_DLY_MODE
    beq.w   .PaDone
    move.w  #7,RAM_DLY_T2
.PaDone:
    bsr.w   UpdateLivePSGLayer
    tst.w   d7
    beq.w   .LiveDone
    bsr.w   DrawScreen
    rts
.DArpTrig:
    bsr.w   SyncModeSlots
    move.w  d6,$FF00B2
    move.w  RAM_LIVE_OCT,$FF00B8
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
    bsr.w   CalcScaleDegreePitch
    move.w  d4,$FF00B4
    move.w  d1,RAM_LEAD_PC
    clr.w   d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    move.w  RAM_PNO_OCT,RAM_LIVE_OCT
    move.w  $FF00B2,d6
    bsr.w   CalcScaleDegreePitch
    move.w  d4,$FF00B6
    move.w  $FF00B8,RAM_LIVE_OCT
    move.w  $FF00B4,RAM_SLIDE_CUR
    move.w  $FF00B6,RAM_SLIDE_CUR+2
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.b  #$01,d1
    bsr.w   YMWrite0
    move.w  RAM_GTR_INST,d0
    moveq   #0,d1
    bsr.w   LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    moveq   #1,d1
    bsr.w   LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    mulu.w  #26,d0
    lea     FMPatchBank(pc),a0
    adda.w  d0,a0
    move.b  25(a0),d1
    move.b  #$B5,d0
    bsr.w   YMWrite0
    move.w  $FF00B4,d4
    moveq   #0,d5
    clr.w   d7
    bsr.w   WriteVoicePitch
    move.w  $FF00B6,d4
    moveq   #1,d5
    moveq   #3,d7
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    bsr.w   YMWrite0
    move.b  #$F1,d1
    bsr.w   YMWrite0
    bsr.w   UpdateLivePSGLayer
    bsr.w   TriggerDelayPedal
    bsr.w   DrawScreen
    rts
.KillAllLive:
    move.w  #$FFFF,RAM_LIVE_BTN
    move.w  #$FFFF,RAM_LEAD_PC
    move.l  #$FFFFFFFF,RAM_SLIDE_CUR
    move.w  #$FFFF,RAM_SLIDE_CUR+4
    move.w  #$FFFF,RAM_SLIDE_TGT
    clr.w   RAM_ACTIVE_MASK
    move.l  #$FFFFFFFF,RAM_POLY_BTNS
    move.w  #$FFFF,RAM_POLY_BTNS+4
    move.l  #$FFFFFFFF,RAM_POLY_PCS
    move.w  #$FFFF,RAM_POLY_PCS+4
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.b  #$01,d1
    bsr.w   YMWrite0
    move.b  #$02,d1
    bsr.w   YMWrite0
    move.b  #$04,d1
    bsr.w   YMWrite0
    move.b  #$05,d1
    bsr.w   YMWrite0
    move.b  #$9F,PSG_PORT
    move.b  #$BF,PSG_PORT
    clr.w   RAM_DLY_T1
    clr.w   RAM_DLY_T2
    clr.w   RAM_DLY_R1
    clr.w   RAM_DLY_R2
    clr.w   RAM_ARP_IDX
    clr.w   RAM_ARP_TIMER
    rts

SyncModeSlots:
    cmpi.w  #2,RAM_MODE
    bge.w   .SmsDone
    move.w  RAM_INST_IDX,d0
    move.w  RAM_LIVE_OCT,d1
    tst.w   RAM_MODE
    bne.w   .SmsPno
    move.w  d0,RAM_GTR_INST
    move.w  d1,RAM_GTR_OCT
    rts
.SmsPno:
    move.w  d0,RAM_PNO_INST
    move.w  d1,RAM_PNO_OCT
.SmsDone:
    rts
TriggerDelayPedal:
    ; Arms/fires stereo ping-pong delay or chorus on Bank 1 Ch4 (Left $80) & Ch5 (Right $40)
    ; Bypassed in [HARM] (2) & [ARPH] (3) so 3-voice twin-lead + Moog sub-bass stay 100% full.
    move.w  RAM_DLY_MODE,d0         ; 0=OFF, 1=CHOR, 2=SLAP, 3=LONG
    beq.w   .TdpDone
    cmpi.w  #2,RAM_ARTIC_MODE
    beq.w   .TdpDone
    cmpi.w  #7,RAM_ARTIC_MODE
    beq.w   .TdpDone
    move.w  RAM_SLIDE_CUR,d4        ; Grab active live voice pitch (semitone << 4)
    bpl.w   .TdpGotP
    move.w  RAM_SLIDE_CUR+2,d4
    bpl.w   .TdpGotP
    move.w  RAM_SLIDE_CUR+4,d4
    bmi.w   .TdpDone
.TdpGotP:
    move.w  d4,RAM_DLY_P1
    move.w  d4,RAM_DLY_P2
    cmpi.w  #1,d0
    bne.w   .TdpEcho
    move.w  #1,RAM_DLY_T1           ; CHOR: fire stereo doublers immediately
    move.w  #1,RAM_DLY_T2
    rts
.TdpEcho:
    cmpi.w  #2,d0
    bne.w   .TdpLong
    move.w  #7,RAM_DLY_T1           ; SLAP: ~115 ms Tap 1 (L), ~230 ms Tap 2 (R)
    move.w  #14,RAM_DLY_T2
    rts
.TdpLong:
    move.w  #13,RAM_DLY_T1          ; LONG: ~215 ms Tap 1 (L), ~430 ms Tap 2 (R)
    move.w  #26,RAM_DLY_T2
.TdpDone:
    rts

UpdateDelayPedal:
    ; Per-frame VBlank trigger + auto Key-Off release (uses Bank 0 Ch3 in [HARM]/[ARPH] to protect Ch4 sub-bass)
    move.w  RAM_DLY_MODE,d0
    bne.w   .UdpActive
    tst.w   RAM_DLY_R1
    beq.w   .UdpOff2
    clr.w   RAM_DLY_R1
    bsr.w   .RelTap1
.UdpOff2:
    tst.w   RAM_DLY_R2
    beq.w   .UdpDone
    clr.w   RAM_DLY_R2
    move.b  #$28,d0
    move.b  #$05,d1
    bsr.w   YMWrite0
    rts
.UdpActive:
    cmpi.w  #1,d0                   ; Mode 1 (CHOR): release doublers immediately when keys are released
    bne.w   .UdpRelTimers
    tst.w   RAM_ACTIVE_MASK
    bne.w   .UdpTrig1
    tst.w   RAM_DLY_R1
    beq.w   .UdpChRel2
    clr.w   RAM_DLY_R1
    bsr.w   .RelTap1
.UdpChRel2:
    tst.w   RAM_DLY_R2
    beq.w   .UdpTrig1
    clr.w   RAM_DLY_R2
    move.b  #$28,d0
    move.b  #$05,d1
    bsr.w   YMWrite0
    bra.w   .UdpTrig1
.UdpRelTimers:
    ; Modes 2 & 3 (SLAP / LONG): auto Key-Off echo voices after gate countdown so nothing lingers
    tst.w   RAM_DLY_R1
    beq.w   .UdpRt2
    subq.w  #1,RAM_DLY_R1
    bne.w   .UdpRt2
    bsr.w   .RelTap1
.UdpRt2:
    tst.w   RAM_DLY_R2
    beq.w   .UdpTrig1
    subq.w  #1,RAM_DLY_R2
    bne.w   .UdpTrig1
    move.b  #$28,d0
    move.b  #$05,d1                 ; Key-Off Bank 1 Ch5 echo
    bsr.w   YMWrite0
.UdpTrig1:
    tst.w   RAM_DLY_T1
    beq.w   .UdpChk2
    subq.w  #1,RAM_DLY_T1
    bne.w   .UdpChk2
    move.w  #1,RAM_DLY_R1           ; Arm release latch (1=CHOR, 6=SLAP, 10=LONG)
    cmpi.w  #2,RAM_DLY_MODE
    blt.w   .UdpArm1
    move.w  #6,RAM_DLY_R1
    cmpi.w  #3,RAM_DLY_MODE
    bne.w   .UdpArm1
    move.w  #10,RAM_DLY_R1
.UdpArm1:
    cmpi.w  #2,RAM_ARTIC_MODE       ; In [HARM]/[ARPH], skip Tap 1 so [HARM] Ch1+Ch2+Ch4 stay crystal-clear!
    beq.w   .UdpChk2
    cmpi.w  #7,RAM_ARTIC_MODE
    beq.w   .UdpChk2
    cmpi.w  #5,RAM_ARTIC_MODE
    beq.w   .UdpChk2
    cmpi.w  #3,RAM_ARTIC_MODE
    beq.w   .UdpChkDual
    cmpi.w  #4,RAM_ARTIC_MODE
    bne.w   .UdpTap1Go
.UdpChkDual:
    bne.w   .UdpTap1Go
    tst.w   RAM_POLY_BTNS+2
    bpl.w   .UdpChk2
.UdpTap1Go:
    move.w  #4,RAM_DLY_C1           ; Tap 1 owns Bank 1 Ch4 ($04)
    moveq   #0,d1                   ; Bank 1 Ch4 (index 0)
    move.b  #$80,d2                 ; Pan Hard Left ($80)
    move.w  RAM_DLY_P1,d4
    moveq   #4,d7
    moveq   #12,d3
    bsr.w   .FireDlyCh
.UdpChk2:
    tst.w   RAM_DLY_T2
    beq.w   .UdpDone
    subq.w  #1,RAM_DLY_T2
    bne.w   .UdpDone
    move.w  #1,RAM_DLY_R2           ; Arm release latch (1=CHOR, 6=SLAP, 10=LONG)
    cmpi.w  #2,RAM_DLY_MODE
    blt.w   .UdpArm2
    move.w  #6,RAM_DLY_R2
    cmpi.w  #3,RAM_DLY_MODE
    bne.w   .UdpArm2
    move.w  #10,RAM_DLY_R2
.UdpArm2:
    moveq   #1,d1                   ; Bank 1 Ch5 (index 1)
    move.b  #$40,d2                 ; Pan Hard Right ($40)
    move.w  RAM_DLY_P2,d4
    moveq   #-4,d7
    moveq   #16,d3
    bsr.w   .FireDlyCh
.UdpDone:
    rts
.RelTap1:
    move.w  RAM_DLY_C1,d1           ; Key-Off exact Tap 1 owner ($02=Bank0 Ch3 or $04=Bank1 Ch4)
    beq.w   .Rt1Done
    clr.w   RAM_DLY_C1
    move.b  #$28,d0
    bsr.w   YMWrite0
.Rt1Done:
    rts
.FireTap1Ch3:
    ; Fires Tap 1 on Bank 0 Ch3 ($02 / $F2, Pan Left $80) while [HARM]/[ARPH] owns Bank 1 Ch4
    move.b  #$28,d0
    move.b  #$02,d1                 ; Key-Off Bank 0 Ch3
    bsr.w   YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #2,d1                   ; Bank 0 Ch3 (index 2)
    bsr.w   LoadFMPatch0
    move.b  #$B6,d0                 ; Pan Ch3 Hard Left ($80)
    move.b  #$80,d1
    bsr.w   YMWrite0
    cmpi.w  #1,RAM_DLY_MODE
    beq.w   .Ft3Pitch
    move.b  #$4E,d0                 ; Attenuate Ch3 Op4 carrier TL (+8 -> $1C)
    move.b  #$1C,d1
    bsr.w   YMWrite0
    move.b  #$8E,d0                 ; Set Ch3 Op4 Release Rate = 7 for clean fade
    move.b  #$57,d1
    bsr.w   YMWrite0
.Ft3Pitch:
    move.w  RAM_DLY_P1,d4
    moveq   #4,d7
    cmpi.w  #1,RAM_DLY_MODE
    beq.w   .Ft3DetOK
    clr.w   d7
.Ft3DetOK:
    moveq   #2,d5                   ; Bank 0 Ch3 (voice 2)
    bsr.w   WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F2,d1                 ; Key-On Bank 0 Ch3 ($F2)
    bsr.w   YMWrite0
    rts
.FireDlyCh:
    move.w  d1,-(sp)
    move.w  d2,-(sp)
    move.w  d3,-(sp)
    move.w  d4,-(sp)
    move.w  d7,-(sp)
    move.b  #$28,d0
    move.b  #4,d1
    add.b   8(sp),d1                ; Key-Off Bank 1 Ch4 (4) or Ch5 (5)
    bsr.w   YMWrite0
    move.w  RAM_INST_IDX,d0
    move.w  8(sp),d1
    bsr.w   LoadFMPatch1
    move.b  #$B4,d0
    add.b   8(sp),d0
    move.w  6(sp),d1                ; Pan Left ($80) or Right ($40)
    bsr.w   YMWrite1
    cmpi.w  #1,RAM_DLY_MODE
    beq.w   .FdcPitch
    move.w  4(sp),d2                ; Attenuate Op4 & Op2 carriers so Algo 4 patches never clip
    move.b  #$4C,d0
    add.b   8(sp),d0
    move.b  #$18,d1
    add.b   d2,d1
    bsr.w   YMWrite1
    move.b  #$44,d0
    add.b   8(sp),d0
    bsr.w   YMWrite1
    move.b  #$8C,d0                 ; Set Op4 & Op2 Release Rate = 7 for clean fade
    add.b   8(sp),d0
    move.b  #$57,d1
    bsr.w   YMWrite1
    move.b  #$84,d0
    add.b   8(sp),d0
    bsr.w   YMWrite1
.FdcPitch:
    move.w  (sp)+,d7
    cmpi.w  #1,RAM_DLY_MODE
    beq.w   .FdcDetOK
    clr.w   d7
.FdcDetOK:
    move.w  (sp)+,d4
    addq.l  #4,sp
    move.w  (sp)+,d5
    addq.w  #3,d5
    bsr.w   WriteVoicePitch         ; Returns with d5 = 0 (Ch4) or 1 (Ch5)
    move.b  #$28,d0
    move.b  #$F4,d1                 ; $F4 = Bank 1 Ch4 Key-On, $F5 = Bank 1 Ch5 Key-On
    add.b   d5,d1
    bsr.w   YMWrite0
    rts

UpdateLivePSGLayer:
    ; Drives SN76489 PSG Ch0 ($80) & Ch1 ($A0) for SH-1 sub-octaves, +7 fifths, Maiden 3rds, Priest 6ths/octaves & Yngwie counterpoint
    move.w  RAM_SH1_SUB,d0          ; 0=OFF, 1=-1O, 2=-2O, 3=DUO, 4=5TH, 5=SUB+5TH, 6=3RD, 7=3RD+SUB, 8=6TH, 9=OCT, 10=YNG
    beq.w   .MuteP
    tst.w   RAM_ACTIVE_MASK         ; Mute PSG immediately when no scale buttons are held
    beq.w   .MuteP
    move.w  RAM_SLIDE_CUR,d4        ; Read active FM voice pitch (semitone << 4)
    bpl.w   .BasOK
    move.w  RAM_SLIDE_CUR+2,d4
    bpl.w   .BasOK
    move.w  RAM_SLIDE_CUR+4,d4
    bmi.w   .MuteP
.BasOK:
    add.w   RAM_BEND_OFFSET,d4      ; Track real-time whammy / B / C pitch bends
    bpl.w   .PosP
    clr.w   d4
.PosP:
    lsr.w   #4,d4                   ; d4 = base semitone (0..95)
    move.w  RAM_SH1_SUB,d0
    cmpi.w  #3,d0
    bgt.w   .HiM
    move.b  #$9F,PSG_PORT           ; Modes 1-2 use Ch1 only; mute Ch0 ($9F)
    move.w  d4,d1
    subi.w  #12,d1                  ; -1 octave (-12 st)
    cmpi.w  #2,d0
    bne.w   .S1W
    subi.w  #12,d1                  ; Mode 2: -2 octaves (-24 st)
.S1W:
    moveq   #1,d2                   ; Target PSG Ch1
    cmpi.w  #3,d0
    bne.w   WritePSGSemi
    move.w  d4,-(sp)                ; Mode 3 (SUB:DUO): -1O on Ch1 + -2O on Ch0
    bsr.w   WritePSGSemi
    move.w  (sp)+,d1
    subi.w  #24,d1
    clr.w   d2
    bra.w   WritePSGSemi
.HiM:
    move.b  #$BF,PSG_PORT           ; Mute Ch1 unless dual-channel mode re-enables it
    cmpi.w  #5,d0
    bgt.w   .IntM
    cmpi.w  #5,d0
    bne.w   .Do5
    move.w  d4,-(sp)                ; Mode 5 (SUB+5TH): -1O sub on Ch1
    move.w  d4,d1
    subi.w  #12,d1
    moveq   #1,d2
    bsr.w   WritePSGSemi
    move.w  (sp)+,d4
.Do5:
    move.w  d4,d1                   ; Modes 4-5: +7 semitone power-chord fifth on Ch0
    addq.w  #7,d1
    clr.w   d2
    bra.w   WritePSGSemi
.IntM:
    cmpi.w  #9,d0
    bne.w   .NoPO
    move.w  d4,-(sp)                ; Mode 9 (OCT:PRS): -1O on Ch1 + +1O on Ch0
    move.w  d4,d1
    subi.w  #12,d1
    moveq   #1,d2
    bsr.w   WritePSGSemi
    move.w  (sp)+,d1
    addi.w  #12,d1
    clr.w   d2
    bra.w   WritePSGSemi
.NoPO:
    cmpi.w  #7,d0
    beq.w   .SubP
    cmpi.w  #10,d0
    bne.w   .NoSP
.SubP:
    move.w  d4,-(sp)                ; Modes 7 & 10: -1O pedal/sub on Ch1
    move.w  d4,d1
    subi.w  #12,d1
    moveq   #1,d2
    bsr.w   WritePSGSemi
    move.w  (sp)+,d4
    move.w  RAM_SH1_SUB,d0
.NoSP:
    moveq   #2,d3                   ; +2 scale steps = diatonic 3rd (Maiden / Yngwie)
    cmpi.w  #8,d0
    bne.w   .DoCSI
    moveq   #5,d3                   ; +5 scale steps = diatonic 6th (Judas Priest)
.DoCSI:
    bsr.w   CalcScaleInterval       ; Quantize harmony interval to active 48-scale mask
    clr.w   d2
    bra.w   WritePSGSemi
.MuteP:
    move.b  #$9F,PSG_PORT           ; Silence PSG Ch0
    move.b  #$BF,PSG_PORT           ; Silence PSG Ch1
    rts

CalcScaleInterval:
    ; Quantizes d3 scale degrees above base semitone d4 in active ScaleTable[RAM_SCALE_IDX] -> d1
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0                   ; 64 bytes per ScaleTable entry
    lea     ScaleTable(pc),a0
    adda.w  d0,a0
    move.w  (a0),d5                 ; d5 = 12-bit scale pitch mask
    lea     RAM_NOTE_BUF,a4
    clr.w   d7
    moveq   #0,d1
.CExt:
    btst    d1,d5
    beq.w   .CNx
    move.b  d1,(a4,d7.w)
    addq.w  #1,d7
.CNx:
    addq.w  #1,d1
    cmpi.w  #12,d1
    blt.w   .CExt
    tst.w   d7
    beq.w   .CFb
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts(pc),a0
    clr.w   d1
    move.b  (a0,d0.w),d1
    move.w  d4,d0
    sub.w   d1,d0
    addi.w  #24,d0
.CMod:
    cmpi.w  #12,d0
    blt.w   .CFnd
    subi.w  #12,d0
    bra.w   .CMod
.CFnd:
    clr.w   d6
.CScn:
    cmp.w   d7,d6
    bge.w   .CFb
    cmp.b   (a4,d6.w),d0
    beq.w   .CMat
    addq.w  #1,d6
    bra.w   .CScn
.CMat:
    clr.w   d2
    move.b  (a4,d6.w),d2
    add.w   d3,d6
    clr.w   d1
.CWrp:
    cmp.w   d7,d6
    blt.w   .CDn
    sub.w   d7,d6
    addi.w  #12,d1
    bra.w   .CWrp
.CDn:
    clr.w   d0
    move.b  (a4,d6.w),d0
    add.w   d0,d1
    sub.w   d2,d1
    add.w   d4,d1
    rts
.CFb:
    move.w  d4,d1
    addq.w  #3,d1
    rts

WritePSGSemi:
    ; Derives exact SN76489 10-bit period directly from FNumTables[RAM_TUNING_IDX] (any Hz!)
    ; Genesis master clock 53.693175 MHz: N_psg = 4404019 / FNum (Block 1) or 2202010 / FNum (Block 2)
.ClpL:
    cmpi.w  #21,d1                  ; Signed fold: keep >= A2 (semi 21, ~110 Hz SN76489 floor)
    bge.w   .ClpH
    addi.w  #12,d1
    bra.w   .ClpL
.ClpH:
    cmpi.w  #84,d1                  ; Fold <= C8 (semi 84)
    ble.w   .OctC
    subi.w  #12,d1
    bra.w   .ClpH
.OctC:
    subi.w  #24,d1                  ; Relative to C3 (semi 24); negative means A2..B2 (-3..-1)
    bpl.w   .PosO
    addi.w  #12,d1                  ; Map A2..B2 to index 9..11 in FNumTables
    lea     FNumTables(pc),a5
    move.w  RAM_TUNING_IDX,d0
    mulu.w  #26,d0
    adda.w  d0,a5
    add.w   d1,d1
    move.w  (a5,d1.w),d0            ; d0 = YM2612 F-Number for active concert Hz
    cmpi.w  #70,d0                  ; Guard against 68000 divu.w 16-bit quotient overflow
    blt.w   .ClampHi
    move.l  #4404019,d3             ; Block 1 exact YM2612-to-SN76489 clock constant
    divu.w  d0,d3
    bra.w   .ClampD
.PosO:
    clr.w   d5                      ; d5 = octaves above C3
.Div12:
    cmpi.w  #12,d1
    blt.w   .GotO
    subi.w  #12,d1
    addq.w  #1,d5
    bra.w   .Div12
.GotO:
    lea     FNumTables(pc),a5
    move.w  RAM_TUNING_IDX,d0
    mulu.w  #26,d0
    adda.w  d0,a5
    add.w   d1,d1
    move.w  (a5,d1.w),d0
    cmpi.w  #70,d0
    blt.w   .ClampHi
    move.l  #2202010,d3             ; Block 2 (C3..B3) exact YM2612-to-SN76489 clock constant
    divu.w  d0,d3
    lsr.w   d5,d3                   ; Halve period per octave above C3
.ClampD:
    cmpi.w  #1023,d3                ; Clamp to SN76489 10-bit max period (1023)
    ble.w   .DivOK
.ClampHi:
    move.w  #1023,d3
.DivOK:
    move.b  d2,d0                   ; d2 = PSG channel (0 or 1)
    lsl.b   #5,d0
    ori.b   #$80,d0                 ; Latch tone byte: 1 cc 0 dddd
    move.b  d3,d1
    andi.b  #$0F,d1
    or.b    d0,d1
    move.b  d1,PSG_PORT
    lsr.w   #4,d3                   ; Data tone byte: 0 0 dddddd
    andi.b  #$3F,d3
    move.b  d3,PSG_PORT
    ori.b   #$13,d0                 ; Latch volume byte: 1 cc 1 0011 (attenuation 3)
    move.b  d0,PSG_PORT
    rts

RefreshLiveBend:
    lea     RAM_SLIDE_CUR,a2
    moveq   #0,d5
.RlbLp:
    move.w  (a2)+,d4
    bmi.w   .RlbNx
    clr.w   d7
    bsr.w   WriteVoicePitch
.RlbNx:
    addq.w  #1,d5
    cmpi.w  #3,d5
    blt.w   .RlbLp
    bsr.w   UpdateLivePSGLayer    ; Re-sync PSG pitch to live pitch bend
    rts

CalcScaleDegreePitch:
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0
    lea     ScaleTable(pc),a0
    adda.w  d0,a0
    move.w  (a0),d5
    lea     RAM_NOTE_BUF,a4
    clr.w   d7
    moveq   #0,d1
.CExtPC:
    btst    d1,d5
    beq.w   .CNextPC
    move.b  d1,(a4,d7.w)
    addq.w  #1,d7
.CNextPC:
    addq.w  #1,d1
    cmpi.w  #12,d1
    blt.w   .CExtPC
    tst.w   d7
    bne.w   .CHasNotes
    clr.w   d4
    clr.w   d1
    rts
.CHasNotes:
    clr.w   d3
    move.w  d6,d0
.CWrapDeg:
    cmp.w   d7,d0
    blt.w   .CGotDeg
    sub.w   d7,d0
    addi.w  #12,d3
    bra.w   .CWrapDeg
.CGotDeg:
    clr.w   d4
    move.b  (a4,d0.w),d4
    move.w  d4,-(sp)
    add.w   d3,d4
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts(pc),a0
    clr.w   d1
    move.b  (a0,d0.w),d1
    add.w   d1,d4
    move.w  RAM_LIVE_OCT,d2
    mulu.w  #12,d2
    add.w   d2,d4
    lsl.w   #4,d4
    move.w  (sp)+,d1
    rts

UpdateLiveJamDrum:
    ; Tap Pad 2 Mode cycles 808 Groove (0..3); Hold ~0.5s (30 frames) jumps straight to OFF
    cmpi.w  #5,RAM_ARTIC_MODE
    blt.w   .JamNormal
    btst    #7,RAM_PAD2_CUR+1
    bne.w   .ClrJamHold
.JamNormal:
    move.w  RAM_PAD2_6NEW,d0
    btst    #3,d0
    beq.w   .ChkJamHold
    clr.w   RAM_JAM_HOLD
    addq.w  #1,RAM_JAM_GROOVE
    cmpi.w  #7,RAM_JAM_GROOVE
    blt.w   .JamStepOK
    clr.w   RAM_JAM_GROOVE
.JamStepOK:
    clr.w   RAM_JAM_STEP
    move.w  #1,RAM_JAM_TIMER
    tst.w   RAM_JAM_GROOVE
    beq.w   .JamOff
    move.b  #$2B,d0
    move.b  #$80,d1
    bsr.w   YMWrite0
    bra.w   .JamRedraw
.ChkJamHold:
    move.w  RAM_PAD2_6CUR,d0
    btst    #3,d0
    beq.w   .ClrJamHold
    tst.w   RAM_JAM_GROOVE
    beq.w   .ChkJamRun
    addq.w  #1,RAM_JAM_HOLD
    cmpi.w  #30,RAM_JAM_HOLD
    blt.w   .ChkJamRun
    clr.w   RAM_JAM_GROOVE
    clr.w   RAM_JAM_HOLD
    bra.w   .JamOff
.ClrJamHold:
    clr.w   RAM_JAM_HOLD
    bra.w   .ChkJamRun
.JamOff:
    move.b  #$FF,PSG_PORT
    clr.w   RAM_DAC_REM
.JamRedraw:
    bsr.w   DrawScreen
.ChkJamRun:
    move.w  RAM_JAM_GROOVE,d0
    beq.w   .JamDone
    subq.w  #1,RAM_JAM_TIMER
    bgt.w   .JamDone
    move.w  #7,RAM_JAM_TIMER      ; ~128 BPM 16th-note groove
    subq.w  #1,d0
    lsl.w   #4,d0               ; 16 bytes per pattern
    lea     JamPatterns(pc),a0
    adda.w  d0,a0
    move.w  RAM_JAM_STEP,d1
    clr.w   d4
    move.b  (a0,d1.w),d4
    bsr.w   StartDACDrum
    addq.w  #1,RAM_JAM_STEP
    andi.w  #15,RAM_JAM_STEP
.JamDone:
    rts

InitVDP:
    lea     VDPRegs(pc),a0
    moveq   #18,d0
    move.w  #$8000,d1
.VReg:
    move.b  (a0)+,d1
    move.w  d1,VDP_CTRL
    addi.w  #$0100,d1
    dbf     d0,.VReg
    move.l  #$40000003,VDP_CTRL
    move.w  #$07FF,d0
.ClrVRAM:
    move.l  #0,VDP_DATA     ; BlastEm-safe write-only VRAM clear (no RMW read)
    dbf     d0,.ClrVRAM
    rts
VDPRegs:
    dc.b $04,$74,$30,$3C,$07,$6C,$00,$00,$00,$00,$FF,$00,$81,$3F,$00,$02,$01,$00,$00
    even

LoadTiles:
    move.l  #$44000000,VDP_CTRL
    lea     Font1BPP(pc),a0
    move.w  #767,d0
.TileLoop:
    move.b  (a0)+,d1
    clr.l   d2
    moveq   #7,d3
.PixLoop:
    lsl.l   #4,d2
    btst    d3,d1
    beq.w   .PixZero
    ori.l   #1,d2
.PixZero:
    dbf     d3,.PixLoop
    move.l  d2,VDP_DATA
    dbf     d0,.TileLoop
    move.l  #$4C000000,VDP_CTRL
    moveq   #0,d4
.SolidLoop:
    move.l  d4,d2
    move.l  d4,d1
    lsl.l   #4,d1
    or.l    d1,d2
    move.l  d2,d1
    lsl.l   #8,d1
    or.l    d1,d2
    move.l  d2,d1
    swap    d1
    or.l    d1,d2
    moveq   #7,d3
.SolidRow:
    move.l  d2,VDP_DATA
    dbf     d3,.SolidRow
    addq.w  #1,d4
    cmpi.w  #8,d4
    blt.w   .SolidLoop
    rts

ApplyPalette:
    move.l  #$C0000000,VDP_CTRL
    move.w  RAM_PAL_IDX,d0
    lsl.w   #4,d0
    lea     Palettes(pc),a0
    adda.w  d0,a0
    moveq   #7,d1
.PalLoop:
    move.w  (a0)+,VDP_DATA
    dbf     d1,.PalLoop
    rts
Palettes:
    dc.w $0000,$0EEE,$0222,$04E4,$0A62,$0EE0,$0626,$0000
    dc.w $0CEE,$0000,$08AA,$002A,$0ACC,$004E,$0EEE,$0222
    dc.w $0204,$06EE,$0214,$0C4E,$0428,$0EE0,$0608,$0204
    dc.w $0210,$0EEE,$0421,$00AE,$0A62,$00EE,$0214,$0210

DrawScreen:
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0
    lea     ScaleTable(pc),a3
    adda.w  d0,a3
    move.w  (a3)+,d5
    move.l  #$C0060000,VDP_CTRL
    move.w  RAM_SCALE_IDX,d0
    mulu.w  #6,d0
    lea     ScaleColors(pc),a1
    adda.w  d0,a1
    move.w  (a1)+,VDP_DATA
    move.w  (a1)+,VDP_DATA
    move.w  (a1)+,VDP_DATA
    move.l  #$40840003,VDP_CTRL
    lea     TitleBanner(pc),a0
    moveq   #35,d1
    bsr.w   PrintFixed
    cmpi.w  #2,RAM_MODE
    beq.w   .HeaderJukebox
    tst.w   RAM_PB_IDX
    bpl.w   .HeaderPlaybook
    move.l  #$41040003,VDP_CTRL
    move.l  a3,a0
    moveq   #29,d1
    bsr.w   PrintFixed
    lea     ModeTagGtr(pc),a0
    tst.w   RAM_MODE
    beq.w   .PrMode
    lea     ModeTagPno(pc),a0
.PrMode:
    moveq   #5,d1
    bsr.w   PrintFixed
    move.l  #$41840003,VDP_CTRL
    lea     30(a3),a0
    moveq   #31,d1
    bsr.w   PrintFixed
    move.w  RAM_KEY_ROOT,d0
    lsl.w   #2,d0
    lea     KeyNames(pc),a0
    adda.w  d0,a0
    moveq   #3,d1
    bsr.w   PrintFixed
    bra.w   .DrawTorus
.HeaderPlaybook:
    move.w  RAM_PB_IDX,d0
    mulu.w  #168,d0
    lea     PlaybookTable(pc),a2
    adda.w  d0,a2
    move.l  #$41040003,VDP_CTRL
    move.l  a2,a0
    moveq   #29,d1
    bsr.w   PrintFixed
    lea     ModeTagGtr(pc),a0
    tst.w   RAM_MODE
    beq.w   .PrPBMode
    lea     ModeTagPno(pc),a0
.PrPBMode:
    moveq   #5,d1
    bsr.w   PrintFixed
    move.l  #$41840003,VDP_CTRL
    lea     32(a2),a0
    move.w  RAM_PB_STAGE,d0
    mulu.w  #34,d0
    adda.w  d0,a0
    addq.l  #2,a0
    moveq   #31,d1
    bsr.w   PrintFixed
    move.w  RAM_KEY_ROOT,d0
    lsl.w   #2,d0
    lea     KeyNames(pc),a0
    adda.w  d0,a0
    moveq   #3,d1
    bsr.w   PrintFixed
    bra.w   .DrawTorus
.HeaderJukebox:
    move.w  RAM_TRACK_IDX,d0
    mulu.w  #70,d0
    lea     AlbumTable,a2
    adda.w  d0,a2
    move.l  #$41040003,VDP_CTRL
    lea     8(a2),a0
    moveq   #29,d1
    bsr.w   PrintFixed
    lea     ModeTagAlb(pc),a0
    moveq   #5,d1
    bsr.w   PrintFixed
    move.l  #$41840003,VDP_CTRL
    lea     38(a2),a0
    moveq   #31,d1
    bsr.w   PrintFixed
    move.w  RAM_KEY_ROOT,d0
    lsl.w   #2,d0
    lea     KeyNames(pc),a0
    adda.w  d0,a0
    moveq   #3,d1
    bsr.w   PrintFixed
.DrawTorus:
    lea     TorusCoords(pc),a2
    moveq   #0,d6
.TorusLoop:
    move.w  (a2)+,d0
    move.w  #$0064,d2
    btst    d6,d5
    beq.w   .DrawNode
    move.w  #$0063,d2
    tst.w   d6
    bne.w   .CheckLive
    move.w  #$0065,d2
.CheckLive:
    cmpi.w  #2,RAM_MODE
    beq.w   .CheckLead
    move.w  RAM_ACTIVE_MASK,d1
    btst    d6,d1
    beq.w   .CheckLead
    move.w  #$0065,d2
.CheckLead:
    cmp.w   RAM_LEAD_PC,d6
    bne.w   .DrawNode
    move.w  #$0065,d2
.DrawNode:
    bsr.w   Draw2x2
    addq.w  #1,d6
    cmpi.w  #12,d6
    blt.w   .TorusLoop
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts(pc),a4
    move.b  (a4,d0.w),d4
    moveq   #0,d6
.StripLoop:
    move.w  d6,d7
    cmpi.w  #12,d7
    blt.w   .ModOK
    subi.w  #12,d7
.ModOK:
    move.w  #$0064,d2
    cmpi.w  #1,RAM_MODE
    bne.w   .CheckActive
    move.w  d7,d1
    add.w   d4,d1
    cmpi.w  #12,d1
    blt.w   .AbsOK
    subi.w  #12,d1
.AbsOK:
    move.w  #$0066,d2
    lea     BlackKeyMask(pc),a5
    tst.b   (a5,d1.w)
    beq.w   .CheckActive
    move.w  #$0067,d2
.CheckActive:
    btst    d7,d5
    beq.w   .PlotCell
    move.w  #$0063,d2
    tst.w   d6
    bne.w   .CheckStripLive
    move.w  #$0065,d2
.CheckStripLive:
    cmpi.w  #2,RAM_MODE
    beq.w   .ChkSL
    move.w  RAM_ACTIVE_MASK,d1
    btst    d7,d1
    beq.w   .ChkSL
    move.w  #$0065,d2
.ChkSL:
    cmp.w   RAM_LEAD_PC,d7
    bne.w   .PlotCell
    move.w  #$0065,d2
.PlotCell:
    move.w  #18,d0
    add.w   d6,d0
    add.w   d0,d0
    addi.w  #$0480,d0
    bsr.w   PlotVBar3
    addq.w  #1,d6
    cmpi.w  #16,d6
    blt.w   .StripLoop
    cmpi.w  #2,RAM_MODE
    beq.w   .SkI
    move.l  #$4A840003,VDP_CTRL
    move.w  RAM_INST_IDX,d0
    mulu.w  #24,d0
    lea     PatchNames(pc),a0
    adda.w  d0,a0
    moveq   #23,d1
    bsr.w   PrintFixed
    move.l  #$4AB40003,VDP_CTRL
    move.w  RAM_LIVE_OCT,d0
    subq.w  #1,d0
    mulu.w  #6,d0
    lea     OctNames(pc),a0
    adda.w  d0,a0
    moveq   #5,d1
    bsr.w   PrintFixed
    move.l  #$4B140003,VDP_CTRL
    move.w  RAM_ARTIC_MODE,d0
    mulu.w  #7,d0
    lea     ArticNames(pc),a0
    adda.w  d0,a0
    moveq   #6,d1
    bsr.w   PrintFixed
    move.l  #$4B220003,VDP_CTRL
    move.w  RAM_JAM_GROOVE,d0
    mulu.w  #6,d0
    lea     JamNames(pc),a0
    adda.w  d0,a0
    moveq   #5,d1
    bsr.w   PrintFixed
    move.l  #$4B940003,VDP_CTRL
    move.w  RAM_SH1_SUB,d0
    lsl.w   #3,d0
    lea     SubNames(pc),a0
    adda.w  d0,a0
    moveq   #7,d1
    bsr.w   PrintFixed
    move.l  #$4BA60003,VDP_CTRL
    move.w  RAM_DLY_MODE,d0
    lsl.w   #3,d0
    lea     DlyNames(pc),a0
    adda.w  d0,a0
    moveq   #7,d1
    bsr.w   PrintFixed
.SkI:
    move.l  #$4AC20003,VDP_CTRL
    cmpi.w  #2,RAM_MODE
    beq.w   .DrawTuneLbl
    cmpi.w  #5,RAM_ARTIC_MODE
    blt.w   .DrawTuneLbl
    move.w  RAM_ARP_SPEED,d0
    mulu.w  #6,d0
    lea     ArpSpdNames(pc),a0
    adda.w  d0,a0
    moveq   #5,d1
    bsr.w   PrintFixed
    bra.w   .DoneTopRightLbl
.DrawTuneLbl:
    move.w  RAM_TUNING_IDX,d0
    mulu.w  #6,d0
    lea     TuneNames(pc),a0
    adda.w  d0,a0
    moveq   #5,d1
    bsr.w   PrintFixed
.DoneTopRightLbl:
    move.l  #$4C040003,VDP_CTRL
    lea     HelpBanner(pc),a0
    moveq   #35,d1
    bsr.w   PrintFixed
    move.l  #$4D040003,VDP_CTRL
    lea     DedicationTxt(pc),a0
    moveq   #35,d1
    bsr.w   PrintFixed
    rts
PrintFixed:
    clr.w   d0
    move.b  (a0)+,d0
    move.w  d0,VDP_DATA
    dbf     d1,PrintFixed
    rts
Draw2x2:
    move.w  d0,d1
    bsr.w   SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d2,VDP_DATA
    move.w  d0,d1
    addi.w  #128,d1
    bsr.w   SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d2,VDP_DATA
    rts
PlotVBar3:
    move.w  d0,d1
    bsr.w   SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d0,d1
    addi.w  #128,d1
    bsr.w   SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d0,d1
    addi.w  #256,d1
    bsr.w   SetPlaneA
    move.w  d2,VDP_DATA
    rts
SetPlaneA:
    andi.l  #$0000FFFF,d1
    ori.w   #$4000,d1
    swap    d1
    ori.l   #$00000003,d1
    move.l  d1,VDP_CTRL
    rts
TorusCoords:
    dc.w (6*64+8)*2,(6*64+10)*2,(8*64+12)*2,(10*64+12)*2,(12*64+12)*2,(14*64+10)*2
    dc.w (14*64+8)*2,(14*64+6)*2,(12*64+4)*2,(10*64+4)*2,(8*64+4)*2,(6*64+6)*2
RootShifts:   dc.b 0,1,2,3,4,5,6,7,8,9,10,11
BlackKeyMask: dc.b 0,1,0,1,0,0,1,0,1,0,1,0
TitleBanner:  dc.b '12-TONE TORUS & M68K ALBUM ROM  CC0 '
ModeTagGtr:   dc.b ' [GTR]'
ModeTagPno:   dc.b ' [PNO]'
ModeTagAlb:   dc.b ' [ALB]'
KeyNames:     dc.b ' [C]','[C#]',' [D]','[Eb]',' [E]',' [F]','[F#]',' [G]','[Ab]',' [A]','[Bb]',' [B]'
HelpBanner:   dc.b 'DPAD:SC A:MODE B:KEY C:COLOR ST:PLAY'
DedicationTxt:dc.b 'DEDICATED TO MIRCEA KITSUNE & MJ CC0'
PatchNames:
    dc.b 'INST 00: SHRED LEAD GTR '
    dc.b 'INST 01: HARPSICHORD    '
    dc.b 'INST 02: JP86 SYNTHBRASS'
    dc.b 'INST 03: G-FUNK WHISTLE '
    dc.b 'INST 04: SLAP/PICK BASS '
    dc.b 'INST 05: MJ VOX-CLAV    '
    dc.b 'INST 06: CATHEDRAL ORGAN'
    dc.b 'INST 07: CLEAN NYLON GTR'
    dc.b 'INST 08: PALM CHUG GTR  '
    dc.b 'INST 09: MOOG SUB BASS  '
    dc.b 'INST 10: TUBULAR BELL   '
    dc.b 'INST 11: SYNTH STRINGS  '
    dc.b 'INST 12: PINCH HARMONIC '
    dc.b 'INST 13: FRETLESS BASS  '
    dc.b 'INST 14: 12-STR ACOUSTIC'
    dc.b 'INST 15: CHOIR PAD      '
    dc.b 'INST 16: FUNK CLAVINET  '
    dc.b 'INST 17: ACID SYNTH LEAD'
    dc.b 'INST 18: CELESTA CHIME  '
    dc.b 'INST 19: ORCHESTRA HORN '
    dc.b 'INST 20: DOOM FUZZ GTR  '
    dc.b 'INST 21: METAL PICK BASS'
    dc.b 'INST 22: ELECTRIC PIANO '
    dc.b 'INST 23: EURO SYN PLUCK '
    dc.b 'INST 24: JAPANESE KOTO  '
    dc.b 'INST 25: 80S FM MARIMBA '
    dc.b 'INST 26: OBERHEIM BRASS '
    dc.b 'INST 27: TALKBOX LEAD   '
    dc.b 'INST 28: 808 SUB SINE   '
    dc.b 'INST 29: GATED SYN STAB '
    dc.b 'INST 30: CRYSTAL MUS BOX'
    dc.b 'INST 31: HAMMOND B3 ORG '
OctNames:     dc.b ' OCT:1',' OCT:2',' OCT:3',' OCT:4',' OCT:5',' OCT:6',' OCT:7'
TuneNames:    dc.b ' 440HZ',' 432HZ',' 444HZ',' 415HZ'
ArpSpeedTable:dc.w 6,4,3,2,1,18,12,9 ; 0=NRM(6),1=FST(4),2=SHD(3),3=HYP(2),4=60H(1),5=XSL(18),6=SLW(12),7=MED(9)
ArpSpdNames:  dc.b 'SP:NRM','SP:FST','SP:SHD','SP:HYP','SP:60H','SP:XSL','SP:SLW','SP:MED'
JamNames:     dc.b ' [OFF]',' [ROC]',' [DOM]',' [FNK]',' [GLP]',' [PNK]',' [HMR]'
ArticNames:   dc.b '[POLY] ','[LEGA] ','[HARM] ','[DUAL] ','[DUAL+]','[P+ARP]','[D+ARP]','[ARPH] ','[ARP]  '
SubNames:     dc.b 'PSG:OFF ','SUB:-1O ','SUB:-2O ','SUB:DUO ','5TH:+7  ','SUB+5TH ','3RD:MDN ','MDN+SUB ','6TH:PRS ','OCT:PRS ','YNG:3+O '
DlyNames:     dc.b 'DLY:OFF ','DLY:CHOR','DLY:SLAP','DLY:LONG'
JamPatterns:
    dc.b 1,0,3,0,2,0,3,0,1,0,3,0,2,0,3,0 ; 1: Rock 4/4
    dc.b 1,0,0,3,2,0,0,3,1,0,1,0,2,0,3,0 ; 2: Doom Heavy
    dc.b 1,0,3,1,2,0,3,0,0,1,3,0,2,1,3,3 ; 3: Cyber-Funk
    dc.b 1,0,1,1,2,0,1,1,1,0,1,1,2,0,3,3 ; 4: Maiden Gallop
    dc.b 1,1,1,1,2,1,1,1,1,1,1,1,2,1,3,1 ; 5: Priest Painkiller
    dc.b 1,0,3,0,2,0,1,1,1,0,3,0,2,0,2,0 ; 6: Hammer & Anvil
    even
Font1BPP:
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $18,$18,$18,$18,$18,$00,$18,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $24,$7E,$24,$24,$7E,$24,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $38,$6C,$38,$76,$CC,$76,$00,$00
    dc.b $18,$18,$30,$00,$00,$00,$00,$00
    dc.b $0C,$18,$30,$30,$30,$18,$0C,$00
    dc.b $30,$18,$0C,$0C,$0C,$18,$30,$00
    dc.b $00,$24,$18,$7E,$18,$24,$00,$00
    dc.b $00,$18,$18,$7E,$18,$18,$00,$00
    dc.b $00,$00,$00,$00,$00,$18,$18,$30
    dc.b $00,$00,$00,$7E,$00,$00,$00,$00
    dc.b $00,$00,$00,$00,$00,$18,$18,$00
    dc.b $06,$0C,$18,$30,$60,$40,$00,$00
    dc.b $3C,$66,$6E,$76,$66,$3C,$00,$00
    dc.b $18,$38,$18,$18,$18,$7E,$00,$00
    dc.b $3C,$66,$0C,$18,$30,$7E,$00,$00
    dc.b $3C,$66,$1C,$06,$66,$3C,$00,$00
    dc.b $0C,$1C,$3C,$6C,$7E,$0C,$00,$00
    dc.b $7E,$60,$7C,$06,$66,$3C,$00,$00
    dc.b $1C,$30,$7C,$66,$66,$3C,$00,$00
    dc.b $7E,$06,$0C,$18,$30,$30,$00,$00
    dc.b $3C,$66,$3C,$66,$66,$3C,$00,$00
    dc.b $3C,$66,$3E,$06,$0C,$38,$00,$00
    dc.b $00,$18,$18,$00,$18,$18,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $18,$3C,$66,$7E,$66,$66,$00,$00
    dc.b $7C,$66,$7C,$66,$66,$7C,$00,$00
    dc.b $3C,$66,$60,$60,$66,$3C,$00,$00
    dc.b $78,$6C,$66,$66,$6C,$78,$00,$00
    dc.b $7E,$60,$7C,$60,$60,$7E,$00,$00
    dc.b $7E,$60,$7C,$60,$60,$60,$00,$00
    dc.b $3C,$66,$60,$6E,$66,$3E,$00,$00
    dc.b $66,$66,$7E,$66,$66,$66,$00,$00
    dc.b $3C,$18,$18,$18,$18,$3C,$00,$00
    dc.b $1E,$0C,$0C,$0C,$6C,$38,$00,$00
    dc.b $66,$6C,$78,$78,$6C,$66,$00,$00
    dc.b $60,$60,$60,$60,$60,$7E,$00,$00
    dc.b $63,$77,$7F,$6B,$63,$63,$00,$00
    dc.b $66,$76,$7E,$7E,$6E,$66,$00,$00
    dc.b $3C,$66,$66,$66,$66,$3C,$00,$00
    dc.b $7C,$66,$66,$7C,$60,$60,$00,$00
    dc.b $3C,$66,$66,$6E,$3C,$0E,$00,$00
    dc.b $7C,$66,$66,$7C,$6C,$66,$00,$00
    dc.b $3C,$60,$3C,$06,$06,$3C,$00,$00
    dc.b $7E,$18,$18,$18,$18,$18,$00,$00
    dc.b $66,$66,$66,$66,$66,$3C,$00,$00
    dc.b $66,$66,$66,$66,$3C,$18,$00,$00
    dc.b $63,$63,$6B,$7F,$77,$63,$00,$00
    dc.b $66,$3C,$18,$3C,$66,$66,$00,$00
    dc.b $66,$66,$3C,$18,$18,$18,$00,$00
    dc.b $7E,$0C,$18,$30,$60,$7E,$00,$00
    dc.b $3C,$30,$30,$30,$30,$3C,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $3C,$0C,$0C,$0C,$0C,$3C,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00
    dc.b $00,$00,$00,$00,$00,$00,$00,$00

; ----------------------------------------------------------------------------
; SECTION 7: 48-SCALE COMPENDIUM DATA (ScaleTable & ScaleColors)
; ----------------------------------------------------------------------------
SCALE_COUNT equ 48
ScaleTable:
    dc.w $09AD
    dc.b '01/48 HARMONIC MINOR          '
    dc.b '1  2  B3  4  5  B6  7 * W - H - '
    dc.w $05B3
    dc.b '02/48 PHRYGIAN DOMINANT       '
    dc.b '1  B2  3  4  5  B6  B7 * H - AUG'
    dc.w $05AD
    dc.b '03/48 NATURAL MINOR (AEOLIAN) '
    dc.b '1  2  B3  4  5  B6  B7 * W - H -'
    dc.w $04E9
    dc.b '04/48 MINOR BLUES             '
    dc.b '1  B3  4  B5  5  B7 * M3 - W - H'
    dc.w $05AB
    dc.b '05/48 PHRYGIAN                '
    dc.b '1  B2  B3  4  5  B6  B7 * H - W '
    dc.w $056B
    dc.b '06/48 LOCRIAN                 '
    dc.b '1  B2  B3  4  B5  B6  B7 * H - W'
    dc.w $0249
    dc.b '07/48 DIMINISHED 7TH ARPEGGIO '
    dc.b '1  B3  B5  BB7 * M3 - M3 - M3 - '
    dc.w $09CD
    dc.b '08/48 HUNGARIAN MINOR         '
    dc.b '1  2  B3  #4  5  B6  7 * W - H -'
    dc.w $09B3
    dc.b '09/48 DOUBLE HARMONIC MAJOR   '
    dc.b '1  B2  3  4  5  B6  7 * H - AUG2'
    dc.w $0973
    dc.b '10/48 PERSIAN SCALE           '
    dc.b '1  B2  3  4  B5  B6  7 * H - AUG'
    dc.w $09AB
    dc.b '11/48 NEAPOLITAN MINOR        '
    dc.b '1  B2  B3  4  5  B6  7 * H - W -'
    dc.w $0AAB
    dc.b '12/48 NEAPOLITAN MAJOR        '
    dc.b '1  B2  B3  4  5  6  7 * H - W - '
    dc.w $0D53
    dc.b '13/48 ENIGMATIC SCALE         '
    dc.b '1  B2  3  #4  #5  #6  7 * H - AU'
    dc.w $06D9
    dc.b '14/48 HUNGARIAN MAJOR         '
    dc.b '1  #2  3  #4  5  6  B7 * AUG2 - '
    dc.w $06CD
    dc.b '15/48 UKRAINIAN DORIAN        '
    dc.b '1  2  B3  #4  5  6  B7 * W - H -'
    dc.w $05BB
    dc.b '16/48 FLAMENCO MODE           '
    dc.b '1  B2  B3  3  4  5  B6  B7 * H -'
    dc.w $05AB
    dc.b '17/48 ARABIC MAQAM BAYATI     '
    dc.b '1  B2  B3  4  5  B6  B7 * H - W '
    dc.w $0AB5
    dc.b '18/48 MAJOR (IONIAN)          '
    dc.b '1  2  3  4  5  6  7 * W - W - H '
    dc.w $06AD
    dc.b '19/48 DORIAN                  '
    dc.b '1  2  B3  4  5  6  B7 * W - H - '
    dc.w $0AD5
    dc.b '20/48 LYDIAN                  '
    dc.b '1  2  3  #4  5  6  7 * W - W - W'
    dc.w $06B5
    dc.b '21/48 MIXOLYDIAN              '
    dc.b '1  2  3  4  5  6  B7 * W - W - H'
    dc.w $04A9
    dc.b '22/48 MINOR PENTATONIC        '
    dc.b '1  B3  4  5  B7 * M3 - W - W - M'
    dc.w $0295
    dc.b '23/48 MAJOR PENTATONIC        '
    dc.b '1  2  3  5  6 * W - W - M3 - W -'
    dc.w $029D
    dc.b '24/48 BLUES MAJOR             '
    dc.b '1  2  B3  3  5  6 * W - H - H - '
    dc.w $018D
    dc.b '25/48 HIRAJOSHI               '
    dc.b '1  2  B3  5  B6 * W - H - M3 - H'
    dc.w $04A3
    dc.b '26/48 INSEN                   '
    dc.b '1  B2  4  5  B7 * H - M3 - W - M'
    dc.w $0463
    dc.b '27/48 IWATO                   '
    dc.b '1  B2  4  B5  B7 * H - M3 - H - '
    dc.w $028D
    dc.b '28/48 KUMOI                   '
    dc.b '1  2  B3  5  6 * W - H - M3 - W '
    dc.w $018B
    dc.b '29/48 PELOG (BALINESE)        '
    dc.b '1  B2  B3  5  B6 * H - W - M3 - '
    dc.w $0AAD
    dc.b '30/48 MELODIC MINOR (JAZZ MINO'
    dc.b '1  2  B3  4  5  6  7 * W - H - W'
    dc.w $055B
    dc.b '31/48 ALTERED (SUPER LOCRIAN) '
    dc.b '1  B2  B3  B4  B5  B6  B7 * H - '
    dc.w $06D5
    dc.b '32/48 LYDIAN DOMINANT         '
    dc.b '1  2  3  #4  5  6  B7 * W - W - '
    dc.w $06AB
    dc.b '33/48 PHRYGIAN #6 (DORIAN B2) '
    dc.b '1  B2  B3  4  5  6  B7 * H - W -'
    dc.w $0B55
    dc.b '34/48 LYDIAN AUGMENTED        '
    dc.b '1  2  3  #4  #5  6  7 * W - W - '
    dc.w $05B5
    dc.b '35/48 MIXOLYDIAN B6 (HINDU)   '
    dc.b '1  2  3  4  5  B6  B7 * W - W - '
    dc.w $056D
    dc.b '36/48 LOCRIAN #2              '
    dc.b '1  2  B3  4  B5  B6  B7 * W - H '
    dc.w $0555
    dc.b '37/48 WHOLE-TONE SCALE        '
    dc.b '1  2  3  #4  #5  B7 * W - W - W '
    dc.w $06DB
    dc.b '38/48 DIMINISHED (HALF-WHOLE) '
    dc.b '1  B2  B3  3  #4  5  6  B7 * H -'
    dc.w $0B6D
    dc.b '39/48 DIMINISHED (WHOLE-HALF) '
    dc.b '1  2  B3  4  B5  B6  6  7 * W - '
    dc.w $0999
    dc.b '40/48 AUGMENTED (HEXATONIC)   '
    dc.b '1  B3  3  5  #5  7 * M3 - H - M3'
    dc.w $0655
    dc.b '41/48 PROMETHEUS (MYSTIC)     '
    dc.b '1  2  3  #4  6  B7 * W - W - W -'
    dc.w $0EB5
    dc.b '42/48 DOMINANT BEBOP          '
    dc.b '1  2  3  4  5  6  B7  7 * W - W '
    dc.w $0089
    dc.b '43/48 MINOR TRIAD             '
    dc.b '1  B3  5 * M3 - M3 - P4         '
    dc.w $0091
    dc.b '44/48 MAJOR TRIAD             '
    dc.b '1  3  5 * M3 - M3 - P4          '
    dc.w $0049
    dc.b '45/48 DIMINISHED TRIAD        '
    dc.b '1  B3  B5 * M3 - M3 - AUG4      '
    dc.w $0111
    dc.b '46/48 AUGMENTED TRIAD         '
    dc.b '1  3  #5 * M3 - M3 - M3         '
    dc.w $0491
    dc.b '47/48 DOMINANT 7TH            '
    dc.b '1  3  5  B7 * M3 - M3 - M3 - W  '
    dc.w $0493
    dc.b '48/48 DOMINANT 7B9            '
    dc.b '1  B2  3  5  B7 * H - AUG2 - M3 '
ScaleColors:
    dc.w $0E46,$0402,$0824
    dc.w $006C,$0022,$0048
    dc.w $0C62,$0420,$0842
    dc.w $0880,$0220,$0460
    dc.w $0C44,$0402,$0822
    dc.w $0644,$0220,$0442
    dc.w $022C,$0004,$0228
    dc.w $0C28,$0402,$0826
    dc.w $042C,$0004,$0228
    dc.w $0C2A,$0202,$0826
    dc.w $0C42,$0220,$0822
    dc.w $0A80,$0220,$0840
    dc.w $004C,$0024,$0048
    dc.w $006C,$0022,$0048
    dc.w $0680,$0220,$0460
    dc.w $022A,$0002,$0006
    dc.w $004A,$0022,$0026
    dc.w $0482,$0220,$0260
    dc.w $0A80,$0220,$0660
    dc.w $0086,$0022,$0064
    dc.w $008C,$0022,$0048
    dc.w $0C62,$0420,$0842
    dc.w $0482,$0020,$0240
    dc.w $0860,$0220,$0640
    dc.w $062C,$0204,$0428
    dc.w $0428,$0202,$0206
    dc.w $0A26,$0202,$0624
    dc.w $062A,$0202,$0406
    dc.w $042C,$0004,$0228
    dc.w $0C44,$0402,$0822
    dc.w $022C,$0004,$0228
    dc.w $0880,$0220,$0460
    dc.w $0E46,$0402,$0824
    dc.w $0482,$0220,$0260
    dc.w $004C,$0024,$0048
    dc.w $0644,$0220,$0442
    dc.w $0A80,$0220,$0840
    dc.w $022A,$0002,$0006
    dc.w $0C26,$0202,$0824
    dc.w $0660,$0220,$0440
    dc.w $0C44,$0200,$0822
    dc.w $004A,$0022,$0026
    dc.w $0C26,$0202,$0824
    dc.w $0482,$0020,$0240
    dc.w $022A,$0002,$0006
    dc.w $0860,$0220,$0640
    dc.w $006C,$0022,$0048
    dc.w $0C28,$0402,$0826

; ----------------------------------------------------------------------------
; SECTION 7B: 64-ENTRY MODULATION PLAYBOOK + 48-SCALE TRANSITIONS (168 B/ENTRY)
; ----------------------------------------------------------------------------
PLAYBOOK_COUNT equ 64
PlaybookTable:
    dc.b 'PB 01/64: NEOCLASSICAL V7B9 CA'
    dc.b 3,0
    dc.b 0,0
    dc.b 'STG 1/3: HARMONIC MINOR (+0)    '
    dc.b 1,7
    dc.b 'STG 2/3: PHRYGIAN DOMINANT (+7) '
    dc.b 6,11
    dc.b 'STG 3/3: DIMINISHED 7TH ARPEGGIO'
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 02/64: HEAVY METAL CHORUS L'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 18,0
    dc.b 'STG 2/3: DORIAN (+0)            '
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 03/64: DOOM & THRASH HALF-S'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 4,0
    dc.b 'STG 2/3: PHRYGIAN (+0)          '
    dc.b 5,0
    dc.b 'STG 3/3: LOCRIAN (+0)           '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 04/64: SYMMETRICAL DIMINISH'
    dc.b 3,0
    dc.b 0,0
    dc.b 'STG 1/3: HARMONIC MINOR (+0)    '
    dc.b 6,0
    dc.b 'STG 2/3: DIMINISHED 7TH ARPEGGIO'
    dc.b 0,3
    dc.b 'STG 3/3: HARMONIC MINOR (+3)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 05/64: BYZANTINE & ARABIC M'
    dc.b 3,0
    dc.b 1,0
    dc.b 'STG 1/3: PHRYGIAN DOMINANT (+0) '
    dc.b 8,0
    dc.b 'STG 2/3: DOUBLE HARMONIC MAJOR ('
    dc.b 7,5
    dc.b 'STG 3/3: HUNGARIAN MINOR (+5)   '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 06/64: JAPANESE KOTO & DARK'
    dc.b 3,0
    dc.b 4,0
    dc.b 'STG 1/3: PHRYGIAN (+0)          '
    dc.b 25,0
    dc.b 'STG 2/3: INSEN (+0)             '
    dc.b 24,0
    dc.b 'STG 3/3: HIRAJOSHI (+0)         '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 07/64: JAZZ-METAL & FUSION '
    dc.b 3,0
    dc.b 29,0
    dc.b 'STG 1/3: MELODIC MINOR (JAZZ MIN'
    dc.b 30,11
    dc.b 'STG 2/3: ALTERED (SUPER LOCRIAN)'
    dc.b 31,5
    dc.b 'STG 3/3: LYDIAN DOMINANT (+5)   '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 08/64: BAROQUE PICARDY THIR'
    dc.b 3,0
    dc.b 42,0
    dc.b 'STG 1/3: MINOR TRIAD (+0)       '
    dc.b 44,11
    dc.b 'STG 2/3: DIMINISHED TRIAD (+11) '
    dc.b 43,0
    dc.b 'STG 3/3: MAJOR TRIAD (+0)       '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 09/64: DISASSEMBLE (DETHKLO'
    dc.b 3,0
    dc.b 6,0
    dc.b 'STG 1/3: DIMINISHED 7TH ARPEGGIO'
    dc.b 4,0
    dc.b 'STG 2/3: PHRYGIAN (+0)          '
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 10/64: REMEMBER THE FIRE 19'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 0,0
    dc.b 'STG 2/3: HARMONIC MINOR (+0)    '
    dc.b 17,0
    dc.b 'STG 3/3: MAJOR (IONIAN) (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 11/64: M68K DAWN (JUDAS PRI'
    dc.b 3,0
    dc.b 0,0
    dc.b 'STG 1/3: HARMONIC MINOR (+0)    '
    dc.b 45,0
    dc.b 'STG 2/3: AUGMENTED TRIAD (+0)   '
    dc.b 43,0
    dc.b 'STG 3/3: MAJOR TRIAD (+0)       '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 12/64: SMOOTH DISASSEMBLER '
    dc.b 3,0
    dc.b 3,0
    dc.b 'STG 1/3: MINOR BLUES (+0)       '
    dc.b 18,0
    dc.b 'STG 2/3: DORIAN (+0)            '
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 13/64: NO KING / ASM FOR FR'
    dc.b 3,0
    dc.b 21,0
    dc.b 'STG 1/3: MINOR PENTATONIC (+0)  '
    dc.b 4,0
    dc.b 'STG 2/3: PHRYGIAN (+0)          '
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 14/64: UNDER BLOOD RED SKIE'
    dc.b 3,0
    dc.b 0,0
    dc.b 'STG 1/3: HARMONIC MINOR (+0)    '
    dc.b 1,7
    dc.b 'STG 2/3: PHRYGIAN DOMINANT (+7) '
    dc.b 0,3
    dc.b 'STG 3/3: HARMONIC MINOR (+3)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 15/64: BREAK THE VAULT (NWO'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 18,0
    dc.b 'STG 2/3: DORIAN (+0)            '
    dc.b 20,0
    dc.b 'STG 3/3: MIXOLYDIAN (+0)        '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 16/64: CLEAN-TO-HEAVY POWER'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 37,0
    dc.b 'STG 2/3: DIMINISHED (HALF-WHOLE)'
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'TR 17/64: HARMONIC MINOR      '
    dc.b 4,0
    dc.b 0,0
    dc.b 'STG 1/4: HARMONIC MINOR (+0)    '
    dc.b 2,0
    dc.b 'STG 2/4: NATURAL MINOR (AEOLIAN)'
    dc.b 1,7
    dc.b 'STG 3/4: PHRYGIAN DOMINANT (+7) '
    dc.b 6,11
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 18/64: PHRYGIAN DOMINANT   '
    dc.b 4,0
    dc.b 1,0
    dc.b 'STG 1/4: PHRYGIAN DOMINANT (+0) '
    dc.b 15,0
    dc.b 'STG 2/4: FLAMENCO MODE (+0)     '
    dc.b 0,5
    dc.b 'STG 3/4: HARMONIC MINOR (+5)    '
    dc.b 8,0
    dc.b 'STG 4/4: DOUBLE HARMONIC MAJOR ('
    dc.b 'TR 19/64: NATURAL MINOR (AEOLI'
    dc.b 4,0
    dc.b 2,0
    dc.b 'STG 1/4: NATURAL MINOR (AEOLIAN)'
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 4,7
    dc.b 'STG 3/4: PHRYGIAN (+7)          '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 20/64: MINOR BLUES         '
    dc.b 4,0
    dc.b 3,0
    dc.b 'STG 1/4: MINOR BLUES (+0)       '
    dc.b 21,0
    dc.b 'STG 2/4: MINOR PENTATONIC (+0)  '
    dc.b 23,3
    dc.b 'STG 3/4: BLUES MAJOR (+3)       '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 21/64: PHRYGIAN            '
    dc.b 4,0
    dc.b 4,0
    dc.b 'STG 1/4: PHRYGIAN (+0)          '
    dc.b 16,0
    dc.b 'STG 2/4: ARABIC MAQAM BAYATI (+0'
    dc.b 5,7
    dc.b 'STG 3/4: LOCRIAN (+7)           '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 22/64: LOCRIAN             '
    dc.b 4,0
    dc.b 5,0
    dc.b 'STG 1/4: LOCRIAN (+0)           '
    dc.b 4,0
    dc.b 'STG 2/4: PHRYGIAN (+0)          '
    dc.b 4,5
    dc.b 'STG 3/4: PHRYGIAN (+5)          '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 23/64: DIMINISHED 7TH ARPEG'
    dc.b 4,0
    dc.b 6,0
    dc.b 'STG 1/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 13,0
    dc.b 'STG 2/4: HUNGARIAN MAJOR (+0)   '
    dc.b 6,3
    dc.b 'STG 3/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 0,1
    dc.b 'STG 4/4: HARMONIC MINOR (+1)    '
    dc.b 'TR 24/64: HUNGARIAN MINOR     '
    dc.b 4,0
    dc.b 7,0
    dc.b 'STG 1/4: HUNGARIAN MINOR (+0)   '
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 8,7
    dc.b 'STG 3/4: DOUBLE HARMONIC MAJOR ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 25/64: DOUBLE HARMONIC MAJO'
    dc.b 4,0
    dc.b 8,0
    dc.b 'STG 1/4: DOUBLE HARMONIC MAJOR ('
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 7,5
    dc.b 'STG 3/4: HUNGARIAN MINOR (+5)   '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 26/64: PERSIAN SCALE       '
    dc.b 4,0
    dc.b 9,0
    dc.b 'STG 1/4: PERSIAN SCALE (+0)     '
    dc.b 8,0
    dc.b 'STG 2/4: DOUBLE HARMONIC MAJOR ('
    dc.b 7,5
    dc.b 'STG 3/4: HUNGARIAN MINOR (+5)   '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 27/64: NEAPOLITAN MINOR    '
    dc.b 4,0
    dc.b 10,0
    dc.b 'STG 1/4: NEAPOLITAN MINOR (+0)  '
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 1,7
    dc.b 'STG 3/4: PHRYGIAN DOMINANT (+7) '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 28/64: NEAPOLITAN MAJOR    '
    dc.b 4,0
    dc.b 11,0
    dc.b 'STG 1/4: NEAPOLITAN MAJOR (+0)  '
    dc.b 10,0
    dc.b 'STG 2/4: NEAPOLITAN MINOR (+0)  '
    dc.b 34,7
    dc.b 'STG 3/4: MIXOLYDIAN B6 (HINDU) ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 29/64: ENIGMATIC SCALE     '
    dc.b 4,0
    dc.b 12,0
    dc.b 'STG 1/4: ENIGMATIC SCALE (+0)   '
    dc.b 9,0
    dc.b 'STG 2/4: PERSIAN SCALE (+0)     '
    dc.b 10,5
    dc.b 'STG 3/4: NEAPOLITAN MINOR (+5)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 30/64: HUNGARIAN MAJOR     '
    dc.b 4,0
    dc.b 13,0
    dc.b 'STG 1/4: HUNGARIAN MAJOR (+0)   '
    dc.b 37,0
    dc.b 'STG 2/4: DIMINISHED (HALF-WHOLE)'
    dc.b 38,7
    dc.b 'STG 3/4: DIMINISHED (WHOLE-HALF)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 31/64: UKRAINIAN DORIAN    '
    dc.b 4,0
    dc.b 14,0
    dc.b 'STG 1/4: UKRAINIAN DORIAN (+0)  '
    dc.b 13,0
    dc.b 'STG 2/4: HUNGARIAN MAJOR (+0)   '
    dc.b 0,7
    dc.b 'STG 3/4: HARMONIC MINOR (+7)    '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 32/64: FLAMENCO MODE       '
    dc.b 4,0
    dc.b 15,0
    dc.b 'STG 1/4: FLAMENCO MODE (+0)     '
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 5,7
    dc.b 'STG 3/4: LOCRIAN (+7)           '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 33/64: ARABIC MAQAM BAYATI '
    dc.b 4,0
    dc.b 16,0
    dc.b 'STG 1/4: ARABIC MAQAM BAYATI (+0'
    dc.b 4,0
    dc.b 'STG 2/4: PHRYGIAN (+0)          '
    dc.b 5,7
    dc.b 'STG 3/4: LOCRIAN (+7)           '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 34/64: MAJOR (IONIAN)      '
    dc.b 4,0
    dc.b 17,0
    dc.b 'STG 1/4: MAJOR (IONIAN) (+0)    '
    dc.b 41,0
    dc.b 'STG 2/4: DOMINANT BEBOP (+0)    '
    dc.b 20,7
    dc.b 'STG 3/4: MIXOLYDIAN (+7)        '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 35/64: DORIAN              '
    dc.b 4,0
    dc.b 18,0
    dc.b 'STG 1/4: DORIAN (+0)            '
    dc.b 2,0
    dc.b 'STG 2/4: NATURAL MINOR (AEOLIAN)'
    dc.b 2,7
    dc.b 'STG 3/4: NATURAL MINOR (AEOLIAN)'
    dc.b 3,0
    dc.b 'STG 4/4: MINOR BLUES (+0)       '
    dc.b 'TR 36/64: LYDIAN              '
    dc.b 4,0
    dc.b 19,0
    dc.b 'STG 1/4: LYDIAN (+0)            '
    dc.b 17,0
    dc.b 'STG 2/4: MAJOR (IONIAN) (+0)    '
    dc.b 17,7
    dc.b 'STG 3/4: MAJOR (IONIAN) (+7)    '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 37/64: MIXOLYDIAN          '
    dc.b 4,0
    dc.b 20,0
    dc.b 'STG 1/4: MIXOLYDIAN (+0)        '
    dc.b 41,0
    dc.b 'STG 2/4: DOMINANT BEBOP (+0)    '
    dc.b 18,7
    dc.b 'STG 3/4: DORIAN (+7)            '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 38/64: MINOR PENTATONIC    '
    dc.b 4,0
    dc.b 21,0
    dc.b 'STG 1/4: MINOR PENTATONIC (+0)  '
    dc.b 3,0
    dc.b 'STG 2/4: MINOR BLUES (+0)       '
    dc.b 22,3
    dc.b 'STG 3/4: MAJOR PENTATONIC (+3)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 39/64: MAJOR PENTATONIC    '
    dc.b 4,0
    dc.b 22,0
    dc.b 'STG 1/4: MAJOR PENTATONIC (+0)  '
    dc.b 23,0
    dc.b 'STG 2/4: BLUES MAJOR (+0)       '
    dc.b 21,9
    dc.b 'STG 3/4: MINOR PENTATONIC (+9)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 40/64: BLUES MAJOR         '
    dc.b 4,0
    dc.b 23,0
    dc.b 'STG 1/4: BLUES MAJOR (+0)       '
    dc.b 22,0
    dc.b 'STG 2/4: MAJOR PENTATONIC (+0)  '
    dc.b 3,9
    dc.b 'STG 3/4: MINOR BLUES (+9)       '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 41/64: HIRAJOSHI           '
    dc.b 4,0
    dc.b 24,0
    dc.b 'STG 1/4: HIRAJOSHI (+0)         '
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 26,2
    dc.b 'STG 3/4: IWATO (+2)             '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 42/64: INSEN               '
    dc.b 4,0
    dc.b 25,0
    dc.b 'STG 1/4: INSEN (+0)             '
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 27,10
    dc.b 'STG 3/4: KUMOI (+10)            '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 43/64: IWATO               '
    dc.b 4,0
    dc.b 26,0
    dc.b 'STG 1/4: IWATO (+0)             '
    dc.b 5,0
    dc.b 'STG 2/4: LOCRIAN (+0)           '
    dc.b 24,10
    dc.b 'STG 3/4: HIRAJOSHI (+10)        '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 44/64: KUMOI               '
    dc.b 4,0
    dc.b 27,0
    dc.b 'STG 1/4: KUMOI (+0)             '
    dc.b 23,0
    dc.b 'STG 2/4: BLUES MAJOR (+0)       '
    dc.b 25,2
    dc.b 'STG 3/4: INSEN (+2)             '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 45/64: PELOG (BALINESE)    '
    dc.b 4,0
    dc.b 28,0
    dc.b 'STG 1/4: PELOG (BALINESE) (+0)  '
    dc.b 4,0
    dc.b 'STG 2/4: PHRYGIAN (+0)          '
    dc.b 5,7
    dc.b 'STG 3/4: LOCRIAN (+7)           '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 46/64: MELODIC MINOR (JAZZ '
    dc.b 4,0
    dc.b 29,0
    dc.b 'STG 1/4: MELODIC MINOR (JAZZ MIN'
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 34,7
    dc.b 'STG 3/4: MIXOLYDIAN B6 (HINDU) ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 47/64: ALTERED (SUPER LOCRI'
    dc.b 4,0
    dc.b 30,0
    dc.b 'STG 1/4: ALTERED (SUPER LOCRIAN)'
    dc.b 5,0
    dc.b 'STG 2/4: LOCRIAN (+0)           '
    dc.b 32,3
    dc.b 'STG 3/4: PHRYGIAN #6 (DORIAN B2)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 48/64: LYDIAN DOMINANT     '
    dc.b 4,0
    dc.b 31,0
    dc.b 'STG 1/4: LYDIAN DOMINANT (+0)   '
    dc.b 40,0
    dc.b 'STG 2/4: PROMETHEUS (MYSTIC) (+0'
    dc.b 29,7
    dc.b 'STG 3/4: MELODIC MINOR (JAZZ MIN'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 49/64: PHRYGIAN #6 (DORIAN '
    dc.b 4,0
    dc.b 32,0
    dc.b 'STG 1/4: PHRYGIAN #6 (DORIAN B2)'
    dc.b 4,0
    dc.b 'STG 2/4: PHRYGIAN (+0)          '
    dc.b 35,7
    dc.b 'STG 3/4: LOCRIAN #2 (+7)        '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 50/64: LYDIAN AUGMENTED    '
    dc.b 4,0
    dc.b 33,0
    dc.b 'STG 1/4: LYDIAN AUGMENTED (+0)  '
    dc.b 19,0
    dc.b 'STG 2/4: LYDIAN (+0)            '
    dc.b 34,4
    dc.b 'STG 3/4: MIXOLYDIAN B6 (HINDU) ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 51/64: MIXOLYDIAN B6 (HINDU'
    dc.b 4,0
    dc.b 34,0
    dc.b 'STG 1/4: MIXOLYDIAN B6 (HINDU) ('
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 32,7
    dc.b 'STG 3/4: PHRYGIAN #6 (DORIAN B2)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 52/64: LOCRIAN #2          '
    dc.b 4,0
    dc.b 35,0
    dc.b 'STG 1/4: LOCRIAN #2 (+0)        '
    dc.b 2,0
    dc.b 'STG 2/4: NATURAL MINOR (AEOLIAN)'
    dc.b 32,5
    dc.b 'STG 3/4: PHRYGIAN #6 (DORIAN B2)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 53/64: WHOLE-TONE SCALE    '
    dc.b 4,0
    dc.b 36,0
    dc.b 'STG 1/4: WHOLE-TONE SCALE (+0)  '
    dc.b 40,0
    dc.b 'STG 2/4: PROMETHEUS (MYSTIC) (+0'
    dc.b 36,4
    dc.b 'STG 3/4: WHOLE-TONE SCALE (+4)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 54/64: DIMINISHED (HALF-WHO'
    dc.b 4,0
    dc.b 37,0
    dc.b 'STG 1/4: DIMINISHED (HALF-WHOLE)'
    dc.b 13,0
    dc.b 'STG 2/4: HUNGARIAN MAJOR (+0)   '
    dc.b 38,7
    dc.b 'STG 3/4: DIMINISHED (WHOLE-HALF)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 55/64: DIMINISHED (WHOLE-HA'
    dc.b 4,0
    dc.b 38,0
    dc.b 'STG 1/4: DIMINISHED (WHOLE-HALF)'
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 37,5
    dc.b 'STG 3/4: DIMINISHED (HALF-WHOLE)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 56/64: AUGMENTED (HEXATONIC'
    dc.b 4,0
    dc.b 39,0
    dc.b 'STG 1/4: AUGMENTED (HEXATONIC) ('
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 39,4
    dc.b 'STG 3/4: AUGMENTED (HEXATONIC) ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 57/64: PROMETHEUS (MYSTIC) '
    dc.b 4,0
    dc.b 40,0
    dc.b 'STG 1/4: PROMETHEUS (MYSTIC) (+0'
    dc.b 31,0
    dc.b 'STG 2/4: LYDIAN DOMINANT (+0)   '
    dc.b 29,7
    dc.b 'STG 3/4: MELODIC MINOR (JAZZ MIN'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 58/64: DOMINANT BEBOP      '
    dc.b 4,0
    dc.b 41,0
    dc.b 'STG 1/4: DOMINANT BEBOP (+0)    '
    dc.b 17,0
    dc.b 'STG 2/4: MAJOR (IONIAN) (+0)    '
    dc.b 18,7
    dc.b 'STG 3/4: DORIAN (+7)            '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 59/64: MINOR TRIAD         '
    dc.b 4,0
    dc.b 42,0
    dc.b 'STG 1/4: MINOR TRIAD (+0)       '
    dc.b 21,0
    dc.b 'STG 2/4: MINOR PENTATONIC (+0)  '
    dc.b 0,7
    dc.b 'STG 3/4: HARMONIC MINOR (+7)    '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 60/64: MAJOR TRIAD         '
    dc.b 4,0
    dc.b 43,0
    dc.b 'STG 1/4: MAJOR TRIAD (+0)       '
    dc.b 46,0
    dc.b 'STG 2/4: DOMINANT 7TH (+0)      '
    dc.b 11,7
    dc.b 'STG 3/4: NEAPOLITAN MAJOR (+7)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 61/64: DIMINISHED TRIAD    '
    dc.b 4,0
    dc.b 44,0
    dc.b 'STG 1/4: DIMINISHED TRIAD (+0)  '
    dc.b 6,0
    dc.b 'STG 2/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 0,7
    dc.b 'STG 3/4: HARMONIC MINOR (+7)    '
    dc.b 47,7
    dc.b 'STG 4/4: DOMINANT 7B9 (+7)      '
    dc.b 'TR 62/64: AUGMENTED TRIAD     '
    dc.b 4,0
    dc.b 45,0
    dc.b 'STG 1/4: AUGMENTED TRIAD (+0)   '
    dc.b 36,0
    dc.b 'STG 2/4: WHOLE-TONE SCALE (+0)  '
    dc.b 45,4
    dc.b 'STG 3/4: AUGMENTED TRIAD (+4)   '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 63/64: DOMINANT 7TH        '
    dc.b 4,0
    dc.b 46,0
    dc.b 'STG 1/4: DOMINANT 7TH (+0)      '
    dc.b 47,0
    dc.b 'STG 2/4: DOMINANT 7B9 (+0)      '
    dc.b 11,7
    dc.b 'STG 3/4: NEAPOLITAN MAJOR (+7)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 64/64: DOMINANT 7B9        '
    dc.b 4,0
    dc.b 47,0
    dc.b 'STG 1/4: DOMINANT 7B9 (+0)      '
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 38,7
    dc.b 'STG 3/4: DIMINISHED (WHOLE-HALF)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    even

; ----------------------------------------------------------------------------
; SECTION 8: 35-TRACK TRANSCRIBED ALBUM DATA (1,024 STEPS / 6,144 BYTES EACH)
;   Format per step (6 bytes): ch1_lead, ch2_twin, ch3_rhy, ch4_bass, drum, sw
; ----------------------------------------------------------------------------
ALBUM_COUNT equ 0
AlbumTable:
    even
AlbumPtrs:
AlbumData:
    org $07FFFF
    dc.b $00

