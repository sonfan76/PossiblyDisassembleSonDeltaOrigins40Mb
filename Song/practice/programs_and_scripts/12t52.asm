; ============================================================================
; 12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM ROM (SEGA GENESIS / MEGA DRIVE)
; Dedicated in memory of Mircea Kitsune & Michael Jackson  *  CC0 1.0 Public Domain
; Build: vasmm68k_mot -Fbin -o 12_tone_torus_v52.bin 12_tone_torus_v52.asm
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
    dc.l $00000000,$003FFFFF,$00FF0000,$00FFFFFF ; 16 bytes ($1A3-$1B2)
    dc.b '                     '            ; 21 bytes ($1B3-$1C7)
    dc.b 'DEDICATED TO MIRCEA KITSUNE & MJ  *  CC0' ; 40 bytes ($1C8-$1EF)
    dc.b 'JUE             '                 ; 16 bytes ($1F0-$1FF)
    org $000200
IntReturn:
    rte
VBlankInt:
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
    lea     $FF0000,a0
    move.w  #$01FF,d0
.ClrRAM:
    clr.l   (a0)+
    dbf     d0,.ClrRAM
    move.w  #$FFFF,RAM_LEAD_PC
    bsr.w   InitVDP
    bsr.w   InitYM2612
    bsr.w   SilencePSG
    bsr.w   LoadTiles
    bsr.w   ApplyPalette
    bsr.w   DrawScreen

MainLoop:
    bsr.w   WaitVBlankAndPumpDAC
    bsr.w   ReadJoypad
    tst.w   RAM_PLAYING
    beq.w   .CheckInput
    bsr.w   UpdatePitchSlides
    bsr.w   UpdatePSGArp
    bsr.w   TickAlbumPlayer
.CheckInput:
    move.w  RAM_PAD_NEW,d2
    beq.w   MainLoop
    cmpi.w  #2,RAM_MODE
    beq.w   .JukeboxInput

    ; --- SCALE COMPENDIUM INPUT (RAM_MODE 0=Guitar, 1=Piano) ---
    btst    #2,d2               ; Left: Prev Scale
    beq.w   .SNoLeft
    subq.w  #1,RAM_SCALE_IDX
    bpl.w   .SRedraw
    move.w  #SCALE_COUNT-1,RAM_SCALE_IDX
    bra.w   .SRedraw
.SNoLeft:
    btst    #3,d2               ; Right: Next Scale
    beq.w   .SNoRight
    addq.w  #1,RAM_SCALE_IDX
    cmpi.w  #SCALE_COUNT,RAM_SCALE_IDX
    blt.w   .SRedraw
    clr.w   RAM_SCALE_IDX
    bra.w   .SRedraw
.SNoRight:
    btst    #0,d2               ; Up: -7 Scales
    beq.w   .SNoUp
    move.w  RAM_SCALE_IDX,d0
    subq.w  #7,d0
    bpl.w   .SSetU
    addi.w  #SCALE_COUNT,d0
.SSetU:
    move.w  d0,RAM_SCALE_IDX
    bra.w   .SRedraw
.SNoUp:
    btst    #1,d2               ; Down: +7 Scales
    beq.w   .SNoDown
    move.w  RAM_SCALE_IDX,d0
    addq.w  #7,d0
    cmpi.w  #SCALE_COUNT,d0
    blt.w   .SSetD
    subi.w  #SCALE_COUNT,d0
.SSetD:
    move.w  d0,RAM_SCALE_IDX
    bra.w   .SRedraw
.SNoDown:
    btst    #6,d2               ; Button A: Guitar -> Piano -> Album Jukebox
    beq.w   .SNoA
    addq.w  #1,RAM_MODE
    cmpi.w  #2,RAM_MODE
    blt.w   .SRedraw
    moveq   #ALBUM_COUNT,d0
    bne.w   .EnterAlb
    clr.w   RAM_MODE
    bra.w   .SRedraw
.EnterAlb:
    bsr.w   LoadTrackMeta
    bra.w   .SRedraw
.SNoA:
    btst    #4,d2               ; Button B: Root Key Transpose
    beq.w   .SNoB
    addq.w  #1,RAM_KEY_ROOT
    cmpi.w  #6,RAM_KEY_ROOT
    blt.w   .SRedraw
    clr.w   RAM_KEY_ROOT
    bra.w   .SRedraw
.SNoB:
    btst    #5,d2               ; Button C: Color Palette
    beq.w   .SNoC
    addq.w  #1,RAM_PAL_IDX
    andi.w  #3,RAM_PAL_IDX
    bsr.w   ApplyPalette
    bra.w   .SRedraw
