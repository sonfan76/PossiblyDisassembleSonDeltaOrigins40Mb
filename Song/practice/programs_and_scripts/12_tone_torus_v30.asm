; ============================================================================
; THE 12-TONE TORUS & LOOP COMPENDIUM — SEGA GENESIS / MEGA DRIVE (68000 ASM)
; CC0 1.0 Public Domain — Dedicated to Mircea Kitsune
; Assemble with: vasmm68k_mot -Fbin -o 12_tone_torus.bin 12_tone_torus.asm
; ============================================================================

VDP_DATA        equ $C00000
VDP_CTRL        equ $C00004
IO_CTRL1        equ $A10009
IO_DATA1        equ $A10003
TMSS_REG        equ $A14000

; RAM Variables ($FF0000..)
RAM_SCALE_IDX   equ $FF0000     ; word: 0 .. SCALE_COUNT-1
RAM_MODE        equ $FF0002     ; word: 0 = Guitar Strip, 1 = Piano Keyboard
RAM_KEY_ROOT    equ $FF0004     ; word: 0..5 index into ROOT_TABLE
RAM_PAL_IDX     equ $FF0006     ; word: 0..3 palette index
RAM_PAD_CUR     equ $FF0008     ; word: current joypad state (1=pressed)
RAM_PAD_OLD     equ $FF000A     ; word: previous frame joypad state
RAM_PAD_NEW     equ $FF000C     ; word: newly pressed edge bits

    org $000000
    dc.l $00FFFFFE              ; Initial Stack Pointer
    dc.l EntryPoint             ; Reset Vector
    dcb.l 62, IntReturn         ; Exception / VBlank / HBlank Vectors

; Sega Mega Drive / Genesis ROM Header ($000100 - $0001FF)
    org $000100
    dc.b 'SEGA MEGA DRIVE '
    dc.b '(C)CC0  2026.DEC'
    dc.b '12-TONE TORUS & LOOP COMPENDIUM                 '
    dc.b '12-TONE TORUS & LOOP COMPENDIUM                 '
    dc.b 'GM CC0-12TORUS-00'
    dc.w $0000
    dc.b 'J               '
    dc.l $00000000, $0007FFFF
    dc.l $00FF0000, $00FFFFFF
    dc.b '            '
    dc.b '                                        '
    dc.b 'JUE             '

    org $000200
IntReturn:
    rte

EntryPoint:
    move.w  #$2700,sr           ; Disable interrupts during init
    move.b  $A10001,d0          ; Hardware version check for TMSS
    andi.b  #$0F,d0
    beq.s   .SkipTMSS
    move.l  #'SEGA',TMSS_REG
.SkipTMSS:
    move.b  #$40,IO_CTRL1       ; Configure Controller Port 1 TH pin as output
    move.b  #$40,IO_DATA1
    bsr.w   InitVDP
    bsr.w   LoadTiles
    clr.w   RAM_SCALE_IDX
    clr.w   RAM_MODE
    clr.w   RAM_KEY_ROOT
    clr.w   RAM_PAL_IDX
    clr.w   RAM_PAD_CUR
    clr.w   RAM_PAD_OLD
    bsr.w   ApplyPalette
    bsr.w   DrawScreen

MainLoop:
    bsr.w   WaitVBlank
    bsr.w   ReadJoypad
    move.w  RAM_PAD_NEW,d0
    beq.s   MainLoop

    ; Bit mapping in d0: 0=Up, 1=Down, 2=Left, 3=Right, 4=B, 5=C, 6=A, 7=Start
    btst    #3,d0               ; Right -> Next scale
    beq.s   .ChkLeft
    move.w  RAM_SCALE_IDX,d1
    addq.w  #1,d1
    cmpi.w  #SCALE_COUNT,d1
    blt.s   .SaveIdx
    clr.w   d1
    bra.s   .SaveIdx

.ChkLeft:
    btst    #2,d0               ; Left -> Prev scale
    beq.s   .ChkDown
    move.w  RAM_SCALE_IDX,d1
    subq.w  #1,d1
    bge.s   .SaveIdx
    move.w  #SCALE_COUNT-1,d1
    bra.s   .SaveIdx