.SNoC:
    btst    #7,d2               ; Start: Audition Scale on YM2612
    beq.w   MainLoop
    bsr.w   PlayScale
.SRedraw:
    bsr.w   DrawScreen
    bra.w   MainLoop

    ; --- ALBUM JUKEBOX INPUT (RAM_MODE == 2) ---
.JukeboxInput:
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
    bsr.w   DrawScreen
    bra.w   MainLoop
.JNoA:
    btst    #4,d2               ; Button B: Transpose Song Key
    beq.w   .JNoB
    addq.w  #1,RAM_KEY_ROOT
    cmpi.w  #6,RAM_KEY_ROOT
    blt.w   .JRedraw
    clr.w   RAM_KEY_ROOT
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
    move.w  RAM_TRACK_IDX,d0
    move.w  d0,d2
    mulu.w  #70,d2
    lea     AlbumTable,a0
    adda.w  d2,a0
    clr.w   d1
    move.b  (a0),d1             ; Step duration in 60Hz VBlank frames
    move.w  d1,RAM_TICK_CNT
    ; Compute 32-bit offset into AlbumData: track_idx * 6144 + step * 6
    move.w  d0,d2
    mulu.w  #7168,d2            ; 1024 steps * 7 bytes = 7168 bytes/track
    lea     AlbumData,a1
    adda.l  d2,a1
    move.w  RAM_SONG_STEP,d3
    mulu.w  #7,d3
    adda.l  d3,a1               ; a1 -> (ch1, ch2, ch3, ch4, drum, patch_sw)
    clr.w   RAM_ACTIVE_MASK
    move.w  #$FFFF,RAM_LEAD_PC

    ; --- Dynamic Bar-by-Bar Spectral FM Patch Switch (byte 5 != 255) ---
    clr.w   d0
    move.b  5(a1),d0
    cmpi.b  #255,d0
    beq.w   .NoPatchSw
    move.b  #$28,d0
    move.b  #$00,d1
    bsr.w   YMWrite0
    move.b  #$28,d0
    move.b  #$01,d1
    bsr.w   YMWrite0
    clr.w   d0
    move.b  5(a1),d0
    moveq   #0,d1               ; Reload Ch1 Lead
    bsr.w   LoadFMPatch0
    ; Ch2 keeps dedicated patch
.NoPatchSw:

    ; --- Dynamic Per-Step Carrier Volume (byte 6 -> YM2612 $4C/$4D/$4E) ---
    clr.w   d1
    move.b  6(a1),d1
    andi.b  #$3F,d1
    addi.b  #8,d1
    move.b  #$4C,d0
    bsr.w   YMWrite0
    move.b  #$4D,d0
    bsr.w   YMWrite0
    move.b  #$4E,d0
    addq.b  #6,d1
    bsr.w   YMWrite0

    ; --- Voice 1: YM2612 Bank 0 Ch1 (Primary Lead / Vocal Melody) ---
    clr.w   d4
    move.b  0(a1),d4
    moveq   #0,d5               ; Ch0 in Bank 0
    moveq   #1,d6               ; Role 1 = Lead (+ updates RAM_LEAD_PC & PSG Ch0)
    clr.w   d7                  ; Detune = 0
    bsr.w   TriggerFMNote0

    ; --- Voice 2: YM2612 Bank 0 Ch2 (Detuned Twin-Lead / Harmony 2) ---
    clr.w   d4
    move.b  1(a1),d4
    moveq   #1,d5               ; Ch1 in Bank 0
    clr.w   d6                  ; Role 0 = Harmony
    moveq   #6,d7               ; +6 F-Num wide stereo chorus detune
    bsr.w   TriggerFMNote0

    ; --- Voice 3: YM2612 Bank 0 Ch3 (Rhythm Guitar / Brass / Organ) ---
    clr.w   d4
    move.b  2(a1),d4
    moveq   #2,d5               ; Ch2 in Bank 0
    clr.w   d6
    clr.w   d7
    bsr.w   TriggerFMNote0

    ; --- Voice 4 & 5: YM2612 Bank 1 Ch4 (FM Bass) + Ch5 (Sub-Octave Bass) ---
    clr.w   d4
    move.b  3(a1),d4
    bsr.w   TriggerBassPair1

    ; --- Voice 6 & PSG Noise: Non-Blocking Ch6 PCM DAC Kick/Snare + Hat ---
    clr.w   d4
    move.b  4(a1),d4
    bsr.w   StartDACDrum

    ; Advance 16th-note step (0..1023)
    addq.w  #1,RAM_SONG_STEP
    cmpi.w  #1024,RAM_SONG_STEP
    blt.w   .RedrawPlay
    clr.w   RAM_SONG_STEP
.RedrawPlay:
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
    lea     PSGToneTable(pc),a5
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
    rts

WriteVoicePitch:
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
    lea     FNumTable(pc),a5
    add.w   d0,d0
    move.w  (a5,d0.w),d3
    move.w  2(a5,d0.w),d0
    sub.w   d3,d0
    mulu.w  d1,d0
    lsr.w   #4,d0
    add.w   d0,d3
    add.w   d7,d3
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
    tst.w   (a2,d0.w)
    bpl.w   .TFM0Done
    move.w  d3,(a2,d0.w)
    tst.w   d6
    beq.w   .NoPSG0
    move.b  #$9B,PSG_PORT         ; Lively PSG Ch0 harmonic sparkle
.NoPSG0:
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
    tst.w   6(a2)
    bpl.w   .BassDone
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
    move.w  RAM_MODE,d0
    andi.w  #1,d0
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
    lea     FNumTable(pc),a0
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
FNumTable:
    dc.w 644,681,722,765,810,858,910,964,1021,1081,1146,1214,1288
PSGToneTable:
    dc.w 319,301,284,268,253,239,225,213,201,190,179,169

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
    ; Streams 8-bit PCM drum samples to YM2612 $2A without blocking VBlank timing
    move.w  VDP_CTRL,d0
    btst    #3,d0
    bne.w   WaitVBlankAndPumpDAC
.WaitOn:
    tst.w   RAM_DAC_REM
    beq.w   .CheckVBl
.WaitHBLo:
    move.w  VDP_CTRL,d0
    btst    #3,d0
    bne.w   .DoneVBl
    btst    #2,d0
    bne.w   .WaitHBLo
.WaitHBHi:
    move.w  VDP_CTRL,d0
    btst    #3,d0
    bne.w   .DoneVBl
    btst    #2,d0
    beq.w   .WaitHBHi
    movea.l RAM_DAC_PTR,a2
    move.b  #$2A,d0
    move.b  (a2)+,d1
    bsr.w   YMWrite0
    move.l  a2,RAM_DAC_PTR
    subq.w  #1,RAM_DAC_REM
.CheckVBl:
    move.w  VDP_CTRL,d0
    btst    #3,d0
    beq.w   .WaitOn
.DoneVBl:
    rts

ReadJoypad:
    move.b  #$40,IO_DATA1
    nop
    nop
    move.b  IO_DATA1,d0
    andi.b  #$3F,d0
    move.b  #$00,IO_DATA1
    nop
    nop
    move.b  IO_DATA1,d1
    andi.b  #$3F,d1
    lsl.b   #2,d1
    andi.b  #$C0,d1
    or.b    d1,d0
    not.b   d0
    andi.w  #$00FF,d0
    move.w  RAM_PAD_CUR,d1
    move.w  d1,RAM_PAD_OLD
    move.w  d0,RAM_PAD_CUR
    eor.w   d0,d1
    and.w   d0,d1
    move.w  d1,RAM_PAD_NEW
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
RootShifts:   dc.b 0,6,10,3,2,9
BlackKeyMask: dc.b 0,1,0,1,0,0,1,0,1,0,1,0
TitleBanner:  dc.b '12-TONE TORUS & M68K ALBUM ROM  CC0 '
ModeTagGtr:   dc.b ' [GTR]'
ModeTagPno:   dc.b ' [PNO]'
ModeTagAlb:   dc.b ' [ALB]'
KeyNames:     dc.b ' [C]','[F#]','[Bb]','[Eb]',' [D]',' [A]'
HelpBanner:   dc.b 'DPAD:SC A:MODE B:KEY C:COLOR ST:PLAY'
DedicationTxt:dc.b 'DEDICATED TO MIRCEA KITSUNE & MJ CC0'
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
; SECTION 8: 35-TRACK TRANSCRIBED ALBUM DATA (1,024 STEPS / 6,144 BYTES EACH)
;   Format per step (6 bytes): ch1_lead, ch2_twin, ch3_rhy, ch4_bass, drum, sw
; ----------------------------------------------------------------------------
ALBUM_COUNT equ 0
AlbumTable:
AlbumData:
    org $3FFFFF
    dc.b $00