.ChkDown:
    btst    #1,d0               ; Down -> +7 scales
    beq.s   .ChkUp
    move.w  RAM_SCALE_IDX,d1
    addq.w  #7,d1
    cmpi.w  #SCALE_COUNT,d1
    blt.s   .SaveIdx
    subi.w  #SCALE_COUNT,d1
    bra.s   .SaveIdx

.ChkUp:
    btst    #0,d0               ; Up -> -7 scales
    beq.s   .ChkBtnA
    move.w  RAM_SCALE_IDX,d1
    subq.w  #7,d1
    bge.s   .SaveIdx
    addi.w  #SCALE_COUNT,d1
.SaveIdx:
    move.w  d1,RAM_SCALE_IDX
    bsr.w   DrawScreen
    bra.w   MainLoop

.ChkBtnA:
    btst    #6,d0               ; Button A -> Toggle Guitar / Piano Strip
    beq.s   .ChkBtnB
    eori.w  #1,RAM_MODE
    bsr.w   DrawScreen
    bra.w   MainLoop

.ChkBtnB:
    btst    #4,d0               ; Button B -> Shift Keyboard Root (C/F#/Bb/Eb/D/A)
    beq.s   .ChkBtnC
    move.w  RAM_KEY_ROOT,d1
    addq.w  #1,d1
    cmpi.w  #6,d1
    blt.s   .SaveRoot
    clr.w   d1
.SaveRoot:
    move.w  d1,RAM_KEY_ROOT
    bsr.w   DrawScreen
    bra.w   MainLoop

.ChkBtnC:
    btst    #5,d0               ; Button C -> Cycle Theme Palette
    beq.w   MainLoop
    move.w  RAM_PAL_IDX,d1
    addq.w  #1,d1
    andi.w  #3,d1
    move.w  d1,RAM_PAL_IDX
    bsr.w   ApplyPalette
    bra.w   MainLoop

; ----------------------------------------------------------------------------
; VDP & Joypad Routines
; ----------------------------------------------------------------------------
InitVDP:
    lea     VDPRegs(pc),a0
    move.w  #$8000,d0
    moveq   #18,d1
.RegLoop:
    move.b  (a0)+,d0
    move.w  d0,VDP_CTRL
    addi.w  #$0100,d0
    dbf     d1,.RegLoop
    rts

VDPRegs:
    dc.b $04,$74,$30,$3C,$07,$54,$00,$00,$00,$00,$FF,$00,$81,$2E,$00,$02,$01,$00,$00
    even

WaitVBlank:
.Wait1: move.w VDP_CTRL,d0
    btst    #3,d0
    bne.s   .Wait1
.Wait2: move.w VDP_CTRL,d0
    btst    #3,d0
    beq.s   .Wait2
    rts

ReadJoypad:
    move.w  RAM_PAD_CUR,RAM_PAD_OLD
    move.b  #$40,IO_DATA1       ; TH = 1 -> C, B, Right, Left, Down, Up
    nop
    nop
    move.b  IO_DATA1,d0
    andi.w  #$003F,d0
    move.b  #$00,IO_DATA1       ; TH = 0 -> Start, A, 0, 0, Down, Up
    nop
    nop
    move.b  IO_DATA1,d1
    andi.w  #$0030,d1
    lsl.w   #2,d1               ; Shift Start/A into bits 7..6
    or.w    d1,d0
    not.w   d0                  ; Invert active-low to active-high
    andi.w  #$00FF,d0
    move.w  d0,RAM_PAD_CUR
    move.w  RAM_PAD_OLD,d1
    not.w   d1
    and.w   d0,d1
    move.w  d1,RAM_PAD_NEW
    rts

ApplyPalette:
    move.l  #$C0000000,VDP_CTRL ; CRAM Write at $0000
    move.w  RAM_PAL_IDX,d0
    lsl.w   #5,d0               ; 16 words (32 bytes) per palette
    lea     Palettes(pc),a0
    adda.w  d0,a0
    moveq   #15,d1
.PalLoop:
    move.w  (a0)+,VDP_DATA
    dbf     d1,.PalLoop
    rts

; 4 Themes x 16 CRAM Colors ($0BGR): 0=BG, 1=Text, 2=Muted, 3=Active, 4=Inactive, 5=Root, 6=WhiteKey, 7=BlackKey
Palettes:
    ; 0: Grimoire Obsidian
    dc.w $0000,$0EEE,$0888,$022E,$0222,$000A,$0DDD,$0111,$0444,$008E,$0000,$0000,$0000,$0000,$0000,$0000
    ; 1: Studio Light
    dc.w $0EEE,$0111,$0666,$022E,$0CCC,$000A,$0FFF,$0222,$0888,$006C,$0000,$0000,$0000,$0000,$0000,$0000
    ; 2: Stained Glass Cathedral
    dc.w $0201,$0EEE,$088A,$0E4A,$0312,$0A26,$0DDE,$0102,$04AE,$02CE,$0000,$0000,$0000,$0000,$0000,$0000
    ; 3: JP86 Synthwave
    dc.w $0202,$0FEE,$0A6A,$0E2E,$0414,$080A,$0EDD,$0202,$0E82,$02EE,$0000,$0000,$0000,$0000,$0000,$0000

; ----------------------------------------------------------------------------
; 1bpp ASCII Font ($20..$5F) + Solid Block Tiles ($60..$67) -> 4bpp VRAM
; ----------------------------------------------------------------------------
LoadTiles:
    move.l  #$44000000,VDP_CTRL ; VRAM Write at $0400 (Tile $20)
    lea     Font1BPP(pc),a0
    move.w  #(64*8)-1,d2        ; 64 chars x 8 rows
.CharRow:
    move.b  (a0)+,d0
    clr.l   d1
    moveq   #7,d3
.BitLoop:
    lsl.l   #4,d1
    btst    d3,d0
    beq.s   .NextBit
    ori.l   #1,d1               ; Color index 1 (Text)
.NextBit:
    dbf     d3,.BitLoop
    move.l  d1,VDP_DATA
    dbf     d2,.CharRow

    ; Solid Color Block Tiles $60..$67 (Colors 0..7)
    moveq   #0,d4
.BlockTile:
    move.l  d4,d1
    move.l  d4,d0
    lsl.l   #4,d0
    or.l    d0,d1
    move.l  d1,d0
    lsl.l   #8,d0
    or.l    d0,d1
    move.l  d1,d0
    swap    d0
    or.l    d0,d1               ; 8 pixels of color d4
    moveq   #7,d2
.BlockRow:
    move.l  d1,VDP_DATA
    dbf     d2,.BlockRow
    addq.w  #1,d4
    cmpi.w  #8,d4
    blt.s   .BlockTile
    rts

; ----------------------------------------------------------------------------
; Screen Renderer (Plane A @ $C000, 64x32 cells, 40x28 visible)
; ----------------------------------------------------------------------------
DrawScreen:
    tst.w   RAM_PAL_IDX
    bne.s   .SkipScalePal
    move.w  RAM_SCALE_IDX,d0
    mulu.w  #6,d0
    lea     ScaleColors(pc),a0
    adda.w  d0,a0
    move.l  #$C0060000,VDP_CTRL
    move.w  (a0)+,VDP_DATA
    move.w  (a0)+,VDP_DATA
    move.w  (a0)+,VDP_DATA
.SkipScalePal:
    ; Clear Plane A ($C000..$CFFF)
    move.l  #$40000003,VDP_CTRL
    move.w  #(64*28)-1,d0
.ClrLoop:
    move.w  #$0020,VDP_DATA
    dbf     d0,.ClrLoop

    ; Look up Scale Entry: 64 bytes per scale
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0
    lea     ScaleTable(pc),a2
    adda.w  d0,a2               ; a2 -> [bitmask.w, name[30], formula[32]]
    move.w  (a2)+,d5            ; d5 = 12-bit scale bitmask (bit 0 = root)

    ; Row 1, Col 2: Scale Title (30 chars)
    move.l  #$40840003,VDP_CTRL ; $C000 + (1*64 + 2)*2 = $C084
    movea.l a2,a0
    moveq   #29,d1
    bsr.w   PrintFixed

    ; Row 3, Col 2: Formula & Degrees (32 chars)
    move.l  #$41840003,VDP_CTRL ; $C000 + (3*64 + 2)*2 = $C184
    lea     30(a2),a0
    moveq   #31,d1
    bsr.w   PrintFixed

    ; Draw 12-Segment Torus Clock on Left (Cols 4..13, Rows 6..15)
    lea     TorusCoords(pc),a3
    moveq   #0,d6               ; semitone 0..11
.TorusLoop:
    move.w  (a3)+,d0            ; VRAM command offset for top-left of 2x2 cell
    move.w  #$0064,d2           ; Tile $64 = Inactive
    btst    d6,d5
    beq.s   .DrawSeg
    move.w  #$0063,d2           ; Tile $63 = Active
    tst.w   d6
    bne.s   .DrawSeg
    move.w  #$0065,d2           ; Tile $65 = Root
.DrawSeg:
    bsr.w   Draw2x2
    addq.w  #1,d6
    cmpi.w  #12,d6
    blt.s   .TorusLoop

    ; Draw 16-Step Loop Strip on Right (Cols 18..33, Rows 9..12)
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts(pc),a4
    move.b  (a4,d0.w),d4        ; d4 = root semitone shift (0,6,10,3,2,9)
    moveq   #0,d6               ; step 0..15
.StripLoop:
    move.w  d6,d7
    cmpi.w  #12,d7
    blt.s   .ModOK
    subi.w  #12,d7
.ModOK:
    move.w  #$0064,d2           ; Inactive
    tst.w   RAM_MODE
    beq.s   .CheckActive
    ; Piano Mode: check if (root + step) % 12 is a black key (1,3,6,8,10)
    move.w  d7,d1
    add.w   d4,d1
    cmpi.w  #12,d1
    blt.s   .AbsOK
    subi.w  #12,d1
.AbsOK:
    move.w  #$0066,d2           ; White key off
    lea     BlackKeyMask(pc),a5
    tst.b   (a5,d1.w)
    beq.s   .CheckActive
    move.w  #$0067,d2           ; Black key off
.CheckActive:
    btst    d7,d5
    beq.s   .PlotCell
    move.w  #$0063,d2           ; Active scale note
    tst.w   d6
    bne.s   .PlotCell
    move.w  #$0065,d2           ; Root 0
.PlotCell:
    ; Write 1x3 vertical bar at Row 9..11, Col (18 + d6)
    move.w  #18,d0
    add.w   d6,d0
    add.w   d0,d0               ; x * 2
    addi.w  #$0480,d0           ; Row 9 ($0480)
    bsr.w   PlotVBar3
    addq.w  #1,d6
    cmpi.w  #16,d6
    blt.s   .StripLoop

    ; Row 24, Col 2: Controls Legend
    move.l  #$4C040003,VDP_CTRL ; Row 24, Col 2
    lea     HelpBanner(pc),a0
    moveq   #35,d1
    bsr.w   PrintFixed

    ; Row 26, Col 2: Dedication
    move.l  #$4D040003,VDP_CTRL ; Row 26, Col 2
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
    ; d0 = Plane A byte offset, d2 = tile word
    move.w  d0,d1
    bsr.s   SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d2,VDP_DATA
    move.w  d0,d1
    addi.w  #128,d1             ; Next row (+64 words)
    bsr.s   SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d2,VDP_DATA
    rts

PlotVBar3:
    move.w  d0,d1
    bsr.s   SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d0,d1
    addi.w  #128,d1
    bsr.s   SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d0,d1
    addi.w  #256,d1
    bsr.s   SetPlaneA
    move.w  d2,VDP_DATA
    rts

SetPlaneA:
    andi.l  #$0000FFFF,d1
    ori.w   #$4000,d1
    swap    d1
    ori.l   #$00000003,d1
    move.l  d1,VDP_CTRL
    rts

; 12 Clock Positions around Center (Col 8, Row 10) in Plane A byte offsets
TorusCoords:
    dc.w (6*64+8)*2             ; 0 (12 o'clock - Root)
    dc.w (6*64+10)*2            ; 1
    dc.w (8*64+12)*2            ; 2
    dc.w (10*64+12)*2           ; 3 (3 o'clock)
    dc.w (12*64+12)*2           ; 4
    dc.w (14*64+10)*2           ; 5
    dc.w (14*64+8)*2            ; 6 (6 o'clock)
    dc.w (14*64+6)*2            ; 7
    dc.w (12*64+4)*2            ; 8
    dc.w (10*64+4)*2            ; 9 (9 o'clock)
    dc.w (8*64+4)*2             ; 10
    dc.w (6*64+6)*2             ; 11

RootShifts:
    dc.b 0,6,10,3,2,9           ; C, F#, Bb, Eb, D, A
BlackKeyMask:
    dc.b 0,1,0,1,0,0,1,0,1,0,1,0
HelpBanner:
    dc.b 'D-PAD:SCALE  A:MODE  B:ROOT  C:THEME'
DedicationTxt:
    dc.b 'DEDICATED TO MIRCEA KITSUNE  *  CC0 '
    even

; Minimalist 8x8 1bpp Uppercase/Digit/Symbol Font ($20..$5F)
Font1BPP:
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; ' '
    dc.b $18,$18,$18,$18,$18,$00,$18,$00    ; '!'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '"'
    dc.b $24,$7E,$24,$24,$7E,$24,$00,$00    ; '#'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '$'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '%'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '&'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '''
    dc.b $0C,$18,$30,$30,$30,$18,$0C,$00    ; '('
    dc.b $30,$18,$0C,$0C,$0C,$18,$30,$00    ; ')'
    dc.b $00,$24,$18,$7E,$18,$24,$00,$00    ; '*'
    dc.b $00,$18,$18,$7E,$18,$18,$00,$00    ; '+'
    dc.b $00,$00,$00,$00,$00,$18,$18,$30    ; ','
    dc.b $00,$00,$00,$7E,$00,$00,$00,$00    ; '-'
    dc.b $00,$00,$00,$00,$00,$18,$18,$00    ; '.'
    dc.b $06,$0C,$18,$30,$60,$40,$00,$00    ; '/'
    dc.b $3C,$66,$6E,$76,$66,$3C,$00,$00    ; '0'
    dc.b $18,$38,$18,$18,$18,$7E,$00,$00    ; '1'
    dc.b $3C,$66,$0C,$18,$30,$7E,$00,$00    ; '2'
    dc.b $3C,$66,$1C,$06,$66,$3C,$00,$00    ; '3'
    dc.b $0C,$1C,$3C,$6C,$7E,$0C,$00,$00    ; '4'
    dc.b $7E,$60,$7C,$06,$66,$3C,$00,$00    ; '5'
    dc.b $1C,$30,$7C,$66,$66,$3C,$00,$00    ; '6'
    dc.b $7E,$06,$0C,$18,$30,$30,$00,$00    ; '7'
    dc.b $3C,$66,$3C,$66,$66,$3C,$00,$00    ; '8'
    dc.b $3C,$66,$3E,$06,$0C,$38,$00,$00    ; '9'
    dc.b $00,$18,$18,$00,$18,$18,$00,$00    ; ':'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; ';'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '<'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '='
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '>'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '?'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '@'
    dc.b $18,$3C,$66,$7E,$66,$66,$00,$00    ; 'A'
    dc.b $7C,$66,$7C,$66,$66,$7C,$00,$00    ; 'B'
    dc.b $3C,$66,$60,$60,$66,$3C,$00,$00    ; 'C'
    dc.b $78,$6C,$66,$66,$6C,$78,$00,$00    ; 'D'
    dc.b $7E,$60,$7C,$60,$60,$7E,$00,$00    ; 'E'
    dc.b $7E,$60,$7C,$60,$60,$60,$00,$00    ; 'F'
    dc.b $3C,$66,$60,$6E,$66,$3E,$00,$00    ; 'G'
    dc.b $66,$66,$7E,$66,$66,$66,$00,$00    ; 'H'
    dc.b $3C,$18,$18,$18,$18,$3C,$00,$00    ; 'I'
    dc.b $1E,$0C,$0C,$0C,$6C,$38,$00,$00    ; 'J'
    dc.b $66,$6C,$78,$78,$6C,$66,$00,$00    ; 'K'
    dc.b $60,$60,$60,$60,$60,$7E,$00,$00    ; 'L'
    dc.b $63,$77,$7F,$6B,$63,$63,$00,$00    ; 'M'
    dc.b $66,$76,$7E,$7E,$6E,$66,$00,$00    ; 'N'
    dc.b $3C,$66,$66,$66,$66,$3C,$00,$00    ; 'O'
    dc.b $7C,$66,$66,$7C,$60,$60,$00,$00    ; 'P'
    dc.b $3C,$66,$66,$6E,$3C,$0E,$00,$00    ; 'Q'
    dc.b $7C,$66,$66,$7C,$6C,$66,$00,$00    ; 'R'
    dc.b $3C,$60,$3C,$06,$06,$3C,$00,$00    ; 'S'
    dc.b $7E,$18,$18,$18,$18,$18,$00,$00    ; 'T'
    dc.b $66,$66,$66,$66,$66,$3C,$00,$00    ; 'U'
    dc.b $66,$66,$66,$66,$3C,$18,$00,$00    ; 'V'
    dc.b $63,$63,$6B,$7F,$77,$63,$00,$00    ; 'W'
    dc.b $66,$3C,$18,$3C,$66,$66,$00,$00    ; 'X'
    dc.b $66,$66,$3C,$18,$18,$18,$00,$00    ; 'Y'
    dc.b $7E,$0C,$18,$30,$60,$7E,$00,$00    ; 'Z'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '['
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '\'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; ']'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '^'
    dc.b $00,$00,$00,$00,$00,$00,$00,$00    ; '_'

SCALE_COUNT     equ 48
ScaleTable:
    dc.w $09AD
    dc.b '01/48 HARMONIC MINOR          '
    dc.b '1  2  B3  4  5  B6  7 | W - H - '
    dc.w $05B3
    dc.b '02/48 PHRYGIAN DOMINANT       '
    dc.b '1  B2  3  4  5  B6  B7 | H - AUG'
    dc.w $05AD
    dc.b '03/48 NATURAL MINOR (AEOLIAN) '
    dc.b '1  2  B3  4  5  B6  B7 | W - H -'
    dc.w $04E9
    dc.b '04/48 MINOR BLUES             '
    dc.b '1  B3  4  B5  5  B7 | M3 - W - H'
    dc.w $05AB
    dc.b '05/48 PHRYGIAN                '
    dc.b '1  B2  B3  4  5  B6  B7 | H - W '
    dc.w $056B
    dc.b '06/48 LOCRIAN                 '
    dc.b '1  B2  B3  4  B5  B6  B7 | H - W'
    dc.w $0249
    dc.b '07/48 DIMINISHED 7TH ARPEGGIO '
    dc.b '1  B3  B5  BB7 | M3 - M3 - M3 - '
    dc.w $09CD
    dc.b '08/48 HUNGARIAN MINOR         '
    dc.b '1  2  B3  #4  5  B6  7 | W - H -'
    dc.w $09B3
    dc.b '09/48 DOUBLE HARMONIC MAJOR   '
    dc.b '1  B2  3  4  5  B6  7 | H - AUG2'
    dc.w $0973
    dc.b '10/48 PERSIAN SCALE           '
    dc.b '1  B2  3  4  B5  B6  7 | H - AUG'
    dc.w $09AB
    dc.b '11/48 NEAPOLITAN MINOR        '
    dc.b '1  B2  B3  4  5  B6  7 | H - W -'
    dc.w $0AAB
    dc.b '12/48 NEAPOLITAN MAJOR        '
    dc.b '1  B2  B3  4  5  6  7 | H - W - '
    dc.w $0D53
    dc.b '13/48 ENIGMATIC SCALE         '
    dc.b '1  B2  3  #4  #5  #6  7 | H - AU'
    dc.w $06D9
    dc.b '14/48 HUNGARIAN MAJOR         '
    dc.b '1  #2  3  #4  5  6  B7 | AUG2 - '
    dc.w $06CD
    dc.b '15/48 UKRAINIAN DORIAN        '
    dc.b '1  2  B3  #4  5  6  B7 | W - H -'
    dc.w $05BB
    dc.b '16/48 FLAMENCO MODE           '
    dc.b '1  B2  B3  3  4  5  B6  B7 | H -'
    dc.w $05AB
    dc.b '17/48 ARABIC MAQAM BAYATI     '
    dc.b '1  B2  B3  4  5  B6  B7 | H - W '
    dc.w $0AB5
    dc.b '18/48 MAJOR (IONIAN)          '
    dc.b '1  2  3  4  5  6  7 | W - W - H '
    dc.w $06AD
    dc.b '19/48 DORIAN                  '
    dc.b '1  2  B3  4  5  6  B7 | W - H - '
    dc.w $0AD5
    dc.b '20/48 LYDIAN                  '
    dc.b '1  2  3  #4  5  6  7 | W - W - W'
    dc.w $06B5
    dc.b '21/48 MIXOLYDIAN              '
    dc.b '1  2  3  4  5  6  B7 | W - W - H'
    dc.w $04A9
    dc.b '22/48 MINOR PENTATONIC        '
    dc.b '1  B3  4  5  B7 | M3 - W - W - M'
    dc.w $0295
    dc.b '23/48 MAJOR PENTATONIC        '
    dc.b '1  2  3  5  6 | W - W - M3 - W -'
    dc.w $029D
    dc.b '24/48 BLUES MAJOR             '
    dc.b '1  2  B3  3  5  6 | W - H - H - '
    dc.w $018D
    dc.b '25/48 HIRAJOSHI               '
    dc.b '1  2  B3  5  B6 | W - H - M3 - H'
    dc.w $04A3
    dc.b '26/48 INSEN                   '
    dc.b '1  B2  4  5  B7 | H - M3 - W - M'
    dc.w $0463
    dc.b '27/48 IWATO                   '
    dc.b '1  B2  4  B5  B7 | H - M3 - H - '
    dc.w $028D
    dc.b '28/48 KUMOI                   '
    dc.b '1  2  B3  5  6 | W - H - M3 - W '
    dc.w $018B
    dc.b '29/48 PELOG (BALINESE)        '
    dc.b '1  B2  B3  5  B6 | H - W - M3 - '
    dc.w $0AAD
    dc.b '30/48 MELODIC MINOR (JAZZ MINO'
    dc.b '1  2  B3  4  5  6  7 | W - H - W'
    dc.w $055B
    dc.b '31/48 ALTERED (SUPER LOCRIAN) '
    dc.b '1  B2  B3  B4  B5  B6  B7 | H - '
    dc.w $06D5
    dc.b '32/48 LYDIAN DOMINANT         '
    dc.b '1  2  3  #4  5  6  B7 | W - W - '
    dc.w $06AB
    dc.b '33/48 PHRYGIAN #6 (DORIAN B2) '
    dc.b '1  B2  B3  4  5  6  B7 | H - W -'
    dc.w $0B55
    dc.b '34/48 LYDIAN AUGMENTED        '
    dc.b '1  2  3  #4  #5  6  7 | W - W - '
    dc.w $05B5
    dc.b '35/48 MIXOLYDIAN B6 (HINDU)   '
    dc.b '1  2  3  4  5  B6  B7 | W - W - '
    dc.w $056D
    dc.b '36/48 LOCRIAN #2              '
    dc.b '1  2  B3  4  B5  B6  B7 | W - H '
    dc.w $0555
    dc.b '37/48 WHOLE-TONE SCALE        '
    dc.b '1  2  3  #4  #5  B7 | W - W - W '
    dc.w $06DB
    dc.b '38/48 DIMINISHED (HALF-WHOLE) '
    dc.b '1  B2  B3  3  #4  5  6  B7 | H -'
    dc.w $0B6D
    dc.b '39/48 DIMINISHED (WHOLE-HALF) '
    dc.b '1  2  B3  4  B5  B6  6  7 | W - '
    dc.w $0999
    dc.b '40/48 AUGMENTED (HEXATONIC)   '
    dc.b '1  B3  3  5  #5  7 | M3 - H - M3'
    dc.w $0655
    dc.b '41/48 PROMETHEUS (MYSTIC)     '
    dc.b '1  2  3  #4  6  B7 | W - W - W -'
    dc.w $0EB5
    dc.b '42/48 DOMINANT BEBOP          '
    dc.b '1  2  3  4  5  6  B7  7 | W - W '
    dc.w $0089
    dc.b '43/48 MINOR TRIAD             '
    dc.b '1  B3  5 | M3 - M3 - P4         '
    dc.w $0091
    dc.b '44/48 MAJOR TRIAD             '
    dc.b '1  3  5 | M3 - M3 - P4          '
    dc.w $0049
    dc.b '45/48 DIMINISHED TRIAD        '
    dc.b '1  B3  B5 | M3 - M3 - AUG4      '
    dc.w $0111
    dc.b '46/48 AUGMENTED TRIAD         '
    dc.b '1  3  #5 | M3 - M3 - M3         '
    dc.w $0491
    dc.b '47/48 DOMINANT 7TH            '
    dc.b '1  3  5  B7 | M3 - M3 - M3 - W  '
    dc.w $0493
    dc.b '48/48 DOMINANT 7B9            '
    dc.b '1  B2  3  5  B7 | H - AUG2 - M3 '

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
    org $07FFFF
    dc.b $00

