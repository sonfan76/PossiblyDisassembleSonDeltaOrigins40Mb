; ============================================================================
; 12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM ROM (SEGA GENESIS / MEGA DRIVE)
; Dedicated in memory of Mircea Kitsune & Michael Jackson  *  CC0 1.0 Public Domain
; Build: vasmm68k_mot -Fbin -o 12_tone_torus_v340.bin 12_tone_torus_v340.asm
;
; ============================================================================
; ARCHIVAL ENGINEERING NOTE (v405 - FM32 >=32,000 PAN/TL & >=32,768 UNSIGNED FIX)
;   Why:     Above INST 32,256 (+$0CC800), raw mulu #26 + lea FMPatchBank walks past
;            Bank 0 FMPatchBank into unrelated ROM bytes for $B4/$B5 pan/LFO & TL,
;            and signed tst.w/bpl.w/ble.w/blt.w misfires at INST >= 32,768 ($8000).
;   Contract: FM32_ResolvePatchAddr takes d0.l (0..FM32_INST_MAX), maps SSF2 Slot 6
;            ($A130FD/$A130FC) if >= 512, and returns a0 -> 26B YM2612 patch data.
;   Callers (12 total): LoadFMPatch0, LoadFMPatch1, .NoBndClr, .NoCh2PanFix,
;            .SkipCh2Pan_2..4, RefreshMidiAutoVib, ApplyPiano88Ch0, CalcPianoPanB4,
;            ApplyMidiVelocityTL, and ApplyGmChannelPan.
;   Safety:  Gated behind ifne HAS_FM32_BANK -> 0 bytes changed on <=32,256 builds.
; ============================================================================
; ARCHIVAL ENGINEERING NOTE (v403 - FEVERDREAM 5 GiB TO 2 TiB OVERFLOW MODES)
;   Two Distinct Boundaries:
;     1. 4 GiB (4,095.94 MiB / $FFFEFFFF) Toolchain & Header Wall: single-file
;        32-bit vasm ORG & ROM End Header stop at 4,095.94 MiB (Pages 7..8191).
;        Sizes >4 GiB (4,096 MiB / 5 GiB to 2 TiB) require --feverdream-5gb-to-2tb-sidecar
;        or --vasm-5gb-to-2tb-insanity.
;     2. 32 GiB (32,767.94 MiB / $7FFFEFFFF) 16-Bit XTE Mapper Wall: from >4 GiB
;        (5 GiB) to 32 GiB, the 16-bit XTE word latch ($A130FC/$A130FE) still
;        addresses all 65,536 pages (HAS_FEVERDREAM_2TB = 0). Above 32 GiB up to
;        2 TiB (2,097,151.94 MiB), HAS_FEVERDREAM_2TB = 1 upgrades Slot 6/7 writes
;        to 32-bit longwords (move.l, up to 4,194,304 pages x 512 KiB).
;   Safety:  HAS_FEVERDREAM_2TB = 0 on all <=32 GiB builds -> 0 bytes changed.
; ============================================================================
; ARCHIVAL ENGINEERING NOTE (v402 - SLOT 7 PCM BASE OFFSET WITH SLOT 6 FM BANK)
;   Purpose: When HAS_FM32_BANK == 1, Slot 6 FM pages occupy SSF2 Pages
;            7..(7+FM32_PAGE_CNT-1) and ExtPCMWaveBank starts at Page
;            7+FM32_PAGE_CNT. Adding FM32_PAGE_CNT inside ifne HAS_FM32_BANK
;            (both <=32MB and >32MB paths) maps Slot 7 to ExtPCMWaveBank.
;   Gate:    HAS_FM32_BANK (0 -> 0 bytes changed; exact v398-v401 parity).
; ============================================================================
; ARCHIVAL ENGINEERING NOTE (v401 - XTE-EXPERIMENTAL 16-BIT SSF2 WORD MAPPER)
;   Purpose: Extends >128 MiB ROMs up to 4 GiB (Pages 7..8191, up to 4,193,792
;            PCM waves or 79,536,128 FM patches) via 16-bit word page writes
;            to $A130FC (Slot 6 FM) and $A130FE (Slot 7 PCM).
;   Gate:    HAS_XTE_EXPERIMENTAL (0 by default -> 0 bytes assembled; exact
;            v398/v399/v400 SHA-256 parity; 1 only when --xte-experimental or
;            --max-rom-mb > 128).
;   Markers: All gated code uses '; XTE-EXPERIMENTAL:' and [XTE-EXP-v401].
; ============================================================================
; ARCHIVAL ENGINEERING NOTE (v400 - SSF2 SLOT 6 32-BIT FM PATCH BANKING)
;   Purpose: Enables >32,256 FM patches (up to 2,418,053 on 127.94 MiB 8-bit
;            SSF2) without overflowing fixed Bank 0 (<$380000).
;   Gate:    HAS_FM32_BANK (0 by default -> byte-for-byte v398/v399 SHA-256
;            parity; 1 when --ssf2-fm-bank or >32,256 FM patches on SSF2).
;   Mapper:  SSF2 Slot 6 ($A130FD -> $300000-$37FFFF, 512 KiB/page, 9,709
;            patches/page = 26B data + 28B name), independent of Slot 7 PCM.
;   Markers: All gated code & symbols use the FM32_ prefix, the
;            '; THIRTYTWOBIT-FM:' comment prefix, and the [FM32-BANK-v400] tag.
;   Safety:  INST 00..511 stay pinned in Bank 0; Z80 DAC (<$008000) & PDF/Book
;            parity are untouched.
; ============================================================================
;  91. Opt-In Experimental 8-Bit SSF2 (>32MB: 47.94..128MB) & 32-Bit Wave Path (v399):
;      - WHAT: Adds experimental --max-rom-mb ceilings (47.94, 48, 63.94, 64, 95.94, 96,
;        111.94, 112, 127.94, 128 MiB -> Pages 7..255, up to 127,488 PCM waves), gated
;        behind HAS_EXP_32BIT_SSF2 (1 only when _end_addr > $01FFFFFF, 0 on <=32MB).
;      - WHY: Standard <=32MB builds assemble with HAS_EXP_32BIT_SSF2=0 (byte-for-byte
;        identical to v398), while >32MB experimental builds use RAM_PCM_WAV_L ($FF02C6)
;        and pure 68000 32-bit shifts so indices >= 32,768 never sign-wrap or overflow.
;  90. Invalidate $A00F0B Bank Cache When Staging WAV 017+ Into $A00B00 (v398):
;      - WHAT: Writes $FF to $A00F0B inside .SbExtWave when setting $A00F0C/$0F0D=$0B00.
;      - WHY (THE BUG WE FIXED): .SbExtWave overwrote $A00F0C/$0F0D to $0B00 (Z80 SRAM)
;        while leaving $A00F0A/$0F0B at $00/$00 (Bank 0). Switching back to CC0 WAV 00..16
;        hit .SbBankKeep ($00 == $00), leaving $A00F0C/$0F0D stuck at $0B00 instead of
;        restoring PCMWaveBank ($8000+). Setting $A00F0B=$FF forces .SbBankChanged on return.
;      - RULE FOR FUTURE DEVS & AI: Any routine that modifies $A00F0C/$0F0D directly
;        MUST also set $A00F0B=$FF so .SbSetBaseAddr always restores ROM bank pointers.
;  89. Stage External WAV 017+ Into Free Z80 SRAM ($A00B00..$A00EFF) (v396):
;      - WHAT: Copies the active 1,024-byte WAV 017+ table into unused Z80 SRAM
;        ($A00B00..$A00EFF) once on wave change (tracked via RAM_PCM_LOADED_WAV $FF02C4)
;        and points Z80 $0F0C/$0F0D at $0B00 with $0F01=0, replacing cnop 0,$8000 with
;        dcb.b ((*+$7FFF)&~$7FFF)-*,$00 so vasm never shifts org $000200.
;      - WHY: Eliminates per-sample Z80 $6000 bank switching between Bank 0 drums
;        (DACKickPCM/DACSnarePCM) and high-ROM ExtPCMWaveBank ($380000+ in SSF2).
;      - RULE FOR FUTURE DEVS & AI: Z80DriverBin ($0000..$00B8) is untouched; never
;        copy into $A00B00 unless RAM_PCM_WAV != RAM_PCM_LOADED_WAV.
;  88. Bank-1 Contiguous Z80 Audio Pinning: PCMWaveBank Before PCMWaveNames (v392):
;      - WHAT: Places PCMWaveBank (WAV 00..16, 17 KB) immediately after DACKickPCM +
;        DACSnarePCM and moves PCMWaveNames AFTER PCMWaveBank (next to FMPatchBank).
;      - WHY: When 2,048+ external .wav waves are loaded, PCMWaveNames grows to 57+ KB.
;        Keeping PCMWaveNames above PCMWaveBank pushed PCMWaveBank past $012000 (Bank 2),
;        splitting it away from DACKickPCM/DACSnarePCM (< $008000, Bank 0) and causing
;        Z80 $6000 bank contention during simultaneous drums + [HARM]/[PCM] on 4MB+ ROMs.
;      - RULE FOR FUTURE DEVS & AI: NEVER insert variable-length name or patch tables
;        between DACKickPCM, DACSnarePCM, and PCMWaveBank. All three MUST stay contiguous
;        under $008000 (Bank 0). Place all name/patch/album tables AFTER PCMWaveBank, and
;        place ExtPCMWaveBank (WAV 017+) at the very end of the ROM ($380000+ in SSF2 mode).
;  87. Self-Contained Page 4 RESET/EXIT & Footer Subroutines for vasm (v360):
;      - WHAT: Replaces cross-scope .local jumps in Page 4 with self-contained
;        InstResetAllClose and DrawInstFooter routines (zero global label splits).
;  86. Page 4 (INST) 3-Box Pure-Black Rolling Instrument Wheel (v359):
;      - WHAT: Adds 4th Settings tab INST (PAGE 1  PAGE 2  PAGE 3  INST) with three
;        stacked pure-black ($0000) rolling drums: GTR (7 rows), PNO (7 rows),
;        and PCM (5 rows), separated by yellow $006F dividers and white-lit G/T/R,
;        P/N/O, P/C/M border badges when focused.
;      - WHY: Lets players visually scroll & audition GTR, PNO, and PCM in one view.
;  85. Even 32KB PCMWaveBank Alignment + Silent TFI Filter (--raw-tfi) (v358):
;      - WHAT: Aligns PCMWaveBank to $8000 when .tfi patches are loaded, filters
;        silent .tfi rips by default (--raw-tfi opt-in), restores 24-char PatchNames
;        (HARPSICHORD III), and locks 24-byte .wopn name stride.
;      - WHY: Preserves Fairlight Choir Z80 playback at any .tfi count & skips dead rips.
;  84. Clean 23-Char PatchName Window (Cols 2..24) Before OCT:4 (v355):
;      - WHAT: Changes PatchNames print length at $4A840003 from 24 chars (moveq #23,d1)
;        to 23 chars (moveq #22,d1) and clears Col 25 ($4AB20003) before OCT:4.
;      - WHY: Prevents the 24th character of long .tfi names from bleeding into Col 25.
;  83. Fix TFI Patch Table Alignment, WopnNoteOffsets Bounds & 32-Bit adda.l (v354):
;      - WHAT: Moves WopnNoteOffsets after TFI patches so FMPatchBank + 512*26 aligns 1:1,
;        guards CalcScaleDegreePitch against reading WopnNoteOffsets for slots >= 256,
;        and upgrades all remaining FMPatchBank lookups to 32-bit adda.l.
;      - WHY: Eliminates the +128B patch shift, random pitch transpose, and 64KB wrap on TFI.
;  82. Full 10-Deep Wrap When Wrapping From INST 00 or EXT_INST_MAX (v353):
;      - WHAT: When pressing A+Up while already on 00 (or A+Down while already on top patch),
;        wraps to the opposite end on step 1 and completes the remaining 9 steps of +-10.
;      - WHY: Keeps A+Up/Down a true 10-patch jump even on wrap-around (A+Left/Right handles +-1).
;  81. Double-Tap Wrap When Already at INST 00 or EXT_INST_MAX on A+Up/Down (v352):
;      - WHAT: Checks RAM_INST_IDX before the +-10 loop in .AChkU and .AChkD: if already
;        at 00, A+Up wraps to EXT_INST_MAX (or 39); if already at EXT_INST_MAX, A+Down wraps to 00.
;      - WHY: Preserves the clean home-base stop at 00 while letting players wrap around on a second tap.
;  80. Stop A+Up/Down (+-10) Cleanly at INST 00 Instead of Wrapping Across 0 (v351):
;      - WHAT: Clamps .AChkULp and .AChkDLp at INST 00 when crossing 0 in either direction,
;        while preserving single-step A+Left/Right wrap across 0 <-> EXT_INST_MAX.
;      - WHY: Gives players an instant home-base stop at INST 00 when paging +-10.
;  79. Fix 255 -> 512 Forward Boundary Jump on A+Right & A+Down (v350):
;      - WHAT: Loads #EXT_INST_MAX into d0 before cmpi.w #512,d0 in .AChkR256 & .AChkD256.
;      - WHY: cmpi.w #512,EXT_INST_MAX had an immediate constant as destination EA,
;        causing 255 -> 0 wrap instead of jumping 255 -> 512 into the TFI library.
;  78. Uniform Reversible +-10 A+Up/Down & Clean INST Left-Edge Clear (v349):
;      - WHAT: Keeps A+Up/Down a uniform +-10 patches across all banks (0..39, 128..255,
;        512+) and clears Row 21 Col 1 ($4A820003) before drawing PatchNames.
;      - WHY: Makes A+Up/Down 100% reversible across bank boundaries and prevents
;        leftover 5-digit TFI characters (BINST/TINST/NINST) on 3-digit INST names.
;  77. Optional 3-Mode Expansion Port Link ($400000) & --slave-stub-asm Generator (v340):
;      - WHAT: Adds opt-in Page 3 EXP PORT LINK ($FF02BA: 0=OFF DEFAULT, 1=LATCH $400000,
;        2=BUS HOLD YM) plus --slave-stub-asm CLI generator for Option 3 Console 2 stub.
;      - WHY: Keeps Port 2 DE-9 / BlastEm IPC Link 100% untouched while supporting all 3
;        expansion-port hardware topologies safely (open-bus $FF safe if toggled on).
; ARCHIVAL ENGINEERING NOTE (FOR POST-FLASH HUMANS & GALLIUM ARSENIDE 68K CORES):
;   1. Temperament vs. Concert Pitch Decoupling (v153):
;      RAM_TEMPERAMENT ($FF00F8) selects 0=EQUAL (12-TET) or 1=RAMEAU 1726 (or custom .scl).
;      RAM_TUNING_IDX  ($FF006A) selects 0=440HZ, 1=432HZ, 2=444HZ, 3=415HZ.
;      Combined table index = (RAM_TEMPERAMENT << 2) | RAM_TUNING_IDX (0..7, 26 bytes/block).
;   2. Z80 32KB Bank Window, PCMWaveBank Alignment & Drum-Off Invariant (v154):
;      - WHY [PCM] WENT SILENT AFTER DRUMS IN v153: Z80DriverBin loads only a single 32KB
;        ROM bank into $6000 ($A00F0A/$0F0B) and reads wavetables via ADD HL,DE ($0088).
;        When v153 added +200B of Rameau tables, the 8KB ($2000) PCMWaveBank crossed $008000,
;        causing DE + HL to wrap past $FFFF into $0000 Z80 RAM (zeros = permanent silence)
;        once SendDrumToZ80 switched $6000 and invalidated the bank cache ($0F0E = $FF).
;      - WHY cnop 0,$2000 (NOT $8000): Since $8000 = 4 * $2000, aligning the 8KB PCMWaveBank
;        to $2000 guarantees it NEVER crosses a $8000 bank boundary while adding <8KB padding
;        (cnop 0,$8000 adds ~24KB and pushes InitVDP/DrawScreen past 16-bit bsr.w range).
;      - MainLoop MUST keep 32-bit jsr for PlayRingChimeIfOn, DrawSettingsOverlay, ClearPlaneB,
;        and HandleSettingsInput, which sit just past +32KB when PCMWaveBank is aligned.
;      - SyncPCMToZ80 & .JamOff MUST clear $A00F04/$A00F05 when RAM_DAC_REM == 0 so turning
;        drums off mid-hit never leaves a stale drum transfer pending in Z80 RAM.
;   3. Z80 WriteSil Relative Jump Fix at $00AB (v155):
;      - BEFORE (v154): dc.b $79,$FE,$80,$28,$07,... (JR Z,+7 from $00AD landed at $00B4,
;        mid-operand of LD ($4001),A, derailing Z80 into $8000+ banked ROM when both
;        [PCM] and drums were silent).
;      - AFTER  (v155): dc.b $79,$FE,$80,$28,$09,... (JR Z,+9 from $00AD lands cleanly on
;        JP $000C at $00B6, eliminating BlastEm multi-byte / banked write errors and
;        preventing rogue Z80 bus contention on real Sega Genesis / Mega Drive hardware).
;      - Preserves exact 185-byte driver size ($0000..$00B8) and zero cycle change in active loop.
;   4. Tonic-Center Key-Color Rotation & RAM_ROT_FNUM Cache (v156):
;      - RAM_TEMP_ROT ($FF00FA) selects 0=FIXED C (historical Baroque key color) or
;        1=FOLLOW ROOT (rotates active temperament so pure 5/4 third tracks RAM_KEY_ROOT).
;      - RebuildRotatedFNum populates 13-word RAM_ROT_FNUM ($FF0120..$FF0139) whenever
;        RAM_KEY_ROOT, RAM_TEMPERAMENT, RAM_TEMP_ROT, or RAM_TUNING_IDX changes, keeping
;        FNumTables (208B) & PCMWaveBank alignment intact while locking Concert A4.
;   5. Click-Free [PCM] Note-to-Note Transition Invariant (v167):
;      - TriggerPCMWave checks RAM_PCM_ACTIVE first: if [PCM] is already sounding, it
;        branches straight to RefreshPCMPitch without re-writing YM2612 $2B or resetting
;        RAM_PCM_POS, and SyncPCMToZ80 preserves Z80 bank cache ($A00F0E) across notes.
;   6. Book Sprite VRAM Tile Layout & 16KB Bank Boundary Invariant (v175):
;      - VDP VRAM $1800..$3FFF holds 320 tiles ($00C0..$01FF) before the $4000 16KB bank
;        boundary. Because a 24x24 sprite is 9 contiguous tiles, Wedge 11 lit (index 315..323)
;        cannot straddle 319->320 without splitting mid-sprite. Therefore, tiles 0..314 load
;        at $00C0..$01FA, and all 9 tiles of Wedge 11 lit load contiguously at $0001..$0009
;        (pre-ASCII VRAM $0020..$013F), followed by the 18 Strip tiles at $000A..$001B.
;   7. BOOK LARGE Paired-Sprite Packing & VDP 320px Scanline Pixel Limit (v178):
;      - In H40 (320x224) mode, the Genesis VDP draws at most 320 sprite pixels/scanline.
;      - 16 x 16px sprites (256px) + 3 x 24px torus wedges (72px) = 328px -> clipped frets 14-15.
;      - Packing 2 cells per 24x32 ($0B00) sprite cuts strip load to 8 x 24 = 192px (264px total).
;   8. 4-Way VISUAL MODE & Unclipped 134x134px BOOK LARGE Dual-Sprite Wedges (v182):
;      - 0=BOOK LARGE: 134x134px torus (ro=63, ri=27, 24 sprites: 32x24 outer + 16x16 inner/wedge)
;        + 160x32px strip (32 sprites total, <= 256px/scanline, zero flat-edge clipping).
;      - 1=BOOK MEDIUM: Exact v179 116x116px torus (141+wx,160+wy) + 160x32px strip (Y=196).
;      - 2=BOOK SMALL: Compact 92x92px torus + 128x24px strip | 3=CLASSIC BLKS: Legacy Plane A.
;      - XL tiles use VRAM $7600..$99FF (288 tiles) & Medium uses $9A00..$B7FF (240 tiles).
;   9. WOPN2 Operator Order, Carrier Loudness & Runtime OP WARP ($FF0148) (v250):
;      - WHY WOPN2 SOUNDED OTHERWORLDLY & QUIET IN v249: WOPN2 stores its 4 operator
;        blocks in YM2612 hardware register order (Op 1, Op 3, Op 2, Op 4 -> $30,$34,$38,$3C).
;        Re-indexing (0,2,1,3) swapped Op 2 & Op 3 (turning modulators into carriers) while
;        leaving carrier Total Level (TL) quieter than built-in CC0 patches. Fixing the
;        build-time order to (0,1,2,3) and boosting carrier TL by 8 steps (clamped >= $0A)
;        makes .wopn banks play true, full-volume GM/XG instruments by default.
;      - WHY RAM_OP_WARP ($FF0148) IS A SEPARATE FLAG WITH RUNTIME FMRegOffsetsWarp:
;        Keeping OP WARP in its own word ($FF0148) preserves RAM_EXT_INST_ON ($FF0146) bits
;        for future external patch formats (.opm, .tfi, .dmp, .vgi). Swapping Op 2 <-> Op 3
;        register destinations at runtime in LoadFMPatch0/1 costs zero extra ROM space,
;        preserves the 10+ second evolving otherworldly sustain universally across all patch
;        types, and lets players layer a clean CC0/WOPN voice with a warped voice per slot.
;  10. WOPN2 True Register Order & Dual Warp Modes (MYST vs. ALIEN) (v258):
;      - WHY NORMAL .WOPN SOUNDED LIKE ENDLESS SPACE SFX IN v257: In WOPN2-B2NK,
;        each 7-byte operator block stores SL/RR ($80) at byte 4 and D2R ($70) at byte 5.
;        Reading range(6) in v257 wrote D2R ($00) into SL/RR ($80), setting Release Rate
;        RR=0 so every note trailed off forever. Mapping (0,1,2,3,5,4) with hardware
;        bitmasks (&$7F on DT/MUL & TL, &$1F on D2R) restores true GM/XG envelopes.
;      - WHY BOTH MYST AND ALIEN WARPS ARE PRESERVED IN OP WARP ($FF0148):
;        Modes 1/3/4 (MYST) load WopnWarpBank (exact v249 10+ sec ambient swell), while
;        Modes 2/5 (ALIEN) swap $70 <-> $80 via FMRegOffsetsAlien (exact v257 deep-space
;        sci-fi SFX mode).
;  11. Exact libOPNMIDI WOPN_parseInstrument Offsets & Symmetric ALIEN [GTR]/[PNO] (v259):
;      - Exact wopn_file.c layout: cursor[35]=fbalg ($B0), cursor[36]=lfosens ($B4),
;        operators[0..3] at cursor[37 + l*7] in native YM2612 order ($30..$80).
;      - OP WARP ($FF0148) now supports 7 symmetric modes: 0=OFF, 1=MYST(ALL),
;        2=ALIEN(ALL), 3=MYST[GTR], 4=MYST[PNO], 5=ALIEN[GTR], 6=ALIEN[PNO].
;  12. Triple-Flavor OP WARP Architecture: MYST, ALIEN & DRIFT (v260):
;      - OFF (NORMAL): Exact wopn_file.c 35/36/37 GM/XG & CC0 playback.
;      - MYST: WopnWarpBank (exact v249 10+ sec Myst swell) / Op2<->Op3 on CC0.
;      - ALIEN: WopnAlienBank (exact v257 Aliens deep-space SFX) / $70<->$80 on CC0.
;      - DRIFT: Runtime $70<->$80 swap on true 35/36/37 bytes (v259 shimmer).
;  13. Independent GTR WARP & PNO WARP Menu Rows (v261):
;      - Splits OP WARP into Row 17 GTR WARP ($FF0148) and Row 18 PNO WARP ($FF014A),
;        each cycling 0=OFF (NORMAL), 1=MYST, 2=ALIEN, 3=DRIFT independently.
;      - Fixes DrawSettingsOverlay Row 9 STEREO PAN check (cmpi.w #9,d6).
;  14. Built-in CC0 Patch 36: JAPANESE SHAMISEN (v262):
;      - Appends INST 36: JAPANESE SHAMISEN (Algo 5, FB 6) right after INST 35 and
;        adjusts reserved padding from 92 to 91 slots so INST 128..255 stay aligned.
;  15. Built-in CC0 Patch 37: HARPSICHORD 2 (Ruckers Double-Manual 8'+4'+2') (v263):
;      - Appends INST 37: HARPSICHORD 2 (Algo 5, FB 6, detuned 2x/1x/2x/4x 3-choir
;        metallic wire ring + felt-jack damper RR=10..11) and adjusts reserved
;        padding from 91 to 90 slots so INST 128..255 stay aligned.
;  16. PatchNames 24-Byte Stride Alignment Fix for INST 36 (v264):
;      - WHY INST 128..255 SHOWED 2 LEADING CHARS IN v263: 'INST 36: JAPANESE SHAMISEN'
;        was 26 bytes instead of 24 bytes, shifting all subsequent PatchNames entries by +2B.
;        Padding 'INST 36: SHAMISEN       ' to exact 24 bytes restores 1:1 stride alignment.
;  17. Neoclassical Dual-Stack Harpsichord 2 Voicing (Algo 4, FB 7) (v265):
;      - Replaces glassy Algo 5 Patch 37 with dual-stack Algo 4 (FB=7): Stack A (5x->1x
;        FB=7 bridge comb) + Stack B (9x->2x fast D1R=19 quill transient + 4' octave).
;  18. Algorithm 1 (FB=7) 3-Modulator Sum Harpsichord 2 Voicing (v266):
;      - Derived directly from xg.wopn * Harpsichord (Adams) register analysis:
;        YM2612 Algo 1 ($39, FB=7) sums 3 parallel modulators (12x FB=7 wire comb,
;        1x detuned choir, 15x fast-decay quill click) into 1 carrier (Op4),
;        with hotter modulator levels ($1E/$1B/$17) and concert-ring envelope.
;  19. Built-in CC0 Patch 38: HARPSICHORD 3 (Living Baroque Era Algo 1) (v267):
;      - Keeps INST 37: HARPSICHORD 2 untouched and appends INST 38: HARPSICHORD 3
;        (Algo 1, FB=7, 6x+0.5x+10x -> 1x carrier, D1R=0/SL=0 ringing modulators,
;        AM=1 on Op1/Op2 + $D0 AMS=1 soundboard shimmer, RR=7 Baroque room tail).
;  20. Built-in CC0 Patch 39: HARPSICHORD III (Exact Algo 1 0.5x + +12st Baseline) (v268):
;      - Appends INST 39: HARPSICHORD III using exact Algo 1 ($39) 0.5x carrier bytes
;        and adds +12 semitone Block shift in CalcScaleDegreePitch when RAM_INST_IDX==39
;        (88*26 reserved slots keep INST 128..255 aligned).
;  21. Even-Alignment Fix for ArpSpeedTable & HarmStepTable (v269):
;      - WHY ARP/HARM MODES TRIGGERED AERR -> DFFFFE FREEZE IN v268: Odd-length byte
;        strings placed ArpSpeedTable ($0000DCE3) & HarmStepTable ($0000DD4D) at odd ROM
;        addresses; move.w (a0,d0.w) fired 68000 Address Error -> IntReturn rte -> DFFFFE.
;      - Adding 'even' before OctNames & word tables guarantees 16-bit alignment.
;  22. Z80 DAC Driver Invariant ($0000..$00B8):
;  76. 4-Tier Symbolic Secret Mandolin ([ ], [*]=30Hz, [+]=15Hz, [-]=10Hz) on Row 23 (v339):
;      - WHAT: Upgrades secret Page 2 Row ID 41 to 4 symbolic tiers ([ ], [*], [+], [-])
;        pinned to VDP Row 23 (slightly left, right above RESET ALL) with solid Row 14.
;  75. Secret Page 2 [ ] / [*] Mandolin X-Y-Z Tremolo Toggle & Solid TH Guard (v338):
;      - WHAT: Adds unnamed Easter-egg Row ID 41 ([ ] / [*]) above RESET ALL on Page 2
;        ($FF021C) that pulses Pad 2 X-Y-Z at ARP SPEED on both real hardware & BlastEm,
;        while restoring IO_CTRL2=$40 at .Sp2TxExit so [ ] holds X-Y-Z cleanly.
;  74. Restore Port 2 Gamepad Poll in BlastEm Link Mode Without OCT Jumps (v337):
;      - WHAT: Keeps IO_CTRL2=$40 when idle so BlastEm Controller 2 / dual-controller
;        works in [MSTR]/[UNIS] with zero P2:01-00 phantom OCT jumps, while skipping
;        Pad 2 poll only when LINK ROLE == SLAVE (3).
;  73. Skip Port 2 Gamepad Poll When Dual-Genesis DE-9 Link Owns Port 2 (v336):
;      - WHAT: Skips Port 2 gamepad handshake in ReadJoypad whenever RAM_LINK_ROLE != 0
;        so serial TX/RX pins on IO_DATA2 never trigger false Pad 2 Up/Down OCT jumps.
;  72. Indent LINK SOURCE Sub-Row Under LINK ROLE on Settings Page 3 (v335):
;      - WHAT: Indents SingleMenuLabels ID 40 (' LINK SOURCE : ') by 1 space under
;        'LINK ROLE   : ' while keeping exact 14-char stride and v271 PDF parity.
;  71. Sega Team Player Port 1 Multitap & Opt-In Dual-Controller Link (v334):
;      - WHAT: Adds Page 3 PORT 1 MODE (0=AUTO TAP, 1=STANDARD, 2=TEAM PLAYER) at $FF0216
;        and LINK SOURCE (0=MIDI ONLY default, 1=ALL MIDI+PAD, 2=PAD ONLY) at $FF021A.
;  70. Dual-Genesis Link Step 7: Instant 0-Cycle Unplugged CTS Fast-Exit (v333):
;      - WHAT: Skips the 2.1 ms CTS loop immediately when Port 2 Pin 2 is High (unplugged),
;        preventing 68000 stalls and ALSA FIFO drops during rapid torture-test chord mashes.
;  69. Dual-Genesis Link Step 6: Auto-CC123 All-Keys-Up Flush & 11-Voice Wrap Release (v332):
;      - WHAT: Releases overwritten Slave slot 0 in ForwardNoteOnToSlave and auto-sends
;        CC 123 All-Notes-Off to Slave whenever Master has zero active/sustained keys.
;  68. Dual-Genesis Link Step 5: 64-Byte Anti-Stuck-Note FIFOs & Slot-Wrap Release (v331):
;      - WHAT: Expands Link TX/RX FIFOs from 16B to 64B ($003F mask, 21 packets/frame)
;        and auto-sends Note-Off before reusing a busy Slave tracking slot.
;  67. Dual-Genesis Link Step 4: Real-Hardware Port 2 CTS/READY & IRQ-Safe 4800-Baud (v330):
;      - WHAT: Adds Slave READY pulse + Master CTS check and masks IRQs ($0700) during
;        4800-baud bit-banging on Port 2 DE-9 so physical Mega Drives never miss bytes.
;  66. Dual-Genesis Link Step 3: Pitch Bend ($E0) & MIDI CC ($B0) Mirroring (v329):
;      - WHAT: Forwards Pitch Bend ($E0..$EF) and Control Change ($B0..$BF) messages
;        from MASTER (TX) / MASTER UNISON to SLAVE (RX) with full v271 PDF parity.
;  65. Dual-Genesis Link Step 2: MASTER UNISON, Port 2 DE-9 Serial & HUD Badge (v328):
;      - WHAT: Expands LINK ROLE to 4 modes (OFF, MASTER, MASTER UNISON, SLAVE),
;        adds 4800-baud bit-banged Port 2 DE-9 serial TX/RX, and shows HUD badge.
;  64. Dual-Genesis Link Engine - Step 1: $400000 Bus & BlastEm IPC Bridge (v327):
;      - WHAT: Adds Page 3 option ID 38 (LINK ROLE: OFF/MASTER/SLAVE) at $FF0220,
;        16-byte Link TX FIFO ($FF0222..$FF0237), and 16-byte Link RX FIFO ($FF0238..$FF024D).
;      - HOW: In MASTER mode, overflows 6th+ simultaneous notes, Note-Offs, $C0 patch
;        changes, and CC 123 to the Slave Genesis (10-11 FM voices total).
;      - NOTE: ReadJoypad, Z80, YMWrite0/1, and SOLO mode (OFF) are 100% untouched.
;  63. Root-Relative MIDI Visual Highlighting on Torus & Strip (v326):
;      - WHAT: Subtracts RAM_KEY_ROOT (mod 12) from MIDI notes in RebuildMidiTorus
;        and TickMidiArp (.TmaMod12) before computing RAM_ACTIVE_MASK / RAM_LEAD_PC.
;      - WHY: Cell 0 on the 12-Tone Torus & Strip always represents the active tonic
;        root (RAM_KEY_ROOT). Previously MIDI notes used (note + 5) mod 12 without
;        subtracting RAM_KEY_ROOT, lighting the same cells regardless of root key.
;      - NOTE: MIDI concert audio pitch and Joypad controller mode are 100% untouched.
;  62. 5-Mode ROOT STEP Cycle Option on Settings Page 3 (v325):
;      - Adds ID 37 (ROOT STEP: DEFAULT (6/1), BOTH 1-STEP, BOTH 6-KEY,
;        BOTH FIFTHS, BOTH FOURTHS) at $FF0214 for Scale & Playbook modes.
;  61. Per-Channel CC 7 Volume & CC 10 Stereo Pan in GM MULTI Mode (v324):
;      - Adds indented Page 2 option ID 36 (GM CC7/CC10: ON/OFF) at $FF01D2,
;        16-ch volume table ($FF01D4..$FF01F3), and 16-ch pan table ($FF01F4..$FF0213).
;  60. Indent LATCH CAP & SUS HUD Sub-Rows on Settings Page 2 (v323):
;      - Indents IDs 31 & 32 by 1 space under MIDI SUSTAIN while keeping 14-char stride.
;  59. Multi-Timbral General MIDI Sound Module Mode (v322):
;      - Expands MIDI MODE ($FF018E) with 2=GM MULTI, adds IDs 33..35 on Page 2
;        (GM PATCH SRC, GM DRUMS CH10, MIDI VELOCITY), 16-ch RAM_GM_CH_INST
;        ($FF01B2..$FF01D1), Ch10 808/PSG drum routing, and velocity TL scaling.
;  58. Expose LATCH CAP ($FF01A8) & SUS HUD ($FF01AA) on Settings Page 2 (v321):
;      - Adds ID 31 (LATCH CAP: 12S/INFINITE) & ID 32 (SUS HUD: HIDDEN/AUTO/ALWAYS).
;  57. Add Hidden RAM_SUS_HUD_VIS ($FF01AA) Gate for SUS: HUD Badge (v320):
;      - WHAT: Allocates RAM_SUS_HUD_VIS ($FF01AA: 0=HIDDEN, 1=AUTO-MIDI default,
;        2=ALWAYS) and gates DrawScreen Row 22 Col 31 ($4B3E0003) SUS: badge.
;      - WHY: Keeps main HUD clean during solo Joypad play while exposing a ready
;        hook for a future Page 2/3 setting.
;  56. Upgrade HUD Sustain Badge Prefix to 8-Char SUS: at Row 22 Col 31 (v319):
;      - WHAT: Changes 6-char 'S:...' tags at $4B420003 to 8-char 'SUS:...' tags
;        at $4B3E0003 (Row 22 Cols 31..38, right-aligned flush under 440HZ).
;      - WHY: Matches 3-letter HUD prefixes (PSG:OFF, DLY:OFF) with zero ambiguity.
;  55. Move & Upgrade Sustain HUD Badge to Row 22 Col 33 Under 440HZ (v318):
;      - WHAT: Moves badge from $4BB60003 (Row 23 Col 27) to $4B420003 (Row 22 Col 33,
;        directly under 440HZ) and displays mode-specific 6-char tags:
;        '      ', 'S:HOLD', 'S:0.5S', 'S:1.5S', 'S:3.0S', 'S:6.0S', 'S:LTCH'.
;      - WHY: Aligns flush with right HUD column, identifies the active sustain mode,
;        and updates immediately when edited on Page 2 via .HsiFullRedraw.
;  54. Add Live [SUS] HUD Badge on Plane A Row 23 Col 27 (v317):
;      - WHAT: Prints '[SUS]' at $4BB60003 whenever RAM_MIDI_SUSTAIN != 0,
;        and '     ' when 0; triggers DrawScreen on CC 64 & Page 2 edits.
;      - WHY: Gives instant visual confirmation of active MIDI Sustain on the main HUD.
;  53. Add RAM_LATCH_CAP ($FF01A8) 12-Second Auto-Fade Cap to 1-CHORD LATCH (v316):
;      - WHAT: Allocates RAM_LATCH_CAP ($FF01A8: 1=720-frame/12s auto-fade default,
;        0=infinite latch) and extends MidiSusFramesTbl to (30, 90, 180, 360, 720).
;      - WHY: Prevents 1-CHORD LATCH from droning forever when idle while keeping
;        an easy hook for a future Settings menu row.
;  52. Prevent Joypad Keys From Latching During Active MIDI Sustain (v315):
;      - WHAT: Adds RAM_JOY_ACTIVE ($FF01A6) in .DispatchArt so releasing Joypad buttons
;        (d4 == 0) always runs one Joypad release pass even while RAM_MIDI_LAST >= 0.
;      - WHY: Keeps MIDI SUSTAIN strictly MIDI-only instead of latching Joypad notes.
;  51. Fix Stack Offset & Release Rate in Timed MIDI Sustain Fade-Out (v314):
;      - WHAT: Fixes `move.w 2(sp),d5` (was `12(sp)`, which read a3 high word $00FF)
;        after `movem.l d5-d6/a2-a3,-(sp)` in .TmaSusLp, and sets RR=6 ($56) / RR=5 ($55).
;      - WHY: Slots 1..4 skipped MidiKeyOffCh and lingered lightly at SL=5 forever.
;  50. Smooth Hardware Release Fade-Out on Timed MIDI Sustain Modes 2..5 (v313):
;      - WHAT: Calls SoftenMidiVoiceRelease (RR=4 for QUICK/SHORT, RR=3 for MEDIUM/LONG)
;        right before MidiKeyOffCh when a timed sustain timer expires in .TmaSusLp.
;      - WHY: Eliminates abrupt chop at timer expiry while keeping 0=OFF, 1=HOLD (CC64),
;        and 6=1-CHORD LATCH 100% crisp and untouched.
;  49. 7-Mode MIDI SUSTAIN (Timed Auto-Release + 1-Chord Latch) (v312):
;      - WHAT: Expands RAM_MIDI_SUSTAIN ($FF0194) to 7 modes: 0=OFF, 1=HOLD (CC64),
;        2=QUICK (0.5S), 3=SHORT (1.5S), 4=MEDIUM (3.0S), 5=LONG (6.0S), 6=1-CHORD LATCH.
;      - HOW: Allocates 5 per-slot countdown words RAM_MIDI_SUSTMR ($FF019C..$FF01A5),
;        ticks them in TickMidiArp, and auto-flushes old chords on fresh attack in Mode 6.
;  48. Rename Page 2 Setting ID 28 Label to MIDI SUSTAIN (v311):
;      - WHAT: Changes SingleMenuLabels ID 28 from 'SUSTAIN    :  ' to 'MIDI SUSTAIN: '.
;      - WHY: Spells out MIDI SUSTAIN in exact 14-char stride (like AUTO VIBRATO: ).
;  47. Direct CRAM $C010 Update in .EditNutColor & [ALB] Palette Note (v310):
;      - WHAT: Writes RAM_NUT_COLOR directly to VDP CRAM $C0100000 in .EncApply.
;      - WHY: ApplyPalette rewrites CRAM $C000..$C00E, overwriting active scale colors
;        ($C006..$C00A) until the next DrawScreen call.
;      - NOTE TO FUTURE DEVELOPERS & AI: LoadTrackMeta ([ALB] Jukebox song start) also
;        calls ApplyPalette, producing a brief 1-tick theme-palette flash on $C006..$C00A
;        before DrawScreen applies ScaleColors. Leave ApplyPalette untouched unless the
;        author explicitly asks to remove or keep that brief [ALB] song-start flash.
;  46. Add Page 3 Guitar Nut Color Preset Selector (v309):
;      - WHAT: Adds RAM_NUT_PRESET ($FF019A: 0=GREY, 1=GOLD, 2=BRASS, 3=BONE,
;        4=CYAN, 5=MAGENTA, 6=EMERALD) and Setting ID 30 on Page 3.
;      - HOW: Looks up 12-bit CRAM 0BGR color from NutColorPresets, stores into
;        RAM_NUT_COLOR ($FF0142), and calls ApplyPalette ($C010) immediately.
;  45. Add Page 2 MIDI Channel Filter: ALL (OMNI) / CH 01..16 (v308):
;      - WHAT: Adds RAM_MIDI_CHAN ($FF0198: 0=ALL (OMNI), 1..16=CH 01..16) and Page 2 ID 29.
;      - HOW: Checks low nibble of RAM_MIDI_STATUS in .PmbData when RAM_MIDI_CHAN != 0,
;        clearing RAM_MIDI_D1 and exiting cleanly on non-matching channels.
;      - WHY: Keeps plug-and-play OMNI default while letting multi-synth rigs isolate
;        a dedicated MIDI channel.
;  44. Add Standard MIDI CC 121 (Reset All Controllers) Safeguard (v307):
;      - WHAT: Handles CC 121 in .PmbCCPanic by resetting RAM_LFO_SPEED=2 (NORM),
;        RAM_AUTO_VIB=0, RAM_STEREO_MODE=0, RAM_VOICE_DETUNE=0, RAM_BEND_OFFSET=0,
;        and RAM_MIDI_SUSTAIN=0 (flushing unheld sustained voices).
;      - WHY: Prevents DAW / sequencer Reset All Controllers bursts from leaving
;        vibrato, pitch bend, or sustain latched.
;  43. Add CC 11 (Expression) & CC 76 (GM2 Vibrato Rate) to LFO Rate Handler (v306):
;      - WHAT: Routes CC 11 (Expression) and CC 76 (GM2 Vibrato Rate) alongside CC 3
;        (JX-03 LFO Rate) into .PmbDoLfoRate (RAM_LFO_SPEED 0..4 + live $22/$B4..$B6).
;      - WHY: Enables LFO rate sweeps from expression pedals and vkeybd Expression.
;  42. Center-Detented MIDI CC 10 Pan Mapping Around 64 (v305):
;      - WHAT: Maps CC 10 center (52..76, including 64) to Mode 0 (NORMAL),
;        26..51 -> OB-XA WIDE, 0..25 -> PING-PONG, 77..102 -> PIANO 5-V, 103..127 -> PIANO 88.
;      - WHY: Standard MIDI CC 10 Pan centers at 64 rather than 0.
;  41. Preserve MIDI Pitch Bend Against Joypad Whammy Spring-Back (v304):
;      - WHAT: Skips .ChkVibRel RAM_BEND_OFFSET decay while RAM_MIDI_LAST >= 0.
;      - WHY: Prevents 60 Hz Joypad spring-back from zeroing out MIDI Pitch Bend ($E0).
;  40. Real-Time MIDI Pitch Bend (5-Voice), Live LFO/Mod ($B4..$B6) & Delay Trigger (v303):
;      - WHAT: Updates YM2612 $B4..$B6 live on CC 1/CC 3 (RefreshMidiAutoVib), extends
;        Pitch Bend ($E0) across all 5 MIDI voices (Ch0..Ch4), and fires TriggerDelayPedal
;        in .MPoly5Voice and on CC 91 changes.
;      - WHY: INST 00 has $B4=$C0 (PMS=0) and .MPoly5Voice skipped TriggerDelayPedal,
;        preventing LFO/Mod/Delay from sounding on MIDI notes until next re-trigger.
;  39. CC 64 Sustain Latch & Roland JX-03 Front-Panel Knob CCs (v302):
;      - WHAT: Adds CC 64 Sustain Pedal (RAM_MIDI_SUSTAIN $FF0194, RAM_MIDI_HELD $FF0196),
;        JX-03 Knob CCs (CC 3 LFO Rate, CC 10 Stereo Pan, CC 91 Delay), and Page 2 SUSTAIN.
;      - HOW: Tracks physical key state in RAM_MIDI_HELD (bits 0..4), defers Note-Offs
;        while RAM_MIDI_SUSTAIN != 0, and flushes unheld voices when CC 64 < 64.
;      - WHY: Enables hands-free chord/drone sustain and live JX-03 knob control
;        with zero changes to Z80DriverBin, core FM/PSG/PCM audio, or pad play.
;  38. Pitch-Tracked Piano Stereo Panning: PIANO 5-V & PIANO 88(1-V) (v300):
;      - WHAT: Adds Mode 3 (PIANO 5-V) and Mode 4 (PIANO 88(1-V)) to STEREO PAN (Row 9).
;      - HOW: Pops semitone into d0 (keeping caller d4 intact) and exits immediately in Modes 0..2,
;        so NORMAL / OB-XA WIDE / PING-PONG execute with 100% v297 register/cycle parity.
;      - WHY: Adds 3-zone 5-voice stereo spread AND 88-key graduated L->R soundboard crossfading
;        (with automatic Ch1 Key-Off and multi-voice fallback) without touching existing audio.
;  37. Pure [PCM] Wavetable Slot Sync & Octave Lock in MIDI Poly Mode (v297):
;      - WHAT: Routes RAM_MODE == 2 ([PCM]) in .MPoly5Voice directly to SyncModeSlots,;        MidiNoteToPitch16, and TriggerPCMWave without triggering FM patches 00..07.
;      - HOW: Checks `cmpi.w #2,RAM_MODE` at the top of .MPoly5Voice.
;      - WHY: Previously .MPoly5Voice fired FM voices instead of pure PCM and left
;        RAM_PCM_WAV unsynced at 1 octave too low.
;  36. Preserve MIDI Note d1 Across SyncModeSlots in Harm & Dual Voice Triggers (v296):
;      - WHAT: Saves/restores d1 around `jsr SyncModeSlots` in TriggerMidiHarmVoice
;        and TriggerMidiDualVoice.
;      - HOW: Pushes d1 onto the stack before SyncModeSlots and restores it before
;        MidiNoteToPitch16 reads d1.
;      - WHY: SyncModeSlots overwrote d1 with RAM_LIVE_OCT (4), locking all MIDI keys
;        to C1 in HARM/DUAL/TRIPL/ARP modes; regular controller play is untouched.
;  35. MIDI Octave Lock, Harm Bass Balance & DUAL+/TRPL+ Bloom Timer (v295):
;      - WHAT: Locks MidiNoteToPitch16 to RAM_LIVE_OCT, sets Harm sub-bass to -192,
;        and ticks DUAL+/TRPL+ stagger timers ($FF00BC / RAM_DP_T2) for held MIDI keys.
;      - HOW: Updates MidiNoteToPitch16, TriggerMidiHarmVoice, and TickMidiArp.
;      - WHY: Eliminates low octave rumbles in HARM/DUAL/TRIPL/ARP modes and enables
;        staggered layer blooms in DUAL+ and TRPL+ over external MIDI.
;  34. Joypad-Idle MIDI Voice & Arp Timer Guard (v294):
;      - WHAT: Skips .DispatchArt when d4 == 0 and RAM_MIDI_LAST >= 0.
;      - HOW: Checks RAM_MIDI_LAST before .DispatchJoyArt in UpdateLiveScaleSynth.
;      - WHY: Stops idle Joypad release/timer code from choking MIDI voices or
;        zeroing RAM_ARP_TIMER in [P+ARP], while keeping regular controller mode 100% identical.
;  33. Spacious 40-Col Hybrid Settings Grid (Full v291 Text + 5 Paired Rows) (v293):
;      - WHAT: Restores full-width v291 labels/values on Rows 0..16 & 27, pairs
;        Rows 17..26 (17|18..25|26) in exact order, and clears title emblems.
;      - HOW: Updates DrawSettingsOverlay & string tables; 0..27 indices unchanged.
;      - WHY: Eliminates visual clutter while keeping all 28 items on screen.
;  32. All-14-Mode Live MIDI Router, 4-Mode MIDI KEYS & 2-Column Settings (v292):
;      - WHAT: Adds MIDI MODE (SYNTH 14 vs 5-VOICE POLY), MIDI KEYS (CHROMATIC,
;        SCALE SNAP, WHITE-DEGREE, CHROM-DEGREE), PORT 2 MODE, and 40-col Settings.
;      - HOW: Adds RAM_MIDI_LAST..RAM_MIDI_KEYS ($FF018A..$FF0190) and hooks
;        `jsr TickMidiArp ; ADDED FOR MIDI (v292)` in StepSoundEngines.
;      - WHY: Unlocks all 14 synth modes & 4 keyboard layouts on external MIDI.
;  31. Concert Pitch (440/432/444/415 Hz) RAM_ROT_FNUM Cache Sync Fix (v291):
;      - WHAT: Calls RebuildRotatedFNum when cycling concert Hz via Pad 2 Start
;        (.DoTuneChg) or Album Jukebox (.JCycleTune).
;      - HOW: Inserts `jsr RebuildRotatedFNum` after `andi.w #3,RAM_TUNING_IDX`.
;      - WHY: WriteVoicePitch, WritePSGSemi, and SetPCMStepGlobal read cached
;        RAM_ROT_FNUM ($FF0120); without rebuilding it, pitch stayed at 440 Hz.
;  30. Free-Running RAM_DRIFT_TICK ($FF0150) Fix for Sustained Analog Drift (v280):
;      - WHY: WaitVBlankAndPumpDAC executes clr.w RAM_VBL_CNT every frame, so RAM_VBL_CNT
;        was always 1 during UpdateLiveScaleSynth and (RAM_VBL_CNT & 7) never hit 0.
;      - HOW: Dedicated word RAM_DRIFT_TICK ($FF0150, keeping $FF0152 even) increments
;        every frame in .VibDone when RAM_VOICE_DETUNE >= 5, triggering sustained pitch
;        wander every 8 frames (~7.5 Hz) and advancing the RNG seed on every note.
;  29. Continuous Time-Varying Drift on Sustained Notes (v279):
;      - WHY: In v277-v278, ApplyVoiceDetune ran only at Key-On (WriteVoicePitch), so held
;        notes stayed locked to their initial attack offset instead of slowly wandering.
;      - HOW: At .VibDone in UpdateLiveScaleSynth, when RAM_VOICE_DETUNE >= 5 (SOFT/WARM/
;        WILD/LUSH+DRIFT) and RAM_ACTIVE_MASK != 0, every 8 VBlank frames ((RAM_VBL_CNT & 7)
;        == 0, ~7.5 Hz) active voices in RAM_SLIDE_CUR[0..4] refresh via WriteVoicePitch
;        using (RAM_VBL_CNT >> 3) in ApplyVoiceDetune for smooth, organic analog wander.
;  28. Scaled RNG Analog Drift Tiers (SOFT / WARM / WILD / LUSH+DRIFT) (v277):
;      - WHY: Single -2..+2 F-Num drift (v276) is ultra-subtle (~3 cents). Offering 3 scaled
;        RNG tiers (5=SOFT DRIFT -2..+2, 6=WARM DRIFT -4..+4, 7=WILD DRIFT -8..+8) plus
;        8=LUSH+DRIFT at the wrap-around end makes analog VCO drift immediately audible
;        across all patches and lets Left from 0=OFF wrap straight into 8=LUSH+DRIFT.
;      - HOW: Scales the signed AnalogDriftRngTbl sample via asl.w (x1, x2, x4) with tight
;        Ch0 Lead bounds (-1..+1 / -2..+2 / -3..+3) so melody stays anchored.
;  27. Per-Note RNG Analog VCO Drift in VOICE DETUNE ($FF014E) (v276):
;      - WHY: Static channel detunes (1..4) always beat at the exact same starting phase.
;        Vintage analog polysynths (Prophet-5, OB-Xa, CS-80) exhibit slight per-voice thermal
;        pitch drift on every note strike. Adding 5=ANALOG DRIFT and 6=LUSH+DRIFT avoids
;        redundant SUBTLE+DRIFT clutter while giving organic living pitch movement.
;      - HOW: ApplyVoiceDetune mixes RAM_VBL_CNT ($FF0084), current 11-bit F-Num (d3), and FM
;        channel (d5) via shift-XOR to produce a stateless -2..+2 F-Num jitter (-1..+1 on Ch0)
;        using 0 extra RAM bytes and 0 Z80 cycles.
;  26. Opt-In Inter-Voice Chorus Detune ($FF014E) at Settings Row 20 (v275):
;      - WHY: Even with AUTO VIBRATO, multi-voice chords/drones/poly notes share exact
;        digital pitch dividers. Adding small symmetrical F-Number offsets across Ch1..Ch4
;        creates warm analog-style chorus beating without extra FM channels or Z80 load.
;      - HOW: RAM_VOICE_DETUNE ($FF014E, word, leaving $FF0150 even) selects 0=OFF (default,
;        100% v274 parity), 1=SUBTLE, 2=LUSH, 3=WIDE, or 4=HONKY-TONK. ApplyVoiceDetune
;        hooks YMNoteOn0 (Ch0..2) and YMNoteOn1 (Ch3..4) before $A4/$A0 writes, keeping
;        Ch0 dead-in-tune (0) while spreading Ch1..Ch4 (+/-) and clamping 11-bit F-Num.
;  25. Poly-Aware Ensemble vs. Uniform Vibrato Tuning (v274):
;      - WHY: In Poly Mode, simultaneous notes allocate across FM channels Ch0..Ch4.
;        Giving Ch1..Ch3 nonzero FMS pitch vibrato blurred Ensemble (1..4) into Uniform
;        (5..8) when holding multi-note chords.
;      - HOW: AutoVibChordTbl ($00,$10,$20,$30,$31) and AutoVibBassTbl ($00,$00,$10,$20,$30)
;        use pure AMS amplitude shimmer (FMS=0) on Ch1..Ch4 for SUBTLE..DEEP so poly chords
;        stay locked in tune while Ch0 sings with full pitch vibrato, whereas UNI modes
;        (5..8) apply full FMS+AMS across every held voice.
;  24. 9-Mode Role-Varied & Uniform AUTO VIBRATO ($FF014C) (v273):
;      - Expands AUTO VIBRATO (0..8) with role-varied ensemble depths (1=SUBTLE,
;        2=LUSH, 3=DEEP, 4=EXTREME: Lead Ch0 full, Harmony/Chords Ch1-3 gentler,
;        Bass Ch4 pitch-solid) plus uniform modes (5=UNI SUBTLE..8=UNI EXTREME).
;  23. Opt-In Hands-Free AUTO VIBRATO ($FF014C) at Settings Row 19 (v272):
;      - WHY AUTO VIBRATO IS SEPARATE FROM LFO VIBRATO: LFO VIBRATO ($FF00EE) sets the
;        fast whammy bar (Mode button) vibrato rate, whereas AUTO VIBRATO ($FF014C) adds
;        continuous hands-free vibrato/shimmer (0=OFF/WHAMMY default, 1=SUBTLE, 2=LUSH,
;        3=DEEP) without altering whammy press behavior or using extra FM/PSG voices.
;      - Placed at Row 19 right before RESET ALL (20) & EXIT MENU (21) so Rows 0..18 stay
;        at their exact v271 indices. RAM_AUTO_VIB ($FF014C) is word-sized so $FF014E
;        remains even-aligned for future edits, and ApplyAutoVibB4 preserves $C0 stereo.
;      Z80DriverBin is a cycle-counted ~37.6 kHz phase-accumulator loop. NEVER alter its
;      instruction count. SetPCMStepGlobal derives Z80 phase steps directly from FNumTables,
;      so YM2612 FM, SN76489 PSG, and Z80 [PCM] all track Rameau 1726 in lockstep.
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
HAS_EXT_INST    equ 0           ; 1 if external FM bank compiled in, else 0
HAS_WOPN_BANK   equ 0           ; 1 if .wopn bank occupies slots 128..255
EXT_INST_MAX    equ 255           ; Highest valid FM patch index (255 or 511+TFI)
HAS_FM32_BANK   equ 0           ; THIRTYTWOBIT-FM: 1 = Slot 6 ($A130FD) FM banking, 0 = off ; [FM32-BANK-v400]
FM32_INST_MAX   equ 255           ; THIRTYTWOBIT-FM: 32-bit max FM patch index (up to 2,418,052) ; [FM32-BANK-v400]
FM32_PER_PAGE   equ 9709        ; THIRTYTWOBIT-FM: 54B patches per 512 KiB Slot 6 page     ; [FM32-BANK-v400]
FM32_FIRST_PAGE equ 7           ; THIRTYTWOBIT-FM: First SSF2 physical page for Slot 6 FM    ; [FM32-BANK-v400]
FM32_PAGE_CNT   equ 0           ; THIRTYTWOBIT-FM: Number of 512 KiB Slot 6 FM pages        ; [FM32-PCM-v402]
GM_TFI_BANKS    equ 0           ; Number of 128-patch GM .tfi packs compiled at 512+
PCM_WAV_MAX     equ 16           ; Highest valid PCM wavetable index (16 + ext)
HAS_SSF2        equ 0           ; 1 = $A130Fx SSF2 (>4MB), 0 = flat linear ; [A1_BANKSWITCH!-v391]
HAS_EXP_32BIT_SSF2 equ 0        ;EXPERIMENTAL 1 = >32MB 8-bit SSF2 (48..128MB), 0 = std <=32MB ; [EXP-SSF2-v399]
HAS_XTE_EXPERIMENTAL equ 0      ; XTE-EXPERIMENTAL (>128MB..32GB): 1 = 16-bit SSF2 word mapper, 0 = off ; [XTE-EXP-v401]
HAS_FEVERDREAM_2TB   equ 0      ; FEVERDREAM (>32GB..2TB): 1 = 32-bit SSF2 long mapper, 0 = off      ; [FEVERDREAM-v403]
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
RAM_PCM_WAV     equ $FF00C6     ; word: Saved [PCM] wavetable preset (0..7 -> PCMWaveBank)
RAM_PCM_OCT     equ $FF00C8     ; word: Saved [PCM] octave (1..7, default 4)
RAM_PCM_ACTIVE  equ $FF00CA     ; word: 1 while live PCM wavetable voice is sounding, 0=silent
RAM_PCM_POS     equ $FF00CC     ; long: 16.16 fixed-point phase accumulator (bits 23..16 = idx 0..255)
RAM_PCM_STEP    equ $FF00D0     ; long: 16.16 phase step per 15.7kHz scanline (locked to FNumTables)
RAM_DP_T2       equ $FF00D4     ; word: [TRPL+] Stage 3 ([PCM]) stagger bloom countdown in frames
RAM_PCM_DLY_MODE equ $FF00D6    ; word: [PCM] Delay mode (0=OFF/pure PCM, 1=Matched FM echo, 2=Legacy INST 0..7)
; WHY RAM_PCM_NOTE_PRIO DEFAULTS TO 0 (LAST-NOTE PRIORITY):
; When moving across keys legato-style (pressing a new key before lifting the previous finger),
; [GTR] & [PNO] advance to the new note. First-note priority would leave [PCM] stuck on the old note
; causing harmonic clashes. Mode 0 tracks the newest key and falls back to the held key on release.
RAM_PCM_NOTE_PRIO equ $FF00D8   ; word: [PCM] Note priority (0=Last-Note, 1=High-Note, 2=Low-Note, 3=First-Note)
RAM_PCM_LAST_BTN equ $FF00DA    ; word: Most recently pressed scale button (0..8, $FFFF=none) for Last-Note prio
; WHY RAM_PCM_TUNE_K ($FF00DC) IS A RUNTIME WORD VARIABLE:
; The Z80 DAC wavetable engine runs a software phase-accumulator loop whose sample rate
; depends on the console master clock (NTSC 3.579545 MHz vs. PAL 3.546894 MHz, 0.91% slower).
; Storing K in Work RAM ($FF00DC) lets EntryPoint auto-calibrate for NTSC (K=206) vs. PAL (K=208)
; via VDP status Bit 0, and lets future settings menus fine-tune [PCM] pitch without recompiling.
RAM_PCM_TUNE_K   equ $FF00DC    ; word: Z80 DAC concert-pitch multiplier (NTSC=206, PAL=208 -> (FNum*K)>>8)
; PAL (50Hz) HARDWARE DETECTION & 60HZ TEMPO LOCK VARIABLES:
; On a PAL Mega Drive (50 VBlanks/sec), music timers would run 16.7% slow (5/6 speed).
; Every 5th PAL frame (50/5 = 10 extra ticks/sec), MainLoop runs one extra music tick
; so 50 PAL VBlanks produce 60 exact music ticks/sec without altering audio pitch.
RAM_IS_PAL       equ $FF00DE    ; word: Hardware TV standard (0=NTSC 60Hz, 1=PAL 50Hz from VDP Bit 0)
RAM_PAL_TEMPO_FIX equ $FF00E0   ; word: 1=Auto 60Hz tempo lock on PAL (default), 0=Raw 50Hz speed
RAM_PAL_ACC      equ $FF00E2    ; word: PAL 0..4 frame accumulator (fires extra tick on 5th frame)
; HARMONY INTERVAL SELECTOR (USED BY [HARM], [T+HRM], [TARPH], [ARPH]):
RAM_HARM_INT     equ $FF00E4    ; word: Twin-lead harmony interval (0=3rd, 1=5th, 2=6th, 3=Oct, 4=2nd)
; STATIC ROOT-NOTE HIGHLIGHT TARGET (MATCHES PDF --root-shade-target):
; Controls whether static root 0 uses distinct CRAM color $0065 before any note is played:
;   0 = BOTH  (highlight root 0 on both Torus & Strip)
;   1 = STRIP (default: highlight root 0 on Strip only; Torus stays uniform until played live)
;   2 = OFF   (uniform scale coloring on both Torus & Strip; $0065 lights only on live notes)
RAM_ROOT_HILITE  equ $FF00E6    ; word: Root 0 highlight target (0=BOTH, 1=STRIP default, 2=OFF)
; PLANE B SETTINGS OVERLAY STATE (TOGGLED BY PAD 1 MODE + START):
RAM_MENU_OPEN    equ $FF00E8    ; word: 1 = Plane B Sonic-yellow settings overlay visible, 0 = closed
RAM_MENU_ROW     equ $FF00EA    ; word: Active settings row cursor (0..16: HARM..NUT BAR..RESET..EXIT)
; STEREO RING CHIME, YM2612 GLOBAL LFO VIBRATO SPEED & ARPEGGIATOR DIRECTION:
RAM_RING_CHIME   equ $FF00EC    ; word: Stereo FM Ring Chime on menu open (0=OFF, 1=SONIC, 2=TAILS)
RAM_LFO_SPEED    equ $FF00EE    ; word: YM2612 hardware LFO vibrato rate index (0..4, default 2=NORM)
RAM_ARP_DIR      equ $FF00F0    ; word: Arpeggiator pattern direction (0=UP, 1=DOWN, 2=UP-DOWN)
RAM_ARP_PING     equ $FF00F2    ; word: Internal pendulum direction flag for UP-DOWN arp (0=up, 1=down)
; OBERHEIM OB-XA VOICE-CARD STEREO PANNING MODE ($FF00F4 & $FF00F6):
;   0 = NORMAL     (standard centered YM2612 stereo $C0 across voices)
;   1 = OB-XA WIDE (voice-card spread: Ch1 Left $80, Ch2 Right $40, Ch3 Center $C0)
;   2 = PING-PONG  (alternates each note attack between Hard Left $80 and Hard Right $40)
;   3 = PIANO 5-V  (pitch-tracked L/C/R spread across 5 voices: <C3 L, C3..B4 C, >=C5 R)
;   4 = PIANO 88(1-V) (88-key graduated L->R via Ch0 L + Ch1 R; falls back to P5V in multi)
RAM_STEREO_MODE  equ $FF00F4    ; word: Voice stereo spread (0=NORM, 1=OB-XA, 2=PING-PONG, 3=P5V, 4=P88)
RAM_PAN_FLIP     equ $FF00F6    ; word: Alternating L/R flip flag for Mode 2 PING-PONG
; TEMPERAMENT SYSTEM ($FF00F8 — DECOUPLED FROM CONCERT PITCH 440/432/444/415 HZ):
;   0 = EQUAL 12-TET  (Standard 100-cent equal semitone steps across all 4 concert pitches)
;   1 = RAMEAU 1726   (French Baroque circular/unequal temperament from rameau-french.scl,
;                      or custom 12-note .scl loaded at build time via --scl-file)
RAM_TEMPERAMENT  equ $FF00F8    ; word: Active tuning temperament (0=EQUAL 12-TET, 1=RAMEAU 1726)
; TONIC-CENTER KEY-COLOR ROTATION ($FF00FA & $FF0120..$FF0139):
;   0 = FIXED C     (Historical Baroque key color: pure 5/4 thirds anchored on C/G/D)
;   1 = FOLLOW ROOT (Rotates active temperament so pure 5/4 third tracks RAM_KEY_ROOT 0..11)
;   RAM_ROT_FNUM ($FF0120, 13 words = 26B) caches the rotated FNum row while locking A4.
RAM_TEMP_ROT     equ $FF00FA    ; word: Temperament key anchor (0=FIXED C, 1=FOLLOW ROOT)
; MENU BUTTON-A ACTION SELECTOR ($FF00FC — CONFIGURABLE WITHOUT REWRITING ASM):
;   0 = SLOT CYCLE (Default: Pad 1 A cycles [GTR]->[PNO]->[PCM] live while menu is open)
;   1 = DISABLED   (Legacy v159 behavior: Pad 1 A is ignored while menu is open)
RAM_MENU_A_ACT   equ $FF00FC    ; word: Menu Button-A behavior (0=SLOT CYCLE, 1=DISABLED)
; VISUAL PRESENTATION MODE ($FF00FE — BOOK SPRITES VS. CLASSIC PLANE A BLOCKS):
;   0 = BOOK LARGE   (Default: 134x134px unclipped circular torus + 160x32px 16-cell strip)
;   1 = BOOK MEDIUM  (Exact v179 116x116px circular torus + 160x32px 16-cell strip)
;   2 = BOOK SMALL   (Compact 92x92px circular torus + 128x24px 16-cell strip)
;   3 = CLASSIC BLKS (Legacy v167 Plane A 2x2 torus & 1x3 bar strip with sprites hidden)
RAM_VIS_STYLE    equ $FF00FE    ; word: Visual mode (0=BOOK LARGE, 1=BOOK MEDIUM, 2=BOOK SMALL, 3=CLASSIC BLKS)
RAM_ROT_FNUM     equ $FF0120    ; 13 words (26B): Cached tonic-rotated FNum table (C..C')
; GUITAR NUT BAR ($FF0140 style: 0=NONE, 1=SIDES ONLY, 2=ACROSS ONLY, 3=SIDES+ACROSS; $FF0142 color=$0AAA grey):
; Automatically hidden in [PNO] (RAM_MODE=1), [ALB] (RAM_MODE=3), and CLASSIC BLKS (RAM_VIS_STYLE=3).
RAM_NUT_STYLE    equ $FF0140    ; word: Guitar nut bar style (0=NONE, 1=SIDES, 2=ACROSS, 3=SIDES+ACROSS)
RAM_NUT_COLOR    equ $FF0142    ; word: 12-bit CRAM 0BGR color for Guitar nut bar (default $0AAA grey)
RAM_P1_ABC_NOTES equ $FF0144    ; word: 0=CONTROL (v246), 1=3 NOTES (-3,-2,-1 below Pad 1 X)
RAM_EXT_INST_ON  equ $FF0146    ; word: 0=OFF (CC0 0..35), 1=ON (expose INST 128..255)
; WHY RAM_OP_WARP ($FF0148) IS SEPARATE FROM RAM_EXT_INST_ON ($FF0146):
; Keeping warp in its own RAM word reserves $FF0146 bits for future external bank types
; (.opm, .tfi, .dmp, .vgi) while allowing per-slot Op2<->Op3 swapping across all patches:
RAM_GTR_WARP     equ $FF0148    ; word: [GTR] warp (0=OFF, 1=MYST, 2=ALIEN, 3=DRIFT)
RAM_PNO_WARP     equ $FF014A    ; word: [PNO] warp (0=OFF, 1=MYST, 2=ALIEN, 3=DRIFT)
RAM_AUTO_VIB     equ $FF014C    ; word: Auto vibrato (0=OFF, 1..4=SUBTLE..EXTREME, 5..8=UNI)
RAM_VOICE_DETUNE equ $FF014E    ; word: Voice detune (0=OFF, 1..4=static, 5..7=DRIFT, 8=LUSH+DRIFT)
RAM_DRIFT_TICK   equ $FF0150    ; word: Free-running frame counter for analog VCO drift RNG
RAM_SCALE_ORDER  equ $FF0152    ; word: Scale cycle order (0=BURIED MID, 1=CORE 48, 2=BOOK END, 3=RANDOM 60)
RAM_RND_SEED     equ $FF0154    ; word: LCG seed for SCALE ORDER = 3 (RANDOM 60), stepped only on L/R
; --- STANDALONE MIDI-v290 WORK RAM ($FF0156..$FF0183) ---               ; [MIDI-v290]
RAM_PORT2_MODE   equ $FF0156    ; word: 0=AUTO, 1=PAD ONLY, 2=MIDI LOCKED  ; [MIDI-v290]
RAM_PORT2_MIDI   equ $FF0158    ; word: 0=Pad 2 active, 1=Port 2 MIDI on   ; [MIDI-v290]
RAM_MIDI_HANDSHK equ $FF015A    ; word: 3-frame alternating pulse count  ; [MIDI-v290]
RAM_MIDI_STATUS  equ $FF015C    ; word: Running MIDI status ($80..$EF)   ; [MIDI-v290]
RAM_MIDI_D1      equ $FF015E    ; word: MIDI Data Byte 1 ($FFFF=empty)   ; [MIDI-v290]
RAM_MIDI_HEAD    equ $FF0160    ; word: ALSA FIFO write index (0..15)    ; [MIDI-v290]
RAM_MIDI_TAIL    equ $FF0162    ; word: ALSA FIFO read index (0..15)     ; [MIDI-v290]
RAM_MIDI_FIFO    equ $FF0164    ; 16B ($FF0164..$FF0173): MIDI byte queue; [MIDI-v290]
RAM_MIDI_NOTES   equ $FF0174    ; 5 words ($74..$7D): MIDI note Ch0..4   ; [MIDI-v290]
RAM_MIDI_AGES    equ $FF017E    ; 5 words ($7E..$87): Voice age Ch0..4   ; [MIDI-v290]
RAM_MIDI_TICK    equ $FF0188    ; word: Monotonic note counter           ; [MIDI-v290]
RAM_MIDI_LAST    equ $FF018A    ; word: Most recent MIDI note ($FFFF=off); ADDED FOR MIDI (v292)
RAM_MIDI_STEP    equ $FF018C    ; word: Active MIDI arpeggiator step idx ; ADDED FOR MIDI (v292)
RAM_MIDI_MODE    equ $FF018E    ; word: 0=SYNTH (14), 1=5-VOICE POLY     ; ADDED FOR MIDI (v292)
RAM_MIDI_KEYS    equ $FF0190    ; word: 0=CHROM,1=SNAP,2=WHT-DEG,3=CHR   ; ADDED FOR MIDI (v292)
RAM_MENU_PAGE    equ $FF0192    ; word: Active settings page (0=Page 1, 1=Page 2, 2=Page 3)
RAM_MIDI_SUSTAIN equ $FF0194    ; word: CC 64 Sustain state (0=OFF, 1=HOLD active) ; [MIDI-v302]
RAM_MIDI_HELD    equ $FF0196    ; word: 5-bit mask of physically held MIDI slots   ; [MIDI-v302]
RAM_MIDI_CHAN    equ $FF0198    ; word: MIDI channel filter (0=OMNI, 1..16=CH 1..16) ; [MIDI-v308]
RAM_NUT_PRESET   equ $FF019A    ; word: Guitar nut color preset index (0..6)         ; [UI-v309]
RAM_MIDI_SUSTMR  equ $FF019C    ; 5 words ($9C..$A5): Per-slot sustain release timers; [MIDI-v312]
RAM_JOY_ACTIVE   equ $FF01A6    ; word: 1 while Joypad note buttons d4 != 0 are held ; [MIDI-v315]
RAM_LATCH_CAP    equ $FF01A8    ; word: 1=12s (720f) 1-CHORD LATCH cap, 0=infinite   ; [MIDI-v316]
RAM_SUS_HUD_VIS  equ $FF01AA    ; word: SUS HUD badge (0=OFF, 1=AUTO-MIDI, 2=ALWAYS) ; [UI-v320]
RAM_GM_PATCH_SRC equ $FF01AC    ; word: GM $C0 source (0=AUTO, 1=FORCE CC0, 2=LOCK) ; [GM-v322]
RAM_GM_DRUMS_CH10 equ $FF01AE   ; word: GM Ch10 drums (0=808/PSG, 1=TONAL, 2=ONLY)   ; [GM-v322]
RAM_GM_VELOCITY  equ $FF01B0    ; word: GM velocity TL (0=ON/DYN, 1=OFF/FIXED)       ; [GM-v322]
RAM_GM_CH_INST   equ $FF01B2    ; 16 words ($B2..$D1): Per-channel GM patch table    ; [GM-v322]
RAM_GM_CC_MIX    equ $FF01D2    ; word: GM CC7/CC10 mix (0=ON VOL+PAN, 1=OFF)       ; [GM-v324]
RAM_GM_CH_VOL    equ $FF01D4    ; 16 words ($D4..$F3): Per-channel CC 7 volume       ; [GM-v324]
RAM_GM_CH_PAN    equ $FF01F4    ; 16 words ($F4..$113): Per-channel CC 10 YM pan     ; [GM-v324]
RAM_ROOT_STEP    equ $FF0214    ; word: Root step (0=6/1, 1=1, 2=6, 3=5ths, 4=4ths) ; [UI-v325]
RAM_PORT1_MODE   equ $FF0216    ; word: Port 1 mode (0=AUTO TAP, 1=STD, 2=TEAM TAP) ; [TAP-v334]
RAM_JOY_LNK_OLD  equ $FF0218    ; word: Previous Joypad note mask for Link TX     ; [TAP-v334]
RAM_LINK_SRC     equ $FF021A    ; word: Link source (0=MIDI ONLY, 1=ALL, 2=PAD)     ; [TAP-v334]
RAM_MANDOLIN_XYZ equ $FF021C    ; word: Secret Page 2 [ ]/[*] Pad 2 XYZ mandolin    ; [EGG-v338]
RAM_MANDO_TMR    equ $FF021E    ; word: Mandolin X-Y-Z pulse countdown              ; [EGG-v338]
RAM_LINK_ROLE    equ $FF0220    ; word: Dual-Link role (0=OFF,1=MSTR,2=UNIS,3=SLAV) ; [LINK-v328]
RAM_LNK_TX_SIG   equ $FF0222    ; word: Link TX signature $4C4E ('LN')              ; [LINK-v327]
RAM_LNK_TX_HEAD  equ $FF0224    ; word: Link TX ring write index (0..63)            ; [LINK-v331]
RAM_LNK_TX_TAIL  equ $FF0226    ; word: Link TX ring read index (0..63)             ; [LINK-v331]
RAM_LNK_TX_FIFO  equ $FF0228    ; 64 bytes ($28..$67): Link TX packet ring buffer   ; [LINK-v331]
RAM_LNK_RX_SIG   equ $FF0268    ; word: Link RX signature $4B31 ('K1')              ; [LINK-v331]
RAM_LNK_RX_HEAD  equ $FF026A    ; word: Link RX ring write index (0..63)            ; [LINK-v331]
RAM_LNK_RX_TAIL  equ $FF026C    ; word: Link RX ring read index (0..63)             ; [LINK-v331]
RAM_LNK_RX_FIFO  equ $FF026E    ; 64 bytes ($6E..$AD): Link RX packet ring buffer   ; [LINK-v331]
RAM_LNK_SLV_NOTE equ $FF02AE    ; 6 words ($AE..$B9): Notes offloaded to Slave      ;same ; [LINK-v331]
RAM_EXP_LINK_ON  equ $FF02BA                            ;same ; Exp port link mode ; [EXP-v340]
RAM_A_UD_MODE    equ $FF02BC    ; word: A+Up/Down (0=+-10 PATCHES default, 1=OFF)    ; [UI-v346]
RAM_GM_BANK_SEL  equ $FF02BE    ; word: Active GM BANK (0=WOPN 128, 1..N=GM TFI pack) ; [GM-v370]
RAM_GM_BANK_LIVE equ $FF02C0    ; word: Live mid-song GM BANK remap (1=ON, 0=NEXT $C0)  ; [GM-v377]
RAM_MANDO_KILL   equ $FF02C2    ; word: Mandolin [HARM] prio (0=Alt/Lead, 1=Old v389 back); [EGG-v390]
RAM_PCM_LOADED_WAV equ $FF02C4  ; word: Cached WAV 017+ index in Z80 SRAM $A00B00 ($FFFF=none); [WAV-v396]
RAM_PCM_WAV_L      equ $FF02C6  ;EXPERIMENTAL long: 32-bit PCM wave index (0..127,487)        ; [EXP-SSF2-v399]
RAM_PCM_LOADED_L   equ $FF02CA  ;EXPERIMENTAL long: Cached 32-bit WAV 017+ index in $A00B00    ; [EXP-SSF2-v399]
RAM_FM32_GTR_L     equ $FF02CE  ; THIRTYTWOBIT-FM: long 32-bit [GTR] FM patch index          ; [FM32-BANK-v400]
RAM_FM32_PNO_L     equ $FF02D2  ; THIRTYTWOBIT-FM: long 32-bit [PNO] FM patch index          ; [FM32-BANK-v400]
RAM_FM32_BRW_L     equ $FF02D6  ; THIRTYTWOBIT-FM: long 32-bit active browser FM patch index ; [FM32-BANK-v400]
RAM_FM32_CUR_PAGE  equ $FF02DA  ; THIRTYTWOBIT-FM: word cached Slot 6 SSF2 page ($FFFF=none) ; [FM32-BANK-v400]
EXP_LINK_PORT    equ $400000    ; Hardware expansion/cartridge data latch ($400000) ; [EXP-v340]
EXP_LINK_STAT    equ $400002    ; Hardware expansion/cartridge status port ($400002); [EXP-v340]
EXP_YM_A0        equ $404000    ; Remote Slave YM2612 Bank 0 Addr (Option 2/3 Bus)  ; [EXP-v340]
EXP_YM_D0        equ $404001    ; Remote Slave YM2612 Bank 0 Data (Option 2/3 Bus)  ; [EXP-v340]
EXP_YM_A1        equ $404002    ; Remote Slave YM2612 Bank 1 Addr (Option 2/3 Bus)  ; [EXP-v340]
EXP_YM_D1        equ $404003    ; Remote Slave YM2612 Bank 1 Data (Option 2/3 Bus)  ; [EXP-v340]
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
    dc.b 'SEGA MEGA DRIVE '                 ; 16 bytes ($100-$10F: SEGA SSF vs linear) ; [A1_BANKSWITCH!-v391]
    dc.b '(C)CC0  2026.DEC'                 ; 16 bytes ($110-$11F)
    dc.b '12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM    ' ; 48 bytes ($120-$14F)
    dc.b '12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM    ' ; 48 bytes ($150-$17F)
    dc.b 'GM CC0-12TORUS-40'                ; 17 bytes ($180-$190)
    dc.w $0000                            ;  2 bytes ($191-$192)
    dc.b 'J               '                 ; 16 bytes ($193-$1A2)
    dc.l $00000000,$0003FFFF,$00FF0000,$00FFFFFF ; 16 bytes ($1A3-$1B2)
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
    move.l  #'SEGA',$A14000     ; Unlock Sega TMSS VDP/YM2612 hardware security
.SkipTMSS:                      ; TMSS unlocked or pre-TMSS Model 1 VA0
    ; === $A130F3-$A130FF SSF2 MAPPER INIT — ONLY ACTIVE WHEN ROM > 4 MB === ; [A1_BANKSWITCH!-v391]
    ; Slots 0..6 ($000000-$37FFFF = 3.5MB) stay pinned linearly for Code,     ; [A1_BANKSWITCH!-v391]
    ; Bank-1 Drums/WAV 00..16, FMPatchBank, and AlbumData (32-bit pointers!). ; [A1_BANKSWITCH!-v391]
    ; Slot 7 ($380000-$3FFFFF = 512KB) swaps ExtPCMWaveBank pages 7..63.     ; [A1_BANKSWITCH!-v391]
    ifne    HAS_SSF2            ; Assemble $A130Fx init only on >4MB SSF2 ROMs ; [A1_BANKSWITCH!-v391]
    ifne    HAS_XTE_EXPERIMENTAL; XTE-EXPERIMENTAL: 16-bit word page init ($A130F2..$A130FE) ; [XTE-EXP-v401]
    move.w  #$0001,$A130F2      ; XTE-EXPERIMENTAL: Slot 1 -> 16-bit Page 1                ; [XTE-EXP-v401]
    move.w  #$0002,$A130F4      ; XTE-EXPERIMENTAL: Slot 2 -> 16-bit Page 2                ; [XTE-EXP-v401]
    move.w  #$0003,$A130F6      ; XTE-EXPERIMENTAL: Slot 3 -> 16-bit Page 3                ; [XTE-EXP-v401]
    move.w  #$0004,$A130F8      ; XTE-EXPERIMENTAL: Slot 4 -> 16-bit Page 4                ; [XTE-EXP-v401]
    move.w  #$0005,$A130FA      ; XTE-EXPERIMENTAL: Slot 5 -> 16-bit Page 5                ; [XTE-EXP-v401]
    move.w  #$0006,$A130FC      ; XTE-EXPERIMENTAL: Slot 6 -> 16-bit Page 6                ; [XTE-EXP-v401]
    move.w  #$0007,$A130FE      ; XTE-EXPERIMENTAL: Slot 7 -> 16-bit Page 7                ; [XTE-EXP-v401]
    else                        ; Standard 8-bit SSF2 byte mapper init
    move.b  #$01,$A130F3        ; A1_BANKSWITCH! ($A130F3) Slot 1 -> Page 1     ; [A1_BANKSWITCH!-v391]
    move.b  #$02,$A130F5        ; A1_BANKSWITCH! ($A130F5) Slot 2 -> Page 2     ; [A1_BANKSWITCH!-v391]
    move.b  #$03,$A130F7        ; A1_BANKSWITCH! ($A130F7) Slot 3 -> Page 3     ; [A1_BANKSWITCH!-v391]
    move.b  #$04,$A130F9        ; A1_BANKSWITCH! ($A130F9) Slot 4 -> Page 4     ; [A1_BANKSWITCH!-v391]
    move.b  #$05,$A130FB        ; A1_BANKSWITCH! ($A130FB) Slot 5 -> Page 5     ; [A1_BANKSWITCH!-v391]
    move.b  #$06,$A130FD        ; A1_BANKSWITCH! ($A130FD) Slot 6 -> Page 6     ; [A1_BANKSWITCH!-v391]
    move.b  #$07,$A130FF        ; A1_BANKSWITCH! ($A130FF) Slot 7 -> Page 7     ; [A1_BANKSWITCH!-v391]
    endc                        ; XTE-EXPERIMENTAL: end boot mapper init                   ; [XTE-EXP-v401]
    endc                        ; End $A130F3-$A130FF SSF2 boot initialization ; [A1_BANKSWITCH!-v391]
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
    move.w  #4,RAM_PCM_OCT       ; Default [PCM] slot octave = 4 (exact unison with [GTR]/[PNO] OCT:4)
    move.w  #0,RAM_PCM_DLY_MODE  ; [PCM] Delay behavior: 0=OFF (pure PCM), 1=Matched FM echo, 2=Legacy raw INST 0..7
    move.w  #0,RAM_PCM_NOTE_PRIO ; [PCM] Note priority: 0=Last-Note (newest wins), 1=High, 2=Low, 3=First-Note
    move.w  #$FFFF,RAM_PCM_LAST_BTN
    ; Auto-calibrate Z80 [PCM] unison multiplier for NTSC (60Hz) vs. PAL (50Hz) hardware:
    ; VDP Status Register ($C00004) Bit 0 is 0 on NTSC (3.579545 MHz Z80) and 1 on PAL (3.546894 MHz).
    clr.w   RAM_IS_PAL            ; Default assume NTSC (60Hz)
    move.w  #1,RAM_PAL_TEMPO_FIX  ; Enable automatic 50Hz -> 60Hz tempo lock on PAL consoles
    clr.w   RAM_PAL_ACC           ; Reset 0..4 PAL frame-skip accumulator
    clr.w   RAM_HARM_INT          ; Default harmony interval = 0 (Diatonic 3rd, +2 scale degrees)
    move.w  #1,RAM_ROOT_HILITE    ; Default root highlight = 1 (STRIP only, matching PDF default)
    move.w  #3,RAM_NUT_STYLE      ; Default nut bar style = 3 (SIDES + ACROSS across Large/Med/Small)
    move.w  #$0AAA,RAM_NUT_COLOR  ; Default nut bar color = $0AAA (medium-light neutral grey in CRAM Pal 0 Col 8)
    clr.w   RAM_P1_ABC_NOTES    ; Default P1 A/B/C = 0 (CONTROL)
    clr.w   RAM_EXT_INST_ON     ; Default EXT INST = 0 (OFF, CC0 0..35 only)
    clr.w   RAM_GTR_WARP        ; Default GTR WARP = 0 (OFF / NORMAL)
    clr.w   RAM_PNO_WARP        ; Default PNO WARP = 0 (OFF / NORMAL)
    clr.w   RAM_AUTO_VIB        ; Default AUTO VIBRATO = 0 (OFF / WHAMMY)
    clr.w   RAM_VOICE_DETUNE    ; Default VOICE DETUNE = 0 (OFF)
    clr.w   RAM_SCALE_ORDER     ; Default SCALE ORDER = 0 (BURIED MID)
    move.w  #$5A3C,RAM_RND_SEED ; Non-zero LCG seed for SCALE ORDER = 3 (RANDOM 60)
    move.w  #$FFFF,RAM_MIDI_D1  ; Empty MIDI data byte 1 sentinel        ; [MIDI-v290]
    move.w  #$FFFF,RAM_MIDI_LAST; Empty MIDI last-note sentinel          ; ADDED FOR MIDI (v292)
    clr.w   RAM_MIDI_MODE       ; Default MIDI MODE = 0 (SYNTH 14)       ; ADDED FOR MIDI (v292)
    clr.w   RAM_MIDI_KEYS       ; Default MIDI KEYS = 0 (CHROMATIC)      ; ADDED FOR MIDI (v292)
    move.l  #$FFFFFFFF,RAM_MIDI_NOTES   ; Mark MIDI Ch0..1 free          ; [MIDI-v290]
    move.l  #$FFFFFFFF,RAM_MIDI_NOTES+4 ; Mark MIDI Ch2..3 free          ; [MIDI-v290]
    move.w  #$FFFF,RAM_MIDI_NOTES+8     ; Mark MIDI Ch4 free             ; [MIDI-v290]
    move.w  #1,RAM_LATCH_CAP      ; Default 1-CHORD LATCH auto-fade cap = 1 (12.0s / 720f)
    move.w  #1,RAM_SUS_HUD_VIS    ; Default SUS HUD visibility = 1 (AUTO-MIDI only)
    clr.w   RAM_GM_PATCH_SRC    ; Default GM PATCH SRC = 0 (AUTO WOPN/CC0)       ; [GM-v322]
    clr.w   RAM_GM_DRUMS_CH10   ; Default GM DRUMS CH10 = 0 (ON 808/PSG)         ; [GM-v322]
    clr.w   RAM_GM_VELOCITY     ; Default MIDI VELOCITY = 0 (ON DYNAMIC)         ; [GM-v322]
    clr.w   RAM_GM_CC_MIX       ; Default GM CC7/CC10 = 0 (ON VOL+PAN)           ; [GM-v324]
    clr.w   RAM_ROOT_STEP       ; Default ROOT STEP = 0 (DEFAULT 6/1)            ; [UI-v325]
    clr.w   RAM_PORT1_MODE      ; Default PORT 1 MODE = 0 (AUTO TAP)             ; [TAP-v334]
    clr.w   RAM_LINK_SRC        ; Default LINK SOURCE = 0 (MIDI ONLY)            ; [TAP-v334]
    clr.w   RAM_MANDOLIN_XYZ    ; Default secret [ ]/[*] toggle = 0 ([ ])          ; [EGG-v338]
    clr.w   RAM_LINK_ROLE       ; Default LINK ROLE = 0 (OFF SOLO)               ;same ; [LINK-v327]
    clr.w   RAM_EXP_LINK_ON                             ;same ; Default EXP PORT LINK = 0 ; [EXP-v340]
    clr.w   RAM_A_UD_MODE       ; Default A + UP/DN = 0 (+-10 PATCHES)           ; [UI-v346]
    clr.w   RAM_GM_BANK_SEL     ; Default GM BANK = 0 (WOPN 128 / Bank 0)        ; [GM-v370]
    move.w  #1,RAM_GM_BANK_LIVE ; Default mid-song GM BANK remap = 1 (ENABLED)   ; [GM-v377]
    clr.w   RAM_MANDO_KILL      ; Default 0 = mandolin alternates with backing note  ; [EGG-v390]
    move.w  #$FFFF,RAM_PCM_LOADED_WAV ; Invalidate Z80 $A00B00 wave cache at boot   ; [WAV-v396]
    ifne    HAS_FM32_BANK           ; THIRTYTWOBIT-FM: init 32-bit FM mirrors & Slot 6 cache ; [FM32-BANK-v400]
    clr.l   RAM_FM32_GTR_L          ; THIRTYTWOBIT-FM: start [GTR] 32-bit index at INST 00   ; [FM32-BANK-v400]
    move.l  #1,RAM_FM32_PNO_L       ; THIRTYTWOBIT-FM: start [PNO] 32-bit index at INST 01   ; [FM32-BANK-v400]
    clr.l   RAM_FM32_BRW_L          ; THIRTYTWOBIT-FM: start active 32-bit index at INST 00  ; [FM32-BANK-v400]
    move.w  #$FFFF,RAM_FM32_CUR_PAGE; THIRTYTWOBIT-FM: invalidate Slot 6 page cache at boot  ; [FM32-BANK-v400]
    endc                            ; THIRTYTWOBIT-FM: end boot 32-bit FM initialization       ; [FM32-BANK-v400]
    ifne    HAS_EXP_32BIT_SSF2      ;EXPERIMENTAL Init 32-bit PCM wave state for >32MB builds ; [EXP-SSF2-v399]
    clr.l   RAM_PCM_WAV_L           ;EXPERIMENTAL Start saved 32-bit PCM wave at WAV 00000    ; [EXP-SSF2-v399]
    move.l  #$FFFFFFFF,RAM_PCM_LOADED_L ;EXPERIMENTAL Invalidate 32-bit $A00B00 wave cache    ; [EXP-SSF2-v399]
    endc                            ;EXPERIMENTAL End >32MB boot wave state init              ; [EXP-SSF2-v399]
    jsr     InitDualLinkFIFOs   ; Initialize Link TX/RX signatures & ring indices; [LINK-v327]
    jsr     ResetGMChannelInsts ; Initialize 16-ch GM patch/vol/pan tables       ; [GM-v324]
    move.w  #2,RAM_LFO_SPEED      ; Default YM2612 LFO vibrato speed = 2 (NORM 5.56Hz, reg $22=$0B)
    move.w  #206,RAM_PCM_TUNE_K   ; NTSC (60Hz) Lingot-verified C4=262.0Hz unison multiplier (206/256)
    move.w  VDP_CTRL,d0           ; Read 16-bit VDP status word ($C00004)
    btst    #0,d0                 ; Test Bit 0: 0 = NTSC (60Hz), 1 = PAL (50Hz)
    beq.w   .NtscClockOK
    move.w  #1,RAM_IS_PAL         ; Flag PAL 50Hz hardware for MainLoop 5-into-6 tempo pacing
    move.w  #208,RAM_PCM_TUNE_K   ; PAL (50Hz) Z80 clock is 0.91% slower (206 * 1.0092 = 208)
.NtscClockOK:
    move.l  #$FFFFFFFF,RAM_SLIDE_CUR
    move.l  #$FFFFFFFF,RAM_SLIDE_CUR+4
    move.w  #$FFFF,RAM_SLIDE_CUR+8
    move.l  #$FFFFFFFF,RAM_POLY_BTNS
    move.w  #$FFFF,RAM_POLY_BTNS+4
    move.l  #$FFFFFFFF,RAM_POLY_PCS
    move.w  #$FFFF,RAM_POLY_PCS+4
    jsr     InitVDP
    jsr     InitZ80Driver       ; Load & start uninterrupted Z80 22kHz DAC mixer in $A00000
    jsr     InitYM2612
    jsr     SilencePSG
    jsr     LoadTiles
    jsr     RebuildRotatedFNum  ; Populate RAM_ROT_FNUM ($FF0120) cache at boot
    jsr     ApplyPalette
    jsr     DrawScreen          ; 32-bit jsr (crosses >32KB PCMWaveBank boundary)
    clr.w   RAM_VBL_CNT
    move.w  #$2000,sr

MainLoop:
    jsr     WaitVBlankAndPumpDAC
    jsr     ReadJoypad
    jsr     StepSoundEngines      ; Advance sequencer, slides, 808 drums, delay & live synth (1x)
    ; PAL (50Hz) 60Hz Tempo Lock: every 5th PAL frame, run StepSoundEngines once more (50 + 10 = 60 ticks/sec)
    tst.w   RAM_IS_PAL
    beq.w   .NoPalExtraTick
    tst.w   RAM_PAL_TEMPO_FIX
    beq.w   .NoPalExtraTick
    addq.w  #1,RAM_PAL_ACC
    cmpi.w  #5,RAM_PAL_ACC
    blt.w   .NoPalExtraTick
    clr.w   RAM_PAL_ACC
    clr.w   RAM_PAD_NEW           ; Clear button edge bits so extra tick advances timers only, never UI buttons
    clr.w   RAM_PAD1_6NEW
    clr.w   RAM_PAD2_NEW
    clr.w   RAM_PAD2_6NEW
    jsr     StepSoundEngines
.NoPalExtraTick:
    btst    #3,RAM_PAD1_6CUR+1
    beq.w   .ChkMenuActive
    btst    #7,RAM_PAD_CUR+1
    beq.w   .ChkMenuActive
    move.w  RAM_PAD_NEW,d0
    andi.w  #$0080,d0
    move.w  RAM_PAD1_6NEW,d1
    andi.w  #$0008,d1
    or.w    d1,d0
    beq.w   .ChkMenuActive
.DoMenuToggle:
    eori.w  #1,RAM_MENU_OPEN
    beq.w   .DoMenuClose
    jsr     PlayRingChimeIfOn
    jsr     DrawSettingsOverlay
    bra.w   MainLoop
.DoMenuClose:
    jsr     ApplyPalette
    jsr     ClearPlaneB
    jsr     DrawScreen              ; Reload ScaleColors ($C006..$C00A) on exit!    ; [INST-v363]
    bra.w   MainLoop
.ChkMenuActive:
    tst.w   RAM_MENU_OPEN
    beq.w   .MenuNotOpen
    jsr     HandleSettingsInput
    bra.w   MainLoop
.MenuNotOpen:
    cmpi.w  #3,RAM_MODE        ; RAM_MODE 3 = [ALB] Jukebox (0=GTR, 1=PNO, 2=PCM)
    beq.w   .DoJukeChk
    move.w  RAM_PAD_NEW,d2
    bra.w   .ScaleInputStart
.DoJukeChk:
    move.w  RAM_PAD_NEW,d2
    beq.w   MainLoop
    bra.w   .JukeboxInput
.ScaleInputStart:

    ; When P1 A/B/C = 3 NOTES (-3), skip Pad 1 A actions while keeping Pad 1 D-Pad active.
    tst.w   RAM_P1_ABC_NOTES
    bne.w   .NoACombo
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
    ; Save active slot instrument/wave & octave before stepping [GTR]->[PNO]->[PCM]->[ALB]
    move.w  RAM_INST_IDX,d0
    move.w  RAM_LIVE_OCT,d1
    tst.w   RAM_MODE
    bne.w   .ChkSavePno
    move.w  d0,RAM_GTR_INST
    move.w  d1,RAM_GTR_OCT
    bra.w   .DoModeInc
.ChkSavePno:
    cmpi.w  #1,RAM_MODE
    bne.w   .SavePcmSlot
    move.w  d0,RAM_PNO_INST
    move.w  d1,RAM_PNO_OCT
    bra.w   .DoModeInc
.SavePcmSlot:
    ifne    HAS_EXP_32BIT_SSF2      ;EXPERIMENTAL Sync 16-bit mirror on >32MB SSF2 builds       ; [EXP-SSF2-v399]
    move.w  RAM_PCM_WAV_L+2,RAM_PCM_WAV ;EXPERIMENTAL Keep low word in sync with 32-bit index ; [EXP-SSF2-v399]
    else                            ; Standard <=32MB 16-bit wave save
    move.w  d0,RAM_PCM_WAV
    endc                            ;EXPERIMENTAL End >32MB vs <=32MB .SavePcmSlot            ; [EXP-SSF2-v399]
    move.w  d1,RAM_PCM_OCT
.DoModeInc:
    jsr     ResetLiveVoicesOnSlotSwitch ; 32-bit jsr (crosses >32KB PCMWaveBank boundary)
    clr.w   RAM_DP_T2
    addq.w  #1,RAM_MODE
    cmpi.w  #3,RAM_MODE
    blt.w   .SyncInst
    moveq   #ALBUM_COUNT,d0
    bne.w   .EnterAlb
    clr.w   RAM_MODE             ; Wrap [PCM] -> [GTR] when --no-album is active
.SyncInst:
    tst.w   RAM_MODE
    bne.w   .ChkLoadPno
    move.w  RAM_GTR_INST,RAM_INST_IDX
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
    bra.w   .SRedraw
.ChkLoadPno:
    cmpi.w  #1,RAM_MODE
    bne.w   .LoadPcmSlot
    move.w  RAM_PNO_INST,RAM_INST_IDX
    move.w  RAM_PNO_OCT,RAM_LIVE_OCT
    bra.w   .SRedraw
.LoadPcmSlot:
    ifne    HAS_EXP_32BIT_SSF2      ;EXPERIMENTAL Restore 16-bit mirror from 32-bit wave idx  ; [EXP-SSF2-v399]
    move.w  RAM_PCM_WAV_L+2,RAM_PCM_WAV ;EXPERIMENTAL Sync low word of RAM_PCM_WAV_L          ; [EXP-SSF2-v399]
    endc                            ;EXPERIMENTAL End >32MB .LoadPcmSlot sync                 ; [EXP-SSF2-v399]
    move.w  RAM_PCM_WAV,RAM_INST_IDX
    move.w  RAM_PCM_OCT,RAM_LIVE_OCT
    bra.w   .SRedraw
.EnterAlb:
    jsr     LoadTrackMeta
    bra.w   .SRedraw
.ChkAHold:
    ; Hold Pad 1 A + Left/Right: cycles INST 00..31 in [GTR]/[PNO] or WAV 00..07 in [PCM]
    btst    #6,RAM_PAD_CUR+1
    beq.w   .NoACombo
    btst    #2,d2
    beq.w   .AChkR
    move.w  #1,RAM_A_USED
    subq.w  #1,RAM_INST_IDX
    cmpi.w  #2,RAM_MODE
    beq.w   .AChkLPcm
    cmpi.w  #511,RAM_INST_IDX   ; Crossed TFI 512 -> 511 WopnWarp/Alien gap?    ; [TFI-v348]
    bne.w   .AChkL127           ; No -> check 128 -> 127 gap                     ; [TFI-v348]
    move.w  #255,RAM_INST_IDX   ; Default jump 512 -> WOPN patch 255             ; [TFI-v348]
    moveq   #HAS_WOPN_BANK,d0   ; Is .wopn bank compiled in?                    ; [TFI-v348]
    bne.w   .SRedraw            ; Yes -> land on WOPN 255                        ; [TFI-v348]
    move.w  #39,RAM_INST_IDX    ; No .wopn -> jump 512 straight to CC0 39        ; [TFI-v348]
    bra.w   .SRedraw                                    ;same ; Redraw HUD
.AChkL127:                      ; Check 128 -> 127 reserved CC0 gap              ; [TFI-v348]
    cmpi.w  #127,RAM_INST_IDX                           ;same ; Stepping down from 128?
    bne.w   .AChkLNeg                                   ;same ; No -> check < 0
    move.w  #39,RAM_INST_IDX                            ;same ; Jump 128 -> CC0 39
    bra.w   .SRedraw                                    ;same ; Redraw HUD
.AChkLNeg:                                              ;same ; Check wrap below 0
    ; WHY: tst.w/bpl.w treats $8000..$FFFF (32,768..65,535) as negative! ; [FM32-FIX-v405]
    cmpi.w  #$FFFF,RAM_INST_IDX ; Unsigned underflow check (0 - 1 == $FFFF)  ; [FM32-FIX-v405]
    bne.w   .SRedraw            ; Valid 0..65,534 -> redraw HUD              ; [FM32-FIX-v405]
    move.w  #39,RAM_INST_IDX                            ;same ; Default wrap 0 -> 39
    tst.w   RAM_EXT_INST_ON                             ;same ; Is EXT INST ON?
    beq.w   .SRedraw                                    ;same ; Off -> stay at 39
    move.w  #EXT_INST_MAX,RAM_INST_IDX ; Wrap 0 -> highest valid patch (255/TFI) ; [TFI-v348]
    bra.w   .SRedraw                                    ;same ; Redraw HUD
.AChkLPcm:                      ; Pad 1 A + Left in [PCM]: wrap 0..PCM_WAV_MAX ; [WAV-v384]
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL 32-bit A+Left decrement for >32MB SSF2        ; [EXP-SSF2-v399]
    moveq   #-1,d3              ;EXPERIMENTAL Direction = -1 wave                           ; [EXP-SSF2-v399]
    moveq   #1,d6               ;EXPERIMENTAL Step count = 1 wave                           ; [EXP-SSF2-v399]
    jsr     ExpStepPcmWave32    ;EXPERIMENTAL Step RAM_PCM_WAV_L across 0..127,487          ; [EXP-SSF2-v399]
    bra.w   .SRedraw            ;EXPERIMENTAL Redraw HUD                                    ; [EXP-SSF2-v399]
    else                        ; Standard <=32MB 16-bit A+Left
    tst.w   RAM_INST_IDX        ; Still >= 0?                                 ; [WAV-v384]
    bpl.w   .SRedraw            ; Valid -> redraw HUD                         ; [WAV-v384]
    jsr     GetActivePcmMax     ; d0 = 16 (EXT OFF) or PCM_WAV_MAX (EXT ON)   ; [WAV-v389]
    move.w  d0,RAM_INST_IDX     ; Wrap 0 -> top enabled PCM wavetable         ; [WAV-v389]
    bra.w   .SRedraw            ; Redraw HUD                                  ; [WAV-v384]
    endc                        ;EXPERIMENTAL End >32MB vs <=32MB .AChkLPcm                 ; [EXP-SSF2-v399]
.AChkR:                                                 ;same ; Check D-Pad Right
    btst    #3,d2                                       ;same ; Test Right bit
    beq.w   .AChkU              ; Not Right -> check A + Up / A + Down          ; [UI-v346]
    move.w  #1,RAM_A_USED
    addq.w  #1,RAM_INST_IDX
    cmpi.w  #2,RAM_MODE
    beq.w   .AChkRPcm
    cmpi.w  #40,RAM_INST_IDX                            ;same ; Stepping past CC0 39?
    bne.w   .AChkR256                                   ;same ; No -> check 256
    tst.w   RAM_EXT_INST_ON                             ;same ; Is EXT INST ON?
    beq.w   .AChkR0                                     ;same ; Off -> wrap to 0
    move.w  #128,RAM_INST_IDX                           ;same ; Jump 39 -> WOPN 128
    moveq   #HAS_WOPN_BANK,d0   ; Is .wopn bank compiled in?                    ; [TFI-v348]
    bne.w   .SRedraw            ; Yes -> land on WOPN 128                        ; [TFI-v348]
    move.w  #512,RAM_INST_IDX   ; No .wopn -> jump 39 straight to TFI 512        ; [TFI-v348]
    bra.w   .SRedraw                                    ;same ; Redraw HUD
.AChkR256:                                              ;same ; Check 255 -> 256 boundary
    cmpi.w  #256,RAM_INST_IDX                           ;same ; Reached 256?
    bne.w   .AChkRMax           ; No -> check upper EXT_INST_MAX bound           ; [TFI-v348]
    move.w  #EXT_INST_MAX,d0    ; Load highest valid patch index into d0         ; [TFI-v350]
    cmpi.w  #512,d0             ; Are TFI/extra patches loaded at 512+?          ; [TFI-v350]
    blt.w   .AChkR0             ; No -> wrap 256 -> 0                            ; [TFI-v348]
    move.w  #512,RAM_INST_IDX   ; Yes -> jump 255 -> first TFI patch 512         ; [TFI-v348]
    bra.w   .SRedraw                                    ;same ; Redraw HUD
.AChkRMax:                      ; Check upper bound EXT_INST_MAX                  ; [TFI-v348]
    ; WHY: ble.w is signed and fails when EXT_INST_MAX >= 32,768 ($8000)!    ; [FM32-FIX-v405]
    cmpi.w  #EXT_INST_MAX,RAM_INST_IDX ; Unsigned upper bound check              ; [FM32-FIX-v405]
    bls.w   .SRedraw            ; Valid <= EXT_INST_MAX (unsigned) -> redraw    ; [FM32-FIX-v405]
.AChkR0:                                                ;same ; Wrap back to patch 0
    clr.w   RAM_INST_IDX                                ;same ; Reset to INST 00
    bra.w   .SRedraw                                    ;same ; Redraw HUD
.AChkRPcm:                      ; Pad 1 A + Right in [PCM]: wrap 0..active max; [WAV-v389]
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL 32-bit A+Right increment for >32MB SSF2       ; [EXP-SSF2-v399]
    moveq   #1,d3               ;EXPERIMENTAL Direction = +1 wave                           ; [EXP-SSF2-v399]
    moveq   #1,d6               ;EXPERIMENTAL Step count = 1 wave                           ; [EXP-SSF2-v399]
    jsr     ExpStepPcmWave32    ;EXPERIMENTAL Step RAM_PCM_WAV_L across 0..127,487          ; [EXP-SSF2-v399]
    bra.w   .SRedraw            ;EXPERIMENTAL Redraw HUD                                    ; [EXP-SSF2-v399]
    else                        ; Standard <=32MB 16-bit A+Right
    jsr     GetActivePcmMax     ; d0 = 16 (EXT OFF) or PCM_WAV_MAX (EXT ON)   ; [WAV-v389]
    cmp.w   RAM_INST_IDX,d0     ; Within 0..active max?                       ; [WAV-v389]
    bge.w   .SRedraw            ; Valid -> redraw HUD                         ; [WAV-v389]
    clr.w   RAM_INST_IDX        ; Wrap past top back to WAV 00                ; [WAV-v384]
    bra.w   .SRedraw            ; Redraw HUD                                  ; [WAV-v384]
    endc                        ;EXPERIMENTAL End >32MB vs <=32MB .AChkRPcm                 ; [EXP-SSF2-v399]
.AChkU:                         ; Hold Pad 1 A + Up: -10 patches (-4 in [PCM])  ; [UI-v346]
    tst.w   RAM_A_UD_MODE       ; Hidden $FF02BC flag (0=+-10 PATCHES, 1=OFF)     ; [UI-v346]
    bne.w   .AChkB              ; 1 = OFF -> skip A + Up/Down                   ; [UI-v346]
    btst    #0,d2               ; Check D-Pad Up edge while A is held            ; [UI-v346]
    beq.w   .AChkD              ; Not Up -> check D-Pad Down                      ; [UI-v346]
    move.w  #1,RAM_A_USED       ; Suppress Mode switch on A release               ; [UI-v346]
    cmpi.w  #2,RAM_MODE         ; Is active slot [PCM]?                           ; [WAV-v384]
    beq.w   .AChkDPcm           ; [PCM] -> jump +10 waves when ext loaded     ; [WAV-v384]
    tst.w   RAM_INST_IDX        ; Already sitting on INST 00?                     ; [UI-v352]
    bne.w   .AChkUStart         ; No (> 0) -> step -10 and stop at 00             ; [UI-v352]
    moveq   #8,d1               ; 1 wrap step + 9 more steps = 10 deep!           ; [UI-v353]
    move.w  #39,RAM_INST_IDX    ; Wrap 00 -> 39 (EXT OFF) on step 1               ; [UI-v353]
    tst.w   RAM_EXT_INST_ON     ; Is EXT INST enabled?                            ; [UI-v353]
    beq.w   .AChkULp            ; Off -> step 9 more down from 39 (-> 30)         ; [UI-v353]
    move.w  #EXT_INST_MAX,RAM_INST_IDX ; On -> wrap 00 -> EXT_INST_MAX on step 1  ; [UI-v353]
    bra.w   .AChkULp            ; Step 9 more down from top (10 deep total!)      ; [UI-v353]
.AChkUStart:                    ; Standard -10 loop starting above 00             ; [UI-v352]
    moveq   #9,d1               ; Uniform 10 steps across all banks (0..EXT_MAX) ; [UI-v349]
.AChkULp:                                               ;same ; Step backward loop
    subq.w  #1,RAM_INST_IDX                             ;same ; Decrement patch index
    cmpi.w  #511,RAM_INST_IDX   ; Crossed TFI 512 -> 511 gap?                    ; [TFI-v348]
    bne.w   .AChkUL127          ; No -> check 128 -> 127 gap                     ; [TFI-v348]
    move.w  #255,RAM_INST_IDX   ; Jump 512 -> WOPN 255                           ; [TFI-v348]
    moveq   #HAS_WOPN_BANK,d0   ; Is .wopn bank compiled in?                    ; [TFI-v348]
    bne.w   .AChkUNx            ; Yes -> stay at WOPN 255                        ; [TFI-v348]
    move.w  #39,RAM_INST_IDX    ; No .wopn -> jump 512 straight to CC0 39        ; [TFI-v348]
    bra.w   .AChkUNx            ; Next step                                       ; [TFI-v348]
.AChkUL127:                     ; Check 128 -> 127 gap                           ; [TFI-v348]
    cmpi.w  #127,RAM_INST_IDX                           ;same ; Crossed 128 -> 127?
    bne.w   .AChkUNeg                                   ;same ; No -> check < 0
    move.w  #39,RAM_INST_IDX                            ;same ; Jump 128 -> CC0 39
    bra.w   .AChkUNx                                    ;same ; Next step
.AChkUNeg:                                              ;same ; Check lower bound 0
    ; WHY: tst.w/bpl.w treats $8000..$FFFF (32,768..65,535) as negative! ; [FM32-FIX-v405]
    cmpi.w  #$FFFF,RAM_INST_IDX ; Unsigned underflow check (0 - 1 == $FFFF)  ; [FM32-FIX-v405]
    bne.w   .AChkUNx            ; Valid 0..65,534 -> continue -10 loop     ; [FM32-FIX-v405]
    clr.w   RAM_INST_IDX        ; Clamp A+Up at INST 00 (no wrap across 0)       ; [UI-v351]
    bra.w   .SRedraw            ; Stop cleanly at INST 00 and redraw HUD         ; [UI-v351]
.AChkUNx:                                               ;same ; Loop counter for -10
    dbf     d1,.AChkULp         ; Repeat 10 times total                           ; [UI-v346]
    bra.w   .SRedraw            ; Redraw HUD with new patch name                  ; [UI-v346]
.AChkUPcm:                      ; [PCM] A+Up: -10 waves when ext loaded, else ^4  ; [WAV-v384]
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL 32-bit A+Up (-10 waves) for >32MB SSF2        ; [EXP-SSF2-v399]
    moveq   #-1,d3              ;EXPERIMENTAL Direction = -1 wave                           ; [EXP-SSF2-v399]
    moveq   #10,d6              ;EXPERIMENTAL Step count = 10 waves                         ; [EXP-SSF2-v399]
    jsr     ExpStepPcmWave32    ;EXPERIMENTAL Step RAM_PCM_WAV_L by -10                     ; [EXP-SSF2-v399]
    bra.w   .SRedraw            ;EXPERIMENTAL Redraw HUD                                    ; [EXP-SSF2-v399]
    endc                        ;EXPERIMENTAL End >32MB .AChkUPcm                           ; [EXP-SSF2-v399]
    jsr     GetActivePcmMax     ; d0 = 16 (EXT OFF) or PCM_WAV_MAX (EXT ON)   ; [WAV-v389]
    cmpi.w  #17,d0              ; Are external WAV 17+ enabled?               ; [WAV-v389]
    bge.w   .AChkUPcm10         ; Yes -> jump -10 waves like FM               ; [WAV-v384]
    eori.w  #4,RAM_INST_IDX     ; Built-in 0..7 only -> toggle 0..3 <-> 4..7  ; [WAV-v384]
    bra.w   .SRedraw            ; Redraw HUD                                  ; [WAV-v384]
.AChkUPcm10:                    ; Jump -10 waves with home-base stop at WAV 00; [WAV-v384]
    tst.w   RAM_INST_IDX        ; Already at WAV 00?                          ; [WAV-v384]
    bne.w   .AChkUP10S          ; No -> step -10 and stop at 00               ; [WAV-v384]
    move.w  d0,RAM_INST_IDX     ; Double-tap at 00 -> wrap to active max     ; [WAV-v389]
    moveq   #8,d1               ; Complete remaining 9 steps of -10           ; [WAV-v384]
    bra.w   .AChkUP10L          ; Enter -10 loop                              ; [WAV-v384]
.AChkUP10S:                     ; Standard -10 loop                           ; [WAV-v384]
    moveq   #9,d1               ; 10 steps total                              ; [WAV-v384]
.AChkUP10L:                     ; Decrement loop                              ; [WAV-v384]
    subq.w  #1,RAM_INST_IDX     ; Step backward -1 wave                       ; [WAV-v384]
    bpl.w   .AChkUP10N          ; Still >= 0 -> continue                      ; [WAV-v384]
    clr.w   RAM_INST_IDX        ; Stop cleanly at WAV 00                      ; [WAV-v384]
    bra.w   .SRedraw            ; Redraw HUD                                  ; [WAV-v384]
.AChkUP10N:                     ; Loop next                                   ; [WAV-v384]
    dbf     d1,.AChkUP10L       ; Repeat 10 times                             ; [WAV-v384]
    bra.w   .SRedraw            ; Redraw HUD                                  ; [WAV-v384]
.AChkD:                         ; Hold Pad 1 A + Down: +10 patches (+4 in [PCM]) ; [UI-v346]
    btst    #1,d2               ; Check D-Pad Down edge while A is held          ; [UI-v346]
    beq.w   .AChkB              ; Not Down -> check Button B                      ; [UI-v346]
    move.w  #1,RAM_A_USED       ; Suppress Mode switch on A release               ; [UI-v346]
    cmpi.w  #2,RAM_MODE         ; Is active slot [PCM]?                           ; [UI-v346]
    beq.w   .AChkUPcm           ; [PCM] -> flip WAV 00..03 <-> 04..07             ; [UI-v346]
    move.w  #39,d0              ; Top valid patch when EXT INST is OFF            ; [UI-v352]
    tst.w   RAM_EXT_INST_ON     ; Is EXT INST enabled?                            ; [UI-v352]
    beq.w   .AChkDChkTop        ; Off -> compare against 39                       ; [UI-v352]
    move.w  #EXT_INST_MAX,d0    ; On -> compare against EXT_INST_MAX              ; [UI-v352]
.AChkDChkTop:                   ; Check if already at top of library              ; [UI-v352]
    cmp.w   RAM_INST_IDX,d0     ; Already at top valid patch?                     ; [UI-v352]
    bne.w   .AChkDStart         ; No -> step +10 and stop at 00                   ; [UI-v352]
    moveq   #8,d1               ; 1 wrap step + 9 more steps = 10 deep!           ; [UI-v353]
    clr.w   RAM_INST_IDX        ; Wrap top -> 00 on step 1                        ; [UI-v353]
    bra.w   .AChkDLp            ; Step 9 more up from 00 (-> 09, 10 deep total!)  ; [UI-v353]
.AChkDStart:                    ; Standard +10 loop below top                     ; [UI-v352]
    moveq   #9,d1               ; Uniform 10 steps across all banks (0..EXT_MAX) ; [UI-v349]
.AChkDLp:                                               ;same ; Step forward loop
    addq.w  #1,RAM_INST_IDX                             ;same ; Increment patch index
    cmpi.w  #40,RAM_INST_IDX                            ;same ; Crossed CC0 39 -> 40?
    bne.w   .AChkD256                                   ;same ; No -> check 256
    tst.w   RAM_EXT_INST_ON                             ;same ; Is EXT INST enabled?
    beq.w   .AChkD0                                     ;same ; Off -> wrap to 0
    move.w  #128,RAM_INST_IDX                           ;same ; Jump 39 -> WOPN 128
    moveq   #HAS_WOPN_BANK,d0   ; Is .wopn bank compiled in?                    ; [TFI-v348]
    bne.w   .AChkDNx            ; Yes -> land on WOPN 128                        ; [TFI-v348]
    move.w  #512,RAM_INST_IDX   ; No .wopn -> jump 39 straight to TFI 512        ; [TFI-v348]
    bra.w   .AChkDNx            ; Next step                                       ; [TFI-v348]
.AChkD256:                                              ;same ; Check 255 -> 256 boundary
    cmpi.w  #256,RAM_INST_IDX                           ;same ; Reached 256?
    bne.w   .AChkDMax           ; No -> check EXT_INST_MAX                       ; [TFI-v348]
    move.w  #EXT_INST_MAX,d0    ; Load highest valid patch index into d0         ; [TFI-v350]
    cmpi.w  #512,d0             ; Are TFI/extra patches loaded at 512+?          ; [TFI-v350]
    blt.w   .AChkD0             ; No -> wrap 256 -> 0                            ; [TFI-v348]
    move.w  #512,RAM_INST_IDX   ; Yes -> jump 255 -> first TFI patch 512         ; [TFI-v348]
    bra.w   .AChkDNx            ; Next step                                       ; [TFI-v348]
.AChkDMax:                      ; Check upper bound EXT_INST_MAX                  ; [TFI-v348]
    ; WHY: ble.w is signed and fails when EXT_INST_MAX >= 32,768 ($8000)!    ; [FM32-FIX-v405]
    cmpi.w  #EXT_INST_MAX,RAM_INST_IDX ; Unsigned upper bound check              ; [FM32-FIX-v405]
    bls.w   .AChkDNx            ; Valid <= EXT_INST_MAX (unsigned)              ; [FM32-FIX-v405]
.AChkD0:                                                ;same ; Stop at patch 0
    clr.w   RAM_INST_IDX        ; Clamp A+Down at INST 00 (no overshoot past 0)  ; [UI-v351]
    bra.w   .SRedraw            ; Stop cleanly at INST 00 and redraw HUD         ; [UI-v351]
.AChkDNx:                                               ;same ; Loop counter for +10
    dbf     d1,.AChkDLp         ; Repeat 10 times total                           ; [UI-v346]
    bra.w   .SRedraw            ; Redraw HUD with new patch name                  ; [UI-v346]
.AChkDPcm:                      ; [PCM] A+Down: +10 waves when ext loaded     ; [WAV-v384]
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL 32-bit A+Down (+10 waves) for >32MB SSF2      ; [EXP-SSF2-v399]
    moveq   #1,d3               ;EXPERIMENTAL Direction = +1 wave                           ; [EXP-SSF2-v399]
    moveq   #10,d6              ;EXPERIMENTAL Step count = 10 waves                         ; [EXP-SSF2-v399]
    jsr     ExpStepPcmWave32    ;EXPERIMENTAL Step RAM_PCM_WAV_L by +10                     ; [EXP-SSF2-v399]
    bra.w   .SRedraw            ;EXPERIMENTAL Redraw HUD                                    ; [EXP-SSF2-v399]
    endc                        ;EXPERIMENTAL End >32MB .AChkDPcm                           ; [EXP-SSF2-v399]
    jsr     GetActivePcmMax     ; d0 = 16 (EXT OFF) or PCM_WAV_MAX (EXT ON)   ; [WAV-v389]
    cmpi.w  #17,d0              ; Are external WAV 17+ enabled?               ; [WAV-v389]
    bge.w   .AChkDPcm10         ; Yes -> jump +10 waves like FM               ; [WAV-v384]
    eori.w  #4,RAM_INST_IDX     ; Built-in 0..7 only -> toggle 0..3 <-> 4..7  ; [WAV-v384]
    bra.w   .SRedraw            ; Redraw HUD                                  ; [WAV-v384]
.AChkDPcm10:                    ; Jump +10 waves with home-base stop at WAV 00; [WAV-v384]
    cmp.w   RAM_INST_IDX,d0     ; Already at top wave?                        ; [WAV-v384]
    bne.w   .AChkDP10S          ; No -> step +10 and stop at 00               ; [WAV-v384]
    clr.w   RAM_INST_IDX        ; Double-tap at top -> wrap to WAV 00         ; [WAV-v384]
    moveq   #8,d1               ; Complete remaining 9 steps of +10           ; [WAV-v384]
    bra.w   .AChkDP10L          ; Enter +10 loop                              ; [WAV-v384]
.AChkDP10S:                     ; Standard +10 loop                           ; [WAV-v384]
    moveq   #9,d1               ; 10 steps total                              ; [WAV-v384]
.AChkDP10L:                     ; Increment loop                              ; [WAV-v384]
    addq.w  #1,RAM_INST_IDX     ; Step forward +1 wave                        ; [WAV-v384]
    cmp.w   RAM_INST_IDX,d0     ; Within 0..active max?                       ; [WAV-v389]
    bge.w   .AChkDP10N          ; Valid -> continue                           ; [WAV-v389]
    clr.w   RAM_INST_IDX        ; Stop cleanly at WAV 00                      ; [WAV-v384]
    bra.w   .SRedraw            ; Redraw HUD                                  ; [WAV-v384]
.AChkDP10N:                     ; Loop next                                   ; [WAV-v384]
    dbf     d1,.AChkDP10L       ; Repeat 10 times                             ; [WAV-v384]
    bra.w   .SRedraw            ; Redraw HUD                                  ; [WAV-v384]
.AChkB:                                                 ;same ; Check Button B
    btst    #4,d2                                       ;same ; Test Button B bit
    bne.w   .DoABKey
    btst    #6,d2
    beq.w   MainLoop
    btst    #4,RAM_PAD_CUR+1
    beq.w   MainLoop
.DoABKey:
    move.w  #1,RAM_A_USED
    jsr     AdvanceRootKey12
    bra.w   .SRedraw
.NoACombo:
    tst.w   RAM_PB_IDX
    bpl.w   .PlaybookInput
    btst    #2,d2
    beq.w   .SNoLeft
    moveq   #-1,d3
    jsr     StepScaleByOrder
    bra.w   .SRedraw
.SNoLeft:
    btst    #3,d2
    beq.w   .SNoRight
    moveq   #1,d3
    jsr     StepScaleByOrder
    bra.w   .SRedraw
.SNoRight:
    tst.w   RAM_VIB_HELD
    bne.w   .SNoDown
    btst    #0,d2
    beq.w   .SNoUp
    moveq   #-1,d3
    jsr     JumpScaleUpDown7
    bra.w   .SRedraw
.SNoUp:
    btst    #1,d2
    beq.w   .SNoDown
    moveq   #1,d3
    jsr     JumpScaleUpDown7
    bra.w   .SRedraw
.PlaybookInput:
    move.w  RAM_PB_IDX,d0
    mulu.w  #168,d0
    lea     PlaybookTable,a0
    adda.l  d0,a0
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
    btst    #0,d2               ; Up: Prev Mode Chain per RAM_SCALE_ORDER
    beq.w   .PBNoUp
    moveq   #-1,d3
    jsr     StepPlaybookByOrder
    bra.w   .SRedraw
.PBNoUp:
    btst    #1,d2               ; Down: Next Mode Chain per RAM_SCALE_ORDER
    beq.w   .SNoDown
    moveq   #1,d3
    jsr     StepPlaybookByOrder
    bra.w   .SRedraw
.PBResetStg:
    clr.w   RAM_PB_STAGE
.PBApply:
    jsr     ApplyPlaybookStage
    bra.w   .SRedraw
.SNoDown:
.SNoA:
    tst.w   RAM_P1_ABC_NOTES
    bne.w   .SNoC
    btst    #4,d2               ; Button B: Root Key (or Bend Up when holding notes)
    beq.w   .SNoB
    tst.w   RAM_ACTIVE_MASK
    bne.w   .SNoB
    jsr     AdvanceRootKey12
    bra.w   .SRedraw
.SNoB:
.SNoC:
    btst    #7,d2               ; Start: Audition Scale on YM2612
    beq.w   MainLoop
    jsr     PlayScale
.SRedraw:
    jsr     SyncModeSlots
    jsr     DrawScreen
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
    ; WHAT: Refresh cached RAM_ROT_FNUM ($FF0120) when cycling 440/432/444/415 Hz in [ALB].
    ; HOW : Call RebuildRotatedFNum after wrapping RAM_TUNING_IDX (0..3).
    ; WHY : WriteVoicePitch & WritePSGSemi read RAM_ROT_FNUM rather than FNumTables.
    addq.w  #1,RAM_TUNING_IDX
    andi.w  #3,RAM_TUNING_IDX
    jsr     RebuildRotatedFNum
    jsr     DrawScreen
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
    jsr     StopAlbum
    clr.w   RAM_MODE
    move.w  RAM_GTR_INST,RAM_INST_IDX
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
    move.w  #1,RAM_A_USED       ; Prevent Button A release from double-stepping [GTR]->[PNO]
    jsr     DrawScreen
    bra.w   MainLoop
.JNoA:
    btst    #4,d2               ; Button B: Transpose Song Key (6-Key Musical Cycle)
    beq.w   .JNoB
    lea     SixKeyNext,a0
    move.w  RAM_KEY_ROOT,d0
    clr.w   d1
    move.b  (a0,d0.w),d1
    move.w  d1,RAM_KEY_ROOT
    jsr     RebuildRotatedFNum
    bra.w   .JRedraw
.JNoB:
    btst    #5,d2               ; Button C: Color Palette
    beq.w   .JNoC
    addq.w  #1,RAM_PAL_IDX
    cmpi.w  #5,RAM_PAL_IDX
    blt.w   .PalWrapJkOK
    clr.w   RAM_PAL_IDX
.PalWrapJkOK:
    jsr     ApplyPalette
    bra.w   .JRedraw
.JNoC:
    btst    #7,d2               ; Start: Play / Stop Transcribed Song
    beq.w   MainLoop
    tst.w   RAM_PLAYING
    beq.w   .JStartPlay
    jsr     StopAlbum
    bra.w   .JRedraw
.JStartPlay:
    jsr     StartAlbumTrack
    bra.w   MainLoop
.JSwitchTrk:
    jsr     LoadTrackMeta
    tst.w   RAM_PLAYING
    beq.w   .JRedraw
    jsr     StartAlbumTrack
    bra.w   MainLoop
.JRedraw:
    jsr     DrawScreen
    bra.w   MainLoop

; StepSoundEngines: Advances all 60Hz time-based music & synth timers by 1 tick.
; Called once per VBlank on NTSC (60Hz), and 6 times per 5 VBlanks on PAL (50Hz).
StepSoundEngines:
    tst.w   RAM_PLAYING
    beq.w   .SseLiveChk
    jsr     UpdatePitchSlides
    jsr     TickAlbumPlayer
.SseLiveChk:
    cmpi.w  #3,RAM_MODE
    beq.w   .SseDone
    cmpi.w  #1,RAM_ARTIC_MODE
    bne.w   .SseNoSlide
    tst.w   RAM_PLAYING
    bne.w   .SseNoSlide
    jsr     UpdatePitchSlides
.SseNoSlide:
    jsr     UpdateLiveJamDrum
    jsr     UpdateDelayPedal
    jsr     PollDualLinkRX      ; Drain incoming Dual-Genesis Link RX FIFO if SLAVE ; [LINK-v327]
    jsr     TickMidiArp                                 ;same ; ADDED FOR MIDI (v292): advance MIDI arp
    jsr     UpdateLiveScaleSynth
.SseDone:
    rts

; ----------------------------------------------------------------------------
; SECTION 3: 9-VOICE THUNDER FORCE IV-STYLE YM2612 + DAC + PSG SEQUENCER
;   - YM2612 Bank 0 ($A04000): Ch1 Lead 1, Ch2 Detuned Twin-Lead 2, Ch3 Rhythm
;   - YM2612 Bank 1 ($A04002): Ch4 FM Bass, Ch5 Sub-Octave Bass, Ch6 PCM DAC
;   - SN76489 PSG ($C00011)  : Ch0 Lead Shimmer, Ch1 Fifths, Ch3 Noise Hi-Hat
; ----------------------------------------------------------------------------
; AdvanceRootKey12: Context-sensitive Button B root transposition:
;   - Regular 48 scales (RAM_PB_IDX < 0): jumps the 6-key circle (C->F#->Bb->Eb->D->A->C).
;   - 64 Modulations (RAM_PB_IDX >= 0): steps anchor root RAM_PB_BASE by +1 semitone (all 12 keys).
AdvanceRootKey12:               ; Advance root via 5-mode RAM_ROOT_STEP ; [UI-v325]
    tst.w   RAM_PB_IDX          ; Check Scale Mode (<0) vs Playbook (>=0) ; [UI-v325]
    bpl.w   .AdvPBBase          ; Playbook / Transitions branch ; [UI-v325]
    move.w  RAM_KEY_ROOT,d0     ; Load current Scale Mode root (0..11) ; [UI-v325]
    bsr.w   .StepRootByMode     ; Apply RAM_ROOT_STEP (0=6-key, 1..4=step) ; [UI-v325]
    move.w  d0,RAM_KEY_ROOT     ; Store updated Scale Mode root ; [UI-v325]
    bra.w   RebuildRotatedFNum  ; Rebuild pitch & keyboard strip ; [UI-v325]
.AdvPBBase:                     ; Playbook / Transitions root step ; [UI-v325]
    move.w  RAM_PB_BASE,d0      ; Load current Playbook base root (0..11) ; [UI-v325]
    tst.w   RAM_ROOT_STEP       ; Mode 0 = DEFAULT (1-by-1 in Playbook) ; [UI-v325]
    beq.w   .ApbPlus1           ; Mode 0 -> classic +1 semitone step ; [UI-v325]
    bsr.w   .StepRootByMode     ; Modes 1..4 -> shared root step rule ; [UI-v325]
    bra.w   .ApbStore           ; Store updated Playbook base root ; [UI-v325]
.ApbPlus1:                      ; Classic +1 semitone Playbook step ; [UI-v325]
    addq.w  #1,d0               ; Increment root by +1 semitone ; [UI-v325]
    cmpi.w  #12,d0              ; Wrap 12 -> 0 ; [UI-v325]
    blt.w   .ApbStore           ; Valid 0..11 ; [UI-v325]
    clr.w   d0                  ; Wrap back to C (0) ; [UI-v325]
.ApbStore:                      ; Write updated Playbook anchor root ; [UI-v325]
    move.w  d0,RAM_PB_BASE      ; Save RAM_PB_BASE ; [UI-v325]
    jsr     ApplyPlaybookStage  ; Recalculate active stage root ; [UI-v325]
    rts                         ; Return from AdvanceRootKey12 ; [UI-v325]
.StepRootByMode:                ; Transform root d0 via RAM_ROOT_STEP ; [UI-v325]
    andi.w  #$000F,d0           ; Mask root to 0..15 ; [UI-v325]
    cmpi.w  #12,d0              ; Guard 0..11 range ; [UI-v325]
    blt.w   .SrbmIdxOK          ; Valid root index ; [UI-v325]
    clr.w   d0                  ; Fallback to C (0) ; [UI-v325]
.SrbmIdxOK:                     ; Dispatch selected step interval ; [UI-v325]
    move.w  RAM_ROOT_STEP,d1    ; Read RAM_ROOT_STEP (0..4) ; [UI-v325]
    cmpi.w  #1,d1               ; Mode 1 = BOTH 1-STEP (+1 semitone)? ; [UI-v325]
    beq.w   .SrbmStep1          ; Jump to +1 semitone step ; [UI-v325]
    cmpi.w  #3,d1               ; Mode 3 = BOTH FIFTHS (+7 semitones)? ; [UI-v325]
    beq.w   .SrbmStep7          ; Jump to +7 semitones (Fifths) ; [UI-v325]
    cmpi.w  #4,d1               ; Mode 4 = BOTH FOURTHS (+5 semitones)? ; [UI-v325]
    beq.w   .SrbmStep5          ; Jump to +5 semitones (Fourths) ; [UI-v325]
    lea     SixKeyNext,a0       ; Mode 0 or 2 -> 6-key session circle ; [UI-v325]
    move.b  (a0,d0.w),d1        ; Lookup next root in 6-key circle ; [UI-v325]
    andi.w  #$00FF,d1           ; Zero-extend byte ; [UI-v325]
    move.w  d1,d0               ; Return next 6-key root in d0 ; [UI-v325]
    rts                         ; Return to AdvanceRootKey12 ; [UI-v325]
.SrbmStep1:                     ; +1 semitone chromatic step ; [UI-v325]
    addq.w  #1,d0               ; Add +1 semitone ; [UI-v325]
    bra.w   .SrbmMod12          ; Wrap modulo 12 ; [UI-v325]
.SrbmStep7:                     ; +7 semitones Circle of Fifths step ; [UI-v325]
    addq.w  #7,d0               ; Add +7 semitones (Fifth) ; [UI-v325]
    bra.w   .SrbmMod12          ; Wrap modulo 12 ; [UI-v325]
.SrbmStep5:                     ; +5 semitones Circle of Fourths step ; [UI-v325]
    addq.w  #5,d0               ; Add +5 semitones (Fourth) ; [UI-v325]
.SrbmMod12:                     ; Modulo-12 wrap helper ; [UI-v325]
    cmpi.w  #12,d0              ; Is d0 >= 12? ; [UI-v325]
    blt.w   .SrbmRet            ; Already 0..11 -> return ; [UI-v325]
    subi.w  #12,d0              ; Subtract 12 to wrap into 0..11 ; [UI-v325]
.SrbmRet:                       ; Return wrapped root in d0 ; [UI-v325]
    rts                         ; Return to AdvanceRootKey12 ; [UI-v325]
SixKeyNext:   dc.b 6,6,9,2,6,6,10,6,10,0,3,0 ; C(0)->F#(6)->Bb(10)->Eb(3)->D(2)->A(9)->C(0)

ApplyPlaybookStage:
    move.w  RAM_PB_IDX,d0
    bmi.w   .PBDone
    mulu.w  #168,d0
    lea     PlaybookTable,a0
    adda.l  d0,a0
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
    bra.w   RebuildRotatedFNum

; RebuildRotatedFNum: Builds 13-word tonic-rotated FNum table in RAM_ROT_FNUM ($FF0120).
; Formula: raw[i] = FNum[(i-r)%12] (>>1 if i<r); FNum_rot[i] = round(raw[i]*FNum[9]/raw[9]).
; Preserves Concert A (index 9) across 440/432/444/415Hz with zero Z80 cycle overhead.
RebuildRotatedFNum:
    movem.l d0-d6/a0-a1,-(sp)
    lea     FNumTables,a0
    move.w  RAM_TEMPERAMENT,d0
    lsl.w   #2,d0
    or.w    RAM_TUNING_IDX,d0
    mulu.w  #26,d0
    adda.l  d0,a0               ; a0 -> base 13-word FNum row
    lea     RAM_ROT_FNUM,a1
    tst.w   RAM_TEMPERAMENT
    beq.w   .RrfCopyRaw
    tst.w   RAM_TEMP_ROT
    bne.w   .RrfRotate
.RrfCopyRaw:
    moveq   #12,d0
.RrfCpyLp:
    move.w  (a0)+,(a1)+
    dbf     d0,.RrfCpyLp
    bra.w   .RrfDone
.RrfRotate:
    move.w  RAM_KEY_ROOT,d4     ; d4 = tonic root r (0..11)
    moveq   #9,d1
    sub.w   d4,d1
    bpl.w   .RrfAIdxOK
    addi.w  #12,d1
.RrfAIdxOK:
    add.w   d1,d1
    move.w  (a0,d1.w),d5        ; d5 = unscaled FNum at A (index 9)
    cmpi.w  #9,d4
    ble.w   .RrfARawOK
    lsr.w   #1,d5               ; Halve if A wrapped below root octave
.RrfARawOK:
    move.w  18(a0),d6           ; d6 = exact invariant Concert A FNum (index 9)
    moveq   #0,d2               ; i = 0..11
.RrfLp:
    move.w  d2,d1
    sub.w   d4,d1
    bpl.w   .RrfIdxOK
    addi.w  #12,d1
.RrfIdxOK:
    add.w   d1,d1
    move.w  (a0,d1.w),d3        ; raw[i]
    cmp.w   d4,d2
    bge.w   .RrfOctOK
    lsr.w   #1,d3               ; Keep monotonic ascending order below root r
.RrfOctOK:
    mulu.w  d6,d3               ; raw[i] * FNum[9]
    move.w  d5,d0
    lsr.w   #1,d0
    ext.l   d0
    add.l   d0,d3               ; + raw[9]/2 for nearest-integer rounding
    divu.w  d5,d3               ; d3.w = rounded rotated FNum
    move.w  d3,(a1)+
    addq.w  #1,d2
    cmpi.w  #12,d2
    blt.w   .RrfLp
    move.w  RAM_ROT_FNUM,d0
    add.w   d0,d0
    move.w  d0,(a1)             ; Index 12 (C') = 2 * Index 0 (C)
.RrfDone:
    movem.l (sp)+,d0-d6/a0-a1
    rts

LoadTrackMeta:
    moveq   #ALBUM_COUNT,d0
    beq.w   .NoAlbMeta
    move.w  RAM_TRACK_IDX,d0
    mulu.w  #70,d0              ; 70 bytes per AlbumTable entry (8 hdr + 30 title + 32 sub)
    lea     AlbumTable,a0
    adda.l  d0,a0
    clr.w   d1
    move.b  1(a0),d1            ; Associated 12-tone scale index
    move.w  d1,RAM_SCALE_IDX
    move.b  2(a0),d1            ; Associated CRAM palette index
    move.w  d1,RAM_PAL_IDX
    jsr     ApplyPalette
.NoAlbMeta:
    rts

StartAlbumTrack:
    moveq   #ALBUM_COUNT,d0
    beq.w   .NoAlbStart
    jsr     StopAlbum
    jsr     LoadTrackMeta
    move.w  RAM_TRACK_IDX,d0
    mulu.w  #70,d0
    lea     AlbumTable,a0
    adda.l  d0,a0
    ; Load Ch1 (Lead 1) & Ch2 (Detuned Twin-Lead) on YM2612 Bank 0
    clr.w   d0
    move.b  3(a0),d0            ; p1 = Lead patch
    moveq   #0,d1               ; Bank 0 Ch 1
    jsr     LoadFMPatch0
    clr.w   d0
    move.b  3(a0),d0            ; p1 = Twin-Lead patch
    moveq   #1,d1               ; Bank 0 Ch 2
    jsr     LoadFMPatch0
    ; Load Ch3 (Rhythm Guitar / Brass / Organ) on YM2612 Bank 0
    clr.w   d0
    move.b  4(a0),d0            ; p2 = Rhythm patch
    moveq   #2,d1               ; Bank 0 Ch 3
    jsr     LoadFMPatch0
    ; Load Ch4 (Slap/Pick Bass) & Ch5 (Sub-Octave Moog) on YM2612 Bank 1
    clr.w   d0
    move.b  5(a0),d0            ; p3 = Bass patch
    moveq   #0,d1               ; Bank 1 Ch 4
    jsr     LoadFMPatch1
    moveq   #9,d0               ; Patch 9 = Sub-Octave Moog Bass
    moveq   #1,d1               ; Bank 1 Ch 5
    jsr     LoadFMPatch1
    ; Enable YM2612 Ch6 8-Bit PCM DAC output ($2B = $80)
    move.b  #$2B,d0
    move.b  #$80,d1
    jsr     YMWrite0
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
    clr.w   RAM_PCM_ACTIVE
    move.w  #$FFFF,RAM_PCM_LAST_BTN
    jsr     SyncPCMToZ80       ; Silence live PCM wavetable voice on stop
    move.w  #$FFFF,RAM_LEAD_PC
    ; Key Off all 5 FM melody/rhythm/bass channels (Bank 0: 0,1,2 | Bank 1: 4,5)
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    move.b  #$02,d1
    jsr     YMWrite0
    move.b  #$04,d1
    jsr     YMWrite0
    move.b  #$05,d1
    jsr     YMWrite0
    jsr     SilencePSG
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
    adda.l  d0,a0
    move.b  3(a0),d0
    cmpi.w  #2,(sp)
    bne.w   .ChkTLP
    move.b  4(a0),d0
.ChkTLP:
    cmpi.b  #128,d0
    bcc.w   .SkipTLWrite
    move.b  #$4C,d0
    add.b   1(sp),d0
    jsr     YMWrite0
    move.b  #$44,d0
    add.b   1(sp),d0
    jsr     YMWrite0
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
    jsr     TriggerFMNote0
    moveq   #1,d7
    bra.w   .EvLoop
.EvBassOn:
    jsr     TriggerBassPair1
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
    jsr     TriggerFMNote0
    moveq   #1,d7
    bra.w   .EvLoop
.EvBassOff:
    jsr     TriggerBassPair1
    moveq   #1,d7
    bra.w   .EvLoop
.EvDrum:
    clr.w   d4
    move.b  (a1)+,d4
    jsr     StartDACDrum
    bra.w   .EvLoop
.EvWait:
    bne.w   .EvSaveWait
    moveq   #1,d0
.EvSaveWait:
    move.w  d0,RAM_TICK_CNT
    move.l  a1,RAM_SONG_PTR
    tst.w   d7
    beq.w   .TickDone
    jsr     DrawScreen
    bra.w   .TickDone
.EvEndTrack:
    move.w  RAM_TRACK_IDX,d0
    lsl.w   #2,d0
    lea     AlbumPtrs,a0
    move.l  (a0,d0.w),RAM_SONG_PTR
    move.w  #1,RAM_TICK_CNT
    clr.w   RAM_ACTIVE_MASK
    move.w  #$FFFF,RAM_LEAD_PC
    jsr     DrawScreen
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
    lea     PSGToneTables,a5
    move.w  RAM_TEMPERAMENT,d1    ; 0=EQUAL (blocks 0..3), 1=RAMEAU 1726 (blocks 4..7)
    lsl.w   #2,d1
    or.w    RAM_TUNING_IDX,d1     ; Combine temperament (0..1) + concert pitch (0..3) -> 0..7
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
    jsr     WriteVoicePitch
.NextSlide:
    addq.w  #2,d6
    cmpi.w  #10,d6
    blt.w   .SlideLoop
    tst.w   RAM_PLAYING
    bne.w   .SlDone
    jsr     UpdateLivePSGLayer    ; Track [LEGA] portamento pitch slides on PSG
    tst.w   RAM_PCM_ACTIVE
    beq.w   .SlDone
    jsr     RefreshPCMPitch       ; Track [LEGA] portamento pitch slides on Z80 [PCM]!
.SlDone:
    rts

WriteVoicePitch:
    tst.w   RAM_PLAYING         ; Never bend [ALB] Jukebox playback
    bne.w   .WvpNoB
    cmpi.w  #3,d5               ; Is target voice Bank 1 (Ch3 or Ch4)?
    blt.w   .WvpDoBend          ; Bank 0 (Ch0..Ch2): always allow live bend
    tst.w   RAM_MIDI_LAST       ; Bank 1 (Ch3..Ch4): allow bend when MIDI is active
    bmi.w   .WvpNoB             ; Joypad mode: keep Ch3..Ch4 bass/delay unbent
.WvpDoBend:
    add.w   RAM_BEND_OFFSET,d4
    bpl.w   .WvpNoB
    clr.w   d4
.WvpNoB:
    move.w  d4,d0
    lsr.w   #4,d0
    move.w  d0,-(sp)            ; Save integer semitone (0..127) on stack before d0 is divided by 12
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
    lea     RAM_ROT_FNUM,a5     ; Cached 13-word FNum table (C..C') for active Hz & rotation
    add.w   d0,d0
    move.w  (a5,d0.w),d3
    move.w  2(a5,d0.w),d0
    sub.w   d3,d0
    mulu.w  d1,d0
    lsr.w   #4,d0
    add.w   d0,d3
    add.w   d7,d3
    jsr     ApplyVoiceDetune    ; Apply symmetrical inter-voice F-Num spread (Ch0..Ch4)
    lsl.w   #3,d2
    move.w  d3,d1
    lsr.w   #8,d1
    or.b    d2,d1
    cmpi.w  #3,d5
    bge.w   .Bank1Pitch
    move.b  #$A4,d0
    add.b   d5,d0
    jsr     YMWrite0
    move.b  #$A0,d0
    add.b   d5,d0
    move.b  d3,d1
    jsr     YMWrite0
    move.w  (sp)+,d0            ; Pop saved semitone into d0 (preserving caller d4 100% intact!)
    jmp     ApplyPianoPan0      ; 32-bit tail-call Bank 0 panner (instant rts when Mode < 3)
.Bank1Pitch:
    subq.w  #3,d5
    move.b  #$A4,d0
    add.b   d5,d0
    jsr     YMWrite1
    move.b  #$A0,d0
    add.b   d5,d0
    move.b  d3,d1
    jsr     YMWrite1
    move.w  (sp)+,d0            ; Pop saved semitone into d0 (preserving caller d4 100% intact!)
    jmp     ApplyPianoPan1      ; 32-bit tail-call Bank 1 panner (instant rts when Mode < 3)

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
    jsr     YMWrite0
    tst.w   d6
    beq.w   .TFM0Done
    move.b  #$9F,PSG_PORT
    bra.w   .TFM0Done
.NotRest0:
    move.w  RAM_KEY_ROOT,d1
    lea     RootShifts,a5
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
    jsr     YMWrite0
    move.w  (sp)+,d0
    move.w  d3,d4
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    or.b    d5,d1
    jsr     YMWrite0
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
    jsr     YMWrite0
    move.b  #$28,d0
    move.b  #$05,d1
    jsr     YMWrite0
    bra.w   .BassDone
.NotBassRest:
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts,a5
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
    jsr     YMWrite0
    move.b  #$28,d0
    move.b  #$05,d1
    jsr     YMWrite0
    move.w  d3,6(a2)
    move.w  d6,8(a2)
    move.w  d3,d4
    moveq   #3,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.w  d6,d4
    moveq   #4,d5
    moveq   #2,d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F4,d1
    jsr     YMWrite0
    move.b  #$28,d0
    move.b  #$F5,d1
    jsr     YMWrite0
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
    lea     DACKickPCM,a2
    cmpi.w  #1,d4
    beq.w   .SetPtr
    move.b  #$E5,PSG_PORT
    move.b  #$F6,PSG_PORT
    lea     DACSnarePCM,a2
.SetPtr:
    move.l  a2,RAM_DAC_PTR
    move.w  #3,RAM_DAC_REM        ; 3 VBlank frames (~50ms) snare noise & Z80 drum gate
    jsr     SendDrumToZ80       ; Stream 808 drum through uninterrupted Z80 DAC engine
.ArmDone:
    rts

; ----------------------------------------------------------------------------
; SECTION 5: 8-BIT PCM DRUM SAMPLE DATA (256 BYTES EACH -> YM2612 $2A)
; ----------------------------------------------------------------------------
    even                        ; Keep DACKickPCM+DACSnarePCM+PCMWaveBank contiguous in Bank 1 (<64KB) ; [WAV-v389]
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
; SECTION 5B: PITCHED PCM WAVETABLE SYNTH ENGINE & 8 CC0 256-BYTE WAVETABLES
;   NTSC Scanline Sync: Step_4 = FNum[RAM_TUNING_IDX] * 3040 / 7 (440/432/444/415Hz)
; ----------------------------------------------------------------------------
TriggerPCMWave:
    tst.w   RAM_PCM_ACTIVE          ; Already sounding? Update pitch seamlessly without DAC chop!
    bne.w   RefreshPCMPitch
    clr.l   RAM_PCM_POS             ; Reset phase accumulator to 0 on fresh attack from silence
    jsr     RefreshPCMPitch         ; Compute exact 16.16 phase step from RAM_SLIDE_CUR & Hz
    bra.w   EnablePCMDAC            ; Enable YM2612 DAC & sync active=1 to Z80 (no fallthrough!)

ApplyPCMPrioTriple:
    ; WHY THIS EXISTS: In [TRIPL]/[TRPL+], players overlap keys when moving across a scale.
    ; Releasing Voice 0 while still holding Voice 1 previously muted [PCM] or scanned 0..8 instead
    ; of the newest finger. This routes [TRIPL]/[TRPL+] through RAM_PCM_NOTE_PRIO & RAM_PCM_OCT
    ; so [PCM] stays in unison/octave lock with the active FM voices and falls back cleanly.
    move.w  RAM_LIVE_OCT,-(sp)
    move.w  RAM_PCM_OCT,RAM_LIVE_OCT
    jsr     ApplyPCMPrioPoly
    move.w  (sp)+,RAM_LIVE_OCT
    rts

ApplyPCMPrioPoly:
    ; Picks active [PCM] note in [POLY] mode using RAM_PCM_NOTE_PRIO (0=Last, 1=High, 2=Low, 3=First)
    move.w  RAM_ACTIVE_MASK,d0
    beq.w   .AppOff
    clr.w   d4
    move.w  RAM_PAD1_6CUR,d0
    btst    #2,d0
    beq.w   .Ap1
    bset    #0,d4
.Ap1:
    btst    #1,d0
    beq.w   .Ap2
    bset    #1,d4
.Ap2:
    btst    #0,d0
    beq.w   .Ap3
    bset    #2,d4
.Ap3:
    move.w  RAM_PAD2_CUR,d0
    btst    #6,d0
    beq.w   .Ap4
    bset    #3,d4
.Ap4:
    btst    #4,d0
    beq.w   .Ap5
    bset    #4,d4
.Ap5:
    btst    #5,d0
    beq.w   .Ap6
    bset    #5,d4
.Ap6:
    move.w  RAM_PAD2_6CUR,d0
    btst    #2,d0
    beq.w   .Ap7
    bset    #6,d4
.Ap7:
    btst    #1,d0
    beq.w   .Ap8
    bset    #7,d4
.Ap8:
    btst    #0,d0
    beq.w   .ApChkP1ABC
    bset    #8,d4
.ApChkP1ABC:
    tst.w   RAM_P1_ABC_NOTES
    beq.w   .ApPick
    move.w  RAM_PAD_CUR,d0
    btst    #6,d0               ; Pad 1 A -> Bit 9
    beq.w   .ApNoA
    bset    #9,d4
.ApNoA:
    btst    #4,d0               ; Pad 1 B -> Bit 10
    beq.w   .ApNoB
    bset    #10,d4
.ApNoB:
    btst    #5,d0               ; Pad 1 C -> Bit 11
    beq.w   .ApPick
    bset    #11,d4
.ApPick:
    clr.w   d5
    jsr     SelectMonoBtnByPrio
    tst.w   d6
    bmi.w   .AppOff
    jsr     CalcScaleDegreePitch
    move.w  d4,RAM_SLIDE_CUR
    bra.w   TriggerPCMWave
.AppOff:
    clr.w   RAM_PCM_ACTIVE
    move.w  #$FFFF,RAM_PCM_LAST_BTN
    jmp     SyncPCMToZ80

SelectMonoBtnByPrio:
    ; Inputs: d4 = held 9-bit mask, d5 = newly pressed 9-bit mask; Output: d6 = chosen btn (0..8 or -1)
    move.w  RAM_PCM_NOTE_PRIO,d0
    cmpi.w  #1,d0
    beq.w   .PrioHigh
    cmpi.w  #2,d0
    beq.w   .PrioLow
    cmpi.w  #3,d0
    beq.w   .PrioFirst
    ; Mode 0 (Default): Last-Note Priority (newest pressed wins; falls back to remaining held note on release)
    tst.w   d5
    beq.w   .LastChkHeld
    moveq   #11,d6
.LastNewLp:
    btst    d6,d5
    bne.w   .LastSave
    dbf     d6,.LastNewLp
.LastChkHeld:
    move.w  RAM_PCM_LAST_BTN,d6
    bmi.w   .LastScanFallback
    btst    d6,d4
    bne.w   .PrioRet
.LastScanFallback:
    moveq   #11,d6
.LastFbLp:
    btst    d6,d4
    bne.w   .LastSave
    dbf     d6,.LastFbLp
    move.w  #$FFFF,d6
    rts
.LastSave:
    move.w  d6,RAM_PCM_LAST_BTN
    rts
.PrioHigh:
    lea     PitchRankToBtn,a1
    moveq   #11,d2
.HighLp:
    moveq   #0,d6
    move.b  0(a1,d2.w),d6
    btst    d6,d4
    bne.w   .PrioRet
    dbf     d2,.HighLp
    move.w  #$FFFF,d6
    rts
.PrioLow:
    lea     PitchRankToBtn,a1
    clr.w   d2
.LowLp:
    moveq   #0,d6
    move.b  0(a1,d2.w),d6
    btst    d6,d4
    bne.w   .PrioRet
    addq.w  #1,d2
    cmpi.w  #12,d2
    blt.w   .LowLp
    move.w  #$FFFF,d6
    rts
.PrioFirst:
    move.w  RAM_LIVE_BTN,d6
    bmi.w   .PrioLow
    btst    d6,d4
    bne.w   .PrioRet
    bra.w   .PrioLow
.PrioRet:
    rts

EnablePCMDAC:
    move.b  #$2B,d0                 ; YM2612 $2B = $80 enables Ch6 8-bit PCM DAC output
    move.b  #$80,d1
    jsr     YMWrite0
    move.w  #1,RAM_PCM_ACTIVE
    jsr     SyncPCMToZ80        ; Push wave ID, 16-bit phase step & active=1 to Z80 SRAM
    rts
TriggerPCMWaveSlot:
    jsr     CalcPCMWaveSlot         ; Compute step using saved RAM_PCM_OCT for Triple modes
    clr.l   RAM_PCM_POS
    bra.w   EnablePCMDAC
CalcPCMWaveSlot:
    move.w  RAM_LIVE_OCT,-(sp)
    move.w  RAM_PCM_OCT,RAM_LIVE_OCT
    jsr     CalcScaleDegreePitch
    move.w  (sp)+,RAM_LIVE_OCT
    move.w  d4,RAM_SLIDE_CUR+4      ; Save [PCM] slot pitch so bends/delays never jump to [GTR] octave!
    bra.w   SetPCMStepGlobal
RefreshPCMPitch:
    cmpi.w  #7,RAM_ARTIC_MODE
    blt.w   .RppSingle
    move.w  RAM_SLIDE_CUR+4,d4      ; In [TRIPL]/[TRPL+]/[T+ARP], read dedicated [PCM] pitch slot
    bpl.w   SetPCMStepGlobal
.RppSingle:
    move.w  RAM_SLIDE_CUR,d4
    bpl.w   SetPCMStepGlobal
    move.w  RAM_SLIDE_CUR+2,d4
    bmi.w   PcmStepDone
SetPCMStepGlobal:
    add.w   RAM_BEND_OFFSET,d4      ; Track live B / C / Mode whammy bends
    bpl.w   .PcmPosOK
    clr.w   d4
.PcmPosOK:
    move.w  d4,d0
    lsr.w   #4,d0                   ; d0 = integer semitone
    move.w  d4,d1
    andi.w  #$000F,d1               ; d1 = fractional 1/16th semitone bend
    clr.w   d2
.PcmBlkLp:
    cmpi.w  #12,d0
    blt.w   .PcmGotBlk
    subi.w  #12,d0
    addq.w  #1,d2
    bra.w   .PcmBlkLp
.PcmGotBlk:
    lea     RAM_ROT_FNUM,a5     ; Cached 13-word FNum table (C..C') for active Hz & rotation
    add.w   d0,d0
    move.w  (a5,d0.w),d3
    move.w  2(a5,d0.w),d0
    sub.w   d3,d0
    mulu.w  d1,d0
    lsr.w   #4,d0
    add.w   d0,d3                   ; d3 = interpolated YM2612 F-Number
    ; ARCHITECTURE NOTE (Z80 WAVETABLE CONCERT-PITCH LOCK):
    ; Each 1,024-byte PCM wavetable stores 4 full cycles (256 samples/cycle = 16,384 6.10 phase ticks).
    ; Multiply YM2612 F-Number by RAM_PCM_TUNE_K (NTSC=206, PAL=208) and shift right 8 bits (/ 256):
    ;   step_Block4 = (FNum * RAM_PCM_TUNE_K) >> 8
    ; Lingot-verified at K=206 on NTSC: C4 (FNum=644) -> 262.02 Hz, locking [PCM] in unison with [GTR]/[PNO]
    ; across all four concert tunings (440HZ, 432HZ, 444HZ, 415HZ) and power-of-2 octave shifts.
    mulu.w  RAM_PCM_TUNE_K,d3       ; Multiply F-Number by runtime K (NTSC=206, PAL=208)
    lsr.l   #8,d3                   ; Divide by 256 for 1/256 sub-cent step precision
    subq.w  #4,d2
    beq.w   .SavePcmStep
    bgt.w   .ShiftPcmUp
    neg.w   d2
    lsr.l   d2,d3                   ; Halve step per octave below Block 4
    bra.w   .SavePcmStep
.ShiftPcmUp:
    lsl.l   d2,d3                   ; Double step per octave above Block 4
.SavePcmStep:
    move.l  d3,RAM_PCM_STEP
    jsr     SyncPCMToZ80        ; Live-update Z80 pitch on bends/whammy/Hz changes
PcmStepDone:
    rts
PCMDlyPatchMap:
    ; Matched FM echo patches for WAV 00..07 when RAM_PCM_DLY_MODE == 1:
    ; 00:Choir->15, 01:Bell->10, 02:SuperSaw->2, 03:Vox->27, 04:PWM->17, 05:OrchHit->19, 06:Clav->16, 07:Sub->28
    dc.b 15,10,2,27,17,19,16,28,2,17,10,6,15,17,28,2,17
    even                        ; DO NOT insert tables above PCMWaveBank! Must stay < $008000 with drums ; [WAV-v392]
PCMWaveBank:
    ; WAV 00: FAIRLIGHT CHOIR (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)
    dc.b $92,$9B,$A3,$AB,$B2,$BA,$C1,$C7,$CD,$D3,$D8,$DD,$E1,$E4,$E7,$EA
    dc.b $EC,$EE,$EF,$F0,$F1,$F1,$F1,$F0,$F0,$EF,$EE,$ED,$EB,$EA,$E9,$E7
    dc.b $E6,$E5,$E3,$E2,$E1,$E0,$DF,$DE,$DD,$DC,$DC,$DB,$DA,$DA,$D9,$D9
    dc.b $D8,$D7,$D6,$D5,$D4,$D3,$D2,$D0,$CF,$CD,$CA,$C8,$C6,$C3,$C0,$BD
    dc.b $BA,$B6,$B3,$B0,$AC,$A9,$A5,$A2,$9E,$9B,$98,$95,$92,$90,$8E,$8C
    dc.b $8B,$89,$89,$88,$88,$88,$89,$8A,$8B,$8D,$8F,$91,$94,$96,$99,$9C
    dc.b $9F,$A2,$A5,$A8,$AB,$AE,$B0,$B3,$B5,$B6,$B8,$B9,$B9,$BA,$B9,$B9
    dc.b $B8,$B6,$B5,$B2,$B0,$AD,$AA,$A6,$A2,$9E,$9A,$95,$91,$8C,$88,$83
    dc.b $7F,$7A,$76,$72,$6F,$6B,$68,$65,$63,$61,$5F,$5D,$5C,$5B,$5B,$5B
    dc.b $5B,$5C,$5D,$5D,$5F,$60,$61,$63,$65,$66,$68,$69,$6A,$6C,$6D,$6E
    dc.b $6E,$6F,$6F,$6F,$6E,$6E,$6D,$6B,$6A,$68,$66,$64,$62,$60,$5D,$5A
    dc.b $57,$55,$52,$4F,$4C,$49,$47,$44,$42,$40,$3E,$3C,$3A,$39,$37,$36
    dc.b $35,$34,$34,$33,$33,$32,$32,$32,$32,$32,$31,$31,$31,$30,$30,$2F
    dc.b $2E,$2D,$2B,$2A,$28,$27,$25,$23,$20,$1E,$1B,$19,$16,$14,$11,$0F
    dc.b $0D,$0B,$09,$07,$06,$05,$04,$04,$04,$05,$06,$08,$0A,$0D,$10,$14
    dc.b $19,$1E,$23,$29,$30,$37,$3E,$46,$4E,$56,$5E,$67,$70,$78,$81,$8A
    dc.b $93,$9B,$A3,$AB,$B3,$BA,$C1,$C7,$CE,$D3,$D8,$DD,$E1,$E5,$E8,$EA
    dc.b $ED,$EE,$F0,$F1,$F1,$F1,$F1,$F1,$F0,$EF,$EE,$ED,$EC,$EA,$E9,$E8
    dc.b $E6,$E5,$E4,$E2,$E1,$E0,$DF,$DE,$DD,$DD,$DC,$DB,$DB,$DA,$D9,$D9
    dc.b $D8,$D7,$D7,$D6,$D5,$D3,$D2,$D0,$CF,$CD,$CA,$C8,$C6,$C3,$C0,$BD
    dc.b $BA,$B6,$B3,$B0,$AC,$A8,$A5,$A2,$9E,$9B,$98,$95,$92,$90,$8E,$8C
    dc.b $8A,$89,$88,$88,$88,$88,$89,$8A,$8B,$8D,$8F,$91,$94,$96,$99,$9C
    dc.b $9F,$A2,$A5,$A8,$AB,$AD,$B0,$B2,$B4,$B6,$B7,$B8,$B9,$B9,$B9,$B9
    dc.b $B8,$B6,$B4,$B2,$AF,$AC,$A9,$A6,$A2,$9E,$99,$95,$90,$8C,$87,$83
    dc.b $7E,$7A,$76,$72,$6E,$6B,$68,$65,$62,$60,$5E,$5D,$5C,$5B,$5B,$5B
    dc.b $5B,$5B,$5C,$5D,$5E,$60,$61,$63,$64,$66,$67,$69,$6A,$6B,$6C,$6D
    dc.b $6E,$6E,$6F,$6E,$6E,$6D,$6C,$6B,$6A,$68,$66,$64,$62,$5F,$5D,$5A
    dc.b $57,$54,$52,$4F,$4C,$49,$47,$44,$42,$40,$3E,$3C,$3A,$39,$37,$36
    dc.b $35,$34,$34,$33,$33,$32,$32,$32,$32,$32,$31,$31,$31,$30,$30,$2F
    dc.b $2E,$2D,$2C,$2A,$29,$27,$25,$23,$20,$1E,$1C,$19,$17,$14,$12,$0F
    dc.b $0D,$0B,$09,$07,$06,$05,$04,$04,$05,$05,$07,$08,$0B,$0D,$11,$15
    dc.b $19,$1E,$24,$2A,$30,$37,$3E,$46,$4E,$56,$5F,$67,$70,$79,$82,$8A
    dc.b $93,$9B,$A4,$AB,$B3,$BA,$C1,$C8,$CE,$D3,$D9,$DD,$E1,$E5,$E8,$EB
    dc.b $ED,$EF,$F0,$F1,$F1,$F2,$F1,$F1,$F0,$EF,$EE,$ED,$EC,$EB,$E9,$E8
    dc.b $E6,$E5,$E4,$E3,$E1,$E0,$DF,$DE,$DE,$DD,$DC,$DB,$DB,$DA,$DA,$D9
    dc.b $D8,$D7,$D7,$D6,$D5,$D3,$D2,$D0,$CF,$CD,$CB,$C8,$C6,$C3,$C0,$BD
    dc.b $BA,$B6,$B3,$B0,$AC,$A8,$A5,$A1,$9E,$9B,$98,$95,$92,$90,$8E,$8C
    dc.b $8A,$89,$88,$88,$88,$88,$89,$8A,$8B,$8D,$8F,$91,$93,$96,$99,$9C
    dc.b $9F,$A2,$A5,$A8,$AA,$AD,$B0,$B2,$B4,$B6,$B7,$B8,$B9,$B9,$B9,$B8
    dc.b $B7,$B6,$B4,$B2,$AF,$AC,$A9,$A5,$A1,$9D,$99,$95,$90,$8C,$87,$82
    dc.b $7E,$7A,$76,$72,$6E,$6A,$67,$64,$62,$60,$5E,$5D,$5C,$5B,$5A,$5A
    dc.b $5B,$5B,$5C,$5D,$5E,$5F,$61,$62,$64,$66,$67,$69,$6A,$6B,$6C,$6D
    dc.b $6E,$6E,$6E,$6E,$6E,$6D,$6C,$6B,$6A,$68,$66,$64,$62,$5F,$5D,$5A
    dc.b $57,$54,$52,$4F,$4C,$49,$47,$44,$42,$40,$3E,$3C,$3A,$39,$37,$36
    dc.b $35,$34,$34,$33,$33,$33,$32,$32,$32,$32,$32,$31,$31,$30,$30,$2F
    dc.b $2E,$2D,$2C,$2A,$29,$27,$25,$23,$21,$1E,$1C,$19,$17,$14,$12,$0F
    dc.b $0D,$0B,$09,$08,$06,$05,$05,$05,$05,$06,$07,$09,$0B,$0E,$11,$15
    dc.b $19,$1E,$24,$2A,$30,$37,$3F,$46,$4E,$57,$5F,$68,$70,$79,$82,$8B
    dc.b $93,$9C,$A4,$AC,$B3,$BB,$C2,$C8,$CE,$D4,$D9,$DE,$E2,$E5,$E8,$EB
    dc.b $ED,$EF,$F0,$F1,$F2,$F2,$F2,$F1,$F1,$F0,$EF,$ED,$EC,$EB,$E9,$E8
    dc.b $E7,$E5,$E4,$E3,$E2,$E0,$DF,$DF,$DE,$DD,$DC,$DC,$DB,$DA,$DA,$D9
    dc.b $D8,$D8,$D7,$D6,$D5,$D3,$D2,$D0,$CF,$CD,$CB,$C8,$C6,$C3,$C0,$BD
    dc.b $BA,$B6,$B3,$AF,$AC,$A8,$A5,$A1,$9E,$9B,$98,$95,$92,$90,$8D,$8C
    dc.b $8A,$89,$88,$88,$88,$88,$88,$89,$8B,$8C,$8E,$91,$93,$96,$98,$9B
    dc.b $9E,$A1,$A4,$A7,$AA,$AD,$AF,$B2,$B4,$B5,$B7,$B8,$B8,$B9,$B8,$B8
    dc.b $B7,$B5,$B4,$B1,$AF,$AC,$A8,$A5,$A1,$9D,$99,$94,$90,$8B,$87,$82
    dc.b $7E,$79,$75,$71,$6E,$6A,$67,$64,$62,$5F,$5E,$5C,$5B,$5A,$5A,$5A
    dc.b $5A,$5B,$5C,$5D,$5E,$5F,$61,$62,$64,$65,$67,$68,$6A,$6B,$6C,$6D
    dc.b $6D,$6E,$6E,$6E,$6E,$6D,$6C,$6B,$6A,$68,$66,$64,$62,$5F,$5D,$5A
    dc.b $57,$54,$51,$4F,$4C,$49,$47,$44,$42,$40,$3E,$3C,$3A,$39,$37,$36
    dc.b $35,$34,$34,$33,$33,$33,$32,$32,$32,$32,$32,$31,$31,$31,$30,$2F
    dc.b $2E,$2D,$2C,$2B,$29,$27,$25,$23,$21,$1F,$1C,$1A,$17,$15,$12,$10
    dc.b $0E,$0B,$0A,$08,$07,$06,$05,$05,$05,$06,$07,$09,$0B,$0E,$11,$15
    dc.b $1A,$1F,$24,$2A,$31,$38,$3F,$47,$4F,$57,$5F,$68,$71,$7A,$82,$8B
    ; WAV 01: PPG BELL WAVE (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)
    dc.b $80,$8E,$9C,$A9,$B5,$C1,$CC,$D5,$DE,$E5,$EA,$EF,$F1,$F3,$F3,$F2
    dc.b $F1,$EE,$EB,$E8,$E4,$E0,$DC,$D9,$D6,$D4,$D3,$D2,$D2,$D3,$D4,$D7
    dc.b $DA,$DD,$E1,$E6,$EA,$EE,$F2,$F5,$F8,$FA,$FB,$FB,$FA,$F7,$F4,$EF
    dc.b $E9,$E3,$DB,$D2,$C9,$BF,$B6,$AC,$A2,$99,$90,$88,$82,$7C,$77,$74
    dc.b $73,$72,$74,$76,$7A,$7F,$85,$8B,$93,$9B,$A3,$AB,$B3,$BB,$C2,$C8
    dc.b $CD,$D2,$D5,$D7,$D9,$D9,$D8,$D6,$D3,$D0,$CC,$C8,$C3,$BE,$BA,$B6
    dc.b $B2,$AF,$AD,$AC,$AB,$AB,$AD,$AF,$B2,$B5,$BA,$BE,$C3,$C8,$CD,$D1
    dc.b $D5,$D8,$DA,$DB,$DC,$DA,$D8,$D4,$CF,$C8,$C1,$B8,$AE,$A3,$98,$8C
    dc.b $80,$74,$69,$5D,$53,$49,$40,$38,$32,$2C,$29,$26,$25,$25,$26,$28
    dc.b $2C,$2F,$34,$39,$3D,$42,$47,$4B,$4E,$51,$53,$55,$55,$54,$53,$51
    dc.b $4E,$4A,$46,$42,$3D,$38,$34,$30,$2C,$2A,$28,$27,$27,$28,$2A,$2E
    dc.b $32,$38,$3E,$45,$4D,$55,$5D,$65,$6D,$74,$7B,$81,$86,$89,$8C,$8D
    dc.b $8D,$8B,$88,$84,$7E,$77,$6F,$67,$5D,$54,$4A,$40,$36,$2D,$25,$1D
    dc.b $16,$10,$0C,$08,$06,$05,$05,$06,$08,$0B,$0E,$12,$16,$1A,$1F,$23
    dc.b $26,$29,$2C,$2D,$2E,$2E,$2E,$2C,$2A,$27,$24,$20,$1D,$19,$15,$12
    dc.b $10,$0E,$0D,$0E,$0F,$12,$16,$1C,$23,$2B,$35,$3F,$4B,$58,$65,$73
    dc.b $81,$8F,$9C,$A9,$B6,$C2,$CC,$D6,$DE,$E5,$EB,$EF,$F2,$F3,$F4,$F3
    dc.b $F1,$EF,$EB,$E8,$E4,$E0,$DD,$D9,$D7,$D4,$D3,$D2,$D2,$D3,$D5,$D7
    dc.b $DA,$DD,$E1,$E6,$EA,$EE,$F2,$F5,$F8,$FA,$FB,$FB,$F9,$F7,$F3,$EF
    dc.b $E9,$E2,$DA,$D2,$C8,$BF,$B5,$AB,$A1,$98,$90,$88,$81,$7B,$77,$74
    dc.b $72,$72,$73,$75,$79,$7E,$84,$8B,$92,$9A,$A2,$AA,$B2,$BA,$C1,$C7
    dc.b $CD,$D1,$D5,$D7,$D8,$D8,$D8,$D6,$D3,$D0,$CC,$C7,$C3,$BE,$BA,$B6
    dc.b $B2,$AF,$AD,$AC,$AB,$AC,$AD,$AF,$B2,$B6,$BA,$BF,$C3,$C8,$CD,$D1
    dc.b $D5,$D8,$DB,$DC,$DC,$DB,$D8,$D5,$CF,$C9,$C1,$B8,$AF,$A4,$99,$8D
    dc.b $81,$75,$69,$5E,$53,$49,$41,$39,$32,$2D,$29,$27,$25,$25,$27,$29
    dc.b $2C,$30,$34,$39,$3E,$42,$47,$4B,$4F,$52,$54,$55,$55,$55,$53,$51
    dc.b $4E,$4A,$46,$41,$3D,$38,$34,$30,$2C,$29,$28,$27,$27,$28,$2A,$2D
    dc.b $32,$37,$3D,$44,$4C,$54,$5C,$64,$6C,$73,$7A,$80,$85,$89,$8B,$8C
    dc.b $8C,$8A,$87,$83,$7D,$76,$6F,$66,$5D,$53,$49,$40,$36,$2D,$24,$1D
    dc.b $16,$10,$0B,$08,$06,$05,$05,$06,$08,$0A,$0E,$12,$16,$1A,$1E,$23
    dc.b $26,$29,$2C,$2D,$2E,$2E,$2E,$2C,$2A,$27,$24,$21,$1D,$19,$16,$13
    dc.b $10,$0F,$0E,$0E,$10,$13,$17,$1C,$23,$2C,$35,$40,$4C,$58,$66,$73
    dc.b $81,$8F,$9D,$AA,$B7,$C2,$CD,$D7,$DF,$E6,$EB,$F0,$F2,$F4,$F4,$F3
    dc.b $F2,$EF,$EC,$E8,$E4,$E1,$DD,$DA,$D7,$D5,$D3,$D2,$D2,$D3,$D5,$D7
    dc.b $DA,$DD,$E1,$E5,$EA,$EE,$F1,$F5,$F7,$F9,$FA,$FA,$F9,$F7,$F3,$EE
    dc.b $E8,$E2,$DA,$D1,$C8,$BE,$B4,$AB,$A1,$98,$8F,$87,$80,$7B,$76,$73
    dc.b $71,$71,$72,$75,$79,$7E,$83,$8A,$92,$9A,$A2,$AA,$B2,$BA,$C1,$C7
    dc.b $CC,$D1,$D4,$D7,$D8,$D8,$D7,$D5,$D3,$CF,$CC,$C7,$C3,$BE,$BA,$B6
    dc.b $B2,$AF,$AD,$AC,$AB,$AC,$AD,$AF,$B2,$B6,$BA,$BF,$C4,$C9,$CD,$D2
    dc.b $D6,$D9,$DB,$DD,$DD,$DB,$D9,$D5,$D0,$CA,$C2,$B9,$AF,$A5,$99,$8E
    dc.b $82,$76,$6A,$5F,$54,$4A,$41,$39,$33,$2E,$2A,$27,$26,$26,$27,$29
    dc.b $2C,$30,$35,$39,$3E,$43,$47,$4B,$4F,$52,$54,$55,$55,$55,$53,$51
    dc.b $4E,$4A,$46,$41,$3D,$38,$34,$2F,$2C,$29,$27,$26,$26,$27,$2A,$2D
    dc.b $31,$37,$3D,$44,$4B,$53,$5C,$64,$6B,$73,$7A,$7F,$84,$88,$8B,$8C
    dc.b $8C,$8A,$87,$82,$7D,$76,$6E,$65,$5C,$53,$49,$3F,$35,$2C,$24,$1C
    dc.b $15,$10,$0B,$08,$05,$04,$04,$05,$07,$0A,$0E,$12,$16,$1A,$1E,$23
    dc.b $26,$29,$2C,$2E,$2F,$2F,$2E,$2D,$2A,$28,$25,$21,$1D,$1A,$16,$13
    dc.b $11,$0F,$0E,$0F,$10,$13,$17,$1D,$24,$2C,$36,$41,$4C,$59,$66,$74
    dc.b $82,$90,$9D,$AB,$B7,$C3,$CE,$D7,$DF,$E6,$EC,$F0,$F3,$F4,$F5,$F4
    dc.b $F2,$EF,$EC,$E9,$E5,$E1,$DD,$DA,$D7,$D5,$D3,$D2,$D2,$D3,$D5,$D7
    dc.b $DA,$DD,$E1,$E5,$E9,$ED,$F1,$F4,$F7,$F9,$FA,$FA,$F9,$F6,$F3,$EE
    dc.b $E8,$E1,$D9,$D1,$C7,$BE,$B4,$AA,$A0,$97,$8E,$87,$80,$7A,$76,$72
    dc.b $71,$71,$72,$74,$78,$7D,$83,$8A,$91,$99,$A1,$A9,$B1,$B9,$C0,$C7
    dc.b $CC,$D1,$D4,$D6,$D8,$D8,$D7,$D5,$D3,$CF,$CB,$C7,$C3,$BE,$BA,$B6
    dc.b $B2,$AF,$AD,$AC,$AC,$AC,$AD,$B0,$B3,$B6,$BB,$BF,$C4,$C9,$CE,$D2
    dc.b $D6,$D9,$DC,$DD,$DD,$DC,$DA,$D6,$D1,$CA,$C2,$BA,$B0,$A5,$9A,$8E
    dc.b $82,$76,$6A,$5F,$54,$4B,$42,$3A,$33,$2E,$2A,$28,$26,$26,$28,$2A
    dc.b $2D,$31,$35,$3A,$3E,$43,$47,$4C,$4F,$52,$54,$55,$55,$55,$53,$51
    dc.b $4E,$4A,$46,$41,$3C,$38,$33,$2F,$2C,$29,$27,$26,$26,$27,$29,$2C
    dc.b $31,$36,$3C,$43,$4B,$53,$5B,$63,$6B,$72,$79,$7F,$84,$88,$8A,$8B
    dc.b $8B,$89,$86,$82,$7C,$75,$6D,$65,$5C,$52,$48,$3F,$35,$2C,$23,$1C
    dc.b $15,$0F,$0B,$07,$05,$04,$04,$05,$07,$0A,$0E,$12,$16,$1A,$1E,$23
    dc.b $26,$29,$2C,$2E,$2F,$2F,$2E,$2D,$2B,$28,$25,$21,$1E,$1A,$17,$14
    dc.b $11,$10,$0F,$0F,$11,$14,$18,$1E,$25,$2D,$37,$41,$4D,$5A,$67,$75
    ; WAV 02: SUPER SAW STACK (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)
    dc.b $80,$8B,$96,$A1,$AC,$B6,$C0,$C9,$D2,$DA,$E1,$E7,$ED,$F1,$F5,$F8
    dc.b $FA,$FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EC,$E8,$E5,$E1,$DE,$DA
    dc.b $D7,$D4,$D1,$CE,$CC,$CA,$C9,$C7,$C6,$C6,$C6,$C6,$C6,$C6,$C7,$C7
    dc.b $C8,$C9,$C9,$CA,$CB,$CB,$CB,$CB,$CB,$CB,$CA,$C9,$C8,$C7,$C6,$C4
    dc.b $C2,$C0,$BE,$BC,$BA,$B8,$B6,$B3,$B1,$AF,$AE,$AC,$AA,$A9,$A8,$A7
    dc.b $A6,$A5,$A5,$A5,$A5,$A4,$A4,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A4
    dc.b $A4,$A3,$A2,$A1,$A0,$9F,$9E,$9C,$9A,$99,$97,$95,$93,$91,$8F,$8E
    dc.b $8C,$8A,$89,$87,$86,$85,$84,$83,$82,$81,$81,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$7F,$7F,$7F,$7E,$7D,$7C,$7B,$7A,$79,$77,$76
    dc.b $74,$72,$71,$6F,$6D,$6B,$69,$67,$66,$64,$62,$61,$60,$5F,$5E,$5D
    dc.b $5C,$5C,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5C,$5C,$5B,$5B,$5B,$5A
    dc.b $5A,$59,$58,$57,$56,$54,$52,$50,$4F,$4D,$4A,$48,$46,$44,$42,$40
    dc.b $3E,$3C,$3A,$39,$38,$37,$36,$35,$35,$35,$35,$35,$35,$36,$37,$37
    dc.b $38,$39,$39,$3A,$3A,$3A,$3A,$3A,$39,$38,$37,$36,$34,$32,$2F,$2C
    dc.b $29,$26,$22,$1F,$1B,$18,$14,$11,$0E,$0B,$09,$07,$05,$05,$05,$05
    dc.b $06,$09,$0C,$0F,$14,$1A,$20,$27,$2F,$37,$40,$4A,$54,$5F,$6A,$75
    dc.b $80,$8B,$96,$A1,$AC,$B6,$BF,$C9,$D1,$D9,$E0,$E6,$EC,$F0,$F4,$F7
    dc.b $F9,$FB,$FB,$FB,$FA,$F9,$F7,$F5,$F2,$EF,$EC,$E8,$E5,$E1,$DE,$DA
    dc.b $D7,$D4,$D1,$CF,$CC,$CB,$C9,$C8,$C7,$C6,$C6,$C6,$C6,$C6,$C7,$C7
    dc.b $C8,$C9,$C9,$CA,$CA,$CB,$CB,$CB,$CB,$CB,$CA,$C9,$C8,$C7,$C5,$C4
    dc.b $C2,$C0,$BE,$BC,$BA,$B8,$B6,$B4,$B2,$B0,$AE,$AC,$AB,$A9,$A8,$A7
    dc.b $A6,$A6,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A4,$A4
    dc.b $A4,$A3,$A2,$A1,$A0,$9F,$9D,$9C,$9A,$99,$97,$95,$93,$91,$8F,$8E
    dc.b $8C,$8A,$89,$87,$86,$85,$84,$83,$82,$82,$81,$81,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$7F,$7F,$7E,$7E,$7D,$7C,$7B,$7A,$79,$77,$76
    dc.b $74,$72,$71,$6F,$6D,$6B,$69,$67,$66,$64,$63,$61,$60,$5F,$5E,$5D
    dc.b $5D,$5C,$5C,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5A
    dc.b $59,$59,$58,$57,$55,$54,$52,$50,$4E,$4C,$4A,$48,$46,$44,$42,$40
    dc.b $3E,$3C,$3B,$39,$38,$37,$36,$36,$35,$35,$35,$35,$36,$36,$37,$37
    dc.b $38,$39,$39,$39,$3A,$3A,$3A,$39,$39,$38,$36,$35,$33,$31,$2E,$2C
    dc.b $29,$25,$22,$1F,$1B,$18,$15,$11,$0F,$0C,$0A,$08,$07,$06,$06,$07
    dc.b $08,$0B,$0E,$11,$16,$1C,$22,$29,$30,$39,$42,$4B,$55,$60,$6A,$75
    dc.b $80,$8B,$96,$A0,$AB,$B5,$BE,$C7,$CF,$D7,$DE,$E4,$EA,$EE,$F2,$F5
    dc.b $F7,$F9,$FA,$FA,$F9,$F8,$F6,$F4,$F1,$EE,$EB,$E8,$E5,$E1,$DE,$DB
    dc.b $D8,$D5,$D2,$CF,$CD,$CB,$CA,$C9,$C8,$C7,$C7,$C6,$C6,$C7,$C7,$C8
    dc.b $C8,$C9,$C9,$CA,$CA,$CA,$CB,$CB,$CA,$CA,$C9,$C9,$C8,$C6,$C5,$C3
    dc.b $C2,$C0,$BE,$BC,$BA,$B8,$B6,$B4,$B2,$B0,$AE,$AD,$AB,$AA,$A9,$A8
    dc.b $A7,$A6,$A6,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A4,$A4,$A4
    dc.b $A3,$A2,$A2,$A1,$A0,$9E,$9D,$9C,$9A,$98,$97,$95,$93,$91,$90,$8E
    dc.b $8C,$8B,$89,$88,$86,$85,$84,$83,$83,$82,$81,$81,$81,$80,$80,$80
    dc.b $80,$80,$80,$80,$7F,$7F,$7F,$7E,$7D,$7D,$7C,$7B,$7A,$78,$77,$75
    dc.b $74,$72,$70,$6F,$6D,$6B,$69,$68,$66,$64,$63,$62,$60,$5F,$5E,$5E
    dc.b $5D,$5C,$5C,$5C,$5C,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5A,$5A
    dc.b $59,$58,$57,$56,$55,$53,$52,$50,$4E,$4C,$4A,$48,$46,$44,$42,$40
    dc.b $3F,$3D,$3B,$3A,$39,$38,$37,$37,$36,$36,$36,$36,$36,$37,$37,$37
    dc.b $38,$38,$39,$39,$39,$39,$39,$38,$38,$37,$35,$34,$32,$30,$2D,$2B
    dc.b $28,$25,$22,$1F,$1B,$18,$15,$12,$10,$0D,$0C,$0A,$09,$09,$09,$0A
    dc.b $0B,$0E,$11,$15,$19,$1F,$25,$2C,$33,$3B,$44,$4D,$57,$61,$6B,$75
    dc.b $80,$8B,$95,$9F,$A9,$B3,$BC,$C5,$CD,$D4,$DB,$E1,$E6,$EB,$EF,$F2
    dc.b $F4,$F6,$F7,$F7,$F6,$F6,$F4,$F2,$F0,$ED,$EB,$E8,$E5,$E1,$DE,$DB
    dc.b $D8,$D6,$D3,$D1,$CF,$CD,$CB,$CA,$C9,$C8,$C8,$C7,$C7,$C7,$C8,$C8
    dc.b $C8,$C9,$C9,$C9,$CA,$CA,$CA,$CA,$C9,$C9,$C8,$C8,$C7,$C6,$C4,$C3
    dc.b $C1,$BF,$BE,$BC,$BA,$B8,$B6,$B4,$B2,$B0,$AF,$AD,$AC,$AB,$A9,$A8
    dc.b $A8,$A7,$A6,$A6,$A5,$A5,$A5,$A5,$A5,$A5,$A4,$A4,$A4,$A4,$A4,$A3
    dc.b $A2,$A2,$A1,$A0,$9F,$9E,$9D,$9B,$9A,$98,$96,$95,$93,$91,$90,$8E
    dc.b $8D,$8B,$8A,$88,$87,$86,$85,$84,$83,$82,$82,$81,$81,$81,$80,$80
    dc.b $80,$80,$80,$7F,$7F,$7F,$7E,$7D,$7D,$7C,$7B,$7A,$79,$78,$76,$75
    dc.b $73,$72,$70,$6F,$6D,$6B,$6A,$68,$66,$65,$64,$62,$61,$60,$5F,$5E
    dc.b $5E,$5D,$5D,$5C,$5C,$5C,$5C,$5B,$5B,$5B,$5B,$5B,$5A,$5A,$59,$59
    dc.b $58,$57,$56,$55,$54,$52,$51,$4F,$4E,$4C,$4A,$48,$46,$44,$43,$41
    dc.b $3F,$3E,$3C,$3B,$3A,$39,$38,$38,$37,$37,$37,$37,$37,$37,$37,$37
    dc.b $38,$38,$38,$38,$38,$38,$38,$37,$36,$35,$34,$32,$30,$2E,$2C,$2A
    dc.b $27,$24,$21,$1F,$1C,$19,$16,$14,$11,$10,$0E,$0D,$0C,$0C,$0D,$0E
    dc.b $10,$12,$15,$19,$1E,$23,$29,$2F,$37,$3F,$47,$50,$59,$62,$6C,$76
    ; WAV 03: VOX FORMANT AAH (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)
    dc.b $80,$8C,$97,$A3,$AE,$B9,$C3,$CC,$D5,$DD,$E4,$EA,$EF,$F4,$F7,$FA
    dc.b $FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EB,$E7,$E3,$DF,$DC,$D8,$D5
    dc.b $D2,$CF,$CD,$CA,$C9,$C8,$C7,$C6,$C6,$C6,$C7,$C7,$C8,$C9,$CA,$CB
    dc.b $CC,$CD,$CE,$CF,$CF,$CF,$CF,$CF,$CF,$CE,$CD,$CC,$CA,$C9,$C7,$C5
    dc.b $C3,$C1,$BF,$BD,$BB,$B9,$B8,$B6,$B5,$B4,$B3,$B2,$B1,$B1,$B0,$B0
    dc.b $B0,$B0,$AF,$AF,$AE,$AD,$AC,$AB,$AA,$A7,$A5,$A2,$9F,$9B,$97,$92
    dc.b $8D,$88,$82,$7C,$76,$6F,$69,$62,$5C,$56,$50,$4B,$46,$41,$3D,$3A
    dc.b $38,$37,$36,$36,$38,$3A,$3D,$41,$45,$4B,$51,$58,$5F,$67,$6F,$77
    dc.b $80,$89,$91,$99,$A1,$A8,$AF,$B5,$BB,$BF,$C3,$C6,$C8,$CA,$CA,$C9
    dc.b $C8,$C6,$C3,$BF,$BA,$B5,$B0,$AA,$A4,$9E,$97,$91,$8A,$84,$7E,$78
    dc.b $73,$6E,$69,$65,$61,$5E,$5B,$59,$56,$55,$54,$53,$52,$51,$51,$50
    dc.b $50,$50,$50,$4F,$4F,$4E,$4D,$4C,$4B,$4A,$48,$47,$45,$43,$41,$3F
    dc.b $3D,$3B,$39,$37,$36,$34,$33,$32,$31,$31,$31,$31,$31,$31,$32,$33
    dc.b $34,$35,$36,$37,$38,$39,$39,$3A,$3A,$3A,$39,$38,$37,$36,$33,$31
    dc.b $2E,$2B,$28,$24,$21,$1D,$19,$15,$11,$0E,$0B,$08,$06,$05,$04,$04
    dc.b $05,$06,$09,$0C,$11,$16,$1C,$23,$2B,$34,$3D,$47,$52,$5D,$69,$74
    dc.b $80,$8C,$97,$A3,$AE,$B9,$C3,$CC,$D5,$DD,$E4,$EA,$EF,$F4,$F7,$FA
    dc.b $FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EB,$E7,$E3,$DF,$DC,$D8,$D5
    dc.b $D2,$CF,$CD,$CA,$C9,$C8,$C7,$C6,$C6,$C6,$C7,$C7,$C8,$C9,$CA,$CB
    dc.b $CC,$CD,$CE,$CF,$CF,$CF,$CF,$CF,$CF,$CE,$CD,$CC,$CA,$C9,$C7,$C5
    dc.b $C3,$C1,$BF,$BD,$BB,$B9,$B8,$B6,$B5,$B4,$B3,$B2,$B1,$B1,$B0,$B0
    dc.b $B0,$B0,$AF,$AF,$AE,$AD,$AC,$AB,$AA,$A7,$A5,$A2,$9F,$9B,$97,$92
    dc.b $8D,$88,$82,$7C,$76,$6F,$69,$62,$5C,$56,$50,$4B,$46,$41,$3D,$3A
    dc.b $38,$37,$36,$36,$38,$3A,$3D,$41,$45,$4B,$51,$58,$5F,$67,$6F,$77
    dc.b $80,$89,$91,$99,$A1,$A8,$AF,$B5,$BB,$BF,$C3,$C6,$C8,$CA,$CA,$C9
    dc.b $C8,$C6,$C3,$BF,$BA,$B5,$B0,$AA,$A4,$9E,$97,$91,$8A,$84,$7E,$78
    dc.b $73,$6E,$69,$65,$61,$5E,$5B,$59,$56,$55,$54,$53,$52,$51,$51,$50
    dc.b $50,$50,$50,$4F,$4F,$4E,$4D,$4C,$4B,$4A,$48,$47,$45,$43,$41,$3F
    dc.b $3D,$3B,$39,$37,$36,$34,$33,$32,$31,$31,$31,$31,$31,$31,$32,$33
    dc.b $34,$35,$36,$37,$38,$39,$39,$3A,$3A,$3A,$39,$38,$37,$36,$33,$31
    dc.b $2E,$2B,$28,$24,$21,$1D,$19,$15,$11,$0E,$0B,$08,$06,$05,$04,$04
    dc.b $05,$06,$09,$0C,$11,$16,$1C,$23,$2B,$34,$3D,$47,$52,$5D,$69,$74
    dc.b $80,$8C,$97,$A3,$AE,$B9,$C3,$CC,$D5,$DD,$E4,$EA,$EF,$F4,$F7,$FA
    dc.b $FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EB,$E7,$E3,$DF,$DC,$D8,$D5
    dc.b $D2,$CF,$CD,$CA,$C9,$C8,$C7,$C6,$C6,$C6,$C7,$C7,$C8,$C9,$CA,$CB
    dc.b $CC,$CD,$CE,$CF,$CF,$CF,$CF,$CF,$CF,$CE,$CD,$CC,$CA,$C9,$C7,$C5
    dc.b $C3,$C1,$BF,$BD,$BB,$B9,$B8,$B6,$B5,$B4,$B3,$B2,$B1,$B1,$B0,$B0
    dc.b $B0,$B0,$AF,$AF,$AE,$AD,$AC,$AB,$AA,$A7,$A5,$A2,$9F,$9B,$97,$92
    dc.b $8D,$88,$82,$7C,$76,$6F,$69,$62,$5C,$56,$50,$4B,$46,$41,$3D,$3A
    dc.b $38,$37,$36,$36,$38,$3A,$3D,$41,$45,$4B,$51,$58,$5F,$67,$6F,$77
    dc.b $80,$89,$91,$99,$A1,$A8,$AF,$B5,$BB,$BF,$C3,$C6,$C8,$CA,$CA,$C9
    dc.b $C8,$C6,$C3,$BF,$BA,$B5,$B0,$AA,$A4,$9E,$97,$91,$8A,$84,$7E,$78
    dc.b $73,$6E,$69,$65,$61,$5E,$5B,$59,$56,$55,$54,$53,$52,$51,$51,$50
    dc.b $50,$50,$50,$4F,$4F,$4E,$4D,$4C,$4B,$4A,$48,$47,$45,$43,$41,$3F
    dc.b $3D,$3B,$39,$37,$36,$34,$33,$32,$31,$31,$31,$31,$31,$31,$32,$33
    dc.b $34,$35,$36,$37,$38,$39,$39,$3A,$3A,$3A,$39,$38,$37,$36,$33,$31
    dc.b $2E,$2B,$28,$24,$21,$1D,$19,$15,$11,$0E,$0B,$08,$06,$05,$04,$04
    dc.b $05,$06,$09,$0C,$11,$16,$1C,$23,$2B,$34,$3D,$47,$52,$5D,$69,$74
    dc.b $80,$8C,$97,$A3,$AE,$B9,$C3,$CC,$D5,$DD,$E4,$EA,$EF,$F4,$F7,$FA
    dc.b $FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EB,$E7,$E3,$DF,$DC,$D8,$D5
    dc.b $D2,$CF,$CD,$CA,$C9,$C8,$C7,$C6,$C6,$C6,$C7,$C7,$C8,$C9,$CA,$CB
    dc.b $CC,$CD,$CE,$CF,$CF,$CF,$CF,$CF,$CF,$CE,$CD,$CC,$CA,$C9,$C7,$C5
    dc.b $C3,$C1,$BF,$BD,$BB,$B9,$B8,$B6,$B5,$B4,$B3,$B2,$B1,$B1,$B0,$B0
    dc.b $B0,$B0,$AF,$AF,$AE,$AD,$AC,$AB,$AA,$A7,$A5,$A2,$9F,$9B,$97,$92
    dc.b $8D,$88,$82,$7C,$76,$6F,$69,$62,$5C,$56,$50,$4B,$46,$41,$3D,$3A
    dc.b $38,$37,$36,$36,$38,$3A,$3D,$41,$45,$4B,$51,$58,$5F,$67,$6F,$77
    dc.b $80,$89,$91,$99,$A1,$A8,$AF,$B5,$BB,$BF,$C3,$C6,$C8,$CA,$CA,$C9
    dc.b $C8,$C6,$C3,$BF,$BA,$B5,$B0,$AA,$A4,$9E,$97,$91,$8A,$84,$7E,$78
    dc.b $73,$6E,$69,$65,$61,$5E,$5B,$59,$56,$55,$54,$53,$52,$51,$51,$50
    dc.b $50,$50,$50,$4F,$4F,$4E,$4D,$4C,$4B,$4A,$48,$47,$45,$43,$41,$3F
    dc.b $3D,$3B,$39,$37,$36,$34,$33,$32,$31,$31,$31,$31,$31,$31,$32,$33
    dc.b $34,$35,$36,$37,$38,$39,$39,$3A,$3A,$3A,$39,$38,$37,$36,$33,$31
    dc.b $2E,$2B,$28,$24,$21,$1D,$19,$15,$11,$0E,$0B,$08,$06,$05,$04,$04
    dc.b $05,$06,$09,$0C,$11,$16,$1C,$23,$2B,$34,$3D,$47,$52,$5D,$69,$74
    ; WAV 04: ANALOG PWM LEAD (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)
    dc.b $DC,$DD,$DD,$DE,$DF,$E0,$E1,$E1,$E2,$E3,$E4,$E4,$E5,$E6,$E7,$E7
    dc.b $E8,$E9,$EA,$EA,$EB,$EC,$EC,$ED,$EE,$EE,$EF,$F0,$F0,$F1,$F1,$F2
    dc.b $F3,$F3,$F4,$F4,$F5,$F5,$F6,$F6,$F7,$F7,$F7,$F8,$F8,$F9,$F9,$F9
    dc.b $FA,$FA,$FA,$FA,$FB,$FB,$FB,$FB,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FB,$FB,$FB,$FA,$FA,$FA
    dc.b $FA,$F9,$F9,$F9,$F8,$F8,$F7,$F7,$F7,$F6,$F6,$F5,$F5,$F4,$F4,$F3
    dc.b $F3,$F2,$F1,$F1,$F0,$F0,$EF,$EE,$EE,$ED,$EC,$EC,$EB,$EA,$EA,$E9
    dc.b $E8,$E7,$2F,$2E,$2D,$2D,$2C,$2B,$2A,$2A,$29,$28,$27,$27,$26,$25
    dc.b $24,$23,$23,$22,$21,$20,$1F,$1F,$1E,$1D,$1C,$1C,$1B,$1A,$19,$19
    dc.b $18,$17,$16,$16,$15,$14,$14,$13,$12,$12,$11,$10,$10,$0F,$0F,$0E
    dc.b $0D,$0D,$0C,$0C,$0B,$0B,$0A,$0A,$09,$09,$09,$08,$08,$07,$07,$07
    dc.b $06,$06,$06,$06,$05,$05,$05,$05,$05,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$05,$05,$05,$05,$05,$06,$06,$06
    dc.b $06,$07,$07,$07,$08,$08,$09,$09,$09,$0A,$0A,$0B,$0B,$0C,$0C,$0D
    dc.b $0D,$0E,$0F,$0F,$10,$10,$11,$12,$12,$13,$14,$14,$15,$16,$16,$17
    dc.b $18,$19,$19,$1A,$1B,$1C,$1C,$1D,$1E,$1F,$1F,$20,$21,$22,$23,$23
    dc.b $DC,$DD,$DD,$DE,$DF,$E0,$E1,$E1,$E2,$E3,$E4,$E4,$E5,$E6,$E7,$E7
    dc.b $E8,$E9,$EA,$EA,$EB,$EC,$EC,$ED,$EE,$EE,$EF,$F0,$F0,$F1,$F1,$F2
    dc.b $F3,$F3,$F4,$F4,$F5,$F5,$F6,$F6,$F7,$F7,$F7,$F8,$F8,$F9,$F9,$F9
    dc.b $FA,$FA,$FA,$FA,$FB,$FB,$FB,$FB,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FB,$FB,$FB,$FA,$FA,$FA
    dc.b $FA,$F9,$F9,$F9,$F8,$F8,$F7,$F7,$F7,$F6,$F6,$F5,$F5,$F4,$F4,$F3
    dc.b $F3,$F2,$F1,$F1,$F0,$F0,$EF,$EE,$EE,$ED,$EC,$EC,$EB,$EA,$EA,$E9
    dc.b $E8,$E7,$E7,$E6,$E5,$2D,$2C,$2B,$2A,$2A,$29,$28,$27,$27,$26,$25
    dc.b $24,$23,$23,$22,$21,$20,$1F,$1F,$1E,$1D,$1C,$1C,$1B,$1A,$19,$19
    dc.b $18,$17,$16,$16,$15,$14,$14,$13,$12,$12,$11,$10,$10,$0F,$0F,$0E
    dc.b $0D,$0D,$0C,$0C,$0B,$0B,$0A,$0A,$09,$09,$09,$08,$08,$07,$07,$07
    dc.b $06,$06,$06,$06,$05,$05,$05,$05,$05,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$05,$05,$05,$05,$05,$06,$06,$06
    dc.b $06,$07,$07,$07,$08,$08,$09,$09,$09,$0A,$0A,$0B,$0B,$0C,$0C,$0D
    dc.b $0D,$0E,$0F,$0F,$10,$10,$11,$12,$12,$13,$14,$14,$15,$16,$16,$17
    dc.b $18,$19,$19,$1A,$1B,$1C,$1C,$1D,$1E,$1F,$1F,$20,$21,$22,$23,$23
    dc.b $DC,$DD,$DD,$DE,$DF,$E0,$E1,$E1,$E2,$E3,$E4,$E4,$E5,$E6,$E7,$E7
    dc.b $E8,$E9,$EA,$EA,$EB,$EC,$EC,$ED,$EE,$EE,$EF,$F0,$F0,$F1,$F1,$F2
    dc.b $F3,$F3,$F4,$F4,$F5,$F5,$F6,$F6,$F7,$F7,$F7,$F8,$F8,$F9,$F9,$F9
    dc.b $FA,$FA,$FA,$FA,$FB,$FB,$FB,$FB,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FB,$FB,$FB,$FA,$FA,$FA
    dc.b $FA,$F9,$F9,$F9,$F8,$F8,$40,$3F,$3F,$3E,$3E,$3D,$3D,$3C,$3C,$3B
    dc.b $3B,$3A,$3A,$39,$39,$38,$37,$37,$36,$35,$35,$34,$33,$33,$32,$31
    dc.b $30,$30,$2F,$2E,$2D,$2D,$2C,$2B,$2A,$2A,$29,$28,$27,$27,$26,$25
    dc.b $24,$23,$23,$22,$21,$20,$1F,$1F,$1E,$1D,$1C,$1C,$1B,$1A,$19,$19
    dc.b $18,$17,$16,$16,$15,$14,$14,$13,$12,$12,$11,$10,$10,$0F,$0F,$0E
    dc.b $0D,$0D,$0C,$0C,$0B,$0B,$0A,$0A,$09,$09,$09,$08,$08,$07,$07,$07
    dc.b $06,$06,$06,$06,$05,$05,$05,$05,$05,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$05,$05,$05,$05,$05,$06,$06,$06
    dc.b $06,$07,$07,$07,$08,$08,$09,$09,$09,$0A,$0A,$0B,$0B,$0C,$0C,$0D
    dc.b $0D,$0E,$0F,$0F,$10,$10,$11,$12,$12,$13,$14,$14,$15,$16,$16,$17
    dc.b $18,$19,$19,$1A,$1B,$1C,$1C,$1D,$1E,$1F,$1F,$20,$21,$22,$23,$23
    dc.b $DC,$DD,$DD,$DE,$DF,$E0,$E1,$E1,$E2,$E3,$E4,$E4,$E5,$E6,$E7,$E7
    dc.b $E8,$E9,$EA,$EA,$EB,$EC,$EC,$ED,$EE,$EE,$EF,$F0,$F0,$F1,$F1,$F2
    dc.b $F3,$F3,$F4,$F4,$F5,$F5,$F6,$F6,$F7,$F7,$F7,$F8,$F8,$F9,$F9,$F9
    dc.b $FA,$FA,$FA,$FA,$FB,$FB,$FB,$FB,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FB,$FB,$43,$43,$42,$42
    dc.b $42,$42,$41,$41,$41,$40,$40,$3F,$3F,$3E,$3E,$3D,$3D,$3C,$3C,$3B
    dc.b $3B,$3A,$3A,$39,$39,$38,$37,$37,$36,$35,$35,$34,$33,$33,$32,$31
    dc.b $30,$30,$2F,$2E,$2D,$2D,$2C,$2B,$2A,$2A,$29,$28,$27,$27,$26,$25
    dc.b $24,$23,$23,$22,$21,$20,$1F,$1F,$1E,$1D,$1C,$1C,$1B,$1A,$19,$19
    dc.b $18,$17,$16,$16,$15,$14,$14,$13,$12,$12,$11,$10,$10,$0F,$0F,$0E
    dc.b $0D,$0D,$0C,$0C,$0B,$0B,$0A,$0A,$09,$09,$09,$08,$08,$07,$07,$07
    dc.b $06,$06,$06,$06,$05,$05,$05,$05,$05,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$05,$05,$05,$05,$05,$06,$06,$06
    dc.b $06,$07,$07,$07,$08,$08,$09,$09,$09,$0A,$0A,$0B,$0B,$0C,$0C,$0D
    dc.b $0D,$0E,$0F,$0F,$10,$10,$11,$12,$12,$13,$14,$14,$15,$16,$16,$17
    dc.b $18,$19,$19,$1A,$1B,$1C,$1C,$1D,$1E,$1F,$1F,$20,$21,$22,$23,$23
    ; WAV 05: ORCHESTRA HIT (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)
    dc.b $80,$88,$90,$98,$A0,$A7,$AF,$B6,$BD,$C4,$CA,$D0,$D6,$DC,$E1,$E5
    dc.b $E9,$ED,$F1,$F4,$F6,$F8,$FA,$FB,$FC,$FC,$FC,$FC,$FB,$FA,$F8,$F7
    dc.b $F5,$F2,$F0,$ED,$EA,$E7,$E4,$E1,$DE,$DB,$D7,$D4,$D1,$CE,$CB,$C8
    dc.b $C5,$C2,$C0,$BD,$BB,$B9,$B7,$B5,$B4,$B2,$B1,$B0,$AF,$AE,$AD,$AC
    dc.b $AC,$AB,$AB,$AB,$AA,$AA,$AA,$AA,$A9,$A9,$A9,$A8,$A8,$A7,$A6,$A5
    dc.b $A5,$A3,$A2,$A1,$A0,$9E,$9C,$9A,$99,$97,$94,$92,$90,$8D,$8B,$88
    dc.b $86,$83,$80,$7E,$7B,$79,$76,$74,$71,$6F,$6D,$6A,$68,$66,$65,$63
    dc.b $61,$60,$5F,$5E,$5D,$5C,$5C,$5B,$5B,$5A,$5A,$5A,$5A,$5B,$5B,$5B
    dc.b $5C,$5C,$5D,$5D,$5E,$5E,$5F,$5F,$60,$60,$61,$61,$62,$62,$62,$62
    dc.b $62,$62,$62,$62,$62,$62,$61,$61,$61,$61,$60,$60,$60,$5F,$5F,$5F
    dc.b $5F,$5E,$5E,$5E,$5F,$5F,$5F,$60,$60,$61,$62,$63,$64,$65,$67,$68
    dc.b $6A,$6B,$6D,$6F,$71,$73,$75,$77,$79,$7B,$7D,$7F,$81,$83,$84,$86
    dc.b $88,$89,$8A,$8B,$8C,$8C,$8D,$8D,$8C,$8C,$8B,$8A,$89,$88,$86,$84
    dc.b $82,$80,$7D,$7A,$77,$74,$71,$6E,$6A,$67,$63,$60,$5C,$58,$55,$52
    dc.b $4E,$4B,$49,$46,$43,$41,$3F,$3E,$3C,$3B,$3B,$3B,$3B,$3B,$3C,$3D
    dc.b $3F,$41,$43,$46,$49,$4C,$50,$54,$58,$5C,$61,$66,$6B,$70,$75,$7B
    dc.b $80,$85,$8B,$90,$95,$9A,$9F,$A4,$A8,$AC,$B0,$B4,$B7,$BA,$BD,$BF
    dc.b $C1,$C3,$C4,$C5,$C5,$C5,$C5,$C5,$C4,$C2,$C1,$BF,$BD,$BA,$B7,$B5
    dc.b $B2,$AE,$AB,$A8,$A4,$A0,$9D,$99,$96,$92,$8F,$8C,$89,$86,$83,$80
    dc.b $7E,$7C,$7A,$78,$77,$76,$75,$74,$74,$73,$73,$74,$74,$75,$76,$77
    dc.b $78,$7A,$7C,$7D,$7F,$81,$83,$85,$87,$89,$8B,$8D,$8F,$91,$93,$95
    dc.b $96,$98,$99,$9B,$9C,$9D,$9E,$9F,$A0,$A0,$A1,$A1,$A1,$A2,$A2,$A2
    dc.b $A1,$A1,$A1,$A1,$A0,$A0,$A0,$9F,$9F,$9F,$9F,$9E,$9E,$9E,$9E,$9E
    dc.b $9E,$9E,$9E,$9E,$9E,$9F,$9F,$A0,$A0,$A1,$A1,$A2,$A2,$A3,$A3,$A4
    dc.b $A4,$A5,$A5,$A5,$A6,$A6,$A6,$A6,$A5,$A5,$A4,$A4,$A3,$A2,$A1,$A0
    dc.b $9F,$9D,$9B,$9A,$98,$96,$93,$91,$8F,$8C,$8A,$87,$85,$82,$80,$7D
    dc.b $7A,$78,$75,$73,$70,$6E,$6C,$69,$67,$66,$64,$62,$60,$5F,$5E,$5D
    dc.b $5B,$5B,$5A,$59,$58,$58,$57,$57,$57,$56,$56,$56,$56,$55,$55,$55
    dc.b $54,$54,$53,$52,$51,$50,$4F,$4E,$4C,$4B,$49,$47,$45,$43,$40,$3E
    dc.b $3B,$38,$35,$32,$2F,$2C,$29,$25,$22,$1F,$1C,$19,$16,$13,$10,$0E
    dc.b $0B,$09,$08,$06,$05,$04,$04,$04,$04,$05,$06,$08,$0A,$0C,$0F,$13
    dc.b $17,$1B,$1F,$24,$2A,$30,$36,$3C,$43,$4A,$51,$59,$60,$68,$70,$78
    dc.b $80,$88,$90,$98,$A0,$A7,$AF,$B6,$BD,$C4,$CA,$D0,$D6,$DC,$E1,$E5
    dc.b $E9,$ED,$F1,$F4,$F6,$F8,$FA,$FB,$FC,$FC,$FC,$FC,$FB,$FA,$F8,$F7
    dc.b $F5,$F2,$F0,$ED,$EA,$E7,$E4,$E1,$DE,$DB,$D7,$D4,$D1,$CE,$CB,$C8
    dc.b $C5,$C2,$C0,$BD,$BB,$B9,$B7,$B5,$B4,$B2,$B1,$B0,$AF,$AE,$AD,$AC
    dc.b $AC,$AB,$AB,$AB,$AA,$AA,$AA,$AA,$A9,$A9,$A9,$A8,$A8,$A7,$A6,$A5
    dc.b $A5,$A3,$A2,$A1,$A0,$9E,$9C,$9A,$99,$97,$94,$92,$90,$8D,$8B,$88
    dc.b $86,$83,$80,$7E,$7B,$79,$76,$74,$71,$6F,$6D,$6A,$68,$66,$65,$63
    dc.b $61,$60,$5F,$5E,$5D,$5C,$5C,$5B,$5B,$5A,$5A,$5A,$5A,$5B,$5B,$5B
    dc.b $5C,$5C,$5D,$5D,$5E,$5E,$5F,$5F,$60,$60,$61,$61,$62,$62,$62,$62
    dc.b $62,$62,$62,$62,$62,$62,$61,$61,$61,$61,$60,$60,$60,$5F,$5F,$5F
    dc.b $5F,$5E,$5E,$5E,$5F,$5F,$5F,$60,$60,$61,$62,$63,$64,$65,$67,$68
    dc.b $6A,$6B,$6D,$6F,$71,$73,$75,$77,$79,$7B,$7D,$7F,$81,$83,$84,$86
    dc.b $88,$89,$8A,$8B,$8C,$8C,$8D,$8D,$8C,$8C,$8B,$8A,$89,$88,$86,$84
    dc.b $82,$80,$7D,$7A,$77,$74,$71,$6E,$6A,$67,$63,$60,$5C,$58,$55,$52
    dc.b $4E,$4B,$49,$46,$43,$41,$3F,$3E,$3C,$3B,$3B,$3B,$3B,$3B,$3C,$3D
    dc.b $3F,$41,$43,$46,$49,$4C,$50,$54,$58,$5C,$61,$66,$6B,$70,$75,$7B
    dc.b $80,$85,$8B,$90,$95,$9A,$9F,$A4,$A8,$AC,$B0,$B4,$B7,$BA,$BD,$BF
    dc.b $C1,$C3,$C4,$C5,$C5,$C5,$C5,$C5,$C4,$C2,$C1,$BF,$BD,$BA,$B7,$B5
    dc.b $B2,$AE,$AB,$A8,$A4,$A0,$9D,$99,$96,$92,$8F,$8C,$89,$86,$83,$80
    dc.b $7E,$7C,$7A,$78,$77,$76,$75,$74,$74,$73,$73,$74,$74,$75,$76,$77
    dc.b $78,$7A,$7C,$7D,$7F,$81,$83,$85,$87,$89,$8B,$8D,$8F,$91,$93,$95
    dc.b $96,$98,$99,$9B,$9C,$9D,$9E,$9F,$A0,$A0,$A1,$A1,$A1,$A2,$A2,$A2
    dc.b $A1,$A1,$A1,$A1,$A0,$A0,$A0,$9F,$9F,$9F,$9F,$9E,$9E,$9E,$9E,$9E
    dc.b $9E,$9E,$9E,$9E,$9E,$9F,$9F,$A0,$A0,$A1,$A1,$A2,$A2,$A3,$A3,$A4
    dc.b $A4,$A5,$A5,$A5,$A6,$A6,$A6,$A6,$A5,$A5,$A4,$A4,$A3,$A2,$A1,$A0
    dc.b $9F,$9D,$9B,$9A,$98,$96,$93,$91,$8F,$8C,$8A,$87,$85,$82,$80,$7D
    dc.b $7A,$78,$75,$73,$70,$6E,$6C,$69,$67,$66,$64,$62,$60,$5F,$5E,$5D
    dc.b $5B,$5B,$5A,$59,$58,$58,$57,$57,$57,$56,$56,$56,$56,$55,$55,$55
    dc.b $54,$54,$53,$52,$51,$50,$4F,$4E,$4C,$4B,$49,$47,$45,$43,$40,$3E
    dc.b $3B,$38,$35,$32,$2F,$2C,$29,$25,$22,$1F,$1C,$19,$16,$13,$10,$0E
    dc.b $0B,$09,$08,$06,$05,$04,$04,$04,$04,$05,$06,$08,$0A,$0C,$0F,$13
    dc.b $17,$1B,$1F,$24,$2A,$30,$36,$3C,$43,$4A,$51,$59,$60,$68,$70,$78
    ; WAV 06: FM METALLIC CLAV (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)
    dc.b $80,$90,$A1,$B0,$BE,$CB,$D6,$DF,$E6,$EB,$EE,$EF,$EE,$EC,$E8,$E2
    dc.b $DC,$D5,$CE,$C7,$C0,$B9,$B3,$AD,$A9,$A5,$A2,$A0,$9E,$9D,$9D,$9C
    dc.b $9C,$9C,$9C,$9B,$9A,$99,$98,$96,$95,$93,$91,$90,$8F,$8F,$90,$91
    dc.b $93,$96,$9A,$9E,$A3,$A9,$B0,$B6,$BD,$C3,$C9,$CE,$D3,$D6,$D9,$DA
    dc.b $DA,$D9,$D7,$D4,$D1,$CD,$C9,$C5,$C1,$BD,$BB,$B9,$B9,$B9,$BB,$BF
    dc.b $C3,$C8,$CE,$D5,$DC,$E3,$EA,$F0,$F5,$F9,$FB,$FC,$FB,$F8,$F3,$EC
    dc.b $E3,$D9,$CE,$C1,$B4,$A6,$99,$8B,$7F,$73,$68,$5F,$57,$51,$4C,$49
    dc.b $48,$47,$49,$4B,$4E,$52,$56,$5B,$5F,$64,$68,$6D,$71,$75,$79,$7C
    dc.b $80,$84,$87,$8B,$8F,$93,$98,$9C,$A1,$A5,$AA,$AE,$B2,$B5,$B7,$B9
    dc.b $B8,$B7,$B4,$AF,$A9,$A1,$98,$8D,$81,$75,$67,$5A,$4C,$3F,$32,$27
    dc.b $1D,$14,$0D,$08,$05,$04,$05,$07,$0B,$10,$16,$1D,$24,$2B,$32,$38
    dc.b $3D,$41,$45,$47,$47,$47,$45,$43,$3F,$3B,$37,$33,$2F,$2C,$29,$27
    dc.b $26,$26,$27,$2A,$2D,$32,$37,$3D,$43,$4A,$50,$57,$5D,$62,$66,$6A
    dc.b $6D,$6F,$70,$71,$71,$70,$6F,$6D,$6B,$6A,$68,$67,$66,$65,$64,$64
    dc.b $64,$64,$63,$63,$62,$60,$5E,$5B,$57,$53,$4D,$47,$40,$39,$32,$2B
    dc.b $24,$1E,$18,$14,$12,$11,$12,$15,$1A,$21,$2A,$35,$42,$50,$5F,$70
    dc.b $80,$90,$A1,$B0,$BE,$CB,$D6,$DF,$E6,$EB,$EE,$EF,$EE,$EC,$E8,$E2
    dc.b $DC,$D5,$CE,$C7,$C0,$B9,$B3,$AD,$A9,$A5,$A2,$A0,$9E,$9D,$9D,$9C
    dc.b $9C,$9C,$9C,$9B,$9A,$99,$98,$96,$95,$93,$91,$90,$8F,$8F,$90,$91
    dc.b $93,$96,$9A,$9E,$A3,$A9,$B0,$B6,$BD,$C3,$C9,$CE,$D3,$D6,$D9,$DA
    dc.b $DA,$D9,$D7,$D4,$D1,$CD,$C9,$C5,$C1,$BD,$BB,$B9,$B9,$B9,$BB,$BF
    dc.b $C3,$C8,$CE,$D5,$DC,$E3,$EA,$F0,$F5,$F9,$FB,$FC,$FB,$F8,$F3,$EC
    dc.b $E3,$D9,$CE,$C1,$B4,$A6,$99,$8B,$7F,$73,$68,$5F,$57,$51,$4C,$49
    dc.b $48,$47,$49,$4B,$4E,$52,$56,$5B,$5F,$64,$68,$6D,$71,$75,$79,$7C
    dc.b $80,$84,$87,$8B,$8F,$93,$98,$9C,$A1,$A5,$AA,$AE,$B2,$B5,$B7,$B9
    dc.b $B8,$B7,$B4,$AF,$A9,$A1,$98,$8D,$81,$75,$67,$5A,$4C,$3F,$32,$27
    dc.b $1D,$14,$0D,$08,$05,$04,$05,$07,$0B,$10,$16,$1D,$24,$2B,$32,$38
    dc.b $3D,$41,$45,$47,$47,$47,$45,$43,$3F,$3B,$37,$33,$2F,$2C,$29,$27
    dc.b $26,$26,$27,$2A,$2D,$32,$37,$3D,$43,$4A,$50,$57,$5D,$62,$66,$6A
    dc.b $6D,$6F,$70,$71,$71,$70,$6F,$6D,$6B,$6A,$68,$67,$66,$65,$64,$64
    dc.b $64,$64,$63,$63,$62,$60,$5E,$5B,$57,$53,$4D,$47,$40,$39,$32,$2B
    dc.b $24,$1E,$18,$14,$12,$11,$12,$15,$1A,$21,$2A,$35,$42,$50,$5F,$70
    dc.b $80,$90,$A1,$B0,$BE,$CB,$D6,$DF,$E6,$EB,$EE,$EF,$EE,$EC,$E8,$E2
    dc.b $DC,$D5,$CE,$C7,$C0,$B9,$B3,$AD,$A9,$A5,$A2,$A0,$9E,$9D,$9D,$9C
    dc.b $9C,$9C,$9C,$9B,$9A,$99,$98,$96,$95,$93,$91,$90,$8F,$8F,$90,$91
    dc.b $93,$96,$9A,$9E,$A3,$A9,$B0,$B6,$BD,$C3,$C9,$CE,$D3,$D6,$D9,$DA
    dc.b $DA,$D9,$D7,$D4,$D1,$CD,$C9,$C5,$C1,$BD,$BB,$B9,$B9,$B9,$BB,$BF
    dc.b $C3,$C8,$CE,$D5,$DC,$E3,$EA,$F0,$F5,$F9,$FB,$FC,$FB,$F8,$F3,$EC
    dc.b $E3,$D9,$CE,$C1,$B4,$A6,$99,$8B,$7F,$73,$68,$5F,$57,$51,$4C,$49
    dc.b $48,$47,$49,$4B,$4E,$52,$56,$5B,$5F,$64,$68,$6D,$71,$75,$79,$7C
    dc.b $80,$84,$87,$8B,$8F,$93,$98,$9C,$A1,$A5,$AA,$AE,$B2,$B5,$B7,$B9
    dc.b $B8,$B7,$B4,$AF,$A9,$A1,$98,$8D,$81,$75,$67,$5A,$4C,$3F,$32,$27
    dc.b $1D,$14,$0D,$08,$05,$04,$05,$07,$0B,$10,$16,$1D,$24,$2B,$32,$38
    dc.b $3D,$41,$45,$47,$47,$47,$45,$43,$3F,$3B,$37,$33,$2F,$2C,$29,$27
    dc.b $26,$26,$27,$2A,$2D,$32,$37,$3D,$43,$4A,$50,$57,$5D,$62,$66,$6A
    dc.b $6D,$6F,$70,$71,$71,$70,$6F,$6D,$6B,$6A,$68,$67,$66,$65,$64,$64
    dc.b $64,$64,$63,$63,$62,$60,$5E,$5B,$57,$53,$4D,$47,$40,$39,$32,$2B
    dc.b $24,$1E,$18,$14,$12,$11,$12,$15,$1A,$21,$2A,$35,$42,$50,$5F,$70
    dc.b $80,$90,$A1,$B0,$BE,$CB,$D6,$DF,$E6,$EB,$EE,$EF,$EE,$EC,$E8,$E2
    dc.b $DC,$D5,$CE,$C7,$C0,$B9,$B3,$AD,$A9,$A5,$A2,$A0,$9E,$9D,$9D,$9C
    dc.b $9C,$9C,$9C,$9B,$9A,$99,$98,$96,$95,$93,$91,$90,$8F,$8F,$90,$91
    dc.b $93,$96,$9A,$9E,$A3,$A9,$B0,$B6,$BD,$C3,$C9,$CE,$D3,$D6,$D9,$DA
    dc.b $DA,$D9,$D7,$D4,$D1,$CD,$C9,$C5,$C1,$BD,$BB,$B9,$B9,$B9,$BB,$BF
    dc.b $C3,$C8,$CE,$D5,$DC,$E3,$EA,$F0,$F5,$F9,$FB,$FC,$FB,$F8,$F3,$EC
    dc.b $E3,$D9,$CE,$C1,$B4,$A6,$99,$8B,$7F,$73,$68,$5F,$57,$51,$4C,$49
    dc.b $48,$47,$49,$4B,$4E,$52,$56,$5B,$5F,$64,$68,$6D,$71,$75,$79,$7C
    dc.b $80,$84,$87,$8B,$8F,$93,$98,$9C,$A1,$A5,$AA,$AE,$B2,$B5,$B7,$B9
    dc.b $B8,$B7,$B4,$AF,$A9,$A1,$98,$8D,$81,$75,$67,$5A,$4C,$3F,$32,$27
    dc.b $1D,$14,$0D,$08,$05,$04,$05,$07,$0B,$10,$16,$1D,$24,$2B,$32,$38
    dc.b $3D,$41,$45,$47,$47,$47,$45,$43,$3F,$3B,$37,$33,$2F,$2C,$29,$27
    dc.b $26,$26,$27,$2A,$2D,$32,$37,$3D,$43,$4A,$50,$57,$5D,$62,$66,$6A
    dc.b $6D,$6F,$70,$71,$71,$70,$6F,$6D,$6B,$6A,$68,$67,$66,$65,$64,$64
    dc.b $64,$64,$63,$63,$62,$60,$5E,$5B,$57,$53,$4D,$47,$40,$39,$32,$2B
    dc.b $24,$1E,$18,$14,$12,$11,$12,$15,$1A,$21,$2A,$35,$42,$50,$5F,$70
    ; WAV 07: SUB OCTAVE SINE (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)
    dc.b $80,$86,$8B,$91,$97,$9C,$A2,$A7,$AC,$B2,$B7,$BC,$C1,$C5,$CA,$CE
    dc.b $D3,$D7,$DA,$DE,$E2,$E5,$E8,$EB,$ED,$F0,$F2,$F4,$F6,$F7,$F8,$FA
    dc.b $FA,$FB,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FA,$F9,$F8,$F7,$F5,$F4,$F2
    dc.b $F1,$EF,$ED,$EB,$E9,$E7,$E5,$E3,$E1,$DF,$DD,$DB,$D9,$D7,$D5,$D3
    dc.b $D1,$CF,$CD,$CB,$C9,$C7,$C6,$C4,$C2,$C1,$BF,$BE,$BD,$BB,$BA,$B9
    dc.b $B8,$B7,$B5,$B4,$B3,$B3,$B2,$B1,$B0,$AF,$AE,$AE,$AD,$AC,$AB,$AA
    dc.b $AA,$A9,$A8,$A7,$A6,$A6,$A5,$A4,$A3,$A2,$A1,$A0,$9E,$9D,$9C,$9B
    dc.b $99,$98,$97,$95,$94,$92,$91,$8F,$8E,$8C,$8A,$89,$87,$85,$83,$82
    dc.b $80,$7E,$7D,$7B,$79,$77,$76,$74,$72,$71,$6F,$6E,$6C,$6B,$69,$68
    dc.b $67,$65,$64,$63,$62,$60,$5F,$5E,$5D,$5C,$5B,$5A,$5A,$59,$58,$57
    dc.b $56,$56,$55,$54,$53,$52,$52,$51,$50,$4F,$4E,$4D,$4D,$4C,$4B,$49
    dc.b $48,$47,$46,$45,$43,$42,$41,$3F,$3E,$3C,$3A,$39,$37,$35,$33,$31
    dc.b $2F,$2D,$2B,$29,$27,$25,$23,$21,$1F,$1D,$1B,$19,$17,$15,$13,$11
    dc.b $0F,$0E,$0C,$0B,$09,$08,$07,$06,$05,$05,$04,$04,$04,$04,$04,$05
    dc.b $06,$06,$08,$09,$0A,$0C,$0E,$10,$13,$15,$18,$1B,$1E,$22,$26,$29
    dc.b $2D,$32,$36,$3B,$3F,$44,$49,$4E,$54,$59,$5E,$64,$69,$6F,$75,$7A
    dc.b $80,$86,$8B,$91,$97,$9C,$A2,$A7,$AC,$B2,$B7,$BC,$C1,$C5,$CA,$CE
    dc.b $D3,$D7,$DA,$DE,$E2,$E5,$E8,$EB,$ED,$F0,$F2,$F4,$F6,$F7,$F8,$FA
    dc.b $FA,$FB,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FA,$F9,$F8,$F7,$F5,$F4,$F2
    dc.b $F1,$EF,$ED,$EB,$E9,$E7,$E5,$E3,$E1,$DF,$DD,$DB,$D9,$D7,$D5,$D3
    dc.b $D1,$CF,$CD,$CB,$C9,$C7,$C6,$C4,$C2,$C1,$BF,$BE,$BD,$BB,$BA,$B9
    dc.b $B8,$B7,$B5,$B4,$B3,$B3,$B2,$B1,$B0,$AF,$AE,$AE,$AD,$AC,$AB,$AA
    dc.b $AA,$A9,$A8,$A7,$A6,$A6,$A5,$A4,$A3,$A2,$A1,$A0,$9E,$9D,$9C,$9B
    dc.b $99,$98,$97,$95,$94,$92,$91,$8F,$8E,$8C,$8A,$89,$87,$85,$83,$82
    dc.b $80,$7E,$7D,$7B,$79,$77,$76,$74,$72,$71,$6F,$6E,$6C,$6B,$69,$68
    dc.b $67,$65,$64,$63,$62,$60,$5F,$5E,$5D,$5C,$5B,$5A,$5A,$59,$58,$57
    dc.b $56,$56,$55,$54,$53,$52,$52,$51,$50,$4F,$4E,$4D,$4D,$4C,$4B,$49
    dc.b $48,$47,$46,$45,$43,$42,$41,$3F,$3E,$3C,$3A,$39,$37,$35,$33,$31
    dc.b $2F,$2D,$2B,$29,$27,$25,$23,$21,$1F,$1D,$1B,$19,$17,$15,$13,$11
    dc.b $0F,$0E,$0C,$0B,$09,$08,$07,$06,$05,$05,$04,$04,$04,$04,$04,$05
    dc.b $06,$06,$08,$09,$0A,$0C,$0E,$10,$13,$15,$18,$1B,$1E,$22,$26,$29
    dc.b $2D,$32,$36,$3B,$3F,$44,$49,$4E,$54,$59,$5E,$64,$69,$6F,$75,$7A
    dc.b $80,$86,$8B,$91,$97,$9C,$A2,$A7,$AC,$B2,$B7,$BC,$C1,$C5,$CA,$CE
    dc.b $D3,$D7,$DA,$DE,$E2,$E5,$E8,$EB,$ED,$F0,$F2,$F4,$F6,$F7,$F8,$FA
    dc.b $FA,$FB,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FA,$F9,$F8,$F7,$F5,$F4,$F2
    dc.b $F1,$EF,$ED,$EB,$E9,$E7,$E5,$E3,$E1,$DF,$DD,$DB,$D9,$D7,$D5,$D3
    dc.b $D1,$CF,$CD,$CB,$C9,$C7,$C6,$C4,$C2,$C1,$BF,$BE,$BD,$BB,$BA,$B9
    dc.b $B8,$B7,$B5,$B4,$B3,$B3,$B2,$B1,$B0,$AF,$AE,$AE,$AD,$AC,$AB,$AA
    dc.b $AA,$A9,$A8,$A7,$A6,$A6,$A5,$A4,$A3,$A2,$A1,$A0,$9E,$9D,$9C,$9B
    dc.b $99,$98,$97,$95,$94,$92,$91,$8F,$8E,$8C,$8A,$89,$87,$85,$83,$82
    dc.b $80,$7E,$7D,$7B,$79,$77,$76,$74,$72,$71,$6F,$6E,$6C,$6B,$69,$68
    dc.b $67,$65,$64,$63,$62,$60,$5F,$5E,$5D,$5C,$5B,$5A,$5A,$59,$58,$57
    dc.b $56,$56,$55,$54,$53,$52,$52,$51,$50,$4F,$4E,$4D,$4D,$4C,$4B,$49
    dc.b $48,$47,$46,$45,$43,$42,$41,$3F,$3E,$3C,$3A,$39,$37,$35,$33,$31
    dc.b $2F,$2D,$2B,$29,$27,$25,$23,$21,$1F,$1D,$1B,$19,$17,$15,$13,$11
    dc.b $0F,$0E,$0C,$0B,$09,$08,$07,$06,$05,$05,$04,$04,$04,$04,$04,$05
    dc.b $06,$06,$08,$09,$0A,$0C,$0E,$10,$13,$15,$18,$1B,$1E,$22,$26,$29
    dc.b $2D,$32,$36,$3B,$3F,$44,$49,$4E,$54,$59,$5E,$64,$69,$6F,$75,$7A
    dc.b $80,$86,$8B,$91,$97,$9C,$A2,$A7,$AC,$B2,$B7,$BC,$C1,$C5,$CA,$CE
    dc.b $D3,$D7,$DA,$DE,$E2,$E5,$E8,$EB,$ED,$F0,$F2,$F4,$F6,$F7,$F8,$FA
    dc.b $FA,$FB,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FA,$F9,$F8,$F7,$F5,$F4,$F2
    dc.b $F1,$EF,$ED,$EB,$E9,$E7,$E5,$E3,$E1,$DF,$DD,$DB,$D9,$D7,$D5,$D3
    dc.b $D1,$CF,$CD,$CB,$C9,$C7,$C6,$C4,$C2,$C1,$BF,$BE,$BD,$BB,$BA,$B9
    dc.b $B8,$B7,$B5,$B4,$B3,$B3,$B2,$B1,$B0,$AF,$AE,$AE,$AD,$AC,$AB,$AA
    dc.b $AA,$A9,$A8,$A7,$A6,$A6,$A5,$A4,$A3,$A2,$A1,$A0,$9E,$9D,$9C,$9B
    dc.b $99,$98,$97,$95,$94,$92,$91,$8F,$8E,$8C,$8A,$89,$87,$85,$83,$82
    dc.b $80,$7E,$7D,$7B,$79,$77,$76,$74,$72,$71,$6F,$6E,$6C,$6B,$69,$68
    dc.b $67,$65,$64,$63,$62,$60,$5F,$5E,$5D,$5C,$5B,$5A,$5A,$59,$58,$57
    dc.b $56,$56,$55,$54,$53,$52,$52,$51,$50,$4F,$4E,$4D,$4D,$4C,$4B,$49
    dc.b $48,$47,$46,$45,$43,$42,$41,$3F,$3E,$3C,$3A,$39,$37,$35,$33,$31
    dc.b $2F,$2D,$2B,$29,$27,$25,$23,$21,$1F,$1D,$1B,$19,$17,$15,$13,$11
    dc.b $0F,$0E,$0C,$0B,$09,$08,$07,$06,$05,$05,$04,$04,$04,$04,$04,$05
    dc.b $06,$06,$08,$09,$0A,$0C,$0E,$10,$13,$15,$18,$1B,$1E,$22,$26,$29
    dc.b $2D,$32,$36,$3B,$3F,$44,$49,$4E,$54,$59,$5E,$64,$69,$6F,$75,$7A
    ; WAV 08: DETUNED SUPERSAW (1,024-byte evolving $02..$FD PCM wavetable)
    dc.b $80,$C9,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FA,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$F8,$F2,$ED,$E8,$E5,$E3,$E3,$E4,$E6,$E7
    dc.b $E9,$E9,$E8,$E5,$E1,$DD,$D8,$D3,$CF,$CD,$CC,$CC,$CD,$CE,$D0,$D0
    dc.b $D0,$CE,$CB,$C8,$C3,$BF,$BB,$B8,$B6,$B6,$B6,$B7,$B8,$B9,$B9,$B8
    dc.b $B6,$B3,$AF,$AB,$A7,$A4,$A1,$A0,$9F,$A0,$A1,$A2,$A2,$A2,$A1,$9F
    dc.b $9B,$97,$94,$90,$8D,$8B,$8A,$8A,$8A,$8B,$8C,$8C,$8C,$8A,$87,$84
    dc.b $80,$7C,$79,$76,$74,$74,$74,$75,$76,$76,$76,$75,$73,$70,$6C,$69
    dc.b $65,$62,$5F,$5E,$5E,$5E,$5F,$60,$60,$60,$5F,$5C,$59,$55,$51,$4D
    dc.b $4A,$48,$47,$47,$48,$49,$4A,$4A,$4A,$48,$45,$41,$3D,$38,$35,$32
    dc.b $30,$30,$30,$32,$33,$34,$34,$33,$30,$2D,$28,$23,$1F,$1B,$19,$17
    dc.b $18,$19,$1A,$1C,$1D,$1D,$1B,$18,$13,$0E,$08,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$05,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$38
    dc.b $80,$C8,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$F7,$F2,$ED,$E9,$E5,$E4,$E3,$E4,$E6,$E7
    dc.b $E8,$E8,$E7,$E4,$E1,$DC,$D8,$D4,$D0,$CE,$CD,$CC,$CD,$CE,$CF,$D0
    dc.b $CF,$CE,$CB,$C7,$C3,$BF,$BC,$B9,$B7,$B6,$B6,$B7,$B8,$B8,$B8,$B7
    dc.b $B5,$B3,$AF,$AB,$A7,$A4,$A2,$A0,$A0,$A0,$A1,$A2,$A2,$A2,$A0,$9E
    dc.b $9B,$97,$94,$90,$8D,$8B,$8A,$8A,$8B,$8B,$8C,$8C,$8B,$89,$87,$84
    dc.b $80,$7C,$79,$77,$75,$74,$74,$75,$75,$76,$76,$74,$72,$70,$6C,$69
    dc.b $65,$62,$60,$5F,$5E,$5E,$5F,$60,$60,$5F,$5E,$5C,$58,$55,$51,$4E
    dc.b $4B,$49,$48,$48,$48,$49,$4A,$4A,$49,$47,$44,$41,$3D,$39,$35,$33
    dc.b $31,$31,$31,$32,$33,$33,$33,$32,$2F,$2C,$28,$24,$20,$1C,$1A,$18
    dc.b $18,$19,$1A,$1B,$1C,$1B,$1A,$17,$13,$0E,$09,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$3D
    dc.b $80,$C3,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FB,$F7,$F2,$EE,$EA,$E7,$E5,$E5,$E5,$E6,$E7
    dc.b $E7,$E7,$E5,$E3,$E0,$DC,$D8,$D5,$D1,$CF,$CE,$CD,$CE,$CE,$CF,$CF
    dc.b $CE,$CC,$CA,$C7,$C3,$C0,$BD,$BA,$B8,$B7,$B7,$B7,$B7,$B8,$B7,$B6
    dc.b $B4,$B2,$AF,$AB,$A8,$A5,$A3,$A2,$A1,$A1,$A1,$A1,$A1,$A0,$9F,$9D
    dc.b $9A,$97,$94,$91,$8F,$8D,$8B,$8B,$8B,$8B,$8B,$8B,$8A,$88,$86,$83
    dc.b $80,$7D,$7A,$78,$76,$75,$75,$75,$75,$75,$74,$73,$71,$6F,$6C,$69
    dc.b $66,$63,$61,$60,$5F,$5F,$5F,$5F,$5F,$5E,$5D,$5A,$58,$55,$51,$4F
    dc.b $4C,$4A,$49,$49,$49,$49,$49,$48,$47,$46,$43,$40,$3D,$3A,$37,$34
    dc.b $33,$32,$32,$32,$32,$32,$31,$30,$2E,$2B,$28,$24,$21,$1E,$1C,$1A
    dc.b $1A,$1A,$1A,$1B,$1A,$19,$18,$15,$11,$0E,$0A,$06,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$0C,$44
    dc.b $80,$BC,$F4,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$F9,$F6,$F3,$EF,$EC,$E9,$E8,$E6,$E6,$E6,$E6
    dc.b $E5,$E5,$E3,$E1,$DF,$DC,$D9,$D6,$D3,$D1,$D0,$CF,$CE,$CE,$CE,$CD
    dc.b $CC,$CB,$C8,$C6,$C3,$C0,$BE,$BC,$BA,$B9,$B8,$B7,$B7,$B7,$B6,$B4
    dc.b $B3,$B1,$AE,$AC,$A9,$A7,$A5,$A3,$A2,$A2,$A1,$A0,$A0,$9F,$9D,$9C
    dc.b $99,$97,$94,$92,$90,$8E,$8D,$8C,$8B,$8B,$8A,$89,$88,$87,$85,$82
    dc.b $80,$7E,$7B,$79,$78,$77,$76,$75,$75,$74,$73,$72,$70,$6E,$6C,$69
    dc.b $67,$65,$63,$61,$60,$60,$5F,$5E,$5E,$5C,$5B,$59,$57,$54,$52,$50
    dc.b $4E,$4C,$4B,$4A,$49,$48,$48,$47,$45,$44,$42,$3F,$3D,$3A,$38,$36
    dc.b $35,$34,$33,$32,$31,$31,$2F,$2E,$2C,$2A,$27,$24,$22,$20,$1E,$1C
    dc.b $1B,$1B,$1A,$19,$18,$17,$15,$13,$10,$0D,$0A,$08,$06,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$1D,$4E
    ; WAV 09: CHORUS PULSE PWM (1,024-byte evolving $02..$FD PCM wavetable)
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $80,$80,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$80
    dc.b $80,$80,$80,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$80,$80
    dc.b $80,$80,$80,$80,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    dc.b $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$80,$80,$80
    ; WAV 10: CRYSTAL BELL TINE (1,024-byte evolving $02..$FD PCM wavetable)
    dc.b $80,$98,$AF,$C6,$DC,$F1,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FB,$F7,$F4,$F0,$ED,$EA,$E7,$E5,$E3,$E1,$E0
    dc.b $E0,$E0,$E1,$E2,$E4,$E5,$E7,$E9,$EC,$EE,$EF,$F1,$F1,$F2,$F1,$F0
    dc.b $EE,$EB,$E7,$E3,$DE,$D8,$D2,$CB,$C4,$BC,$B5,$AE,$A6,$A0,$9A,$94
    dc.b $8F,$8B,$88,$86,$85,$85,$86,$88,$8A,$8D,$90,$93,$97,$9A,$9D,$A0
    dc.b $A2,$A3,$A4,$A3,$A1,$9E,$9A,$94,$8E,$86,$7E,$74,$6A,$60,$55,$4A
    dc.b $40,$36,$2C,$24,$1D,$17,$12,$0F,$0E,$0F,$12,$16,$1C,$24,$2D,$38
    dc.b $44,$51,$5F,$6D,$7B,$89,$97,$A5,$B2,$BD,$C8,$D1,$D8,$DE,$E2,$E5
    dc.b $E6,$E4,$E2,$DE,$D8,$D1,$C9,$BF,$B5,$AA,$9F,$93,$87,$7B,$6F,$63
    dc.b $57,$4C,$41,$36,$2C,$22,$19,$0F,$06,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$0D,$17,$20
    dc.b $28,$2F,$34,$39,$3C,$3E,$3F,$3E,$3D,$3B,$38,$34,$31,$2D,$29,$25
    dc.b $22,$20,$1E,$1E,$1F,$20,$24,$28,$2E,$35,$3D,$46,$51,$5C,$68,$74
    dc.b $80,$8C,$98,$A4,$AF,$BA,$C3,$CB,$D2,$D8,$DC,$DF,$E1,$E2,$E1,$DF
    dc.b $DD,$DA,$D6,$D2,$CE,$CA,$C7,$C4,$C2,$C0,$C0,$C0,$C2,$C5,$CA,$CF
    dc.b $D6,$DE,$E7,$F0,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$F3,$EA,$E0,$D7,$CD,$C2,$B7
    dc.b $AC,$A1,$95,$89,$7D,$72,$66,$5B,$50,$46,$3D,$35,$2E,$28,$24,$22
    dc.b $21,$22,$24,$28,$2E,$36,$3F,$49,$55,$61,$6F,$7D,$8B,$99,$A7,$B4
    dc.b $C1,$CD,$D7,$E0,$E8,$EE,$F2,$F4,$F5,$F3,$F0,$EB,$E5,$DD,$D5,$CB
    dc.b $C0,$B5,$AA,$9F,$94,$8A,$80,$77,$6F,$68,$62,$5D,$5A,$58,$56,$56
    dc.b $57,$59,$5B,$5E,$61,$64,$68,$6B,$6D,$6F,$70,$71,$71,$6F,$6D,$6A
    dc.b $66,$61,$5C,$56,$4F,$48,$41,$39,$32,$2B,$24,$1E,$19,$14,$10,$0C
    dc.b $0A,$08,$08,$08,$08,$09,$0B,$0D,$10,$12,$15,$18,$1A,$1C,$1E,$1F
    dc.b $20,$20,$20,$1F,$1E,$1C,$1A,$17,$15,$12,$0F,$0C,$0A,$07,$05,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$05,$05,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$13,$27,$3C,$52,$69
    dc.b $80,$97,$AE,$C4,$D9,$ED,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FB,$F9,$F9,$F9,$F9,$FA,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FB,$F9,$F7,$F5,$F2,$EF,$ED,$EA,$E7,$E5,$E3,$E1,$E0,$E0,$E0
    dc.b $E0,$E1,$E3,$E5,$E7,$E9,$EC,$EF,$F2,$F5,$F7,$F9,$FB,$FB,$FC,$FB
    dc.b $FA,$F7,$F4,$F0,$EC,$E6,$E0,$DA,$D3,$CC,$C5,$BE,$B7,$B0,$AA,$A5
    dc.b $A0,$9C,$99,$97,$96,$95,$96,$97,$99,$9C,$9E,$A2,$A5,$A8,$AA,$AC
    dc.b $AE,$AF,$AE,$AD,$AA,$A7,$A2,$9C,$94,$8C,$82,$78,$6D,$62,$57,$4B
    dc.b $40,$35,$2B,$21,$19,$13,$0D,$0A,$08,$08,$0A,$0E,$13,$1A,$23,$2D
    dc.b $38,$45,$52,$5F,$6D,$7B,$89,$96,$A2,$AD,$B8,$C0,$C8,$CE,$D2,$D4
    dc.b $D5,$D4,$D1,$CD,$C7,$C1,$B9,$B0,$A6,$9B,$90,$85,$79,$6E,$62,$57
    dc.b $4C,$41,$36,$2C,$23,$1A,$11,$08,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$08,$13,$1E,$28,$31
    dc.b $39,$3F,$45,$49,$4C,$4E,$4F,$4E,$4C,$4A,$47,$43,$3E,$3A,$36,$32
    dc.b $2E,$2B,$29,$28,$28,$29,$2B,$2F,$34,$3A,$42,$4A,$54,$5E,$69,$74
    dc.b $80,$8C,$97,$A2,$AC,$B5,$BE,$C5,$CC,$D1,$D4,$D7,$D8,$D8,$D6,$D4
    dc.b $D1,$CD,$C9,$C5,$C0,$BC,$B8,$B5,$B2,$B0,$B0,$B0,$B2,$B5,$B9,$BF
    dc.b $C5,$CD,$D6,$E0,$EA,$F5,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FA,$F2,$E9,$E0,$D7,$CD,$C3
    dc.b $B8,$AD,$A2,$97,$8B,$80,$75,$6A,$60,$56,$4D,$45,$3E,$39,$35,$32
    dc.b $32,$32,$35,$39,$3F,$46,$4F,$59,$64,$70,$7D,$8B,$99,$A6,$B4,$C1
    dc.b $CD,$D8,$E2,$EA,$F1,$F6,$FA,$FB,$FB,$F9,$F5,$EF,$E8,$E0,$D6,$CC
    dc.b $C0,$B5,$A9,$9D,$91,$86,$7B,$71,$68,$61,$5A,$55,$50,$4E,$4C,$4B
    dc.b $4B,$4D,$4E,$51,$53,$56,$59,$5B,$5E,$5F,$60,$61,$60,$5F,$5D,$59
    dc.b $55,$51,$4B,$45,$3F,$38,$31,$2A,$23,$1C,$16,$10,$0B,$06,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$06,$09,$0D,$10,$14,$17,$1A,$1C,$1E
    dc.b $20,$21,$22,$22,$21,$20,$1F,$1D,$1B,$19,$17,$15,$13,$11,$10,$0E
    dc.b $0D,$0D,$0D,$0D,$0E,$0F,$10,$11,$12,$14,$14,$15,$15,$15,$14,$12
    dc.b $10,$0C,$08,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$05,$17,$2A,$3F,$54,$6A
    ; WAV 11: ADDITIVE ORGAN (1,024-byte evolving $02..$FD PCM wavetable)
    dc.b $80,$9E,$BB,$D7,$F2,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FA,$F7,$F2,$EE,$EA
    dc.b $E5,$E1,$DE,$DA,$D8,$D6,$D5,$D5,$D5,$D6,$D8,$DA,$DC,$DE,$E0,$E2
    dc.b $E3,$E3,$E2,$E1,$DD,$D9,$D3,$CB,$C3,$B9,$AD,$A1,$95,$87,$7A,$6D
    dc.b $61,$56,$4C,$43,$3C,$38,$35,$35,$37,$3B,$41,$49,$54,$5F,$6C,$79
    dc.b $87,$96,$A3,$B1,$BD,$C7,$D1,$D8,$DD,$E1,$E2,$E1,$DE,$D9,$D3,$CB
    dc.b $C2,$B8,$AE,$A3,$99,$8F,$86,$7E,$77,$71,$6D,$6B,$6A,$6A,$6C,$6F
    dc.b $73,$78,$7D,$83,$89,$8F,$95,$9B,$9F,$A4,$A7,$AA,$AC,$AD,$AD,$AD
    dc.b $AD,$AC,$AB,$AA,$A9,$A9,$A9,$A9,$A9,$AB,$AC,$AE,$B1,$B4,$B7,$B9
    dc.b $BC,$BF,$C1,$C2,$C3,$C3,$C1,$BF,$BC,$B8,$B2,$AC,$A5,$9E,$96,$8D
    dc.b $85,$7D,$75,$6D,$66,$5F,$59,$54,$50,$4D,$4A,$48,$47,$45,$44,$43
    dc.b $42,$40,$3D,$3A,$36,$31,$2C,$25,$1D,$15,$0C,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$15,$28,$3D,$53,$6A
    dc.b $81,$98,$AF,$C5,$DA,$ED,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$F3,$EA,$E1,$D9,$D2,$CC,$C7,$C3,$C0,$BD
    dc.b $BB,$BA,$B9,$B7,$B6,$B4,$B2,$B0,$AC,$A8,$A3,$9E,$97,$90,$89,$81
    dc.b $78,$70,$68,$60,$59,$52,$4D,$48,$44,$41,$3F,$3E,$3E,$3F,$41,$43
    dc.b $46,$49,$4C,$50,$53,$55,$58,$5A,$5B,$5C,$5D,$5D,$5C,$5B,$5B,$5A
    dc.b $59,$59,$59,$59,$5A,$5C,$5F,$62,$66,$6B,$70,$76,$7C,$82,$87,$8D
    dc.b $91,$95,$98,$99,$99,$98,$95,$90,$8A,$83,$7B,$71,$67,$5C,$51,$47
    dc.b $3D,$33,$2B,$24,$1F,$1C,$1A,$1B,$1E,$23,$2A,$33,$3E,$4A,$57,$64
    dc.b $72,$80,$8E,$9A,$A6,$B0,$B8,$BF,$C3,$C5,$C5,$C2,$BE,$B7,$AF,$A5
    dc.b $99,$8D,$81,$74,$67,$5A,$4F,$44,$3A,$31,$2A,$24,$20,$1D,$1B,$1B
    dc.b $1B,$1D,$1F,$21,$23,$26,$28,$29,$2A,$2B,$2B,$2A,$28,$25,$22,$1E
    dc.b $1A,$16,$12,$0D,$09,$05,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$18,$33,$4F,$6C
    dc.b $8A,$A8,$C5,$E1,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FA,$F6,$F2,$EE,$E9
    dc.b $E5,$E1,$DD,$DA,$D8,$D6,$D5,$D4,$D4,$D5,$D7,$D9,$DB,$DD,$DF,$E0
    dc.b $E1,$E1,$E0,$DE,$DB,$D6,$D0,$C8,$BF,$B5,$A9,$9D,$90,$83,$75,$68
    dc.b $5C,$50,$46,$3D,$36,$31,$2F,$2E,$30,$34,$3B,$43,$4D,$59,$66,$73
    dc.b $81,$90,$9E,$AB,$B7,$C2,$CC,$D3,$D9,$DD,$DE,$DE,$DB,$D6,$D0,$C9
    dc.b $C0,$B7,$AD,$A3,$99,$90,$87,$7F,$79,$74,$70,$6E,$6D,$6E,$70,$73
    dc.b $77,$7D,$82,$88,$8F,$95,$9B,$A1,$A5,$AA,$AD,$B0,$B2,$B3,$B4,$B3
    dc.b $B3,$B2,$B1,$B0,$AF,$AE,$AD,$AD,$AE,$AF,$B0,$B2,$B4,$B6,$B9,$BC
    dc.b $BE,$C0,$C2,$C3,$C3,$C3,$C1,$BF,$BB,$B7,$B1,$AB,$A3,$9C,$93,$8B
    dc.b $82,$7A,$71,$6A,$62,$5C,$56,$51,$4D,$49,$47,$45,$43,$42,$41,$40
    dc.b $3F,$3D,$3B,$38,$34,$2F,$2A,$23,$1C,$14,$0B,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$06,$17,$2A,$3F,$55,$6C
    dc.b $83,$9B,$B1,$C7,$DC,$EF,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FB,$F1,$E8,$DF,$D7,$D0,$CA,$C5,$C0,$BD,$BA
    dc.b $B8,$B7,$B5,$B4,$B3,$B1,$AF,$AC,$A9,$A5,$A0,$9B,$94,$8D,$86,$7E
    dc.b $76,$6E,$66,$5F,$58,$51,$4C,$47,$44,$41,$3F,$3F,$3F,$41,$43,$45
    dc.b $49,$4C,$50,$53,$56,$5A,$5C,$5E,$60,$61,$62,$62,$62,$61,$60,$60
    dc.b $5F,$5F,$5F,$5F,$61,$62,$65,$68,$6C,$71,$76,$7B,$81,$87,$8C,$91
    dc.b $95,$99,$9B,$9C,$9C,$9A,$97,$92,$8B,$84,$7B,$71,$66,$5B,$50,$45
    dc.b $3A,$30,$28,$21,$1B,$17,$16,$16,$19,$1E,$25,$2E,$38,$44,$50,$5E
    dc.b $6C,$7A,$87,$94,$9F,$A9,$B2,$B8,$BC,$BF,$BE,$BC,$B8,$B1,$A9,$9F
    dc.b $94,$88,$7C,$6F,$63,$56,$4B,$40,$36,$2E,$27,$22,$1E,$1B,$19,$19
    dc.b $1A,$1B,$1D,$20,$22,$25,$27,$29,$2A,$2A,$2A,$29,$27,$25,$22,$1E
    dc.b $1A,$16,$11,$0D,$08,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$08,$22,$3D,$59,$77
    ; WAV 12: ENSEMBLE CHOIR II (1,024-byte evolving $02..$FD PCM wavetable)
    dc.b $80,$9D,$B9,$D4,$EF,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$F5
    dc.b $EA,$DD,$D1,$C4,$B7,$AA,$9E,$92,$87,$7C,$73,$6A,$63,$5D,$58,$55
    dc.b $53,$52,$53,$55,$58,$5C,$61,$67,$6E,$76,$7D,$86,$8E,$96,$9F,$A7
    dc.b $AE,$B6,$BC,$C2,$C7,$CC,$CF,$D2,$D4,$D6,$D6,$D6,$D4,$D3,$D0,$CE
    dc.b $CA,$C6,$C2,$BE,$B9,$B5,$B0,$AB,$A6,$A1,$9C,$98,$93,$8E,$89,$85
    dc.b $80,$7B,$77,$72,$6D,$68,$64,$5F,$5A,$55,$50,$4B,$47,$42,$3E,$3A
    dc.b $36,$33,$30,$2D,$2C,$2B,$2A,$2B,$2C,$2E,$31,$34,$39,$3E,$44,$4A
    dc.b $52,$59,$61,$6A,$72,$7A,$83,$8A,$92,$99,$9F,$A4,$A8,$AB,$AD,$AE
    dc.b $AD,$AB,$A8,$A3,$9D,$96,$8D,$84,$79,$6E,$62,$56,$49,$3C,$2F,$23
    dc.b $16,$0B,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$11,$2C,$47,$64
    dc.b $80,$9C,$B9,$D4,$EF,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$F5
    dc.b $E9,$DD,$D1,$C4,$B7,$AA,$9E,$92,$87,$7D,$73,$6B,$64,$5E,$59,$55
    dc.b $53,$53,$53,$55,$58,$5C,$62,$68,$6E,$76,$7E,$86,$8E,$96,$9F,$A7
    dc.b $AE,$B5,$BC,$C2,$C7,$CB,$CF,$D2,$D4,$D5,$D5,$D5,$D4,$D2,$D0,$CD
    dc.b $CA,$C6,$C2,$BE,$B9,$B5,$B0,$AB,$A6,$A1,$9C,$98,$93,$8E,$89,$85
    dc.b $80,$7B,$77,$72,$6D,$68,$64,$5F,$5A,$55,$50,$4B,$47,$42,$3E,$3A
    dc.b $36,$33,$30,$2E,$2C,$2B,$2B,$2B,$2C,$2E,$31,$35,$39,$3E,$44,$4B
    dc.b $52,$5A,$62,$6A,$72,$7A,$82,$8A,$91,$98,$9E,$A3,$A7,$AA,$AC,$AD
    dc.b $AC,$AA,$A7,$A2,$9C,$95,$8C,$83,$79,$6D,$62,$55,$49,$3C,$2F,$23
    dc.b $17,$0B,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$12,$2D,$48,$64
    dc.b $80,$9C,$B8,$D3,$ED,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$F4
    dc.b $E9,$DD,$D0,$C4,$B7,$AB,$9F,$93,$88,$7E,$74,$6C,$65,$5F,$5A,$57
    dc.b $55,$54,$55,$57,$5A,$5E,$63,$69,$6F,$76,$7E,$86,$8E,$96,$9E,$A6
    dc.b $AE,$B5,$BB,$C1,$C6,$CA,$CE,$D1,$D3,$D4,$D4,$D4,$D3,$D2,$CF,$CD
    dc.b $C9,$C6,$C2,$BE,$B9,$B5,$B0,$AB,$A6,$A1,$9C,$98,$93,$8E,$89,$85
    dc.b $80,$7B,$77,$72,$6D,$68,$64,$5F,$5A,$55,$50,$4B,$47,$42,$3E,$3A
    dc.b $37,$33,$31,$2F,$2D,$2C,$2C,$2C,$2D,$2F,$32,$36,$3A,$3F,$45,$4C
    dc.b $53,$5A,$62,$6A,$72,$7A,$82,$89,$91,$97,$9D,$A2,$A6,$A9,$AA,$AB
    dc.b $AA,$A8,$A5,$A0,$9A,$93,$8B,$82,$77,$6C,$61,$55,$49,$3C,$30,$24
    dc.b $18,$0C,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$14,$2E,$49,$64
    dc.b $80,$9C,$B7,$D2,$EC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$F3
    dc.b $E8,$DC,$D0,$C4,$B8,$AB,$A0,$94,$89,$7F,$76,$6E,$67,$61,$5D,$5A
    dc.b $58,$57,$57,$59,$5C,$60,$64,$6A,$70,$77,$7F,$86,$8E,$96,$9E,$A5
    dc.b $AD,$B3,$BA,$BF,$C4,$C9,$CC,$CF,$D1,$D3,$D3,$D3,$D2,$D0,$CE,$CC
    dc.b $C9,$C5,$C1,$BD,$B9,$B4,$B0,$AB,$A6,$A1,$9D,$98,$93,$8E,$89,$85
    dc.b $80,$7B,$77,$72,$6D,$68,$63,$5F,$5A,$55,$50,$4C,$47,$43,$3F,$3B
    dc.b $38,$34,$32,$30,$2E,$2D,$2D,$2E,$2F,$31,$34,$38,$3C,$41,$47,$4D
    dc.b $54,$5B,$62,$6A,$72,$7A,$81,$88,$8F,$95,$9B,$A0,$A3,$A6,$A8,$A8
    dc.b $A7,$A5,$A2,$9D,$98,$91,$89,$80,$76,$6B,$60,$54,$48,$3C,$30,$24
    dc.b $19,$0E,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$17,$30,$4A,$65
    ; WAV 13: RESONANT FILTER (1,024-byte evolving $02..$FD PCM wavetable)
    dc.b $80,$AD,$D9,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$DE,$BC,$9B,$7A,$5A,$3C,$21,$0A,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$0C,$1F,$34,$4B,$62,$7B,$93,$AB,$C2,$D7,$EB,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$87,$75,$65,$58,$4F,$48,$46,$46
    dc.b $49,$4E,$55,$5D,$66,$70,$7A,$84,$8D,$95,$9C,$A2,$A6,$A9,$AA,$AA
    dc.b $A8,$A5,$A1,$9C,$97,$93,$8F,$8C,$8B,$8B,$8C,$8E,$92,$96,$9C,$A1
    dc.b $8F,$87,$7E,$74,$6B,$63,$5B,$56,$52,$51,$52,$56,$5C,$65,$6F,$7B
    dc.b $87,$95,$A2,$AF,$BA,$C4,$CC,$D1,$D4,$D3,$CF,$C8,$BD,$B0,$A2,$91
    dc.b $80,$6F,$5E,$50,$43,$38,$31,$2D,$2C,$2F,$34,$3C,$46,$51,$5E,$6B
    dc.b $79,$85,$45,$3E,$3A,$39,$3B,$41,$48,$52,$5C,$66,$70,$79,$80,$86
    dc.b $8A,$8C,$8C,$8A,$87,$83,$7E,$79,$75,$72,$6F,$6E,$6E,$70,$74,$78
    dc.b $7C,$81,$85,$88,$89,$88,$84,$7D,$73,$67,$59,$4A,$3B,$2C,$20,$16
    dc.b $10,$0E,$11,$18,$25,$35,$49,$60,$79,$92,$AA,$C0,$D3,$E1,$E9,$EB
    dc.b $E6,$DA,$C6,$AD,$8D,$6A,$44,$1D,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$13,$3F,$6C,$9A,$C5,$EB,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$DC
    dc.b $B0,$7E,$49,$12,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$3B
    dc.b $80,$C5,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$EE,$B7,$82
    dc.b $50,$24,$04,$04,$04,$04,$04,$04,$04,$15,$3B,$66,$94,$C1,$ED,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$E3,$BC,$96,$73,$53,$3A,$26
    dc.b $1A,$15,$17,$1F,$2D,$40,$56,$6E,$87,$A0,$B7,$CB,$DB,$E8,$EF,$F2
    dc.b $F0,$EA,$E0,$D4,$C5,$B6,$A7,$99,$8D,$83,$7C,$78,$77,$78,$7B,$7F
    dc.b $84,$88,$8C,$90,$92,$92,$91,$8E,$8B,$87,$82,$7D,$79,$76,$74,$74
    dc.b $76,$7A,$80,$87,$90,$9A,$A4,$AE,$B8,$BF,$C5,$C7,$C6,$C2,$BB,$7B
    dc.b $87,$95,$A2,$AF,$BA,$C4,$CC,$D1,$D4,$D3,$CF,$C8,$BD,$B0,$A2,$91
    dc.b $80,$6F,$5E,$50,$43,$38,$31,$2D,$2C,$2F,$34,$3C,$46,$51,$5E,$6B
    dc.b $79,$85,$91,$9B,$A4,$AA,$AE,$AF,$AE,$AA,$A5,$9D,$95,$8C,$82,$79
    dc.b $71,$5F,$64,$6A,$6E,$72,$74,$75,$75,$74,$71,$6D,$69,$64,$5F,$5B
    dc.b $58,$56,$56,$57,$5A,$5E,$64,$6B,$73,$7C,$86,$90,$9A,$A3,$AB,$B2
    dc.b $B7,$BA,$BA,$B8,$B1,$A8,$9B,$8B,$79,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$15,$29,$3E,$55,$6D,$85,$9E,$B5,$CC,$E1,$F4,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$F6,$DF,$C4,$A6,$86,$65,$44,$22,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$27,$53
    dc.b $80,$AD,$D9,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FA,$E5,$D0,$BC
    dc.b $A8,$95,$83,$72,$61,$51,$42,$35,$29,$1F,$16,$10,$0C,$0A,$0A,$0B
    dc.b $0F,$14,$19,$20,$28,$30,$39,$42,$3D,$3B,$3B,$3B,$3C,$3E,$41,$45
    dc.b $49,$4D,$51,$56,$5A,$5F,$63,$68,$6C,$71,$76,$7B,$80,$84,$88,$8B
    dc.b $8E,$90,$92,$92,$92,$92,$91,$90,$8E,$8C,$8A,$88,$85,$82,$7E,$7A
    dc.b $B1,$B3,$B5,$B7,$B8,$BA,$BB,$BC,$BD,$BE,$BE,$BF,$BE,$BE,$BD,$BC
    dc.b $BA,$B7,$B5,$B2,$AF,$AC,$A8,$A5,$A2,$9E,$9B,$97,$93,$8E,$8A,$85
    dc.b $80,$7B,$76,$72,$6D,$69,$65,$62,$5E,$5B,$58,$54,$51,$4E,$4B,$49
    dc.b $46,$44,$94,$94,$95,$95,$95,$95,$95,$95,$94,$93,$92,$90,$8E,$8C
    dc.b $8A,$88,$86,$84,$82,$80,$7D,$7B,$78,$74,$71,$6D,$69,$65,$60,$5C
    dc.b $58,$54,$50,$4C,$49,$45,$40,$3C,$37,$32,$2D,$28,$23,$1E,$19,$14
    dc.b $10,$0C,$08,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$07,$09,$0B,$0D,$10,$13,$18,$1F,$29,$36,$46,$58,$6B
    dc.b $80,$95,$A8,$BA,$CA,$D7,$E1,$E8,$ED,$F0,$F3,$F5,$F7,$F9,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$F8,$F4
    dc.b $F0,$EC,$E7,$E2,$DD,$D8,$D3,$CE,$C9,$C4,$C0,$BB,$B7,$B4,$B0,$AC
    dc.b $A8,$A4,$A0,$9B,$97,$93,$8F,$8C,$88,$85,$83,$80,$7E,$7C,$7A,$78
    dc.b $76,$74,$72,$70,$6E,$6D,$6C,$6B,$6B,$6B,$6B,$6B,$6B,$6C,$6C,$BC
    dc.b $BA,$B7,$B5,$B2,$AF,$AC,$A8,$A5,$A2,$9E,$9B,$97,$93,$8E,$8A,$85
    dc.b $80,$7B,$76,$72,$6D,$69,$65,$62,$5E,$5B,$58,$54,$51,$4E,$4B,$49
    dc.b $46,$44,$43,$42,$42,$41,$42,$42,$43,$44,$45,$46,$48,$49,$4B,$4D
    dc.b $4F,$86,$82,$7E,$7B,$78,$76,$74,$72,$70,$6F,$6E,$6E,$6E,$6E,$70
    dc.b $72,$75,$78,$7C,$80,$85,$8A,$8F,$94,$98,$9D,$A1,$A6,$AA,$AF,$B3
    dc.b $B7,$BB,$BF,$C2,$C4,$C5,$C5,$C5,$C3,$BE,$C7,$D0,$D8,$E0,$E7,$EC
    dc.b $F1,$F5,$F6,$F6,$F4,$F0,$EA,$E1,$D7,$CB,$BE,$AF,$9F,$8E,$7D,$6B
    dc.b $58,$44,$30,$1B,$06,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$27,$53
    ; WAV 14: SUB OCTAVE STACK (1,024-byte evolving $02..$FD PCM wavetable)
    dc.b $80,$8D,$9A,$A8,$B5,$C2,$CE,$DB,$E7,$F3,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$F9,$F6,$F3,$F0,$ED,$EA,$E7,$E5,$E3,$E0
    dc.b $DE,$DC,$DB,$D9,$D7,$D6,$D5,$D4,$D3,$D2,$D2,$D1,$D1,$D0,$D0,$D0
    dc.b $D0,$D0,$D0,$D0,$D0,$D0,$D0,$D0,$D0,$D0,$CF,$CF,$CE,$CE,$CD,$CC
    dc.b $CB,$C9,$C7,$C6,$C4,$C1,$BF,$BC,$B9,$B5,$B2,$AE,$A9,$A5,$A0,$9B
    dc.b $96,$91,$8B,$85,$7F,$79,$72,$6B,$65,$5E,$57,$50,$49,$42,$3B,$34
    dc.b $2D,$26,$1F,$19,$12,$0C,$06,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$06,$0C,$14,$1B,$23,$2C,$34,$3D,$46,$50,$59,$63,$6C,$76
    dc.b $80,$8A,$94,$9D,$A7,$B0,$BA,$C3,$CC,$D4,$DD,$E5,$EC,$F4,$FA,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FA,$F4,$EE,$E7,$E1,$DA
    dc.b $D3,$CC,$C5,$BE,$B7,$B0,$A9,$A2,$9B,$95,$8E,$87,$81,$7B,$75,$6F
    dc.b $6A,$65,$60,$5B,$57,$52,$4E,$4B,$47,$44,$41,$3F,$3C,$3A,$39,$37
    dc.b $35,$34,$33,$32,$32,$31,$31,$30,$30,$30,$30,$30,$30,$30,$30,$30
    dc.b $30,$30,$30,$30,$2F,$2F,$2E,$2E,$2D,$2C,$2B,$2A,$29,$27,$25,$24
    dc.b $22,$20,$1D,$1B,$19,$16,$13,$10,$0D,$0A,$07,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$0D,$19,$25,$32,$3E,$4B,$58,$66,$73
    dc.b $80,$8D,$9A,$A8,$B5,$C2,$CE,$DB,$E7,$F3,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$F9,$F6,$F3,$F0,$ED,$EA,$E7,$E5,$E3,$E0
    dc.b $DE,$DC,$DB,$D9,$D7,$D6,$D5,$D4,$D3,$D2,$D2,$D1,$D1,$D0,$D0,$D0
    dc.b $D0,$D0,$D0,$D0,$D0,$D0,$D0,$D0,$D0,$D0,$CF,$CF,$CE,$CE,$CD,$CC
    dc.b $CB,$C9,$C7,$C6,$C4,$C1,$BF,$BC,$B9,$B5,$B2,$AE,$A9,$A5,$A0,$9B
    dc.b $96,$91,$8B,$85,$7F,$79,$72,$6B,$65,$5E,$57,$50,$49,$42,$3B,$34
    dc.b $2D,$26,$1F,$19,$12,$0C,$06,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$06,$0C,$14,$1B,$23,$2C,$34,$3D,$46,$50,$59,$63,$6C,$76
    dc.b $80,$8A,$94,$9D,$A7,$B0,$BA,$C3,$CC,$D4,$DD,$E5,$EC,$F4,$FA,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FA,$F4,$EE,$E7,$E1,$DA
    dc.b $D3,$CC,$C5,$BE,$B7,$B0,$A9,$A2,$9B,$95,$8E,$87,$81,$7B,$75,$6F
    dc.b $6A,$65,$60,$5B,$57,$52,$4E,$4B,$47,$44,$41,$3F,$3C,$3A,$39,$37
    dc.b $35,$34,$33,$32,$32,$31,$31,$30,$30,$30,$30,$30,$30,$30,$30,$30
    dc.b $30,$30,$30,$30,$2F,$2F,$2E,$2E,$2D,$2C,$2B,$2A,$29,$27,$25,$24
    dc.b $22,$20,$1D,$1B,$19,$16,$13,$10,$0D,$0A,$07,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$0D,$19,$25,$32,$3E,$4B,$58,$66,$73
    ; WAV 15: ANALOG BRASS II (1,024-byte evolving $02..$FD PCM wavetable)
    dc.b $80,$BB,$F3,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$F8,$F3,$F1,$F0,$F1,$F3,$F7,$FA,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$F7,$F1,$EB,$E4,$DF,$DA,$D6,$D4,$D4,$D4,$D6,$D8,$DA,$DD
    dc.b $DE,$DF,$DF,$DD,$DA,$D6,$D2,$CD,$C8,$C3,$BF,$BC,$BA,$BA,$BA,$BB
    dc.b $BD,$BF,$C1,$C2,$C2,$C2,$C0,$BE,$BA,$B6,$B2,$AD,$A9,$A6,$A3,$A2
    dc.b $A1,$A1,$A2,$A4,$A5,$A7,$A8,$A8,$A7,$A6,$A4,$A0,$9D,$99,$94,$91
    dc.b $8D,$8B,$8A,$89,$89,$8A,$8B,$8D,$8E,$8F,$8F,$8F,$8D,$8B,$88,$84
    dc.b $80,$7C,$78,$75,$73,$71,$71,$71,$72,$73,$75,$76,$77,$77,$76,$75
    dc.b $72,$6F,$6C,$67,$63,$60,$5C,$5A,$59,$58,$58,$59,$5B,$5C,$5E,$5F
    dc.b $5F,$5E,$5D,$5A,$57,$53,$4E,$4A,$46,$43,$40,$3E,$3E,$3E,$40,$41
    dc.b $43,$45,$46,$46,$46,$44,$41,$3D,$38,$33,$2F,$2A,$26,$23,$22,$21
    dc.b $22,$23,$26,$28,$2A,$2C,$2C,$2B,$29,$26,$21,$1C,$15,$0F,$0A,$05
    dc.b $04,$04,$04,$04,$04,$06,$09,$0C,$0F,$10,$0F,$0C,$07,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$0F,$46
    dc.b $80,$BA,$F1,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$F9,$F4,$F1,$F1,$F1,$F4,$F7,$FA,$FC,$FC,$FC,$FC
    dc.b $FC,$FB,$F6,$F1,$EB,$E5,$DF,$DA,$D7,$D5,$D4,$D5,$D6,$D8,$DA,$DC
    dc.b $DE,$DE,$DE,$DC,$DA,$D6,$D1,$CD,$C8,$C3,$C0,$BD,$BB,$BA,$BA,$BB
    dc.b $BD,$BF,$C0,$C1,$C2,$C1,$C0,$BD,$BA,$B6,$B2,$AE,$AA,$A6,$A4,$A2
    dc.b $A2,$A2,$A3,$A4,$A5,$A6,$A7,$A8,$A7,$A5,$A3,$A0,$9C,$99,$95,$91
    dc.b $8E,$8C,$8A,$89,$8A,$8A,$8B,$8D,$8E,$8F,$8F,$8E,$8D,$8A,$87,$84
    dc.b $80,$7C,$79,$76,$73,$72,$71,$71,$72,$73,$75,$76,$76,$76,$76,$74
    dc.b $72,$6F,$6B,$67,$64,$60,$5D,$5B,$59,$59,$59,$5A,$5B,$5C,$5D,$5E
    dc.b $5E,$5E,$5C,$59,$56,$52,$4E,$4A,$46,$43,$41,$3F,$3F,$3F,$40,$41
    dc.b $43,$44,$45,$45,$45,$43,$40,$3C,$38,$33,$2F,$2B,$27,$24,$23,$22
    dc.b $23,$24,$26,$28,$2A,$2B,$2B,$2A,$28,$25,$20,$1B,$15,$10,$0A,$06
    dc.b $04,$04,$04,$04,$04,$06,$09,$0C,$0E,$0E,$0D,$0A,$06,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$14,$49
    dc.b $80,$B7,$EC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FB,$F6,$F4,$F3,$F3,$F5,$F7,$FA,$FC,$FC,$FC,$FC
    dc.b $FC,$F9,$F5,$F0,$EB,$E5,$E0,$DC,$D9,$D6,$D6,$D6,$D7,$D8,$DA,$DC
    dc.b $DD,$DD,$DD,$DB,$D8,$D5,$D1,$CD,$C8,$C4,$C1,$BE,$BC,$BB,$BB,$BC
    dc.b $BD,$BF,$C0,$C0,$C1,$C0,$BE,$BC,$B9,$B6,$B2,$AE,$AA,$A7,$A5,$A3
    dc.b $A3,$A3,$A3,$A4,$A5,$A6,$A7,$A6,$A6,$A4,$A2,$9F,$9C,$99,$95,$92
    dc.b $8F,$8D,$8B,$8A,$8A,$8B,$8C,$8D,$8D,$8E,$8E,$8D,$8B,$89,$87,$83
    dc.b $80,$7D,$79,$77,$75,$73,$72,$72,$73,$73,$74,$75,$76,$75,$75,$73
    dc.b $71,$6E,$6B,$67,$64,$61,$5E,$5C,$5A,$5A,$5A,$5A,$5B,$5C,$5D,$5D
    dc.b $5D,$5C,$5B,$58,$55,$52,$4E,$4B,$47,$44,$42,$41,$40,$40,$41,$42
    dc.b $43,$44,$44,$44,$43,$41,$3F,$3B,$38,$33,$2F,$2C,$28,$26,$24,$24
    dc.b $24,$25,$26,$27,$29,$29,$29,$28,$26,$23,$1F,$1A,$15,$10,$0C,$08
    dc.b $05,$04,$04,$04,$04,$06,$09,$0A,$0C,$0C,$0A,$07,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$1B,$4D
    dc.b $80,$B3,$E5,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC
    dc.b $FC,$FC,$FC,$FC,$FC,$FA,$F7,$F5,$F5,$F6,$F8,$F9,$FB,$FC,$FC,$FC
    dc.b $FA,$F7,$F4,$EF,$EB,$E6,$E2,$DE,$DB,$D9,$D8,$D7,$D8,$D9,$DA,$DB
    dc.b $DB,$DB,$DB,$D9,$D7,$D4,$D0,$CD,$C9,$C5,$C2,$C0,$BE,$BD,$BD,$BD
    dc.b $BE,$BE,$BF,$BF,$BF,$BE,$BD,$BB,$B8,$B5,$B2,$AE,$AB,$A9,$A7,$A5
    dc.b $A4,$A4,$A4,$A4,$A5,$A5,$A5,$A5,$A4,$A3,$A1,$9E,$9C,$99,$96,$93
    dc.b $90,$8E,$8D,$8C,$8C,$8C,$8C,$8C,$8D,$8D,$8C,$8B,$8A,$88,$86,$83
    dc.b $80,$7D,$7A,$78,$76,$75,$74,$73,$73,$74,$74,$74,$74,$74,$73,$72
    dc.b $70,$6D,$6A,$67,$65,$62,$5F,$5D,$5C,$5B,$5B,$5B,$5B,$5C,$5C,$5C
    dc.b $5B,$5B,$59,$57,$54,$51,$4E,$4B,$48,$46,$44,$42,$42,$41,$41,$42
    dc.b $42,$43,$43,$42,$41,$3F,$3D,$3A,$37,$33,$30,$2D,$2A,$28,$26,$26
    dc.b $25,$26,$26,$27,$27,$28,$27,$26,$24,$21,$1D,$19,$15,$11,$0D,$0A
    dc.b $08,$06,$05,$05,$06,$07,$08,$09,$09,$08,$06,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04
    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$25,$52
    ; WAV 16: CHORUS PWM LEAD (1,024-byte evolving $02..$FD PCM wavetable)
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6
    dc.b $F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$F6,$0A,$0A,$0A,$0A,$0A
    dc.b $0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A,$0A
    even                        ; Align PCMWaveNames after PCMWaveBank (read via 32-bit adda.l) ; [WAV-v392]
PCMWaveNames:                   ; 28-byte HUD labels for WAV 00..16 + external WAV 017+          ; [WAV-v392]
    dc.b 'WAV 00: FAIRLIGHT CHOIR     '
    dc.b 'WAV 01: PPG BELL WAVE       '
    dc.b 'WAV 02: SUPER SAW STACK     '
    dc.b 'WAV 03: VOX FORMANT AAH     '
    dc.b 'WAV 04: ANALOG PWM LEAD     '
    dc.b 'WAV 05: ORCHESTRA HIT       '
    dc.b 'WAV 06: FM METALLIC CLAV    '
    dc.b 'WAV 07: SUB OCTAVE SINE     '
    dc.b 'WAV 08: DETUNED SUPERSAW    '
    dc.b 'WAV 09: CHORUS PULSE PWM    '
    dc.b 'WAV 10: CRYSTAL BELL TINE   '
    dc.b 'WAV 11: ADDITIVE ORGAN      '
    dc.b 'WAV 12: ENSEMBLE CHOIR II   '
    dc.b 'WAV 13: RESONANT FILTER     '
    dc.b 'WAV 14: SUB OCTAVE STACK    '
    dc.b 'WAV 15: ANALOG BRASS II     '
    dc.b 'WAV 16: CHORUS PWM LEAD     '
    even                        ; Keep word alignment before Section 4 routines               ; [WAV-v392]
; SECTION 4: SCALE AUDITIONER, DUAL-BANK YM2612 WRITERS & 12-PATCH FM BANK
; ----------------------------------------------------------------------------
PlayScale:
    jsr     StopAlbum
    move.b  #$2B,d0
    move.b  #$00,d1             ; Disable DAC mode for Scale audition
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0
    lea     ScaleTable,a0
    adda.l  d0,a0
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
    jsr     YMWrite0
    clr.w   d4
    move.b  (a4,d6.w),d4
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts,a0
    clr.w   d1
    move.b  (a0,d0.w),d1
    add.w   d1,d4
    move.w  #4,d2
    cmpi.w  #12,d4
    blt.w   .OctOK
    subi.w  #12,d4
    addq.w  #1,d2
.OctOK:
    lea     RAM_ROT_FNUM,a0     ; Cached 13-word FNum table for active Hz & rotation
    add.w   d4,d4
    move.w  (a0,d4.w),d3
    lsl.w   #3,d2
    move.w  d3,d1
    lsr.w   #8,d1
    or.b    d2,d1
    move.b  #$A4,d0
    jsr     YMWrite0
    move.b  #$A0,d0
    move.b  d3,d1
    jsr     YMWrite0
    cmpi.w  #2,RAM_MODE
    bne.w   .PsFmKeyOn
    clr.w   d4
    move.b  (a4,d6.w),d4
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts,a0
    clr.w   d1
    move.b  (a0,d0.w),d1
    add.w   d1,d4
    move.w  RAM_PCM_OCT,d2
    mulu.w  #12,d2
    add.w   d2,d4
    lsl.w   #4,d4
    move.w  d4,RAM_SLIDE_CUR
    jsr     TriggerPCMWave      ; Audition scale step with active [PCM] wavetable!
    bra.w   .PsLitStep
.PsFmKeyOn:
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
.PsLitStep:
    clr.w   d0
    move.b  (a4,d6.w),d0
    cmpi.w  #12,d0
    blt.w   .LitOK
    subi.w  #12,d0
.LitOK:
    move.w  d0,RAM_LEAD_PC
    move.w  d6,-(sp)
    jsr     DrawScreen
    move.w  (sp)+,d6
    lea     RAM_NOTE_BUF,a4
    moveq   #10,d7
.HoldFrame:
    jsr     WaitVBlankAndPumpDAC
    jsr     ReadJoypad
    tst.w   RAM_PAD_NEW
    bne.w   .PlayAbort
    dbf     d7,.HoldFrame
    addq.w  #1,d6
    bra.w   .PlayStep
.PlayAbort:
    clr.w   RAM_PCM_ACTIVE
    jsr     SyncPCMToZ80
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.w  #$FFFF,RAM_LEAD_PC
    rts
.PlayFinish:
    clr.w   RAM_PCM_ACTIVE
    jsr     SyncPCMToZ80
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.w  #$FFFF,RAM_LEAD_PC
    rts

InitYM2612:
    move.b  #$22,d0
    move.b  #$0B,d1             ; Hardware LFO vibrato (~5.5 Hz)
    jsr     YMWrite0
    move.b  #$27,d0
    move.b  #$00,d1
    jsr     YMWrite0
    moveq   #0,d0
    moveq   #0,d1
    jsr     LoadFMPatch0
    rts

    ifne    HAS_FM32_BANK           ; THIRTYTWOBIT-FM: Slot 6 ($A130FD) FM patch & name resolvers ; [FM32-BANK-v400]
FM32_SelectSlot6Page:               ; THIRTYTWOBIT-FM: d0.l >= 512 -> d1.w=page, d0.w=local idx     ; [FM32-BANK-v400]
    subi.l  #512,d0                 ; THIRTYTWOBIT-FM: zero-base overflow patch index (0..2,417,540) ; [FM32-BANK-v400]
    moveq   #FM32_FIRST_PAGE,d1     ; THIRTYTWOBIT-FM: start at SSF2 Page 7 ($300000-$37FFFF)       ; [FM32-BANK-v400]
.Fm32DivLp:                         ; THIRTYTWOBIT-FM: 32-bit subtract loop (avoids 16-bit divu wrap) ; [FM32-BANK-v400]
    cmpi.l  #FM32_PER_PAGE,d0       ; THIRTYTWOBIT-FM: is remaining index < 9,709 patches/page?     ; [FM32-BANK-v400]
    blo.w   .Fm32DivDone            ; THIRTYTWOBIT-FM: yes -> d1.w = page, d0.w = local idx 0..9708 ; [FM32-BANK-v400]
    subi.l  #FM32_PER_PAGE,d0       ; THIRTYTWOBIT-FM: subtract 1 page (9,709 patches)              ; [FM32-BANK-v400]
    addq.w  #1,d1                   ; THIRTYTWOBIT-FM: advance to next SSF2 physical page           ; [FM32-BANK-v400]
    bra.w   .Fm32DivLp              ; THIRTYTWOBIT-FM: continue 32-bit page division                ; [FM32-BANK-v400]
.Fm32DivDone:                       ; THIRTYTWOBIT-FM: map SSF2 Slot 6 ($A130FD) if page changed    ; [FM32-BANK-v400]
    cmp.w   RAM_FM32_CUR_PAGE,d1    ; THIRTYTWOBIT-FM: is page d1 already mapped in Slot 6?         ; [FM32-BANK-v400]
    beq.w   .Fm32PageOK             ; THIRTYTWOBIT-FM: yes -> skip $A130FD write                    ; [FM32-BANK-v400]
    move.w  d1,RAM_FM32_CUR_PAGE    ; THIRTYTWOBIT-FM: cache active Slot 6 page in Work RAM         ; [FM32-BANK-v400]
    ifne    HAS_FEVERDREAM_2TB      ; FEVERDREAM (>32GB..2TB): 32-bit Slot 6 page write ($A130FC)     ; [FEVERDREAM-v403]
    andi.l  #$0000FFFF,d1           ; FEVERDREAM: zero-extend 16-bit page index to 32-bit longword  ; [FEVERDREAM-v403]
    move.l  d1,$A130FC              ; FEVERDREAM: map Slot 6 ($300000-$37FFFF) to 32-bit page d1.l  ; [FEVERDREAM-v403]
    else                            ; FEVERDREAM: fall back to 16-bit XTE or 8-bit SSF2 Slot 6      ; [FEVERDREAM-v403]
    ifne    HAS_XTE_EXPERIMENTAL    ; XTE-EXPERIMENTAL: 16-bit Slot 6 page write ($A130FC)          ; [XTE-EXP-v401]
    move.w  d1,$A130FC              ; XTE-EXPERIMENTAL: map Slot 6 ($300000-$37FFFF) to 16-bit pg   ; [XTE-EXP-v401]
    else                            ; Standard 8-bit SSF2 Slot 6 write
    move.b  d1,$A130FD              ; THIRTYTWOBIT-FM: map Slot 6 ($300000-$37FFFF) to page d1      ; [FM32-BANK-v400]
    endc                            ; XTE-EXPERIMENTAL: end 16-bit Slot 6 page write                ; [XTE-EXP-v401]
    endc                            ; FEVERDREAM: end 32-bit Slot 6 page write                      ; [FEVERDREAM-v403]
.Fm32PageOK:                        ; THIRTYTWOBIT-FM: return d0.w = local patch index (0..9708)    ; [FM32-BANK-v400]
    rts                             ; THIRTYTWOBIT-FM: return to FM32_Resolve*                      ; [FM32-BANK-v400]
FM32_ResolvePatchAddr:              ; THIRTYTWOBIT-FM: d0.l patch -> a0=26B YM2612 data ptr         ; [FM32-BANK-v400]
    cmpi.l  #512,d0                 ; THIRTYTWOBIT-FM: pinned Bank 0 (0..511) or banked (512+)?     ; [FM32-BANK-v400]
    bcc.w   .Fm32PatchSlot6         ; THIRTYTWOBIT-FM: >= 512 -> resolve inside Slot 6 ($300000)    ; [FM32-BANK-v400]
    mulu.w  #26,d0                  ; THIRTYTWOBIT-FM: 26B stride in pinned Bank 0 FMPatchBank      ; [FM32-BANK-v400]
    lea     FMPatchBank,a0          ; THIRTYTWOBIT-FM: base of pinned Bank 0 FMPatchBank            ; [FM32-BANK-v400]
    adda.l  d0,a0                   ; THIRTYTWOBIT-FM: a0 -> 26B YM2612 patch data                  ; [FM32-BANK-v400]
    rts                             ; THIRTYTWOBIT-FM: return a0                                    ; [FM32-BANK-v400]
.Fm32PatchSlot6:                    ; THIRTYTWOBIT-FM: resolve 26B patch data in Slot 6 ($300000)   ; [FM32-BANK-v400]
    bsr.w   FM32_SelectSlot6Page    ; THIRTYTWOBIT-FM: map page -> d0.w = local idx (0..9708)       ; [FM32-BANK-v400]
    mulu.w  #26,d0                  ; THIRTYTWOBIT-FM: 26B * local_idx (max 252,408)                ; [FM32-BANK-v400]
    addi.l  #$00300000,d0           ; THIRTYTWOBIT-FM: Slot 6 base ($300000, data at offset +0)     ; [FM32-BANK-v400]
    movea.l d0,a0                   ; THIRTYTWOBIT-FM: a0 -> banked 26B YM2612 patch data           ; [FM32-BANK-v400]
    rts                             ; THIRTYTWOBIT-FM: return a0                                    ; [FM32-BANK-v400]
FM32_ResolveNameAddr:               ; THIRTYTWOBIT-FM: d0.l patch -> a0=28B HUD name ptr            ; [FM32-BANK-v400]
    cmpi.l  #512,d0                 ; THIRTYTWOBIT-FM: pinned Bank 0 (0..511) or banked (512+)?     ; [FM32-BANK-v400]
    bcc.w   .Fm32NameSlot6          ; THIRTYTWOBIT-FM: >= 512 -> resolve inside Slot 6 ($33DA12)    ; [FM32-BANK-v400]
    mulu.w  #28,d0                  ; THIRTYTWOBIT-FM: 28B stride in pinned Bank 0 PatchNames       ; [FM32-BANK-v400]
    lea     PatchNames,a0           ; THIRTYTWOBIT-FM: base of pinned Bank 0 PatchNames             ; [FM32-BANK-v400]
    adda.l  d0,a0                   ; THIRTYTWOBIT-FM: a0 -> 28B HUD name string                    ; [FM32-BANK-v400]
    rts                             ; THIRTYTWOBIT-FM: return a0                                    ; [FM32-BANK-v400]
.Fm32NameSlot6:                     ; THIRTYTWOBIT-FM: resolve 28B HUD name in Slot 6 ($33DA12)     ; [FM32-BANK-v400]
    bsr.w   FM32_SelectSlot6Page    ; THIRTYTWOBIT-FM: map page -> d0.w = local idx (0..9708)       ; [FM32-BANK-v400]
    mulu.w  #28,d0                  ; THIRTYTWOBIT-FM: 28B * local_idx (max 271,824)                ; [FM32-BANK-v400]
    addi.l  #$0033DA12,d0           ; THIRTYTWOBIT-FM: Slot 6 base ($300000) + 9709*26 ($3DA12)     ; [FM32-BANK-v400]
    movea.l d0,a0                   ; THIRTYTWOBIT-FM: a0 -> banked 28B HUD name string             ; [FM32-BANK-v400]
    rts                             ; THIRTYTWOBIT-FM: return a0                                    ; [FM32-BANK-v400]
    endc                            ; THIRTYTWOBIT-FM: end Slot 6 FM patch & name resolvers         ; [FM32-BANK-v400]
LoadFMPatch0:                                           ;same ; Load Bank 0 FM patch
    move.w  d1,d4                                       ;same ; Save target FM channel
    ifne    HAS_FM32_BANK           ; THIRTYTWOBIT-FM: resolve 26B patch via Slot 6 when banked     ; [FM32-BANK-v400]
    andi.l  #$0000FFFF,d0           ; THIRTYTWOBIT-FM: zero-extend 16-bit patch index d0.w          ; [FM32-BANK-v400]
    bsr.w   FM32_ResolvePatchAddr   ; THIRTYTWOBIT-FM: map Slot 6 if >=512 & set a0 -> 26B data     ; [FM32-BANK-v400]
    else                            ; Standard linear FMPatchBank lookup
    mulu.w  #26,d0              ; 32-bit product d0.l (supports 30,000+ patches!) ; [TFI-v348]
    lea     FMPatchBank,a0                              ;same ; Base of FMPatchBank
    adda.l  d0,a0               ; 32-bit adda.l avoids 64KB word-offset wrap!   ; [TFI-v348]
    endc                            ; THIRTYTWOBIT-FM: end LoadFMPatch0 address resolve             ; [FM32-BANK-v400]
    lea     FMRegOffsets,a1
    move.w  RAM_GTR_WARP,d0     ; Default to [GTR] warp
    move.w  RAM_ARTIC_MODE,d2
    cmpi.w  #2,d2
    beq.w   .Lfp0ChkLayer
    cmpi.w  #3,d2
    beq.w   .Lfp0ChkLayer
    cmpi.w  #4,d2
    beq.w   .Lfp0ChkLayer
    cmpi.w  #6,d2
    beq.w   .Lfp0ChkLayer
    cmpi.w  #7,d2
    beq.w   .Lfp0ChkLayer
    cmpi.w  #8,d2
    beq.w   .Lfp0ChkLayer
    cmpi.w  #9,d2
    beq.w   .Lfp0ChkLayer
    cmpi.w  #10,d2
    beq.w   .Lfp0ChkLayer
    cmpi.w  #11,d2
    beq.w   .Lfp0ChkLayer
    cmpi.w  #1,RAM_MODE         ; Single-slot modes: RAM_MODE 1 = [PNO]
    bne.w   .Lfp0Dispatch
    move.w  RAM_PNO_WARP,d0
    bra.w   .Lfp0Dispatch
.Lfp0ChkLayer:                  ; Layered modes: Ch2 (d4=1) is [PNO], Ch1/Ch3 (d4!=1) is [GTR]
    cmpi.w  #1,d4
    bne.w   .Lfp0Dispatch
    move.w  RAM_PNO_WARP,d0
.Lfp0Dispatch:
    tst.w   d0
    beq.w   .Lfp0RegOK          ; 0 = OFF (NORMAL)
    cmpi.w  #1,d0
    beq.w   .Lfp0Myst           ; 1 = MYST
    cmpi.w  #2,d0
    beq.w   .Lfp0Alien          ; 2 = ALIEN
    bra.w   .Lfp0Drift          ; 3 = DRIFT
.Lfp0Drift:
    lea     FMRegOffsetsAlien,a1 ; Runtime $70 <-> $80 swap on true 35/36/37 bytes (v259 shimmer)
    bra.w   .Lfp0RegOK
.Lfp0Alien:                                             ;same ; ALIEN warp handler
    cmpa.l  #(FMPatchBank+128*26),a0                    ;same ; Below WOPN slot 128?
    bcs.w   .Lfp0Drift          ; CC0 0..39 -> runtime $70 <-> $80 swap          ; [TFI-v348]
    cmpa.l  #(FMPatchBank+256*26),a0 ; At or above slot 256 (.tfi / extra banks)?  ; [TFI-v348]
    bcc.w   .Lfp0Drift          ; TFI 512+ -> runtime $70 <-> $80 swap           ; [TFI-v348]
    adda.l  #256*26,a0          ; WOPN 128..255 -> exact v257 WopnAlienBank      ; [TFI-v348]
    bra.w   .Lfp0RegOK                                  ;same ; Write warped registers
.Lfp0Myst:                                              ;same ; MYST warp handler
    cmpa.l  #(FMPatchBank+128*26),a0                    ;same ; Below WOPN slot 128?
    bcs.w   .Lfp0MystCC0                                ;same ; CC0 -> Op2<->Op3 swap
    cmpa.l  #(FMPatchBank+256*26),a0 ; At or above slot 256 (.tfi / extra banks)?  ; [TFI-v348]
    bcc.w   .Lfp0MystCC0        ; TFI 512+ -> runtime Op2<->Op3 swap             ; [TFI-v348]
    adda.l  #128*26,a0          ; WOPN 128..255 -> exact v249 WopnWarpBank       ; [TFI-v348]
    bra.w   .Lfp0RegOK
.Lfp0MystCC0:
    lea     FMRegOffsetsWarp,a1
.Lfp0RegOK:
    moveq   #23,d2
.Reg0Loop:
    move.b  (a1)+,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    jsr     YMWrite0
    dbf     d2,.Reg0Loop
    move.b  #$B0,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    jsr     YMWrite0
    move.b  #$B4,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    move.w  RAM_STEREO_MODE,d2  ; 0=NORMAL, 1=OB-XA WIDE (L/R/C), 2=PING-PONG (L<->R)
    beq.w   .NormPan0
    andi.b  #$3F,d1             ; Keep AMS/PMS LFO sensitivity bits, clear L/R bits
    cmpi.w  #3,d2               ; Is STEREO PAN set to PIANO 5-V (3) or PIANO 88(1-V) (4)?
    bge.w   .ObCh3              ; Yes: default $B4 to Center ($C0) until WriteVoicePitch pans by pitch
    cmpi.w  #2,d2
    beq.w   .PingPongPan
    tst.b   d4                  ; Mode 1 (OB-XA WIDE): Ch1 Left ($80), Ch2 Right ($40), Ch3 Center ($C0)
    bne.w   .ObChkCh2
    ori.b   #$80,d1
    bra.w   .Pan0OK
.ObChkCh2:
    cmpi.b  #1,d4
    bne.w   .ObCh3
    ori.b   #$40,d1
    bra.w   .Pan0OK
.ObCh3:
    ori.b   #$C0,d1
    bra.w   .Pan0OK
.PingPongPan:                   ; Mode 2 (PING-PONG): alternate Hard Left ($80) / Hard Right ($40)
    eori.w  #1,RAM_PAN_FLIP
    beq.w   .PpRight
    ori.b   #$80,d1
    bra.w   .Pan0OK
.PpRight:
    ori.b   #$40,d1
    bra.w   .Pan0OK
.NormPan0:
    cmpi.b  #1,d4
    bne.w   .Pan0OK
    andi.b  #$7F,d1
.Pan0OK:
    clr.w   d2
    move.b  d4,d2               ; FM channel index 0..2 (Lead / Harmony / Chord)
    jsr     ApplyAutoVibB4      ; Apply role-varied or uniform AUTO VIBRATO bits
    jsr     YMWrite0
    rts

LoadFMPatch1:                                           ;same ; Load Bank 1 FM patch
    move.w  d1,d4                                       ;same ; Save Bank 1 channel
    ifne    HAS_FM32_BANK           ; THIRTYTWOBIT-FM: resolve Bank 1 26B patch via Slot 6          ; [FM32-BANK-v400]
    andi.l  #$0000FFFF,d0           ; THIRTYTWOBIT-FM: zero-extend 16-bit patch index d0.w          ; [FM32-BANK-v400]
    bsr.w   FM32_ResolvePatchAddr   ; THIRTYTWOBIT-FM: map Slot 6 if >=512 & set a0 -> 26B data     ; [FM32-BANK-v400]
    else                            ; Standard linear FMPatchBank lookup
    mulu.w  #26,d0              ; 32-bit product d0.l for 30,000+ patches        ; [TFI-v348]
    lea     FMPatchBank,a0                              ;same ; Base of FMPatchBank
    adda.l  d0,a0               ; 32-bit adda.l avoids 64KB word-offset wrap!   ; [TFI-v348]
    endc                            ; THIRTYTWOBIT-FM: end LoadFMPatch1 address resolve             ; [FM32-BANK-v400]
    lea     FMRegOffsets,a1
    move.w  RAM_PNO_WARP,d0     ; Bank 1 Ch4 hosts [PNO] layer in [DUAL+]/[TRPL+]/[P+ARP]
    cmpi.w  #5,RAM_ARTIC_MODE
    bne.w   .Lfp1Dispatch
    tst.w   RAM_MODE            ; In [P+ARP], [PNO] mode arpeggiates [GTR] on Bank 1 Ch4
    beq.w   .Lfp1Dispatch
    move.w  RAM_GTR_WARP,d0
.Lfp1Dispatch:
    tst.w   d0
    beq.w   .Lfp1RegOK
    cmpi.w  #1,d0
    beq.w   .Lfp1Myst
    cmpi.w  #2,d0
    beq.w   .Lfp1Alien
    bra.w   .Lfp1Drift
.Lfp1Drift:
    lea     FMRegOffsetsAlien,a1
    bra.w   .Lfp1RegOK
.Lfp1Alien:                                             ;same ; Bank 1 ALIEN warp
    cmpa.l  #(FMPatchBank+128*26),a0                    ;same ; Below WOPN slot 128?
    bcs.w   .Lfp1Drift                                  ;same ; CC0 -> $70<->$80 swap
    cmpa.l  #(FMPatchBank+256*26),a0 ; At or above slot 256 (.tfi / extra banks)?  ; [TFI-v348]
    bcc.w   .Lfp1Drift          ; TFI 512+ -> runtime $70 <-> $80 swap           ; [TFI-v348]
    adda.l  #256*26,a0          ; WOPN 128..255 -> exact v257 WopnAlienBank      ; [TFI-v348]
    bra.w   .Lfp1RegOK                                  ;same ; Write warped registers
.Lfp1Myst:                                              ;same ; Bank 1 MYST warp
    cmpa.l  #(FMPatchBank+128*26),a0                    ;same ; Below WOPN slot 128?
    bcs.w   .Lfp1MystCC0                                ;same ; CC0 -> Op2<->Op3 swap
    cmpa.l  #(FMPatchBank+256*26),a0 ; At or above slot 256 (.tfi / extra banks)?  ; [TFI-v348]
    bcc.w   .Lfp1MystCC0        ; TFI 512+ -> runtime Op2<->Op3 swap             ; [TFI-v348]
    adda.l  #128*26,a0          ; WOPN 128..255 -> exact v249 WopnWarpBank       ; [TFI-v348]
    bra.w   .Lfp1RegOK
.Lfp1MystCC0:
    lea     FMRegOffsetsWarp,a1
.Lfp1RegOK:
    moveq   #23,d2
.Reg1Loop:
    move.b  (a1)+,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    jsr     YMWrite1
    dbf     d2,.Reg1Loop
    move.b  #$B0,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    jsr     YMWrite1
    move.b  #$B4,d0
    add.b   d4,d0
    move.b  (a0)+,d1
    clr.w   d2
    move.b  d4,d2
    addq.w  #3,d2               ; FM channel index 3..4 (Chord 3 / Bass)
    jsr     ApplyAutoVibB4      ; Apply role-varied or uniform AUTO VIBRATO bits
    jsr     YMWrite1
    rts

YMWrite0:
    move.w  #$0100,Z80_BUSREQ   ; Pause Z80 DAC loop briefly during 68000 FM register write
.Bus0:
    btst    #0,Z80_BUSREQ
    bne.w   .Bus0
.Busy0:
    btst    #7,YM_A0
    bne.w   .Busy0
    move.b  d0,YM_A0                                    ;same ; Write Bank 0 address
    nop                                                 ;same ; YM2612 address setup delay
    nop                                                 ;same ; YM2612 address setup delay
    move.b  d1,YM_D0                                    ;same ; Write Bank 0 data
    cmpi.w  #2,RAM_EXP_LINK_ON  ; Option 2/3 BUS HOLD (YM) active?                    ; [EXP-v340]
    bne.w   .NoExpYm0           ; No -> skip remote $404000 write                     ; [EXP-v340]
    cmpi.w  #2,RAM_LINK_ROLE    ; Is console MASTER UNISON (2)?                       ; [EXP-v340]
    bne.w   .NoExpYm0           ; Only MASTER UNISON mirrors YM2612 to Slave bus      ; [EXP-v340]
    move.b  d0,EXP_YM_A0        ; Mirror Bank 0 addr to Console 2 YM2612 ($404000)    ; [EXP-v340]
    nop                         ; Remote YM2612 address setup delay                   ; [EXP-v340]
    nop                         ; Remote YM2612 address setup delay                   ; [EXP-v340]
    move.b  d1,EXP_YM_D0        ; Mirror Bank 0 data to Console 2 YM2612 ($404001)    ; [EXP-v340]
.NoExpYm0:                      ; Continue local YMWrite0                             ; [EXP-v340]
.Wait0:
    btst    #7,YM_A0
    bne.w   .Wait0
    tst.w   RAM_PCM_ACTIVE
    beq.w   .Ym0Hold
    move.w  #$0000,Z80_BUSREQ
.Ym0Hold:
    cmpi.b  #$28,d0             ; Was this a YM2612 Key-On/Key-Off ($28) register write?
    bne.w   .Ym0Ret             ; No: return immediately with zero overhead
    tst.b   d1                  ; Was Ch0 ($00) just keyed off (all operator bits 7..4 == 0)?
    bne.w   .Ym0Ret             ; No: return immediately
    cmpi.w  #4,RAM_STEREO_MODE  ; Is STEREO PAN set to PIANO 88(1-V) (Mode 4)?
    bne.w   .Ym0Ret             ; No: return immediately
    moveq   #$01,d1             ; Yes: also Key-Off Ch1 ($01) Right stereo partner in lockstep!
    bra.w   YMWrite0            ; Write $28 = $01 to silence Ch1 cleanly on note release
.Ym0Ret:
    rts                         ; Return to caller

YMWrite1:
    move.w  #$0100,Z80_BUSREQ
.Bus1:
    btst    #0,Z80_BUSREQ
    bne.w   .Bus1
.Busy1:
    btst    #7,YM_A0
    bne.w   .Busy1
    move.b  d0,YM_A1                                    ;same ; Write Bank 1 address
    nop                                                 ;same ; YM2612 address setup delay
    nop                                                 ;same ; YM2612 address setup delay
    move.b  d1,YM_D1                                    ;same ; Write Bank 1 data
    cmpi.w  #2,RAM_EXP_LINK_ON  ; Option 2/3 BUS HOLD (YM) active?                    ; [EXP-v340]
    bne.w   .NoExpYm1           ; No -> skip remote $404002 write                     ; [EXP-v340]
    cmpi.w  #2,RAM_LINK_ROLE    ; Is console MASTER UNISON (2)?                       ; [EXP-v340]
    bne.w   .NoExpYm1           ; Only MASTER UNISON mirrors YM2612 to Slave bus      ; [EXP-v340]
    move.b  d0,EXP_YM_A1        ; Mirror Bank 1 addr to Console 2 YM2612 ($404002)    ; [EXP-v340]
    nop                         ; Remote YM2612 address setup delay                   ; [EXP-v340]
    nop                         ; Remote YM2612 address setup delay                   ; [EXP-v340]
    move.b  d1,EXP_YM_D1        ; Mirror Bank 1 data to Console 2 YM2612 ($404003)    ; [EXP-v340]
.NoExpYm1:                      ; Continue local YMWrite1                             ; [EXP-v340]
.Wait1:
    btst    #7,YM_A0
    bne.w   .Wait1
    tst.w   RAM_PCM_ACTIVE
    beq.w   .Ym1Hold
    move.w  #$0000,Z80_BUSREQ
.Ym1Hold:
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
; WHY FMRegOffsetsWarp EXISTS:
; Swapping Op 2 ($34,$44,$54,$64,$74,$84) and Op 3 ($38,$48,$58,$68,$78,$88) routes slow
; modulator envelopes onto carrier slots, creating evolving 10+ second otherworldly textures.
FMRegOffsetsWarp:
    dc.b $30,$38,$34,$3C,$40,$48,$44,$4C,$50,$58,$54,$5C
    dc.b $60,$68,$64,$6C,$70,$78,$74,$7C,$80,$88,$84,$8C
; WHY FMRegOffsetsAlien EXISTS:
; Swapping D2R ($70..$7C) and SL/RR ($80..$8C) reproduces the v257 Aliens/Aliens 2
; deep-space sci-fi SFX timbre and long evolving release tail on demand.
FMRegOffsetsAlien:
    dc.b $30,$34,$38,$3C,$40,$44,$48,$4C,$50,$54,$58,$5C
    dc.b $60,$64,$68,$6C,$80,$84,$88,$8C,$70,$74,$78,$7C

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
    ; Patch 32: 1984 Oberheim OB-Xa Jump Saw-Brass (Algo 5, FB 7, Twin-Detuned Brass Bite)
    dc.b $71,$31,$01,$02,$12,$0E,$10,$00,$9C,$9A,$9B,$9D
    dc.b $03,$02,$02,$01,$01,$01,$01,$01,$56,$56,$56,$66,$35,$C9
    ; Patch 33: 1983 Yamaha DX7 Crystalline Tine Electric Piano (Algo 5, FB 4)
    dc.b $0E,$01,$07,$01,$24,$14,$28,$00,$9F,$9F,$9F,$9F
    dc.b $0B,$06,$0A,$05,$04,$02,$04,$02,$57,$47,$57,$47,$25,$C9
    ; Patch 34: Moog Taurus Floor-Shaking Bass Pedal (Algo 2, FB 7, Sub-Harmonic Growl)
    dc.b $01,$01,$02,$01,$10,$14,$18,$00,$9F,$9F,$9F,$9F
    dc.b $05,$04,$03,$02,$01,$01,$01,$01,$67,$67,$67,$77,$3A,$C0
    ; Patch 35: 1980s Fairlight Orchestral Brass/String Stab (Algo 4, FB 6)
    dc.b $71,$32,$02,$01,$15,$13,$17,$02,$9F,$9F,$9F,$9F
    dc.b $07,$06,$05,$05,$02,$02,$02,$03,$56,$56,$56,$66,$34,$C0
    ; Patch 36: Japanese Shamisen (Algo 5, FB 6, Woody Sawari Plucked String)
    dc.b $32,$01,$02,$74,$18,$0E,$13,$19,$1F,$9F,$9F,$9F
    dc.b $0E,$0B,$0C,$0D,$06,$04,$05,$05,$BB,$CB,$CB,$DB,$35,$C0
    ; Patch 37: Concert Baroque Harpsichord 2 (Algo 1, FB 7, 12x+1x+15x -> 1x Carrier)
    dc.b $1C,$51,$3F,$71,$1E,$1B,$17,$06,$9F,$DF,$DF,$1F
    dc.b $02,$01,$0E,$05,$01,$00,$02,$04,$58,$28,$68,$48,$39,$C0
    ; Patch 38: Baroque Era Harpsichord 3 (Algo 1, FB 7, 6x+0.5x+10x -> 1x, AM Soundboard Shimmer)
    dc.b $16,$50,$3A,$71,$21,$1D,$1D,$05,$9F,$DF,$DF,$1F
    dc.b $80,$80,$00,$06,$01,$00,$01,$06,$05,$02,$06,$47,$39,$D0
    ; Patch 39: Harpsichord III (Algo 1, FB 7, 0.5x Carrier + +12st Block Scaling Baseline)
    dc.b $16,$50,$3A,$70,$26,$23,$21,$06,$9F,$DF,$DF,$1F
    dc.b $80,$80,$00,$06,$01,$00,$01,$06,$05,$02,$06,$47,$39,$C0
    dcb.b (88+384)*26,$00 ; Reserved slots 40..511 when no .wopn loaded
    ; --- EXTERNAL .TFI / .ZIP / .PK3 PATCHES (SLOTS 512..255) ---
WopnNoteOffsets: dcb.b 128,$00
; ----------------------------------------------------------------------------
; SECTION 4B: DUAL-TEMPERAMENT YM2612 F-NUMBER & SN76489 PSG PERIOD TABLES
;   Blocks 0..3 : EQUAL 12-TET (440HZ, 432HZ, 444HZ, 415HZ)
;   Blocks 4..7 : Standard French temperament, Rameau version (1726), C. di Veroli, 2002 (440HZ, 432HZ, 444HZ, 415HZ)
;   Formula: FNum = round(f_note * 2^(20 - Block) / (53693175 / (7 * 144)))
;   All 3 sound engines (YM2612 FM, SN76489 PSG, Z80 PCM) read this single table.
; ----------------------------------------------------------------------------
FNumTables:
    ; 0: EQUAL 12-TET @ A=440 Hz Standard Concert Pitch
    dc.w 644,681,722,765,810,858,910,964,1021,1081,1146,1214,1288
    ; 1: EQUAL 12-TET @ A=432 Hz Verdi / Sabbath Warm Pitch (-31.8 cents)
    dc.w 632,669,709,751,796,843,893,946,1003,1062,1125,1192,1265
    ; 2: EQUAL 12-TET @ A=444 Hz Bright European Concert Pitch (+15.7 cents)
    dc.w 650,688,729,772,818,866,918,973,1030,1091,1156,1225,1300
    ; 3: EQUAL 12-TET @ A=415 Hz Historical Baroque Pitch (-100 cents)
    dc.w 608,644,681,722,765,810,858,910,964,1021,1081,1146,1216
    ; 4: Standard French temperament, Rameau version (1726), C. di Veroli, 2002 @ A=440 Hz (Pure 5/4 Major Thirds + 1/4-Comma Fifths)
    dc.w 648,680,723,769,808,865,907,968,1023,1081,1154,1209,1296
    ; 5: Standard French temperament, Rameau version (1726), C. di Veroli, 2002 @ A=432 Hz
    dc.w 636,668,710,755,794,850,890,950,1005,1062,1133,1187,1273
    ; 6: Standard French temperament, Rameau version (1726), C. di Veroli, 2002 @ A=444 Hz
    dc.w 654,687,730,776,816,873,915,977,1032,1091,1164,1220,1308
    ; 7: Standard French temperament, Rameau version (1726), C. di Veroli, 2002 @ A=415 Hz (Authentic 18th-Century French Baroque Pitch!)
    dc.w 612,643,682,725,763,816,856,914,966,1021,1088,1141,1223
PSGToneTables:
    ; 0: EQUAL 12-TET @ A=440 Hz
    dc.w 319,301,284,268,253,239,225,213,201,190,179,169
    ; 1: EQUAL 12-TET @ A=432 Hz
    dc.w 325,307,289,273,258,243,230,217,205,193,182,172
    ; 2: EQUAL 12-TET @ A=444 Hz
    dc.w 316,298,282,266,251,237,223,211,199,188,177,167
    ; 3: EQUAL 12-TET @ A=415 Hz
    dc.w 338,319,301,284,268,253,239,225,213,201,190,179
    ; 4: Standard French temperament, Rameau version (1726), C. di Veroli, 2002 @ A=440 Hz
    dc.w 316,301,283,266,253,237,225,212,200,190,177,169
    ; 5: Standard French temperament, Rameau version (1726), C. di Veroli, 2002 @ A=432 Hz
    dc.w 322,307,288,271,258,241,230,216,204,193,180,172
    ; 6: Standard French temperament, Rameau version (1726), C. di Veroli, 2002 @ A=444 Hz
    dc.w 314,298,281,264,251,235,223,210,198,188,175,167
    ; 7: Standard French temperament, Rameau version (1726), C. di Veroli, 2002 @ A=415 Hz
    dc.w 335,319,300,282,268,251,239,224,212,201,188,179

; ----------------------------------------------------------------------------
; SECTION 6: NON-BLOCKING SCANLINE DAC PUMP, VDP GRAPHICS & TORUS VISUALIZER
; ----------------------------------------------------------------------------
WaitVBlankAndPumpDAC:
    ; Z80 streams 22kHz PCM Wavetable + 808 Drums continuously in $A00000 (zero 60Hz buzz!)
    clr.w   RAM_VBL_CNT
.WaitVbl:
    tst.w   RAM_VBL_CNT
    beq.w   .WaitVbl
    clr.w   RAM_VBL_CNT
    rts

InitZ80Driver:
    move.w  #$0100,Z80_BUSREQ
    move.w  #$0100,Z80_RESET
.WaitBus:
    btst    #0,Z80_BUSREQ
    bne.w   .WaitBus
    lea     $A00000,a0
    move.w  #$0FFF,d0
.ClrZ80:
    clr.b   (a0)+
    dbf     d0,.ClrZ80
    lea     Z80DriverBin,a0
    lea     $A00000,a1
    move.w  #(Z80DriverEnd-Z80DriverBin)-1,d0
.CopyZ80:
    move.b  (a0)+,(a1)+
    dbf     d0,.CopyZ80
    lea     PCMWaveBank,a0
    move.l  a0,d0               ; 24-bit ROM address of PCMWaveBank
    move.l  d0,d1
    swap    d1                  ; d1.b = A23..A16 (for Z80 RRCA loop via $0F0B)
    move.b  d1,$A00F0B          ; Store A23..A16 in $A00F0B
    btst    #15,d0              ; Test A15 (32KB bank low bit)
    sne     d1                  ; $FF if A15==1, $00 if A15==0
    andi.b  #$80,d1             ; Put A15 into bit 7 (Z80 RLCA moves bit 7 -> bit 0!)
    move.b  d1,$A00F0A          ; Store A15 in bit 7 of $A00F0A
    andi.w  #$7FFF,d0
    ori.w   #$8000,d0
    move.b  d0,$A00F0C
    lsr.w   #8,d0
    move.b  d0,$A00F0D
    move.w  #$0000,Z80_RESET
    move.w  #$0000,Z80_BUSREQ   ; Release bus BEFORE releasing reset so Z80 boots at $0000
    nop
    nop
    move.w  #$0100,Z80_RESET
    nop
    nop
    move.w  #$0100,Z80_BUSREQ   ; Hold Z80 paused until [PCM] plays (100% native v105 FM timing!)
    rts

SyncPCMToZ80:
    move.w  #$0100,Z80_BUSREQ
.Sb:
    btst    #0,Z80_BUSREQ
    bne.w   .Sb
    clr.b   $A00F00                 ; Gate off first so Z80 never reads a half-updated 16-bit step!
    tst.w   RAM_DAC_REM
    bne.w   .SbKeepDrum
    clr.b   $A00F04                 ; Clear stale Z80 drum counter when no drum hit is active
    clr.b   $A00F05
.SbKeepDrum:
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL 32-bit wave staging for >32MB SSF2 (Pages 7..255); [EXP-SSF2-v399]
    move.l  RAM_PCM_WAV_L,d0    ;EXPERIMENTAL Load 32-bit PCM wave index (0..127,487)         ; [EXP-SSF2-v399]
    cmpi.l  #17,d0              ;EXPERIMENTAL Built-in WAV 00..16 or external WAV 17+?         ; [EXP-SSF2-v399]
    bge.w   .SbExtWave32        ;EXPERIMENTAL >= 17 -> stage from 8-bit SSF2 Page 7..255       ; [EXP-SSF2-v399]
    lea     PCMWaveBank,a0      ;EXPERIMENTAL Built-in WAV 00..16 base address                 ; [EXP-SSF2-v399]
    bsr.w   .SbSetBaseAddr      ;EXPERIMENTAL Ensure Z80 $0F0A..$0F0D points to PCMWaveBank    ; [EXP-SSF2-v399]
    move.b  RAM_PCM_WAV_L+3,$A00F01 ;EXPERIMENTAL Built-in wave index (0..16)                  ; [EXP-SSF2-v399]
    bra.w   .SbWaveReady        ;EXPERIMENTAL Continue to pitch step write                     ; [EXP-SSF2-v399]
.SbExtWave32:                   ;EXPERIMENTAL Stage 32-bit WAV 17+ into Z80 SRAM ($A00B00)     ; [EXP-SSF2-v399]
    move.b  #$FF,$A00F0B        ;EXPERIMENTAL Invalidate ROM bank cache so WAV 00..16 restores ; [EXP-SSF2-v399]
    move.b  #$00,$A00F01        ;EXPERIMENTAL Wave offset 0 inside 1KB Z80 SRAM buffer $0B00   ; [EXP-SSF2-v399]
    move.b  #$00,$A00F0C        ;EXPERIMENTAL Z80 base address low byte = $00 ($0B00)          ; [EXP-SSF2-v399]
    move.b  #$0B,$A00F0D        ;EXPERIMENTAL Z80 base address high byte = $0B ($0B00 SRAM)    ; [EXP-SSF2-v399]
    cmp.l   RAM_PCM_LOADED_L,d0 ;EXPERIMENTAL Is 32-bit wave already cached in $A00B00?        ; [EXP-SSF2-v399]
    beq.w   .SbWaveReady        ;EXPERIMENTAL Yes -> skip 1KB copy                             ; [EXP-SSF2-v399]
    move.l  d0,RAM_PCM_LOADED_L ;EXPERIMENTAL Record cached 32-bit wave index in Work RAM      ; [EXP-SSF2-v399]
    subi.l  #17,d0              ;EXPERIMENTAL Zero-base external wave index (0..127,487)       ; [EXP-SSF2-v399]
    move.l  d0,d2               ;EXPERIMENTAL Copy 32-bit zero-based ext wave index            ; [EXP-SSF2-v399]
    lsr.l   #8,d2               ;EXPERIMENTAL Divide wave index by 256                         ; [EXP-SSF2-v399]
    lsr.l   #1,d2               ;EXPERIMENTAL Divide by 512 (512KB/SSF2 page -> 0..248)        ; [EXP-SSF2-v399]
    ifne    HAS_FM32_BANK       ; THIRTYTWOBIT-FM: offset Slot 7 past Slot 6 FM pages           ; [FM32-PCM-v402]
    ifne    HAS_XTE_EXPERIMENTAL; XTE-EXPERIMENTAL + FM32: 16-bit Slot 7 page ($A130FE)           ; [FM32-PCM-v402]
    addi.w  #7+FM32_PAGE_CNT,d2 ; THIRTYTWOBIT-FM: 16-bit page = 7 + FM32_PAGE_CNT + pcm_page     ; [FM32-PCM-v402]
    move.w  d2,$A130FE          ; THIRTYTWOBIT-FM: map Slot 7 ($380000) to 16-bit page d2.w       ; [FM32-PCM-v402]
    else                        ; Standard 8-bit SSF2 + FM32 Slot 7 write
    addi.b  #7+FM32_PAGE_CNT,d2 ; THIRTYTWOBIT-FM: 8-bit page = 7 + FM32_PAGE_CNT + pcm_page      ; [FM32-PCM-v402]
    move.b  d2,$A130FF          ; THIRTYTWOBIT-FM: map Slot 7 ($380000) to 8-bit page d2.b        ; [FM32-PCM-v402]
    endc                        ; THIRTYTWOBIT-FM: end Slot 7 FM32 offset write                   ; [FM32-PCM-v402]
    else                        ; Standard Slot 7 write (HAS_FM32_BANK == 0, exact v401 parity)
    ifne    HAS_FEVERDREAM_2TB  ; FEVERDREAM (>32GB..2TB): 32-bit Slot 7 page write ($A130FE)     ; [FEVERDREAM-v403]
    addq.l  #7,d2               ; FEVERDREAM: 32-bit SSF2 page (Pages 7..4194303, up to 2 TiB)      ; [FEVERDREAM-v403]
    move.l  d2,$A130FE          ; FEVERDREAM: map Slot 7 ($380000) to 32-bit page d2.l              ; [FEVERDREAM-v403]
    else                        ; FEVERDREAM: fall back to 16-bit XTE or 8-bit SSF2 Slot 7      ; [FEVERDREAM-v403]
    ifne    HAS_XTE_EXPERIMENTAL; XTE-EXPERIMENTAL: 16-bit Slot 7 page write ($A130FE)          ; [XTE-EXP-v401]
    addq.w  #7,d2               ; XTE-EXPERIMENTAL: 16-bit SSF2 page (Pages 7..8191, up to 4 GiB) ; [XTE-EXP-v401]
    move.w  d2,$A130FE          ; XTE-EXPERIMENTAL: map Slot 7 ($380000) to 16-bit page d2.w      ; [XTE-EXP-v401]
    else                        ; Standard 8-bit SSF2 Slot 7 write
    addq.b  #7,d2               ;EXPERIMENTAL 8-bit SSF2 page (Pages 7..255, up to 128 MiB)    ; [EXP-SSF2-v399]
    move.b  d2,$A130FF          ;EXPERIMENTAL Map 8-bit SSF2 page -> Slot 7 ($380000)          ; [EXP-SSF2-v399]
    endc                        ; XTE-EXPERIMENTAL: end 16-bit Slot 7 page write                ; [XTE-EXP-v401]
    endc                        ; FEVERDREAM: end 32-bit Slot 7 page write                      ; [FEVERDREAM-v403]
    endc                        ; THIRTYTWOBIT-FM: end Slot 7 bank offset gate                  ; [FM32-PCM-v402]
    andi.l  #$000001FF,d0       ;EXPERIMENTAL Wave index (0..511) inside 512KB Slot 7 page     ; [EXP-SSF2-v399]
    lsl.l   #8,d0               ;EXPERIMENTAL Multiply wave index by 256                       ; [EXP-SSF2-v399]
    lsl.l   #2,d0               ;EXPERIMENTAL Multiply by 1,024 bytes/wave                     ; [EXP-SSF2-v399]
    addi.l  #$00380000,d0       ;EXPERIMENTAL Add fixed Slot 7 base ($380000)                  ; [EXP-SSF2-v399]
    movea.l d0,a0               ;EXPERIMENTAL Source 68000 ROM address in a0                   ; [EXP-SSF2-v399]
    else                        ; Standard <=32MB 16-bit wave staging
    move.w  RAM_PCM_WAV,d0      ; Load active PCM wavetable slot (0..PCM_WAV_MAX); [WAV-v384]
    cmpi.w  #17,d0              ; Built-in WAV 00..16 or external WAV 17+?     ; [WAV-v387]
    bge.w   .SbExtWave          ; >= 8 -> route to ExtPCMWaveBank at ROM end    ; [WAV-v384]
    lea     PCMWaveBank,a0      ; Built-in WAV 00..07 base address                ; [WAV-v384]
    bsr.w   .SbSetBaseAddr      ; Ensure Z80 $0F0A..$0F0D points to PCMWaveBank   ; [WAV-v384]
    move.b  RAM_PCM_WAV+1,$A00F01 ; Exact v383 wave index (0..7)                  ; [WAV-v384]
    bra.w   .SbWaveReady        ; Continue to pitch step write                    ; [WAV-v384]
.SbExtWave:                     ; Stage WAV 17+ into Z80 SRAM ($A00B00..$A00EFF)   ; [WAV-v396]
    move.b  #$FF,$A00F0B        ; Mark ROM bank cache dirty so WAV 00..16 restores! ; [WAV-v398]
    move.b  #$00,$A00F01        ; Wave offset 0 inside 1KB Z80 SRAM buffer $0B00  ; [WAV-v396]
    move.b  #$00,$A00F0C        ; Z80 base address low byte = $00 ($0B00)         ; [WAV-v396]
    move.b  #$0B,$A00F0D        ; Z80 base address high byte = $0B ($0B00 SRAM)   ; [WAV-v396]
    cmp.w   RAM_PCM_LOADED_WAV,d0 ; Is this wave already cached in $A00B00?        ; [WAV-v396]
    beq.w   .SbWaveReady        ; Yes -> skip 1KB copy (zero overhead!)           ; [WAV-v396]
    move.w  d0,RAM_PCM_LOADED_WAV ; Record cached wave index in Work RAM          ; [WAV-v396]
    subi.w  #17,d0              ; Zero-base external wave index (0..N-1)          ; [WAV-v396]
    ifne    HAS_SSF2            ; === A1_BANKSWITCH! ($A130FF) SLOT 7 ($380000) ==; [A1_BANKSWITCH!-v396]
    move.w  d0,d2               ; A1_BANKSWITCH! Copy zero-based ext wave index   ; [A1_BANKSWITCH!-v396]
    lsr.w   #8,d2               ; A1_BANKSWITCH! Divide wave index by 256         ; [A1_BANKSWITCH!-v396]
    lsr.w   #1,d2               ; A1_BANKSWITCH! Divide by 512 (512KB/SSF2 page)  ; [A1_BANKSWITCH!-v396]
    ifne    HAS_FM32_BANK       ; THIRTYTWOBIT-FM: offset <=32MB Slot 7 past Slot 6 FM pages    ; [FM32-PCM-v402]
    addi.b  #7+FM32_PAGE_CNT,d2 ; THIRTYTWOBIT-FM: page = 7 + FM32_PAGE_CNT + pcm_page            ; [FM32-PCM-v402]
    move.b  d2,$A130FF          ; THIRTYTWOBIT-FM: ($A130FF) Map page -> Slot 7 ($380000)         ; [FM32-PCM-v402]
    else                        ; Standard <=32MB Slot 7 write (HAS_FM32_BANK == 0, exact parity)
    addq.b  #7,d2               ; A1_BANKSWITCH! Page 7=$380000, Page 8=$400000   ; [A1_BANKSWITCH!-v396]
    move.b  d2,$A130FF          ; A1_BANKSWITCH! ($A130FF) Map page -> Slot 7     ; [A1_BANKSWITCH!-v396]
    endc                        ; THIRTYTWOBIT-FM: end <=32MB Slot 7 bank offset gate             ; [FM32-PCM-v402]
    andi.w  #$01FF,d0           ; A1_BANKSWITCH! Wave index (0..511) inside 512KB ; [A1_BANKSWITCH!-v396]
    mulu.w  #1024,d0            ; A1_BANKSWITCH! Byte offset inside Slot 7 page   ; [A1_BANKSWITCH!-v396]
    addi.l  #$00380000,d0       ; A1_BANKSWITCH! Add fixed Slot 7 base ($380000)  ; [A1_BANKSWITCH!-v396]
    movea.l d0,a0               ; A1_BANKSWITCH! Source 68000 ROM address in a0   ; [A1_BANKSWITCH!-v396]
    else                        ; Standard <=4MB flat linear ROM addressing       ; [WAV-v396]
    mulu.w  #1024,d0            ; 32-bit byte offset of 1,024-byte wave table     ; [WAV-v396]
    lea     ExtPCMWaveBank,a0   ; Base ROM address of ExtPCMWaveBank (ROM end)    ; [WAV-v396]
    adda.l  d0,a0               ; Source 68000 ROM address in a0                  ; [WAV-v396]
    endc                        ; End SSF2 vs linear source address resolve       ; [WAV-v396]
    endc                        ;EXPERIMENTAL End >32MB vs <=32MB SyncPCMToZ80              ; [EXP-SSF2-v399]
    lea     $A00B00,a1          ; Destination: free Z80 SRAM buffer ($0B00..$0EFF); [WAV-v396]
    move.w  #1023,d1            ; Copy 1,024 bytes (byte-wide into Z80 SRAM!)     ; [WAV-v396]
.SbCopyZ80Sram:                 ; Byte copy loop (Z80 SRAM only accepts byte writes); [WAV-v396]
    move.b  (a0)+,(a1)+         ; Copy 1 PCM sample byte to Z80 SRAM              ; [WAV-v396]
    dbf     d1,.SbCopyZ80Sram   ; Loop 1,024 times (~18,000 cycles once on change); [WAV-v396]
    bra.w   .SbWaveReady        ; Continue to pitch step write                    ; [WAV-v396]
.SbSetBaseAddr:                 ; Update Z80 $0F0A..$0F0D if 32KB bank changed    ; [WAV-v384]
    move.l  a0,d0               ; Copy 24-bit ROM bank address into d0            ; [WAV-v384]
    move.l  d0,d1               ; Copy 24-bit ROM bank address into d1            ; [WAV-v384]
    swap    d1                  ; Extract A23..A16 into low byte of d1            ; [WAV-v384]
    cmp.b   $A00F0B,d1          ; Did A23..A16 bank byte change?                  ; [WAV-v384]
    bne.w   .SbBankChanged      ; Changed -> update bank & invalidate cache       ; [WAV-v384]
    btst    #15,d0              ; Test A15 (32KB bank low bit)                    ; [WAV-v384]
    sne     d1                  ; $FF if A15==1, $00 if A15==0                    ; [WAV-v384]
    andi.b  #$80,d1             ; Place A15 into bit 7 for Z80 RLCA               ; [WAV-v384]
    cmp.b   $A00F0A,d1          ; Did A15 bank bit change?                        ; [WAV-v384]
    beq.w   .SbBankKeep         ; Same 32KB bank -> keep Z80 cache intact!        ; [WAV-v384]
.SbBankChanged:                 ; Write new 32KB Z80 bank & base address         ; [WAV-v384]
    move.l  a0,d0               ; Reload 24-bit ROM address                       ; [WAV-v384]
    move.l  d0,d1               ; Copy for A23..A16 extraction                    ; [WAV-v384]
    swap    d1                  ; Extract A23..A16                                ; [WAV-v384]
    move.b  d1,$A00F0B          ; Store A23..A16 in $A00F0B                       ; [WAV-v384]
    btst    #15,d0              ; Test A15                                        ; [WAV-v384]
    sne     d1                  ; $FF if A15==1, $00 if A15==0                    ; [WAV-v384]
    andi.b  #$80,d1             ; Place A15 into bit 7                            ; [WAV-v384]
    move.b  d1,$A00F0A          ; Store A15 in $A00F0A                            ; [WAV-v384]
    andi.w  #$7FFF,d0           ; Mask offset within 32KB ROM bank                ; [WAV-v384]
    ori.w   #$8000,d0           ; Map into Z80 banked ROM window ($8000..$FFFF)   ; [WAV-v384]
    move.b  d0,$A00F0C          ; Write low byte of bank base address             ; [WAV-v384]
    lsr.w   #8,d0               ; Shift high byte into low byte                   ; [WAV-v384]
    move.b  d0,$A00F0D          ; Write high byte of bank base address            ; [WAV-v384]
    move.b  #$FF,$A00F0E        ; Invalidate Z80 bank cache ONLY on bank switch   ; [WAV-v384]
.SbBankKeep:                    ; Return from .SbSetBaseAddr                      ; [WAV-v384]
    rts                         ; Return to SyncPCMToZ80                          ; [WAV-v384]
.SbWaveReady:                   ; Write 16-bit Z80 phase step                     ; [WAV-v384]
    move.w  RAM_PCM_STEP+2,d0
    move.b  d0,$A00F02
    lsr.w   #8,d0
    move.b  d0,$A00F03
    move.b  RAM_PCM_ACTIVE+1,$A00F00
    tst.w   RAM_PCM_ACTIVE
    beq.w   .SbHold             ; Silent: keep Z80 paused so FM synths run at 100% native speed
    move.w  #$0000,Z80_BUSREQ
.SbHold:
    rts

SendDrumToZ80:
    move.w  #$0100,Z80_BUSREQ
.Db:
    btst    #0,Z80_BUSREQ
    bne.w   .Db
    move.l  RAM_DAC_PTR,d0      ; 24-bit ROM address of DACKickPCM / DACSnarePCM
    move.l  d0,d1
    swap    d1                  ; d1.b = A23..A16 (for Z80 RRCA loop via $0F09)
    move.b  d1,$A00F09          ; Store A23..A16 in $A00F09
    btst    #15,d0              ; Test A15 (32KB bank low bit)
    sne     d1                  ; $FF if A15==1, $00 if A15==0
    andi.b  #$80,d1             ; Put A15 into bit 7 (Z80 RLCA moves bit 7 -> bit 0!)
    move.b  d1,$A00F08          ; Store A15 in bit 7 of $A00F08
    andi.w  #$7FFF,d0
    ori.w   #$8000,d0
    move.b  d0,$A00F06
    lsr.w   #8,d0
    move.b  d0,$A00F07
    move.b  #$00,$A00F04
    move.b  #$04,$A00F05
    move.w  #$0000,Z80_BUSREQ
    rts

Z80DriverBin:
    ; Cached-Bank Z80 ~37.6 kHz Full-Wave Wavetable + 808 Drum DAC Engine ($0000..$00B8)
    dc.b $F3,$31,$00,$1F,$11,$00,$00             ; 0000: DI | LD SP,$1F00 | LD DE,$0000
    dc.b $3E,$FF,$32,$0E,$0F                     ; 0007: LD A,$FF | LD ($0F0E),A (invalidate bank cache)
    dc.b $0E,$80,$2A,$04,$0F,$7C,$B5,$28,$23     ; 000C: Loop: LD C,$80 | LD HL,($0F04) | LD A,H | OR L | JR Z,+$23 (0038)
    dc.b $2B,$22,$04,$0F,$3A,$08,$0F,$07,$32,$00,$60 ; 0015: DEC HL | LD ($0F04),HL | set drum bank bit0
    dc.b $3A,$09,$0F,$06,$08,$32,$00,$60,$0F,$10,$FA ; 0020: set drum bank bits 1..8 (DJNZ -6 -> $0025)
    dc.b $2A,$06,$0F,$4E,$23,$22,$06,$0F         ; 002B: LD HL,($0F06) | LD C,(HL) | INC HL | LD ($0F06),HL
    dc.b $3E,$FF,$32,$0E,$0F                     ; 0033: invalidate cache after drum read
    dc.b $3A,$00,$0F,$B7,$28,$6A                 ; 0038: ChkSynth: LD A,($0F00) | OR A | JR Z,+$6A (00A8 WriteSil)
    dc.b $2A,$02,$0F,$EB,$19,$EB                 ; 003E: LD HL,($0F02) | EX DE,HL | ADD HL,DE | EX DE,HL
    dc.b $3A,$0A,$0F,$47,$3A,$0E,$0F,$B8,$28,$15 ; 0044: LD A,($0F0A) | LD B,A | LD A,($0F0E) | CP B | JR Z,+$15 (0063)
    dc.b $78,$32,$0E,$0F,$07,$32,$00,$60         ; 004E: LD A,B | LD ($0F0E),A | RLCA | LD ($6000),A
    dc.b $3A,$0B,$0F,$06,$08,$32,$00,$60,$0F,$10,$FA ; 0056: Set PCMWaveBank bits 1..8 (DJNZ -6 -> $005B)
    dc.b $00,$00                                 ; 0061: NOP | NOP (align $0063)
    dc.b $62,$6B,$CB,$3C,$CB,$1D,$CB,$3C,$CB,$1D ; 0063: LD H,D | LD L,E | SRL H | RR L (>>2)
    dc.b $CB,$3C,$CB,$1D,$CB,$3C,$CB,$1D,$CB,$3C,$CB,$1D ; 006D: >>5
    dc.b $CB,$3C,$CB,$1D,$3E,$03,$A4,$67         ; 0079: >>6 | LD A,$03 | AND H | LD H,A
    dc.b $3A,$01,$0F,$87,$87,$84,$67             ; 0081: LD A,($0F01) | ADD A,A | ADD A,A | ADD A,H | LD H,A
    dc.b $D5,$ED,$5B,$0C,$0F,$19,$7E,$D1         ; 0088: PUSH DE | LD DE,($0F0C) | ADD HL,DE | LD A,(HL) | POP DE
    dc.b $47,$79,$FE,$80,$28,$03,$80,$1F,$47         ; 0090: LD B,A | LD A,C | CP $80 | JR Z,+3 | ADD A,B | RRA | LD B,A
    dc.b $3E,$2A,$32,$00,$40,$78,$32,$01,$40         ; 0099: LD A,$2A->$4000 | LD A,B->$4001 (full-wave $02..$FD!)
    dc.b $C3,$0C,$00                                 ; 00A2: JP Loop ($000C)
    ; BEFORE (v154): dc.b $79,$FE,$80,$28,$07,... (JR Z,+7 landed at $00B4 mid-instruction, derailing Z80)
    ; AFTER  (v155): dc.b $79,$FE,$80,$28,$09,... (JR Z,+9 lands cleanly on JP $000C at $00B6; 0 cycle change)
    dc.b $79,$FE,$80,$28,$09,$3E,$2A,$32,$00,$40,$79,$32,$01,$40,$C3,$0C,$00 ; 00A8: WriteSil: skip $80 idle!
Z80DriverEnd:
    even

ReadJoypad:                                              ;same ; Read Port 1 & Port 2 controllers
    cmpi.w  #1,RAM_PORT1_MODE   ; Is PORT 1 MODE == STANDARD (1)? ; [TAP-v334]
    beq.w   .ReadStdPort1       ; Yes -> skip Team Player probe completely ; [TAP-v334]
    jsr     ReadPort1TeamPlayer ; Probe/read Sega Team Player (Sub-Ports 1A & 1B) ; [TAP-v334]
    tst.w   d0                  ; Did Team Player succeed (d0 == 1)? ; [TAP-v334]
    bne.w   .Port2AfterTap      ; Yes -> Pad 1 & Pad 2 loaded from 1A/1B, skip Port 2! ; [TAP-v334]
.ReadStdPort1:                  ; Standard single-pad Port 1 6-button reader ; [TAP-v334]
    move.b  #$40,IO_CTRL1       ; Ensure Port 1 TH = Output ($40) ; [TAP-v334]
    move.b  #$40,IO_DATA1                               ;same ; Cycle 1 TH=1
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
    cmpi.w  #3,RAM_LINK_ROLE    ; Is this console SLAVE (RX) on Port 2? ; [LINK-v337]
    beq.w   .SkipPad2ForLink    ; SLAVE -> Port 2 is RX input, skip Pad 2 poll ; [LINK-v337]
    move.b  #$40,IO_CTRL2       ; Restore standard TH output ($40) before Pad 2 poll ; [LINK-v337]
    move.b  #$40,IO_DATA2                               ;same ; Cycle 1 TH=1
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
    jsr     ReadPort2AutoMIDI                           ;same ; Standalone MIDI poll ; [MIDI-v290]
    rts                                                 ;same ; Return from ReadJoypad
.SkipPad2ForLink:               ; Clear Pad 2 state when DE-9 Link owns Port 2 ; [LINK-v336]
    clr.w   RAM_PAD2_CUR        ; Prevent serial pins from faking Pad 2 buttons ; [LINK-v336]
    clr.w   RAM_PAD2_NEW        ; Clear Pad 2 new edges (no phantom OCT jumps!) ; [LINK-v336]
    clr.w   RAM_PAD2_6CUR       ; Clear Pad 2 6-btn state ; [LINK-v336]
    clr.w   RAM_PAD2_6NEW       ; Clear Pad 2 6-btn edges ; [LINK-v336]
    jsr     ReadPort2AutoMIDI   ; Drain ALSA MIDI FIFO only ; [LINK-v336]
    rts                         ; Return from ReadJoypad ; [LINK-v336]
.Port2AfterTap:                 ; Port 2 path when Team Player owns Port 1 ; [TAP-v334]
    jsr     ReadPort2AutoMIDI   ; Drain ALSA MIDI without clobbering Sub-Port 1B ; [TAP-v334]
    rts                         ; Return from ReadJoypad ; [TAP-v334]
ReadPort1TeamPlayer:            ; Sega Team Player 4-player protocol on Port 1 ; [TAP-v334]
    move.b  #$60,IO_CTRL1       ; TH (bit 6) & TR (bit 5) = Outputs, TL (bit 4) = Input ; [TAP-v334]
    move.b  #$60,IO_DATA1       ; Idle state: TH=1, TR=1 ; [TAP-v334]
    nop                         ; Settle delay ; [TAP-v334]
    nop                         ; Settle delay ; [TAP-v334]
    move.b  IO_DATA1,d0         ; Read initial nibble (expect $x3 on Team Player) ; [TAP-v334]
    andi.b  #$0F,d0             ; Mask low 4 data lines ; [TAP-v334]
    cmpi.b  #$03,d0             ; Signature nibble 0 == $03? ; [TAP-v334]
    beq.w   .TpNib1             ; Match -> continue Team Player sequence ; [TAP-v334]
    cmpi.w  #2,RAM_PORT1_MODE   ; Forced TEAM PLAYER (2)? ; [TAP-v334]
    bne.w   .TpNotFound         ; AUTO mode & no signature -> fallback to standard ; [TAP-v334]
.TpNib1:                        ; Clock Nibble 1 (TH=0, TR=1 -> expect $0F) ; [TAP-v334]
    move.b  #$20,IO_DATA1       ; TH=0, TR=1 ; [TAP-v334]
    nop                         ; Settle ; [TAP-v334]
    nop                         ; Settle ; [TAP-v334]
    move.b  IO_DATA1,d0         ; Read nibble 1 ; [TAP-v334]
    andi.b  #$0F,d0             ; Mask data bits ; [TAP-v334]
    cmpi.b  #$0F,d0             ; Signature nibble 1 == $0F? ; [TAP-v334]
    beq.w   .TpNib2             ; Match -> continue ; [TAP-v334]
    cmpi.w  #2,RAM_PORT1_MODE   ; Forced TEAM PLAYER (2)? ; [TAP-v334]
    bne.w   .TpNotFound         ; Not Team Player -> fallback ; [TAP-v334]
.TpNib2:                        ; Clock Nibble 2 (TH=0, TR=0) & Nibble 3 (TH=0, TR=1) ; [TAP-v334]
    bsr.w   .TpClockNibble      ; Nibble 2 ($00) ; [TAP-v334]
    bsr.w   .TpClockNibble      ; Nibble 3 ($00) ; [TAP-v334]
    bsr.w   .TpClockNibble      ; Nibble 4: Port 1A type (0=3btn, 1=6btn) ; [TAP-v334]
    move.b  d0,d4               ; Save 1A controller type in d4 ; [TAP-v334]
    bsr.w   .TpClockNibble      ; Nibble 5: Port 1B type (0=3btn, 1=6btn) ; [TAP-v334]
    move.b  d0,d5               ; Save 1B controller type in d5 ; [TAP-v334]
    bsr.w   .TpClockNibble      ; Nibble 6: Port 1C type ; [TAP-v334]
    bsr.w   .TpClockNibble      ; Nibble 7: Port 1D type ; [TAP-v334]
    bsr.w   .TpReadOnePad       ; Read Sub-Port 1A (d4=type) -> d0=3btn, d2=6btn ; [TAP-v334]
    move.w  RAM_PAD_CUR,d1      ; Update Pad 1 3-btn state & edges ; [TAP-v334]
    move.w  d1,RAM_PAD_OLD      ; Save old Pad 1 ; [TAP-v334]
    move.w  d0,RAM_PAD_CUR      ; Store current Sub-Port 1A ; [TAP-v334]
    eor.w   d0,d1               ; Edge detect ; [TAP-v334]
    and.w   d0,d1               ; Newly pressed ; [TAP-v334]
    move.w  d1,RAM_PAD_NEW      ; Store Pad 1 new edges ; [TAP-v334]
    move.w  RAM_PAD1_6CUR,d1    ; Update Pad 1 6-btn state & edges ; [TAP-v334]
    move.w  d1,RAM_PAD1_6OLD    ; Save old Pad 1 6-btn ; [TAP-v334]
    move.w  d2,RAM_PAD1_6CUR    ; Store current Sub-Port 1A X/Y/Z/Mode ; [TAP-v334]
    eor.w   d2,d1               ; Edge detect ; [TAP-v334]
    and.w   d2,d1               ; Newly pressed ; [TAP-v334]
    move.w  d1,RAM_PAD1_6NEW    ; Store Pad 1 6-btn new edges ; [TAP-v334]
    move.b  d5,d4               ; Load Sub-Port 1B type into d4 ; [TAP-v334]
    bsr.w   .TpReadOnePad       ; Read Sub-Port 1B (d4=type) -> d0=3btn, d2=6btn ; [TAP-v334]
    move.w  RAM_PAD2_CUR,d1     ; Update Pad 2 3-btn state & edges ; [TAP-v334]
    move.w  d1,RAM_PAD2_OLD     ; Save old Pad 2 ; [TAP-v334]
    move.w  d0,RAM_PAD2_CUR     ; Store current Sub-Port 1B ; [TAP-v334]
    eor.w   d0,d1               ; Edge detect ; [TAP-v334]
    and.w   d0,d1               ; Newly pressed ; [TAP-v334]
    move.w  d1,RAM_PAD2_NEW     ; Store Pad 2 new edges ; [TAP-v334]
    move.w  RAM_PAD2_6CUR,d1    ; Update Pad 2 6-btn state & edges ; [TAP-v334]
    move.w  d1,RAM_PAD2_6OLD    ; Save old Pad 2 6-btn ; [TAP-v334]
    move.w  d2,RAM_PAD2_6CUR    ; Store current Sub-Port 1B X/Y/Z/Mode ; [TAP-v334]
    eor.w   d2,d1               ; Edge detect ; [TAP-v334]
    and.w   d2,d1               ; Newly pressed ; [TAP-v334]
    move.w  d1,RAM_PAD2_6NEW    ; Store Pad 2 6-btn new edges ; [TAP-v334]
    move.b  #$60,IO_DATA1       ; Return Team Player to idle TH=1, TR=1 ; [TAP-v334]
    moveq   #1,d0               ; Return d0 = 1 (Team Player active) ; [TAP-v334]
    rts                         ; Return to ReadJoypad ; [TAP-v334]
.TpNotFound:                    ; Restore standard Port 1 TH control & return 0 ; [TAP-v334]
    move.b  #$40,IO_CTRL1       ; Standard 6-button TH output ($40) ; [TAP-v334]
    move.b  #$40,IO_DATA1       ; Idle TH=1 ; [TAP-v334]
    clr.w   d0                  ; Return d0 = 0 (not Team Player) ; [TAP-v334]
    rts                         ; Fallback to .ReadStdPort1 ; [TAP-v334]
.TpClockNibble:                 ; Toggle TR (bit 5) while TH=0 & read low nibble ; [TAP-v334]
    eori.b  #$20,IO_DATA1       ; Flip TR output line ; [TAP-v334]
    nop                         ; Wait for TL handshake ; [TAP-v334]
    nop                         ; Settle ; [TAP-v334]
    move.b  IO_DATA1,d0         ; Read 4 data bits ; [TAP-v334]
    andi.w  #$000F,d0           ; Mask low nibble ; [TAP-v334]
    rts                         ; Return nibble in d0 ; [TAP-v334]
.TpReadOnePad:                  ; Read 2 or 3 nibbles for sub-port (d4: 0=3b,1=6b) ; [TAP-v334]
    bsr.w   .TpClockNibble      ; Nibble A: R L D U (active low) ; [TAP-v334]
    move.w  d0,d6               ; Save R L D U in d6 ; [TAP-v334]
    bsr.w   .TpClockNibble      ; Nibble B: Start A C B (active low) ; [TAP-v334]
    move.w  d0,d1               ; Copy Start A C B ; [TAP-v334]
    andi.w  #$0003,d0           ; Isolate C B -> bits 5..4 ; [TAP-v334]
    lsl.w   #4,d0               ; Shift C B into bits 5..4 ; [TAP-v334]
    or.w    d6,d0               ; Merge R L D U (bits 3..0) ; [TAP-v334]
    andi.w  #$000C,d1           ; Isolate Start A -> bits 7..6 ; [TAP-v334]
    lsl.w   #4,d1               ; Shift Start A into bits 7..6 ; [TAP-v334]
    or.w    d1,d0               ; Complete 8-bit 3-btn mask (active low) ; [TAP-v334]
    not.b   d0                  ; Invert to active-high ; [TAP-v334]
    andi.w  #$00FF,d0           ; Zero-extend 3-btn state ; [TAP-v334]
    clr.w   d2                  ; Default 6-btn = 0 ; [TAP-v334]
    cmpi.b  #1,d4               ; Is sub-port a 6-button pad (type == 1)? ; [TAP-v334]
    bne.w   .TpPadDone          ; 3-button or empty -> done ; [TAP-v334]
    bsr.w   .TpClockNibble      ; Nibble C: Mode X Y Z (active low) ; [TAP-v334]
    not.b   d0                  ; Invert to active-high ; [TAP-v334]
    andi.w  #$000F,d0           ; Mask 4 extra buttons ; [TAP-v334]
    move.w  d0,d2               ; Return 6-btn mask in d2 ; [TAP-v334]
.TpPadDone:                     ; Sub-port read complete ; [TAP-v334]
    rts                         ; Return to ReadPort1TeamPlayer ; [TAP-v334]
; ============================================================================ ; [MIDI-v290]
; STANDALONE MIDI-v290 SUBROUTINES (ZERO TOUCH TO EXISTING SYNTH ENGINE) ; [MIDI-v290]
; ============================================================================ ; [MIDI-v290]
ReadPort2AutoMIDI:                                      ;same ; Poll ALSA FIFO & Port 2 MIDI ; [MIDI-v290]
    tst.w   RAM_LINK_ROLE       ; Is Dual-Genesis DE-9 Link active (1..3)? ; [LINK-v328]
    bne.w   .DrainAlsaFifoOnly  ; Yes -> drain ALSA FIFO only, keep Port 2 for DE-9 link ; [LINK-v328]
    bra.w   .DrainAlsaFifo      ; SOLO (0) -> normal Port 2 MIDI / Pad 2 auto-detect ; [LINK-v328]
.DrainAlsaFifoOnly:             ; ALSA-only drain when Port 2 is owned by DE-9 Link ; [LINK-v328]
    move.w  RAM_MIDI_TAIL,d1    ; Load ALSA FIFO read index (0..15) ; [LINK-v328]
    cmp.w   RAM_MIDI_HEAD,d1    ; Any pending ALSA MIDI bytes? ; [LINK-v328]
    beq.w   .P2MidiRet          ; Empty -> exit without touching IO_DATA2 ; [LINK-v328]
    andi.w  #$000F,d1           ; Wrap modulo 16 ; [LINK-v328]
    lea     RAM_MIDI_FIFO,a0    ; Point a0 to 16-byte ALSA FIFO ; [LINK-v328]
    clr.w   d0                  ; Clear high byte of d0 ; [LINK-v328]
    move.b  (a0,d1.w),d0        ; Read next MIDI byte from ALSA FIFO ; [LINK-v328]
    addq.w  #1,d1               ; Advance ALSA FIFO read index ; [LINK-v328]
    andi.w  #$000F,d1           ; Wrap modulo 16 ; [LINK-v328]
    move.w  d1,RAM_MIDI_TAIL    ; Commit updated ALSA FIFO tail ; [LINK-v328]
    jsr     ProcessMIDIByte     ; Dispatch received MIDI byte ; [LINK-v328]
    bra.w   .DrainAlsaFifoOnly  ; Drain next queued ALSA MIDI byte ; [LINK-v328]
.DrainAlsaFifo:                                         ;same ; Standard ALSA + Port 2 drain ; [MIDI-v290]
    move.w  RAM_MIDI_TAIL,d1                                     ; [MIDI-v290]
    cmp.w   RAM_MIDI_HEAD,d1                                     ; [MIDI-v290]
    beq.w   .ChkPort2Hardware                                    ; [MIDI-v290]
    andi.w  #$000F,d1                                            ; [MIDI-v290]
    lea     RAM_MIDI_FIFO,a0                                     ; [MIDI-v290]
    clr.w   d0                                                   ; [MIDI-v290]
    move.b  (a0,d1.w),d0                                         ; [MIDI-v290]
    addq.w  #1,d1                                                ; [MIDI-v290]
    andi.w  #$000F,d1                                            ; [MIDI-v290]
    move.w  d1,RAM_MIDI_TAIL                                     ; [MIDI-v290]
    jsr     ProcessMIDIByte                                      ; [MIDI-v290]
    bra.w   .DrainAlsaFifo                                       ; [MIDI-v290]
.ChkPort2Hardware:                                               ; [MIDI-v290]
    cmpi.w  #2,RAM_PORT2_MODE                                    ; [MIDI-v290]
    beq.w   .PollPort2Nibbles                                    ; [MIDI-v290]
    tst.w   RAM_PORT2_MIDI                                       ; [MIDI-v290]
    bne.w   .PollPort2Nibbles                                    ; [MIDI-v290]
    cmpi.w  #1,RAM_PORT2_MODE                                    ; [MIDI-v290]
    beq.w   .P2MidiRet                                           ; [MIDI-v290]
    move.w  RAM_MIDI_HANDSHK,d0                                  ; [MIDI-v290]
    cmpi.w  #1,d0                                                ; [MIDI-v290]
    beq.w   .HskExpectZero                                       ; [MIDI-v290]
    cmpi.w  #$00FF,RAM_PAD2_CUR                                  ; [MIDI-v290]
    bne.w   .HskReset                                            ; [MIDI-v290]
    cmpi.w  #$000F,RAM_PAD2_6CUR                                 ; [MIDI-v290]
    bne.w   .HskReset                                            ; [MIDI-v290]
    addq.w  #1,RAM_MIDI_HANDSHK                                  ; [MIDI-v290]
    cmpi.w  #3,RAM_MIDI_HANDSHK                                  ; [MIDI-v290]
    blt.w   .HskSuppressPad                                      ; [MIDI-v290]
    clr.w   RAM_MIDI_HANDSHK                                     ; [MIDI-v290]
    move.w  #1,RAM_PORT2_MIDI                                    ; [MIDI-v290]
    clr.w   RAM_MIDI_STATUS                                      ; [MIDI-v290]
    move.w  #$FFFF,RAM_MIDI_D1                                   ; [MIDI-v290]
    bra.w   .HskSuppressPad                                      ; [MIDI-v290]
.HskExpectZero:                                                  ; [MIDI-v290]
    tst.w   RAM_PAD2_CUR                                         ; [MIDI-v290]
    bne.w   .HskReset                                            ; [MIDI-v290]
    tst.w   RAM_PAD2_6CUR                                        ; [MIDI-v290]
    bne.w   .HskReset                                            ; [MIDI-v290]
    move.w  #2,RAM_MIDI_HANDSHK                                  ; [MIDI-v290]
    bra.w   .HskSuppressPad                                      ; [MIDI-v290]
.HskReset:                                                       ; [MIDI-v290]
    clr.w   RAM_MIDI_HANDSHK                                     ; [MIDI-v290]
    rts                                                          ; [MIDI-v290]
.HskSuppressPad:                                                 ; [MIDI-v290]
    clr.w   RAM_PAD2_CUR                                         ; [MIDI-v290]
    clr.w   RAM_PAD2_NEW                                         ; [MIDI-v290]
    clr.w   RAM_PAD2_6CUR                                        ; [MIDI-v290]
    clr.w   RAM_PAD2_6NEW                                        ; [MIDI-v290]
    rts                                                          ; [MIDI-v290]
.PollPort2Nibbles:                                               ; [MIDI-v290]
    clr.w   RAM_PAD2_CUR                                         ; [MIDI-v290]
    clr.w   RAM_PAD2_NEW                                         ; [MIDI-v290]
    clr.w   RAM_PAD2_6CUR                                        ; [MIDI-v290]
    clr.w   RAM_PAD2_6NEW                                        ; [MIDI-v290]
    moveq   #15,d7                                               ; [MIDI-v290]
.P2NibLp:                                                        ; [MIDI-v290]
    move.b  #$40,IO_DATA2                                        ; [MIDI-v290]
    nop                                                          ; [MIDI-v290]
    nop                                                          ; [MIDI-v290]
    move.b  IO_DATA2,d0                                          ; [MIDI-v290]
    btst    #5,d0                                                ; [MIDI-v290]
    bne.w   .P2MidiRet                                           ; [MIDI-v290]
    andi.w  #$000F,d0                                            ; [MIDI-v290]
    lsl.w   #4,d0                                                ; [MIDI-v290]
    move.b  #$00,IO_DATA2                                        ; [MIDI-v290]
    nop                                                          ; [MIDI-v290]
    nop                                                          ; [MIDI-v290]
    move.b  IO_DATA2,d1                                          ; [MIDI-v290]
    andi.w  #$000F,d1                                            ; [MIDI-v290]
    or.w    d1,d0                                                ; [MIDI-v290]
    move.b  #$40,IO_DATA2                                        ; [MIDI-v290]
    jsr     ProcessMIDIByte                                      ; [MIDI-v290]
    dbf     d7,.P2NibLp                                          ; [MIDI-v290]
.P2MidiRet:                                                      ; [MIDI-v290]
    rts                                                          ; [MIDI-v290]
ProcessMIDIByte:                                                 ; [MIDI-v290]
    cmpi.b  #$FF,d0                                              ; [MIDI-v290]
    bne.w   .PmbChkRt                                            ; [MIDI-v290]
    jsr     MidiAllNotesOff                                      ; [MIDI-v290]
    cmpi.w  #2,RAM_PORT2_MODE                                    ; [MIDI-v290]
    beq.w   PmbDone                                              ; [MIDI-v290]
    clr.w   RAM_PORT2_MIDI                                       ; [MIDI-v290]
    rts                                                          ; [MIDI-v290]
.PmbChkRt:                                                       ; [MIDI-v290]
    cmpi.b  #$F8,d0                                              ; [MIDI-v290]
    bcc.w   PmbDone                                              ; [MIDI-v290]
    btst    #7,d0                                                ; [MIDI-v290]
    beq.w   .PmbData                                             ; [MIDI-v290]
    move.w  d0,RAM_MIDI_STATUS                                   ; [MIDI-v290]
    move.w  #$FFFF,RAM_MIDI_D1                                   ; [MIDI-v290]
    rts                                                          ; [MIDI-v290]
.PmbData:                                                        ; [MIDI-v290]
    move.w  RAM_MIDI_STATUS,d1  ; Load running status byte ($80..$EF)
    beq.w   PmbDone             ; No active running status -> ignore data byte
    move.w  RAM_MIDI_CHAN,d2    ; Load MIDI channel filter (0=ALL/OMNI, 1..16=CH 1..16) ; [MIDI-v308]
    beq.w   .PmbChanOK          ; 0 = OMNI -> accept messages on all 16 MIDI channels
    subq.w  #1,d2               ; Convert 1..16 -> 0..15 zero-based MIDI channel
    move.w  d1,d3               ; Copy running status byte into d3
    andi.w  #$000F,d3           ; Extract incoming MIDI channel nibble (0..15)
    cmp.w   d2,d3               ; Does incoming channel match selected RAM_MIDI_CHAN?
    beq.w   .PmbChanOK          ; Match -> process message normally
    move.w  #$FFFF,RAM_MIDI_D1  ; Non-matching channel -> clear pending data byte 1
    rts                         ; Ignore message on filtered-out MIDI channel
.PmbChanOK:
    move.w  d1,d2                                                ; [MIDI-v290]
    andi.w  #$00F0,d2                                            ; [MIDI-v290]
    cmpi.w  #$C0,d2                                              ; [MIDI-v290]
    beq.w   .PmbProgChg                                          ; [MIDI-v290]
    cmpi.w  #$D0,d2                                              ; [MIDI-v290]
    beq.w   PmbDone                                              ; [MIDI-v290]
    tst.w   RAM_MIDI_D1                                          ; [MIDI-v290]
    bpl.w   .PmbByte2                                            ; [MIDI-v290]
    move.w  d0,RAM_MIDI_D1                                       ; [MIDI-v290]
    rts                                                          ; [MIDI-v290]
.PmbByte2:                                                       ; [MIDI-v290]
    move.w  RAM_MIDI_D1,d1                                       ; [MIDI-v290]
    move.w  #$FFFF,RAM_MIDI_D1                                   ; [MIDI-v290]
    cmpi.w  #$90,d2                                              ; [MIDI-v290]
    beq.w   .PmbNoteOn                                           ; [MIDI-v290]
    cmpi.w  #$80,d2                                              ; [MIDI-v290]
    beq.w   .PmbNoteOff                                          ; [MIDI-v290]
    cmpi.w  #$B0,d2                                              ; [MIDI-v290]
    beq.w   .PmbCC                                               ; [MIDI-v290]
    cmpi.w  #$E0,d2                                              ; [MIDI-v290]
    beq.w   .PmbBend                                             ; [MIDI-v290]
    rts                                                          ; [MIDI-v290]
.PmbProgChg:                                            ;same ; GM Program Change entry ; [GM-v322]
    bsr.w   ForwardProgChgToSlave; Mirror $C0 Program Change to Slave if MASTER ; [LINK-v327]
    cmpi.w  #2,RAM_GM_PATCH_SRC                         ;same ; Is GM PATCH SRC == LOCK (2)? ; [GM-v322]
    beq.w   PmbDone             ; Ignore incoming $C0 Program Changes ; [GM-v322]
    cmpi.w  #2,RAM_MIDI_MODE    ; Is MIDI MODE set to GM MULTI (2)? ; [GM-v322]
    beq.w   .PmbGmMultiProg     ; Map 0..127 per channel into RAM_GM_CH_INST ; [GM-v322]
    cmpi.w  #40,d0              ; Legacy SYNTH (14) / 5-VOICE POLY check ; [GM-v322]
    blt.w   .PmbSetInst         ; Patch 0..39 -> set directly ; [GM-v322]
    tst.w   RAM_EXT_INST_ON     ; Check if external .wopn bank is enabled ; [GM-v322]
    beq.w   PmbDone             ; Disabled -> ignore >= 40 ; [GM-v322]
    addi.w  #128,d0             ; Offset into WOPN INST 128..255 ; [GM-v322]
.PmbSetInst:                    ; Legacy single-patch assign label ; [GM-v322]
    move.w  d0,RAM_INST_IDX     ; Update active global instrument ; [GM-v322]
    jsr     SyncModeSlots       ; Sync [GTR]/[PNO] slot memory ; [GM-v322]
    jmp     DrawScreen          ; Redraw HUD with new instrument name ; [GM-v322]
.PmbGmMultiProg:                ; GM MULTI per-channel $C0 resolver ; [GM-v322]
    andi.w  #$007F,d0           ; Clamp GM program number to 0..127 ; [GM-v322]
    tst.w   RAM_GM_PATCH_SRC    ; 0=AUTO (WOPN if ON), 1=FORCE CC0 ; [GM-v322]
    bne.w   .PmbGmMapCc0        ; 1=FORCE CC0 -> use GmToCc0Table ; [GM-v322]
    moveq   #HAS_EXT_INST,d3    ; Check if .wopn bank is compiled in ; [GM-v322]
    beq.w   .PmbGmMapCc0        ; No .wopn compiled -> use GmToCc0Table ; [GM-v322]
    tst.w   RAM_EXT_INST_ON     ; Is EXT INST enabled on Page 1? ; [GM-v322]
    beq.w   .PmbGmMapCc0        ; Off -> use GmToCc0Table ; [GM-v322]
    move.w  RAM_GM_BANK_SEL,d3
    cmpi.w  #GM_TFI_BANKS+1,d3
    blt.w   .PmbGmFixed
    bsr     RollRandomGmBank
    bsr     MapGmProgToBank
    bra.w   .PmbGmStoreCh
.PmbGmFixed: tst.w d3
    beq.w   .PmbGmUseWopn
    subq.w  #1,d3               ; Zero-base GM TFI bank index (0..N-1)           ; [GM-v370]
    lsl.w   #7,d3               ; Multiply bank index by 128 patches             ; [GM-v370]
    addi.w  #512,d3             ; Base slot 512 + bank*128                       ; [GM-v370]
    add.w   d3,d0               ; Map GM 0..127 -> selected GM TFI bank!         ; [GM-v370]
    bra.w   .PmbGmStoreCh       ; Store resolved channel patch                   ; [GM-v370]
.PmbGmUseWopn:                  ; Standard WOPN 128..255 mapping                 ; [GM-v370]
    addi.w  #128,d0             ; Map GM 0..127 -> WOPN INST 128..255            ; [GM-v322]
    bra.w   .PmbGmStoreCh       ; Jump to per-channel table store                ; [GM-v322]
.PmbGmMapCc0:                   ; Map GM 0..127 -> CC0 0..39 ; [GM-v322]
    lea     GmToCc0Table,a0     ; Point a0 to 128-byte GM->CC0 table ; [GM-v322]
    clr.w   d3                  ; Clear high byte of d3 ; [GM-v322]
    move.b  (a0,d0.w),d3        ; Look up closest CC0 patch index ; [GM-v322]
    move.w  d3,d0               ; Move resolved CC0 patch into d0 ; [GM-v322]
.PmbGmStoreCh:                  ; Store resolved patch for MIDI channel ; [GM-v322]
    move.w  RAM_MIDI_STATUS,d3  ; Read running status byte ; [GM-v322]
    andi.w  #$000F,d3           ; Extract MIDI channel (0..15) ; [GM-v322]
    add.w   d3,d3               ; Word byte offset into RAM_GM_CH_INST ; [GM-v322]
    lea     RAM_GM_CH_INST,a0   ; Point a0 to 16-word channel patch table ; [GM-v322]
    move.w  d0,(a0,d3.w)        ; Save patch index for this MIDI channel ; [GM-v322]
    rts                         ; Done handling GM Program Change ; [GM-v322]
.PmbBend:                                                 ;same ; Handle MIDI Pitch Bend ($E0) ; [MIDI-v290]
    bsr.w   Forward3ByteToSlave ; Mirror Pitch Bend ($E0, d1=LSB, d0=MSB) to Slave ; [LINK-v329]
    subi.w  #64,d0                                       ;same ; Center 7-bit MSB around 64 ; [MIDI-v290]
    muls.w  #3,d0                                                ; [MIDI-v290]
    asr.w   #1,d0                                                ; [MIDI-v290]
    move.w  d0,RAM_BEND_OFFSET                                   ; [MIDI-v290]
    jmp     RefreshLiveBend                                      ; [MIDI-v290]
.PmbCC:                                                   ;same ; Handle MIDI Control Change ($B0) ; [MIDI-v290]
    bsr.w   Forward3ByteToSlave ; Mirror Control Change ($B0, d1=CC#, d0=val) to Slave ; [LINK-v329]
    cmpi.w  #2,RAM_MIDI_MODE                             ;same ; Is MIDI MODE == GM MULTI (2)? ; [GM-v324]
    bne.w   .PmbCcNorm          ; No -> standard synth CC routing ; [GM-v324]
    tst.w   RAM_GM_CC_MIX       ; Is GM CC7/CC10 == ON (0)? ; [GM-v324]
    bne.w   .PmbCcNorm          ; OFF -> ignore CC 7 & CC 10 ; [GM-v324]
    cmpi.w  #7,d1               ; CC 7 = Channel Volume? ; [GM-v324]
    beq.w   .PmbGmVol           ; Store per-channel CC 7 volume ; [GM-v324]
    cmpi.w  #10,d1              ; CC 10 = Stereo Pan? ; [GM-v324]
    beq.w   .PmbGmPan           ; Store per-channel CC 10 YM pan ; [GM-v324]
.PmbCcNorm:                     ; Standard CC handler entry ; [GM-v324]
    cmpi.w  #1,d1               ; CC 1: Mod Wheel / JX-03 C2 Ribbon -> Auto Vibrato
    bne.w   .PmbCC3             ; Not CC 1 -> check CC 3 (JX-03 LFO Rate knob)
    lsr.w   #4,d0               ; Map 0..127 -> 0..7 Auto Vibrato tier
    move.w  d0,RAM_AUTO_VIB     ; Store Auto Vibrato tier in Work RAM
    jsr     ApplyGlobalLFO      ; Update YM2612 hardware LFO rate register $22
    jmp     RefreshMidiAutoVib  ; Immediately update $B4..$B6 PMS/AMS on held notes!
.PmbCC3:                        ; CC 3 (JX-03), CC 11 (Expression), CC 76 (GM2) -> LFO Rate
    cmpi.w  #3,d1               ; Check CC 3 (Roland JX-03 LFO Rate knob)
    beq.w   .PmbDoLfoRate       ; Match -> update LFO speed (0..4)
    cmpi.w  #11,d1              ; Check CC 11 (Expression pedal / vkeybd Expression)
    beq.w   .PmbDoLfoRate       ; Match -> update LFO speed (0..4)
    cmpi.w  #76,d1              ; Check CC 76 (GM2 standard Vibrato Rate)
    bne.w   .PmbCC10            ; Not LFO Rate -> check CC 10 (Stereo Pan)
.PmbDoLfoRate:
    mulu.w  #5,d0               ; Scale 0..127 -> 0..635 for 5-tier LFO speed
    lsr.w   #7,d0               ; Divide by 128 -> exact 0..4 (OFF..SHRED 9.5HZ)
    move.w  d0,RAM_LFO_SPEED    ; Store LFO speed index (0..4)
    tst.w   d0                  ; Is LFO Rate turned above 0 (OFF)?
    beq.w   .PmbCC3Off          ; Turned to 0 -> clear auto-engaged vibrato if set
    tst.w   RAM_AUTO_VIB        ; Is AUTO VIBRATO currently 0 (OFF, e.g. INST 00)?
    bne.w   .PmbCC3Apply        ; Already > 0 -> keep user depth
    move.w  #2,RAM_AUTO_VIB     ; Auto-engage LUSH vibrato so CC 3 rate is audible!
    bra.w   .PmbCC3Apply
.PmbCC3Off:
    clr.w   RAM_AUTO_VIB        ; Turn off vibrato when CC 3 returns to 0
.PmbCC3Apply:
    move.w  RAM_LFO_SPEED,d0    ; Load 0..4 LFO speed index
    lea     LfoRegTable,a0      ; Point a0 to YM2612 $22 frequency values ($00..$0F)
    clr.w   d1                  ; Clear high byte of d1
    move.b  (a0,d0.w),d1        ; Read exact YM2612 $22 rate byte for CC 3
    move.b  #$22,d0             ; YM2612 global LFO frequency register $22
    jsr     YMWrite0            ; Write LFO speed directly to YM2612
    jmp     RefreshMidiAutoVib  ; Immediately update $B4..$B6 PMS/AMS on held notes!
.PmbCC10:                       ; CC 10: Stereo Pan knob -> STEREO PAN (Center 64 = NORMAL)
    cmpi.w  #10,d1              ; Check if controller number == 10
    bne.w   .PmbCC64            ; Not CC 10 -> check CC 64 (Sustain Pedal)
    mulu.w  #5,d0               ; Scale 0..127 -> 0..635 into 5 zones (0..4)
    lsr.w   #7,d0               ; Divide by 128 -> raw zone 0..4 (2 = center 52..76)
    lea     MidiPanZoneTbl,a0   ; Lookup table centering Mode 0 (NORMAL) at zone 2 (64)
    clr.w   d1                  ; Clear high byte of d1
    move.b  (a0,d0.w),d1        ; Map zone 0..4 -> 2(PP), 1(OBXA), 0(NORM), 3(P5V), 4(P88)
    move.w  d1,RAM_STEREO_MODE  ; Update Stereo Pan mode
    jmp     RefreshLiveBend     ; Re-apply stereo panning immediately on held notes!
.PmbCC64:                       ; CC 64: Sustain / Hold Pedal (>=64 ON, <64 OFF)
    cmpi.w  #64,d1              ; Check if controller number == 64
    bne.w   .PmbCC74            ; Not CC 64 -> check CC 74 (Filter Cutoff / Warp)
    cmpi.w  #64,d0              ; Is CC 64 value >= 64 (pedal pressed)?
    blt.w   .PmbSusOff          ; Value 0..63 -> pedal lifted, release latched notes
    move.w  #1,RAM_MIDI_SUSTAIN ; Latch Sustain Hold ON (defers incoming Note-Offs)
    jmp     DrawScreen          ; Show [SUS] badge on main HUD immediately ; [UI-v317]
.PmbSusOff:                     ; Sustain pedal lifted (< 64): flush unheld voices
    clr.w   RAM_MIDI_SUSTAIN    ; Clear Sustain Hold flag
    jmp     FlushMidiSustain    ; Release any voice slots whose physical key is up
.PmbCC74:                       ; CC 74: Filter Cutoff / JX-03 VCF Cutoff -> OP WARP
    cmpi.w  #74,d1              ; Check if controller number == 74
    bne.w   .PmbCC91            ; Not CC 74 -> check CC 91 (Delay / Reverb)
    lsr.w   #5,d0               ; Map 0..127 -> 0..3 (OFF, MYST, ALIEN, DRIFT)
    move.w  d0,RAM_GTR_WARP     ; Apply warp mode to [GTR] slot
    move.w  d0,RAM_PNO_WARP     ; Apply warp mode to [PNO] slot
    rts                         ; Done handling CC 74
.PmbCC91:                       ; CC 91: JX-03 Delay / Reverb knob -> Stereo Delay Mode
    cmpi.w  #91,d1              ; Check if controller number == 91
    bne.w   .PmbCC93            ; Not CC 91 -> check CC 93 (Chorus / Detune)
    lsr.w   #5,d0               ; Map 0..127 -> 0..3 (OFF, CHOR, SLAP, LONG)
    move.w  d0,RAM_DLY_MODE     ; Update Stereo Delay pedal mode
    jsr     TriggerDelayPedal   ; Immediately arm stereo delay taps on held notes!
    jmp     DrawScreen          ; Update DLY:OFF/CHOR/SLAP/LONG on the HUD!
.PmbCC93:                       ; CC 93: Chorus knob -> Voice Detune / Analog Drift
    cmpi.w  #93,d1              ; Check if controller number == 93
    bne.w   .PmbCCPanic         ; Not CC 93 -> check CC 120/123 All Notes Off
    lsr.w   #4,d0               ; Map 0..127 -> 0..7 Voice Detune tier
    move.w  d0,RAM_VOICE_DETUNE ; Store Voice Detune tier in Work RAM
    rts                         ; Done handling CC 93
.PmbCCPanic:                                                     ; [MIDI-v290]
    cmpi.w  #120,d1             ; CC 120: All Sound Off -> silence all MIDI voices
    beq.w   MidiAllNotesOff                                      ; [MIDI-v290]
    cmpi.w  #121,d1             ; CC 121: Reset All Controllers (GM/DAW standard) ; [MIDI-v307]
    beq.w   .PmbResetCtrls      ; Reset LFO, Vibrato, Pan, Detune, Bend & Sustain
    cmpi.w  #123,d1                                     ;same ; CC 123: All Notes Off ; [MIDI-v290]
    beq.w   PmbAllOffLink      ; Silence local voices + forward CC 123 to Slave ; [LINK-v327]
    rts                         ; Ignore unhandled CC numbers safely
.PmbGmVol:                      ; Store CC 7 Volume (0..127) per channel ; [GM-v324]
    andi.w  #$007F,d0           ; Clamp CC 7 value to 0..127 ; [GM-v324]
    move.w  RAM_MIDI_STATUS,d2  ; Read running MIDI status byte ; [GM-v324]
    andi.w  #$000F,d2           ; Extract MIDI channel (0..15) ; [GM-v324]
    add.w   d2,d2               ; Word byte offset into RAM_GM_CH_VOL ; [GM-v324]
    lea     RAM_GM_CH_VOL,a0    ; Point a0 to 16-ch volume table ; [GM-v324]
    move.w  d0,(a0,d2.w)        ; Save channel volume (0..127) ; [GM-v324]
    rts                         ; Done handling CC 7 ; [GM-v324]
.PmbGmPan:                      ; Map CC 10 (0..127) -> YM pan ($80/$C0/$40) ; [GM-v324]
    andi.w  #$007F,d0           ; Clamp CC 10 pan value to 0..127 ; [GM-v324]
    move.w  #$0080,d3           ; Default Left ($80) for pan < 43 ; [GM-v324]
    cmpi.w  #43,d0              ; Compare pan against left threshold 43 ; [GM-v324]
    blt.w   .PgpStore           ; < 43 -> Left ($80) ; [GM-v324]
    move.w  #$00C0,d3           ; Center L+R ($C0) for pan 43..84 ; [GM-v324]
    cmpi.w  #85,d0              ; Compare pan against right threshold 85 ; [GM-v324]
    blt.w   .PgpStore           ; 43..84 -> Center ($C0) ; [GM-v324]
    move.w  #$0040,d3           ; Right ($40) for pan >= 85 ; [GM-v324]
.PgpStore:                      ; Write pan mask into RAM_GM_CH_PAN[ch] ; [GM-v324]
    move.w  RAM_MIDI_STATUS,d2  ; Read running MIDI status byte ; [GM-v324]
    andi.w  #$000F,d2           ; Extract MIDI channel (0..15) ; [GM-v324]
    add.w   d2,d2               ; Word byte offset into RAM_GM_CH_PAN ; [GM-v324]
    lea     RAM_GM_CH_PAN,a0    ; Point a0 to 16-ch pan table ; [GM-v324]
    move.w  d3,(a0,d2.w)        ; Save YM2612 L/R pan bits ; [GM-v324]
    rts                         ; Done handling CC 10 ; [GM-v324]
.PmbResetCtrls:                 ; CC 121 handler: restore default MIDI controllers ; [MIDI-v307]
    move.w  #2,RAM_LFO_SPEED    ; Restore LFO VIBRATO to default 2 (NORM 5.5HZ)
    clr.w   RAM_AUTO_VIB        ; Restore AUTO VIBRATO to 0 (OFF / WHAMMY)
    clr.w   RAM_STEREO_MODE     ; Restore STEREO PAN to 0 (NORMAL)
    clr.w   RAM_VOICE_DETUNE    ; Restore VOICE DETUNE to 0 (OFF)
    clr.w   RAM_BEND_OFFSET     ; Center Pitch Bend offset back to 0
    clr.w   RAM_MIDI_SUSTAIN    ; Release CC 64 Sustain Hold latch
    jsr     ApplyGlobalLFO      ; Write default $22 LFO rate to YM2612
    jsr     RefreshMidiAutoVib  ; Restore patch default $B4..$B6 stereo & LFO bits
    jsr     RefreshLiveBend     ; Re-center pitch on any currently held voices
    jmp     FlushMidiSustain    ; Release any sustained notes whose keys are already up
.PmbNoteOn:                                             ;same ; Handle incoming MIDI Note-On ; [MIDI-v290]
    tst.w   d0                                          ;same ; Check Note-On velocity (0=NoteOff) ; [MIDI-v290]
    beq.w   .PmbNoteOff                                 ;same ; Velocity 0 -> treat as Note-Off ; [MIDI-v290]
    cmpi.w  #2,RAM_LINK_SRC     ; Is LINK SOURCE == PAD ONLY (2)? ; [TAP-v334]
    beq.w   .PmbNoUnisonPre     ; PAD ONLY -> do not forward MIDI Note-On ; [TAP-v334]
    cmpi.w  #2,RAM_LINK_ROLE                            ;same ; LINK ROLE == UNISON (2)? ; [LINK-v328]
    bne.w   .PmbNoUnisonPre                             ;same ; No -> skip unison mirror ; [LINK-v328]
    bsr.w   MirrorUnisonRaw     ; Mirror exact Note-On (d1, vel d0) to Slave ; [LINK-v328]
.PmbNoUnisonPre:                ; Continue normal Master Note-On processing ; [LINK-v328]
    tst.w   d0                  ; Re-test Note-On velocity d0 ; [LINK-v328]
    beq.w   .PmbNoteOff                                          ; [MIDI-v290]
    cmpi.w  #2,RAM_MIDI_MODE    ; Is MIDI MODE set to GM MULTI (2)? ; [GM-v322]
    bne.w   .PmbNoteOnNorm      ; No -> standard SYNTH (14) / 5-V POLY ; [GM-v322]
    move.w  RAM_MIDI_STATUS,d2  ; Extract MIDI channel (0..15) ; [GM-v322]
    andi.w  #$000F,d2           ; Mask low nibble (0..15) ; [GM-v322]
    cmpi.w  #9,d2               ; Is this GM Channel 10 (index 9)? ; [GM-v322]
    bne.w   .PmbGmTonalChk      ; No -> check DRUMS ONLY mute filter ; [GM-v322]
    cmpi.w  #1,RAM_GM_DRUMS_CH10; Is GM DRUMS CH10 == OFF (TONAL)? ; [GM-v322]
    beq.w   .PmbNoteOnNorm      ; Yes -> play Ch 10 on FM voices ; [GM-v322]
    jmp     TriggerGmCh10Drum   ; Fire Z80 808 Kick/Snare or PSG Hat ; [GM-v322]
.PmbGmTonalChk:                 ; Non-Ch10 tonal note filter ; [GM-v322]
    cmpi.w  #2,RAM_GM_DRUMS_CH10; Is GM DRUMS CH10 == DRUMS ONLY (2)? ; [GM-v322]
    beq.w   PmbDone             ; Yes -> mute tonal tracks for live jam ; [GM-v322]
.PmbNoteOnNorm:                 ; Standard Note-On voice allocator ; [GM-v322]
    jsr     ApplyMidiKeyMap         ; ADDED FOR MIDI (v292): map d1 by RAM_MIDI_KEYS (0..3)
    tst.w   d1                      ; ADDED FOR MIDI (v292): negative = ignored black key
    bmi.w   PmbDone                 ; ADDED FOR MIDI (v292)
    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]
    moveq   #0,d5                                                ; [MIDI-v290]
.MFindSame:                                                      ; [MIDI-v290]
    cmp.w   (a2)+,d1                                             ; [MIDI-v290]
    beq.w   .MGotVoice                                           ; [MIDI-v290]
    addq.w  #1,d5                                                ; [MIDI-v290]
    cmpi.w  #5,d5                                                ; [MIDI-v290]
    blt.w   .MFindSame                                           ; [MIDI-v290]
    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]
    moveq   #0,d5                                                ; [MIDI-v290]
.MFindFree:                                                      ; [MIDI-v290]
    tst.w   (a2)+                                                ; [MIDI-v290]
    bmi.w   .MGotVoice                                           ; [MIDI-v290]
    addq.w  #1,d5                                                ; [MIDI-v290]
    cmpi.w  #5,d5                                                ; [MIDI-v290]
    blt.w   .MFindFree                                           ; [MIDI-v290]
    cmpi.w  #2,RAM_LINK_SRC     ; Is LINK SOURCE == PAD ONLY (2)? ; [TAP-v334]
    beq.w   .MStealStart        ; PAD ONLY -> steal local slot instead of MIDI TX ; [TAP-v334]
    cmpi.w  #1,RAM_LINK_ROLE                            ;same ; LINK ROLE == MASTER (1)? ; [LINK-v327]
    bne.w   .MStealStart                                ;same ; No -> local steal ; [LINK-v327]
    jmp     ForwardNoteOnToSlave; MASTER: all 5 local slots full -> send to Slave! ; [LINK-v327]
.MStealStart:                   ; Local voice-stealing entry (SOLO / SLAVE) ; [LINK-v327]
    lea     RAM_MIDI_AGES,a2                            ;same ; Point a2 to 5 voice age words ; [MIDI-v290]
    moveq   #0,d5                                       ;same ; Oldest slot index 0..4 ; [MIDI-v290]
    move.w  (a2)+,d3                                             ; [MIDI-v290]
    moveq   #1,d2                                                ; [MIDI-v290]
.MStealLp:                                                       ; [MIDI-v290]
    cmp.w   (a2)+,d3                                             ; [MIDI-v290]
    bls.w   .MStealNx                                            ; [MIDI-v290]
    move.w  -2(a2),d3                                            ; [MIDI-v290]
    move.w  d2,d5                                                ; [MIDI-v290]
.MStealNx:                                                       ; [MIDI-v290]
    addq.w  #1,d2                                                ; [MIDI-v290]
    cmpi.w  #5,d2                                                ; [MIDI-v290]
    blt.w   .MStealLp                                            ; [MIDI-v290]
.MGotVoice:                                                      ; [MIDI-v290]
    cmpi.w  #6,RAM_MIDI_SUSTAIN ; Mode 6 (1-CHORD LATCH): flush old chord when starting new one ; [MIDI-v312]
    bne.w   .MgvNoLatchFlush
    tst.w   RAM_MIDI_HELD       ; Were all previous fingers lifted (sustained chord)?
    bne.w   .MgvNoLatchFlush    ; Still holding notes in same chord -> keep adding voices
    movem.l d1/d5,-(sp)         ; Save new MIDI note d1 & voice slot d5
    jsr     FlushMidiSustain    ; Silence previous latched chord cleanly!
    movem.l (sp)+,d1/d5         ; Restore new MIDI note d1 & voice slot d5
.MgvNoLatchFlush:
    move.w  RAM_MIDI_HELD,d0    ; Load 5-bit mask of physically held MIDI voice slots
    bset    d5,d0               ; Mark voice slot d5 (0..4) as physically held down
    move.w  d0,RAM_MIDI_HELD    ; Save updated physical-held mask for CC 64 Sustain
    lea     RAM_MIDI_SUSTMR,a2  ; Clear any pending sustain countdown on slot d5 ; [MIDI-v312]
    move.w  d5,d0
    add.w   d0,d0
    clr.w   (a2,d0.w)
    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]
    move.w  d5,d0                                                ; [MIDI-v290]
    add.w   d0,d0                                                ; [MIDI-v290]
    move.w  d1,(a2,d0.w)                                         ; [MIDI-v290]
    addq.w  #1,RAM_MIDI_TICK                                     ; [MIDI-v290]
    lea     RAM_MIDI_AGES,a2                                     ; [MIDI-v290]
    move.w  RAM_MIDI_TICK,(a2,d0.w)                              ; [MIDI-v290]
    move.w  RAM_MIDI_LAST,d7        ; ADDED FOR MIDI (v292): prior MIDI note ($FFFF=fresh)
    move.w  d1,RAM_MIDI_LAST        ; ADDED FOR MIDI (v292): save newest MIDI note
    tst.w   RAM_MIDI_MODE           ; ADDED FOR MIDI (v292): 0=SYNTH 14, 1=5-VOICE POLY
    bne.w   .MPoly5Voice            ; ADDED FOR MIDI (v292)
    move.w  RAM_ARTIC_MODE,d2       ; ADDED FOR MIDI (v292): dispatch all 14 HUD synth modes
    beq.w   .MPoly5Voice            ; ADDED FOR MIDI (v292): 0 = [POLY]
    cmpi.w  #1,d2
    beq.w   .MLegaNoteOn            ; ADDED FOR MIDI (v292): 1 = [LEGA] glide
    cmpi.w  #2,d2
    beq.w   .MHarmNoteOn            ; ADDED FOR MIDI (v292): 2 = [HARM]
    cmpi.w  #10,d2
    beq.w   .MHarmNoteOn            ; ADDED FOR MIDI (v292): 10 = [T+HRM]
    cmpi.w  #3,d2
    beq.w   .MDualNoteOn            ; ADDED FOR MIDI (v292): 3 = [DUAL]
    cmpi.w  #4,d2
    beq.w   .MDualNoteOn            ; ADDED FOR MIDI (v292): 4 = [DUAL+]
    cmpi.w  #7,d2
    beq.w   .MDualNoteOn            ; ADDED FOR MIDI (v292): 7 = [TRIPL]
    cmpi.w  #8,d2
    beq.w   .MDualNoteOn            ; ADDED FOR MIDI (v292): 8 = [TRPL+]
    ; Modes 5=[P+ARP], 6=[D+ARP], 9=[T+ARP], 11=[TARPH], 12=[ARPH], 13=[ARP] ; ADDED FOR MIDI (v292)
    cmpi.w  #5,d2
    bne.w   .MArpArm
    movem.w d0-d1/d5,-(sp)          ; ADDED FOR MIDI (v292): [P+ARP] sound chord voice
    jsr     .MPolySoundSlot
    movem.w (sp)+,d0-d1/d5
.MArpArm:
    tst.w   d7                      ; ADDED FOR MIDI (v292): already holding MIDI keys?
    bpl.w   .MArpUI
    clr.w   RAM_MIDI_STEP           ; ADDED FOR MIDI (v292): reset step on 1st key
    move.w  #1,RAM_ARP_TIMER        ; ADDED FOR MIDI (v292): fire 1st step next VBL
.MArpUI:
    jsr     RebuildMidiTorus
    jmp     DrawScreen
.MLegaNoteOn:                       ; ADDED FOR MIDI (v292): Mode 1 [LEGA]
    jsr     MidiNoteToPitch16
    tst.w   d7
    bmi.w   .MLegaFresh
    move.w  d4,RAM_SLIDE_TGT        ; ADDED FOR MIDI (v292): glide smoothly to new note
    jsr     RebuildMidiTorus
    jsr     UpdateLivePSGLayer
    jmp     DrawScreen
.MLegaFresh:
    move.w  d4,RAM_SLIDE_CUR
    move.w  d4,RAM_SLIDE_TGT
    clr.w   RAM_SLIDE_DET
    cmpi.w  #2,RAM_MODE
    bne.w   .MLegaFM
    move.w  d4,RAM_SLIDE_CUR+4
    jsr     TriggerPCMWave
    bra.w   .MLegaPost
.MLegaFM:
    move.w  d4,-(sp)
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  (sp)+,d4
    moveq   #0,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
.MLegaPost:
    jsr     RebuildMidiTorus
    jsr     UpdateLivePSGLayer
    jsr     TriggerDelayPedal
    jmp     DrawScreen
.MHarmNoteOn:                       ; ADDED FOR MIDI (v292): [HARM]/[T+HRM]
    jsr     TriggerMidiHarmVoice
    jsr     RebuildMidiTorus
    jsr     UpdateLivePSGLayer
    jmp     DrawScreen
.MDualNoteOn:                       ; ADDED FOR MIDI (v292): [DUAL]/[TRIPL]
    jsr     TriggerMidiDualVoice
    jsr     RebuildMidiTorus
    jsr     UpdateLivePSGLayer
    jsr     TriggerDelayPedal
    jmp     DrawScreen
.MPoly5Voice:                       ; ADDED FOR MIDI (v292): original 5-voice poly
    cmpi.w  #2,RAM_MODE             ; ADDED FOR MIDI (v297): pure [PCM] slot
    beq.w   .MPcmDirect
    jsr     .MPolySoundSlot
    cmpi.w  #7,RAM_ARTIC_MODE                                    ; [MIDI-v290]
    blt.w   .MSyncUI                                             ; [MIDI-v290]
.MPcmOn:                                                         ; [MIDI-v290]
    move.w  d4,RAM_SLIDE_CUR+4                                   ; [MIDI-v290]
    jsr     TriggerPCMWave                                       ; [MIDI-v290]
    bra.w   .MSyncUI
.MPcmDirect:                      ; ADDED FOR MIDI (v297): sync WAV & OCT, skip FM
    move.w  d1,-(sp)
    jsr     SyncModeSlots
    move.w  (sp)+,d1
    jsr     MidiNoteToPitch16
    move.w  d4,RAM_SLIDE_CUR
    move.w  d4,RAM_SLIDE_CUR+4
    jsr     TriggerPCMWave
.MSyncUI:                                                        ; [MIDI-v290]
    jsr     RebuildMidiTorus                                     ; [MIDI-v290]
    jsr     UpdateLivePSGLayer                                   ; [MIDI-v290]
    jsr     TriggerDelayPedal   ; Fire stereo delay taps in MIDI [POLY] mode! ; [MIDI-v303]
    jmp     DrawScreen                                           ; [MIDI-v290]
.MPolySoundSlot:                    ; Sound 1 poly slot + GM MULTI ; [GM-v322]
    move.w  d0,-(sp)            ; Save Note-On velocity (1..127) ; [GM-v322]
    move.w  d1,d4               ; Copy mapped MIDI note to d4 ; [GM-v322]
    subi.w  #12,d4              ; Convert MIDI note -> semitone ; [GM-v322]
    bpl.w   .MPitchOK           ; Clamp >= 0 ; [GM-v322]
    clr.w   d4                  ; Floor at semitone 0 ; [GM-v322]
.MPitchOK:                      ; Valid semitone offset ; [GM-v322]
    lsl.w   #4,d4               ; Scale to 1/16th-semitone pitch ; [GM-v322]
    move.w  d5,d0               ; Compute word offset (slot * 2) ; [GM-v322]
    add.w   d0,d0               ; Double d0 for word indexing ; [GM-v322]
    lea     RAM_SLIDE_CUR,a2    ; Point a2 to current slide array ; [GM-v322]
    move.w  d4,(a2,d0.w)        ; Store current voice pitch ; [GM-v322]
    lea     RAM_SLIDE_TGT,a2    ; Point a2 to target slide array ; [GM-v322]
    move.w  d4,(a2,d0.w)        ; Store target voice pitch ; [GM-v322]
    move.w  (sp)+,d6            ; Pop Note-On velocity into d6 ; [GM-v322]
    movem.w d4-d6,-(sp)         ; Push pitch, slot, velocity ; [GM-v322]
    jsr     MidiKeyOffCh        ; Key-Off slot d5 before patch load ; [GM-v322]
    jsr     ResolveMidiSlotInst ; d0 = panel or RAM_GM_CH_INST[ch] ; [GM-v322]
    move.w  d0,-(sp)            ; Save resolved patch across load ; [GM-v322]
    move.w  4(sp),d5            ; Reload voice slot d5 (0..4) ; [GM-v322]
    cmpi.w  #3,d5               ; Bank 0 (0..2) or Bank 1 (3..4)? ; [GM-v322]
    bge.w   .MLoadB1            ; Slots 3..4 -> Bank 1 ; [GM-v322]
    move.w  d5,d1               ; Bank 0 channel index (0..2) ; [GM-v322]
    jsr     LoadFMPatch0        ; Load FM patch onto Bank 0 ; [GM-v322]
    bra.w   .MPostPatch         ; Proceed to velocity TL scaling ; [GM-v322]
.MLoadB1:                       ; Bank 1 patch loader ; [GM-v322]
    move.w  d5,d1               ; Copy slot 3..4 into d1 ; [GM-v322]
    subq.w  #3,d1               ; Map slot 3..4 -> Bank 1 ch 0..1 ; [GM-v322]
    jsr     LoadFMPatch1        ; Load FM patch onto Bank 1 ; [GM-v322]
.MPostPatch:                    ; Post-patch velocity & pitch setup ; [GM-v322]
    move.w  (sp)+,d0            ; Pop resolved patch index into d0 ; [GM-v322]
    move.w  2(sp),d5            ; Reload voice slot d5 (0..4) ; [GM-v322]
    move.w  4(sp),d6            ; Reload Note-On velocity into d6 ; [GM-v322]
    jsr     ApplyMidiVelocityTL ; Attenuate carrier TL by velocity ; [GM-v322]
    move.w  (sp),d4             ; Reload pitch << 4 ; [GM-v322]
    move.w  2(sp),d5            ; Reload voice slot d5 (0..4) ; [GM-v322]
    clr.w   d7                  ; Zero detune offset ; [GM-v322]
    jsr     WriteVoicePitch     ; Write YM2612 F-Num & Block ; [GM-v322]
    move.w  2(sp),d5            ; Reload voice slot d5 (0..4) ; [GM-v322]
    jsr     MidiKeyOnCh         ; Key-On YM2612 channel d5 ; [GM-v322]
    movem.w (sp)+,d4-d6         ; Restore pitch, slot, velocity ; [GM-v322]
    rts                         ; Return from .MPolySoundSlot ; [GM-v322]
.PmbNoteOff:                                            ;same ; Handle incoming MIDI Note-Off ; [MIDI-v290]
    jsr     ApplyMidiKeyMap                             ;same ; Map released note identically ; [MIDI-v292]
    move.w  RAM_LINK_ROLE,d0    ; Load LINK ROLE (0..3) ; [LINK-v328]
    beq.w   .PmbNoLocal         ; 0 = OFF -> release local voice only ; [LINK-v328]
    cmpi.w  #3,d0               ; 3 = SLAVE -> release local voice only ; [LINK-v328]
    beq.w   .PmbNoLocal         ; SLAVE -> skip Slave Note-Off forward ; [LINK-v328]
    bsr.w   ReleaseSlaveNote    ; MASTER (1) or UNISON (2) -> release Slave voice ; [LINK-v328]
.PmbNoLocal:                    ; Local 5-slot Note-Off scan ; [LINK-v327]
    tst.w   d1
    bmi.w   PmbDone
    lea     RAM_MIDI_NOTES,a2   ; Point a2 to 5-word active MIDI note table
    moveq   #0,d5               ; Voice slot index d5 = 0..4
.MOffLp:                        ; Scan all 5 slots for released note d1
    cmp.w   (a2),d1             ; Does slot d5 hold the released MIDI note?
    bne.w   .MOffNx             ; No -> check next slot
    move.w  RAM_MIDI_HELD,d0    ; Load physical key-held bitmask
    bclr    d5,d0               ; Clear bit d5 (finger is now lifted from this key)
    move.w  d0,RAM_MIDI_HELD    ; Save updated physical key-held bitmask
    move.w  RAM_MIDI_SUSTAIN,d0 ; Load sustain mode (0=OFF, 1=HOLD, 2..5=TIMED, 6=LATCH) ; [MIDI-v312]
    beq.w   .MOffDoRel          ; 0 = OFF -> release slot d5 immediately
    cmpi.w  #2,d0               ; Modes 2..6 = Timed / capped sustain?
    blt.w   .MOffNx             ; Mode 1 (HOLD) -> keep slot d5 indefinitely
    cmpi.w  #6,d0               ; Mode 6 (1-CHORD LATCH)?
    blt.w   .MOffTimed          ; Modes 2..5 -> always use timed countdown
    tst.w   RAM_LATCH_CAP       ; Mode 6: check 12s auto-fade cap ($FF01A8) ; [MIDI-v316]
    beq.w   .MOffNx             ; 0 = infinite latch until next fresh chord
.MOffTimed:
    subq.w  #2,d0               ; Map mode 2..6 -> index 0..4 into MidiSusFramesTbl
    add.w   d0,d0               ; Word byte offset
    lea     MidiSusFramesTbl,a3 ; Lookup countdown duration in 60Hz frames
    move.w  (a3,d0.w),d3        ; d3 = release frames (30, 90, 180, 360, or 720)
    lea     RAM_MIDI_SUSTMR,a3  ; Point a3 to 5-word per-slot sustain timer array
    move.w  d5,d0               ; Slot index d5
    add.w   d0,d0               ; Word byte offset
    move.w  d3,(a3,d0.w)        ; Arm countdown timer for slot d5
    bra.w   .MOffNx             ; Leave slot d5 sounding until timer expires
.MOffDoRel:
    move.w  #$FFFF,(a2)         ; Mark MIDI note slot d5 free ($FFFF)
    lea     RAM_SLIDE_CUR,a3    ; Point a3 to 5-word live voice pitch array
    move.w  d5,d0               ; Copy slot index d5
    add.w   d0,d0               ; Word byte offset (d5 * 2)
    move.w  #$FFFF,(a3,d0.w)    ; Mark live voice pitch slot idle ($FFFF)
    move.w  d5,-(sp)            ; Save slot index across YM2612 Key-Off
    jsr     MidiKeyOffCh        ; Send YM2612 Key-Off for channel d5
    move.w  (sp)+,d5            ; Restore slot index d5
.MOffNx:                        ; Advance to next MIDI voice slot
    addq.l  #2,a2               ; Advance RAM_MIDI_NOTES pointer by 1 word
    addq.w  #1,d5               ; Increment slot index (0..4)
    cmpi.w  #5,d5               ; Checked all 5 voice slots?
    blt.w   .MOffLp             ; Loop until d5 == 5
    tst.w   RAM_MIDI_SUSTAIN    ; If Sustain is holding notes, keep Torus & voices latched
    bne.w   PmbDone             ; Exit without muting sustained notes
MOffPostFlush:                  ; Global cleanup label shared with FlushMidiSustain
    jsr     RebuildMidiTorus    ; Rebuild 12-Tone Torus & Strip active pitch-class mask
    tst.w   RAM_ACTIVE_MASK                             ;same ; Any active Master MIDI keys left? ; [MIDI-v290]
    bne.w   .MOffRemains                                ;same ; Held MIDI keys remain ; [MIDI-v290]
    bsr.w   AutoFlushSlaveIfIdle; All Master keys up -> send CC 123 to Slave ; [LINK-v332]
    move.w  #$FFFF,RAM_MIDI_LAST    ; ADDED FOR MIDI (v292)
    clr.w   RAM_MIDI_STEP
    clr.w   RAM_DP_T2
    clr.w   RAM_PCM_ACTIVE                                       ; [MIDI-v290]
    jsr     SyncPCMToZ80                                         ; [MIDI-v290]
    move.b  #$28,d0                 ; ADDED FOR MIDI (v292): Key-Off layered FM Ch0..3
    move.b  #$00,d1
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    move.b  #$02,d1
    jsr     YMWrite0
    move.b  #$04,d1
    jsr     YMWrite0
    bra.w   .MOffHold
.MOffRemains:                       ; ADDED FOR MIDI (v292): fall back in mono modes
    tst.w   RAM_MIDI_MODE
    bne.w   .MOffHold
    move.w  RAM_ARTIC_MODE,d2
    beq.w   .MOffHold
    cmpi.w  #5,d2
    beq.w   .MOffHold
    cmpi.w  #6,d2
    beq.w   .MOffHold
    cmpi.w  #9,d2
    beq.w   .MOffHold
    cmpi.w  #11,d2
    bge.w   .MOffHold
    lea     RAM_MIDI_NOTES,a2
    moveq   #4,d0
.MOffFindLp:
    move.w  (a2)+,d1
    bpl.w   .MOffGotFb
    dbf     d0,.MOffFindLp
    bra.w   .MOffHold
.MOffGotFb:
    move.w  d1,RAM_MIDI_LAST
    cmpi.w  #1,d2
    bne.w   .MOffFbHrm
    jsr     MidiNoteToPitch16
    move.w  d4,RAM_SLIDE_TGT
    bra.w   .MOffHold
.MOffFbHrm:
    cmpi.w  #2,d2
    beq.w   .MOffDoHrm
    cmpi.w  #10,d2
    bne.w   .MOffDoDual
.MOffDoHrm:
    jsr     TriggerMidiHarmVoice
    bra.w   .MOffHold
.MOffDoDual:
    jsr     TriggerMidiDualVoice
.MOffHold:                                                       ; [MIDI-v290]
    jsr     UpdateLivePSGLayer                                   ; [MIDI-v290]
    jmp     DrawScreen                                           ; [MIDI-v290]
FlushMidiSustain:               ; Releases any MIDI slots whose physical key was lifted ; [MIDI-v302]
    lea     RAM_MIDI_NOTES,a2   ; Point a2 to 5-word active MIDI note table
    move.w  RAM_MIDI_HELD,d4    ; d4 = 5-bit mask of keys still physically held
    moveq   #0,d5               ; Slot index d5 = 0..4
.FmsLp:                         ; Check each of the 5 MIDI voice slots
    tst.w   (a2)                ; Is slot d5 currently active (>= 0)?
    bmi.w   .FmsNx              ; Empty ($FFFF) -> skip
    btst    d5,d4               ; Is finger still physically holding slot d5?
    bne.w   .FmsNx              ; Yes -> keep sounding!
    move.w  #$FFFF,(a2)         ; Finger was lifted -> free MIDI note slot d5
    lea     RAM_MIDI_SUSTMR,a3  ; Clear sustain timer for freed slot d5 ; [MIDI-v312]
    move.w  d5,d0
    add.w   d0,d0
    clr.w   (a3,d0.w)
    lea     RAM_SLIDE_CUR,a3    ; Point a3 to live voice pitch array
    move.w  d5,d0               ; Copy slot index d5
    add.w   d0,d0               ; Word byte offset (d5 * 2)
    move.w  #$FFFF,(a3,d0.w)    ; Mark live voice pitch slot idle ($FFFF)
    movem.w d4-d5,-(sp)         ; Save held mask & slot index across YMWrite0
    jsr     MidiKeyOffCh        ; Key-Off YM2612 channel d5
    movem.w (sp)+,d4-d5         ; Restore held mask & slot index
.FmsNx:                         ; Next slot
    addq.l  #2,a2               ; Advance note pointer by 1 word
    addq.w  #1,d5               ; Increment slot index
    cmpi.w  #5,d5               ; Checked all 5 slots?
    blt.w   .FmsLp              ; Loop until d5 == 5
    bra.w   MOffPostFlush       ; Update Torus, fall back mono/PCM if empty, and redraw
SoftenMidiVoiceRelease:         ; Sets smooth RR=6 (QUICK/SHORT) or RR=5 (MED/LONG) ; [MIDI-v314]
    moveq   #$56,d2             ; SL=5, RR=6 (~0.35s) smooth fade-out for QUICK / SHORT
    cmpi.w  #4,RAM_MIDI_SUSTAIN ; Is mode MEDIUM (4) or LONG (5)?
    blt.w   .SmvrCh             ; No (QUICK=2 or SHORT=3) -> keep RR=6
    moveq   #$55,d2             ; SL=5, RR=5 (~0.7s) lush fade-out for MEDIUM / LONG
.SmvrCh:
    cmpi.w  #3,d5               ; Bank 0 (slots 0..2) or Bank 1 (slots 3..4)?
    bge.w   .SmvrBank1          ; Slots 3..4 -> write YM2612 Bank 1
    move.b  #$80,d0             ; Op 1 SL/RR register ($80 + ch)
    add.b   d5,d0
    move.b  d2,d1
    jsr     YMWrite0
    move.b  #$84,d0             ; Op 2 SL/RR register ($84 + ch)
    add.b   d5,d0
    move.b  d2,d1
    jsr     YMWrite0
    move.b  #$88,d0             ; Op 3 SL/RR register ($88 + ch)
    add.b   d5,d0
    move.b  d2,d1
    jsr     YMWrite0
    move.b  #$8C,d0             ; Op 4 SL/RR register ($8C + ch)
    add.b   d5,d0
    move.b  d2,d1
    jmp     YMWrite0
.SmvrBank1:
    subq.w  #3,d5               ; Map slot 3..4 -> Bank 1 channel 0..1
    move.b  #$80,d0             ; Bank 1 Op 1 SL/RR ($80 + ch)
    add.b   d5,d0
    move.b  d2,d1
    jsr     YMWrite1
    move.b  #$84,d0             ; Bank 1 Op 2 SL/RR ($84 + ch)
    add.b   d5,d0
    move.b  d2,d1
    jsr     YMWrite1
    move.b  #$88,d0             ; Bank 1 Op 3 SL/RR ($88 + ch)
    add.b   d5,d0
    move.b  d2,d1
    jsr     YMWrite1
    move.b  #$8C,d0             ; Bank 1 Op 4 SL/RR ($8C + ch)
    add.b   d5,d0
    move.b  d2,d1
    jmp     YMWrite1
MidiKeyOffCh:                                                    ; [MIDI-v290]
    move.b  #$28,d0                                              ; [MIDI-v290]
    move.b  d5,d1                                                ; [MIDI-v290]
    cmpi.b  #3,d1                                                ; [MIDI-v290]
    blt.w   .MkoGo                                               ; [MIDI-v290]
    addq.b  #1,d1                                                ; [MIDI-v290]
.MkoGo:                                                          ; [MIDI-v290]
    jmp     YMWrite0                                             ; [MIDI-v290]
MidiKeyOnCh:                                                     ; [MIDI-v290]
    move.b  #$28,d0                                              ; [MIDI-v290]
    move.b  d5,d1                                                ; [MIDI-v290]
    cmpi.b  #3,d1                                                ; [MIDI-v290]
    blt.w   .MkiGo                                               ; [MIDI-v290]
    addq.b  #1,d1                                                ; [MIDI-v290]
.MkiGo:                                                          ; [MIDI-v290]
    ori.b   #$F0,d1                                              ; [MIDI-v290]
    jmp     YMWrite0                                             ; [MIDI-v290]
RebuildMidiTorus:                                   ;same ; Build root-relative MIDI mask for Torus/Strip ; [MIDI-v290]
    clr.w   d2                                      ;same ; d2 = 12-bit RAM_ACTIVE_MASK accumulator ; [MIDI-v290]
    move.w  #$FFFF,d3                               ;same ; d3 = most recent RAM_LEAD_PC ($FFFF=none) ; [MIDI-v290]
    move.w  RAM_KEY_ROOT,d4     ; Load active tonic root (0..11) for MIDI HUD ; [MIDI-v326]
    andi.w  #$000F,d4           ; Mask root key to 0..15 ; [MIDI-v326]
    lea     RAM_MIDI_NOTES,a2                       ;same ; Point a2 to 5 active MIDI note slots ; [MIDI-v290]
    moveq   #4,d0                                   ;same ; Loop across 5 MIDI voice slots (4..0) ; [MIDI-v290]
.RmtLp:                                            ;same ; Per-slot MIDI note -> root-relative cell ; [MIDI-v290]
    move.w  (a2)+,d1                                ;same ; Load MIDI note (0..127, or $FFFF if free) ; [MIDI-v290]
    bmi.w   .RmtNx                                  ;same ; Negative ($FFFF) -> slot empty, skip ; [MIDI-v290]
    sub.w   d4,d1               ; Subtract RAM_KEY_ROOT so root = Cell 0 ; [MIDI-v326]
    addi.w  #17,d1              ; +12 (keep >=0) +5 (Torus 12-o-clock offset) ; [MIDI-v326]
.RmtMod:                                           ;same ; Modulo-12 wrap loop for Torus/Strip index ; [MIDI-v290]
    cmpi.w  #12,d1                                  ;same ; Is index >= 12? ; [MIDI-v290]
    blt.w   .RmtSet                                 ;same ; 0..11 -> valid root-relative pitch class ; [MIDI-v290]
    subi.w  #12,d1                                  ;same ; Subtract 12 to wrap into 0..11 ; [MIDI-v290]
    bra.w   .RmtMod                                 ;same ; Continue modulo-12 wrap ; [MIDI-v290]
.RmtSet:                                                         ; [MIDI-v290]
    bset    d1,d2                                                ; [MIDI-v290]
    move.w  d1,d3                                                ; [MIDI-v290]
.RmtNx:                                                          ; [MIDI-v290]
    dbf     d0,.RmtLp                                            ; [MIDI-v290]
    move.w  d2,RAM_ACTIVE_MASK                                   ; [MIDI-v290]
    move.w  d3,RAM_LEAD_PC                                       ; [MIDI-v290]
    rts                                                          ; [MIDI-v290]
MidiAllNotesOff:                                                 ; [MIDI-v290]
    clr.w   RAM_MIDI_SUSTAIN    ; Clear CC 64 Sustain latch on Panic / All Notes Off ; [MIDI-v302]
    clr.w   RAM_MIDI_HELD       ; Clear physical held-key bitmask                    ; [MIDI-v302]
    clr.l   RAM_MIDI_SUSTMR     ; Clear all 5 per-slot sustain timers                ; [MIDI-v312]
    clr.l   RAM_MIDI_SUSTMR+4   ;                                                    ; [MIDI-v312]
    clr.w   RAM_MIDI_SUSTMR+8   ;                                                    ; [MIDI-v312]
    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]
    moveq   #0,d5                                                ; [MIDI-v290]
.ManLp:                                                          ; [MIDI-v290]
    move.w  #$FFFF,(a2)+                                         ; [MIDI-v290]
    move.w  d5,-(sp)                                             ; [MIDI-v290]
    jsr     MidiKeyOffCh                                         ; [MIDI-v290]
    move.w  (sp)+,d5                                             ; [MIDI-v290]
    addq.w  #1,d5                                                ; [MIDI-v290]
    cmpi.w  #5,d5                                                ; [MIDI-v290]
    blt.w   .ManLp                                               ; [MIDI-v290]
    clr.w   RAM_ACTIVE_MASK                                      ; [MIDI-v290]
    move.w  #$FFFF,RAM_LEAD_PC                                   ; [MIDI-v290]
    clr.w   RAM_PCM_ACTIVE                                       ; [MIDI-v290]
    jsr     SyncPCMToZ80                                         ; [MIDI-v290]
    jsr     SilencePSG                                           ; [MIDI-v290]
    jmp     DrawScreen                                           ; [MIDI-v290]
PmbDone:                                                         ; [MIDI-v290]
    rts                                                          ; [MIDI-v290]
TriggerMidiHarmVoice:               ; ADDED FOR MIDI (v292): d1=MIDI -> Ch0+Ch1+Ch3
    move.w  d1,-(sp)
    jsr     SyncModeSlots
    move.w  (sp),d1
    jsr     MidiNoteToPitch16
    move.w  d4,RAM_SLIDE_CUR
    lsr.w   #4,d4
    move.w  RAM_HARM_INT,d0
    add.w   d0,d0
    lea     HarmStepTable,a0
    move.w  (a0,d0.w),d3
    jsr     CalcScaleInterval
    lsl.w   #4,d1
    move.w  d1,RAM_SLIDE_CUR+2
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    move.b  #$04,d1
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    move.w  d0,d2
    cmpi.w  #10,RAM_ARTIC_MODE
    beq.w   .TmhTri
    cmpi.w  #11,RAM_ARTIC_MODE
    bne.w   .TmhLd
.TmhTri:
    move.w  RAM_GTR_INST,d0
    move.w  RAM_PNO_INST,d2
.TmhLd:
    move.w  d2,-(sp)
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  (sp)+,d0
    moveq   #1,d1
    jsr     LoadFMPatch0
    moveq   #9,d0
    moveq   #0,d1
    jsr     LoadFMPatch1
    move.w  RAM_SLIDE_CUR+2,d4
    moveq   #1,d5
    moveq   #5,d7
    jsr     WriteVoicePitch
    move.w  RAM_SLIDE_CUR,d4
    moveq   #0,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.w  RAM_SLIDE_CUR,d4
    subi.w  #192,d4
    bpl.w   .TmhBassOK
    clr.w   d4
.TmhBassOK:
    moveq   #3,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
    move.b  #$F1,d1
    jsr     YMWrite0
    move.b  #$F4,d1
    jsr     YMWrite0
    move.w  (sp)+,d1
    cmpi.w  #10,RAM_ARTIC_MODE
    beq.w   .TmhPcm
    cmpi.w  #11,RAM_ARTIC_MODE
    bne.w   .TmhRet
.TmhPcm:
    move.w  RAM_SLIDE_CUR,RAM_SLIDE_CUR+4
    jsr     TriggerPCMWave
.TmhRet:
    rts
TriggerMidiDualVoice:               ; ADDED FOR MIDI (v292): d1=MIDI -> [GTR]+[PNO]+[PCM]
    move.w  d1,-(sp)
    jsr     SyncModeSlots
    move.w  (sp)+,d1
    jsr     MidiNoteToPitch16
    move.w  d4,RAM_SLIDE_CUR
    move.w  d4,RAM_SLIDE_CUR+2
    move.w  d4,RAM_SLIDE_CUR+4
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    move.w  RAM_GTR_INST,d0
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    moveq   #1,d1
    jsr     LoadFMPatch0
    move.w  RAM_SLIDE_CUR,d4
    moveq   #0,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.w  RAM_SLIDE_CUR+2,d4
    moveq   #1,d5
    moveq   #3,d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
    move.w  RAM_ARTIC_MODE,d0
    cmpi.w  #4,d0
    beq.w   .TmdStagger
    cmpi.w  #8,d0
    beq.w   .TmdStagger
    clr.w   $FF00BC
    clr.w   RAM_DP_T2
    move.b  #$F1,d1
    jsr     YMWrite0
    cmpi.w  #7,RAM_ARTIC_MODE
    blt.w   .TmdRet
    jmp     TriggerPCMWave
.TmdStagger:
    move.w  #DUAL_PLUS_DELAY,$FF00BC
    cmpi.w  #8,RAM_ARTIC_MODE
    bne.w   .TmdRet
    move.w  #DUAL_PLUS_DELAY*2,RAM_DP_T2
    move.w  RAM_SLIDE_CUR+4,d4
    jmp     SetPCMStepGlobal
.TmdRet:
    rts
TickMidiArp:                        ; ADDED FOR MIDI (v292): VBlank MIDI arpeggiator
    lea     RAM_MIDI_SUSTMR,a2  ; Tick per-slot timed sustain countdowns (Modes 2..5) ; [MIDI-v312]
    lea     RAM_MIDI_NOTES,a3   ; Point a3 to active MIDI note slots
    moveq   #0,d5               ; Voice slot index d5 = 0..4
    clr.w   d6                  ; Dirty flag: 1 if any timed voice expired this frame
.TmaSusLp:
    tst.w   (a2)                ; Is sustain timer active on slot d5?
    beq.w   .TmaSusNx           ; 0 -> inactive, skip
    subq.w  #1,(a2)             ; Decrement 60Hz sustain countdown
    bne.w   .TmaSusNx           ; Still counting -> keep sounding
    move.w  #$FFFF,(a3)         ; Timer reached 0 -> free MIDI note slot d5
    lea     RAM_SLIDE_CUR,a0    ; Mark live voice pitch slot idle ($FFFF)
    move.w  d5,d0
    add.w   d0,d0
    move.w  #$FFFF,(a0,d0.w)
    movem.l d5-d6/a2-a3,-(sp)   ; Save loop registers across YMWrite0/YMWrite1
    jsr     SoftenMidiVoiceRelease ; Set smooth YM2612 RR=5..6 fade tail on slot d5 ; [MIDI-v314]
    move.w  2(sp),d5            ; Reload slot index d5 low word from movem.l d5-d6/a2-a3
    jsr     MidiKeyOffCh        ; Send YM2612 Key-Off so hardware envelope fades smoothly
    movem.l (sp)+,d5-d6/a2-a3   ; Restore loop registers
    moveq   #1,d6               ; Mark dirty so Torus & UI redraw once after loop
.TmaSusNx:
    addq.l  #2,a2               ; Next timer word
    addq.l  #2,a3               ; Next note word
    addq.w  #1,d5               ; Next slot (0..4)
    cmpi.w  #5,d5
    blt.w   .TmaSusLp
    tst.w   d6                  ; Did any timed sustain voice expire this tick?
    beq.w   .TmaSusDone
    jsr     MOffPostFlush       ; Rebuild Torus, silence mono/PCM if empty, and redraw
.TmaSusDone:
    tst.w   RAM_MIDI_LAST           ; Tick DUAL+/TRPL+ stagger blooms when MIDI key held
    bmi.w   .TmaChkMode
    tst.w   $FF00BC
    beq.w   .TmaChkDp2
    subq.w  #1,$FF00BC
    bne.w   .TmaChkDp2
    move.b  #$28,d0
    move.b  #$F1,d1
    jsr     YMWrite0
.TmaChkDp2:
    tst.w   RAM_DP_T2
    beq.w   .TmaChkMode
    subq.w  #1,RAM_DP_T2
    bne.w   .TmaChkMode
    jsr     EnablePCMDAC
.TmaChkMode:
    tst.w   RAM_MIDI_MODE
    bne.w   .TmaDone
    move.w  RAM_ARTIC_MODE,d2
    cmpi.w  #5,d2
    beq.w   .TmaGo
    cmpi.w  #6,d2
    beq.w   .TmaGo
    cmpi.w  #9,d2
    beq.w   .TmaGo
    cmpi.w  #11,d2
    bge.w   .TmaGo
    rts
.TmaGo:
    lea     RAM_MIDI_NOTES,a2
    lea     RAM_NOTE_BUF+20,a3
    clr.w   d5
    moveq   #4,d0
.TmaColl:
    move.w  (a2)+,d1
    bmi.w   .TmaCollNx
    move.w  d1,(a3)+
    addq.w  #1,d5
.TmaCollNx:
    dbf     d0,.TmaColl
    tst.w   d5
    beq.w   .TmaDone
    subq.w  #1,RAM_ARP_TIMER
    bgt.w   .TmaDone
    move.w  RAM_ARP_SPEED,d0
    add.w   d0,d0
    lea     ArpSpeedTable,a0
    move.w  (a0,d0.w),RAM_ARP_TIMER
    cmpi.w  #2,d5
    blt.w   .TmaPick
    move.w  d5,d6
    subq.w  #2,d6
.TmaSortOuter:
    lea     RAM_NOTE_BUF+20,a3
    move.w  d6,d7
.TmaSortInner:
    move.w  (a3),d0
    cmp.w   2(a3),d0
    ble.w   .TmaSortNoSw
    move.w  2(a3),(a3)
    move.w  d0,2(a3)
.TmaSortNoSw:
    addq.l  #2,a3
    dbf     d7,.TmaSortInner
    dbf     d6,.TmaSortOuter
.TmaPick:
    move.w  RAM_MIDI_STEP,d0
    cmp.w   d5,d0
    blt.w   .TmaIdxOK
    move.w  d5,d0
    subq.w  #1,d0
    bpl.w   .TmaIdxOK
    clr.w   d0
.TmaIdxOK:
    move.w  d0,-(sp)
    jsr     AdvanceArpIndex
    move.w  RAM_ARP_IDX,RAM_MIDI_STEP
    move.w  (sp)+,d0
    add.w   d0,d0
    lea     RAM_NOTE_BUF+20,a3
    move.w  (a3,d0.w),d1
    move.w  d1,d0                                   ;same ; Copy active MIDI arp note for HUD highlight ; [MIDI-v292]
    move.w  RAM_KEY_ROOT,d2     ; Load active tonic root (0..11) for MIDI HUD ; [MIDI-v326]
    andi.w  #$000F,d2           ; Mask root key to 0..15 ; [MIDI-v326]
    sub.w   d2,d0               ; Subtract RAM_KEY_ROOT so root = Cell 0 ; [MIDI-v326]
    addi.w  #17,d0              ; +12 (keep >=0) +5 (Torus 12-o-clock offset) ; [MIDI-v326]
.TmaMod12:                                         ;same ; Modulo-12 wrap loop for MIDI arp lead cell ; [MIDI-v292]
    cmpi.w  #12,d0                                  ;same ; Is index >= 12? ; [MIDI-v292]
    blt.w   .TmaLeadPC                              ;same ; 0..11 -> valid root-relative lead cell ; [MIDI-v292]
    subi.w  #12,d0                                  ;same ; Subtract 12 to wrap into 0..11 ; [MIDI-v292]
    bra.w   .TmaMod12                               ;same ; Continue modulo-12 wrap ; [MIDI-v292]
.TmaLeadPC:
    move.w  d0,RAM_LEAD_PC
    move.w  RAM_ARTIC_MODE,d2
    cmpi.w  #5,d2
    beq.w   .TmaPArp
    cmpi.w  #6,d2
    beq.w   .TmaDual
    cmpi.w  #9,d2
    beq.w   .TmaDual
    cmpi.w  #11,d2
    beq.w   .TmaHarm
    cmpi.w  #12,d2
    beq.w   .TmaHarm
    jsr     MidiNoteToPitch16
    move.w  d4,RAM_SLIDE_CUR
    cmpi.w  #2,RAM_MODE
    bne.w   .TmaSingleFM
    move.w  d4,RAM_SLIDE_CUR+4
    jsr     TriggerPCMWave
    bra.w   .TmaRedraw
.TmaSingleFM:
    move.w  d4,-(sp)
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  (sp)+,d4
    moveq   #0,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
    bra.w   .TmaRedraw
.TmaPArp:
    jsr     MidiNoteToPitch16
    move.w  d4,-(sp)
    move.b  #$28,d0
    move.b  #$04,d1
    jsr     YMWrite0
    move.w  RAM_PNO_INST,d0
    tst.w   RAM_MODE
    beq.w   .TmaPaLd
    move.w  RAM_GTR_INST,d0
.TmaPaLd:
    moveq   #0,d1
    jsr     LoadFMPatch1
    move.w  (sp)+,d4
    moveq   #3,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F4,d1
    jsr     YMWrite0
    bra.w   .TmaRedraw
.TmaDual:
    jsr     TriggerMidiDualVoice
    bra.w   .TmaRedraw
.TmaHarm:
    jsr     TriggerMidiHarmVoice
.TmaRedraw:
    jsr     UpdateLivePSGLayer
    jsr     TriggerDelayPedal
    jsr     DrawScreen
.TmaDone:
    rts
MidiNoteToPitch16:                  ; ADDED FOR MIDI (v295): locks MIDI 60 to RAM_LIVE_OCT
    move.w  d1,d4
    subi.w  #60,d4
    move.w  RAM_LIVE_OCT,d0
    mulu.w  #12,d0
    add.w   d0,d4
    cmpi.w  #12,d4
    bge.w   .MntpOK
    moveq   #12,d4
.MntpOK:
    lsl.w   #4,d4
    rts
MidiSusFramesTbl:                   ; [MIDI-v316]: 60Hz release durations for Modes 2..6
    dc.w 30,90,180,360,720          ; 0.5s (30f), 1.5s (90f), 3.0s (180f), 6.0s (360f), 12.0s (720f)
MidiPanZoneTbl:                     ; [MIDI-v305]: 0..25=PP, 26..51=OBXA, 52..76=NORM, 77..102=P5V, 103..127=P88
    dc.b 2,1,0,3,4,0
MidiWhiteToDegTbl:                  ; ADDED FOR MIDI (v292): C..B -> 0..6 (-1=black)
    dc.b 0,-1,1,-1,2,3,-1,4,-1,5,-1,6
ApplyMidiKeyMap:                    ; ADDED FOR MIDI (v292): maps d1 by RAM_MIDI_KEYS (0..3)
    move.w  RAM_MIDI_KEYS,d2
    beq.w   .AmkmRet
    move.w  RAM_SCALE_IDX,d3
    lsl.w   #6,d3
    lea     ScaleTable,a2
    move.w  (a2,d3.w),d4
    beq.w   .AmkmRet
    move.w  RAM_KEY_ROOT,d3
    lea     RootShifts,a2
    clr.w   d5
    move.b  (a2,d3.w),d5
    cmpi.w  #1,d2
    beq.w   .AmkmSnap
    lea     RAM_NOTE_BUF,a3
    clr.w   d6
    moveq   #0,d3
.AmkmExt:
    btst    d3,d4
    beq.w   .AmkmExtNx
    move.b  d3,(a3,d6.w)
    addq.w  #1,d6
.AmkmExtNx:
    addq.w  #1,d3
    cmpi.w  #12,d3
    blt.w   .AmkmExt
    cmpi.w  #2,d2
    beq.w   .AmkmWhite
    move.w  d1,d2                   ; Mode 3: CHROM-DEGREE (all 12 keys -> scale degrees)
    subi.w  #60,d2
    bra.w   .AmkmDegToNote
.AmkmWhite:                         ; Mode 2: WHITE-DEGREE (white keys -> scale degrees)
    move.w  d1,d0
    clr.w   d3
.AmkmWOct:
    cmpi.w  #12,d0
    blt.w   .AmkmWPC
    subi.w  #12,d0
    addq.w  #1,d3
    bra.w   .AmkmWOct
.AmkmWPC:
    lea     MidiWhiteToDegTbl,a2
    move.b  (a2,d0.w),d0
    ext.w   d0
    bpl.w   .AmkmWGot
    move.w  #$FFFF,d1
    rts
.AmkmWGot:
    subq.w  #5,d3
    muls.w  #7,d3
    add.w   d0,d3
    move.w  d3,d2
.AmkmDegToNote:
    clr.w   d3
.AmkmNegD:
    tst.w   d2
    bpl.w   .AmkmPosD
    add.w   d6,d2
    subi.w  #12,d3
    bra.w   .AmkmNegD
.AmkmPosD:
    cmp.w   d6,d2
    blt.w   .AmkmGotD
    sub.w   d6,d2
    addi.w  #12,d3
    bra.w   .AmkmPosD
.AmkmGotD:
    clr.w   d1
    move.b  (a3,d2.w),d1
    add.w   d3,d1
    add.w   d5,d1
    addi.w  #60,d1
    bra.w   .AmkmClamp
.AmkmSnap:                          ; Mode 1: SCALE SNAP (nearest scale pitch)
    move.w  d1,d0
    sub.w   d5,d0
    addi.w  #24,d0
.AmkmSMod:
    cmpi.w  #12,d0
    blt.w   .AmkmSPos
    subi.w  #12,d0
    bra.w   .AmkmSMod
.AmkmSPos:
    btst    d0,d4
    bne.w   .AmkmRet
    moveq   #1,d3
.AmkmSLp:
    move.w  d0,d2
    sub.w   d3,d2
    bpl.w   .AmkmDnOK
    addi.w  #12,d2
.AmkmDnOK:
    btst    d2,d4
    beq.w   .AmkmTryUp
    sub.w   d3,d1
    bra.w   .AmkmClamp
.AmkmTryUp:
    move.w  d0,d2
    add.w   d3,d2
    cmpi.w  #12,d2
    blt.w   .AmkmUpOK
    subi.w  #12,d2
.AmkmUpOK:
    btst    d2,d4
    beq.w   .AmkmSNx
    add.w   d3,d1
    bra.w   .AmkmClamp
.AmkmSNx:
    addq.w  #1,d3
    cmpi.w  #7,d3
    blt.w   .AmkmSLp
.AmkmClamp:
    cmpi.w  #12,d1
    bge.w   .AmkmHi
    moveq   #12,d1
.AmkmHi:
    cmpi.w  #107,d1
    ble.w   .AmkmRet
    moveq   #107,d1
.AmkmRet:
    rts
ResetGMChannelInsts:            ; Init 16-ch GM patch/vol/pan tables ; [GM-v324]
    lea     RAM_GM_CH_INST,a0   ; Point a0 to $FF01B2..$FF01D1 ; [GM-v324]
    lea     RAM_GM_CH_VOL,a1    ; Point a1 to $FF01D4..$FF01F3 ; [GM-v324]
    lea     RAM_GM_CH_PAN,a2    ; Point a2 to $FF01F4..$FF0213 ; [GM-v324]
    move.w  RAM_INST_IDX,d0     ; Seed all 16 channels with active patch ; [GM-v324]
    moveq   #127,d2             ; Default CC 7 volume = 127 (full) ; [GM-v324]
    move.w  #$00C0,d3           ; Default CC 10 pan = $C0 (Center L+R) ; [GM-v324]
    moveq   #15,d1              ; 16 channels (dbf 15..0) ; [GM-v324]
.RgciLp:                        ; Channel tables init loop ; [GM-v324]
    move.w  d0,(a0)+            ; Write default patch index ; [GM-v324]
    move.w  d2,(a1)+            ; Write default CC 7 volume (127) ; [GM-v324]
    move.w  d3,(a2)+            ; Write default CC 10 pan ($C0) ; [GM-v324]
    dbf     d1,.RgciLp          ; Next MIDI channel ; [GM-v324]
    rts                         ; Return from ResetGMChannelInsts ; [GM-v324]
ResolveMidiSlotInst:            ; Resolve patch index into d0 ; [GM-v322]
    move.w  RAM_INST_IDX,d0     ; Default: global panel instrument ; [GM-v322]
    cmpi.w  #2,RAM_MIDI_MODE    ; Is MIDI MODE == GM MULTI (2)? ; [GM-v322]
    bne.w   .RmsiRet            ; No -> keep global RAM_INST_IDX ; [GM-v322]
    cmpi.w  #2,RAM_GM_PATCH_SRC ; Is GM PATCH SRC == PANEL LOCK (2)? ; [GM-v322]
    beq.w   .RmsiRet            ; Yes -> lock all channels to panel ; [GM-v322]
    move.w  RAM_MIDI_STATUS,d1  ; Read running MIDI status byte ; [GM-v322]
    andi.w  #$000F,d1           ; Extract MIDI channel (0..15) ; [GM-v322]
    add.w   d1,d1               ; Word byte offset ; [GM-v322]
    lea     RAM_GM_CH_INST,a0   ; Point a0 to 16-ch GM patch table ; [GM-v322]
    move.w  (a0,d1.w),d0        ; Load channel-specific patch index ; [GM-v322]
    move.w  RAM_GM_BANK_SEL,d1
    cmpi.w  #GM_TFI_BANKS+1,d1
    blt.w   .RmsiRet
    cmpi.w  #GM_TFI_BANKS+2,d1
    beq.w   .RmsiRet
    cmpi.w  #GM_TFI_BANKS+4,d1
    beq.w   .RmsiChaos
    andi.w  #$007F,d0
    cmpi.w  #GM_TFI_BANKS+3,d1
    beq.w   .RmsiBar
    bsr     RollRandomGmBank
    bra.w   MapGmProgToBank
.RmsiBar: move.w RAM_DRIFT_TICK,d1
    addq.w  #1,RAM_DRIFT_TICK
    lsr.w   #7,d1
    mulu.w  #25173,d1
    andi.l  #$00000FFF,d1
    divu.w  #GM_TFI_BANKS+1,d1
    swap    d1
    bra.w   MapGmProgToBank
.RmsiChaos: bsr RollRandomGmBank
    move.w  RAM_RND_SEED,d1
    andi.l  #$00007FFF,d1
    divu.w  #EXT_INST_MAX+1,d1
    swap    d1
    move.w  d1,d0
    cmpi.w  #40,d0
    blt.w   .RmsiRet
    cmpi.w  #128,d0
    bge.w   .RmsiC512
    addi.w  #88,d0
    rts
.RmsiC512: cmpi.w #256,d0
    blt.w   .RmsiRet
    cmpi.w  #512,d0
    bge.w   .RmsiRet
    andi.w  #$00FF,d0
.RmsiRet:                       ; Return resolved patch in d0 ; [GM-v322]
RollRandomGmBank: move.w RAM_RND_SEED,d1
    mulu.w  #25173,d1
    addi.w  #13849,d1
    move.w  d1,RAM_RND_SEED
    lsr.w   #4,d1
    andi.l  #$00000FFF,d1
    divu.w  #GM_TFI_BANKS+1,d1
    swap    d1
    rts
MapGmProgToBank: tst.w d1
    beq.w   .MgW
    subq.w  #1,d1
    lsl.w   #7,d1
    addi.w  #512,d1
    add.w   d1,d0
    rts
.MgW: addi.w #128,d0
    rts
    rts                         ; Return to .MPolySoundSlot ; [GM-v322]
ApplyMidiVelocityTL:            ; Scale carrier TL by vel & CC7/CC10 ; [GM-v324]
    cmpi.w  #2,RAM_MIDI_MODE    ; Only active in GM MULTI (2) ; [GM-v324]
    bne.w   .AmvRet             ; Skip in SYNTH (14) / 5-VOICE POLY ; [GM-v324]
    jsr     ApplyGmChannelPan   ; Apply per-channel CC 10 pan if enabled ; [GM-v324]
    tst.w   RAM_GM_CC_MIX       ; Is GM CC7/CC10 == ON (0)? ; [GM-v324]
    bne.w   .AmvVelChk          ; OFF -> use raw Note-On velocity d6 ; [GM-v324]
    move.w  RAM_MIDI_STATUS,d1  ; Extract MIDI channel (0..15) ; [GM-v324]
    andi.w  #$000F,d1           ; Mask channel nibble ; [GM-v324]
    add.w   d1,d1               ; Word offset into RAM_GM_CH_VOL ; [GM-v324]
    lea     RAM_GM_CH_VOL,a0    ; Point a0 to 16-ch CC 7 volume table ; [GM-v324]
    move.w  (a0,d1.w),d1        ; Read channel CC 7 volume (0..127) ; [GM-v324]
    tst.w   RAM_GM_VELOCITY     ; Is MIDI VELOCITY == ON (0)? ; [GM-v324]
    beq.w   .AmvScaleBoth       ; Yes -> combine velocity * CC7 / 127 ; [GM-v324]
    move.w  d1,d6               ; Velocity FIXED -> use CC 7 volume alone ; [GM-v324]
    bra.w   .AmvCalcAtten       ; Compute TL attenuation from d6 ; [GM-v324]
.AmvScaleBoth:                  ; Combine Note-On velocity & CC 7 ; [GM-v324]
    mulu.w  d1,d6               ; d6 = velocity (0..127) * CC7 (0..127) ; [GM-v324]
    lsr.w   #7,d6               ; Divide by 128 -> effective level 0..126 ; [GM-v324]
    bra.w   .AmvCalcAtten       ; Compute TL attenuation from d6 ; [GM-v324]
.AmvVelChk:                     ; CC7/CC10 OFF -> check MIDI VELOCITY ; [GM-v324]
    tst.w   RAM_GM_VELOCITY     ; 0=ON (DYNAMIC), 1=OFF (FIXED) ; [GM-v324]
    bne.w   .AmvRet             ; Both OFF -> keep full fixed volume ; [GM-v324]
.AmvCalcAtten:                  ; Convert effective level d6 -> TL offset ; [GM-v324]
    moveq   #127,d1             ; Max MIDI velocity 127 ; [GM-v322]
    sub.w   d6,d1               ; Invert velocity: 127->0, 1->126 ; [GM-v322]
    bpl.w   .AmvPos             ; Clamp >= 0 ; [GM-v322]
    clr.w   d1                  ; Zero attenuation at vel >= 127 ; [GM-v322]
.AmvPos:                        ; Valid positive attenuation delta ; [GM-v322]
    lsr.w   #2,d1               ; Map 0..126 -> 0..31 TL steps ; [GM-v322]
    beq.w   .AmvRet             ; Full velocity (>=124) -> no write ; [GM-v322]
    move.w  d1,d4               ; Save TL attenuation offset in d4 ; [GM-v322]
    ifne    HAS_FM32_BANK       ; WHY: >32,256 GM/TFI patches live in Slot 6      ; [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: resolve via Slot 6 & copy a0 -> a1         ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    movea.l a0,a1               ; ApplyMidiVelocityTL expects patch ptr in a1     ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    mulu.w  #26,d0              ; 26 bytes per FMPatchBank record ; [GM-v322]
    lea     FMPatchBank,a1      ; Point a1 to FM instrument bank ; [GM-v322]
    adda.l  d0,a1               ; Advance a1 to resolved patch ; [GM-v322]
    endc                        ; End FM32 Slot 6 ApplyMidiVelocityTL resolve   ; [FM32-FIX-v405]
    move.b  24(a1),d0           ; Read Algorithm (0..7) from byte 24 ; [GM-v322]
    andi.w  #$0007,d0           ; Mask low 3 bits (Algorithm 0..7) ; [GM-v322]
    lea     AlgoCarrierMaskTbl,a0 ; Lookup carrier operator bitmask ; [GM-v322]
    move.b  (a0,d0.w),d6        ; d6 = carrier bitmask ($01..$08) ; [GM-v322]
    moveq   #0,d3               ; Operator loop index 0..3 ; [GM-v322]
.AmvOpLp:                       ; Iterate across 4 FM operators ; [GM-v322]
    btst    d3,d6               ; Is operator d3 a carrier? ; [GM-v322]
    beq.w   .AmvOpNx            ; Modulator -> skip to preserve timbre ; [GM-v322]
    clr.w   d1                  ; Clear high byte of d1 ; [GM-v322]
    move.b  4(a1,d3.w),d1       ; Read base carrier TL (0..127) ; [GM-v322]
    andi.w  #$007F,d1           ; Mask 7-bit TL value ; [GM-v322]
    add.w   d4,d1               ; Add velocity attenuation offset ; [GM-v322]
    cmpi.w  #127,d1             ; Clamp max attenuation at 127 ; [GM-v322]
    ble.w   .AmvTlOK            ; Within 0..127 ; [GM-v322]
    moveq   #127,d1             ; Clamp to 127 (silence) ; [GM-v322]
.AmvTlOK:                       ; Valid attenuated carrier TL ; [GM-v322]
    move.w  d3,d0               ; Copy operator index (0..3) ; [GM-v322]
    lsl.b   #2,d0               ; Operator offset ($00,$04,$08,$0C) ; [GM-v322]
    addi.b  #$40,d0             ; Base TL register $40 ; [GM-v322]
    cmpi.w  #3,d5               ; Bank 0 (0..2) or Bank 1 (3..4)? ; [GM-v322]
    bge.w   .AmvBank1           ; Slots 3..4 -> Bank 1 ; [GM-v322]
    add.b   d5,d0               ; Bank 0 channel 0..2 ; [GM-v322]
    movem.w d3-d6,-(sp)         ; Save loop regs across YMWrite0 ; [GM-v322]
    jsr     YMWrite0            ; Write attenuated TL to Bank 0 ; [GM-v322]
    movem.w (sp)+,d3-d6         ; Restore loop regs ; [GM-v322]
    bra.w   .AmvOpNx            ; Next operator ; [GM-v322]
.AmvBank1:                      ; Bank 1 carrier TL writer ; [GM-v322]
    add.b   d5,d0               ; Add slot index ; [GM-v322]
    subq.b  #3,d0               ; Map slot 3..4 -> Bank 1 ch 0..1 ; [GM-v322]
    movem.w d3-d6,-(sp)         ; Save loop regs across YMWrite1 ; [GM-v322]
    jsr     YMWrite1            ; Write attenuated TL to Bank 1 ; [GM-v322]
    movem.w (sp)+,d3-d6         ; Restore loop regs ; [GM-v322]
.AmvOpNx:                       ; Advance operator index ; [GM-v322]
    addq.w  #1,d3               ; Increment operator (0..3) ; [GM-v322]
    cmpi.w  #4,d3               ; Checked all 4 operators? ; [GM-v322]
    blt.w   .AmvOpLp            ; Loop until d3 == 4 ; [GM-v322]
.AmvRet:                        ; Exit velocity TL scaler ; [GM-v322]
    rts                         ; Return to .MPolySoundSlot ; [GM-v322]
ApplyGmChannelPan:              ; Write YM2612 $B4+ch from RAM_GM_CH_PAN ; [GM-v324]
    tst.w   RAM_GM_CC_MIX       ; Is GM CC7/CC10 == ON (0)? ; [GM-v324]
    bne.w   .AgcpRet            ; OFF -> leave Page 1 STEREO PAN intact ; [GM-v324]
    movem.w d0/d1/d3,-(sp)      ; Save d0 (patch), d1, d3 across YM write ; [GM-v324]
    ifne    HAS_FM32_BANK       ; WHY: >32,256 patches live in Slot 6 (not 16b d3); [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: zero-extend patch index for Slot 6 lookup  ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    move.b  25(a0),d1           ; Read patch byte 25 ($B4 LFO/AMS/FMS) via Slot 6 ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    move.w  d0,d3               ; Copy patch index into d3 ; [GM-v324]
    mulu.w  #26,d3              ; 26 bytes per FMPatchBank record ; [GM-v324]
    lea     FMPatchBank,a1      ; Point a1 to patch bank ; [GM-v324]
    move.b  25(a1,d3.w),d1      ; Read patch byte 25 ($B4 LFO/AMS/FMS) ; [GM-v324]
    endc                        ; End FM32 Slot 6 ApplyGmChannelPan resolve     ; [FM32-FIX-v405]
    andi.b  #$3F,d1             ; Keep AMS/FMS bits 0..5, clear L/R bits ; [GM-v324]
    move.w  RAM_MIDI_STATUS,d3  ; Extract MIDI channel (0..15) ; [GM-v324]
    andi.w  #$000F,d3           ; Mask low nibble ; [GM-v324]
    add.w   d3,d3               ; Word offset into RAM_GM_CH_PAN ; [GM-v324]
    lea     RAM_GM_CH_PAN,a0    ; Point a0 to 16-ch pan table ; [GM-v324]
    move.w  (a0,d3.w),d3        ; Read channel L/R pan bits ($80/$C0/$40) ; [GM-v324]
    or.b    d3,d1               ; Merge L/R pan bits with patch AMS/FMS ; [GM-v324]
    cmpi.w  #3,d5               ; Bank 0 (slots 0..2) or Bank 1 (3..4)? ; [GM-v324]
    bge.w   .AgcpBank1          ; Slots 3..4 -> Bank 1 ; [GM-v324]
    move.b  #$B4,d0             ; Base $B4 pan/LFO register ; [GM-v324]
    add.b   d5,d0               ; Bank 0 channel 0..2 ; [GM-v324]
    jsr     YMWrite0            ; Write pan/LFO to Bank 0 ; [GM-v324]
    bra.w   .AgcpDone           ; Restore regs & return ; [GM-v324]
.AgcpBank1:                     ; Bank 1 pan/LFO writer ; [GM-v324]
    move.b  #$B4,d0             ; Base $B4 pan/LFO register ; [GM-v324]
    add.b   d5,d0               ; Add slot index ; [GM-v324]
    subq.b  #3,d0               ; Map slot 3..4 -> Bank 1 ch 0..1 ; [GM-v324]
    jsr     YMWrite1            ; Write pan/LFO to Bank 1 ; [GM-v324]
.AgcpDone:                      ; Restore preserved registers ; [GM-v324]
    movem.w (sp)+,d0/d1/d3      ; Pop d0, d1, d3 ; [GM-v324]
.AgcpRet:                       ; Exit ApplyGmChannelPan ; [GM-v324]
    rts                         ; Return to ApplyMidiVelocityTL ; [GM-v324]
TriggerGmCh10Drum:              ; GM Ch10 note d1 -> 808/PSG drum ; [GM-v322]
    moveq   #1,d4               ; Default: 808 Kick (<=36) ; [GM-v322]
    cmpi.w  #37,d1              ; Note < 37 -> Kick ; [GM-v322]
    blt.w   .TgcdFire           ; Fire Kick ; [GM-v322]
    moveq   #2,d4               ; Snare / Rim / Clap (37..41) ; [GM-v322]
    cmpi.w  #42,d1              ; Note < 42 -> Snare ; [GM-v322]
    blt.w   .TgcdFire           ; Fire Snare ; [GM-v322]
    moveq   #3,d4               ; Closed/Pedal/Open Hat (42..46) ; [GM-v322]
    cmpi.w  #47,d1              ; Note < 47 -> PSG Hi-Hat ; [GM-v322]
    blt.w   .TgcdFire           ; Fire PSG Hi-Hat ; [GM-v322]
    moveq   #2,d4               ; Toms (47..50) -> Snare/Tom punch ; [GM-v322]
    cmpi.w  #51,d1              ; Note < 51 -> Tom/Snare ; [GM-v322]
    blt.w   .TgcdFire           ; Fire Tom/Snare ; [GM-v322]
    moveq   #3,d4               ; Crash/Ride/Perc (51+) -> PSG Hat ; [GM-v322]
.TgcdFire:                      ; Enable YM2612 DAC & trigger drum ; [GM-v322]
    move.b  #$2B,d0             ; YM2612 Ch6 DAC enable register ; [GM-v322]
    move.b  #$80,d1             ; Enable DAC output ($80) ; [GM-v322]
    jsr     YMWrite0            ; Write $2B = $80 ; [GM-v322]
    jmp     StartDACDrum                                ;same ; Fire non-blocking Z80/PSG drum ; [GM-v322]
PmbAllOffLink:                 ; Silence local voices + mirror CC 123 to Slave ; [LINK-v328]
    move.w  RAM_LINK_ROLE,d0    ; Load LINK ROLE (0..3) ; [LINK-v328]
    beq.w   MidiAllNotesOff     ; OFF -> silence local voices only ; [LINK-v328]
    cmpi.w  #3,d0               ; SLAVE -> silence local voices only ; [LINK-v328]
    beq.w   MidiAllNotesOff     ; SLAVE -> skip CC 123 forward ; [LINK-v328]
    move.w  #$00B0,d0           ; Status $B0 (Control Change Ch 1) ; [LINK-v327]
    moveq   #123,d1             ; CC 123 = All Notes Off ; [LINK-v327]
    clr.w   d2                  ; Data2 = 0 ; [LINK-v327]
    bsr.w   SendDualLink3B      ; Transmit CC 123 packet to Slave ; [LINK-v327]
    jsr     ClearSlaveNoteTbl   ; Clear Master's 6-slot Slave tracking table ; [LINK-v327]
    jmp     MidiAllNotesOff     ; Silence all 5 local Master voices ; [LINK-v327]
InitDualLinkFIFOs:              ; Initialize Link TX/RX signatures & indices ; [LINK-v327]
    move.w  #$4C4E,RAM_LNK_TX_SIG; Write TX magic 'LN' ($4C4E) for IPC bridge ; [LINK-v327]
    clr.w   RAM_LNK_TX_HEAD     ; Reset TX ring write pointer = 0 ; [LINK-v327]
    clr.w   RAM_LNK_TX_TAIL     ; Reset TX ring read pointer = 0 ; [LINK-v327]
    move.w  #$4B31,RAM_LNK_RX_SIG; Write RX magic 'K1' ($4B31) for IPC bridge ; [LINK-v327]
    clr.w   RAM_LNK_RX_HEAD     ; Reset RX ring write pointer = 0 ; [LINK-v327]
    clr.w   RAM_LNK_RX_TAIL     ; Reset RX ring read pointer = 0 ; [LINK-v327]
    bsr.w   ClearSlaveNoteTbl   ; Mark all 6 Slave voice slots free ($FFFF) ; [LINK-v327]
    rts                         ; Return from InitDualLinkFIFOs ; [LINK-v327]
ClearSlaveNoteTbl:              ; Set RAM_LNK_SLV_NOTE[0..5] = $FFFF (free) ; [LINK-v327]
    lea     RAM_LNK_SLV_NOTE,a0 ; Point a0 to 6-word Slave note table ; [LINK-v327]
    moveq   #5,d0               ; 6 Slave voice slots (dbf 5..0) ; [LINK-v327]
.CsntLp:                        ; Slave note clear loop ; [LINK-v327]
    move.w  #$FFFF,(a0)+        ; Mark slot free ($FFFF) ; [LINK-v327]
    dbf     d0,.CsntLp          ; Next Slave slot ; [LINK-v327]
    rts                         ; Return from ClearSlaveNoteTbl ; [LINK-v327]
SendDualLinkByte:               ; Push 1 byte d0 to TX FIFO, Port 2 DE-9 & opt $400000 ; [EXP-v340]
    cmpi.w  #1,RAM_EXP_LINK_ON  ; Is EXP PORT LINK == 1 (LATCH $400000)?              ; [EXP-v340]
    bne.w   .SdlbNoExp          ; 0=OFF or 2=BUS HOLD -> skip $400000 latch write     ; [EXP-v340]
    move.b  d0,EXP_LINK_PORT    ; Latch outgoing byte onto $400000 (!CE_0 strobe)     ; [EXP-v340]
.SdlbNoExp:                     ; Continue to Port 2 DE-9 serial & BlastEm TX FIFO    ; [EXP-v340]
    bsr.w   SendPort2SerialByte                         ;same ; Bit-bang Port 2 serial TX ; [LINK-v328]
    move.w  RAM_LNK_TX_HEAD,d1  ; Load 64-byte TX ring write index (0..63) ; [LINK-v331]
    andi.w  #$003F,d1           ; Wrap modulo 64 ; [LINK-v331]
    lea     RAM_LNK_TX_FIFO,a0  ; Point a0 to 64-byte TX ring buffer ; [LINK-v331]
    move.b  d0,(a0,d1.w)                                ;same ; Store byte in TX FIFO ; [LINK-v327]
    addq.w  #1,d1                                       ;same ; Advance TX write pointer ; [LINK-v327]
    andi.w  #$003F,d1           ; Wrap modulo 64 ; [LINK-v331]
    move.w  d1,RAM_LNK_TX_HEAD                          ;same ; Commit TX write pointer ; [LINK-v327]
    rts                         ; Return from SendDualLinkByte ; [LINK-v327]
SendDualLink3B:                 ; Transmit 3-byte packet (d0, d1, d2) to Slave ; [LINK-v327]
    movem.w d0-d2,-(sp)         ; Preserve packet bytes across calls ; [LINK-v327]
    bsr.w   SendDualLinkByte    ; Byte 0: MIDI status ($80/$90/$B0) ; [LINK-v327]
    move.w  2(sp),d0            ; Reload Byte 1 (Data1: note or CC#) ; [LINK-v327]
    bsr.w   SendDualLinkByte    ; Byte 1: Data1 ; [LINK-v327]
    move.w  4(sp),d0            ; Reload Byte 2 (Data2: vel or CC val) ; [LINK-v327]
    bsr.w   SendDualLinkByte    ; Byte 2: Data2 ; [LINK-v327]
    movem.w (sp)+,d0-d2         ; Restore d0..d2 ; [LINK-v327]
    rts                         ; Return from SendDualLink3B ; [LINK-v327]
ForwardProgChgToSlave:          ; Mirror $C0 Program Change if MASTER or UNISON ; [LINK-v328]
    move.w  RAM_LINK_ROLE,d1    ; Load LINK ROLE (0..3) ; [LINK-v328]
    beq.w   .FpcRet             ; OFF -> return immediately ; [LINK-v328]
    cmpi.w  #3,d1               ; SLAVE -> return immediately ; [LINK-v328]
    beq.w   .FpcRet             ; SLAVE -> do not echo $C0 ; [LINK-v328]
    move.w  d0,-(sp)            ; Save GM program number (0..127) ; [LINK-v327]
    move.w  RAM_MIDI_STATUS,d0  ; Read status byte ($C0..$CF) ; [LINK-v327]
    bsr.w   SendDualLinkByte    ; Send $C0..$CF status byte ; [LINK-v327]
    move.w  (sp)+,d0            ; Restore GM program number (0..127) ; [LINK-v327]
    bsr.w   SendDualLinkByte    ; Send GM program byte ; [LINK-v327]
.FpcRet:                        ; Return from ForwardProgChgToSlave ; [LINK-v327]
    rts                         ; Return ; [LINK-v327]
ForwardNoteOnToSlave:           ; Offload 6th+ simultaneous note d1 to Slave ; [LINK-v327]
    move.w  d0,-(sp)            ; Save Note-On velocity (1..127) on stack ; [LINK-v327]
    lea     RAM_LNK_SLV_NOTE,a2 ; Point a2 to 6-word Slave note table ; [LINK-v327]
    moveq   #0,d5               ; Search slots 0..5 for free ($FFFF) entry ; [LINK-v327]
.FnosFree:                      ; Free Slave slot scan loop ; [LINK-v327]
    tst.w   (a2)+               ; Is Slave slot d5 free (< 0 / $FFFF)? ; [LINK-v327]
    bmi.w   .FnosGot            ; Found free Slave slot d5 ; [LINK-v327]
    addq.w  #1,d5               ; Next Slave slot (0..5) ; [LINK-v327]
    cmpi.w  #6,d5               ; Checked all 6 Slave slots? ; [LINK-v327]
    blt.w   .FnosFree           ; Loop until d5 == 6 ; [LINK-v327]
    clr.w   d5                  ; All 11 voices busy -> wrap to slot 0 & release old ; [LINK-v332]
    move.w  d1,-(sp)            ; Save new overflow note d1 ; [LINK-v332]
    move.w  RAM_LNK_SLV_NOTE,d1 ; Load stale note in Slave slot 0 ; [LINK-v332]
    bmi.w   .FnosPopNew         ; Already free -> skip release ; [LINK-v332]
    bsr.w   ReleaseSlaveNote    ; Send $80 Note-Off for overwritten Slave note ; [LINK-v332]
.FnosPopNew:                    ; Restore new overflow note d1 ; [LINK-v332]
    move.w  (sp)+,d1            ; Pop new overflow note d1 ; [LINK-v332]
.FnosGot:                                               ;same ; Store & send $90 ; [LINK-v327]
    lea     RAM_LNK_SLV_NOTE,a2 ; Base of Slave note table ; [LINK-v327]
    move.w  d5,d2               ; Copy Slave slot index (0..5) ; [LINK-v327]
    add.w   d2,d2               ; Word byte offset ; [LINK-v327]
    move.w  d1,(a2,d2.w)        ; Record note d1 as active on Slave ; [LINK-v327]
    move.w  RAM_MIDI_STATUS,d0  ; Status byte ($90..$9F) ; [LINK-v327]
    move.w  (sp)+,d2            ; Pop Note-On velocity (1..127) into d2 ; [LINK-v327]
    bsr.w   SendDualLink3B      ; Transmit Note-On packet to Slave ; [LINK-v327]
    jmp     RebuildMidiTorus    ; Update Master Torus/Strip HUD with note ; [LINK-v327]
ReleaseSlaveNote:               ; If Slave holds note d1, free & send $80 ; [LINK-v327]
    lea     RAM_LNK_SLV_NOTE,a2 ; Point a2 to 6-word Slave note table ; [LINK-v327]
    moveq   #5,d5               ; Scan 6 Slave slots (dbf 5..0) ; [LINK-v327]
.RsnLp:                         ; Slave Note-Off scan loop ; [LINK-v327]
    cmp.w   (a2),d1             ; Does this Slave slot hold note d1? ; [LINK-v327]
    bne.w   .RsnNx              ; No -> check next slot ; [LINK-v327]
    move.w  #$FFFF,(a2)         ; Free this Slave slot ($FFFF) ; [LINK-v327]
    move.w  RAM_MIDI_STATUS,d0  ; Read status ($80..$8F or $90..$9F) ; [LINK-v327]
    andi.w  #$000F,d0           ; Extract MIDI channel (0..15) ; [LINK-v327]
    ori.w   #$0080,d0           ; Force explicit $80..$8F Note-Off status ; [LINK-v327]
    clr.w   d2                  ; Velocity = 0 ; [LINK-v327]
    bsr.w   SendDualLink3B      ; Transmit Note-Off packet to Slave ; [LINK-v327]
.RsnNx:                         ; Advance Slave note pointer ; [LINK-v327]
    addq.l  #2,a2               ; Next word in RAM_LNK_SLV_NOTE ; [LINK-v327]
    dbf     d5,.RsnLp           ; Loop across all 6 Slave slots ; [LINK-v327]
    rts                         ; Return to .PmbNoteOff ; [LINK-v327]
PollDualLinkRX:                 ; Drain RX FIFO, Port 2 RX & opt $400000 when SLAVE ; [EXP-v340]
    cmpi.w  #3,RAM_LINK_ROLE                            ;same ; Is LINK ROLE == SLAVE (3)? ; [LINK-v328]
    bne.w   .PdlrRet                                    ;same ; Not SLAVE -> exit ; [LINK-v328]
    bsr.w   PollExpPortLinkRX   ; Poll $400000 latch or Option 2 Slave Bus Hold       ; [EXP-v340]
    bsr.w   PollPort2SerialRX                           ;same ; Sample Port 2 RX ; [LINK-v328]
    move.w  RAM_LNK_RX_TAIL,d2  ; Load 64-byte RX ring read index (0..63) ; [LINK-v331]
    andi.w  #$003F,d2           ; Wrap modulo 64 ; [LINK-v331]
.PdlrLp:                                                ;same ; RX byte drain loop ; [LINK-v327]
    move.w  RAM_LNK_RX_HEAD,d1  ; Load 64-byte RX ring write index (0..63) ; [LINK-v331]
    andi.w  #$003F,d1           ; Wrap modulo 64 ; [LINK-v331]
    cmp.w   d1,d2                                       ;same ; Is RX FIFO empty? ; [LINK-v327]
    beq.w   .PdlrDone                                   ;same ; Empty -> return ; [LINK-v327]
    lea     RAM_LNK_RX_FIFO,a0  ; Point a0 to 64-byte RX ring buffer ; [LINK-v331]
    clr.w   d0                                          ;same ; Clear high byte ; [LINK-v327]
    move.b  (a0,d2.w),d0                                ;same ; Read next RX byte ; [LINK-v327]
    addq.w  #1,d2                                       ;same ; Advance RX read index ; [LINK-v327]
    andi.w  #$003F,d2           ; Wrap modulo 64 ; [LINK-v331]
    move.w  d2,RAM_LNK_RX_TAIL  ; Save RX read index before ProcessMIDIByte ; [LINK-v327]
    jsr     ProcessMIDIByte     ; Dispatch received packet into Slave synth ; [LINK-v327]
    move.w  RAM_LNK_RX_TAIL,d2  ; Reload RX read index ; [LINK-v327]
    bra.w   .PdlrLp             ; Drain next byte ; [LINK-v327]
.PdlrDone:                      ; Commit final RX tail pointer ; [LINK-v327]
    move.w  d2,RAM_LNK_RX_TAIL  ; Save tail index ; [LINK-v327]
.PdlrRet:                                               ;same ; Exit PollDualLinkRX ; [LINK-v327]
    rts                                                 ;same ; Return to StepSoundEngines ; [LINK-v327]
ApplyMandolinXYZ:               ; 4-tier symbolic mandolin ([*]=1f, [+]=2f, [-]=3f) ; [EGG-v339]
    move.w  RAM_MANDOLIN_XYZ,d1 ; Load secret tier (0=[ ], 1=[*], 2=[+], 3=[-]); [EGG-v339]
    beq.w   .AmxRet             ; 0 = [ ] -> normal solid hold ; [EGG-v339]
    move.w  d4,d0               ; Copy 12-bit Joypad mask ; [EGG-v339]
    andi.w  #$01C0,d0           ; Isolate Pad 2 X, Y, Z (bits 6, 7, 8) ; [EGG-v339]
    beq.w   .AmxClr             ; None of Pad 2 X-Y-Z held -> reset phase ; [EGG-v339]
    move.w  d1,d2               ; Copy half-period d1 (1, 2, or 3 frames) ; [EGG-v339]
    add.w   d2,d2               ; Full cycle = 2 * half-period (2, 4, or 6f) ; [EGG-v339]
    cmp.w   RAM_MANDO_TMR,d2    ; Reached end of cycle? ; [EGG-v339]
    bgt.w   .AmxPhase           ; No -> check on/off phase ; [EGG-v339]
    clr.w   RAM_MANDO_TMR       ; Wrap cycle timer to 0 ; [EGG-v339]
.AmxPhase:                      ; Test first half (pressed) vs second half (off) ; [EGG-v339]
    move.w  RAM_MANDO_TMR,d0    ; Read current phase tick ; [EGG-v339]
    addq.w  #1,RAM_MANDO_TMR    ; Advance timer for next VBlank frame ; [EGG-v339]
    cmp.w   d1,d0               ; Is phase tick < half-period d1? ; [EGG-v339]
    blt.w   .AmxRet             ; First half -> keep Pad 2 X-Y-Z pressed ; [EGG-v339]
    andi.w  #$FE3F,d4           ; Second half -> release Pad 2 X-Y-Z for pluck! ; [EGG-v339]
    rts                         ; Return with pulsed d4 mask ; [EGG-v339]
.AmxClr:                        ; Reset mandolin timer when X-Y-Z released ; [EGG-v338]
    clr.w   RAM_MANDO_TMR       ; Zero timer so next press attacks immediately ; [EGG-v338]
.AmxRet:                        ; Exit ApplyMandolinXYZ ; [EGG-v338]
    rts                         ; Return to .DispatchArt ; [EGG-v338]
ForwardJoypadLink:              ; Mirror/overflow Joypad mask d4 across Link ; [TAP-v334]
    move.w  RAM_LINK_ROLE,d0    ; Load LINK ROLE (0=OFF, 1=MSTR, 2=UNIS, 3=SLAV) ; [TAP-v334]
    beq.w   .FjlRet             ; 0 = OFF -> zero overhead exit ; [TAP-v334]
    cmpi.w  #3,d0               ; 3 = SLAVE -> do not transmit ; [TAP-v334]
    beq.w   .FjlRet             ; SLAVE -> exit ; [TAP-v334]
    tst.w   RAM_LINK_SRC        ; Is LINK SOURCE == MIDI ONLY (0, default)? ; [TAP-v334]
    beq.w   .FjlRet             ; MIDI ONLY -> keep exact v333 Joypad behavior! ; [TAP-v334]
    move.w  RAM_JOY_LNK_OLD,d1  ; Load previous Joypad note mask ; [TAP-v334]
    cmp.w   d1,d4               ; Did Joypad button state change this frame? ; [TAP-v334]
    beq.w   .FjlRet             ; No change -> exit ; [TAP-v334]
    move.w  d4,RAM_JOY_LNK_OLD  ; Commit updated Joypad note mask ; [TAP-v334]
    movem.l d0-d7/a0-a4,-(sp)   ; Preserve all caller registers ; [TAP-v334]
    move.w  d4,d7               ; d7 = current 12-bit Joypad mask ; [TAP-v334]
    move.w  d1,d3               ; d3 = previous 12-bit Joypad mask ; [TAP-v334]
    moveq   #0,d6               ; Scan button bits 0..11 ; [TAP-v334]
.FjlLp:                         ; Per-button edge scan loop ; [TAP-v334]
    btst    d6,d7               ; Is button d6 currently held? ; [TAP-v334]
    beq.w   .FjlChkOff          ; Not held -> check if just released ; [TAP-v334]
    btst    d6,d3               ; Was button d6 already held last frame? ; [TAP-v334]
    bne.w   .FjlNx              ; Already held -> skip ; [TAP-v334]
    ; NOTE (v347): v334 checked `cmpi.w #3,d6` (button index >= 3) instead of held popcount,
    ; routing Pad 2 (bits 3..8) & P1 A/B/C (bits 9..11) to Slave while Pad 1 X/Y/Z stayed
    ; local. Keep that `d6 >= 3` check in mind if we ever add a Split-Pad / 2P-to-Slave mode!
    cmpi.w  #1,RAM_LINK_ROLE    ; Mode 1 (MASTER TX) -> overflow 4th+ held btn   ; [TAP-v347]
    bne.w   .FjlSendOn          ; Mode 2 (MASTER UNISON) -> mirror every button! ; [TAP-v347]
    clr.w   d1                  ; Count total held Joypad buttons in d7          ; [TAP-v347]
    moveq   #11,d2              ; Scan bits 11..0 of d7                          ; [TAP-v347]
.FjlCntLp:                      ; Popcount loop on held Joypad mask d7           ; [TAP-v347]
    btst    d2,d7               ; Is button bit d2 held?                         ; [TAP-v347]
    beq.w   .FjlCntNx           ; No -> next bit                                 ; [TAP-v347]
    addq.w  #1,d1               ; Increment held button count                    ; [TAP-v347]
.FjlCntNx:                      ; Next bit                                       ; [TAP-v347]
    dbf     d2,.FjlCntLp        ; Finish 12-bit popcount                         ; [TAP-v347]
    cmpi.w  #4,d1               ; Are 4 or more simultaneous buttons held?       ; [TAP-v347]
    blt.w   .FjlNx              ; 1..3 buttons play locally on Master Ch0..2!    ; [TAP-v347]
.FjlSendOn:                     ; Compute MIDI note & send $90 Note-On to Slave ; [TAP-v334]
    movem.w d3/d6-d7,-(sp)      ; Save scan state across CalcScaleDegreePitch ; [TAP-v334]
    jsr     CalcScaleDegreePitch; Returns d4 = pitch << 4 ; [TAP-v334]
    lsr.w   #4,d4               ; Integer semitone ; [TAP-v334]
    addi.w  #12,d4              ; Convert to MIDI note number (0..127) ; [TAP-v334]
    move.w  #$0090,d0           ; Status $90 (Note-On Ch 1) ; [TAP-v334]
    move.w  d4,d1               ; Data1 = MIDI note ; [TAP-v334]
    moveq   #110,d2             ; Data2 = crisp Joypad velocity 110 ; [TAP-v334]
    bsr.w   SendDualLink3B      ; Transmit Note-On packet to Slave ; [TAP-v334]
    movem.w (sp)+,d3/d6-d7      ; Restore scan state ; [TAP-v334]
    bra.w   .FjlNx              ; Next button ; [TAP-v334]
.FjlChkOff:                     ; Check if button d6 was just released ; [TAP-v334]
    btst    d6,d3               ; Was button d6 held last frame? ; [TAP-v334]
    beq.w   .FjlNx              ; No -> skip ; [TAP-v334]
    movem.w d3/d6-d7,-(sp)      ; Save scan state ; [TAP-v334]
    jsr     CalcScaleDegreePitch; Compute released MIDI note ; [TAP-v334]
    lsr.w   #4,d4               ; Integer semitone ; [TAP-v334]
    addi.w  #12,d4              ; Convert to MIDI note number ; [TAP-v334]
    move.w  #$0080,d0           ; Status $80 (Note-Off Ch 1) ; [TAP-v334]
    move.w  d4,d1               ; Data1 = MIDI note ; [TAP-v334]
    clr.w   d2                  ; Data2 = 0 ; [TAP-v334]
    bsr.w   SendDualLink3B      ; Transmit Note-Off packet to Slave ; [TAP-v334]
    movem.w (sp)+,d3/d6-d7      ; Restore scan state ; [TAP-v334]
.FjlNx:                         ; Advance button index ; [TAP-v334]
    addq.w  #1,d6               ; Next bit 0..11 ; [TAP-v334]
    cmpi.w  #12,d6              ; Checked all 12 Joypad note buttons? ; [TAP-v334]
    blt.w   .FjlLp              ; Continue scan ; [TAP-v334]
    tst.w   d7                  ; Are all Joypad buttons released now? ; [TAP-v334]
    bne.w   .FjlDone            ; Still holding buttons -> done ; [TAP-v334]
    bsr.w   AutoFlushSlaveIfIdle; All Joypad buttons up -> flush Slave cleanly ; [TAP-v334]
.FjlDone:                       ; Restore registers ; [TAP-v334]
    movem.l (sp)+,d0-d7/a0-a4   ; Pop saved registers ; [TAP-v334]
.FjlRet:                        ; Exit ForwardJoypadLink ; [TAP-v334]
    rts                         ; Return to .DispatchArt ; [TAP-v334]
AutoFlushSlaveIfIdle:           ; Send CC 123 to Slave when all Master keys lift ; [LINK-v332]
    move.w  RAM_LINK_ROLE,d0    ; Load LINK ROLE (0..3) ; [LINK-v332]
    beq.w   .AfsiRet            ; 0 = OFF -> exit ; [LINK-v332]
    cmpi.w  #3,d0               ; 3 = SLAVE -> exit ; [LINK-v332]
    beq.w   .AfsiRet            ; SLAVE -> exit ; [LINK-v332]
    movem.w d0-d2,-(sp)         ; Preserve registers ; [LINK-v332]
    move.w  #$00B0,d0           ; Status $B0 (Control Change Ch 1) ; [LINK-v332]
    moveq   #123,d1             ; CC 123 = All Notes Off ; [LINK-v332]
    clr.w   d2                  ; Value = 0 ; [LINK-v332]
    bsr.w   SendDualLink3B      ; Flush any lingering Slave voices ; [LINK-v332]
    bsr.w   ClearSlaveNoteTbl   ; Clear Master Slave tracking table ; [LINK-v332]
    movem.w (sp)+,d0-d2         ; Restore registers ; [LINK-v332]
.AfsiRet:                       ; Exit AutoFlushSlaveIfIdle ; [LINK-v332]
    rts                         ; Return to MOffPostFlush ; [LINK-v332]
Forward3ByteToSlave:            ; Mirror 3-byte MIDI msg (d1, d0) if MASTER/UNISON ; [LINK-v329]
    movem.l d0-d2,-(sp)         ; Preserve incoming MIDI data registers ; [LINK-v329]
    move.w  RAM_LINK_ROLE,d2    ; Load LINK ROLE (0=OFF, 1=MSTR, 2=UNIS, 3=SLAV) ; [LINK-v329]
    beq.w   .F3bRet             ; 0 = OFF -> do not transmit ; [LINK-v329]
    cmpi.w  #3,d2               ; 3 = SLAVE -> do not echo ; [LINK-v329]
    beq.w   .F3bRet             ; SLAVE -> exit ; [LINK-v329]
    move.w  d0,d2               ; Move 2nd data byte (d0) into d2 for SendDualLink3B ; [LINK-v329]
    move.w  RAM_MIDI_STATUS,d0  ; Load active status byte ($B0..$BF or $E0..$EF) ; [LINK-v329]
    bsr.w   SendDualLink3B      ; Transmit 3-byte packet (d0, d1, d2) to Slave ; [LINK-v329]
.F3bRet:                        ; Exit Forward3ByteToSlave ; [LINK-v329]
    movem.l (sp)+,d0-d2         ; Restore registers ; [LINK-v329]
    rts                         ; Return to MIDI dispatcher ; [LINK-v329]
MirrorUnisonRaw:                ; Transmit exact Note-On (d1, vel d0) to Slave ; [LINK-v328]
    movem.l d0-d2/d5/a2,-(sp)   ; Preserve Note-On registers (d0=vel, d1=note) ; [LINK-v328]
    lea     RAM_LNK_SLV_NOTE,a2 ; Point a2 to 6-word Slave note tracking table ; [LINK-v328]
    moveq   #0,d5               ; Find free slot 0..5 to record unison note ; [LINK-v328]
.MurLp:                         ; Free slot search loop ; [LINK-v328]
    tst.w   (a2)+               ; Is slot free ($FFFF)? ; [LINK-v328]
    bmi.w   .MurGot             ; Found free slot ; [LINK-v328]
    addq.w  #1,d5               ; Next slot ; [LINK-v328]
    cmpi.w  #6,d5               ; Checked all 6 slots? ; [LINK-v328]
    blt.w   .MurLp              ; Continue scan ; [LINK-v328]
    clr.w   d5                  ; All 6 slots full -> wrap to slot 0 & release old ; [LINK-v331]
    move.w  d1,-(sp)            ; Save new note d1 while releasing slot 0 note ; [LINK-v331]
    move.w  RAM_LNK_SLV_NOTE,d1 ; Load stale note in Slave slot 0 ; [LINK-v331]
    bmi.w   .MurPopNew          ; Already free -> skip release ; [LINK-v331]
    bsr.w   ReleaseSlaveNote    ; Send explicit $80 Note-Off for overwritten note ; [LINK-v331]
.MurPopNew:                     ; Restore new Note-On pitch ; [LINK-v331]
    move.w  (sp)+,d1            ; Pop new note d1 ; [LINK-v331]
.MurGot:                                                ;same ; Save note d1 & send $90 ; [LINK-v328]
    lea     RAM_LNK_SLV_NOTE,a2 ; Base of Slave note table ; [LINK-v328]
    add.w   d5,d5               ; Word offset ; [LINK-v328]
    move.w  d1,(a2,d5.w)        ; Record active unison note ; [LINK-v328]
    move.w  2(sp),d2             ; Pop exact Note-On velocity (1..127) into d2 ; [LINK-v328]
    move.w  RAM_MIDI_STATUS,d0  ; Status byte ($90..$9F) ; [LINK-v328]
    bsr.w   SendDualLink3B      ; Send 3-byte Note-On packet to Slave ; [LINK-v328]
    movem.l (sp)+,d0-d2/d5/a2   ; Restore all registers ; [LINK-v328]
    rts                         ; Return to .PmbNoteOn ; [LINK-v328]
SendPort2SerialByte:            ; IRQ-safe 4800-baud TX with CTS check on Port 2 ; [LINK-v330]
    movem.w d0-d3,-(sp)         ; Preserve registers across serial TX ; [LINK-v330]
    move.b  #$01,IO_CTRL2       ; Pin 0 (Pin 1 TX) = Output, Pin 1 (Pin 2 CTS) = Input ; [LINK-v330]
    move.b  #$01,IO_DATA2                               ;same ; Keep TX idle High ; [LINK-v330]
    btst    #1,IO_DATA2         ; Is physical Slave READY (Pin 2 Low) right now? ; [LINK-v333]
    bne.w   .Sp2TxExit          ; High (unplugged) -> instant 0-cycle exit! ; [LINK-v333]
    move.w  #1600,d2            ; ~2.1 ms CTS window when cable is active ; [LINK-v333]
.Sp2WaitCts:                    ; Wait for Slave READY (Pin 2 Low) if cable attached ; [LINK-v330]
    btst    #1,IO_DATA2         ; Is Slave asserting CTS/READY (Low)? ; [LINK-v330]
    beq.w   .Sp2CtsReady        ; Low -> Slave is listening at VBlank, send now! ; [LINK-v330]
    dbf     d2,.Sp2WaitCts      ; Bounded timeout so unplugged cable never stalls ; [LINK-v330]
    bra.w   .Sp2TxExit          ; No physical Slave cable -> skip Port 2 bit-bang ; [LINK-v330]
.Sp2CtsReady:                   ; Slave ready -> mask IRQs & clock 4800-baud frame ; [LINK-v330]
    move.w  sr,-(sp)            ; Save 68000 Status Register ; [LINK-v330]
    ori.w   #$0700,sr           ; Mask VBlank IRQs during 2.1 ms byte frame ; [LINK-v330]
    move.b  #$00,IO_DATA2       ; Start bit = 0 (Low) ; [LINK-v330]
    move.w  #158,d2             ; Exact 208.3 us bit delay (4800 baud @ 7.67 MHz) ; [LINK-v330]
.Sp2StartDly:                   ; Start bit timing loop ; [LINK-v330]
    dbf     d2,.Sp2StartDly     ; Burn 10 cycles/iter ; [LINK-v330]
    moveq   #7,d3               ; 8 data bits (LSB first) ; [LINK-v330]
.Sp2BitLp:                      ; Data bit shift loop ; [LINK-v330]
    move.b  d0,d1               ; Copy byte into d1 ; [LINK-v330]
    andi.b  #$01,d1             ; Isolate bit 0 -> Pin 1 (TX) ; [LINK-v330]
    move.b  d1,IO_DATA2       ; Drive Port 2 TX pin ; [LINK-v330]
    lsr.b   #1,d0               ; Shift next bit into bit 0 ; [LINK-v330]
    move.w  #156,d2             ; Exact 208.3 us bit period ; [LINK-v330]
.Sp2BitDly:                     ; Data bit timing loop ; [LINK-v330]
    dbf     d2,.Sp2BitDly       ; Burn 10 cycles/iter ; [LINK-v330]
    dbf     d3,.Sp2BitLp        ; Next data bit ; [LINK-v330]
    move.b  #$01,IO_DATA2       ; Stop bit = 1 (High idle) ; [LINK-v330]
    move.w  #158,d2             ; Stop bit hold (208.3 us) ; [LINK-v330]
.Sp2StopDly:                    ; Stop bit timing loop ; [LINK-v330]
    dbf     d2,.Sp2StopDly      ; Burn 10 cycles/iter ; [LINK-v330]
    move.w  (sp)+,sr            ; Restore 68000 Status Register & IRQs ; [LINK-v330]
.Sp2TxExit:                                             ;same ; Exit SendPort2SerialByte ; [LINK-v330]
    move.b  #$40,IO_CTRL2       ; Restore standard 6-btn TH output ($40) when idle ; [EGG-v338]
    move.b  #$40,IO_DATA2       ; Restore TH idle High for clean [ ]/[*] control ; [EGG-v338]
    movem.w (sp)+,d0-d3                                 ;same ; Restore registers ; [LINK-v330]
    rts                         ; Return to SendDualLinkByte ; [LINK-v330]
PollPort2SerialRX:              ; Assert READY & receive 4800-baud bytes on Port 2 ; [LINK-v330]
    move.b  #$01,IO_CTRL2       ; Pin 0 (Pin 1 READY/TX) = Output, Pin 1 (RX) = Input ; [LINK-v330]
    move.b  #$00,IO_DATA2       ; Pull Pin 1 Low to assert CTS/READY to Master ; [LINK-v330]
    move.w  #90,d2              ; ~120 us listen window for Master Start bit ; [LINK-v330]
.Pp2WaitStart:                  ; Poll Pin 2 (RX, bit 1) for Start bit = 0 ; [LINK-v330]
    btst    #1,IO_DATA2         ; Did Master pull RX Low (Start bit)? ; [LINK-v330]
    beq.w   .Pp2GotStart        ; Low -> Master started transmitting! ; [LINK-v330]
    dbf     d2,.Pp2WaitStart    ; Continue listening during window ; [LINK-v330]
    move.b  #$40,IO_CTRL2       ; Restore standard TH output ($40) after READY pulse ; [LINK-v337]
    move.b  #$40,IO_DATA2       ; Restore TH idle High ; [LINK-v337]
    rts                         ; Return to PollDualLinkRX ; [LINK-v330]
.Pp2GotStart:                   ; Start bit detected -> de-assert READY & sample ; [LINK-v330]
    move.b  #$01,IO_DATA2       ; De-assert READY (High) after this byte ; [LINK-v330]
    move.w  sr,-(sp)            ; Save 68000 Status Register ; [LINK-v330]
    ori.w   #$0700,sr           ; Mask VBlank IRQs during bit sampling ; [LINK-v330]
    move.w  #78,d2              ; Half-bit delay (~104 us) to center of start bit ; [LINK-v330]
.Pp2HalfDly:                    ; Half-bit center loop ; [LINK-v330]
    dbf     d2,.Pp2HalfDly      ; Burn cycles ; [LINK-v330]
    btst    #1,IO_DATA2         ; Verify start bit is still Low (noise filter) ; [LINK-v330]
    bne.w   .Pp2RxAbort         ; Glitch -> restore SR & abort ; [LINK-v330]
    clr.w   d0                  ; Clear received byte accumulator ; [LINK-v330]
    moveq   #7,d3               ; 8 data bits (LSB first) ; [LINK-v330]
.Pp2RxLp:                       ; Serial RX bit sample loop ; [LINK-v330]
    move.w  #156,d2             ; Full 1-bit delay (208.3 us) to center of next bit ; [LINK-v330]
.Pp2RxDly:                      ; Bit delay loop ; [LINK-v330]
    dbf     d2,.Pp2RxDly        ; Burn cycles ; [LINK-v330]
    lsr.b   #1,d0               ; Shift previous bits right ; [LINK-v330]
    btst    #1,IO_DATA2         ; Sample Port 2 Pin 2 (RX, bit 1) ; [LINK-v330]
    beq.w   .Pp2Bit0            ; Low -> bit is 0 ; [LINK-v330]
    ori.b   #$80,d0             ; High -> set MSB of received byte ; [LINK-v330]
.Pp2Bit0:                       ; Next bit ; [LINK-v330]
    dbf     d3,.Pp2RxLp         ; Loop 8 bits ; [LINK-v330]
    move.w  #156,d2             ; Wait through stop bit (208.3 us) ; [LINK-v330]
.Pp2StopRx:                     ; Stop bit wait ; [LINK-v330]
    dbf     d2,.Pp2StopRx       ; Burn cycles ; [LINK-v330]
    btst    #1,IO_DATA2         ; Verify valid High stop bit (framing error guard) ; [LINK-v330]
    beq.w   .Pp2RxAbort         ; Line stuck Low -> discard frame ; [LINK-v330]
    move.w  (sp)+,sr            ; Restore 68000 Status Register before dispatch ; [LINK-v330]
    jsr     ProcessMIDIByte     ; Dispatch hardware-received MIDI byte into Slave! ; [LINK-v330]
    bra.w   PollPort2SerialRX   ; Drain next queued packet byte immediately! ; [LINK-v330]
.Pp2RxAbort:                                            ;same ; Framing error / glitch exit ; [LINK-v330]
    move.w  (sp)+,sr                                    ;same ; Restore 68000 Status Register ; [LINK-v330]
    rts                                                 ;same ; Return to PollDualLinkRX ; [LINK-v330]
PollExpPortLinkRX:              ; Option 1 ($400000 latch) & Option 2 (Slave Bus Hold) ; [EXP-v340]
    move.w  RAM_EXP_LINK_ON,d0  ; Load EXP PORT LINK mode (0=OFF, 1=LATCH, 2=BUS HOLD) ; [EXP-v340]
    beq.w   .PeplrRet           ; 0 = OFF (DEFAULT) -> immediate zero-overhead exit   ; [EXP-v340]
    cmpi.w  #2,d0               ; Is mode == 2 (BUS HOLD YM, Option 2)?               ; [EXP-v340]
    beq.w   .PeplrBusHold       ; Yes -> park Slave 68000 cleanly on STOP #$2700      ; [EXP-v340]
    moveq   #15,d7              ; Option 1: drain up to 16 bytes/frame from $400000   ; [EXP-v340]
.PeplrLp:                       ; Status/Data latch poll loop ($400002 / $400000)      ; [EXP-v340]
    move.b  EXP_LINK_STAT,d0    ; Read expansion latch status byte at $400002         ; [EXP-v340]
    andi.b  #$81,d0             ; Mask bit 7 (open-bus $FF guard) & bit 0 (RX ready)  ; [EXP-v340]
    cmpi.b  #$01,d0             ; Exactly bit 0 == 1 and bit 7 == 0?                  ; [EXP-v340]
    bne.w   .PeplrRet           ; Empty or unplugged open-bus ($FF) -> exit safely    ; [EXP-v340]
    clr.w   d0                  ; Clear high byte of d0 before reading data latch     ; [EXP-v340]
    move.b  EXP_LINK_PORT,d0    ; Read latched MIDI byte from $400000                 ; [EXP-v340]
    move.w  d7,-(sp)            ; Preserve loop counter across ProcessMIDIByte        ; [EXP-v340]
    jsr     ProcessMIDIByte     ; Dispatch received byte into Slave synth engine      ; [EXP-v340]
    move.w  (sp)+,d7            ; Restore loop counter                                ; [EXP-v340]
    dbf     d7,.PeplrLp         ; Check for next queued byte in expansion latch       ; [EXP-v340]
.PeplrRet:                      ; Return to PollDualLinkRX                            ; [EXP-v340]
    rts                         ; Done polling expansion port                         ; [EXP-v340]
.PeplrBusHold:                  ; Option 2: hold Slave CPU while Master drives bus    ; [EXP-v340]
    jsr     MidiAllNotesOff     ; Silence local Slave YM2612/PSG/PCM before bus hold  ; [EXP-v340]
    move.w  #$2700,sr           ; Mask IRQs so Slave 68000 halts cleanly on STOP      ; [EXP-v340]
    stop    #$2700              ; Halt Slave 68000 (releases bus until hardware Reset); [EXP-v340]
    rts                         ; Unreachable until Reset (keeps assembler happy)     ; [EXP-v340]
GmToCc0Table:                   ; 128-byte GM -> CC0 patch map ; [GM-v322]
    dc.b 22,22,22,22,22,22,38,16,18,18,30,25,25,25,10,14 ; GM 000..015 ; [GM-v322]
    dc.b 31,31,31, 6, 6,26,27,26, 7,14, 7, 7, 8, 0,20,12 ; GM 016..031 ; [GM-v322]
    dc.b 13, 4,21,13, 4, 4, 9,28,11,11,11,13,11, 7, 7,28 ; GM 032..047 ; [GM-v322]
    dc.b 11,11,11,11,15,15,15,19,19,19,34,19,19,19, 2,26 ; GM 048..063 ; [GM-v322]
    dc.b 19,19,19,19,27,27,27,27, 3, 3, 3, 3, 3,24, 3, 3 ; GM 064..079 ; [GM-v322]
    dc.b 17, 0, 3,27,12,27,26, 9,15,26,26,15,11,18,15,11 ; GM 080..095 ; [GM-v322]
    dc.b 18,29,18,15,23,15,11,17,24,24,36,24,25,19,11,27 ; GM 096..111 ; [GM-v322]
    dc.b 10,10,25,25,28,28,28,10,12, 3,18,18,18,17,18,28 ; GM 112..127 ; [GM-v322]
    even                        ; Align word boundary ; [GM-v322]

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
    jsr     DrawScreen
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
    jsr     DrawScreen
    bra.w   .NoTuneChg
.DoTuneChg:
    ; WHAT: Refresh cached RAM_ROT_FNUM ($FF0120) when Pad 2 Start cycles 440/432/444/415 Hz.
    ; HOW : Call RebuildRotatedFNum before UpdateLivePSGLayer & DrawScreen.
    ; WHY : FM, PSG, and [PCM] all read RAM_ROT_FNUM; without this, pitch stayed at 440 Hz.
    addq.w  #1,RAM_TUNING_IDX
    andi.w  #3,RAM_TUNING_IDX
    jsr     RebuildRotatedFNum
    jsr     UpdateLivePSGLayer    ; Re-sync PSG pitch to new concert Hz
    jsr     DrawScreen
.NoTuneChg:
    tst.w   RAM_ACTIVE_MASK
    beq.w   .ChkModeWhammy
    tst.w   RAM_P1_ABC_NOTES
    bne.w   .ChkModeWhammy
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
    jsr     RefreshLiveBend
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
    jsr     YMWrite0
    move.b  #$B4,d0
    move.b  #$CE,d1
    jsr     YMWrite0
    move.b  #$B5,d0
    move.b  #$CE,d1
    jsr     YMWrite0
    move.b  #$B6,d0
    move.b  #$CE,d1
    jsr     YMWrite0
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
    jsr     RefreshLiveBend
    bra.w   .VibDone
.ChkVibRel:
    tst.w   RAM_MIDI_LAST       ; Is an external MIDI note currently held? ; [MIDI-v304]
    bpl.w   .NoBndClr           ; Yes -> hold MIDI Pitch Bend ($E0) without spring-back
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
    jsr     RefreshLiveBend
.NoBndClr:
    tst.w   RAM_VIB_HELD
    beq.w   .VibDone
    clr.w   RAM_VIB_HELD
    jsr     ApplyGlobalLFO        ; Restore LFO speed (or Auto Vibrato rate) after whammy release
    move.w  RAM_INST_IDX,d0
    ifne    HAS_FM32_BANK       ; WHY: >32,256 patches live in Slot 6, not Bank 0 ; [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: zero-extend 16-bit patch index for Slot 6  ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    mulu.w  #26,d0
    lea     FMPatchBank,a0
    adda.l  d0,a0
    endc                        ; End FM32 Slot 6 whammy pan/LFO resolve        ; [FM32-FIX-v405]
    move.b  25(a0),d1
    clr.w   d2                  ; Lead channel 0 on whammy release
    jsr     ApplyAutoVibB4      ; Restore opt-in AUTO VIBRATO depth on whammy release
    move.b  #$B4,d0
    jsr     YMWrite0
    move.b  #$B5,d0
    jsr     YMWrite0
    move.b  #$B6,d0
    jsr     YMWrite0
.VibDone:
    cmpi.w  #5,RAM_VOICE_DETUNE
    blt.w   .NoSustDrift
    addq.w  #1,RAM_DRIFT_TICK     ; Advance free-running drift frame counter
    tst.w   RAM_ACTIVE_MASK
    beq.w   .NoSustDrift
    move.w  RAM_DRIFT_TICK,d0
    andi.w  #7,d0               ; Refresh held voices every 8 frames (~7.5 Hz)
    bne.w   .NoSustDrift
    lea     RAM_SLIDE_CUR,a2
    lea     RAM_SLIDE_DET,a4
    moveq   #0,d5
.SustDriftLp:
    move.w  (a2)+,d4
    bmi.w   .SustDriftNx
    move.w  (a4),d7
    move.w  d5,-(sp)
    jsr     WriteVoicePitch
    move.w  (sp)+,d5
.SustDriftNx:
    addq.l  #2,a4
    addq.w  #1,d5
    cmpi.w  #5,d5
    blt.w   .SustDriftLp
.NoSustDrift:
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
    tst.w   RAM_MENU_OPEN           ; Is Settings menu open?                      ; [INST-v383]
    beq.w   .ChkOctDo               ; Closed -> normal live octave control        ; [INST-v383]
    cmpi.w  #3,RAM_MENU_PAGE        ; On Page 4 (INST)?                           ; [INST-v383]
    beq.w   .NoOctDn                ; Yes -> let HandleInstPage4Octave own Pad 2! ; [INST-v383]
.ChkOctDo:                          ; Standard Pad 2 Up/Down octave handler       ; [INST-v383]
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
    ; Pad 2 Left/Right cycles 12 Articulation Modes (0..8 Single/Dual, 9=TRIPL, 10=TRPL+, 11=T+ARP)
    btst    #2,d0
    beq.w .NoArtL
    jsr     .KillAllLive
    subq.w  #1,RAM_ARTIC_MODE
    bpl.w   .ArtRedraw
    move.w  #13,RAM_ARTIC_MODE
    bra.w   .ArtRedraw
.NoArtL:
    btst    #3,d0
    beq.w   .BuildMask
    jsr     .KillAllLive
    addq.w  #1,RAM_ARTIC_MODE
    cmpi.w  #14,RAM_ARTIC_MODE
    blt.w   .ArtRedraw
    clr.w   RAM_ARTIC_MODE
.ArtRedraw:
    jsr     SyncModeSlots
    jsr     DrawScreen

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
    beq.w   .ChkP1ABCNotes
    bset    #8,d4
.ChkP1ABCNotes:
    tst.w   RAM_P1_ABC_NOTES
    beq.w   .DispatchArt
    move.w  RAM_PAD_CUR,d0
    btst    #6,d0               ; Pad 1 A -> Bit 9  (Scale Degree -3)
    beq.w   .NoP1ANote
    bset    #9,d4
.NoP1ANote:
    btst    #4,d0               ; Pad 1 B -> Bit 10 (Scale Degree -2)
    beq.w   .NoP1BNote
    bset    #10,d4
.NoP1BNote:
    btst    #5,d0               ; Pad 1 C -> Bit 11 (Scale Degree -1)
    beq.w   .DispatchArt
    bset    #11,d4

.DispatchArt:                                           ;same ; Dispatch Joypad vs MIDI synth
    bsr.w   ApplyMandolinXYZ    ; Pulse Pad 2 X-Y-Z when secret [*] is enabled ; [EGG-v338]
    bsr.w   ForwardJoypadLink                           ;same ; Mirror Joypad notes ; [TAP-v334]
    tst.w   d4                                          ;same ; Joypad buttons held?
    beq.w   .DispJoyIdle            ; No -> check if Joypad just released
    move.w  #1,RAM_JOY_ACTIVE       ; Mark Joypad note play active ; [MIDI-v315]
    bra.w   .DispatchJoyArt         ; Run Joypad synth engine
.DispJoyIdle:
    tst.w   RAM_JOY_ACTIVE          ; Did Joypad just release from an active note? ; [MIDI-v315]
    beq.w   .DispChkMidi            ; Already idle -> skip if MIDI is active
    clr.w   RAM_JOY_ACTIVE          ; Clear active flag and run 1 Joypad release pass
    bra.w   .DispatchJoyArt         ; Send Key-Off to Joypad voices cleanly
.DispChkMidi:
    tst.w   RAM_MIDI_LAST           ; External MIDI key/sustain held while Joypad idle?
    bpl.w   .LiveDone               ; Keep MIDI voices & timers untouched!
.DispatchJoyArt:
    move.w  RAM_ARTIC_MODE,d0
    beq.w   .PolyMode
    cmpi.w  #3,d0
    beq.w   .DualMode
    cmpi.w  #4,d0
    beq.w   .DualMode
    cmpi.w  #7,d0
    beq.w   .DualMode          ; Mode 7 = [TRIPL] ([GTR] + [PNO] + [PCM] unison)
    cmpi.w  #8,d0
    beq.w   .DualMode          ; Mode 8 = [TRPL+] ([GTR] -> [PNO] -> [PCM] staggered bloom)
    cmpi.w  #5,d0
    beq.w   .PArpMode
    cmpi.w  #6,d0
    beq.w   .ArpMode           ; Mode 6  = [D+ARP]
    cmpi.w  #9,d0
    beq.w   .ArpMode           ; Mode 9  = [T+ARP] (restored right after [TRPL+]!)
    cmpi.w  #11,d0
    bge.w   .ArpMode           ; Modes 11=[TARPH], 12=[ARPH], 13=[ARP]
    bra.w   .MonoArticMode     ; Modes 1=[LEGA], 2=[HARM], 10=[T+HRM]

; ----------------------------------------------------------------------------
; MODE 0: 3-VOICE POLYPHONIC CHORDS (YM2612 Bank 0 Ch1, Ch2, Ch3)
; ----------------------------------------------------------------------------
.PolyMode:
    cmpi.w  #2,RAM_MODE             ; In [PCM] slot: bypass 3-voice FM allocator so 3rd/Nth presses never drop!
    beq.w   .PolyDirectPCM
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
    jsr     YMWrite0
    cmpi.w  #2,RAM_MODE
    bne.w   .RelMarkDirty
    tst.w   (sp)                ; Any scale buttons still held?
    bne.w   .RelMarkDirty
    clr.w   RAM_PCM_ACTIVE
    jsr     SyncPCMToZ80      ; Stop [PCM] wavetable immediately when last button releases!
    move.b  #$2A,d0
    move.b  #$80,d1             ; Park DAC at center silence ($80)
    jsr     YMWrite0
.RelMarkDirty:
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
    jsr     CalcScaleDegreePitch ; Returns d4 = pitch << 4, d1 = pitch class 0..11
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
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    move.w  2(sp),d1            ; Load active patch into voice d5 (0, 1, or 2)
    jsr     LoadFMPatch0
    move.w  2(sp),d5
    cmpi.w  #1,d5
    bne.w   .NoCh2PanFix
    move.w  RAM_INST_IDX,d0
    ifne    HAS_FM32_BANK       ; WHY: >32,256 patches live in Slot 6, not Bank 0 ; [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: zero-extend patch index for Slot 6 lookup  ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    mulu.w  #26,d0
    lea     FMPatchBank,a0
    adda.l  d0,a0
    endc                        ; End FM32 Slot 6 [POLY] Ch2 pan resolve        ; [FM32-FIX-v405]
    move.b  25(a0),d1           ; Restore centered L+R stereo byte on Ch2
    tst.w   RAM_STEREO_MODE     ; Preserve OB-XA / Ping-Pong Ch2 pan when active
    bne.w   .SkipCh2Pan_1
    move.b  #$B5,d0
    jsr     YMWrite0
.SkipCh2Pan_1:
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
    jsr     WriteVoicePitch     ; Sets F-Num & Block for voice d5 using pitch d4
    move.w  (sp)+,d7
    move.w  (sp)+,d6
    move.w  (sp)+,d5
    cmpi.w  #2,RAM_MODE
    bne.w   .PolyFMKeyOn
    move.w  d6,RAM_PCM_LAST_BTN ; Record newest pressed scale button for Last-Note priority
    bra.w   .PolyNextMark
.PolyFMKeyOn:
    move.b  #$28,d0
    move.b  #$F0,d1
    or.b    d5,d1               ; Key-On all 4 operators of voice d5
    jsr     YMWrite0
.PolyNextMark:
    moveq   #1,d7
.AllocNext:
    move.w  (sp),d4
    addq.w  #1,d6
    cmpi.w  #12,d6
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
    cmpi.w  #2,RAM_MODE
    bne.w   .PolyPsgSync
    tst.w   d7
    beq.w   .PolyPsgSync
    jsr     ApplyPCMPrioPoly    ; Update [PCM] voice by RAM_PCM_NOTE_PRIO (returns to held note on release!)
.PolyPsgSync:
    jsr     UpdateLivePSGLayer
    tst.w   d7
    beq.w   .LiveDone
    jsr     TriggerDelayPedal
    tst.w   d7
    beq.w   .LiveDone
    jsr     DrawScreen
    rts                     ; Stop [GTR]/[PNO] .PolyMode from falling through into .PolyDirectPCM!
.PolyDirectPCM:
    ; Direct monophonic [PCM] dispatcher for [POLY] mode: tracks all 9 buttons via RAM_PCM_NOTE_PRIO
    move.w  d4,d0
    move.w  RAM_POLY_BTNS,d1        ; Load previous 9-bit button mask (68000 EOR requires Dn source)
    eor.w   d1,d0                   ; Compare current 9-bit button mask against previous frame mask
    beq.w   .LiveDone               ; No button change -> keep sounding smoothly
    move.w  d4,d5
    and.w   d0,d5                   ; d5 = newly pressed button bits this frame
    move.w  d4,RAM_POLY_BTNS        ; Store current 9-bit mask for next frame edge detection
    tst.w   d4
    bne.w   .PdpPick
    clr.w   RAM_ACTIVE_MASK
    move.w  #$FFFF,RAM_LEAD_PC
    clr.w   RAM_PCM_ACTIVE
    move.w  #$FFFF,RAM_PCM_LAST_BTN
    jsr     SyncPCMToZ80
    jsr     UpdateLivePSGLayer
    jsr     DrawScreen
    rts
.PdpPick:
    jsr     SelectMonoBtnByPrio     ; Picks d6 by RAM_PCM_NOTE_PRIO (0=Last, 1=High, 2=Low, 3=First)
    tst.w   d6
    bmi.w   .LiveDone
    jsr     CalcScaleDegreePitch    ; Returns d4 = pitch << 4, d1 = pitch class 0..11
    move.w  d1,RAM_LEAD_PC
    clr.w   d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d4,RAM_SLIDE_CUR
    jsr     TriggerPCMWave
    jsr     UpdateLivePSGLayer
    jsr     TriggerDelayPedal
    jsr     DrawScreen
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
    jsr     .KillAllLive
    jsr     DrawScreen
    rts
.ArpHeld:
    subq.w  #1,RAM_ARP_TIMER
    bgt.w   .LiveDone
    move.w  RAM_ARP_SPEED,d0
    add.w   d0,d0
    lea     ArpSpeedTable,a0
    move.w  (a0,d0.w),RAM_ARP_TIMER
    lea     RAM_POLY_BTNS,a2
    clr.w   d5                  ; Count of held notes (1..3)
    moveq   #0,d6
    lea     PitchRankToBtn,a1
    clr.w   d2
.ArpScan:
    moveq   #0,d6
    move.b  0(a1,d2.w),d6
    btst    d6,d4
    beq.w   .ArpNextB
    move.w  d5,d0
    add.w   d0,d0
    move.w  d6,(a2,d0.w)
    addq.w  #1,d5
    cmpi.w  #3,d5
    bge.w   .ArpGotList
.ArpNextB:
    addq.w  #1,d2
    cmpi.w  #12,d2
    blt.w   .ArpScan
.ArpGotList:
    move.w  RAM_ARP_IDX,d0
    cmp.w   d5,d0
    blt.w   .ArpIdxOK
    move.w  d5,d0
    subq.w  #1,d0               ; Clamp smoothly to top remaining held note on finger release
    bpl.w   .ArpIdxOK
    clr.w   d0
.ArpIdxOK:
    jsr     AdvanceArpIndex       ; Advances RAM_ARP_IDX by RAM_ARP_DIR (0=UP, 1=DOWN, 2=UP-DOWN)
    add.w   d0,d0
    move.w  (a2,d0.w),d6        ; Button index to sound on this arp tick
    move.w  d6,RAM_LIVE_BTN
    cmpi.w  #6,RAM_ARTIC_MODE
    beq.w   .DArpTrig
    cmpi.w  #9,RAM_ARTIC_MODE
    beq.w   .DArpTrig          ; Mode 9  = [T+ARP] ([GTR] + [PNO] + [PCM] triple arp!)
    cmpi.w  #11,RAM_ARTIC_MODE
    beq.w   .DoHarmTrig        ; Mode 11 = [TARPH] (Triple harmonized arp + [PCM])
    cmpi.w  #12,RAM_ARTIC_MODE
    beq.w   .DoHarmTrig        ; Mode 12 = [ARPH] (Single-slot harmonized arp)
    jsr     CalcScaleDegreePitch
    move.w  d1,RAM_LEAD_PC
    clr.w   d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d4,RAM_SLIDE_CUR
    cmpi.w  #2,RAM_MODE
    bne.w   .ArpSingleFM
    jsr     TriggerPCMWave      ; In [PCM] slot: arpeggiate pitched PCM wavetable
    bra.w   .ArpPostTrig
.ArpSingleFM:
    move.w  d4,-(sp)
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  (sp)+,d4
    moveq   #0,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
.ArpPostTrig:
    jsr     UpdateLivePSGLayer
    jsr     TriggerDelayPedal
    jsr     DrawScreen
    rts

.MonoArticMode:
    tst.w   d4
    bne.w   .MonoHeld
    cmpi.w  #$FFFF,RAM_LIVE_BTN
    beq.w   .LiveDone
    jsr     .KillAllLive
    jsr     DrawScreen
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
    beq.w   .MChkP1ABC
    bset    #8,d5
.MChkP1ABC:
    tst.w   RAM_P1_ABC_NOTES
    beq.w   .MPick
    move.w  RAM_PAD_NEW,d0
    btst    #6,d0               ; Pad 1 A new press -> Bit 9
    beq.w   .MNoP1A
    bset    #9,d5
.MNoP1A:
    btst    #4,d0               ; Pad 1 B new press -> Bit 10
    beq.w   .MNoP1B
    bset    #10,d5
.MNoP1B:
    btst    #5,d0               ; Pad 1 C new press -> Bit 11
    beq.w   .MPick
    bset    #11,d5
.MPick:                         ; Synthesize pluck edge on Pad 2 XYZ during mandolin ON half ; [EGG-v390]
    tst.w   RAM_MANDOLIN_XYZ    ; Is secret [ * ] / [ + ] / [ - ] mandolin active?         ; [EGG-v390]
    beq.w   .MPickGo            ; 0 = [ ] -> normal mono priority                          ; [EGG-v390]
    tst.w   RAM_MANDO_KILL      ; 1 = Legacy v389 mode (backing note wins over mandolin)?  ; [EGG-v390]
    bne.w   .MPickGo            ; Yes -> preserve exact v389 behavior                      ; [EGG-v390]
    move.w  d4,d0               ; Copy active held mask                                    ; [EGG-v390]
    andi.w  #$01C0,d0           ; Isolate Pad 2 X, Y, Z on mandolin ON half                ; [EGG-v390]
    or.w    d0,d5               ; Re-trigger pluck edge over held backing note!            ; [EGG-v390]
.MPickGo:                       ; Run mono note priority selector                          ; [EGG-v390]
    jsr     SelectMonoBtnByPrio ; Picks d6 by RAM_PCM_NOTE_PRIO (0=Last, 1=High, 2=Low, 3=First)
    tst.w   d6
    bmi.w   .LiveDone
    cmp.w   RAM_LIVE_BTN,d6
    beq.w   .LiveDone
.MTrig:
    move.w  RAM_LIVE_BTN,d7     ; Previous button ($FFFF if fresh attack)
    move.w  d6,RAM_LIVE_BTN
    cmpi.w  #2,RAM_ARTIC_MODE
    beq.w   .DoHarmTrig        ; Mode 2  = [HARM]
    cmpi.w  #10,RAM_ARTIC_MODE
    beq.w   .DoHarmTrig        ; Mode 10 = [T+HRM] (Triple harmony + [PCM])

    ; --- MODE 1: LEGATO PORTAMENTO GLIDE ---
    move.w  d7,-(sp)
    jsr     CalcScaleDegreePitch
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
    cmpi.w  #2,RAM_MODE
    bne.w   .LegaSingleFM
    jsr     TriggerPCMWave      ; In [PCM] slot: start pitched PCM wavetable note
    bra.w   .LegaPostTrig
.LegaSingleFM:
    move.w  d4,-(sp)
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  (sp)+,d4
    moveq   #0,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
.LegaPostTrig:
    jsr     TriggerDelayPedal
    jsr     DrawScreen
    rts
.LegaSlideOnly:
    move.w  d4,RAM_SLIDE_TGT    ; UpdatePitchSlides glides RAM_SLIDE_CUR -> RAM_SLIDE_TGT
    jsr     UpdateLivePSGLayer
    jsr     DrawScreen
    rts

    ; --- MODE 2: TWIN-LEAD AUTO-HARMONY (Ch1 Lead + Ch2 Scale 3rd + Ch4 Sub Bass) ---
.DoHarmTrig:
    jsr     SyncModeSlots
    move.w  d6,$FF00B2
    move.w  RAM_LIVE_OCT,$FF00B8
    cmpi.w  #10,RAM_ARTIC_MODE
    beq.w   .HarmUseGtrOct
    cmpi.w  #11,RAM_ARTIC_MODE
    bne.w   .HarmCalcLead
.HarmUseGtrOct:
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
.HarmCalcLead:
    move.w  $FF00B2,d6
    jsr     CalcScaleDegreePitch
    move.w  d1,RAM_LEAD_PC
    clr.w   d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d4,-(sp)
    cmpi.w  #10,RAM_ARTIC_MODE
    beq.w   .HarmUsePnoOct
    cmpi.w  #11,RAM_ARTIC_MODE
    bne.w   .HarmAddStep
.HarmUsePnoOct:
    move.w  RAM_PNO_OCT,RAM_LIVE_OCT
.HarmAddStep:
    move.w  $FF00B2,d6
    cmpi.w  #12,d6
    bcc.w   .HarmStepLookup
    lea     BtnScaleStepTable,a0
    move.b  0(a0,d6.w),d6
    ext.w   d6
.HarmStepLookup:
    move.w  RAM_HARM_INT,d0
    add.w   d0,d0
    lea     HarmStepTable,a0
    add.w   (a0,d0.w),d6
    jsr     CalcScaleDegreePitch
    move.w  $FF00B8,RAM_LIVE_OCT
    move.w  RAM_ACTIVE_MASK,d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    move.w  d4,-(sp)
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    move.b  #$04,d1
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    move.w  d0,d2
    cmpi.w  #10,RAM_ARTIC_MODE
    beq.w   .HarmDualP
    cmpi.w  #11,RAM_ARTIC_MODE
    bne.w   .HarmLd12
.HarmDualP:
    move.w  RAM_GTR_INST,d0
    move.w  RAM_PNO_INST,d2
.HarmLd12:
    move.w  d2,-(sp)
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  (sp)+,d0
    moveq   #1,d1
    jsr     LoadFMPatch0
    moveq   #9,d0
    moveq   #0,d1
    jsr     LoadFMPatch1
    move.w  (sp)+,d4
    move.w  d4,RAM_SLIDE_CUR+2
    moveq   #1,d5
    moveq   #5,d7
    jsr     WriteVoicePitch
    move.w  (sp)+,d4
    move.w  d4,RAM_SLIDE_CUR
    move.w  d4,-(sp)
    moveq   #0,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.w  (sp)+,d4
    subi.w  #384,d4
    bpl.w   .HBassOK
    clr.w   d4
.HBassOK:
    moveq   #3,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
    move.b  #$F1,d1
    jsr     YMWrite0
    move.b  #$F4,d1
    jsr     YMWrite0
    cmpi.w  #10,RAM_ARTIC_MODE
    beq.w   .HarmPCM
    cmpi.w  #11,RAM_ARTIC_MODE
    bne.w   .HarmNoPCM
.HarmPCM:
    move.w  $FF00B2,d6
    jsr     TriggerPCMWaveSlot
.HarmNoPCM:
    jsr     UpdateLivePSGLayer
    jsr     TriggerDelayPedal
    jsr     DrawScreen
    rts

.DualMode:
    jsr     SyncModeSlots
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
    clr.w   RAM_DP_T2
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    bra.w   .DualRelMk
.DualOffP1:
    clr.w   $FF00BE
    clr.w   RAM_DLY_T1
    clr.w   RAM_DLY_R1
    move.b  #$28,d0
    move.b  #$02,d1
    jsr     YMWrite0
    move.b  #$04,d1
    jsr     YMWrite0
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
    move.w  d6,RAM_PCM_LAST_BTN ; Track newest finger so [PCM] follows overlapping key rolls
    move.w  d5,$FF00B0
    move.w  d6,$FF00B2
    move.w  RAM_LIVE_OCT,$FF00B8
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
    move.w  $FF00B2,d6
    jsr     CalcScaleDegreePitch
    move.w  d4,$FF00B4
    move.w  d1,$FF00BA
    move.w  RAM_PNO_OCT,RAM_LIVE_OCT
    move.w  $FF00B2,d6
    jsr     CalcScaleDegreePitch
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
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    move.w  RAM_GTR_INST,d0
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    moveq   #1,d1
    jsr     LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    ifne    HAS_FM32_BANK       ; WHY: >32,256 [PNO] patches live in Slot 6        ; [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: zero-extend [PNO] index for Slot 6 lookup  ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    mulu.w  #26,d0
    lea     FMPatchBank,a0
    adda.l  d0,a0
    endc                        ; End FM32 Slot 6 [DUAL]/[TRIPL] Ch2 pan resolve; [FM32-FIX-v405]
    move.b  25(a0),d1
    tst.w   RAM_STEREO_MODE     ; Preserve OB-XA / Ping-Pong Ch2 pan when active
    bne.w   .SkipCh2Pan_2
    move.b  #$B5,d0
    jsr     YMWrite0
.SkipCh2Pan_2:
    move.w  $FF00B4,d4
    moveq   #0,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.w  $FF00B6,d4
    moveq   #1,d5
    moveq   #3,d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
    cmpi.w  #4,RAM_ARTIC_MODE
    beq.w   .Dual0Stagger
    cmpi.w  #8,RAM_ARTIC_MODE
    beq.w   .Dual0Stagger       ; Mode 8 = [TRPL+]: stagger [PNO] (+6f) and [PCM] (+12f)
    clr.w   $FF00BC
    clr.w   RAM_DP_T2
    move.b  #$F1,d1
    jsr     YMWrite0
    bra.w   .DualPop
.Dual0Stagger:
    move.w  #DUAL_PLUS_DELAY,$FF00BC
    cmpi.w  #8,RAM_ARTIC_MODE
    bne.w   .DualPop
    move.w  #DUAL_PLUS_DELAY*2,RAM_DP_T2
    move.w  $FF00B2,d6
    jsr     CalcPCMWaveSlot     ; Pre-arm [PCM] pitch step for Stage 3 bloom
    bra.w   .DualPop
.DualTrigP1:
    clr.w   RAM_DLY_T1
    clr.w   RAM_DLY_R1
    move.b  #$28,d0
    move.b  #$02,d1
    jsr     YMWrite0
    move.b  #$04,d1
    jsr     YMWrite0
    move.w  RAM_GTR_INST,d0
    moveq   #2,d1
    jsr     LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    moveq   #0,d1
    jsr     LoadFMPatch1
    move.w  $FF00B4,d4
    moveq   #2,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.w  $FF00B6,d4
    moveq   #3,d5
    moveq   #3,d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F2,d1
    jsr     YMWrite0
    cmpi.w  #4,RAM_ARTIC_MODE
    beq.w   .Dual1Stagger
    cmpi.w  #8,RAM_ARTIC_MODE
    beq.w   .Dual1Stagger
    clr.w   $FF00BE
    move.b  #$F4,d1
    jsr     YMWrite0
    bra.w   .DualPop
.Dual1Stagger:
    move.w  #DUAL_PLUS_DELAY,$FF00BE
    cmpi.w  #8,RAM_ARTIC_MODE
    bne.w   .DualPop
    move.w  #DUAL_PLUS_DELAY*2,RAM_DP_T2
    move.w  $FF00B2,d6
    jsr     CalcPCMWaveSlot
.DualPop:
    move.w  $FF00B2,d6
    moveq   #1,d7
.DualNx:
    move.w  (sp),d4
    addq.w  #1,d6
    cmpi.w  #12,d6
    blt.w   .DualScan
.DualDone:
    addq.l  #2,sp
    tst.w   $FF00BC
    beq.w   .ChkDpT1
    subq.w  #1,$FF00BC
    bne.w   .ChkDpT1
    move.b  #$28,d0
    move.b  #$F1,d1
    jsr     YMWrite0
.ChkDpT1:
    tst.w   RAM_DP_T2
    beq.w   .ChkDp1
    subq.w  #1,RAM_DP_T2
    bne.w   .ChkDp1
    tst.w   RAM_ACTIVE_MASK
    beq.w   .ChkDp1             ; Ignore cancelled bloom if all keys already released!
    jsr     EnablePCMDAC        ; [TRPL+] Stage 3 bloom: unmute [PCM] wavetable layer!
.ChkDp1:
    tst.w   $FF00BE
    beq.w   .DualMskStart
    subq.w  #1,$FF00BE
    bne.w   .DualMskStart
    move.b  #$28,d0
    move.b  #$F4,d1
    jsr     YMWrite0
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
    tst.w   d2
    bne.w   .DualChkPcmUpd
    tst.w   RAM_PCM_ACTIVE
    beq.w   .DualPsgSync
    clr.w   RAM_PCM_ACTIVE
    move.w  #$FFFF,RAM_PCM_LAST_BTN
    jsr     SyncPCMToZ80        ; Unconditional [PCM] key-off when all fingers lift in [TRIPL]/[TRPL+]
    bra.w   .DualPsgSync
.DualChkPcmUpd:
    tst.w   d7
    beq.w   .DualPsgSync
    cmpi.w  #7,RAM_ARTIC_MODE
    beq.w   .DualDoPcmPrio
    cmpi.w  #8,RAM_ARTIC_MODE
    bne.w   .DualPsgSync
    tst.w   RAM_DP_T2
    bne.w   .DualPsgSync        ; Wait for Stage 3 stagger bloom in [TRPL+] before unmuting
.DualDoPcmPrio:
    jsr     ApplyPCMPrioTriple  ; Keep [PCM] locked to newest/held note via RAM_PCM_NOTE_PRIO!
.DualPsgSync:
    jsr     UpdateLivePSGLayer
    tst.w   d7
    beq.w   .LiveDone
    jsr     TriggerDelayPedal
    jsr     DrawScreen
    rts
.PArpMode:
    jsr     SyncModeSlots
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
    jsr     YMWrite0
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
    jsr     CalcScaleDegreePitch
    move.w  d4,$FF00B4
    move.w  $FF00B0,d5
    lea     RAM_POLY_PCS,a3
    move.w  d5,d0
    add.w   d0,d0
    move.w  d1,(a3,d0.w)
    move.b  #$28,d0
    move.b  d5,d1
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    move.w  $FF00B0,d1
    jsr     LoadFMPatch0
    move.w  $FF00B0,d5
    cmpi.w  #1,d5
    bne.w   .PaPanOK
    move.w  RAM_INST_IDX,d0
    ifne    HAS_FM32_BANK       ; WHY: >32,256 patches live in Slot 6, not Bank 0 ; [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: zero-extend patch index for Slot 6 lookup  ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    mulu.w  #26,d0
    lea     FMPatchBank,a0
    adda.l  d0,a0
    endc                        ; End FM32 Slot 6 [P+ARP] Ch2 pan resolve       ; [FM32-FIX-v405]
    move.b  25(a0),d1
    tst.w   RAM_STEREO_MODE     ; Preserve OB-XA / Ping-Pong Ch2 pan when active
    bne.w   .SkipCh2Pan_3
    move.b  #$B5,d0
    jsr     YMWrite0
.SkipCh2Pan_3:
.PaPanOK:
    lea     RAM_SLIDE_CUR,a0
    move.w  $FF00B0,d5
    move.w  d5,d0
    add.w   d0,d0
    move.w  $FF00B4,d4
    move.w  d4,(a0,d0.w)
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    or.b    $FF00B0+1,d1
    jsr     YMWrite0
    move.w  $FF00B2,d6
    moveq   #1,d7
.PaAlcNx:
    move.w  (sp),d4
    addq.w  #1,d6
    cmpi.w  #12,d6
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
    jsr     YMWrite0
    clr.w   RAM_ARP_IDX
    clr.w   RAM_ARP_TIMER
    clr.w   RAM_ARP_PING
    bra.w   .PaDone
.PaTick:
    subq.w  #1,RAM_ARP_TIMER
    bgt.w   .PaDone
    move.w  RAM_ARP_SPEED,d0
    add.w   d0,d0
    lea     ArpSpeedTable,a0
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
    jsr     AdvanceArpIndex       ; Advances RAM_ARP_IDX by RAM_ARP_DIR (0=UP, 1=DOWN, 2=UP-DOWN)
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
    jsr     CalcScaleDegreePitch
    move.w  $FF00B8,RAM_LIVE_OCT
    move.w  d4,$FF00B4
    move.b  #$28,d0
    move.b  #$04,d1
    jsr     YMWrite0
    move.w  $FF00B0,d0
    moveq   #0,d1
    jsr     LoadFMPatch1
    move.w  $FF00B4,d4
    moveq   #3,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F4,d1
    jsr     YMWrite0
    move.w  $FF00B4,RAM_DLY_P2
    tst.w   RAM_DLY_MODE
    beq.w   .PaDone
    move.w  #7,RAM_DLY_T2
.PaDone:
    jsr     UpdateLivePSGLayer
    tst.w   d7
    beq.w   .LiveDone
    jsr     DrawScreen
    rts
.DArpTrig:
    jsr     SyncModeSlots
    move.w  d6,$FF00B2
    move.w  RAM_LIVE_OCT,$FF00B8
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
    jsr     CalcScaleDegreePitch
    move.w  d4,$FF00B4
    move.w  d1,RAM_LEAD_PC
    clr.w   d2
    bset    d1,d2
    move.w  d2,RAM_ACTIVE_MASK
    move.w  RAM_PNO_OCT,RAM_LIVE_OCT
    move.w  $FF00B2,d6
    jsr     CalcScaleDegreePitch
    move.w  d4,$FF00B6
    move.w  $FF00B8,RAM_LIVE_OCT
    move.w  $FF00B4,RAM_SLIDE_CUR
    move.w  $FF00B6,RAM_SLIDE_CUR+2
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    move.w  RAM_GTR_INST,d0
    moveq   #0,d1
    jsr     LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    moveq   #1,d1
    jsr     LoadFMPatch0
    move.w  RAM_PNO_INST,d0
    ifne    HAS_FM32_BANK       ; WHY: >32,256 [PNO] patches live in Slot 6        ; [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: zero-extend [PNO] index for Slot 6 lookup  ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    mulu.w  #26,d0
    lea     FMPatchBank,a0
    adda.l  d0,a0
    endc                        ; End FM32 Slot 6 [D+ARP]/[T+ARP] Ch2 resolve   ; [FM32-FIX-v405]
    move.b  25(a0),d1
    tst.w   RAM_STEREO_MODE     ; Preserve OB-XA / Ping-Pong Ch2 pan when active
    bne.w   .SkipCh2Pan_4
    move.b  #$B5,d0
    jsr     YMWrite0
.SkipCh2Pan_4:
    move.w  $FF00B4,d4
    moveq   #0,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.w  $FF00B6,d4
    moveq   #1,d5
    moveq   #3,d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F0,d1
    jsr     YMWrite0
    move.b  #$F1,d1
    jsr     YMWrite0
    cmpi.w  #9,RAM_ARTIC_MODE
    bne.w   .DArpNoPCM
    move.w  $FF00B2,d6
    jsr     TriggerPCMWaveSlot  ; [T+ARP] (Mode 9): fire Layer 3 ([PCM]) on every arp step!
.DArpNoPCM:
    jsr     UpdateLivePSGLayer
    jsr     TriggerDelayPedal
    jsr     DrawScreen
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
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    move.b  #$02,d1
    jsr     YMWrite0
    move.b  #$04,d1
    jsr     YMWrite0
    move.b  #$05,d1
    jsr     YMWrite0
    move.b  #$9F,PSG_PORT
    move.b  #$BF,PSG_PORT
    clr.w   RAM_DLY_T1
    clr.w   RAM_DLY_T2
    clr.w   RAM_DLY_R1
    clr.w   RAM_DLY_R2
    clr.w   RAM_ARP_IDX
    clr.w   RAM_ARP_TIMER
    clr.w   RAM_ARP_PING
    clr.w   RAM_PCM_ACTIVE
    move.w  #$FFFF,RAM_PCM_LAST_BTN
    jsr     SyncPCMToZ80       ; Stop Z80 [PCM] voice immediately on [LEGA]/[ARP]/[HARM] key release!
    clr.w   RAM_DP_T2
    rts

SyncModeSlots:
    cmpi.w  #3,RAM_MODE
    bge.w   .SmsDone
    move.w  RAM_INST_IDX,d0
    move.w  RAM_LIVE_OCT,d1
    tst.w   RAM_MODE
    bne.w   .ChkSmsPno
    move.w  d0,RAM_GTR_INST
    move.w  d1,RAM_GTR_OCT
    rts
.ChkSmsPno:
    cmpi.w  #1,RAM_MODE
    bne.w   .SmsPcm
    move.w  d0,RAM_PNO_INST
    move.w  d1,RAM_PNO_OCT
    rts
.SmsPcm:
    ifne    HAS_EXP_32BIT_SSF2      ;EXPERIMENTAL Preserve 32-bit RAM_PCM_WAV_L in [PCM] mode ; [EXP-SSF2-v399]
    move.w  RAM_PCM_WAV_L+2,RAM_PCM_WAV ;EXPERIMENTAL Keep low word mirrored                  ; [EXP-SSF2-v399]
    else                            ; Standard <=32MB 16-bit wave sync
    move.w  d0,RAM_PCM_WAV
    endc                            ;EXPERIMENTAL End >32MB vs <=32MB .SmsPcm                 ; [EXP-SSF2-v399]
    move.w  d1,RAM_PCM_OCT
.SmsDone:
    rts
TriggerDelayPedal:
    ; Arms/fires stereo ping-pong delay or chorus on Bank 1 Ch4 (Left $80) & Ch5 (Right $40)
    ; Bypassed in [HARM] (2) & [ARPH] (3) so 3-voice twin-lead + Moog sub-bass stay 100% full.
    move.w  RAM_DLY_MODE,d0         ; 0=OFF, 1=CHOR, 2=SLAP, 3=LONG
    beq.w   .TdpDone
    cmpi.w  #2,RAM_MODE             ; In [PCM] slot: check RAM_PCM_DLY_MODE (0=skip FM echo)
    bne.w   .TdpChkArt
    tst.w   RAM_PCM_DLY_MODE
    beq.w   .TdpDone
.TdpChkArt:
    cmpi.w  #2,RAM_ARTIC_MODE
    beq.w   .TdpDone
    cmpi.w  #9,RAM_ARTIC_MODE
    beq.w   .TdpDone
    cmpi.w  #10,RAM_ARTIC_MODE
    beq.w   .TdpDone
    cmpi.w  #12,RAM_ARTIC_MODE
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
    jsr     .RelTap1
.UdpOff2:
    tst.w   RAM_DLY_R2
    beq.w   .UdpDone
    clr.w   RAM_DLY_R2
    move.b  #$28,d0
    move.b  #$05,d1
    jsr     YMWrite0
    rts
.UdpActive:
    cmpi.w  #1,d0                   ; Mode 1 (CHOR): release doublers immediately when keys are released
    bne.w   .UdpRelTimers
    tst.w   RAM_ACTIVE_MASK
    bne.w   .UdpTrig1
    tst.w   RAM_DLY_R1
    beq.w   .UdpChRel2
    clr.w   RAM_DLY_R1
    jsr     .RelTap1
.UdpChRel2:
    tst.w   RAM_DLY_R2
    beq.w   .UdpTrig1
    clr.w   RAM_DLY_R2
    move.b  #$28,d0
    move.b  #$05,d1
    jsr     YMWrite0
    bra.w   .UdpTrig1
.UdpRelTimers:
    ; Modes 2 & 3 (SLAP / LONG): auto Key-Off echo voices after gate countdown so nothing lingers
    tst.w   RAM_DLY_R1
    beq.w   .UdpRt2
    subq.w  #1,RAM_DLY_R1
    bne.w   .UdpRt2
    jsr     .RelTap1
.UdpRt2:
    tst.w   RAM_DLY_R2
    beq.w   .UdpTrig1
    subq.w  #1,RAM_DLY_R2
    bne.w   .UdpTrig1
    move.b  #$28,d0
    move.b  #$05,d1                 ; Key-Off Bank 1 Ch5 echo
    jsr     YMWrite0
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
    cmpi.w  #2,RAM_ARTIC_MODE
    beq.w   .UdpChk2
    cmpi.w  #9,RAM_ARTIC_MODE
    beq.w   .UdpChk2
    cmpi.w  #10,RAM_ARTIC_MODE
    beq.w   .UdpChk2
    cmpi.w  #12,RAM_ARTIC_MODE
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
    jsr     .FireDlyCh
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
    jsr     .FireDlyCh
.UdpDone:
    rts
.RelTap1:
    move.w  RAM_DLY_C1,d1           ; Key-Off exact Tap 1 owner ($02=Bank0 Ch3 or $04=Bank1 Ch4)
    beq.w   .Rt1Done
    clr.w   RAM_DLY_C1
    move.b  #$28,d0
    jsr     YMWrite0
.Rt1Done:
    rts
.FireTap1Ch3:
    ; Fires Tap 1 on Bank 0 Ch3 ($02 / $F2, Pan Left $80) while [HARM]/[ARPH] owns Bank 1 Ch4
    move.b  #$28,d0
    move.b  #$02,d1                 ; Key-Off Bank 0 Ch3
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    moveq   #2,d1                   ; Bank 0 Ch3 (index 2)
    jsr     LoadFMPatch0
    move.b  #$B6,d0                 ; Pan Ch3 Hard Left ($80)
    move.b  #$80,d1
    jsr     YMWrite0
    cmpi.w  #1,RAM_DLY_MODE
    beq.w   .Ft3Pitch
    move.b  #$4E,d0                 ; Attenuate Ch3 Op4 carrier TL (+8 -> $1C)
    move.b  #$1C,d1
    jsr     YMWrite0
    move.b  #$8E,d0                 ; Set Ch3 Op4 Release Rate = 7 for clean fade
    move.b  #$57,d1
    jsr     YMWrite0
.Ft3Pitch:
    move.w  RAM_DLY_P1,d4
    moveq   #4,d7
    cmpi.w  #1,RAM_DLY_MODE
    beq.w   .Ft3DetOK
    clr.w   d7
.Ft3DetOK:
    moveq   #2,d5                   ; Bank 0 Ch3 (voice 2)
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F2,d1                 ; Key-On Bank 0 Ch3 ($F2)
    jsr     YMWrite0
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
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0
    cmpi.w  #2,RAM_MODE
    bne.w   .FdcLoadP
    cmpi.w  #1,RAM_PCM_DLY_MODE
    bne.w   .FdcLoadP
    andi.w  #15,d0              ; Wrap WAV 17+ modulo 16 for PCMDlyPatchMap     ; [WAV-v387]
    lea     PCMDlyPatchMap,a0   ; Mode 1: map WAV 00..07 to matching FM echo patch
    clr.w   d1
    move.b  (a0,d0.w),d1
    move.w  d1,d0
.FdcLoadP:
    move.w  8(sp),d1
    jsr     LoadFMPatch1
    move.b  #$B4,d0
    add.b   8(sp),d0
    move.w  6(sp),d1                ; Pan Left ($80) or Right ($40)
    jsr     YMWrite1
    cmpi.w  #1,RAM_DLY_MODE
    beq.w   .FdcPitch
    move.w  4(sp),d2                ; Attenuate Op4 & Op2 carriers so Algo 4 patches never clip
    move.b  #$4C,d0
    add.b   8(sp),d0
    move.b  #$18,d1
    add.b   d2,d1
    jsr     YMWrite1
    move.b  #$44,d0
    add.b   8(sp),d0
    jsr     YMWrite1
    move.b  #$8C,d0                 ; Set Op4 & Op2 Release Rate = 7 for clean fade
    add.b   8(sp),d0
    move.b  #$57,d1
    jsr     YMWrite1
    move.b  #$84,d0
    add.b   8(sp),d0
    jsr     YMWrite1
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
    jsr     WriteVoicePitch         ; Returns with d5 = 0 (Ch4) or 1 (Ch5)
    move.b  #$28,d0
    move.b  #$F4,d1                 ; $F4 = Bank 1 Ch4 Key-On, $F5 = Bank 1 Ch5 Key-On
    add.b   d5,d1
    jsr     YMWrite0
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
    jsr     WritePSGSemi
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
    jsr     WritePSGSemi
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
    jsr     WritePSGSemi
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
    jsr     WritePSGSemi
    move.w  (sp)+,d4
    move.w  RAM_SH1_SUB,d0
.NoSP:
    moveq   #2,d3                   ; +2 scale steps = diatonic 3rd (Maiden / Yngwie)
    cmpi.w  #8,d0
    bne.w   .DoCSI
    moveq   #5,d3                   ; +5 scale steps = diatonic 6th (Judas Priest)
.DoCSI:
    jsr     CalcScaleInterval       ; Quantize harmony interval to active 48-scale mask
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
    lea     ScaleTable,a0
    adda.l  d0,a0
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
    lea     RootShifts,a0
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
    lea     RAM_ROT_FNUM,a5     ; Cached 13-word FNum table -> locks PSG to active rotation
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
    lea     RAM_ROT_FNUM,a5     ; Cached 13-word FNum table -> locks PSG to active rotation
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
    lea     RAM_SLIDE_CUR,a2    ; Point a2 to 5-word active voice pitch array (Ch0..Ch4)
    moveq   #0,d5               ; Voice index d5 = 0..4
.RlbLp:                         ; Loop across all 5 FM voices (Bank 0 Ch0..2 + Bank 1 Ch3..4)
    move.w  (a2)+,d4            ; Load active voice pitch (semitone << 4)
    bmi.w   .RlbNx              ; Negative ($FFFF) -> voice idle, skip
    clr.w   d7                  ; Zero detune offset
    movem.l d5/a2,-(sp)         ; Save loop voice index & pointer across WriteVoicePitch
    jsr     WriteVoicePitch     ; Re-write YM2612 $A4/$A0 with RAM_BEND_OFFSET applied
    movem.l (sp)+,d5/a2         ; Restore loop voice index & pointer
.RlbNx:                         ; Advance to next voice
    addq.w  #1,d5               ; Increment voice index (0..4)
    cmpi.w  #5,d5               ; Checked all 5 voices?
    blt.w   .RlbLp              ; Loop until d5 == 5
    jsr     UpdateLivePSGLayer    ; Re-sync PSG pitch to live pitch bend
    jsr     RefreshPCMPitch       ; Re-sync PCM wavetable pitch to live bend & Hz
    rts
RefreshMidiAutoVib:             ; Rewrites YM2612 $B4..$B6 & $B4..$B5 on held notes ; [MIDI-v303]
    move.w  RAM_INST_IDX,d0     ; Load active FM instrument index (0..65,535)
    ifne    HAS_FM32_BANK       ; WHY: >32,256 patches live in Slot 6, not Bank 0 ; [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: zero-extend patch index for Slot 6 lookup  ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    mulu.w  #26,d0              ; Multiply by 26 bytes per FMPatchBank record
    lea     FMPatchBank,a0      ; Point a0 to start of FM instrument bank
    adda.l  d0,a0               ; Advance a0 to active instrument record
    endc                        ; End FM32 Slot 6 RefreshMidiAutoVib resolve    ; [FM32-FIX-v405]
    move.b  25(a0),d3           ; Read patch default $B4 Stereo/AMS/PMS byte into d3
    move.b  d3,d1               ; Copy $B4 byte for Ch0 (Lead)
    clr.w   d2                  ; Channel index d2 = 0 (Ch0)
    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1
    move.b  #$B4,d0             ; YM2612 Bank 0 Ch0 Stereo/LFO register ($B4)
    jsr     YMWrite0            ; Write updated vibrato sensitivity to Ch0
    move.b  d3,d1               ; Copy $B4 byte for Ch1
    moveq   #1,d2               ; Channel index d2 = 1 (Ch1)
    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1
    move.b  #$B5,d0             ; YM2612 Bank 0 Ch1 Stereo/LFO register ($B5)
    jsr     YMWrite0            ; Write updated vibrato sensitivity to Ch1
    move.b  d3,d1               ; Copy $B4 byte for Ch2
    moveq   #2,d2               ; Channel index d2 = 2 (Ch2)
    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1
    move.b  #$B6,d0             ; YM2612 Bank 0 Ch2 Stereo/LFO register ($B6)
    jsr     YMWrite0            ; Write updated vibrato sensitivity to Ch2
    move.b  d3,d1               ; Copy $B4 byte for Bank 1 Ch3
    moveq   #3,d2               ; Channel index d2 = 3 (Ch3)
    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1
    move.b  #$B4,d0             ; YM2612 Bank 1 Ch3 Stereo/LFO register ($B4)
    jsr     YMWrite1            ; Write updated vibrato sensitivity to Ch3
    move.b  d3,d1               ; Copy $B4 byte for Bank 1 Ch4
    moveq   #4,d2               ; Channel index d2 = 4 (Ch4)
    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1
    move.b  #$B5,d0             ; YM2612 Bank 1 Ch4 Stereo/LFO register ($B5)
    jmp     YMWrite1            ; Write updated vibrato sensitivity to Ch4 and return

; Signed scale step for button bits 0..11 (bits 9..11 = P1 A/B/C = -3,-2,-1)
BtnScaleStepTable:
    dc.b    0,1,2,3,4,5,6,7,8,-3,-2,-1
; Pitch-sorted button order from lowest (-3 = bit 9) to highest (+8 = bit 8)
PitchRankToBtn:
    dc.b    9,10,11,0,1,2,3,4,5,6,7,8
    even
CalcScaleDegreePitch:
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0
    lea     ScaleTable,a0
    adda.l  d0,a0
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
    cmpi.w  #12,d0
    bcc.w   .CWrapDeg
    lea     BtnScaleStepTable,a0
    move.b  0(a0,d0.w),d0
    ext.w   d0                  ; Sign-extend -3..-1 or 0..8 to word
.CWrapNeg:
    tst.w   d0
    bpl.w   .CWrapDeg
    add.w   d7,d0               ; Wrap negative degree up by 1 scale octave
    subi.w  #12,d3              ; Shift pitch down 12 semitones
    bra.w   .CWrapNeg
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
    lea     RootShifts,a0
    clr.w   d1
    move.b  (a0,d0.w),d1
    add.w   d1,d4
    move.w  RAM_LIVE_OCT,d2
    mulu.w  #12,d2
    add.w   d2,d4
    move.w  RAM_GTR_WARP,d0
    tst.w   RAM_MODE
    beq.w   .ChkOffWarp
    move.w  RAM_PNO_WARP,d0
.ChkOffWarp:
    tst.w   d0
    bne.w   .SkipWopnOff
    cmpi.w  #2,RAM_MODE
    beq.w   .SkipWopnOff
    move.w  RAM_INST_IDX,d0
    cmpi.w  #39,d0              ; INST 39 uses 0.5x carrier ($70) + +12st Block scaling
    bne.w   .ChkWopn128Off
    addi.w  #12,d4
    bra.w   .SkipWopnOff
.ChkWopn128Off:                                         ;same ; Check WOPN 128..255 range
    cmpi.w  #128,d0                                     ;same ; Below WOPN slot 128?
    blt.w   .SkipWopnOff                                ;same ; CC0 -> no note offset
    cmpi.w  #256,d0             ; At or above slot 256 (.tfi patches 512+)?  ; [TFI-v354]
    bcc.w   .SkipWopnOff        ; TFI 512+ -> skip 128B WopnNoteOffsets table! ; [TFI-v354]
    subi.w  #128,d0                                     ;same ; Index 0..127 into WOPN
    lea     WopnNoteOffsets,a0
    move.b  (a0,d0.w),d0
    ext.w   d0
    add.w   d0,d4
.SkipWopnOff:
    cmpi.w  #12,d4            ; Keep >= C1 (12) so negative degrees never underflow
    bge.w   .CCMinOk
    moveq   #12,d4
.CCMinOk:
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
    jsr     YMWrite0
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
    clr.l   RAM_DAC_PTR
    jsr     SyncPCMToZ80
.JamRedraw:
    jsr     DrawScreen
.ChkJamRun:
    tst.w   RAM_DAC_REM
    beq.w   .JamNoTail
    subq.w  #1,RAM_DAC_REM
    bne.w   .JamNoTail
    move.b  #$FF,PSG_PORT         ; Mute PSG snare noise tail cleanly after 50ms!
    jsr     SyncPCMToZ80        ; Re-park Z80 bus if [PCM] is not active (zero 22kHz whine!)
.JamNoTail:
    move.w  RAM_JAM_GROOVE,d0
    beq.w   .JamDone
    subq.w  #1,RAM_JAM_TIMER
    bgt.w   .JamDone
    move.w  #7,RAM_JAM_TIMER      ; ~128 BPM 16th-note groove
    subq.w  #1,d0
    lsl.w   #4,d0               ; 16 bytes per pattern
    lea     JamPatterns,a0
    adda.l  d0,a0
    move.w  RAM_JAM_STEP,d1
    clr.w   d4
    move.b  (a0,d1.w),d4
    jsr     StartDACDrum
    addq.w  #1,RAM_JAM_STEP
    andi.w  #15,RAM_JAM_STEP
.JamDone:
    rts

InitVDP:
    lea     VDPRegs,a0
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
    jsr     ClearPlaneB     ; Zero all 2048 words of Plane B ($E000..$EFFF) at boot
    rts
VDPRegs:
    dc.b $04,$74,$30,$3C,$07,$6C,$00,$00,$00,$00,$FF,$00,$81,$3F,$00,$02,$01,$00,$00
    even

LoadTiles:
    move.l  #$44000000,VDP_CTRL
    lea     Font1BPP,a0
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
    ; Load 8 opaque box-frame & backdrop tiles ($0068..$006F) for Plane B Sonic-yellow overlay
    move.l  #$4D000000,VDP_CTRL     ; VRAM $0D00 = Tile $0068
    lea     MenuBoxTiles,a0
    move.w  #63,d0                  ; 8 tiles * 8 longwords = 64 longwords
.MenuTileLp:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.MenuTileLp
    move.l  #$4E000000,VDP_CTRL
    lea     Font1BPP,a0
    move.w  #511,d0
.MFontLp:
    move.b  (a0)+,d1
    clr.l   d2
    moveq   #7,d3
.MPixLp:
    lsl.l   #4,d2
    btst    d3,d1
    beq.w   .MPixBg
    ori.l   #1,d2
    bra.w   .MPixNx
.MPixBg:
    ori.l   #3,d2
.MPixNx:
    dbf     d3,.MPixLp
    move.l  d2,VDP_DATA
    dbf     d0,.MFontLp
    ; Load 8 hardware sprite tiles ($00B0..$00B7 at VRAM $1600) for Sonic & Tails 16x16 Emblems
    move.l  #$56000000,VDP_CTRL
    lea     SonicTailsSprites,a0
    move.w  #63,d0
.StSprLp:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.StSprLp
    ; Load 129 Book Sprite tiles ($00C0..$0140 at VRAM $1800) for circular torus & strip
    move.l  #$58000000,VDP_CTRL     ; Load 320 Book Wedge tiles ($00C0..$01FF, <$4000 VRAM)
    lea     BookSpriteTiles,a0
    move.w  #(315*8)-1,d0           ; 315 tiles ($00C0..$01FA), leaves Wedge 11 lit unsplit
.BkSprLp:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.BkSprLp
    move.l  #$40200000,VDP_CTRL     ; Load 22 extra Wedge+Strip tiles ($0001..$0016 at VRAM $0020)
    lea     BookSpriteExtraTiles,a0
    move.w  #(27*8)-1,d0            ; 9 tiles Wedge 11 lit ($0001..$0009) + 18 Strip ($000A..$001B)
.BkSprLp2:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.BkSprLp2
    move.l  #$40000001,VDP_CTRL
    lea     BookStripLargeTiles,a0
    move.w  #(48*8)-1,d0
.BkSprLp3:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.BkSprLp3
    move.l  #$46000001,VDP_CTRL
    lea     BookPlaneBXLTiles,a0
    move.w  BookPlaneBXLCount,d0
    lsl.w   #3,d0
    subq.w  #1,d0
.BkSprLp4:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.BkSprLp4
    move.l  #$4CA00002,VDP_CTRL     ; BOOK MEDIUM single-cell tiles: 80 tiles ($0465..$04B4 @ VRAM $8CA0)
    lea     BookMedSingleTiles,a0
    move.w  #(80*8)-1,d0
.BkSprLp3M:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.BkSprLp3M
    move.l  #$58A00002,VDP_CTRL
    lea     BookNutLgOut,a0
    move.w  #(10*8)-1,d0
.NutL0:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.NutL0
    move.l  #$7F800002,VDP_CTRL
    lea     BookNutSmFlu+32,a0
    move.w  #(4*8)-1,d0
.NutL1:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.NutL1
    move.l  #$5A000002,VDP_CTRL     ; Load 288 Medium 116x116 Torus tiles ($04D0..$05EF at VRAM $9A00..$BDFF)
    lea     BookMedWedgeTiles,a0
    move.w  #(288*8)-1,d0
.BkSprLp5:
    move.l  (a0)+,VDP_DATA
    dbf     d0,.BkSprLp5
    ; Load 14 dimmed-grey-on-navy glyphs at unused VRAM $BE00..$BFBF (Tiles $05F0..$05FD)
    move.l  #$7E000002,VDP_CTRL     ; VRAM $BE00 = Tile $05F0
    lea     DimmedGlyphIdx,a2
    moveq   #13,d4
.DimGlyphLp:
    clr.w   d0
    move.b  (a2)+,d0
    lsl.w   #3,d0
    lea     Font1BPP,a0
    adda.l  d0,a0
    moveq   #7,d0
.DimRowLp:
    move.b  (a0)+,d1
    clr.l   d2
    moveq   #7,d3
.DimPixLp:
    lsl.l   #4,d2
    btst    d3,d1
    beq.w   .DimPixBg
    ori.l   #6,d2
    bra.w   .DimPixNx
.DimPixBg:
    ori.l   #7,d2
.DimPixNx:
    dbf     d3,.DimPixLp
    move.l  d2,VDP_DATA
    dbf     d0,.DimRowLp
    dbf     d4,.DimGlyphLp
    move.l  #$7C000003,VDP_CTRL     ; Zero VRAM $FC00..$FFFF (HScroll table = 0)
    move.w  #255,d0
.ClrHScr:
    move.l  #$00000000,VDP_DATA
    dbf     d0,.ClrHScr
    rts
SonicTailsSprites:
    ; Emblem 0 (Tiles $00B0..$00B3): 16x16 Blue Speed-Star & Gold Ring (1=Blue, 2=Gold, 3=White)
    dc.l $00000110,$00001111,$00011221,$00112202,$01122000,$11220011,$12200111,$12001111
    dc.l $12001111,$12200111,$11220011,$01122000,$00112202,$00011221,$00001111,$00000110
    dc.l $01100000,$11110000,$12211000,$20221100,$00022110,$11002211,$11100221,$11110021
    dc.l $11110021,$11100221,$11002211,$00022110,$20221100,$12211000,$11110000,$01100000
    ; Emblem 1 (Tiles $00B4..$00B7): 16x16 Twin-Tail Fox Emblem (4=Amber, 3=White, 2=Gold)
    dc.l $04400000,$04340000,$04334000,$04434000,$00444400,$00044444,$00444433,$04444333
    dc.l $04444333,$00444433,$00044444,$00444400,$04434000,$04334000,$04340000,$04400000
    dc.l $00000440,$00004340,$00043340,$00043440,$00444400,$44444000,$33444400,$33344440
    dc.l $33344440,$33444400,$44444000,$00444400,$00043440,$00043340,$00004340,$00000440
MenuBoxTiles:
    ; Tile $0068: Opaque dark backdrop fill (color 3)
    dcb.l   8,$33333333
    ; Tile $0069: Top border (yellow $1 line over color $3)
    dc.l    $33333333,$11111111,$11111111,$33333333,$33333333,$33333333,$33333333,$33333333
    ; Tile $006A: Bottom border
    dc.l    $33333333,$33333333,$33333333,$33333333,$33333333,$11111111,$11111111,$33333333
    ; Tile $006B: Left border
    dcb.l   8,$31133333
    ; Tile $006C: Right border
    dcb.l   8,$33333113
    ; Tile $006D: Top-Left corner
    dc.l    $33333333,$31111111,$31111111,$31133333,$31133333,$31133333,$31133333,$31133333
    ; Tile $006E: Top-Right corner
    dc.l    $33333333,$11111113,$11111113,$33333113,$33333113,$33333113,$33333113,$33333113
    ; Tile $006F: Bottom-Left / Bottom-Right / Divider bar (horizontal rule)
    dc.l    $33333333,$33333333,$33333333,$11111111,$11111111,$33333333,$33333333,$33333333

ApplyPalette:
    move.l  #$C0000000,VDP_CTRL
    move.w  RAM_PAL_IDX,d0
    lsl.w   #4,d0
    lea     Palettes,a0
    adda.l  d0,a0
    moveq   #7,d1
.PalLoop:
    move.w  (a0)+,VDP_DATA
    dbf     d1,.PalLoop
    move.l  #$C00E0000,VDP_CTRL     ; CRAM Pal 0 Color 7 = Medium Slate ($0666) for subtle Book Sprite outlines
    move.w  #$0666,VDP_DATA
    move.l  #$C0100000,VDP_CTRL     ; CRAM Pal 0 Color 8 ($C010) = RAM_NUT_COLOR (default $0AAA grey)
    move.w  RAM_NUT_COLOR,VDP_DATA
    ; Load CRAM Palette 1 ($C020): Sonic Menu Yellow ($00EE), Active White ($0EEE), Box Fill ($0000 on INST)
    move.l  #$C0200000,VDP_CTRL
    move.w  #$0000,VDP_DATA         ; Color 0: Transparent
    move.w  #$00EE,VDP_DATA         ; Color 1: Sonic Menu Yellow
    move.w  #$0EEE,VDP_DATA         ; Color 2: Crisp White Highlight
    move.w  #$0002,VDP_DATA         ; Color 3: Deep Navy Frame/Tabs/Dividers/Footer     ; [INST-v361]
    move.w  #$0002,d0               ; Default Navy for Pal 2 Color 3                    ; [INST-v361]
    tst.w   RAM_MENU_OPEN           ; Is Settings overlay open?                         ; [INST-v361]
    beq.w   .Pal1FillOK             ; Closed -> keep navy                               ; [INST-v361]
    cmpi.w  #3,RAM_MENU_PAGE        ; Page 4 (INST) active?                             ; [INST-v361]
    bne.w   .Pal1FillOK             ; No -> keep navy                                   ; [INST-v361]
    clr.w   d0                      ; Pure Black ($0000) ONLY inside P4 boxes!          ; [INST-v361]
    move.l  #$C0060000,VDP_CTRL     ; Target CRAM Pal 0 Color 3 on Page 4 (INST)        ; [INST-v367]
    move.w  #$0002,VDP_DATA         ; Set Pal 0 Color 3 = $0002 navy for $8000 text   ; [INST-v367]
.Pal1FillOK:
    ; Load CRAM Palette 2 ($C040): Active Menu Row (Crisp White $0EEE on Navy/Black)
    move.l  #$C0400000,VDP_CTRL
    move.w  #$0000,VDP_DATA         ; Color 0: Transparent
    move.w  #$0EEE,VDP_DATA         ; Color 1: Crisp White Active Text & '>' Cursor
    move.w  #$00EE,VDP_DATA         ; Color 2: Gold Accent
    move.w  d0,VDP_DATA             ; Color 3: Matches Pal 1 ($0002 navy or $0000 black); [INST-v359]
    ; Load CRAM Palette 3 ($C060): Sonic/Tails Emblems (or Yellow-on-Black for P4 Neighbor Rows)
    move.l  #$C0600000,VDP_CTRL
    move.w  #$0000,VDP_DATA         ; Color 0: Transparent
    move.w  #$0E40,d1               ; Color 1: Sonic Cobalt Blue (default)
    move.w  #$0EEE,d2               ; Color 3: Crisp White (default)
    tst.w   RAM_MENU_OPEN           ; Is Settings overlay open on Page 4 (INST)?          ; [INST-v362]
    beq.w   .Pal3BoxOK              ; Closed -> keep emblem colors                      ; [INST-v362]
    cmpi.w  #3,RAM_MENU_PAGE        ; Page 4 (INST) active?                             ; [INST-v362]
    bne.w   .Pal3BoxOK              ; No -> keep emblem colors                          ; [INST-v362]
    move.w  #$0888,d1               ; Color 1: Clean Grey text on Page 4 boxes!         ; [INST-v365]
    clr.w   d2                      ; Color 3: Pure Black ($0000) box interior!         ; [INST-v362]
.Pal3BoxOK:
    move.w  d1,VDP_DATA             ; Color 1                                           ; [INST-v362]
    move.w  #$00EE,VDP_DATA         ; Color 2: Ring Gold
    move.w  d2,VDP_DATA             ; Color 3                                           ; [INST-v362]
    move.w  #$008E,VDP_DATA         ; Color 4: Tails Twin-Tail Amber
    move.w  #$0000,VDP_DATA         ; Color 5: Unused
    move.w  #$0666,VDP_DATA         ; Color 6: Dimmed Slate Grey (for N/A menu text)
    move.w  #$0002,VDP_DATA         ; Color 7: Deep Navy Box Fill (matches Pal 1/2 bg)
    rts
Palettes:
    dc.w $0000,$0EEE,$0222,$04E4,$0A62,$0EE0,$0626,$0000
    dc.w $0CEE,$0000,$08AA,$002A,$0ACC,$004E,$0EEE,$0222
    dc.w $0204,$06EE,$0214,$0C4E,$0428,$0EE0,$0608,$0204
    dc.w $008E,$0EEE,$006C,$00AE,$0A62,$00EE,$0214,$008E ; 3: Tails fur + white
    dc.w $0210,$0EEE,$0421,$0E40,$008E,$00EE,$0820,$0210 ; 4: Sonic Cobalt & Tails Amber Tribute

DrawScreen:
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0
    lea     ScaleTable,a3
    adda.w  d0,a3
    move.w  (a3)+,d5
    move.l  #$C0060000,VDP_CTRL
    move.w  RAM_SCALE_IDX,d0
    mulu.w  #6,d0
    lea     ScaleColors,a1
    adda.l  d0,a1
    move.w  (a1)+,VDP_DATA
    move.w  (a1)+,VDP_DATA
    move.w  (a1)+,VDP_DATA
    move.l  #$40840003,VDP_CTRL
    lea     TitleBanner,a0
    moveq   #35,d1
    jsr     PrintFixed
    cmpi.w  #3,RAM_MODE
    beq.w   .HeaderJukebox
    tst.w   RAM_PB_IDX
    bpl.w   .HeaderPlaybook
    move.l  #$41040003,VDP_CTRL
    move.l  a3,a0
    moveq   #29,d1
    jsr     PrintFixed
    lea     ModeTagGtr,a0
    tst.w   RAM_MODE
    beq.w   .PrMode
    lea     ModeTagPno,a0
    cmpi.w  #1,RAM_MODE
    beq.w   .PrMode
    lea     ModeTagPcm,a0
.PrMode:
    moveq   #5,d1
    jsr     PrintFixed
    move.l  #$41840003,VDP_CTRL
    lea     30(a3),a0
    moveq   #31,d1
    jsr     PrintFixed
    move.w  RAM_KEY_ROOT,d0
    lsl.w   #2,d0
    lea     KeyNames,a0
    adda.l  d0,a0
    moveq   #3,d1
    jsr     PrintFixed
    bra.w   .DrawTorus
.HeaderPlaybook:
    move.w  RAM_PB_IDX,d0
    mulu.w  #168,d0
    lea     PlaybookTable,a2
    adda.w  d0,a2
    move.l  #$41040003,VDP_CTRL
    move.l  a2,a0
    moveq   #29,d1
    jsr     PrintFixed
    lea     ModeTagGtr,a0
    tst.w   RAM_MODE
    beq.w   .PrPBMode
    lea     ModeTagPno,a0
.PrPBMode:
    moveq   #5,d1
    jsr     PrintFixed
    move.l  #$41840003,VDP_CTRL
    lea     32(a2),a0
    move.w  RAM_PB_STAGE,d0
    mulu.w  #34,d0
    adda.l  d0,a0
    addq.l  #2,a0
    moveq   #31,d1
    jsr     PrintFixed
    move.w  RAM_KEY_ROOT,d0
    lsl.w   #2,d0
    lea     KeyNames,a0
    adda.l  d0,a0
    moveq   #3,d1
    jsr     PrintFixed
    bra.w   .DrawTorus
.HeaderJukebox:
    move.w  RAM_TRACK_IDX,d0
    mulu.w  #70,d0
    lea     AlbumTable,a2
    adda.w  d0,a2
    move.l  #$41040003,VDP_CTRL
    lea     8(a2),a0
    moveq   #29,d1
    jsr     PrintFixed
    lea     ModeTagAlb,a0
    moveq   #5,d1
    jsr     PrintFixed
    move.l  #$41840003,VDP_CTRL
    lea     38(a2),a0
    moveq   #31,d1
    jsr     PrintFixed
    move.w  RAM_KEY_ROOT,d0
    lsl.w   #2,d0
    lea     KeyNames,a0
    adda.l  d0,a0
    moveq   #3,d1
    jsr     PrintFixed
.DrawTorus:
    cmpi.w  #3,RAM_VIS_STYLE
    bne.w   .ClearClassicPlaneA
    lea     TorusCoords,a2
    moveq   #0,d6
.TorusLoop:
    move.w  (a2)+,d0
    move.w  #$0064,d2
    btst    d6,d5
    beq.w   .DrawNode
    move.w  #$0063,d2
    tst.w   d6
    bne.w   .CheckLive
    tst.w   RAM_ROOT_HILITE     ; Mode 0 (BOTH) highlights root 0 on Torus; Modes 1 & 2 keep Torus uniform
    bne.w   .CheckLive
    move.w  #$0065,d2
.CheckLive:
    cmpi.w  #3,RAM_MODE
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
    jsr     Draw2x2
    addq.w  #1,d6
    cmpi.w  #12,d6
    blt.w   .TorusLoop
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts,a4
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
    lea     BlackKeyMask,a5
    tst.b   (a5,d1.w)
    beq.w   .CheckActive
    move.w  #$0067,d2
.CheckActive:
    btst    d7,d5
    beq.w   .PlotCell
    move.w  #$0063,d2
    tst.w   d6
    bne.w   .CheckStripLive
    cmpi.w  #2,RAM_ROOT_HILITE  ; Modes 0 (BOTH) & 1 (STRIP) highlight root 0 on Strip; Mode 2 (OFF) skips
    bge.w   .CheckStripLive
    move.w  #$0065,d2
.CheckStripLive:
    cmpi.w  #3,RAM_MODE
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
    jsr     PlotVBar3
    addq.w  #1,d6
    cmpi.w  #16,d6
    blt.w   .StripLoop
    bra.w   .AfterClassicVis
.ClearClassicPlaneA:
    lea     TorusCoords,a2
    moveq   #0,d6
    clr.w   d2
.ClrTLp:
    move.w  (a2)+,d0
    jsr     Draw2x2
    addq.w  #1,d6
    cmpi.w  #12,d6
    blt.w   .ClrTLp
    moveq   #0,d6
.ClrSLp:
    move.w  #18,d0
    add.w   d6,d0
    add.w   d0,d0
    addi.w  #$0480,d0
    jsr     PlotVBar3
    addq.w  #1,d6
    cmpi.w  #16,d6
    blt.w   .ClrSLp
.AfterClassicVis:
    cmpi.w  #3,RAM_MODE
    beq.w   .SkI
    move.l  #$4A820003,VDP_CTRL ; Target Row 21 Col 1 (left of INST)           ; [UI-v349]
    move.w  #$0020,VDP_DATA     ; Clear any leftover 5-digit TFI character       ; [UI-v349]
    move.l  #$4A840003,VDP_CTRL ; Restore Row 21 Col 2 for PatchNames            ; [UI-v349]
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL 32-bit PCMWaveNames offset for >32MB SSF2     ; [EXP-SSF2-v399]
    cmpi.w  #2,RAM_MODE         ;EXPERIMENTAL Is active slot [PCM]?                         ; [EXP-SSF2-v399]
    bne.w   .PrPatchFm32        ;EXPERIMENTAL No -> standard 16-bit FM PatchNames           ; [EXP-SSF2-v399]
    move.l  RAM_PCM_WAV_L,d0    ;EXPERIMENTAL Load 32-bit wave index (0..127,487)           ; [EXP-SSF2-v399]
    move.l  d0,d1               ;EXPERIMENTAL Copy wave index for *28 shift math            ; [EXP-SSF2-v399]
    lsl.l   #5,d0               ;EXPERIMENTAL idx * 32                                      ; [EXP-SSF2-v399]
    lsl.l   #2,d1               ;EXPERIMENTAL idx * 4                                       ; [EXP-SSF2-v399]
    sub.l   d1,d0               ;EXPERIMENTAL 32-bit idx * 28 (avoids 16-bit mulu.w wrap)   ; [EXP-SSF2-v399]
    lea     PCMWaveNames,a0     ;EXPERIMENTAL Base of PCMWaveNames                          ; [EXP-SSF2-v399]
    bra.w   .PrPatchNm          ;EXPERIMENTAL Print WAV name                                ; [EXP-SSF2-v399]
.PrPatchFm32:                   ;EXPERIMENTAL FM PatchNames path on >32MB builds            ; [EXP-SSF2-v399]
    endc                        ;EXPERIMENTAL End >32MB HUD PCMWaveNames branch             ; [EXP-SSF2-v399]
    move.w  RAM_INST_IDX,d0                             ;same ; Load active patch index
    ifne    HAS_FM32_BANK           ; THIRTYTWOBIT-FM: resolve HUD patch name via Slot 6 if >=512   ; [FM32-BANK-v400]
    cmpi.w  #2,RAM_MODE             ; THIRTYTWOBIT-FM: in [PCM] slot?                               ; [FM32-BANK-v400]
    beq.w   .PrPatchPcm32           ; THIRTYTWOBIT-FM: yes -> PCMWaveNames                          ; [FM32-BANK-v400]
    andi.l  #$0000FFFF,d0           ; THIRTYTWOBIT-FM: zero-extend active patch index               ; [FM32-BANK-v400]
    jsr     FM32_ResolveNameAddr    ; THIRTYTWOBIT-FM: map Slot 6 if >=512 & set a0 -> 28B name     ; [FM32-BANK-v400]
    bra.w   .PrPatchDraw24          ; THIRTYTWOBIT-FM: print resolved 24-char HUD name              ; [FM32-BANK-v400]
.PrPatchPcm32:                      ; THIRTYTWOBIT-FM: PCMWaveNames 16-bit offset                   ; [FM32-BANK-v400]
    mulu.w  #28,d0                  ; THIRTYTWOBIT-FM: 28-byte PCMWaveNames stride                  ; [FM32-BANK-v400]
    lea     PCMWaveNames,a0         ; THIRTYTWOBIT-FM: base of PCMWaveNames                         ; [FM32-BANK-v400]
    bra.w   .PrPatchNm              ; THIRTYTWOBIT-FM: advance to name string                       ; [FM32-BANK-v400]
    endc                            ; THIRTYTWOBIT-FM: end HUD Slot 6 name lookup                   ; [FM32-BANK-v400]
    mulu.w  #28,d0              ; 28-byte PatchNames/PCMWaveNames stride!       ; [INST-v369]
    lea     PatchNames,a0                               ;same ; Base of PatchNames
    cmpi.w  #2,RAM_MODE                                 ;same ; In [PCM] slot?
    bne.w   .PrPatchNm                                  ;same ; No -> FM PatchNames
    lea     PCMWaveNames,a0                             ;same ; Show WAV 00..07 name
.PrPatchNm:                                             ;same ; Advance to name string
    adda.l  d0,a0               ; 32-bit adda.l avoids 64KB HUD name wrap!       ; [TFI-v348]
.PrPatchDraw24:                                         ;same ; Print 24-char HUD name
    moveq   #23,d1              ; Print full 24 chars (even, Cols 2..25)        ; [UI-v358]
    jsr     PrintFixed                                  ;same ; Draw PatchNames string
    move.l  #$4AB40003,VDP_CTRL                         ;same ; Position cursor at OCT:4
    move.w  RAM_LIVE_OCT,d0
    subq.w  #1,d0
    mulu.w  #6,d0
    lea     OctNames,a0
    adda.l  d0,a0
    moveq   #5,d1
    jsr     PrintFixed
    move.l  #$4B140003,VDP_CTRL
    move.w  RAM_ARTIC_MODE,d0
    mulu.w  #7,d0
    lea     ArticNames,a0
    adda.l  d0,a0
    moveq   #6,d1
    jsr     PrintFixed
    move.l  #$4B220003,VDP_CTRL
    move.w  RAM_JAM_GROOVE,d0
    mulu.w  #6,d0
    lea     JamNames,a0
    adda.l  d0,a0
    moveq   #5,d1
    jsr     PrintFixed
    move.l  #$4B940003,VDP_CTRL
    move.w  RAM_SH1_SUB,d0
    lsl.w   #3,d0
    lea     SubNames,a0
    adda.l  d0,a0
    moveq   #7,d1
    jsr     PrintFixed
    move.l  #$4BA60003,VDP_CTRL
    move.w  RAM_DLY_MODE,d0
    lsl.w   #3,d0
    lea     DlyNames,a0
    adda.l  d0,a0
    moveq   #7,d1
    jsr     PrintFixed
    move.l  #$4B3E0003,VDP_CTRL     ; Row 22 Col 31..38 (under 440HZ): 8-char SUS: tag ; [UI-v320]
    move.w  RAM_MIDI_SUSTAIN,d0 ; Load sustain mode (0..6)
    beq.w   .PrSusBlank         ; 0 = OFF -> always print 8 blank spaces
    move.w  RAM_SUS_HUD_VIS,d1  ; Check HUD visibility policy (0=OFF, 1=AUTO, 2=ALWAYS)
    beq.w   .PrSusBlank         ; 0 = HIDDEN -> keep HUD clean
    cmpi.w  #2,d1               ; 2 = ALWAYS -> show badge even without MIDI connected
    bge.w   .PrSusClamp
    tst.w   RAM_PORT2_MIDI      ; Mode 1 (AUTO-MIDI): is Port 2 hardware MIDI active?
    bne.w   .PrSusClamp
    tst.w   RAM_MIDI_HEAD       ; Has ALSA FIFO received any MIDI bytes since boot?
    bne.w   .PrSusClamp
    tst.w   RAM_MIDI_LAST       ; Is a MIDI note currently active/latched (>= 0)?
    bpl.w   .PrSusClamp
.PrSusBlank:
    clr.w   d0                  ; Select index 0 (8 spaces)
    bra.w   .PrSusIdxOK
.PrSusClamp:
    cmpi.w  #7,d0               ; Clamp safely to 0..6
    blt.w   .PrSusIdxOK
    clr.w   d0
.PrSusIdxOK:
    lsl.w   #3,d0               ; 8 bytes per HUD sustain tag
    lea     SusHudNames,a0      ; Point a0 to mode-specific 8-char tag
    adda.l  d0,a0
    moveq   #7,d1               ; Print 8 characters (dbf 7..0)
    jsr     PrintFixed
.SkI:
    move.l  #$4AC20003,VDP_CTRL
    cmpi.w  #3,RAM_MODE
    beq.w   .DrawTuneLbl
    cmpi.w  #5,RAM_ARTIC_MODE
    blt.w   .DrawTuneLbl
    move.w  RAM_ARP_SPEED,d0
    mulu.w  #6,d0
    lea     ArpSpdNames,a0
    adda.l  d0,a0
    moveq   #5,d1
    jsr     PrintFixed
    bra.w   .DoneTopRightLbl
.DrawTuneLbl:
    ; Display ' 440HZ'..' 415HZ' in EQUAL 12-TET, or 'R440HZ'..'R415HZ' when RAMEAU 1726 is active
    move.w  RAM_TEMPERAMENT,d0
    lsl.w   #2,d0
    or.w    RAM_TUNING_IDX,d0     ; Combined index 0..7 into 8x6-byte TuneNames
    mulu.w  #6,d0
    lea     TuneNames,a0
    adda.l  d0,a0
    moveq   #5,d1
    jsr     PrintFixed
.DoneTopRightLbl:
    move.l  #$4A3E0003,VDP_CTRL     ; Row 20 Col 31..36 (above 440HZ): Link Role badge ; [LINK-v328]
    move.w  RAM_LINK_ROLE,d0    ; Load LINK ROLE (0=OFF, 1=MSTR, 2=UNIS, 3=SLAV) ; [LINK-v328]
    andi.w  #3,d0               ; Clamp safely to 0..3 ; [LINK-v328]
    mulu.w  #6,d0               ; 6 bytes per HUD Link Role tag ; [LINK-v328]
    lea     LinkHudNames,a0     ; Point a0 to HUD role tags ; [LINK-v328]
    adda.l  d0,a0               ; Offset to active role tag ; [LINK-v328]
    moveq   #5,d1               ; Print 6 characters (dbf 5..0) ; [LINK-v328]
    jsr     PrintFixed          ; Render [MSTR] / [UNIS] / [SLAV] on main HUD ; [LINK-v328]
    move.l  #$4C040003,VDP_CTRL                       ;same ; Set VDP Plane A cursor for HelpBanner
    lea     HelpBanner,a0                               ;same ; Load HelpBanner string pointer
    moveq   #35,d1
    jsr     PrintFixed
    move.l  #$4D040003,VDP_CTRL
    lea     DedicationTxt,a0
    moveq   #35,d1
    jsr     PrintFixed
    tst.w   RAM_MENU_OPEN
    beq.w   .DsNoMenu
    jsr     DrawSettingsOverlay
    rts
.DsNoMenu:
    bra.w   DrawBookSprites     ; Render CRAM Pal 0 circular torus & strip sprites (unless CLASSIC BLKS)
HandleSettingsInput:
    move.w  RAM_PAD_NEW,d2
    btst    #6,d2                   ; Pad 1 Button A pressed inside Settings Overlay?
    beq.w   .HsiNoBtnA
    tst.w   RAM_MENU_A_ACT          ; 0 = SLOT CYCLE ([GTR]->[PNO]->[PCM]), 1 = DISABLED
    bne.w   .HsiNoBtnA
    move.w  #1,RAM_A_USED           ; Prevent A release from double-stepping if menu closes
    jsr     CycleLiveSlotInMenu     ; Cycle [GTR] <-> [PNO] <-> [PCM] & redraw HUD + overlay
    rts
.HsiNoBtnA:
    btst    #4,d2
    bne.w   .HsiClose
    btst    #5,d2
    bne.w   .HsiClose
    cmpi.w  #3,RAM_MENU_PAGE        ; Page 4 (INST) active?                          ; [INST-v383]
    bne.w   .HsiNoP4Oct             ; Pages 1..3 -> skip Page 4 octave control      ; [INST-v383]
    move.w  RAM_PAD2_NEW,d0         ; Read Pad 2 D-Pad edges (same octave buttons!) ; [INST-v383]
    andi.w  #$0003,d0             ; Test Pad 2 Up (bit 0) or Down (bit 1)         ; [INST-v383]
    beq.w   .HsiNoP4Oct             ; Neither pressed -> continue normal menu input ; [INST-v383]
    jmp     HandleInstPage4Octave   ; Adjust focused GTR/PNO/PCM octave (1..7)      ; [INST-v383]
.HsiNoP4Oct:                        ; Continue standard Settings menu input         ; [INST-v383]
    jsr     GetMenuPageTable        ; a2 -> page ID bytes, d4 = row count on active page
    btst    #0,d2                   ; D-Pad Up
    beq.w   .HsiNoUp
    tst.w   RAM_MENU_ROW
    bmi.w   .HsiUpFromTab           ; From top tab bar (-1), wrap to EXIT MENU at bottom
    subq.w  #1,RAM_MENU_ROW
    bra.w   .HsiRedraw
.HsiUpFromTab:
    move.w  d4,d0
    subq.w  #1,d0
    move.w  d0,RAM_MENU_ROW
    bra.w   .HsiRedraw
.HsiNoUp:
    btst    #1,d2                   ; D-Pad Down
    beq.w   .HsiNoDn
    tst.w   RAM_MENU_ROW
    bmi.w   .HsiDnFromTab           ; From top tab bar (-1), enter Row 0 of active page
    addq.w  #1,RAM_MENU_ROW
    cmp.w   RAM_MENU_ROW,d4
    bgt.w   .HsiRedraw
    move.w  #$FFFF,RAM_MENU_ROW   ; Down past EXIT MENU -> highlight top Page tab bar (-1)
    bra.w   .HsiRedraw
.HsiDnFromTab:
    clr.w   RAM_MENU_ROW
    bra.w   .HsiRedraw
.HsiNoDn:
    clr.w   d3
    btst    #2,d2                   ; D-Pad Left
    beq.w   .HsiChkR
    moveq   #-1,d3
    bra.w   .HsiChkTabLR
.HsiChkR:
    btst    #3,d2                   ; D-Pad Right
    bne.w   .HsiSetR
    btst    #7,d2                   ; Start activates TEMPERAMENT (10), RESET ALL (26) or EXIT MENU (27)
    beq.w   .HsiRefreshPort
    tst.w   RAM_MENU_ROW
    bmi.w   .HsiRefreshPort
    move.w  RAM_MENU_ROW,d1
    clr.w   d0
    move.b  (a2,d1.w),d0
    cmpi.w  #10,d0
    blt.w   .HsiRefreshPort
.HsiSetR:
    moveq   #1,d3
.HsiChkTabLR:
    cmpi.w  #3,RAM_MENU_PAGE        ; Is active Settings page == Page 4 (INST)?          ; [INST-v359]
    bne.w   .HsiNotPage4            ; Pages 1..3 -> standard handler                    ; [INST-v359]
    tst.w   RAM_MENU_ROW            ; On top tab bar (-1)?                              ; [INST-v359]
    bmi.w   .HsiFlipTab4            ; Yes -> Left/Right flips tab bar                   ; [INST-v359]
    jmp     HandleInstPage4Input    ; Otherwise handle GTR/PNO/PCM wheels & RESET/EXIT  ; [INST-v359]
.HsiNotPage4:                       ; Pages 1..3 tab bar check                          ; [INST-v359]
    tst.w   RAM_MENU_ROW            ; On top tab bar (-1), Left/Right flips Page 1..4   ; [INST-v359]
    bpl.w   .HsiEdit
.HsiFlipTab4:
    add.w   d3,RAM_MENU_PAGE
    bpl.w   .HsiPageMax
    move.w  #3,RAM_MENU_PAGE        ; Wrap below Page 1 -> Page 4 (INST)                ; [INST-v359]
    bra.w   .HsiPageRedraw
.HsiPageMax:
    cmpi.w  #4,RAM_MENU_PAGE        ; 4 pages total (0=P1, 1=P2, 2=P3, 3=INST)          ; [INST-v359]
    blt.w   .HsiPageRedraw
    clr.w   RAM_MENU_PAGE
.HsiPageRedraw:
    jsr     ApplyPalette
    jsr     ClearPlaneB
    jsr     DrawSettingsOverlay
    rts
.HsiEdit:
    move.w  RAM_MENU_ROW,d1
    clr.w   d0
    move.b  (a2,d1.w),d0            ; Map page row -> exact 0..27 setting ID
    beq.w   .EditHarm
    cmpi.w  #1,d0
    beq.w   .EditRoot
    cmpi.w  #2,d0
    beq.w   .EditPcmDly
    cmpi.w  #3,d0
    beq.w   .EditPcmPrio
    cmpi.w  #4,d0
    beq.w   .EditTuneK
    cmpi.w  #5,d0
    beq.w   .EditPalFix
    cmpi.w  #6,d0
    beq.w   .EditRingChime
    cmpi.w  #7,d0
    beq.w   .EditLfoSpeed
    cmpi.w  #8,d0
    beq.w   .EditArpDir
    cmpi.w  #9,d0
    beq.w   .EditStereoMode
    cmpi.w  #10,d0
    beq.w   .EditTemperament
    cmpi.w  #11,d0
    beq.w   .EditTempRot
    cmpi.w  #12,d0
    beq.w   .EditMenuAAct
    cmpi.w  #13,d0
    beq.w   .EditVisStyle
    cmpi.w  #14,d0
    beq.w   .EditNutStyle
    cmpi.w  #15,d0
    beq.w   .EditP1ABC
    cmpi.w  #16,d0
    beq.w   .EditExtInst
    cmpi.w  #17,d0
    beq.w   .EditGtrWarp
    cmpi.w  #18,d0
    beq.w   .EditPnoWarp
    cmpi.w  #19,d0
    beq.w   .EditAutoVib
    cmpi.w  #20,d0
    beq.w   .EditVoiceDetune
    cmpi.w  #21,d0
    beq.w   .EditScaleOrder
    cmpi.w  #22,d0
    beq.w   .EditColorTheme
    cmpi.w  #23,d0
    beq.w   .EditMidiMode
    cmpi.w  #24,d0
    beq.w   .EditMidiKeys
    cmpi.w  #25,d0
    beq.w   .EditPort2Mode
    cmpi.w  #28,d0              ; Page 2 Row ID 28: Toggle CC 64 Sustain Hold
    beq.w   .EditMidiSustain
    cmpi.w  #29,d0              ; Page 2 Row ID 29: Cycle MIDI CHAN (OMNI / CH 01..16)
    beq.w   .EditMidiChan
    cmpi.w  #30,d0              ; Page 3 Row ID 30: Cycle NUT COLOR preset (0..6)
    beq.w   .EditNutColor
    cmpi.w  #31,d0              ; Page 2 Row ID 31: Toggle LATCH CAP (12S / INFINITE)
    beq.w   .EditLatchCap
    cmpi.w  #32,d0              ; Page 2 Row ID 32: Cycle SUS HUD (HIDDEN / AUTO / ALWAYS)
    beq.w   .EditSusHudVis
    cmpi.w  #33,d0              ; Page 2 Row ID 33: Cycle GM PATCH SRC ; [GM-v322]
    beq.w   .EditGmPatchSrc     ; Dispatch GM PATCH SRC edit ; [GM-v322]
    cmpi.w  #34,d0              ; Page 2 Row ID 34: Cycle GM DRUMS CH10 ; [GM-v322]
    beq.w   .EditGmDrumsCh10    ; Dispatch GM DRUMS CH10 edit ; [GM-v322]
    cmpi.w  #35,d0              ; Page 2 Row ID 35: Toggle MIDI VELOCITY ; [GM-v322]
    beq.w   .EditGmVelocity     ; Dispatch MIDI VELOCITY edit ; [GM-v322]
    cmpi.w  #36,d0              ; Page 2 Row ID 36: Toggle GM CC7/CC10 ; [GM-v324]
    beq.w   .EditGmCcMix        ; Dispatch GM CC7/CC10 edit ; [GM-v324]
    cmpi.w  #37,d0              ;same ; Page 3 Row ID 37: Cycle ROOT STEP (0..4) ; [UI-v325]
    beq.w   .EditRootStep       ;same ; Dispatch ROOT STEP edit ; [UI-v325]
    cmpi.w  #38,d0                                      ;same ; Page 3 Row ID 38: LINK ROLE ; [LINK-v327]
    beq.w   .EditLinkRole                               ;same ; Dispatch LINK ROLE edit ; [LINK-v327]
    cmpi.w  #39,d0              ; Page 3 Row ID 39: Cycle PORT 1 MODE (0..2) ; [TAP-v334]
    beq.w   .EditPort1Mode      ; Dispatch PORT 1 MODE edit ; [TAP-v334]
    cmpi.w  #40,d0                                      ;same ; Page 3 Row ID 40: LINK SOURCE ; [TAP-v334]
    beq.w   .EditLinkSrc                                ;same ; Dispatch LINK SOURCE edit ; [TAP-v334]
    cmpi.w  #41,d0                                      ;same ; Secret Page 2 Row ID 41 ; [EGG-v338]
    beq.w   .EditMandoEgg                               ;same ; Dispatch secret toggle ; [EGG-v338]
    cmpi.w  #42,d0              ; Page 3 Row ID 42: Cycle EXP PORT LINK (0..2)        ; [EXP-v340]
    beq.w   .EditExpLink        ; Dispatch EXP PORT LINK edit                         ; [EXP-v340]
    cmpi.w  #43,d0              ; Page 2 Row ID 43: Cycle GM BANK (0..GM_TFI_BANKS)   ; [GM-v370]
    beq.w   .EditGmBank         ; Dispatch GM BANK edit                               ; [GM-v370]
    cmpi.w  #26,d0
    beq.w   .HsiResetAll
    cmpi.w  #27,d0
    beq.w   .HsiClose
    rts
.EditMidiMode:                      ; Cycle 0=SYNTH 14, 1=5-V POLY, 2=GM MULTI ; [GM-v322]
    add.w   d3,RAM_MIDI_MODE    ; Step MIDI MODE by -1 or +1 ; [GM-v322]
    bpl.w   .EmmMax             ; >= 0 -> check upper bound ; [GM-v322]
    move.w  #2,RAM_MIDI_MODE    ; Wrap below 0 -> 2 (GM MULTI) ; [GM-v322]
    bra.w   .EmmSync            ; Check if GM MULTI was selected ; [GM-v322]
.EmmMax:                        ; Upper bound check for MIDI MODE ; [GM-v322]
    cmpi.w  #3,RAM_MIDI_MODE    ; 3 modes total (0..2) ; [GM-v322]
    blt.w   .EmmSync            ; Valid 0..2 ; [GM-v322]
    clr.w   RAM_MIDI_MODE       ; Wrap above 2 -> 0 (SYNTH 14) ; [GM-v322]
.EmmSync:                       ; Sync 16-ch table when entering GM MULTI ; [GM-v322]
    cmpi.w  #2,RAM_MIDI_MODE    ; Entered GM MULTI (2)? ; [GM-v322]
    bne.w   .HsiRedraw          ; No -> redraw overlay ; [GM-v322]
    jsr     ResetGMChannelInsts ; Seed 16 channels with active patch ; [GM-v322]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [GM-v322]
.EditGmBank:                        ; Cycle RAM_GM_BANK_SEL (0..GM_TFI_BANKS)       ; [GM-v370]
    moveq   #GM_TFI_BANKS,d0    ; Check if any 128-patch GM .tfi packs exist          ; [GM-v370]
    beq.w   .HsiRefreshPort     ; None loaded -> keep 0 (WOPN 128)                    ; [GM-v370]
    addq.w  #5,d0               ; 0=WOPN, 1..N=Packs, N+1..N+4=Random modes!      ; [GM-v379]
    add.w   d3,RAM_GM_BANK_SEL  ; Step GM BANK by -1 or +1                            ; [GM-v370]
    bpl.w   .EgbMax             ; >= 0 -> check upper bound                           ; [GM-v370]
    subq.w  #1,d0               ; Wrap below 0 -> highest GM TFI bank                 ; [GM-v370]
    move.w  d0,RAM_GM_BANK_SEL  ; Save wrapped bank index                             ; [GM-v370]
    bra.w   .EgbSyncChs         ; Re-map 16 GM channels if RAM_GM_BANK_LIVE != 0      ; [GM-v377]
.EgbMax:                        ; Upper bound check                                   ; [GM-v370]
    cmp.w   RAM_GM_BANK_SEL,d0  ; Within 0..GM_TFI_BANKS?                             ; [GM-v370]
    bgt.w   .EgbSyncChs         ; Valid -> re-map 16 GM channels if enabled           ; [GM-v377]
    clr.w   RAM_GM_BANK_SEL     ; Wrap above max -> 0 (WOPN 128)                      ; [GM-v370]
.EgbSyncChs:                    ; Live-remap RAM_GM_CH_INST[0..15] to new GM BANK     ; [GM-v377]
    tst.w   RAM_GM_BANK_LIVE    ; Is mid-song GM BANK switching enabled (default 1)?  ; [GM-v377]
    beq.w   .HsiRedraw          ; 0 -> wait for next incoming $C0 Program Change      ; [GM-v377]
    move.w  RAM_GM_BANK_SEL,d1  ; Load active GM BANK (0=WOPN, 1..N=Packs, N+1=RND)   ; [GM-v378]
    cmpi.w  #GM_TFI_BANKS+2,d1  ; Is RANDOM CH (N+2) selected?                        ; [GM-v379]
    beq.w   .EgbRndCh           ; Roll one random GM bank per MIDI channel (0..15)!   ; [GM-v379]
    cmpi.w  #GM_TFI_BANKS+1,d1  ; Any other random mode (MIX / BAR / CHAOS)?          ; [GM-v379]
    bge.w   .HsiRedraw          ; Handled dynamically in ResolveMidiSlotInst!         ; [GM-v379]
    tst.w   d1                  ; 0 -> base slot 128 (WOPN)                           ; [GM-v378]
    beq.w   .EgbBase128         ; 0 -> base slot 128 (WOPN)                           ; [GM-v377]
    subq.w  #1,d1               ; Zero-base TFI/WOPN pack index (0..N-1)              ; [GM-v377]
    lsl.w   #7,d1               ; Multiply by 128 patches per bank                  ; [GM-v377]
    addi.w  #512,d1             ; Base slot 512 + bank*128                            ; [GM-v377]
    bra.w   .EgbApplyBase       ; Update all 16 channels                              ; [GM-v377]
.EgbBase128:                    ; Base slot 128 for WOPN (128)                        ; [GM-v377]
    move.w  #128,d1             ; Base slot 128                                       ; [GM-v377]
.EgbApplyBase:                  ; Rewrite RAM_GM_CH_INST[0..15]                       ; [GM-v377]
    lea     RAM_GM_CH_INST,a0   ; Point a0 to 16-word channel patch table             ; [GM-v377]
    moveq   #15,d2              ; 16 MIDI channels (dbf 15..0)                        ; [GM-v377]
.EgbChLp:                       ; Per-channel remap loop                              ; [GM-v377]
    move.w  (a0),d0             ; Read existing channel patch index                   ; [GM-v377]
    andi.w  #$007F,d0           ; Extract GM program number (0..127)                  ; [GM-v377]
    add.w   d1,d0               ; Map GM program (0..127) into new GM BANK!           ; [GM-v377]
    move.w  d0,(a0)+            ; Store updated patch index                           ; [GM-v377]
    dbf     d2,.EgbChLp         ; Next channel                                        ; [GM-v377]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay                             ; [GM-v377]
.EgbRndCh: lea RAM_GM_CH_INST,a0
    moveq   #15,d2
.EgbRcLp:  bsr RollRandomGmBank
    move.w  (a0),d0
    andi.w  #$007F,d0
    bsr     MapGmProgToBank
    move.w  d0,(a0)+
    dbf     d2,.EgbRcLp
    bra.w   .HsiRedraw
.EditGmPatchSrc:                    ; Cycle GM PATCH SRC (0..2) ; [GM-v322]
    add.w   d3,RAM_GM_PATCH_SRC ; Step GM PATCH SRC by -1 or +1 ; [GM-v322]
    bpl.w   .EgpsMax            ; >= 0 -> check upper bound ; [GM-v322]
    move.w  #2,RAM_GM_PATCH_SRC ; Wrap below 0 -> 2 (PANEL LOCK) ; [GM-v322]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [GM-v322]
.EgpsMax:                       ; Upper bound check for GM PATCH SRC ; [GM-v322]
    cmpi.w  #3,RAM_GM_PATCH_SRC ; 3 options total (0..2) ; [GM-v322]
    blt.w   .HsiRedraw          ; Valid 0..2 ; [GM-v322]
    clr.w   RAM_GM_PATCH_SRC    ; Wrap above 2 -> 0 (AUTO) ; [GM-v322]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [GM-v322]
.EditGmDrumsCh10:                   ; Cycle GM DRUMS CH10 (0..2) ; [GM-v322]
    add.w   d3,RAM_GM_DRUMS_CH10; Step GM DRUMS CH10 by -1 or +1 ; [GM-v322]
    bpl.w   .EgdcMax            ; >= 0 -> check upper bound ; [GM-v322]
    move.w  #2,RAM_GM_DRUMS_CH10; Wrap below 0 -> 2 (DRUMS ONLY) ; [GM-v322]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [GM-v322]
.EgdcMax:                       ; Upper bound check for GM DRUMS CH10 ; [GM-v322]
    cmpi.w  #3,RAM_GM_DRUMS_CH10; 3 options total (0..2) ; [GM-v322]
    blt.w   .HsiRedraw          ; Valid 0..2 ; [GM-v322]
    clr.w   RAM_GM_DRUMS_CH10   ; Wrap above 2 -> 0 (ON 808/PSG) ; [GM-v322]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [GM-v322]
.EditGmVelocity:                    ; Toggle MIDI VELOCITY (0=ON, 1=OFF) ; [GM-v322]
    eori.w  #1,RAM_GM_VELOCITY  ; Flip 0 <-> 1 ; [GM-v322]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [GM-v322]
.EditGmCcMix:                       ; Toggle GM CC7/CC10 (0=ON, 1=OFF) ; [GM-v324]
    eori.w  #1,RAM_GM_CC_MIX    ; Flip 0 <-> 1 ; [GM-v324]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [GM-v324]
.EditPort1Mode:                     ; Cycle RAM_PORT1_MODE (0..2) ; [TAP-v334]
    add.w   d3,RAM_PORT1_MODE   ; Step PORT 1 MODE by -1 or +1 ; [TAP-v334]
    bpl.w   .Ep1Max             ; >= 0 -> check upper bound ; [TAP-v334]
    move.w  #2,RAM_PORT1_MODE   ; Wrap below 0 -> 2 (TEAM PLAYER) ; [TAP-v334]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [TAP-v334]
.Ep1Max:                        ; Upper bound check for PORT 1 MODE ; [TAP-v334]
    cmpi.w  #3,RAM_PORT1_MODE   ; 3 modes total (0..2) ; [TAP-v334]
    blt.w   .HsiRedraw          ; Valid 0..2 ; [TAP-v334]
    clr.w   RAM_PORT1_MODE      ; Wrap above 2 -> 0 (AUTO TAP) ; [TAP-v334]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [TAP-v334]
.EditLinkSrc:                       ; Cycle RAM_LINK_SRC (0..2) ; [TAP-v334]
    add.w   d3,RAM_LINK_SRC     ; Step LINK SOURCE by -1 or +1 ; [TAP-v334]
    bpl.w   .Els2Max            ; >= 0 -> check upper bound ; [TAP-v334]
    move.w  #2,RAM_LINK_SRC     ; Wrap below 0 -> 2 (PAD ONLY) ; [TAP-v334]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [TAP-v334]
.Els2Max:                       ; Upper bound check for LINK SOURCE ; [TAP-v334]
    cmpi.w  #3,RAM_LINK_SRC     ; 3 modes total (0..2) ; [TAP-v334]
    blt.w   .HsiRedraw          ; Valid 0..2 ; [TAP-v334]
    clr.w   RAM_LINK_SRC        ; Wrap above 2 -> 0 (MIDI ONLY) ; [TAP-v334]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [TAP-v334]
.EditExpLink:                       ; Cycle RAM_EXP_LINK_ON (0=OFF,1=LATCH,2=BUS HOLD)  ; [EXP-v340]
    add.w   d3,RAM_EXP_LINK_ON  ; Step EXP PORT LINK by -1 or +1                      ; [EXP-v340]
    bpl.w   .EelMax             ; >= 0 -> check upper bound                           ; [EXP-v340]
    move.w  #2,RAM_EXP_LINK_ON  ; Wrap below 0 -> 2 (BUS HOLD YM)                     ; [EXP-v340]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay                             ; [EXP-v340]
.EelMax:                        ; Upper bound check (3 modes: 0..2)                   ; [EXP-v340]
    cmpi.w  #3,RAM_EXP_LINK_ON  ; Within 0..2?                                        ; [EXP-v340]
    blt.w   .HsiRedraw          ; Valid 0..2                                          ; [EXP-v340]
    clr.w   RAM_EXP_LINK_ON     ; Wrap above 2 -> 0 (OFF DEFAULT)                     ; [EXP-v340]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay                             ; [EXP-v340]
.EditMandoEgg:                                          ;same ; Cycle RAM_MANDOLIN_XYZ ; [EGG-v339]
    add.w   d3,RAM_MANDOLIN_XYZ ; Step secret tier by -1 or +1 ; [EGG-v339]
    bpl.w   .EmeMax             ; >= 0 -> check upper bound ; [EGG-v339]
    move.w  #3,RAM_MANDOLIN_XYZ ; Wrap below 0 -> 3 ([-]) ; [EGG-v339]
    bra.w   .EmeClr             ; Reset timer & redraw ; [EGG-v339]
.EmeMax:                        ; Upper bound check (4 tiers: 0..3) ; [EGG-v339]
    cmpi.w  #4,RAM_MANDOLIN_XYZ ; Within 0..3? ; [EGG-v339]
    blt.w   .EmeClr             ; Valid 0..3 ; [EGG-v339]
    clr.w   RAM_MANDOLIN_XYZ    ; Wrap above 3 -> 0 ([ ]) ; [EGG-v339]
.EmeClr:                        ; Reset mandolin timer on mode change ; [EGG-v339]
    clr.w   RAM_MANDO_TMR       ; Zero timer ; [EGG-v339]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [EGG-v339]
.EditRootStep:                                          ;same ; Cycle RAM_ROOT_STEP ; [UI-v325]
    add.w   d3,RAM_ROOT_STEP    ; Step ROOT STEP by -1 or +1 ; [UI-v325]
    bpl.w   .ErsMax             ; >= 0 -> check upper bound ; [UI-v325]
    move.w  #4,RAM_ROOT_STEP    ; Wrap below 0 -> 4 (BOTH FOURTHS) ; [UI-v325]
    bra.w   .HsiRedraw          ; Redraw Settings Overlay ; [UI-v325]
.ErsMax:                        ; Upper bound check for ROOT STEP ; [UI-v325]
    cmpi.w  #5,RAM_ROOT_STEP    ; 5 modes total (0..4) ; [UI-v325]
    blt.w   .HsiRedraw          ; Valid 0..4 ; [UI-v325]
    clr.w   RAM_ROOT_STEP       ;same ; Wrap above 4 -> 0 (DEFAULT 6/1) ; [UI-v325]
    bra.w   .HsiRedraw          ;same ; Redraw Settings Overlay ; [UI-v325]
.EditLinkRole:                      ; Cycle RAM_LINK_ROLE (0..3) ; [LINK-v328]
    add.w   d3,RAM_LINK_ROLE    ; Step LINK ROLE by -1 or +1 ; [LINK-v328]
    bpl.w   .ElrMax             ; >= 0 -> check upper bound ; [LINK-v328]
    move.w  #3,RAM_LINK_ROLE    ; Wrap below 0 -> 3 (SLAVE RX) ; [LINK-v328]
    bra.w   .ElrSync            ; Sync Port 2 & Slave defaults ; [LINK-v328]
.ElrMax:                        ; Upper bound check for LINK ROLE ; [LINK-v328]
    cmpi.w  #4,RAM_LINK_ROLE    ; 4 roles total (0..3) ; [LINK-v328]
    blt.w   .ElrSync            ; Valid 0..3 ; [LINK-v328]
    clr.w   RAM_LINK_ROLE       ; Wrap above 3 -> 0 (OFF SOLO) ; [LINK-v328]
.ElrSync:                       ; Reset Link FIFOs & Port 2 direction ; [LINK-v328]
    jsr     InitDualLinkFIFOs   ; Clear TX/RX buffers & Slave note table ; [LINK-v328]
    tst.w   RAM_LINK_ROLE       ; Returned to OFF (SOLO)? ; [LINK-v328]
    bne.w   .ElrSetSerPort      ; Active Link -> set Port 2 Pin 0 TX / Pin 1 RX ; [LINK-v328]
    move.b  #$40,IO_CTRL2       ; Restore standard Sega 6-button TH output ($40) ; [LINK-v328]
    move.b  #$40,IO_DATA2       ; Restore standard TH idle high ; [LINK-v328]
    bra.w   .HsiFullRedraw      ; Redraw HUD & Settings Overlay ; [LINK-v328]
.ElrSetSerPort:                 ; Keep standard Port 2 TH until serial TX/RX fires ; [LINK-v337]
    move.b  #$40,IO_CTRL2       ; Keep standard TH output ($40) when idle ; [LINK-v337]
    move.b  #$40,IO_DATA2       ; Keep TH idle High (prevents P2:01-00 OCT jump!) ; [LINK-v337]
    cmpi.w  #3,RAM_LINK_ROLE    ; Entered SLAVE (RX) mode? ; [LINK-v328]
    bne.w   .HsiFullRedraw      ; No -> redraw HUD & Settings Overlay ; [LINK-v328]
    tst.w   RAM_MIDI_MODE       ; If Slave was in SYNTH (14), switch to 5-V POLY ; [LINK-v328]
    bne.w   .HsiFullRedraw      ; Already 5-V POLY or GM MULTI -> keep ; [LINK-v328]
    move.w  #1,RAM_MIDI_MODE    ; Auto-set Slave to 5-VOICE POLY expander ; [LINK-v328]
    bra.w   .HsiFullRedraw      ; Redraw HUD & Settings Overlay ; [LINK-v328]
.EditMidiKeys:                      ; ADDED FOR MIDI (v292): 0=CHROM..3=CHR-DEG
    add.w   d3,RAM_MIDI_KEYS
    andi.w  #3,RAM_MIDI_KEYS
    bra.w   .HsiRedraw
.EditPort2Mode:                     ; ADDED FOR MIDI (v292): 0=AUTO, 1=PAD ONLY, 2=MIDI LOCK
    add.w   d3,RAM_PORT2_MODE
    bpl.w   .Ep2Max
    move.w  #2,RAM_PORT2_MODE
    bra.w   .Ep2Sync
.Ep2Max:
    cmpi.w  #3,RAM_PORT2_MODE
    blt.w   .Ep2Sync
    clr.w   RAM_PORT2_MODE
.Ep2Sync:
    clr.w   RAM_PORT2_MIDI
    bra.w   .HsiRedraw
.EditMidiSustain:                   ; Cycle RAM_MIDI_SUSTAIN across 0..6 modes ; [MIDI-v312]
    add.w   d3,RAM_MIDI_SUSTAIN ; Step sustain mode by d3 (-1 Left, +1 Right)
    bpl.w   .EmsMax             ; >= 0 -> check upper bound 7
    move.w  #6,RAM_MIDI_SUSTAIN ; Wrap below 0 -> 6 (1-CHORD LATCH)
    bra.w   .HsiFullRedraw      ; Update Plane A S:LTCH badge & menu immediately
.EmsMax:
    cmpi.w  #7,RAM_MIDI_SUSTAIN ; 7 total modes (0..6)
    blt.w   .EmsChkOff          ; Within 0..6 -> flush if switched to 0 (OFF)
    clr.w   RAM_MIDI_SUSTAIN    ; Wrap above 6 -> 0 (OFF)
.EmsChkOff:
    tst.w   RAM_MIDI_SUSTAIN    ; Switched to 0 (OFF)?
    bne.w   .HsiFullRedraw      ; Non-zero -> update Plane A [SUS] badge & menu
    jsr     FlushMidiSustain    ; Switched to OFF -> release any latched unheld notes
    bra.w   .HsiFullRedraw      ; Update Plane A [SUS] badge & menu
.EditMidiChan:                      ; Cycle RAM_MIDI_CHAN across 0 (OMNI) and 1..16 (CH 01..16)
    add.w   d3,RAM_MIDI_CHAN    ; Step channel filter by d3 (-1 Left, +1 Right)
    bpl.w   .EmcMax             ; >= 0 -> check upper bound 17
    move.w  #16,RAM_MIDI_CHAN   ; Wrap below 0 (OMNI) -> 16 (CH 16)
    bra.w   .HsiRedraw          ; Redraw Settings Overlay
.EmcMax:
    cmpi.w  #17,RAM_MIDI_CHAN   ; 17 total options (0=OMNI, 1..16=CH 01..16)
    blt.w   .HsiRedraw          ; Within 0..16 -> redraw Settings Overlay
    clr.w   RAM_MIDI_CHAN       ; Wrap above 16 -> 0 (ALL (OMNI))
    bra.w   .HsiRedraw          ; Redraw Settings Overlay
.EditLatchCap:                      ; Toggle RAM_LATCH_CAP ($FF01A8): 1=12S, 0=INFINITE
    eori.w  #1,RAM_LATCH_CAP
    bra.w   .HsiRedraw
.EditSusHudVis:                     ; Cycle RAM_SUS_HUD_VIS ($FF01AA): 0..2
    add.w   d3,RAM_SUS_HUD_VIS
    bpl.w   .EshvMax
    move.w  #2,RAM_SUS_HUD_VIS
    bra.w   .HsiFullRedraw
.EshvMax:
    cmpi.w  #3,RAM_SUS_HUD_VIS
    blt.w   .HsiFullRedraw
    clr.w   RAM_SUS_HUD_VIS
    bra.w   .HsiFullRedraw
.EditNutColor:                      ; Cycle RAM_NUT_PRESET (0..6) & update CRAM $C010
    add.w   d3,RAM_NUT_PRESET   ; Step preset index by d3 (-1 Left, +1 Right)
    bpl.w   .EncMax             ; >= 0 -> check upper bound 7
    move.w  #6,RAM_NUT_PRESET   ; Wrap below 0 -> 6 (EMERALD)
    bra.w   .EncApply           ; Apply CRAM color
.EncMax:
    cmpi.w  #7,RAM_NUT_PRESET   ; 7 presets total (0..6)
    blt.w   .EncApply           ; Within 0..6 -> apply CRAM color
    clr.w   RAM_NUT_PRESET      ; Wrap above 6 -> 0 (GREY)
.EncApply:
    move.w  RAM_NUT_PRESET,d0   ; Load preset index (0..6)
    add.w   d0,d0               ; Word byte offset (d0 * 2)
    lea     NutColorPresets,a0  ; Point a0 to 7-word CRAM 0BGR color table
    move.w  (a0,d0.w),d1        ; Read selected 12-bit CRAM 0BGR color
    move.w  d1,RAM_NUT_COLOR    ; Store selected nut color in $FF0142
    move.l  #$C0100000,VDP_CTRL ; Target CRAM Pal 0 Color 8 ($C010) directly
    move.w  d1,VDP_DATA         ; Update nut color without disturbing scale colors $C006..$C00A
    bra.w   .HsiRedraw          ; Redraw Settings Overlay
.EditColorTheme:
    add.w   d3,RAM_PAL_IDX
    bpl.w   .EctMax
    move.w  #4,RAM_PAL_IDX
    bra.w   .EctApply
.EctMax:
    cmpi.w  #5,RAM_PAL_IDX
    blt.w   .EctApply
    clr.w   RAM_PAL_IDX
.EctApply:
    jsr     ApplyPalette
    bra.w   .HsiFullRedraw
.EditScaleOrder:
    add.w   d3,RAM_SCALE_ORDER
    bpl.w   .EsoMax
    move.w  #3,RAM_SCALE_ORDER
    bra.w   .HsiRedraw
.EsoMax:
    cmpi.w  #4,RAM_SCALE_ORDER
    blt.w   .HsiRedraw
    clr.w   RAM_SCALE_ORDER
    bra.w   .HsiRedraw
.EditVoiceDetune:
    add.w   d3,RAM_VOICE_DETUNE
    bpl.w   .EvdMax
    move.w  #8,RAM_VOICE_DETUNE
    bra.w   .HsiRedraw
.EvdMax:
    cmpi.w  #9,RAM_VOICE_DETUNE
    blt.w   .HsiRedraw
    clr.w   RAM_VOICE_DETUNE
    bra.w   .HsiRedraw
.EditAutoVib:
    add.w   d3,RAM_AUTO_VIB
    bpl.w   .EavMax
    move.w  #8,RAM_AUTO_VIB
    bra.w   .EavApply
.EavMax:
    cmpi.w  #9,RAM_AUTO_VIB
    blt.w   .EavApply
    clr.w   RAM_AUTO_VIB
.EavApply:
    jsr     ApplyGlobalLFO
    bra.w   .HsiRedraw
.EditP1ABC:
    eori.w  #1,RAM_P1_ABC_NOTES
    bra.w   .HsiRedraw
.EditGtrWarp:
    add.w   d3,RAM_GTR_WARP
    andi.w  #3,RAM_GTR_WARP
    bra.w   .HsiRedraw
.EditPnoWarp:
    add.w   d3,RAM_PNO_WARP
    andi.w  #3,RAM_PNO_WARP
    bra.w   .HsiRedraw
.EditExtInst:
    moveq   #HAS_EXT_INST,d0
    beq.w   .HsiRefreshPort
    eori.w  #1,RAM_EXT_INST_ON
    bne.w   .HsiRedraw
    cmpi.w  #128,RAM_GTR_INST
    blt.w   .EeiPno
    clr.w   RAM_GTR_INST
.EeiPno:
    cmpi.w  #128,RAM_PNO_INST
    blt.w   .EeiCur
    move.w  #1,RAM_PNO_INST
.EeiCur:
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL Clamp 32-bit RAM_PCM_WAV_L when EXT INST OFF  ; [EXP-SSF2-v399]
    cmpi.l  #17,RAM_PCM_WAV_L   ;EXPERIMENTAL Within built-in WAV 00..16?                   ; [EXP-SSF2-v399]
    blt.w   .EeiPcmCur          ;EXPERIMENTAL Yes -> keep                                   ; [EXP-SSF2-v399]
    clr.l   RAM_PCM_WAV_L       ;EXPERIMENTAL Reset 32-bit wave index to WAV 00000          ; [EXP-SSF2-v399]
    clr.w   RAM_PCM_WAV         ;EXPERIMENTAL Reset 16-bit mirror to WAV 00                 ; [EXP-SSF2-v399]
    else                        ; Standard <=32MB 16-bit wave clamp
    cmpi.w  #17,RAM_PCM_WAV     ; Clamp RAM_PCM_WAV to <= 16 when EXT INST turns OFF  ; [WAV-v389]
    blt.w   .EeiPcmCur          ; Within 0..16 -> keep                                ; [WAV-v389]
    clr.w   RAM_PCM_WAV         ; Reset saved [PCM] wave to WAV 00                    ; [WAV-v389]
    endc                        ;EXPERIMENTAL End >32MB vs <=32MB EXT INST OFF clamp        ; [EXP-SSF2-v399]
.EeiPcmCur:                     ; Check active HUD slot                               ; [WAV-v389]
    cmpi.w  #2,RAM_MODE         ; Is active slot [PCM]?                               ; [WAV-v389]
    bne.w   .EeiFmCur           ; No -> check FM active patch                         ; [WAV-v389]
    cmpi.w  #17,RAM_INST_IDX    ; Active [PCM] wave >= 17?                            ; [WAV-v389]
    blt.w   .HsiFullRedraw      ; Within 0..16 -> keep                                ; [WAV-v389]
    clr.w   RAM_INST_IDX        ; Clamp active [PCM] wave to WAV 00                   ; [WAV-v389]
    bra.w   .HsiFullRedraw      ; Redraw HUD & overlay                                ; [WAV-v389]
.EeiFmCur:                      ; Active slot is [GTR] or [PNO]                       ; [WAV-v389]
    cmpi.w  #128,RAM_INST_IDX
    blt.w   .HsiFullRedraw
    clr.w   RAM_INST_IDX
    bra.w   .HsiFullRedraw
.EditNutStyle:
    ; Cycle RAM_NUT_STYLE ($FF0140) across 0=NONE, 1=SIDES ONLY, 2=ACROSS ONLY, 3=SIDES+ACROSS
    add.w   d3,RAM_NUT_STYLE
    bpl.w   .EnsMax
    move.w  #3,RAM_NUT_STYLE        ; Wrap below 0 -> 3 (SIDES+ACROSS)
    bra.w   .EnsRedraw
.EnsMax:
    cmpi.w  #4,RAM_NUT_STYLE
    blt.w   .EnsRedraw
    clr.w   RAM_NUT_STYLE           ; Wrap above 3 -> 0 (NONE)
.EnsRedraw:
    jsr     DrawScreen              ; Redraw strip & overlay immediately so nut change is visible live
    rts
.HsiResetAll:
    ; Row 15: RESET ALL restores factory defaults including EQUAL 12-TET & SIDES+ACROSS grey nut bar
    clr.w   RAM_HARM_INT
    move.w  #1,RAM_ROOT_HILITE
    clr.w   RAM_PCM_DLY_MODE
    clr.w   RAM_PCM_NOTE_PRIO
    move.w  #1,RAM_PAL_TEMPO_FIX
    clr.w   RAM_RING_CHIME
    move.w  #2,RAM_LFO_SPEED
    jsr     ApplyGlobalLFO
    clr.w   RAM_ARP_DIR
    clr.w   RAM_ARP_PING
    clr.w   RAM_STEREO_MODE
    clr.w   RAM_PAN_FLIP
    clr.w   RAM_TEMPERAMENT
    clr.w   RAM_TEMP_ROT
    clr.w   RAM_VIS_STYLE
    move.w  #3,RAM_NUT_STYLE      ; Restore default nut bar = 3 (SIDES+ACROSS)
    clr.w   RAM_NUT_PRESET      ; Restore default nut color preset = 0 (GREY)
    move.w  #$0AAA,RAM_NUT_COLOR  ; Restore default nut bar color = $0AAA grey
    clr.w   RAM_P1_ABC_NOTES    ; Restore default P1 A/B/C = 0 (CONTROL)
    clr.w   RAM_EXT_INST_ON     ; Restore default EXT INST = 0 (OFF)
    clr.w   RAM_GTR_WARP        ; Restore default GTR WARP = 0 (OFF / NORMAL)
    clr.w   RAM_PNO_WARP        ; Restore default PNO WARP = 0 (OFF / NORMAL)
    clr.w   RAM_AUTO_VIB        ; Restore default AUTO VIBRATO = 0 (OFF / WHAMMY)
    clr.w   RAM_VOICE_DETUNE    ; Restore default VOICE DETUNE = 0 (OFF)
    clr.w   RAM_PAL_IDX         ; DrawScreen skips Palettes, so reload CRAM here
    jsr     ApplyPalette
    clr.w   RAM_SCALE_ORDER     ; Restore default SCALE ORDER = 0 (BURIED MID)
    move.w  #$5A3C,RAM_RND_SEED ; Restore default LCG seed for RANDOM (60)
    clr.w   RAM_MIDI_MODE       ; ADDED FOR MIDI (v292)
    clr.w   RAM_MIDI_KEYS       ; ADDED FOR MIDI (v292)
    clr.w   RAM_PORT2_MODE      ; ADDED FOR MIDI (v292)
    clr.w   RAM_PORT2_MIDI      ; ADDED FOR MIDI (v292)
    clr.w   RAM_MIDI_SUSTAIN    ; Reset CC 64 Sustain Hold to OFF ; [MIDI-v302]
    clr.w   RAM_MIDI_HELD       ; Clear physical held-key mask     ; [MIDI-v302]
    clr.w   RAM_MIDI_CHAN       ; Reset MIDI CHAN to 0 (ALL/OMNI)  ; [MIDI-v308]
    move.w  #1,RAM_LATCH_CAP    ; Restore 1-CHORD LATCH cap = 1 (12s); [MIDI-v316]
    move.w  #1,RAM_SUS_HUD_VIS  ; Restore SUS HUD mode = 1 (AUTO-MIDI); [UI-v320]
    clr.w   RAM_GM_PATCH_SRC    ; Reset GM PATCH SRC = 0 (AUTO WOPN/CC0)         ; [GM-v322]
    clr.w   RAM_GM_DRUMS_CH10   ; Reset GM DRUMS CH10 = 0 (ON 808/PSG)           ; [GM-v322]
    clr.w   RAM_GM_VELOCITY     ; Reset MIDI VELOCITY = 0 (ON DYNAMIC)           ; [GM-v322]
    clr.w   RAM_GM_CC_MIX       ; Reset GM CC7/CC10 = 0 (ON VOL+PAN)             ; [GM-v324]
    clr.w   RAM_ROOT_STEP       ; Reset ROOT STEP = 0 (DEFAULT 6/1)              ; [UI-v325]
    clr.w   RAM_LINK_ROLE       ; Reset LINK ROLE = 0 (OFF SOLO)                 ; [LINK-v327]
    clr.w   RAM_PORT1_MODE      ; Reset PORT 1 MODE = 0 (AUTO TAP)             ; [TAP-v334]
    clr.w   RAM_LINK_SRC        ; Reset LINK SOURCE = 0 (MIDI ONLY)            ; [TAP-v334]
    clr.w   RAM_MANDOLIN_XYZ                            ;same ; Reset secret toggle ; [EGG-v338]
    clr.w   RAM_EXP_LINK_ON     ; Reset EXP PORT LINK = 0 (OFF DEFAULT)         ; [EXP-v340]
    clr.w   RAM_GM_BANK_SEL     ; Reset GM BANK = 0 (WOPN 128)                  ; [GM-v370]
    move.w  #1,RAM_GM_BANK_LIVE ; Reset mid-song GM BANK remap = 1 (ENABLED)    ; [GM-v377]
    jsr     InitDualLinkFIFOs   ; Reset Link TX/RX FIFOs & Slave note table      ; [LINK-v327]
    jsr     ResetGMChannelInsts ; Reset 16-ch GM patch/vol/pan tables            ; [GM-v324]
    clr.w   RAM_MENU_PAGE       ; Reset to Page 1
    ; WHY CLAMP >= 128 ON RESET: Turning EXT INST off hides INST 128..255 from A+L/R,
    ; so active slot indices >= 128 must clamp back to default CC0 patches (0 / 1).
    cmpi.w  #128,RAM_GTR_INST
    blt.w   .RstExtPno
    clr.w   RAM_GTR_INST
.RstExtPno:
    cmpi.w  #128,RAM_PNO_INST
    blt.w   .RstExtCur
    move.w  #1,RAM_PNO_INST
.RstExtCur:
    cmpi.w  #2,RAM_MODE
    beq.w   .RstExtDone
    cmpi.w  #128,RAM_INST_IDX
    blt.w   .RstExtDone
    clr.w   RAM_INST_IDX
.RstExtDone:
    jsr     RebuildRotatedFNum
    move.w  #206,RAM_PCM_TUNE_K
    tst.w   RAM_IS_PAL
    beq.w   .HsiFullRedraw
    move.w  #208,RAM_PCM_TUNE_K
    bra.w   .HsiFullRedraw
.EditHarm:
    add.w   d3,RAM_HARM_INT
    bpl.w   .EhMax
    move.w  #4,RAM_HARM_INT
    bra.w   .HsiRedraw
.EhMax:
    cmpi.w  #5,RAM_HARM_INT
    blt.w   .HsiRedraw
    clr.w   RAM_HARM_INT
    bra.w   .HsiRedraw
.EditRoot:
    add.w   d3,RAM_ROOT_HILITE
    bpl.w   .ErMax
    move.w  #2,RAM_ROOT_HILITE
    bra.w   .HsiFullRedraw
.ErMax:
    cmpi.w  #3,RAM_ROOT_HILITE
    blt.w   .HsiFullRedraw
    clr.w   RAM_ROOT_HILITE
    bra.w   .HsiFullRedraw
.EditPcmDly:
    add.w   d3,RAM_PCM_DLY_MODE
    bpl.w   .EpdMax
    move.w  #2,RAM_PCM_DLY_MODE
    bra.w   .HsiRedraw
.EpdMax:
    cmpi.w  #3,RAM_PCM_DLY_MODE
    blt.w   .HsiRedraw
    clr.w   RAM_PCM_DLY_MODE
    bra.w   .HsiRedraw
.EditPcmPrio:
    add.w   d3,RAM_PCM_NOTE_PRIO
    bpl.w   .EppMax
    move.w  #3,RAM_PCM_NOTE_PRIO
    bra.w   .HsiRedraw
.EppMax:
    cmpi.w  #4,RAM_PCM_NOTE_PRIO
    blt.w   .HsiRedraw
    clr.w   RAM_PCM_NOTE_PRIO
    bra.w   .HsiRedraw
.EditTuneK:
    add.w   d3,RAM_PCM_TUNE_K
    cmpi.w  #190,RAM_PCM_TUNE_K
    bge.w   .EtkHi
    move.w  #190,RAM_PCM_TUNE_K
.EtkHi:
    cmpi.w  #230,RAM_PCM_TUNE_K
    ble.w   .EtkSync
    move.w  #230,RAM_PCM_TUNE_K
.EtkSync:
    jsr     RefreshPCMPitch
    bra.w   .HsiRedraw
.EditPalFix:
    eori.w  #1,RAM_PAL_TEMPO_FIX
    bra.w   .HsiRedraw
.EditRingChime:
    add.w   d3,RAM_RING_CHIME
    bpl.w   .ErcMax
    move.w  #2,RAM_RING_CHIME
    bra.w   .ErcPlay
.ErcMax:
    cmpi.w  #3,RAM_RING_CHIME
    blt.w   .ErcPlay
    clr.w   RAM_RING_CHIME
.ErcPlay:
    jsr     PlayRingChimeIfOn
    bra.w   .HsiRedraw
.EditLfoSpeed:
    add.w   d3,RAM_LFO_SPEED
    bpl.w   .ElsMax
    move.w  #4,RAM_LFO_SPEED
    bra.w   .ElsApply
.ElsMax:
    cmpi.w  #5,RAM_LFO_SPEED
    blt.w   .ElsApply
    clr.w   RAM_LFO_SPEED
.ElsApply:
    jsr     ApplyGlobalLFO
    bra.w   .HsiRedraw
.EditArpDir:
    add.w   d3,RAM_ARP_DIR
    bpl.w   .EadMax
    move.w  #2,RAM_ARP_DIR
    bra.w   .EadClr
.EadMax:
    cmpi.w  #3,RAM_ARP_DIR
    blt.w   .EadClr
    clr.w   RAM_ARP_DIR
.EadClr:
    clr.w   RAM_ARP_PING
    bra.w   .HsiRedraw
.EditStereoMode:                  ; Cycle STEREO PAN across 0..4 (NORM..PIANO 88(1-V))
    add.w   d3,RAM_STEREO_MODE
    bpl.w   .EsmMax
    move.w  #4,RAM_STEREO_MODE    ; Wrap below 0 -> Mode 4 (PIANO 88(1-V))
    bra.w   .HsiRedraw
.EsmMax:
    cmpi.w  #5,RAM_STEREO_MODE    ; 5 stereo modes total (0..4), wrap 5 -> 0
    blt.w   .HsiRedraw
    clr.w   RAM_STEREO_MODE
    bra.w   .HsiRedraw
.EditTemperament:
    ; Toggle 0=EQUAL 12-TET <-> 1=RAMEAU 1726 (or custom .scl), rebuild RAM_ROT_FNUM & refresh
    eori.w  #1,RAM_TEMPERAMENT
    jsr     RebuildRotatedFNum  ; 32-bit jsr (crosses >32KB PCMWaveBank boundary)
    jsr     UpdateLivePSGLayer
    jsr     RefreshPCMPitch
    jsr     DrawScreen
    rts
.EditTempRot:
    eori.w  #1,RAM_TEMP_ROT
    jsr     RebuildRotatedFNum  ; 32-bit jsr (crosses >32KB PCMWaveBank boundary)
    jsr     UpdateLivePSGLayer
    jsr     RefreshPCMPitch
    bra.w   .HsiRedraw
.EditMenuAAct:
    eori.w  #1,RAM_MENU_A_ACT
    bra.w   .HsiRedraw
.EditVisStyle:
    add.w   d3,RAM_VIS_STYLE
    bpl.w   .EvsMax
    move.w  #3,RAM_VIS_STYLE
    bra.w   .EvsRedraw
.EvsMax:
    cmpi.w  #4,RAM_VIS_STYLE
    blt.w   .EvsRedraw
    clr.w   RAM_VIS_STYLE
.EvsRedraw:
    jsr     DrawScreen
    rts
.HsiFullRedraw:
    jsr     DrawScreen
    rts
.HsiRedraw:
    jsr     DrawSettingsOverlay
    rts
.HsiRefreshPort:
    tst.w   RAM_PAD_NEW
    bne.w   .HsiRedraw
    tst.w   RAM_PAD1_6NEW
    bne.w   .HsiRedraw
    tst.w   RAM_PAD2_NEW
    bne.w   .HsiRedraw
    tst.w   RAM_PAD2_6NEW
    bne.w   .HsiRedraw
    rts
.HsiClose:
    clr.w   RAM_MENU_OPEN
    jsr     ApplyPalette
    jsr     ClearPlaneB
    jmp     DrawScreen              ; Reload ScaleColors ($C006..$C00A) on exit!    ; [INST-v363]
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL 32-bit PCM wave stepper for >32MB SSF2 builds ; [EXP-SSF2-v399]
ExpStepPcmWave32:               ;EXPERIMENTAL Step RAM_PCM_WAV_L d6 times by d3 (-1/+1)     ; [EXP-SSF2-v399]
    move.l  RAM_PCM_WAV_L,d0    ;EXPERIMENTAL Load current 32-bit PCM wave index            ; [EXP-SSF2-v399]
    move.l  #16,d1              ;EXPERIMENTAL Built-in CC0 max = 16                         ; [EXP-SSF2-v399]
    tst.w   RAM_EXT_INST_ON     ;EXPERIMENTAL Is EXT INST enabled?                          ; [EXP-SSF2-v399]
    beq.w   .EspwMaxOK          ;EXPERIMENTAL Off -> keep max 16                            ; [EXP-SSF2-v399]
    move.l  #PCM_WAV_MAX,d1     ;EXPERIMENTAL On -> full 32-bit PCM_WAV_MAX (up to 127,487) ; [EXP-SSF2-v399]
.EspwMaxOK:                     ;EXPERIMENTAL Step loop                                     ; [EXP-SSF2-v399]
    move.w  d3,d2               ;EXPERIMENTAL Copy signed step (-1 or +1)                   ; [EXP-SSF2-v399]
    ext.l   d2                  ;EXPERIMENTAL Sign-extend step to 32 bits                   ; [EXP-SSF2-v399]
.EspwLp:                        ;EXPERIMENTAL Per-step loop                                 ; [EXP-SSF2-v399]
    subq.w  #1,d6               ;EXPERIMENTAL Decrement remaining step count                ; [EXP-SSF2-v399]
    bmi.w   .EspwSave           ;EXPERIMENTAL Done stepping -> save 32-bit wave index       ; [EXP-SSF2-v399]
    add.l   d2,d0               ;EXPERIMENTAL Advance 32-bit wave index                     ; [EXP-SSF2-v399]
    bpl.w   .EspwChkHi          ;EXPERIMENTAL >= 0 -> check upper bound                     ; [EXP-SSF2-v399]
    move.l  d1,d0               ;EXPERIMENTAL Wrap below 0 -> active max                    ; [EXP-SSF2-v399]
    bra.w   .EspwLp             ;EXPERIMENTAL Next step                                     ; [EXP-SSF2-v399]
.EspwChkHi:                     ;EXPERIMENTAL Check upper bound                             ; [EXP-SSF2-v399]
    cmp.l   d1,d0               ;EXPERIMENTAL Within 0..active max?                         ; [EXP-SSF2-v399]
    ble.w   .EspwLp             ;EXPERIMENTAL Valid -> next step                            ; [EXP-SSF2-v399]
    clr.l   d0                  ;EXPERIMENTAL Wrap past active max -> 0                     ; [EXP-SSF2-v399]
    bra.w   .EspwLp             ;EXPERIMENTAL Next step                                     ; [EXP-SSF2-v399]
.EspwSave:                      ;EXPERIMENTAL Store updated 32-bit wave & sync 16-bit mirror; [EXP-SSF2-v399]
    move.l  d0,RAM_PCM_WAV_L    ;EXPERIMENTAL Store 32-bit wave index                       ; [EXP-SSF2-v399]
    move.w  d0,RAM_PCM_WAV      ;EXPERIMENTAL Mirror low word to RAM_PCM_WAV                ; [EXP-SSF2-v399]
    cmpi.w  #2,RAM_MODE         ;EXPERIMENTAL Is active HUD slot currently [PCM] (2)?       ; [EXP-SSF2-v399]
    bne.w   .EspwRet            ;EXPERIMENTAL No -> done                                    ; [EXP-SSF2-v399]
    move.w  d0,RAM_INST_IDX     ;EXPERIMENTAL Sync RAM_INST_IDX low word                    ; [EXP-SSF2-v399]
.EspwRet:                       ;EXPERIMENTAL Return from ExpStepPcmWave32                  ; [EXP-SSF2-v399]
    rts                         ;EXPERIMENTAL Return to caller                              ; [EXP-SSF2-v399]
    endc                        ;EXPERIMENTAL End >32MB ExpStepPcmWave32 helper             ; [EXP-SSF2-v399]
GetActivePcmMax:                ; Returns d0 = 16 (EXT OFF) or PCM_WAV_MAX (EXT ON)   ; [WAV-v389]
    moveq   #16,d0              ; Built-in CC0 wavetables WAV 00..16                  ; [WAV-v389]
    tst.w   RAM_EXT_INST_ON     ; Is EXT INST turned ON?                              ; [WAV-v389]
    beq.w   .GapmRet            ; OFF -> clamp [PCM] strictly to WAV 00..16           ; [WAV-v389]
    move.w  #PCM_WAV_MAX,d0     ; ON -> expose all external WAV 017+                  ; [WAV-v389]
.GapmRet:                       ; Return active PCM max in d0                         ; [WAV-v389]
    rts                         ; Return to caller                                    ; [WAV-v389]
ClearPlaneB:
    move.l  #$60000003,VDP_CTRL
    move.w  #2047,d0
.ClrPbLp:
    move.w  #$0000,VDP_DATA
    dbf     d0,.ClrPbLp
    move.l  #$58000003,VDP_CTRL
    move.l  #$00000000,VDP_DATA
    move.l  #$00000000,VDP_DATA
    bra.w   DrawBookSprites     ; Restore book sprites when Settings Overlay closes
; CycleLiveSlotInMenu: Cycles [GTR] (0) -> [PNO] (1) -> [PCM] (2) while Settings Overlay is open.
; Preserves per-slot instrument/wave & octave, silences held PCM, and redraws Plane A + Plane B.
; ResetLiveVoicesOnSlotSwitch: Clears stale button/slide/poly state when switching [GTR]/[PNO]/[PCM]
; so the very first note in [PCM] always triggers cleanly at RAM_PCM_OCT without stale pitch/locks.
ResetLiveVoicesOnSlotSwitch:
    move.w  #$FFFF,RAM_LIVE_BTN
    move.w  #$FFFF,RAM_LEAD_PC
    move.w  #$FFFF,RAM_PCM_LAST_BTN
    clr.w   RAM_ACTIVE_MASK
    clr.w   RAM_PCM_ACTIVE
    move.l  #$FFFFFFFF,RAM_SLIDE_CUR
    move.l  #$FFFFFFFF,RAM_SLIDE_CUR+4
    move.w  #$FFFF,RAM_SLIDE_CUR+8
    move.l  #$FFFFFFFF,RAM_SLIDE_TGT
    move.l  #$FFFFFFFF,RAM_SLIDE_TGT+4
    move.w  #$FFFF,RAM_SLIDE_TGT+8
    move.l  #$FFFFFFFF,RAM_POLY_BTNS
    move.w  #$FFFF,RAM_POLY_BTNS+4
    move.l  #$FFFFFFFF,RAM_POLY_PCS
    move.w  #$FFFF,RAM_POLY_PCS+4
    move.b  #$28,d0
    move.b  #$00,d1
    jsr     YMWrite0
    move.b  #$01,d1
    jsr     YMWrite0
    move.b  #$02,d1
    jsr     YMWrite0
    bra.w   SyncPCMToZ80
CycleLiveSlotInMenu:
    cmpi.w  #3,RAM_MODE             ; No-op if in [ALB] Jukebox mode
    bge.w   .ClmDone
    jsr     SyncModeSlots           ; Save current slot's INST/WAV & OCT before switching
    jsr     ResetLiveVoicesOnSlotSwitch ; Clear stale live state & silence held PCM
    clr.w   RAM_DP_T2
    addq.w  #1,RAM_MODE
    cmpi.w  #3,RAM_MODE
    blt.w   .ClmLoad
    clr.w   RAM_MODE                ; Wrap [PCM] -> [GTR] inside Settings Overlay
.ClmLoad:
    tst.w   RAM_MODE
    bne.w   .ClmChkPno
    move.w  RAM_GTR_INST,RAM_INST_IDX
    move.w  RAM_GTR_OCT,RAM_LIVE_OCT
    bra.w   .ClmRedraw
.ClmChkPno:
    cmpi.w  #1,RAM_MODE
    bne.w   .ClmLoadPcm
    move.w  RAM_PNO_INST,RAM_INST_IDX
    move.w  RAM_PNO_OCT,RAM_LIVE_OCT
    bra.w   .ClmRedraw
.ClmLoadPcm:
    ifne    HAS_EXP_32BIT_SSF2      ;EXPERIMENTAL Sync 16-bit mirror on menu slot cycle       ; [EXP-SSF2-v399]
    move.w  RAM_PCM_WAV_L+2,RAM_PCM_WAV ;EXPERIMENTAL Keep low word mirrored                  ; [EXP-SSF2-v399]
    endc                            ;EXPERIMENTAL End >32MB .ClmLoadPcm sync                  ; [EXP-SSF2-v399]
    move.w  RAM_PCM_WAV,RAM_INST_IDX
    move.w  RAM_PCM_OCT,RAM_LIVE_OCT
.ClmRedraw:
    jsr     DrawScreen              ; Redraws Plane A ([GTR]/[PNO]/[PCM] badge & strip) + Plane B
.ClmDone:
    rts
; PlayRingChimeIfOn: Stereo-panned FM Ring Chime on Bank 0 Ch 3 (1=SONIC B5->E6, 2=TAILS E6->B6)
PlayRingChimeIfOn:
    move.w  RAM_RING_CHIME,d0
    beq.w   .RcoDone
    move.b  #$28,d0
    move.b  #$02,d1
    jsr     YMWrite0
    moveq   #10,d0
    moveq   #2,d1
    jsr     LoadFMPatch0
    move.b  #$8E,d0
    move.b  #$53,d1
    jsr     YMWrite0
    move.b  #$B6,d0
    move.b  #$80,d1
    jsr     YMWrite0
    move.w  #71*16,d4
    cmpi.w  #2,RAM_RING_CHIME
    bne.w   .RcPitch1
    move.w  #76*16,d4
.RcPitch1:
    moveq   #2,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F2,d1
    jsr     YMWrite0
    moveq   #3,d6
.RcWait:
    jsr     WaitVBlankAndPumpDAC
    dbf     d6,.RcWait
    move.b  #$28,d0
    move.b  #$02,d1
    jsr     YMWrite0
    move.b  #$B6,d0
    move.b  #$40,d1
    jsr     YMWrite0
    move.w  #76*16,d4
    cmpi.w  #2,RAM_RING_CHIME
    bne.w   .RcPitch2
    move.w  #83*16,d4
.RcPitch2:
    moveq   #2,d5
    clr.w   d7
    jsr     WriteVoicePitch
    move.b  #$28,d0
    move.b  #$F2,d1
    jsr     YMWrite0
    moveq   #25,d6
.RcWait2:
    jsr     WaitVBlankAndPumpDAC
    dbf     d6,.RcWait2
    move.b  #$28,d0
    move.b  #$02,d1
    jsr     YMWrite0
.RcoDone:
    rts
ApplyGlobalLFO:
    tst.w   RAM_AUTO_VIB
    beq.w   .AglUseSpeed
    move.b  #$22,d0
    move.b  #$08,d1             ; Gentle 3.98 Hz LFO rate when AUTO VIBRATO is active
    jsr     YMWrite0
    rts
.AglUseSpeed:
    move.w  RAM_LFO_SPEED,d0
    lea     LfoRegTable,a0
    clr.w   d1
    move.b  (a0,d0.w),d1
    move.b  #$22,d0
    jsr     YMWrite0
    rts
LfoRegTable: dc.b $00,$08,$0B,$0D,$0F,0
; ============================================================================
; NEW SUBROUTINES ADDED IN v300 (EXISTING MODES 0..2 EXIT IMMEDIATELY VIA RTS)
;   - ApplyPianoPan0 / ApplyPianoPan1 : Pitch-tracked stereo router (d0=semi, d5=ch)
;   - ApplyPiano88Ch0 : 88-key graduated L->R crossfade across Ch0 (Left) + Ch1 (Right)
;   - CalcPianoPanB4  : 3-zone L/C/R stereo builder for PIANO 5-V across all 5 voices
; ============================================================================
ApplyPianoPan0:                   ; Bank 0 (Ch1..Ch3) stereo router (d0=semi 0..127, d5=0..2)
    cmpi.w  #3,RAM_STEREO_MODE  ; Mode 3 = PIANO 5-V (3-zone L/C/R across all 5 voices)
    beq.w   .App0FiveV
    cmpi.w  #4,RAM_STEREO_MODE  ; Mode 4 = PIANO 88(1-V) (88-key L->R across Ch0 + Ch1)
    beq.w   .App0Check88
    rts                         ; Modes 0..2: immediate return (100% v297 audio parity)
.App0Check88:                     ; Guard: only pair Ch0+Ch1 when Ch1 is not needed by other layers
    tst.w   RAM_PLAYING         ; In [ALB] jukebox playback -> use PIANO 5-V so no voice is stolen
    bne.w   .App0FiveV
    tst.w   RAM_MIDI_LAST       ; Check if external MIDI note is currently active
    bmi.w   .App0ChkArt88       ; Joypad play: check articulation mode
    tst.w   RAM_MIDI_MODE       ; In MIDI MODE = 5-V POLY -> use PIANO 5-V for 5-voice chords
    bne.w   .App0FiveV
.App0ChkArt88:
    move.w  RAM_ARTIC_MODE,d1   ; Read active articulation mode (0..13)
    beq.w   .App0PolyChk88      ; Mode 0 [POLY]: allow PIANO 88(1-V) when playing 1 note at a time
    cmpi.w  #1,d1               ; Mode 1 [LEGA]: single-voice -> use full 88-key L->R!
    beq.w   ApplyPiano88Ch0
    cmpi.w  #13,d1              ; Mode 13 [ARP]: single-voice -> use full 88-key L->R!
    beq.w   ApplyPiano88Ch0
    bra.w   .App0FiveV          ; [HARM]/[DUAL]/[TRIPL] own Ch1 -> safe PIANO 5-V fallback
.App0PolyChk88:
    tst.w   RAM_POLY_BTNS+2     ; Is 2nd poly voice slot occupied?
    bpl.w   .App0FiveV          ; Yes: keep multi-voice poly chords intact via PIANO 5-V
    tst.w   RAM_POLY_BTNS+4     ; Is 3rd poly voice slot occupied?
    bpl.w   .App0FiveV          ; Yes: keep multi-voice poly chords intact via PIANO 5-V
    bra.w   ApplyPiano88Ch0     ; Single note in [POLY]: use full 88-key L->R!
.App0FiveV:
    move.w  d4,-(sp)            ; Save caller d4 across CalcPianoPanB4
    move.w  d0,d4               ; Pass integer semitone in d4 to CalcPianoPanB4
    move.w  d5,d2               ; Pass global channel index (0..2) in d2 to ApplyAutoVibB4
    jsr     CalcPianoPanB4      ; Build $B4 L/C/R + LFO byte in d1
    move.w  (sp)+,d4            ; Restore caller d4
    move.b  #$B4,d0             ; Base YM2612 Bank 0 stereo/LFO register ($B4..$B6)
    add.b   d5,d0               ; Offset by Bank 0 channel index (0..2)
    jmp     YMWrite0            ; Write stereo/LFO byte to YM2612 Bank 0 and return
ApplyPianoPan1:                   ; Bank 1 (Ch4..Ch5) PIANO 5-V / PIANO 88(1-V) fallback panner
    cmpi.w  #3,RAM_STEREO_MODE  ; Active when STEREO PAN is Mode 3 or Mode 4
    blt.w   .AppRet             ; Modes 0..2: immediate return (100% v297 audio parity)
    move.w  d4,-(sp)            ; Save caller d4 across CalcPianoPanB4
    move.w  d0,d4               ; Pass integer semitone in d4 to CalcPianoPanB4
    move.w  d5,d2               ; Copy Bank 1 channel index (0..1)
    addq.w  #3,d2               ; Convert to global channel index (3..4) for ApplyAutoVibB4
    jsr     CalcPianoPanB4      ; Build $B4 L/C/R + LFO byte in d1
    move.w  (sp)+,d4            ; Restore caller d4
    move.b  #$B4,d0             ; Base YM2612 Bank 1 stereo/LFO register ($B4..$B5)
    add.b   d5,d0               ; Offset by Bank 1 channel index (0..1)
    jmp     YMWrite1            ; Write stereo/LFO byte to YM2612 Bank 1 and return
.AppRet:
    rts                         ; Clean return for Modes 0..2
ApplyPiano88Ch0:                  ; 88-key L->R crossfade: Ch0 Hard Left ($80) + Ch1 Hard Right ($40)
    tst.w   d5                  ; Run paired L/R update only when Ch0 (d5 == 0) is pitched
    bne.w   .Ap88Done
    movem.l d2-d7/a0-a1,-(sp)   ; Save all working registers so caller state stays 100% intact
    move.w  d3,-(sp)            ; Save 11-bit F-Number ($A0) for Ch1 Right stereo partner
    move.w  d2,-(sp)            ; Save Block << 3 ($A4) for Ch1 Right stereo partner
    move.w  d0,d6               ; Copy note semitone (0..127) into d6
    subi.w  #9,d6               ; Offset by A0 (semitone 9 -> piano key index 0)
    bpl.w   .Ap88MinOK          ; >= A0: check upper C8 bound
    clr.w   d6                  ; Below A0: clamp to 0 (pinned 100% Hard Left, never center)
.Ap88MinOK:
    cmpi.w  #87,d6              ; Compare against C8 (piano key index 87)
    ble.w   .Ap88MaxOK          ; <= C8: index is within 0..87
    moveq   #87,d6              ; Above C8: clamp to 87 (pinned 100% Hard Right, never center)
.Ap88MaxOK:
    move.w  d6,d4
    lsr.w   #2,d4               ; d4 = Left carrier TL attenuation (0..21 dB steps as pitch rises)
    moveq   #87,d7
    sub.w   d6,d7
    lsr.w   #2,d7               ; d7 = Right carrier TL attenuation (21..0 dB steps as pitch rises)
    move.b  #$28,d0             ; Key-Off Ch1 ($01) before loading Right stereo partner patch
    move.b  #$01,d1
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0     ; Load active FM patch onto Bank 0 Ch1 (Right speaker)
    moveq   #1,d1
    jsr     LoadFMPatch0
    move.w  (sp)+,d2            ; Restore Block << 3
    move.w  (sp)+,d3            ; Restore 11-bit F-Number
    move.b  #$A5,d0             ; Write Block + F-Num MSB to Ch1 ($A5)
    move.w  d3,d1
    lsr.w   #8,d1
    or.b    d2,d1
    jsr     YMWrite0
    move.b  #$A1,d0             ; Write F-Num LSB to Ch1 ($A1)
    move.b  d3,d1
    jsr     YMWrite0
    move.w  RAM_INST_IDX,d0     ; Look up active patch $B4 LFO byte & Algorithm
    ifne    HAS_FM32_BANK       ; WHY: >32,256 patches live in Slot 6, not Bank 0 ; [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: resolve via Slot 6 & copy a0 -> a1         ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    movea.l a0,a1               ; ApplyPiano88Ch0 expects patch pointer in a1     ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    mulu.w  #26,d0
    lea     FMPatchBank,a1
    adda.l  d0,a1
    endc                        ; End FM32 Slot 6 ApplyPiano88Ch0 resolve       ; [FM32-FIX-v405]
    move.b  25(a1),d6           ; Patch $B4 Stereo/AMS/PMS byte
    andi.b  #$3F,d6             ; Keep AMS/PMS LFO bits, clear L/R pan bits
    move.b  #$B4,d0             ; Pan Ch0 Hard Left ($80)
    move.b  d6,d1
    ori.b   #$80,d1
    clr.w   d2                  ; Ch0 Lead index for ApplyAutoVibB4
    jsr     ApplyAutoVibB4
    jsr     YMWrite0
    move.b  #$B5,d0             ; Pan Ch1 Hard Right ($40)
    move.b  d6,d1
    ori.b   #$40,d1
    moveq   #1,d2               ; Ch1 index for ApplyAutoVibB4
    jsr     ApplyAutoVibB4
    jsr     YMWrite0
    move.b  24(a1),d0           ; Read Algorithm (0..7) from patch byte 24 ($B0)
    andi.w  #$0007,d0
    lea     AlgoCarrierMaskTbl,a0
    move.b  (a0,d0.w),d6        ; Carrier operator bitmask (Op1=$01, Op2=$02, Op3=$04, Op4=$08)
    moveq   #0,d5               ; Operator loop index 0..3
.Ap88OpLp:
    btst    d5,d6               ; Is operator d5 a carrier in this FM algorithm?
    beq.w   .Ap88OpNx           ; Modulator: skip TL write so FM timbre stays 100% pure!
    clr.w   d2
    move.b  4(a1,d5.w),d2       ; Read base carrier Total Level (0..127) from patch bytes 4..7
    andi.w  #$007F,d2
    move.w  d2,d1
    add.w   d4,d1               ; Attenuate Ch0 Left carrier by Left curve (d4)
    cmpi.w  #127,d1             ; Clamp max attenuation at 127 (silence)
    ble.w   .Ap88LOK
    moveq   #127,d1
.Ap88LOK:
    move.b  #$40,d0             ; YM2612 Ch0 TL register ($40, $44, $48, $4C)
    move.w  d5,d3
    lsl.b   #2,d3
    add.b   d3,d0
    jsr     YMWrite0
    move.w  d2,d1
    add.w   d7,d1               ; Attenuate Ch1 Right carrier by Right curve (d7)
    cmpi.w  #127,d1             ; Clamp max attenuation at 127 (silence)
    ble.w   .Ap88ROK
    moveq   #127,d1
.Ap88ROK:
    move.b  #$41,d0             ; YM2612 Ch1 TL register ($41, $45, $49, $4D)
    add.b   d3,d0
    jsr     YMWrite0
.Ap88OpNx:
    addq.w  #1,d5               ; Next operator (0..3)
    cmpi.w  #4,d5
    blt.w   .Ap88OpLp
    move.b  #$28,d0             ; Key-On Ch1 ($F1) Right stereo partner in lockstep with Ch0
    move.b  #$F1,d1
    jsr     YMWrite0
    movem.l (sp)+,d2-d7/a0-a1   ; Restore all caller registers (including d5 = 0)
.Ap88Done:
    rts
AlgoCarrierMaskTbl:
    dc.b $08,$08,$08,$08,$0A,$0E,$0E,$0F ; Carrier bitmasks for YM2612 Algorithms 0..7
    even
CalcPianoPanB4:                   ; Computes 3-zone $B4 byte in d1: <C3=$80, C3..B4=$C0, >=C5=$40
    move.w  RAM_INST_IDX,d0     ; Load active FM instrument index (0..65,535)
    ifne    HAS_FM32_BANK       ; WHY: >32,256 patches live in Slot 6, not Bank 0 ; [FM32-FIX-v405]
    andi.l  #$0000FFFF,d0       ; HOW: zero-extend patch index for Slot 6 lookup  ; [FM32-FIX-v405]
    jsr     FM32_ResolvePatchAddr ; Map Slot 6 page & set a0 -> 26B patch data    ; [FM32-FIX-v405]
    else                        ; Standard <=32,256 linear FMPatchBank lookup
    mulu.w  #26,d0              ; Multiply by 26 bytes per FMPatchBank entry
    lea     FMPatchBank,a0      ; Point a0 to start of FM instrument bank
    adda.l  d0,a0               ; Advance a0 to active instrument record
    endc                        ; End FM32 Slot 6 CalcPianoPanB4 resolve        ; [FM32-FIX-v405]
    move.b  25(a0),d1           ; Read patch byte 25 (default $B4 Stereo/AMS/PMS byte)
    andi.b  #$3F,d1             ; Keep AMS/PMS LFO sensitivity bits, clear L/R pan bits
    cmpi.w  #36,d4              ; Bass (< C3, semitone 36) -> Hard Left ($80)
    bge.w   .CppHi
    ori.b   #$80,d1
    bra.w   ApplyAutoVibB4      ; Merge opt-in AUTO VIBRATO bits before returning
.CppHi:
    cmpi.w  #60,d4              ; Treble (>= C5, semitone 60) -> Hard Right ($40)
    blt.w   .CppMid
    ori.b   #$40,d1
    bra.w   ApplyAutoVibB4
.CppMid:
    ori.b   #$C0,d1             ; Middle register (C3..B4, 36..59) -> Center ($C0)
    bra.w   ApplyAutoVibB4
ApplyAutoVibB4:
    ; Preserves d0 ($B4+ch register address!) on ALL exit paths
    move.w  d0,-(sp)
    move.w  RAM_AUTO_VIB,d0
    beq.w   .AvbDone            ; 0 = OFF (WHAMMY): preserve patch $B4 verbatim
    cmpi.w  #9,d0
    bge.w   .AvbDone
    andi.b  #$C0,d1             ; Preserve Left/Right stereo panning bits ($80/$40/$C0)
    cmpi.w  #5,d0               ; Modes 5..8 = Uniform across all channels
    bge.w   .AvbUniform
    tst.w   d2                  ; Modes 1..4 = Ensemble: Ch0 Lead gets full depth
    beq.w   .AvbLead
    cmpi.w  #4,d2               ; Ch4 Bass gets pitch-solid depth
    beq.w   .AvbBass
    lea     AutoVibChordTbl,a2  ; Ch1..3 Harmony/Chords get gentler chorus shimmer
    or.b    (a2,d0.w),d1
    bra.w   .AvbDone
.AvbBass:
    lea     AutoVibBassTbl,a2
    or.b    (a2,d0.w),d1
    bra.w   .AvbDone
.AvbUniform:
    subq.w  #4,d0               ; Map 5..8 -> 1..4 in AutoVibLeadTbl
.AvbLead:
    lea     AutoVibLeadTbl,a2
    or.b    (a2,d0.w),d1
.AvbDone:
    move.w  (sp)+,d0
    rts
AutoVibLeadTbl:  dc.b $00,$02,$14,$26,$37 ; Ch0 & UNI: 1=SUBTLE, 2=LUSH, 3=DEEP, 4=EXTREME
AutoVibChordTbl: dc.b $00,$10,$20,$30,$31 ; Ch1-3 Ensemble: pure AMS shimmer (FMS=0 on 1..3)
AutoVibBassTbl:  dc.b $00,$00,$10,$20,$30 ; Ch4 Bass Ensemble: pitch-solid + warm AMS
    even
ApplyVoiceDetune:
    move.l  a0,-(sp)            ; Preserve caller address register a0
    move.w  d0,-(sp)
    move.w  d1,-(sp)
    move.w  RAM_VOICE_DETUNE,d0
    beq.w   .AvdExit            ; 0 = OFF: preserve exact pitch
    cmpi.w  #9,d0
    bge.w   .AvdExit
    clr.w   d1                  ; d1 = accumulated signed F-Num delta
    cmpi.w  #8,d0               ; Mode 8 = LUSH+DRIFT (use row 2 static + RNG)
    beq.w   .AvdUseLush
    cmpi.w  #5,d0               ; Modes 5..7 = pure RNG drift (skip static table)
    bge.w   .AvdAddRng
    bra.w   .AvdTblLookup
.AvdUseLush:
    moveq   #2,d0
.AvdTblLookup:
    mulu.w  #5,d0
    add.w   d5,d0
    lea     VoiceDetuneTbl,a0
    move.b  (a0,d0.w),d1
    ext.w   d1                  ; Signed static F-Num delta (-11..+11)
    cmpi.w  #5,RAM_VOICE_DETUNE
    blt.w   .AvdApplyDelta      ; Modes 1..4: static only
.AvdAddRng:                      ; Modes 5..8: add stateless XOR-shift VCO drift
    move.w  RAM_DRIFT_TICK,d0   ; Free-running drift frame counter ($FF0150)
    lsr.w   #3,d0               ; Step every 8 frames (~133ms) for smooth VCO wander
    eor.w   d3,d0               ; Mix with note F-Number
    ror.w   #5,d0
    add.w   d5,d0               ; Decorrelate across FM channels Ch0..Ch4
    mulu.w  #25173,d0           ; LCG prime avalanche so consecutive hits vary
    lsr.w   #8,d0
    andi.w  #7,d0               ; 0..7 index into AnalogDriftRngTbl (-2..+2)
    lea     AnalogDriftRngTbl,a0
    move.b  (a0,d0.w),d0
    ext.w   d0                  ; Base signed delta (-2..+2)
    tst.w   d5                  ; Ch0 (Lead) gets tighter drift so melody stays true
    bne.w   .AvdScaleCh14
    cmpi.w  #5,RAM_VOICE_DETUNE ; Mode 5 (SOFT): Ch0 -> -1..+1 (asr #1)
    bne.w   .AvdCh0NotSoft
    asr.w   #1,d0
    bra.w   .AvdAddRngDone
.AvdCh0NotSoft:
    cmpi.w  #7,RAM_VOICE_DETUNE ; Mode 7 (WILD): Ch0 -> -3..+3 (add half)
    bne.w   .AvdAddRngDone      ; Modes 6 & 8: Ch0 -> -2..+2 as-is
    move.w  d1,-(sp)
    move.w  d0,d1
    asr.w   #1,d1
    add.w   d1,d0
    move.w  (sp)+,d1
    bra.w   .AvdAddRngDone
.AvdScaleCh14:                  ; Ch1..Ch4: 5=x1 (-2..+2), 6&8=x2 (-4..+4), 7=x4 (-8..+8)
    cmpi.w  #5,RAM_VOICE_DETUNE
    beq.w   .AvdAddRngDone
    asl.w   #1,d0               ; x2 -> -4..+4 (WARM DRIFT & LUSH+DRIFT)
    cmpi.w  #7,RAM_VOICE_DETUNE
    bne.w   .AvdAddRngDone
    asl.w   #1,d0               ; x4 -> -8..+8 (WILD DRIFT)
.AvdAddRngDone:
    add.w   d0,d1
.AvdApplyDelta:
    tst.w   d1
    beq.w   .AvdExit
    add.w   d1,d3
    cmpi.w  #$0001,d3
    bge.w   .AvdHiOK
    move.w  #$0001,d3
.AvdHiOK:
    cmpi.w  #$07FF,d3
    ble.w   .AvdExit
    move.w  #$07FF,d3
.AvdExit:
    move.w  (sp)+,d1
    move.w  (sp)+,d0
    move.l  (sp)+,a0
    rts
AnalogDriftRngTbl:
    dc.b -2, -1,  0,  0,  0,  0,  1,  2
VoiceDetuneTbl:
    dc.b  0,  0,  0,  0,  0     ; 0 = OFF
    dc.b  0,  1, -1,  2, -2     ; 1 = SUBTLE (+/-1, +/-2 F-Num)
    dc.b  0,  2, -2,  4, -4     ; 2 = LUSH   (+/-2, +/-4 F-Num)
    dc.b  0,  4, -4,  7, -7     ; 3 = WIDE   (+/-4, +/-7 F-Num)
    dc.b  0,  6, -6, 11,-11     ; 4 = HONKY-TONK (+/-6, +/-11 F-Num)
    even
StepScaleByOrder:
    move.w  RAM_SCALE_IDX,d0
    move.w  RAM_SCALE_ORDER,d1
    beq.w   .SsoBuried
    cmpi.w  #3,d1
    beq.w   .SsoRandom
    moveq   #48,d2              ; Mode 1 (CORE 48) upper bound
    cmpi.w  #1,d1
    beq.w   .SsoLinear
    moveq   #SCALE_COUNT,d2     ; Mode 2 (BOOK END) upper bound (60)
.SsoLinear:
    cmp.w   d2,d0               ; Clamp >=limit back into range if switching to CORE 48
    blt.w   .SsoStep
    move.w  d2,d0
    tst.w   d3
    bmi.w   .SsoStep
    clr.w   d0
    bra.w   .SsoSave
.SsoStep:
    add.w   d3,d0
    bpl.w   .SsoChkHi
    move.w  d2,d0
    subq.w  #1,d0
    bra.w   .SsoSave
.SsoChkHi:
    cmp.w   d2,d0
    blt.w   .SsoSave
    clr.w   d0
    bra.w   .SsoSave
.SsoBuried:
    lea     BuriedNextTbl,a0
    tst.w   d3
    bpl.w   .SsoLookup
    lea     BuriedPrevTbl,a0
.SsoLookup:
    move.b  (a0,d0.w),d0
    andi.w  #$00FF,d0
    bra.w   .SsoSave
.SsoRandom:                     ; Mode 3: RANDOM (60), guaranteed != current scale
    move.w  RAM_RND_SEED,d1
    mulu.w  #25173,d1
    addi.w  #13849,d1
    add.w   d0,d1
    add.w   d3,d1
    move.w  d1,RAM_RND_SEED
    lsr.w   #4,d1
    andi.l  #$00000FFF,d1
    divu.w  #SCALE_COUNT-1,d1   ; Remainder in upper word = 0..58
    swap    d1
    addq.w  #1,d1               ; Non-zero step delta = 1..59
    add.w   d1,d0
    cmpi.w  #SCALE_COUNT,d0
    blt.w   .SsoSave
    subi.w  #SCALE_COUNT,d0
.SsoSave:
    move.w  d0,RAM_SCALE_IDX
    rts
BuriedNextTbl:
    dc.b 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15
    dc.b 16,17,18,19,20,21,22,23,24,25,26,27,28,48,30
    dc.b 31,32,33,34,35,36,37,38,39,40,41,42,43,44,45
    dc.b 46,47,0,49,50,51,52,53,54,55,56,57,58,59,29
BuriedPrevTbl:
    dc.b 47,0,1,2,3,4,5,6,7,8,9,10,11,12,13
    dc.b 14,15,16,17,18,19,20,21,22,23,24,25,26,27,59
    dc.b 29,30,31,32,33,34,35,36,37,38,39,40,41,42,43
    dc.b 44,45,46,28,48,49,50,51,52,53,54,55,56,57,58
    even
JumpScaleUpDown7:
    ; Inputs: d3.w = -1 (Up) or +1 (Down)
    cmpi.w  #3,RAM_SCALE_ORDER
    beq.w   RandomPlaybookOrScale
    move.w  #47,d4              ; Bottom seam scale index (48/60 Dom 7b9) for BURIED & CORE 48
    cmpi.w  #2,RAM_SCALE_ORDER
    bne.w   .JsudLoopInit
    move.w  #SCALE_COUNT-1,d4   ; Bottom seam scale index (60/60 Chromatic) for BOOK (END)
.JsudLoopInit:
    moveq   #6,d5               ; Up to 7 steps (dbf 6..0)
.JsudLp:
    move.w  RAM_SCALE_IDX,d0
    tst.w   d3
    bmi.w   .JsudChkUpSeam
    cmp.w   d4,d0               ; Down on bottom scale -> enter Playbook 01/80
    beq.w   .JsudEnterPBDown
    bra.w   .JsudDoStep
.JsudChkUpSeam:
    tst.w   d0                  ; Up on scale 01 -> enter Playbook bottom (TR 68 or TR 80)
    beq.w   .JsudEnterPBUp
.JsudDoStep:
    movem.w d3-d5,-(sp)
    jsr     StepScaleByOrder
    movem.w (sp)+,d3-d5
    dbf     d5,.JsudLp
    rts
.JsudEnterPBUp:
    move.w  #67,RAM_PB_IDX      ; TR 68/80 DOMINANT 7B9 for BURIED (MID) & CORE 48
    cmpi.w  #2,RAM_SCALE_ORDER
    bne.w   .JsudArmPB
    move.w  #PLAYBOOK_COUNT-1,RAM_PB_IDX ; TR 80/80 CHROMATIC for BOOK (END)
    bra.w   .JsudArmPB
.JsudEnterPBDown:
    clr.w   RAM_PB_IDX          ; PB 01/80
.JsudArmPB:
    clr.w   RAM_PB_STAGE
    move.w  RAM_KEY_ROOT,RAM_PB_BASE
    jmp     ApplyPlaybookStage
StepPlaybookByOrder:
    ; Inputs: d3.w = -1 (Up) or +1 (Down) while inside PlaybookTable
    move.w  RAM_SCALE_ORDER,d1
    cmpi.w  #3,d1
    beq.w   RandomPlaybookOrScale
    move.w  RAM_PB_IDX,d0
    tst.w   d1
    beq.w   .SpboBuried         ; Mode 0: BURIED (MID) 80-entry ring
    cmpi.w  #1,d1
    beq.w   .SpboCore48         ; Mode 1: CORE 48 (0..15 and 20..67 only)
    add.w   d3,d0               ; Mode 2: BOOK (END) linear 0..79
    bpl.w   .SpboBookHi
    move.w  #SCALE_COUNT-1,d2   ; Exit top -> Scale 60/60
    bra.w   .SpboExitToScale
.SpboBookHi:
    cmpi.w  #PLAYBOOK_COUNT,d0
    blt.w   .SpboSetIdx
    clr.w   d2                  ; Exit bottom -> Scale 01/60
    bra.w   .SpboExitToScale
.SpboCore48:
    tst.w   d3
    bmi.w   .SpboC48Up
    addq.w  #1,d0               ; Down in CORE 48: 0..15 -> 20..67 -> exit to Scale 01
    cmpi.w  #16,d0
    blt.w   .SpboSetIdx
    cmpi.w  #20,d0
    bge.w   .SpboC48DnHi
    moveq   #20,d0              ; Skip Part 8 PB 17..20 (16..19)
    bra.w   .SpboSetIdx
.SpboC48DnHi:
    cmpi.w  #68,d0
    blt.w   .SpboSetIdx
    clr.w   d2                  ; Exit bottom -> Scale 01/60
    bra.w   .SpboExitToScale
.SpboC48Up:
    subq.w  #1,d0               ; Up in CORE 48: 67..20 -> 15..0 -> exit to Scale 48
    bpl.w   .SpboC48UpGap
    moveq   #47,d2              ; Exit top -> Scale 48/60 Dominant 7b9
    bra.w   .SpboExitToScale
.SpboC48UpGap:
    cmpi.w  #16,d0
    blt.w   .SpboSetIdx
    cmpi.w  #20,d0
    bge.w   .SpboSetIdx
    moveq   #15,d0              ; Skip Part 8 PB 17..20 (16..19)
    bra.w   .SpboSetIdx
.SpboBuried:                    ; Mode 0: BURIED (MID) 80-entry ring (top=0, bottom=67)
    tst.w   d3
    bmi.w   .SpboBuriedUp
    cmpi.w  #67,d0              ; Down at bottom seam (TR 68/80) -> exit to Scale 01
    bne.w   .SpboBuriedStepDn
    clr.w   d2
    bra.w   .SpboExitToScale
.SpboBuriedStepDn:
    lea     PlaybookBuriedNextTbl,a0
    move.b  (a0,d0.w),d0
    andi.w  #$00FF,d0
    bra.w   .SpboSetIdx
.SpboBuriedUp:
    tst.w   d0                  ; Up at top seam (PB 01/80) -> exit to Scale 48
    bne.w   .SpboBuriedStepUp
    moveq   #47,d2
    bra.w   .SpboExitToScale
.SpboBuriedStepUp:
    lea     PlaybookBuriedPrevTbl,a0
    move.b  (a0,d0.w),d0
    andi.w  #$00FF,d0
.SpboSetIdx:
    move.w  d0,RAM_PB_IDX
    clr.w   RAM_PB_STAGE
    jmp     ApplyPlaybookStage
.SpboExitToScale:
    move.w  #$FFFF,RAM_PB_IDX
    move.w  RAM_PB_BASE,RAM_KEY_ROOT
    move.w  d2,RAM_SCALE_IDX
    rts
RandomPlaybookOrScale:
    ; 50/50 coin flip via LCG RAM_RND_SEED ($FF0154) when SCALE ORDER == 3 (RANDOM 60)
    move.w  RAM_RND_SEED,d1
    mulu.w  #25173,d1
    addi.w  #13849,d1
    add.w   RAM_SCALE_IDX,d1
    add.w   d3,d1
    move.w  d1,RAM_RND_SEED
    btst    #4,d1               ; 50% bit=0 -> Random Scale (0..59), 50% bit=1 -> Random Mode Chain
    bne.w   .RposPickChain
    tst.w   RAM_PB_IDX
    bmi.w   .RposDoScale
    move.w  #$FFFF,RAM_PB_IDX   ; Exit Mode chain back to Scale Mode
    move.w  RAM_PB_BASE,RAM_KEY_ROOT
.RposDoScale:
    bra.w   StepScaleByOrder    ; Picks random scale 0..59 (!= current)
.RposPickChain:
    tst.w   RAM_PB_IDX
    bpl.w   .RposKeepBase
    move.w  RAM_KEY_ROOT,RAM_PB_BASE
.RposKeepBase:
    move.w  RAM_RND_SEED,d1
    lsr.w   #3,d1
    andi.l  #$00001FFF,d1
    divu.w  #PLAYBOOK_COUNT-1,d1 ; Remainder = 0..78
    swap    d1
    addq.w  #1,d1               ; Non-zero step delta = 1..79 (never repeats current chain)
    move.w  RAM_PB_IDX,d0
    bpl.w   .RposAddChain
    clr.w   d0
.RposAddChain:
    add.w   d1,d0
    cmpi.w  #PLAYBOOK_COUNT,d0
    blt.w   .RposSetChain
    subi.w  #PLAYBOOK_COUNT,d0
.RposSetChain:
    move.w  d0,RAM_PB_IDX
    mulu.w  #168,d0
    lea     PlaybookTable,a0
    adda.l  d0,a0
    clr.w   d2
    move.b  30(a0),d2           ; Stage count (3 or 4)
    beq.w   .RposStgZero
    move.w  RAM_RND_SEED,d1
    lsr.w   #7,d1
    andi.l  #$000001FF,d1
    divu.w  d2,d1               ; Remainder = random stage 0..num_stages-1
    swap    d1
    move.w  d1,RAM_PB_STAGE
    jmp     ApplyPlaybookStage
.RposStgZero:
    clr.w   RAM_PB_STAGE
    jmp     ApplyPlaybookStage
PlaybookBuriedNextTbl:
    dc.b 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16
    dc.b 17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32
    dc.b 33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48
    dc.b 68,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64
    dc.b 65,66,67,0,69,70,71,72,73,74,75,76,77,78,79,49
PlaybookBuriedPrevTbl:
    dc.b 67,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14
    dc.b 15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30
    dc.b 31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46
    dc.b 47,79,49,50,51,52,53,54,55,56,57,58,59,60,61,62
    dc.b 63,64,65,66,48,68,69,70,71,72,73,74,75,76,77,78
    even
AdvanceArpIndex:
    cmpi.w  #1,d5
    ble.w   .AaiZero
    move.w  RAM_ARP_DIR,d2
    beq.w   .AaiUp
    cmpi.w  #1,d2
    beq.w   .AaiDown
    tst.w   RAM_ARP_PING
    bne.w   .AaiPendDn
    addq.w  #1,d0
    cmp.w   d5,d0
    blt.w   .AaiSave
    move.w  #1,RAM_ARP_PING
    move.w  d5,d0
    subq.w  #2,d0
    bpl.w   .AaiSave
    bra.w   .AaiZero
.AaiPendDn:
    subq.w  #1,d0
    bgt.w   .AaiSave
    clr.w   RAM_ARP_PING
    bra.w   .AaiZero
.AaiDown:
    subq.w  #1,d0
    bpl.w   .AaiSave
    move.w  d5,d0
    subq.w  #1,d0
    bra.w   .AaiSave
.AaiUp:
    addq.w  #1,d0
    cmp.w   d5,d0
    blt.w   .AaiSave
.AaiZero:
    clr.w   d0
.AaiSave:
    move.w  d0,RAM_ARP_IDX
    rts
; DrawBookSprites: 12 pixel-exact 24x24 Torus wedges + 16 live-lit 8x24 Strip cells in CRAM Pal 0.
DrawBookSprites:
    cmpi.w  #3,RAM_VIS_STYLE
    bne.w   .DbsDraw
    jsr     ClearPlaneBXL
    move.l  #$58000003,VDP_CTRL
    move.l  #$00000000,VDP_DATA
    move.l  #$00000000,VDP_DATA
    rts
.DbsDraw:
    move.l  #$58000003,VDP_CTRL
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0
    lea     ScaleTable,a0
    move.w  (a0,d0.w),d4
    moveq   #1,d7
    moveq   #0,d6
    tst.w   RAM_VIS_STYLE
    bne.w   .DbsNotXL
    jsr     DrawPlaneBXL            ; Render 128x128px unbroken torus on Plane B (0 torus sprites!)
    move.l  #$58000003,VDP_CTRL   ; Restore SAT VRAM write pointer for the 8 strip sprites
    bra.w   .DbsStripStart
.DbsNotXL:
    jsr     ClearPlaneBXL           ; Clear Plane B torus area when switching to Medium/Small
    move.l  #$58000003,VDP_CTRL
.DbsMedOrSmW:
    lea     BookMedWedgeXY,a1
    cmpi.w  #1,RAM_VIS_STYLE
    beq.w   .DbsWLp
    lea     BookWedgeXY,a1
.DbsWLp:
    move.w  (a1)+,d5
    move.w  (a1)+,VDP_DATA
    move.w  #$0F00,d0
    cmpi.w  #1,RAM_VIS_STYLE
    beq.w   .DbsWSzOK
    move.w  #$0A00,d0
.DbsWSzOK:
    or.w    d7,d0
    move.w  d0,VDP_DATA
    jsr     CalcBookWedgeState
    cmpi.w  #1,RAM_VIS_STYLE
    bne.w   .DbsWSmallTile
    lea     BookMedWedgeBaseTile,a0
    move.w  d6,d0
    add.w   d0,d0
    move.w  (a0,d0.w),d0
    lsl.w   #4,d3
    add.w   d3,d0
    bra.w   .DbsWOut
.DbsWSmallTile:
    move.w  d6,d0
    mulu.w  #27,d0
    mulu.w  #9,d3
    add.w   d3,d0
    cmpi.w  #315,d0
    bne.w   .DbsWBaseOK
    move.w  #$0001,d0
    bra.w   .DbsWOut
.DbsWBaseOK:
    addi.w  #$00C0,d0
.DbsWOut:
    move.w  d0,VDP_DATA
    move.w  d5,VDP_DATA
    addq.w  #1,d7
    addq.w  #1,d6
    cmpi.w  #12,d6
    blt.w   .DbsWLp
.DbsStripStart:
    move.w  RAM_SCALE_IDX,d0
    lsl.w   #6,d0
    lea     ScaleTable,a0
    move.w  (a0,d0.w),d4
    move.w  RAM_KEY_ROOT,d0
    lea     RootShifts,a4
    clr.w   d5
    move.b  (a4,d0.w),d5
    move.w  #272,a2
    moveq   #0,d6
    cmpi.w  #2,RAM_VIS_STYLE
    beq.w   .DbsSLp
    cmpi.w  #1,RAM_VIS_STYLE
    beq.w   .DbsMedLp
    cmpi.w  #1,RAM_MODE
    beq.w   .DbsLgLp
    cmpi.w  #3,RAM_MODE
    beq.w   .DbsLgLp
    cmpi.w  #2,RAM_NUT_STYLE
    blt.w   .DbsLgLp
    jsr     .EmitLgNut
.DbsLgLp:
    move.w  #208,VDP_DATA           ; Vertically centered with BOOK LARGE torus (screen Y=80..112, mid=96)
    move.w  #$0700,d0
    cmpi.w  #15,d6
    bne.w   .DbsLgLnk
    cmpi.w  #1,RAM_MODE
    beq.w   .DbsLgNoNL
    cmpi.w  #3,RAM_MODE
    beq.w   .DbsLgNoNL
    cmpi.w  #1,RAM_NUT_STYLE
    bne.w   .DbsLgNoNL
.DbsLgLnk:
    or.w    d7,d0
.DbsLgNoNL:
    move.w  d0,VDP_DATA
    jsr     .CalcStripCellVar
    lsl.w   #3,d3
    addi.w  #$0200,d3
    move.w  d3,VDP_DATA
    move.w  a2,VDP_DATA
    adda.w  #10,a2
    addq.w  #1,d7
    addq.w  #1,d6
    cmpi.w  #16,d6
    blt.w   .DbsLgLp
    cmpi.w  #1,RAM_MODE
    beq.w   .DbsLgRet
    cmpi.w  #3,RAM_MODE
    beq.w   .DbsLgRet
    cmpi.w  #1,RAM_NUT_STYLE
    bne.w   .DbsLgRet
    jsr     .EmitLgNut
.DbsLgRet:
    rts
.EmitLgNut:
    move.w  #204,VDP_DATA           ; Top 32px of nut bar (4px overhang above strip Y=208 -> Y=204)
    move.w  #$0300,d0
    or.w    d7,d0
    move.w  d0,VDP_DATA
    addq.w  #1,d7
    move.w  #$04C5,d0
    cmpi.w  #2,RAM_NUT_STYLE
    bne.w   .ElnT1
    move.w  #$04CA,d0
.ElnT1:
    move.w  d0,VDP_DATA
    move.w  #281,VDP_DATA
    move.w  #236,VDP_DATA           ; Bottom 8px of nut bar (204 + 32 = 236 -> 4px overhang below Y=240)
    clr.w   d0
    cmpi.w  #1,RAM_NUT_STYLE
    beq.w   .ElnLnk2
    or.w    d7,d0
.ElnLnk2:
    move.w  d0,VDP_DATA
    addq.w  #1,d7
    move.w  #$04C9,d0
    cmpi.w  #2,RAM_NUT_STYLE
    bne.w   .ElnT2
    move.w  #$04CE,d0
.ElnT2:
    move.w  d0,VDP_DATA
    move.w  #281,VDP_DATA
    rts
.DbsMedLp:
    move.w  #196,VDP_DATA
    move.w  #$0700,d0               ; 16x32 (2x4) single-cell sprite ($0700) -> 0 pair approximations!
    cmpi.w  #15,d6
    beq.w   .DbsMedLast
    or.w    d7,d0
.DbsMedLast:
    move.w  d0,VDP_DATA
    jsr     .CalcStripCellVar       ; d3 = exact cell variant 0..5
    lsl.w   #3,d3                   ; 8 tiles per variant
    cmpi.w  #12,d6                  ; Frets 12..15 in [GTR]/[PCM] -> full 32px BOOK LARGE height ($0200..$022F)!
    blt.w   .DbsMedFirstOct
    cmpi.w  #1,RAM_MODE
    beq.w   .DbsMed28
    cmpi.w  #3,RAM_MODE
    beq.w   .DbsMed28
    addi.w  #$0200,d3
    bra.w   .DbsMedWrTile
.DbsMedFirstOct:
    tst.w   d6                      ; Fret 0 -> apply RAM_NUT_STYLE in [GTR]/[PCM]
    bne.w   .DbsMed28
    cmpi.w  #1,RAM_MODE
    beq.w   .DbsMed28
    cmpi.w  #3,RAM_MODE
    beq.w   .DbsMed28
    move.w  RAM_NUT_STYLE,d0
    beq.w   .DbsMed28
    cmpi.w  #4,d0
    bge.w   .DbsMed28
    subq.w  #1,d0                   ; 0=SIDES ($0495), 1=ACROSS ($049D), 2=SIDES+ACROSS ($04A5/$04AD)
    cmpi.w  #2,d0
    bne.w   .DbsMedNutCalc
    cmpi.w  #8,d3                   ; d3 == 8 means Variant 1 (purple, ROOT COLOR=OFF)
    bne.w   .DbsMedNutCalc
    moveq   #3,d0                   ; Variant 9 ($04AD) = SIDES+ACROSS on purple Fret 0
.DbsMedNutCalc:
    lsl.w   #3,d0
    addi.w  #$0495,d0
    move.w  d0,d3
    bra.w   .DbsMedWrTile
.DbsMed28:
    addi.w  #$0465,d3               ; Sleek 28px single-cell tiles ($0465..$0494)
.DbsMedWrTile:
    move.w  d3,VDP_DATA
    move.w  a2,VDP_DATA
    adda.w  #10,a2                  ; 10px cell pitch -> 16 * 10 = 160px (X=272..432)
    addq.w  #1,d7
    addq.w  #1,d6
    cmpi.w  #16,d6
    blt.w   .DbsMedLp
    rts
.DbsSLp:
    cmpi.w  #1,RAM_MODE
    beq.w   .DbsSCell
    cmpi.w  #3,RAM_MODE
    beq.w   .DbsSCell
    tst.w   d6
    bne.w   .DbsSCell
    cmpi.w  #2,RAM_NUT_STYLE
    blt.w   .DbsSCell
    jsr     .EmitSmNut
.DbsSCell:
    move.w  #200,VDP_DATA
    move.w  #$0200,d0
    cmpi.w  #15,d6
    bne.w   .DbsSLnk
    cmpi.w  #1,RAM_MODE
    beq.w   .DbsSNoNL
    cmpi.w  #3,RAM_MODE
    beq.w   .DbsSNoNL
    cmpi.w  #1,RAM_NUT_STYLE
    bne.w   .DbsSNoNL
.DbsSLnk:
    or.w    d7,d0
.DbsSNoNL:
    move.w  d0,VDP_DATA
    jsr     .CalcStripCellVar
    mulu.w  #3,d3
    addi.w  #$000A,d3
    move.w  d3,VDP_DATA
    move.w  a2,VDP_DATA
    addq.l  #8,a2
    addq.w  #1,d7
    addq.w  #1,d6
    cmpi.w  #16,d6
    blt.w   .DbsSLp
    cmpi.w  #1,RAM_MODE
    beq.w   .DbsSRet
    cmpi.w  #3,RAM_MODE
    beq.w   .DbsSRet
    cmpi.w  #1,RAM_NUT_STYLE
    bne.w   .DbsSRet
    jsr     .EmitSmNut
.DbsSRet:
    rts
.EmitSmNut:
    move.w  #196,VDP_DATA
    move.w  #$0300,d0
    cmpi.w  #1,RAM_NUT_STYLE
    beq.w   .EsmLnkOK
    or.w    d7,d0
.EsmLnkOK:
    move.w  d0,VDP_DATA
    addq.w  #1,d7
    move.w  #$04C5,d0
    cmpi.w  #2,RAM_NUT_STYLE
    bne.w   .EsmT
    move.w  #$05FC,d0
.EsmT:
    move.w  d0,VDP_DATA
    move.w  #279,VDP_DATA
    rts
.CalcStripCellVar:                  ; Returns d3 = 0..2 ([GTR]/[PCM]) or 3..5 ([PNO] black-key)
    move.w  d6,d2
    cmpi.w  #12,d2
    blt.w   .CscMod
    subi.w  #12,d2
.CscMod:
    clr.w   d3
    btst    d2,d4
    beq.w   .CscPno
    moveq   #1,d3
    tst.w   d6
    bne.w   .CscLive
    cmpi.w  #2,RAM_ROOT_HILITE
    bge.w   .CscLive
    moveq   #2,d3
.CscLive:
    cmpi.w  #3,RAM_MODE
    beq.w   .CscLead
    move.w  RAM_ACTIVE_MASK,d1
    btst    d2,d1
    beq.w   .CscLead
    moveq   #2,d3
.CscLead:
    cmp.w   RAM_LEAD_PC,d2
    bne.w   .CscPno
    moveq   #2,d3
.CscPno:
    cmpi.w  #1,RAM_MODE
    bne.w   .CscDone
    move.w  d2,d1
    add.w   d5,d1
    cmpi.w  #12,d1
    blt.w   .CscAbs
    subi.w  #12,d1
.CscAbs:
    lea     BlackKeyMask,a5
    tst.b   (a5,d1.w)
    beq.w   .CscDone
    addq.w  #3,d3
.CscDone:
    rts
CalcBookWedgeState:
    clr.w   d3
    btst    d6,d4
    beq.w   .CwsRet
    moveq   #1,d3
    tst.w   d6
    bne.w   .CwsLive
    tst.w   RAM_ROOT_HILITE
    bne.w   .CwsLive
    moveq   #2,d3
.CwsLive:
    cmpi.w  #3,RAM_MODE
    beq.w   .CwsLead
    move.w  RAM_ACTIVE_MASK,d1
    btst    d6,d1
    beq.w   .CwsLead
    moveq   #2,d3
.CwsLead:
    cmp.w   RAM_LEAD_PC,d6
    bne.w   .CwsRet
    moveq   #2,d3
.CwsRet:
    rts
ClearPlaneBXL:
    tst.w   RAM_MENU_OPEN
    bne.w   .CpbxRet
    moveq   #15,d5
    move.w  #(4*64+1)*2,d2
.CpbxRow:
    move.w  d2,d1
    jsr     SetPlaneB
    moveq   #15,d3
.CpbxCol:
    move.w  #$0000,VDP_DATA
    dbf     d3,.CpbxCol
    addi.w  #128,d2
    dbf     d5,.CpbxRow
.CpbxRet:
    rts
DrawPlaneBXL:
    tst.w   RAM_MENU_OPEN
    bne.w   .DpbxRet
    lea     RAM_NOTE_BUF+20,a3
    moveq   #0,d6
.DpbxStLp:
    jsr     CalcBookWedgeState
    move.b  d3,(a3,d6.w)
    addq.w  #1,d6
    cmpi.w  #12,d6
    blt.w   .DpbxStLp
    lea     BookPlaneBXLMap,a2
    lea     BookPlaneBXLLUT,a4
    move.w  #(4*64+1)*2,d2          ; Row 4, Col 1 -> uses Row 4 gap cleanly (X=8..136, Y=32..160)
    moveq   #15,d5
.DpbxRow:
    move.w  d2,d1
    jsr     SetPlaneB
    moveq   #15,d3
.DpbxCol:
    clr.w   d0
    move.b  (a2)+,d0                ; s1
    clr.w   d1
    move.b  (a2)+,d1                ; s2
    move.w  (a2)+,d4                ; lut_off + 2 (0 = empty)
    beq.w   .DpbxWr
    subq.w  #2,d4
    clr.w   d6
    move.b  (a3,d0.w),d6
    mulu.w  #3,d6
    clr.w   d0
    move.b  (a3,d1.w),d0
    add.w   d0,d6
    add.w   d6,d6
    add.w   d6,d4
    move.w  (a4,d4.w),d4
.DpbxWr:
    move.w  d4,VDP_DATA
    dbf     d3,.DpbxCol
    addi.w  #128,d2
    dbf     d5,.DpbxRow
.DpbxRet:
    rts
SetPlaneB:
    andi.l  #$0000FFFF,d1
    ori.w   #$6000,d1
    swap    d1
    ori.l   #$00000003,d1
    move.l  d1,VDP_CTRL
    rts
PrintMenuStr:
    cmpi.w  #$0001,d3               ; Disabled Row 16 sentinel ($0001) -> dimmed grey tiles + Pal 3 ; [INST-v369]
    beq.w   .PrintMenuDim
    clr.w   d0
    move.b  (a0)+,d0
    addi.w  #$0050,d0
    or.w    d3,d0
    move.w  d0,VDP_DATA
    dbf     d1,PrintMenuStr
    rts
.PrintMenuDim:
    clr.w   d0
    move.b  (a0)+,d0
    subi.w  #$20,d0
    lea     AsciiToDimTile,a1
    move.b  (a1,d0.w),d0
    addi.w  #$E5F0,d0               ; Pal 3 ($E000) + dimmed tile base ($05F0)
    move.w  d0,VDP_DATA
    dbf     d1,.PrintMenuDim
    rts
; 14 Font1BPP indices (ASCII - $20) for ' ','(',')','/','0',':','A','C','E','I','N','S','T','X':
DimmedGlyphIdx: dc.b 0,8,9,15,16,26,33,35,37,41,46,51,52,56
AsciiToDimTile:
    dc.b 0,0,0,0,0,0,0,0,1,2,0,0,0,0,0,3
    dc.b 4,0,0,0,0,0,0,0,0,0,5,0,0,0,0,0
    dc.b 0,6,0,7,0,8,0,0,0,9,0,0,0,0,10,0
    dc.b 0,0,0,11,12,0,0,0,13,0,0,0,0,0,0,0
PrintHexByteB:
    move.w  d2,d0
    lsr.w   #4,d0
    jsr     .NibB
    move.w  d2,d0
.NibB:
    andi.w  #$000F,d0
    cmpi.w  #10,d0
    blt.w   .DigB
    addi.w  #'A'-10,d0
    bra.w   .OutB
.DigB:
    addi.w  #'0',d0
.OutB:
    addi.w  #$0050,d0
    ori.w   #$A000,d0
    move.w  d0,VDP_DATA
    rts
GetMenuPageTable:
    move.w  RAM_MENU_PAGE,d0
    cmpi.w  #1,d0
    beq.w   .GmpP2
    cmpi.w  #2,d0
    beq.w   .GmpP3
    cmpi.w  #3,d0                   ; Page 4 (INST): 5 focus targets (GTR,PNO,PCM,RST,EX); [INST-v359]
    beq.w   .GmpP4
    lea     MenuPage1IDs,a2
    moveq   #24,d4                  ; Page 1: IDs 0..21 + RESET ALL (26) + EXIT MENU (27)
    rts
.GmpP2:                                                 ;same ; Page 2 table loader
    lea     MenuPage2IDs,a2                             ;same ; Point a2 to Page 2 IDs
    moveq   #16,d4              ; Page 2: 13 settings + secret [ ] + RESET + EXIT ; [GM-v370]
    rts                                                 ;same ; Return
.GmpP3:                                                 ;same ; Page 3 table loader
    lea     MenuPage3IDs,a2                             ;same ; Point a2 to Page 3 IDs
    moveq   #8,d4               ; Page 3: IDs 30, 37..40, 42 + RESET + EXIT     ; [EXP-v340]
    rts                                                 ;same ; Return
.GmpP4:                                                 ; Page 4 (INST) table loader  ; [INST-v359]
    lea     MenuPage3IDs,a2                             ; Dummy pointer (unused on P4)  ; [INST-v359]
    moveq   #5,d4               ; 5 focus rows: 0=GTR, 1=PNO, 2=PCM, 3=RESET, 4=EXIT    ; [INST-v359]
    rts                                                 ; Return                      ; [INST-v359]
MenuPage1IDs:                                           ;same ; Page 1 setting IDs
    dc.b 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,26,27 ;same
MenuPage2IDs:                                           ;same ; Page 2 setting IDs
    dc.b 22,23,24,25,28,31,32,29,33,43,34,36,35,41,26,27 ; Page 2 + ID 43 GM BANK            ; [GM-v370]
MenuPage3IDs:                                           ;same ; Page 3 setting IDs
    dc.b 30,37,38,40,39,42,26,27 ; Page 3: NUT, ROOT, LINK, SRC, PORT 1, EXP    ; [EXP-v340]
    even
DrawSettingsOverlay:
    tst.w   RAM_MENU_OPEN
    beq.w   ClearPlaneB
    move.l  #$58000003,VDP_CTRL
    move.w  #128+4,VDP_DATA         ; Sonic emblem flanking Row 1 tab bar
    move.w  #$0501,VDP_DATA
    move.w  #$E0B0,VDP_DATA
    move.w  #128+40,VDP_DATA
    move.w  #128+4,VDP_DATA         ; Tails emblem flanking Row 1 tab bar
    move.w  #$0500,VDP_DATA
    move.w  #$E0B4,VDP_DATA
    move.w  #128+264,VDP_DATA
    move.w  #(0*64+4)*2,d1        ; Row 0: Top border (Cols 4..35, 32 tiles)
    jsr     SetPlaneB
    move.w  #$A06D,VDP_DATA
    moveq   #29,d0
.TopRule:
    move.w  #$A069,VDP_DATA
    dbf     d0,.TopRule
    move.w  #$A06E,VDP_DATA
    move.w  #(1*64+4)*2,d1        ; Row 1: PAGE 1  PAGE 2  PAGE 3  INST (4 tabs)      ; [INST-v359]
    jsr     SetPlaneB
    move.w  #$A06B,VDP_DATA         ; Col 4 left border
    move.w  #$A070,VDP_DATA         ; Col 5 space                                     ; [INST-v363]
    move.w  #$A070,VDP_DATA         ; Col 6 space so Sonic sprite clears PAGE 1 P!    ; [INST-v363]
    move.w  #$A000,d3
    tst.w   RAM_MENU_PAGE
    bne.w   .Tab1AttrOK
    move.w  #$C000,d3               ; Active Page 1 white
.Tab1AttrOK:
    lea     Page1TabTxt,a0
    moveq   #5,d1                   ; Cols 6..11: PAGE 1
    jsr     PrintMenuStr
    move.w  #$A070,VDP_DATA         ; Col 12 space
    move.w  #$A000,d3
    cmpi.w  #1,RAM_MENU_PAGE
    bne.w   .Tab2AttrOK
    move.w  #$C000,d3               ; Active Page 2 white
.Tab2AttrOK:
    lea     Page2TabTxt,a0
    moveq   #5,d1                   ; Cols 14..19: PAGE 2
    jsr     PrintMenuStr
    move.w  #$A070,VDP_DATA         ; Col 20 space
    move.w  #$A000,d3
    cmpi.w  #2,RAM_MENU_PAGE
    bne.w   .Tab3AttrOK
    move.w  #$C000,d3               ; Active Page 3 white
.Tab3AttrOK:
    lea     Page3TabTxt,a0
    moveq   #5,d1                   ; Cols 22..27: PAGE 3
    jsr     PrintMenuStr
    move.w  #$A070,VDP_DATA         ; Col 28 space
    move.w  #$A070,VDP_DATA         ; Col 31 space
    move.w  #$A000,d3
    cmpi.w  #3,RAM_MENU_PAGE
    bne.w   .Tab4AttrOK
    move.w  #$8000,d3               ; Active INST tab: crisp white on $0002 navy!     ; [INST-v367]
.Tab4AttrOK:
    lea     Page4TabTxt,a0
    moveq   #3,d1                   ; Cols 30..33: INST
    jsr     PrintMenuStr
    move.w  #$A070,VDP_DATA         ; Col 33 space
    move.w  #$A070,VDP_DATA         ; Col 34 space -> pushes | right (-->) to Col 35!
    move.w  #$A06C,VDP_DATA         ; Col 35 right border
    cmpi.w  #3,RAM_MENU_PAGE        ; Is active tab Page 4 (INST)?                      ; [INST-v359]
    beq.w   DrawInstPage4Overlay    ; Draw pure-black 3-box rolling instrument wheel!   ; [INST-v359]
    jsr     GetMenuPageTable        ; a2 -> page ID bytes, d4 = row count
    clr.w   d5                      ; d5 = index on active page (0..d4-1)
.MenuRowLp:
    move.w  d4,d0
    subq.w  #2,d0                   ; Pin RESET ALL (d4-2) -> Row 24, EXIT MENU (d4-1) -> Row 25
    cmp.w   d0,d5
    blt.w   .NormalRowY
    sub.w   d0,d5
    move.w  #24,d1
    add.w   d5,d1
    add.w   d0,d5
    bra.w   .SetRowAddr
.NormalRowY:                                            ;same ; Compute VDP Row Y for menu item
    move.w  #2,d1                                       ;same ; Base top row Y = 2
    add.w   d5,d1                                       ;same ; Add page row index d5
    cmpi.b  #41,(a2,d5.w)       ; Is this secret Easter-egg Row ID 41? ; [EGG-v339]
    bne.w   .SetRowAddr         ; No -> use normal sequential row Y ; [EGG-v339]
    moveq   #23,d1              ; Pin secret [ ] row to Row 23 (above RESET ALL!) ; [EGG-v339]
.SetRowAddr:
    lsl.w   #7,d1
    addq.w  #8,d1                   ; Col 4 (offset 8 bytes)
    jsr     SetPlaneB
    move.w  #$A06B,VDP_DATA
    move.w  #$A000,d3
    move.w  #$A070,d4
    cmp.w   RAM_MENU_ROW,d5
    bne.w   .RowAttrOK
    move.w  #$C000,d3
    move.w  #$C08E,d4
.RowAttrOK:
    move.w  #$A070,VDP_DATA
    move.w  d4,VDP_DATA
    move.w  #$A070,VDP_DATA
    clr.w   d6
    move.b  (a2,d5.w),d6            ; d6 = actual 0..27 setting ID
    cmpi.w  #16,d6                  ; Grey out ID 16 (EXT INST) when no external bank loaded
    bne.w   .RowLblOK
    moveq   #HAS_EXT_INST,d0
    bne.w   .RowLblOK
    move.w  #$0001,d3
.RowLblOK:
    move.w  d6,d0
    mulu.w  #14,d0
    lea     SingleMenuLabels,a0
    adda.l  d0,a0
    moveq   #13,d1
    jsr     PrintMenuStr
    lea     .ValJumpTable,a0
    move.w  d6,d0
    lsl.w   #2,d0
    move.l  (a0,d0.w),a0
    jmp     (a0)
.ValJumpTable:
    dc.l .ValHarm,.ValRoot,.ValPcmDly,.ValPcmPrio,.ValTuneK,.ValPalFix,.ValRingChime
    dc.l .ValLfoSpeed,.ValArpDir,.ValStereoRow,.ValTempRow,.ValTempRotRow,.ValMenuARow,.ValVisRow
    dc.l .ValNutRow,.ValP1ABCRow,.ValExtInstRow,.ValGtrWarpRow,.ValPnoWarpRow,.ValAutoVibRow
    dc.l .ValDetuneRow,.ValScaleOrderRow,.ValColorRow,.ValMidiModeRow,.ValMidiKeysRow
    dc.l .ValPort2ModeRow,.ValResetRow,.ValExitRow,.ValMidiSustainRow,.ValMidiChanRow,.ValNutColorRow
    dc.l .ValLatchCapRow,.ValSusHudRow,.ValGmPatchSrcRow,.ValGmDrumsRow,.ValGmVelRow,.ValGmCcMixRow,.ValRootStepRow,.ValLinkRoleRow,.ValPort1ModeRow,.ValLinkSrcRow,.ValMandoEggRow,.ValExpLinkRow,.ValGmBankRow ; [GM-v370]
.ValExitRow:
    lea     ValExitTxt,a0
    moveq   #12,d1
    jsr     PrintMenuStr
    bra.w   .RowEnd
.ValHarm:
    move.w  RAM_HARM_INT,d0
    lea     ValHarmNames,a0
    bra.w   .PrintVal13
.ValRoot:
    move.w  RAM_ROOT_HILITE,d0
    lea     ValRootNames,a0
    bra.w   .PrintVal13
.ValPcmDly:
    move.w  RAM_PCM_DLY_MODE,d0
    lea     ValPcmDlyNames,a0
    bra.w   .PrintVal13
.ValPcmPrio:
    move.w  RAM_PCM_NOTE_PRIO,d0
    lea     ValPcmPrioNames,a0
    bra.w   .PrintVal13
.ValTuneK:
    move.w  RAM_PCM_TUNE_K,d0
    andi.l  #$0000FFFF,d0
    divu.w  #100,d0
    move.w  d0,d1
    addi.w  #'0'+$50,d1
    or.w    d3,d1
    move.w  d1,VDP_DATA
    swap    d0
    andi.l  #$0000FFFF,d0
    divu.w  #10,d0
    move.w  d0,d1
    addi.w  #'0'+$50,d1
    or.w    d3,d1
    move.w  d1,VDP_DATA
    swap    d0
    addi.w  #'0'+$50,d0
    or.w    d3,d0
    move.w  d0,VDP_DATA
    lea     ValNtscTag,a0
    tst.w   RAM_IS_PAL
    beq.w   .VtkTag
    lea     ValPalTag,a0
.VtkTag:
    moveq   #9,d1
    jsr     PrintMenuStr
    bra.w   .RowEnd
.ValPalFix:
    lea     ValOffTxt,a0
    tst.w   RAM_PAL_TEMPO_FIX
    beq.w   .VpfPr
    lea     ValAutoTxt,a0
.VpfPr:
    moveq   #12,d1
    jsr     PrintMenuStr
    bra.w   .RowEnd
.ValRingChime:
    move.w  RAM_RING_CHIME,d0
    lea     ValChimeNames,a0
    bra.w   .PrintVal13
.ValLfoSpeed:
    move.w  RAM_LFO_SPEED,d0
    lea     ValLfoNames,a0
    bra.w   .PrintVal13
.ValArpDir:
    move.w  RAM_ARP_DIR,d0
    lea     ValArpDirNames,a0
    bra.w   .PrintVal13
.ValStereoRow:
    move.w  RAM_STEREO_MODE,d0
    lea     ValStereoNames,a0
    bra.w   .PrintVal13
.ValTempRow:
    move.w  RAM_TEMPERAMENT,d0
    lea     ValTempNames,a0
    bra.w   .PrintVal13
.ValTempRotRow:
    move.w  RAM_TEMP_ROT,d0
    lea     ValTempRotNames,a0
    bra.w   .PrintVal13
.ValMenuARow:
    move.w  RAM_MENU_A_ACT,d0
    lea     ValMenuANames,a0
    bra.w   .PrintVal13
.ValVisRow:
    move.w  RAM_VIS_STYLE,d0
    lea     ValVisNames,a0
    bra.w   .PrintVal13
.ValNutRow:
    move.w  RAM_NUT_STYLE,d0
    andi.w  #3,d0
    lea     ValNutNames,a0
    bra.w   .PrintVal13
.ValP1ABCRow:
    move.w  RAM_P1_ABC_NOTES,d0
    andi.w  #1,d0
    lea     ValP1ABCNames,a0
    bra.w   .PrintVal13
.ValExtInstRow:
    moveq   #HAS_EXT_INST,d0
    bne.w   .ValExtAvail
    move.w  #$0001,d3
    lea     ValExtNaTxt,a0
    moveq   #12,d1
    jsr     PrintMenuStr
    bra.w   .RowEnd
.ValExtAvail:
    move.w  RAM_EXT_INST_ON,d0
    andi.w  #1,d0
    lea     ValExtNames,a0
    bra.w   .PrintVal13
.ValGtrWarpRow:
    move.w  RAM_GTR_WARP,d0
    andi.w  #3,d0
    lea     ValOpWarpNames,a0
    bra.w   .PrintVal13
.ValPnoWarpRow:
    move.w  RAM_PNO_WARP,d0
    andi.w  #3,d0
    lea     ValOpWarpNames,a0
    bra.w   .PrintVal13
.ValAutoVibRow:
    move.w  RAM_AUTO_VIB,d0
    cmpi.w  #9,d0
    blt.w   .VavOk
    clr.w   d0
.VavOk:
    lea     ValAutoVibNames,a0
    bra.w   .PrintVal13
.ValDetuneRow:
    move.w  RAM_VOICE_DETUNE,d0
    cmpi.w  #9,d0
    blt.w   .VdtOk
    clr.w   d0
.VdtOk:
    lea     ValDetuneNames,a0
    bra.w   .PrintVal13
.ValScaleOrderRow:
    move.w  RAM_SCALE_ORDER,d0
    cmpi.w  #4,d0
    blt.w   .VsoOk
    clr.w   d0
.VsoOk:
    lea     ValScaleOrderNames,a0
    bra.w   .PrintVal13
.ValColorRow:
    move.w  RAM_PAL_IDX,d0
    cmpi.w  #5,d0
    blt.w   .VctOk
    clr.w   d0
.VctOk:
    lea     ValColorNames,a0
    bra.w   .PrintVal13
.ValMidiModeRow:                    ; Render ID 23 value (0..2) ; [GM-v322]
    move.w  RAM_MIDI_MODE,d0    ; Load MIDI MODE (0..2) ; [GM-v322]
    cmpi.w  #3,d0               ; Guard range 0..2 ; [GM-v322]
    blt.w   .VmmOk              ; Valid ; [GM-v322]
    clr.w   d0                  ; Fallback 0 ; [GM-v322]
.VmmOk:                         ; Valid MIDI MODE index ; [GM-v322]
    lea     ValMidiModeNames,a0 ; Point a0 to 13-char strings ; [GM-v322]
    bra.w   .PrintVal13         ; Print 13-char value ; [GM-v322]
.ValGmBankRow:                      ; Render ID 43 GM BANK value                      ; [GM-v370]
    move.w  RAM_GM_BANK_SEL,d0  ; Load selected GM BANK (0=WOPN, 1..N=TFI pack)       ; [GM-v370]
    lea     GmBankNames,a0      ; Point a0 to 13-char GM bank label table             ; [GM-v370]
    bra.w   .PrintVal13         ; Print 13-char GM bank name                          ; [GM-v370]
.ValGmPatchSrcRow:                  ; Render ID 33 value (0..2) ; [GM-v322]
    move.w  RAM_GM_PATCH_SRC,d0 ; Load GM PATCH SRC (0..2) ; [GM-v322]
    cmpi.w  #3,d0               ; Guard range 0..2 ; [GM-v322]
    blt.w   .VgpsOk             ; Valid ; [GM-v322]
    clr.w   d0                  ; Fallback 0 ; [GM-v322]
.VgpsOk:                        ; Valid GM PATCH SRC index ; [GM-v322]
    lea     ValGmSrcNames,a0    ; Point a0 to 13-char strings ; [GM-v322]
    bra.w   .PrintVal13         ; Print 13-char value ; [GM-v322]
.ValGmDrumsRow:                     ; Render ID 34 value (0..2) ; [GM-v322]
    move.w  RAM_GM_DRUMS_CH10,d0; Load GM DRUMS CH10 (0..2) ; [GM-v322]
    cmpi.w  #3,d0               ; Guard range 0..2 ; [GM-v322]
    blt.w   .VgdcOk             ; Valid ; [GM-v322]
    clr.w   d0                  ; Fallback 0 ; [GM-v322]
.VgdcOk:                        ; Valid GM DRUMS CH10 index ; [GM-v322]
    lea     ValGmDrumsNames,a0  ; Point a0 to 13-char strings ; [GM-v322]
    bra.w   .PrintVal13         ; Print 13-char value ; [GM-v322]
.ValLinkRoleRow:                    ; Render ID 38 value (0..3) ; [LINK-v328]
    move.w  RAM_LINK_ROLE,d0    ; Load LINK ROLE (0..3) ; [LINK-v328]
    cmpi.w  #4,d0               ; Guard range 0..3 ; [LINK-v328]
    blt.w   .VlrOk              ; Valid ; [LINK-v327]
    clr.w   d0                  ; Fallback 0 ; [LINK-v327]
.VlrOk:                         ; Valid LINK ROLE index ; [LINK-v327]
    lea     ValLinkRoleNames,a0 ; Point a0 to 13-char strings ; [LINK-v327]
    bra.w   .PrintVal13         ; Print 13-char value ; [LINK-v327]
.ValPort1ModeRow:                   ; Render ID 39 value (0..2) ; [TAP-v334]
    move.w  RAM_PORT1_MODE,d0   ; Load PORT 1 MODE (0..2) ; [TAP-v334]
    cmpi.w  #3,d0               ; Guard range 0..2 ; [TAP-v334]
    blt.w   .Vp1Ok              ; Valid ; [TAP-v334]
    clr.w   d0                  ; Fallback 0 ; [TAP-v334]
.Vp1Ok:                         ; Valid PORT 1 MODE index ; [TAP-v334]
    lea     ValPort1ModeNames,a0; Point a0 to 13-char strings ; [TAP-v334]
    bra.w   .PrintVal13         ; Print 13-char value ; [TAP-v334]
.ValLinkSrcRow:                     ; Render ID 40 value (0..2) ; [TAP-v334]
    move.w  RAM_LINK_SRC,d0     ; Load LINK SOURCE (0..2) ; [TAP-v334]
    cmpi.w  #3,d0               ; Guard range 0..2 ; [TAP-v334]
    blt.w   .VlsOk              ; Valid ; [TAP-v334]
    clr.w   d0                  ; Fallback 0 ; [TAP-v334]
.VlsOk:                         ; Valid LINK SOURCE index ; [TAP-v334]
    lea     ValLinkSrcNames,a0  ; Point a0 to 13-char strings ; [TAP-v334]
    bra.w   .PrintVal13         ; Print 13-char value ; [TAP-v334]
.ValExpLinkRow:                     ; Render ID 42 value (0..2)                     ; [EXP-v340]
    move.w  RAM_EXP_LINK_ON,d0  ; Load EXP PORT LINK mode (0..2)                ; [EXP-v340]
    cmpi.w  #3,d0               ; Guard range 0..2                              ; [EXP-v340]
    blt.w   .VelOk              ; Valid 0..2                                    ; [EXP-v340]
    clr.w   d0                  ; Fallback 0 (OFF DEFAULT)                      ; [EXP-v340]
.VelOk:                         ; Valid EXP PORT LINK index                     ; [EXP-v340]
    lea     ValExpLinkNames,a0  ; Point a0 to 13-char strings                   ; [EXP-v340]
    bra.w   .PrintVal13         ; Print 13-char value                           ; [EXP-v340]
.ValMandoEggRow:                                        ;same ; Draw secret symbol ; [EGG-v339]
    move.w  #(23*64+16)*2,d1    ; Target Row 23 Col 17 (inside [ ] brackets) ; [EGG-v381]
    jsr     SetPlaneB           ; Position VDP write pointer at Row 23 Col 18 ; [EGG-v339]
    move.w  RAM_MANDOLIN_XYZ,d0 ; Load secret tier (0= , 1=*, 2=+, 3=-) ; [EGG-v339]
    andi.w  #3,d0               ; Mask 0..3 ; [EGG-v339]
    lea     MandoSymChars,a0    ; Lookup symbol ASCII byte ; [EGG-v339]
    clr.w   d1                  ; Clear high byte ; [EGG-v339]
    move.b  (a0,d0.w),d1        ; Load symbol character ; [EGG-v339]
    addi.w  #$0050,d1           ; Convert ASCII -> Plane B font tile index ; [EGG-v339]
    or.w    d3,d1               ; Apply active row highlight palette ; [EGG-v339]
    move.w  d1,VDP_DATA         ; Write symbol inside [ ] brackets ; [EGG-v339]
    move.w  #(23*64+22)*2,d1    ; Restore VDP pointer to Row 23 Col 22 ; [EGG-v339]
    jsr     SetPlaneB           ; Resume normal right-side row padding ; [EGG-v339]
    clr.w   d0                  ; Blank 13-char right column ; [EGG-v339]
    lea     ValMandoEggNames,a0 ; Point a0 to 13 spaces ; [EGG-v339]
    bra.w   .PrintVal13         ; Finish row cleanly ; [EGG-v339]
.ValRootStepRow:                                        ;same ; Render ID 37 value ; [UI-v325]
    move.w  RAM_ROOT_STEP,d0    ; Load ROOT STEP mode (0..4) ; [UI-v325]
    cmpi.w  #5,d0               ; Guard range 0..4 ; [UI-v325]
    blt.w   .VrsOk              ; Valid ; [UI-v325]
    clr.w   d0                  ; Fallback 0 ; [UI-v325]
.VrsOk:                         ; Valid ROOT STEP index ; [UI-v325]
    lea     ValRootStepNames,a0 ; Point a0 to 13-char strings ; [UI-v325]
    bra.w   .PrintVal13         ; Print 13-char value ; [UI-v325]
.ValGmCcMixRow:                     ; Render ID 36 value (0..1) ; [GM-v324]
    move.w  RAM_GM_CC_MIX,d0    ; Load GM CC7/CC10 flag (0..1) ; [GM-v324]
    andi.w  #1,d0               ; Mask 0..1 ; [GM-v324]
    lea     ValGmCcMixNames,a0  ; Point a0 to 13-char strings ; [GM-v324]
    bra.w   .PrintVal13         ; Print 13-char value ; [GM-v324]
.ValGmVelRow:                       ; Render ID 35 value (0..1) ; [GM-v322]
    move.w  RAM_GM_VELOCITY,d0  ; Load MIDI VELOCITY (0..1) ; [GM-v322]
    andi.w  #1,d0               ; Mask 0..1 ; [GM-v322]
    lea     ValGmVelNames,a0    ; Point a0 to 13-char strings ; [GM-v322]
    bra.w   .PrintVal13         ; Print 13-char value ; [GM-v322]
.ValMidiKeysRow:
    move.w  RAM_MIDI_KEYS,d0
    andi.w  #3,d0
    lea     ValMidiKeysNames,a0
    bra.w   .PrintVal13
.ValMidiSustainRow:                 ; Render ID 28 value (7 sustain modes) ; [MIDI-v312]
    move.w  RAM_MIDI_SUSTAIN,d0 ; Load sustain mode (0..6)
    cmpi.w  #7,d0               ; Guard against out-of-range value
    blt.w   .VmsOk              ; Valid 0..6
    clr.w   d0                  ; Fallback to 0 (OFF)
.VmsOk:
    lea     ValMidiSusNames,a0  ; Point a0 to 13-char Sustain option strings
    bra.w   .PrintVal13         ; Print 13-char value and close row
.ValMidiChanRow:                    ; Render ID 29 value (ALL (OMNI) or CH 01..16)
    move.w  RAM_MIDI_CHAN,d0    ; Load 0 (OMNI) or 1..16 (CH 01..16)
    cmpi.w  #17,d0              ; Guard against out-of-range value
    blt.w   .VmcOk              ; Valid 0..16
    clr.w   d0                  ; Fallback to 0 (ALL (OMNI))
.VmcOk:
    lea     ValMidiChanNames,a0 ; Point a0 to 13-char MIDI channel strings
    bra.w   .PrintVal13         ; Print 13-char value and close row
.ValLatchCapRow:                    ; Render ID 31 value (INFINITE / 12S (720F))
    move.w  RAM_LATCH_CAP,d0
    andi.w  #1,d0
    lea     ValLatchCapNames,a0
    bra.w   .PrintVal13
.ValSusHudRow:                      ; Render ID 32 value (HIDDEN / AUTO / ALWAYS)
    move.w  RAM_SUS_HUD_VIS,d0
    cmpi.w  #3,d0
    blt.w   .VshOk
    clr.w   d0
.VshOk:
    lea     ValSusHudNames,a0
    bra.w   .PrintVal13
.ValNutColorRow:                    ; Render ID 30 value (GREY..EMERALD)
    move.w  RAM_NUT_PRESET,d0   ; Load nut color preset index (0..6)
    cmpi.w  #7,d0               ; Guard against out-of-range value
    blt.w   .VncOk              ; Valid 0..6
    clr.w   d0                  ; Fallback to 0 (GREY)
.VncOk:
    lea     ValNutColorNames,a0 ; Point a0 to 13-char nut color names
    bra.w   .PrintVal13         ; Print 13-char value and close row
.ValPort2ModeRow:
    move.w  RAM_PORT2_MODE,d0
    cmpi.w  #3,d0
    blt.w   .Vp2Ok
    clr.w   d0
.Vp2Ok:
    lea     ValPort2ModeNames,a0
.PrintVal13:
    mulu.w  #13,d0
    adda.l  d0,a0
    moveq   #12,d1
    jsr     PrintMenuStr
    bra.w   .RowEnd
.ValResetRow:
    lea     ValResetTxt,a0
    moveq   #12,d1
    jsr     PrintMenuStr
.RowEnd:
    move.w  #$A06C,VDP_DATA
    addq.w  #1,d5
    jsr     GetMenuPageTable
    cmp.w   d4,d5
    blt.w   .MenuRowLp
    move.w  d4,d5                   ; Fill blank navy rows between last item & Row 24 (RESET ALL)
    cmpi.w  #1,RAM_MENU_PAGE    ; On Page 2, ID 41 jumped from Row 14 -> Row 23 ; [EGG-v339]
    bne.w   .BlankRowLp         ; Pages 1 & 3 are contiguous -> start at d4 ; [EGG-v339]
    moveq   #15,d5              ; Fill vacated Rows 15..22 on Page 2 cleanly! ; [GM-v370]
.BlankPage2Lp:                  ; Page 2 blank loop stopping before Row 23 ; [EGG-v339]
    cmpi.w  #23,d5              ; Stop at Row 23 so secret [ ] box stays visible! ; [EGG-v339]
    bge.w   .DrawFooter         ; Done filling Page 2 blank rows ; [EGG-v339]
    move.w  d5,d1               ; Copy row Y into d1 ; [EGG-v339]
    lsl.w   #7,d1               ; Multiply row by 128 bytes ; [EGG-v339]
    addq.w  #8,d1               ; Col 4 offset ; [EGG-v339]
    jsr     SetPlaneB           ; Set VDP write address ; [EGG-v339]
    move.w  #$A06B,VDP_DATA     ; Left yellow border ; [EGG-v339]
    moveq   #29,d0              ; 30 navy fill tiles ; [EGG-v339]
.BlankP2CellLp:                 ; Fill navy cells ; [EGG-v339]
    move.w  #$A070,VDP_DATA     ; Navy tile ; [EGG-v339]
    dbf     d0,.BlankP2CellLp   ; Next col ; [EGG-v339]
    move.w  #$A06C,VDP_DATA     ; Right yellow border ; [EGG-v339]
    addq.w  #1,d5               ; Next row Y ; [EGG-v339]
    bra.w   .BlankPage2Lp       ; Loop through Row 22 ; [EGG-v339]
.BlankRowLp:
    cmpi.w  #24,d5
    bge.w   .DrawFooter
    move.w  d5,d1
    lsl.w   #7,d1
    addq.w  #8,d1
    jsr     SetPlaneB
    move.w  #$A06B,VDP_DATA
    moveq   #29,d0
.BlankCellLp:
    move.w  #$A070,VDP_DATA
    dbf     d0,.BlankCellLp
    move.w  #$A06C,VDP_DATA
    addq.w  #1,d5
    bra.w   .BlankRowLp
.DrawFooter:
    move.w  #(26*64+4)*2,d1       ; VDP Row 26: Bottom border with P1/P2 monitor (Cols 4..35)
    jsr     SetPlaneB
    move.w  #$B06D,VDP_DATA
    move.w  #$A06A,VDP_DATA
    move.w  #$A070,VDP_DATA
    lea     PortP1Txt,a0
    move.w  #$A000,d3
    moveq   #2,d1
    jsr     PrintMenuStr
    move.w  RAM_PAD_CUR,d2
    jsr     PrintHexByteB
    move.w  #$A07D,VDP_DATA
    move.w  RAM_PAD1_6CUR,d2
    jsr     PrintHexByteB
    lea     PortP2Txt,a0
    moveq   #5,d1
    jsr     PrintMenuStr
    move.w  RAM_PAD2_CUR,d2
    jsr     PrintHexByteB
    move.w  #$A07D,VDP_DATA
    move.w  RAM_PAD2_6CUR,d2
    jsr     PrintHexByteB
    lea     Footer60Tag,a0
    tst.w   RAM_IS_PAL
    beq.w   .FtHz
    lea     Footer50Tag,a0
.FtHz:
    moveq   #6,d1
    jsr     PrintMenuStr
    move.w  #$A070,VDP_DATA
    move.w  #$A06A,VDP_DATA
    move.w  #$B06E,VDP_DATA
    rts
Page4TabTxt:    dc.b 'INST'     ; 4th tab label in Row 1 header bar                   ; [INST-v359]
    even                        ; Keep word alignment                                 ; [INST-v359]
InstStepPatch:                  ; Step patch d0 by d3 (-1/+1) across enabled banks  ; [INST-v359]
    tst.w   d3                  ; Check step direction (-1 back, +1 forward, 0 none)   ; [INST-v359]
    beq.w   .IspDone            ; Zero step -> return unchanged                       ; [INST-v359]
    bmi.w   .IspBack            ; Negative -> step backward                           ; [INST-v359]
    addq.w  #1,d0               ; Step forward +1 patch                               ; [INST-v359]
    cmpi.w  #40,d0              ; Crossed end of built-in CC0 bank (39 -> 40)?        ; [INST-v359]
    bne.w   .IspF256            ; No -> check 255 -> 256 boundary                     ; [INST-v359]
    tst.w   RAM_EXT_INST_ON     ; Is EXT INST enabled?                                ; [INST-v359]
    beq.w   .IspF0              ; Off -> wrap 39 -> 0                                 ; [INST-v359]
    move.w  #128,d0             ; Jump 39 -> first .wopn slot (128)                   ; [INST-v359]
    moveq   #HAS_WOPN_BANK,d1   ; Is .wopn bank compiled in?                          ; [INST-v359]
    bne.w   .IspDone            ; Yes -> land on 128                                  ; [INST-v359]
    move.w  #512,d0             ; No .wopn -> jump 39 straight to first .tfi (512)    ; [INST-v359]
    rts                         ; Return new patch index in d0                        ; [INST-v359]
.IspF256:                       ; Check end of .wopn bank (255 -> 256)                ; [INST-v359]
    cmpi.w  #256,d0             ; Reached 256?                                        ; [INST-v359]
    bne.w   .IspFMax            ; No -> check upper EXT_INST_MAX bound                ; [INST-v359]
    move.w  #EXT_INST_MAX,d1    ; Load highest valid patch index                      ; [INST-v359]
    cmpi.w  #512,d1             ; Are .tfi patches loaded at 512+?                  ; [INST-v359]
    blt.w   .IspF0              ; No -> wrap 255 -> 0                                 ; [INST-v359]
    move.w  #512,d0             ; Yes -> jump 255 -> first .tfi patch (512)           ; [INST-v359]
    rts                         ; Return new patch index in d0                        ; [INST-v359]
.IspFMax:                       ; Check upper library limit EXT_INST_MAX              ; [INST-v359]
    ; WHY: ble.w is signed and fails when EXT_INST_MAX >= 32,768 ($8000)!    ; [FM32-FIX-v405]
    cmpi.w  #EXT_INST_MAX,d0    ; Unsigned upper bound check                          ; [FM32-FIX-v405]
    bls.w   .IspDone            ; Valid <= EXT_INST_MAX (unsigned) -> return d0       ; [FM32-FIX-v405]
.IspF0:                         ; Wrap past top of library back to 0                  ; [INST-v359]
    clr.w   d0                  ; Reset to INST 00                                    ; [INST-v359]
    rts                         ; Return 0                                            ; [INST-v359]
.IspBack:                       ; Step backward -1 patch                              ; [INST-v359]
    subq.w  #1,d0               ; Decrement patch index                               ; [INST-v359]
    cmpi.w  #511,d0             ; Crossed .tfi 512 -> 511 reserved gap?               ; [INST-v359]
    bne.w   .IspB127            ; No -> check 128 -> 127 gap                          ; [INST-v359]
    move.w  #255,d0             ; Jump 512 -> last .wopn patch (255)                  ; [INST-v359]
    moveq   #HAS_WOPN_BANK,d1   ; Is .wopn bank compiled in?                          ; [INST-v359]
    bne.w   .IspDone            ; Yes -> land on 255                                  ; [INST-v359]
    move.w  #39,d0              ; No .wopn -> jump 512 straight to CC0 39             ; [INST-v359]
    rts                         ; Return new patch index in d0                        ; [INST-v359]
.IspB127:                       ; Check .wopn 128 -> 127 reserved CC0 gap             ; [INST-v359]
    cmpi.w  #127,d0             ; Reached 127?                                        ; [INST-v359]
    bne.w   .IspBNeg            ; No -> check below 0                                 ; [INST-v359]
    move.w  #39,d0              ; Jump 128 -> last CC0 patch (39)                     ; [INST-v359]
    rts                         ; Return 39                                           ; [INST-v359]
.IspBNeg:                       ; Check wrap below 0                                  ; [INST-v359]
    ; WHY: tst.w/bpl.w treats $8000..$FFFF (32,768..65,535) as negative! ; [FM32-FIX-v405]
    cmpi.w  #$FFFF,d0           ; Unsigned underflow check (0 - 1 == $FFFF)          ; [FM32-FIX-v405]
    bne.w   .IspDone            ; Valid 0..65,534 -> return d0                      ; [FM32-FIX-v405]
    move.w  #39,d0              ; Default wrap 0 -> 39 when EXT INST is OFF           ; [INST-v359]
    tst.w   RAM_EXT_INST_ON     ; Is EXT INST enabled?                                ; [INST-v359]
    beq.w   .IspDone            ; Off -> return 39                                    ; [INST-v359]
    move.w  #EXT_INST_MAX,d0    ; On -> wrap 0 -> highest valid patch (255 or TFI)    ; [INST-v359]
.IspDone:                       ; Exit InstStepPatch                                  ; [INST-v359]
    rts                         ; Return resolved patch index in d0                   ; [INST-v359]
InstOffsetPatch:                ; Compute neighbor patch at signed offset d2 (-3..+3) ; [INST-v359]
    movem.w d1-d3,-(sp)         ; Save working registers                              ; [INST-v359]
    tst.w   d2                  ; Offset == 0 (center active row)?                    ; [INST-v359]
    beq.w   .IopRet             ; Yes -> return base patch d0 unchanged               ; [INST-v359]
    bpl.w   .IopPos             ; Positive offset (+1..+3) -> step forward            ; [INST-v359]
    neg.w   d2                  ; Negative offset (-1..-3) -> step backward |d2| times; [INST-v359]
    subq.w  #1,d2               ; Loop count = |d2| - 1                               ; [INST-v359]
    moveq   #-1,d3              ; Direction = -1                                      ; [INST-v359]
.IopNegLp:                      ; Backward neighbor walk loop                         ; [INST-v359]
    bsr.w   InstStepPatch       ; Step d0 backward by 1 valid patch                   ; [INST-v359]
    dbf     d2,.IopNegLp        ; Repeat for offset distance                          ; [INST-v359]
    bra.w   .IopRet             ; Done                                                ; [INST-v359]
.IopPos:                        ; Positive offset (+1..+3) -> step forward d2 times   ; [INST-v359]
    subq.w  #1,d2               ; Loop count = d2 - 1                                 ; [INST-v359]
    moveq   #1,d3               ; Direction = +1                                      ; [INST-v359]
.IopPosLp:                      ; Forward neighbor walk loop                          ; [INST-v359]
    bsr.w   InstStepPatch       ; Step d0 forward by 1 valid patch                    ; [INST-v359]
    dbf     d2,.IopPosLp        ; Repeat for offset distance                          ; [INST-v359]
.IopRet:                        ; Exit InstOffsetPatch                                ; [INST-v359]
    movem.w (sp)+,d1-d3         ; Restore registers                                   ; [INST-v359]
    rts                         ; Return neighbor patch index in d0                   ; [INST-v359]
HandleInstPage4Input:           ; Handle Left/Right (+/-1) & A+L/R (+/-10) on Page 4 ; [INST-v359]
    move.w  RAM_MENU_ROW,d5     ; Load focused target (0=GTR,1=PNO,2=PCM,3=RST,4=EXIT) ; [INST-v359]
    cmpi.w  #3,d5               ; Row 3 = RESET ALL on Page 4?                        ; [INST-v359]
    beq.w   InstPage4ResetClose ; Handle Page 4 RESET ALL cleanly                     ; [INST-v360]
    cmpi.w  #4,d5               ; Row 4 = EXIT MENU on Page 4?                        ; [INST-v359]
    beq.w   InstPage4ResetClose ; Handle Page 4 EXIT MENU cleanly                     ; [INST-v360]
    moveq   #1,d6               ; Default wheel step count = 1 patch                  ; [INST-v359]
    btst    #6,RAM_PAD_CUR+1    ; Is Pad 1 Button A held down?                      ; [INST-v359]
    beq.w   .HipChkMode         ; Not held -> check Mode button                       ; [INST-v365]
    move.w  #1,RAM_A_USED       ; Suppress slot cycle on A release                    ; [INST-v359]
    moveq   #10,d6              ; Hold A -> step 10 patches                           ; [INST-v365]
.HipChkMode:                    ; Check Pad 1 Mode button for 100 / 1000 turbo jump   ; [INST-v365]
    btst    #3,RAM_PAD1_6CUR+1  ; Is Pad 1 Mode held down?                          ; [INST-v365]
    beq.w   .HipCntOK           ; Not held -> keep 1 or 10                            ; [INST-v365]
    cmpi.w  #10,d6              ; Are both A + Mode held down together?             ; [INST-v365]
    beq.w   .HipTurbo1000       ; A + Mode -> hyper-jump 1,000 patches!               ; [INST-v365]
    moveq   #100,d6             ; Mode alone -> turbo-jump 100 patches!               ; [INST-v365]
    bra.w   .HipCntOK           ; Execute 100-patch roll                              ; [INST-v365]
.HipTurbo1000:                  ; A + Mode held together                            ; [INST-v365]
    move.w  #1000,d6            ; Hyper-jump 1,000 patches!                           ; [INST-v365]
.HipCntOK:                      ; Dispatch focused drum (0=GTR, 1=PNO, 2=PCM)         ; [INST-v359]
    cmpi.w  #2,d5               ; Focus 2 = PCM wavetable wheel (WAV 00..07)?         ; [INST-v359]
    beq.w   .HipPcm             ; Yes -> roll PCM wavetable                           ; [INST-v359]
    move.w  RAM_GTR_INST,d0     ; Load current [GTR] FM patch index                   ; [INST-v359]
    tst.w   d5                  ; Is GTR focused (0)?                                 ; [INST-v359]
    beq.w   .HipFmLp            ; Yes -> roll RAM_GTR_INST                            ; [INST-v359]
    move.w  RAM_PNO_INST,d0     ; Otherwise PNO focused (1) -> load RAM_PNO_INST      ; [INST-v359]
.HipFmLp:                       ; Roll FM patch wheel d6 times in direction d3        ; [INST-v359]
    subq.w  #1,d6               ; Decrement remaining steps                           ; [INST-v359]
    bmi.w   .HipFmSave          ; Done rolling -> save updated patch index            ; [INST-v359]
    bsr.w   InstStepPatch       ; Advance d0 by 1 valid patch across enabled banks    ; [INST-v359]
    bra.w   .HipFmLp            ; Continue rolling                                    ; [INST-v359]
.HipFmSave:                     ; Store updated GTR or PNO patch & sync live slot   ; [INST-v359]
    tst.w   d5                  ; Was GTR focused (0)?                                ; [INST-v359]
    bne.w   .HipSavePno         ; No -> save PNO                                      ; [INST-v359]
    move.w  d0,RAM_GTR_INST     ; Update saved [GTR] instrument                     ; [INST-v359]
    tst.w   RAM_MODE            ; Is active HUD slot currently [GTR] (0)?             ; [INST-v359]
    bne.w   .HipRedraw          ; No -> redraw overlay only                           ; [INST-v359]
    move.w  d0,RAM_INST_IDX     ; Sync live [GTR] instrument immediately              ; [INST-v359]
    bra.w   .HipRedraw          ; Redraw Plane A HUD & Page 4 wheel                   ; [INST-v359]
.HipSavePno:                    ; Store updated [PNO] instrument                      ; [INST-v359]
    move.w  d0,RAM_PNO_INST     ; Update saved [PNO] instrument                     ; [INST-v359]
    cmpi.w  #1,RAM_MODE         ; Is active HUD slot currently [PNO] (1)?             ; [INST-v359]
    bne.w   .HipRedraw          ; No -> redraw overlay only                           ; [INST-v359]
    move.w  d0,RAM_INST_IDX     ; Sync live [PNO] instrument immediately              ; [INST-v359]
    bra.w   .HipRedraw          ; Redraw Plane A HUD & Page 4 wheel                   ; [INST-v359]
.HipPcm:                        ; Roll [PCM] wavetable wheel (0..PCM_WAV_MAX)         ; [WAV-v384]
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL 32-bit Page 4 PCM wheel roll (>32MB SSF2)     ; [EXP-SSF2-v399]
    bsr.w   ExpStepPcmWave32    ;EXPERIMENTAL Step RAM_PCM_WAV_L d6 times in direction d3   ; [EXP-SSF2-v399]
    bra.w   .HipRedraw          ;EXPERIMENTAL Redraw HUD & Page 4 wheel                     ; [EXP-SSF2-v399]
    else                        ; Standard <=32MB 16-bit Page 4 PCM wheel roll
    move.w  RAM_PCM_WAV,d0      ; Load active PCM wavetable                           ; [WAV-v384]
.HipPcmLp:                      ; Roll PCM wheel d6 times in direction d3             ; [WAV-v384]
    subq.w  #1,d6               ; Decrement remaining steps                           ; [WAV-v384]
    bmi.w   .HipPcmSave         ; Done rolling -> save updated wave index             ; [WAV-v384]
    add.w   d3,d0               ; Step d0 by -1 or +1                                 ; [WAV-v384]
    bpl.w   .HipPcmMax          ; Still >= 0 -> check upper bound                     ; [WAV-v384]
    jsr     GetActivePcmMax     ; d0 = 16 (EXT OFF) or PCM_WAV_MAX (EXT ON)           ; [WAV-v389]
    bra.w   .HipPcmLp           ; Next roll step                                      ; [WAV-v389]
.HipPcmMax:                     ; Upper bound check                                   ; [WAV-v389]
    move.w  d0,-(sp)            ; Save candidate wave index                           ; [WAV-v389]
    jsr     GetActivePcmMax     ; d0 = active max                                     ; [WAV-v389]
    move.w  d0,d1               ; d1 = active max                                     ; [WAV-v389]
    move.w  (sp)+,d0            ; Restore candidate wave index                        ; [WAV-v389]
    cmp.w   d1,d0               ; Within 0..active max?                               ; [WAV-v389]
    ble.w   .HipPcmLp           ; Valid -> next roll step                             ; [WAV-v389]
    clr.w   d0                  ; Wrap past PCM_WAV_MAX -> 0                          ; [WAV-v384]
    bra.w   .HipPcmLp           ; Next roll step                                      ; [WAV-v384]
.HipPcmSave:                    ; Store updated PCM wavetable & sync live slot        ; [INST-v359]
    move.w  d0,RAM_PCM_WAV      ; Update saved [PCM] wavetable                      ; [INST-v359]
    cmpi.w  #2,RAM_MODE         ; Is active HUD slot currently [PCM] (2)?             ; [INST-v359]
    bne.w   .HipRedraw          ; No -> redraw overlay only                           ; [INST-v359]
    move.w  d0,RAM_INST_IDX     ; Sync live [PCM] wavetable immediately               ; [INST-v359]
    endc                        ;EXPERIMENTAL End >32MB vs <=32MB .HipPcm                   ; [EXP-SSF2-v399]
.HipRedraw:                     ; Refresh Plane A HUD & Page 4 rolling wheel          ; [INST-v359]
    jsr     DrawScreen          ; Redraws both Plane A HUD and Plane B Page 4         ; [INST-v359]
    rts                         ; Return to MainLoop                                  ; [INST-v359]
DrawInstBoxRow:                 ; Render 1 wheel row (focused=black, unfocused=navy)  ; [INST-v371]
    move.w  d5,d1               ; Screen row Y (2..22)                                ; [INST-v359]
    lsl.w   #7,d1               ; Row byte offset (Y * 128)                           ; [INST-v359]
    addq.w  #8,d1               ; Col 4 left border offset                            ; [INST-v359]
    jsr     SetPlaneB           ; Point VDP write address to Plane B row              ; [INST-v359]
    move.w  d4,VDP_DATA         ; Col 4: yellow $A06B border or white-lit badge char ; [INST-v359]
    move.w  d5,d1               ; Compute box index (0=GTR, 1=PNO, 2=PCM) from row Y  ; [INST-v371]
    subq.w  #2,d1               ; Rows 2..8->0..6, 10..16->8..14, 18..22->16..20      ; [INST-v371]
    lsr.w   #3,d1               ; 0=GTR, 1=PNO, 2=PCM                                 ; [INST-v371]
    cmp.w   RAM_MENU_ROW,d1     ; Is this box currently focused?                      ; [INST-v371]
    beq.w   .DibrFocused        ; Focused -> pure black ($0000) box interior!         ; [INST-v371]
    move.w  #$A070,VDP_DATA     ; Col 5: deep-navy spacer ($0002 via Pal 1)           ; [INST-v371]
    move.w  #$A070,VDP_DATA     ; Col 6: deep-navy blank cursor space                 ; [INST-v371]
    move.w  #$A070,VDP_DATA     ; Col 7: deep-navy spacer                             ; [INST-v371]
    move.w  #$A000,d3           ; Unfocused neighbor -> yellow on deep navy           ; [INST-v371]
    cmpi.w  #$C000,d6           ; Center selected row of unfocused box?               ; [INST-v371]
    bne.w   .DibrUnfPr          ; Neighbor -> keep yellow on navy                     ; [INST-v371]
    move.w  #$8000,d3           ; Unfocused center row -> white on deep navy ($0002)! ; [INST-v371]
.DibrUnfPr:                     ; Print unfocused box row on deep navy                ; [INST-v371]
    move.w  d1,-(sp)            ; Save box (0..2)                                     ; [INST-v383]
    moveq   #26,d1              ; 27-char name (Cols 8..34)                           ; [INST-v369]
    jsr     PrintMenuStr        ; Write on deep-navy background                       ; [INST-v371]
    move.w  (sp)+,d1            ; Pop box (0..2)                                      ; [INST-v383]
    move.w  #$A000,d3           ; Unfocused center -> yellow digit ($A000)            ; [INST-v383]
    bra.w   .DibrRightCol       ; Draw Col 35 border or octave digit                  ; [INST-v383]
.DibrFocused:                   ; Focused box -> pure-black ($0000) interior!         ; [INST-v371]
    move.w  d1,-(sp)            ; Save box (0..2)                                     ; [INST-v383]
    move.w  #$C070,VDP_DATA     ; Col 5: pure-black box fill ($0000 via Pal 2)        ; [INST-v361]
    move.w  #$C070,d0           ; Default pure-black blank cursor tile                ; [INST-v361]
    cmpi.w  #$C000,d6           ; Center row (offset 0)?                            ; [INST-v361]
    bne.w   .DibrCurOK          ; Neighbor row -> keep blank                          ; [INST-v361]
    move.w  #$C08E,d0           ; Focused box center row -> crisp white '>' cursor  ; [INST-v361]
.DibrCurOK:                     ; Write cursor & 27-character patch name              ; [INST-v359]
    move.w  d0,VDP_DATA         ; Col 6: '>' cursor or pure-black space             ; [INST-v361]
    move.w  #$C070,VDP_DATA     ; Col 7: pure-black box fill                          ; [INST-v361]
    move.w  d6,d3               ; Text attribute: $C000 white or $E000 grey on black  ; [INST-v371]
    moveq   #26,d1              ; Print 27-character instrument name (Cols 8..34)     ; [INST-v369]
    jsr     PrintMenuStr        ; Write 27 characters on pure-black box fill          ; [INST-v369]
    move.w  (sp)+,d1            ; Pop box (0..2)                                      ; [INST-v383]
    move.w  #$C000,d3           ; Focused center -> white digit ($C000)               ; [INST-v383]
.DibrRightCol:                  ; Col 35: octave digit on center row, else '|' border ; [INST-v383]
    cmpi.w  #$C000,d6           ; Center row (offset 0)?                            ; [INST-v383]
    bne.w   .DibrRightBorder    ; Neighbor -> standard yellow '|'                     ; [INST-v383]
    lsl.w   #2,d1               ; Box * 4                                             ; [INST-v383]
    lea     InstOctPtrs,a1      ; Lookup RAM_GTR_OCT / PNO_OCT / PCM_OCT              ; [INST-v383]
    movea.l (a1,d1.w),a1        ; Point a1 to box octave word                         ; [INST-v383]
    move.w  (a1),d0             ; Load octave 1..7                                    ; [INST-v383]
    addi.w  #'0'+$50,d0         ; Convert to Plane B font tile '1'..'7'               ; [INST-v383]
    or.w    d3,d0               ; Apply white ($C000) or yellow ($A000) palette       ; [INST-v383]
    move.w  d0,VDP_DATA         ; Col 35: write octave digit across from T / N / C    ; [INST-v383]
    rts                         ; Return to DrawInstPage4Overlay                      ; [INST-v383]
.DibrRightBorder:               ; Standard yellow right border                        ; [INST-v383]
    move.w  #$A06C,VDP_DATA     ; Col 35: yellow right border                         ; [INST-v359]
    rts                         ; Return to DrawInstPage4Overlay                      ; [INST-v359]
InstOctPtrs: dc.l RAM_GTR_OCT,RAM_PNO_OCT,RAM_PCM_OCT ; 3-slot octave RAM table       ; [INST-v383]
HandleInstPage4Octave:          ; Pad 2 Up/Down changes focused GTR/PNO/PCM octave    ; [INST-v383]
    move.w  RAM_MENU_ROW,d5     ; Focused box (0=GTR, 1=PNO, 2=PCM)                   ; [INST-v383]
    bmi.w   .HipoRet            ; Tab bar (-1) -> ignore                              ; [INST-v383]
    cmpi.w  #3,d5               ; RESET (3) or EXIT (4)?                              ; [INST-v383]
    bge.w   .HipoRet            ; Ignore                                              ; [INST-v383]
    move.w  d5,d1               ; Copy box index (0..2)                               ; [INST-v383]
    lsl.w   #2,d1               ; Box * 4                                             ; [INST-v383]
    lea     InstOctPtrs,a1      ; Lookup RAM_GTR_OCT / PNO_OCT / PCM_OCT              ; [INST-v383]
    movea.l (a1,d1.w),a1        ; Point a1 to focused slot octave word                ; [INST-v383]
    move.w  (a1),d1             ; Load current octave (1..7)                          ; [INST-v383]
    btst    #0,d0               ; Pad 2 Up pressed?                                   ; [INST-v383]
    beq.w   .HipoDn             ; No -> Pad 2 Down                                    ; [INST-v383]
    cmpi.w  #7,d1               ; Already at max octave 7?                            ; [INST-v383]
    bge.w   .HipoRet            ; Yes -> clamp at 7                                   ; [INST-v383]
    addq.w  #1,d1               ; +1 octave                                           ; [INST-v383]
    bra.w   .HipoSave           ; Store & sync                                        ; [INST-v383]
.HipoDn:                        ; Pad 2 Down pressed                                  ; [INST-v383]
    cmpi.w  #1,d1               ; Already at min octave 1?                            ; [INST-v383]
    ble.w   .HipoRet            ; Yes -> clamp at 1                                   ; [INST-v383]
    subq.w  #1,d1               ; -1 octave                                           ; [INST-v383]
.HipoSave:                      ; Save updated slot octave & sync live HUD if active  ; [INST-v383]
    move.w  d1,(a1)             ; Store updated RAM_GTR_OCT / PNO_OCT / PCM_OCT       ; [INST-v383]
    cmp.w   RAM_MODE,d5         ; Does focused box match active HUD slot (0..2)?      ; [INST-v383]
    bne.w   .HipoRedraw         ; No -> redraw overlay only                           ; [INST-v383]
    move.w  d1,RAM_LIVE_OCT     ; Sync live HUD OCT:X immediately                     ; [INST-v383]
.HipoRedraw:                    ; Refresh Plane A HUD & Page 4 border digits          ; [INST-v383]
    jmp     DrawScreen          ; Redraws Plane A & Plane B                           ; [INST-v383]
.HipoRet:                       ; Return                                              ; [INST-v383]
    rts                         ; Return to HandleSettingsInput                       ; [INST-v383]
DrawInstDividerRow:             ; Render full yellow horizontal rule ($A06F) at row d5; [INST-v359]
    move.w  d5,d1               ; Screen row Y (9, 17, or 23)                         ; [INST-v359]
    lsl.w   #7,d1               ; Row byte offset (Y * 128)                           ; [INST-v359]
    addq.w  #8,d1               ; Col 4 left border offset                            ; [INST-v359]
    jsr     SetPlaneB           ; Point VDP write address to Plane B row              ; [INST-v359]
    move.w  #$A06B,VDP_DATA     ; Col 4: yellow left border                           ; [INST-v359]
    moveq   #29,d0              ; 30 horizontal divider rule tiles (Cols 5..34)       ; [INST-v359]
.DidrLp:                        ; Horizontal rule fill loop                           ; [INST-v359]
    move.w  #$A06F,VDP_DATA     ; Yellow horizontal rule tile ($006F)                 ; [INST-v359]
    dbf     d0,.DidrLp          ; Repeat across 30 interior columns                   ; [INST-v359]
    move.w  #$A06C,VDP_DATA     ; Col 35: yellow right border                         ; [INST-v359]
    rts                         ; Return to DrawInstPage4Overlay                      ; [INST-v359]
DrawInstPage4Overlay:           ; Render 3 pure-black rolling boxes + RESET/EXIT      ; [INST-v359]
    jsr     ApplyPalette        ; Ensure Pal 1 & Pal 2 Color 3 == $0000 pure black    ; [INST-v359]
    ; --- BOX 1: GTR (Rows 2..8, offsets -3..+3 around RAM_GTR_INST, badge G/T/R on Rows 4..6) ---
    moveq   #2,d5               ; Start at screen Row 2                               ; [INST-v359]
    moveq   #-3,d7              ; Signed offset -3..+3 around RAM_GTR_INST            ; [INST-v359]
.DipGtrLp:                      ; GTR 7-row rolling drum loop                         ; [INST-v359]
    move.w  RAM_GTR_INST,d0     ; Base [GTR] instrument index                         ; [INST-v359]
    move.w  d7,d2               ; Signed row offset (-3..+3)                          ; [INST-v359]
    bsr.w   InstOffsetPatch     ; Resolve neighbor patch index in d0                  ; [INST-v359]
    ifne    HAS_FM32_BANK       ; THIRTYTWOBIT-FM: resolve Page 4 GTR wheel name via Slot 6 ; [FM32-BANK-v400]
    andi.l  #$0000FFFF,d0       ; THIRTYTWOBIT-FM: zero-extend 16-bit patch index           ; [FM32-BANK-v400]
    jsr     FM32_ResolveNameAddr; THIRTYTWOBIT-FM: map Slot 6 if >=512 & set a0 -> 28B name ; [FM32-BANK-v400]
    else                        ; Standard linear PatchNames lookup
    mulu.w  #28,d0              ; 28-byte PatchNames stride (27 visible chars!)    ; [INST-v369]
    lea     PatchNames,a0       ; Base of PatchNames table                            ; [INST-v359]
    adda.l  d0,a0               ; Point a0 to 24-character patch name                 ; [INST-v359]
    endc                        ; THIRTYTWOBIT-FM: end Page 4 GTR wheel name lookup         ; [FM32-BANK-v400]
    move.w  #$A06B,d4           ; Default yellow left border                          ; [INST-v359]
    move.w  #$E000,d6           ; Yellow neighbor text on pure-black Pal 3 box fill ; [INST-v362]
    tst.w   d7                  ; Is this the center active row (offset 0)?           ; [INST-v359]
    bne.w   .DipGtrNotCtr       ; Neighbor -> keep yellow                             ; [INST-v359]
    move.w  #$C000,d6           ; Center row -> crisp white text + '>' cursor         ; [INST-v359]
.DipGtrNotCtr:                  ; Check vertical G/T/R badge rows (offsets -1, 0, +1) ; [INST-v359]
    cmpi.w  #-1,d7              ; Below offset -1?                                    ; [INST-v359]
    blt.w   .DipGtrDraw         ; Yes -> standard border tile                         ; [INST-v359]
    cmpi.w  #1,d7               ; Above offset +1?                                    ; [INST-v359]
    bgt.w   .DipGtrDraw         ; Yes -> standard border tile                         ; [INST-v359]
    lea     BadgeGtrTiles,a1    ; Point a1 to 'G', 'T', 'R' border tiles            ; [INST-v359]
    move.w  d7,d0               ; Offset -1..+1 -> index 0..2                         ; [INST-v359]
    addq.w  #1,d0               ; Shift -1..+1 -> 0..2                                ; [INST-v359]
    add.w   d0,d0               ; Word byte offset (0, 2, 4)                          ; [INST-v359]
    move.w  (a1,d0.w),d4        ; Load yellow G/T/R border letter                     ; [INST-v359]
    tst.w   RAM_MENU_ROW        ; Is GTR box currently focused (row 0)?               ; [INST-v359]
    bne.w   .DipGtrDraw         ; Not focused -> keep yellow G/T/R                    ; [INST-v359]
    andi.w  #$9FFF,d4           ; Focused -> switch Pal 1 ($A000) -> Pal 2 ($C000)    ; [INST-v359]
    ori.w   #$C000,d4           ; Light up G/T/R badge crisp white!                   ; [INST-v359]
.DipGtrDraw:                    ; Draw GTR wheel row                                  ; [INST-v359]
    bsr.w   DrawInstBoxRow      ; Render row onto Plane B                             ; [INST-v359]
    addq.w  #1,d5               ; Advance screen row Y                                ; [INST-v359]
    addq.w  #1,d7               ; Advance signed offset                               ; [INST-v359]
    cmpi.w  #4,d7               ; Finished offsets -3..+3?                            ; [INST-v359]
    blt.w   .DipGtrLp           ; Loop for all 7 GTR rows                             ; [INST-v359]
    bsr.w   DrawInstDividerRow  ; Row 9: yellow divider rule between GTR and PNO      ; [INST-v359]
    ; --- BOX 2: PNO (Rows 10..16, offsets -3..+3 around RAM_PNO_INST, badge P/N/O on Rows 12..14) ---
    moveq   #10,d5              ; Start at screen Row 10                              ; [INST-v359]
    moveq   #-3,d7              ; Signed offset -3..+3 around RAM_PNO_INST            ; [INST-v359]
.DipPnoLp:                      ; PNO 7-row rolling drum loop                         ; [INST-v359]
    move.w  RAM_PNO_INST,d0     ; Base [PNO] instrument index                         ; [INST-v359]
    move.w  d7,d2               ; Signed row offset (-3..+3)                          ; [INST-v359]
    bsr.w   InstOffsetPatch     ; Resolve neighbor patch index in d0                  ; [INST-v359]
    ifne    HAS_FM32_BANK       ; THIRTYTWOBIT-FM: resolve Page 4 PNO wheel name via Slot 6 ; [FM32-BANK-v400]
    andi.l  #$0000FFFF,d0       ; THIRTYTWOBIT-FM: zero-extend 16-bit patch index           ; [FM32-BANK-v400]
    jsr     FM32_ResolveNameAddr; THIRTYTWOBIT-FM: map Slot 6 if >=512 & set a0 -> 28B name ; [FM32-BANK-v400]
    else                        ; Standard linear PatchNames lookup
    mulu.w  #28,d0              ; 28-byte PatchNames stride (27 visible chars!)    ; [INST-v369]
    lea     PatchNames,a0       ; Base of PatchNames table                            ; [INST-v359]
    adda.l  d0,a0               ; Point a0 to 24-character patch name                 ; [INST-v359]
    endc                        ; THIRTYTWOBIT-FM: end Page 4 PNO wheel name lookup         ; [FM32-BANK-v400]
    move.w  #$A06B,d4           ; Default yellow left border                          ; [INST-v359]
    move.w  #$E000,d6           ; Yellow neighbor text on pure-black Pal 3 box fill ; [INST-v362]
    tst.w   d7                  ; Center active row (offset 0)?                       ; [INST-v359]
    bne.w   .DipPnoNotCtr       ; Neighbor -> keep yellow                             ; [INST-v359]
    move.w  #$C000,d6           ; Center row -> crisp white text + '>' cursor         ; [INST-v359]
.DipPnoNotCtr:                  ; Check vertical P/N/O badge rows (offsets -1, 0, +1) ; [INST-v359]
    cmpi.w  #-1,d7              ; Below offset -1?                                    ; [INST-v359]
    blt.w   .DipPnoDraw         ; Yes -> standard border tile                         ; [INST-v359]
    cmpi.w  #1,d7               ; Above offset +1?                                    ; [INST-v359]
    bgt.w   .DipPnoDraw         ; Yes -> standard border tile                         ; [INST-v359]
    lea     BadgePnoTiles,a1    ; Point a1 to 'P', 'N', 'O' border tiles            ; [INST-v359]
    move.w  d7,d0               ; Offset -1..+1 -> index 0..2                         ; [INST-v359]
    addq.w  #1,d0               ; Shift -1..+1 -> 0..2                                ; [INST-v359]
    add.w   d0,d0               ; Word byte offset (0, 2, 4)                          ; [INST-v359]
    move.w  (a1,d0.w),d4        ; Load yellow P/N/O border letter                     ; [INST-v359]
    cmpi.w  #1,RAM_MENU_ROW     ; Is PNO box currently focused (row 1)?               ; [INST-v359]
    bne.w   .DipPnoDraw         ; Not focused -> keep yellow P/N/O                    ; [INST-v359]
    andi.w  #$9FFF,d4           ; Focused -> switch Pal 1 ($A000) -> Pal 2 ($C000)    ; [INST-v359]
    ori.w   #$C000,d4           ; Light up P/N/O badge crisp white!                   ; [INST-v359]
.DipPnoDraw:                    ; Draw PNO wheel row                                  ; [INST-v359]
    bsr.w   DrawInstBoxRow      ; Render row onto Plane B                             ; [INST-v359]
    addq.w  #1,d5               ; Advance screen row Y                                ; [INST-v359]
    addq.w  #1,d7               ; Advance signed offset                               ; [INST-v359]
    cmpi.w  #4,d7               ; Finished offsets -3..+3?                            ; [INST-v359]
    blt.w   .DipPnoLp           ; Loop for all 7 PNO rows                             ; [INST-v359]
    bsr.w   DrawInstDividerRow  ; Row 17: yellow divider rule between PNO and PCM     ; [INST-v359]
    ; --- BOX 3: PCM (Rows 18..22, offsets -2..+2 around RAM_PCM_WAV, badge P/C/M on Rows 19..21) ---
    moveq   #18,d5              ; Start at screen Row 18                              ; [INST-v359]
    moveq   #-2,d7              ; Signed offset -2..+2 around RAM_PCM_WAV             ; [INST-v359]
.DipPcmLp:                      ; PCM 5-row rolling drum loop                         ; [INST-v359]
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL 32-bit Page 4 PCM wheel draw (>32MB SSF2)     ; [EXP-SSF2-v399]
    move.l  RAM_PCM_WAV_L,d0    ;EXPERIMENTAL Base 32-bit [PCM] wave index (0..127,487)     ; [EXP-SSF2-v399]
    move.w  d7,d1               ;EXPERIMENTAL Copy signed row offset (-2..+2)               ; [EXP-SSF2-v399]
    ext.l   d1                  ;EXPERIMENTAL Sign-extend offset to 32 bits                 ; [EXP-SSF2-v399]
    add.l   d1,d0               ;EXPERIMENTAL Candidate 32-bit wave index                   ; [EXP-SSF2-v399]
    move.l  #16,d1              ;EXPERIMENTAL Built-in CC0 max = 16                         ; [EXP-SSF2-v399]
    tst.w   RAM_EXT_INST_ON     ;EXPERIMENTAL Is EXT INST enabled?                          ; [EXP-SSF2-v399]
    beq.w   .DipPcm32MaxOK      ;EXPERIMENTAL Off -> keep max 16                            ; [EXP-SSF2-v399]
    move.l  #PCM_WAV_MAX,d1     ;EXPERIMENTAL On -> full 32-bit PCM_WAV_MAX (up to 127,487) ; [EXP-SSF2-v399]
.DipPcm32MaxOK:                 ;EXPERIMENTAL Wrap 32-bit candidate wave index              ; [EXP-SSF2-v399]
    tst.l   d0                  ;EXPERIMENTAL Negative candidate (< 0)?                     ; [EXP-SSF2-v399]
    bpl.w   .DipPcm32Hi         ;EXPERIMENTAL >= 0 -> check upper bound                     ; [EXP-SSF2-v399]
    add.l   d1,d0               ;EXPERIMENTAL Wrap negative index to top                    ; [EXP-SSF2-v399]
    addq.l  #1,d0               ;EXPERIMENTAL +1 for inclusive max                          ; [EXP-SSF2-v399]
    bra.w   .DipPcm32Off        ;EXPERIMENTAL Compute 32-bit PCMWaveNames offset            ; [EXP-SSF2-v399]
.DipPcm32Hi:                    ;EXPERIMENTAL Check upper bound                             ; [EXP-SSF2-v399]
    cmp.l   d1,d0               ;EXPERIMENTAL Within 0..max?                                ; [EXP-SSF2-v399]
    ble.w   .DipPcm32Off        ;EXPERIMENTAL Valid -> compute offset                       ; [EXP-SSF2-v399]
    sub.l   d1,d0               ;EXPERIMENTAL Wrap past max back to 0..1                    ; [EXP-SSF2-v399]
    subq.l  #1,d0               ;EXPERIMENTAL -1 for inclusive max                          ; [EXP-SSF2-v399]
.DipPcm32Off:                   ;EXPERIMENTAL Compute 32-bit idx * 28 via shifts            ; [EXP-SSF2-v399]
    move.l  d0,d1               ;EXPERIMENTAL Copy wave index                               ; [EXP-SSF2-v399]
    lsl.l   #5,d0               ;EXPERIMENTAL idx * 32                                      ; [EXP-SSF2-v399]
    lsl.l   #2,d1               ;EXPERIMENTAL idx * 4                                       ; [EXP-SSF2-v399]
    sub.l   d1,d0               ;EXPERIMENTAL 32-bit idx * 28 (avoids 16-bit mulu.w wrap)   ; [EXP-SSF2-v399]
    lea     PCMWaveNames,a0     ;EXPERIMENTAL Base of PCMWaveNames table                    ; [EXP-SSF2-v399]
    else                        ; Standard <=32MB 16-bit Page 4 PCM wheel draw
    move.w  RAM_PCM_WAV,d0      ; Base [PCM] wavetable index (0..PCM_WAV_MAX)         ; [WAV-v384]
    add.w   d7,d0               ; Add signed offset (-2..+2)                          ; [WAV-v384]
    bpl.w   .DipPcmHi           ; >= 0 -> check upper bound                           ; [WAV-v384]
    move.w  d0,-(sp)            ; Save negative offset                                ; [WAV-v389]
    jsr     GetActivePcmMax     ; d0 = active max                                     ; [WAV-v389]
    addq.w  #1,d0               ; d0 = active count                                   ; [WAV-v389]
    add.w   (sp)+,d0            ; Wrap into 0..active max                             ; [WAV-v389]
    bra.w   .DipPcmIdxOK        ; Offset resolved                                     ; [WAV-v389]
.DipPcmHi:                      ; Upper bound check for neighbor row                  ; [WAV-v389]
    move.w  d0,-(sp)            ; Save candidate neighbor index                       ; [WAV-v389]
    jsr     GetActivePcmMax     ; d0 = active max                                     ; [WAV-v389]
    move.w  d0,d1               ; d1 = active max                                     ; [WAV-v389]
    move.w  (sp)+,d0            ; Restore candidate neighbor index                    ; [WAV-v389]
    cmp.w   d1,d0               ; Within 0..active max?                               ; [WAV-v389]
    ble.w   .DipPcmIdxOK        ; Valid -> proceed                                    ; [WAV-v389]
    sub.w   d1,d0               ; Subtract active max                                 ; [WAV-v389]
    subq.w  #1,d0               ; Wrap back to 0..1                                   ; [WAV-v389]
.DipPcmIdxOK:                   ; Resolved neighbor PCM wavetable index               ; [WAV-v384]
    mulu.w  #28,d0              ; 28-byte PCMWaveNames stride (27 visible chars!)  ; [INST-v369]
    lea     PCMWaveNames,a0     ; Base of PCMWaveNames table                          ; [INST-v359]
    endc                        ;EXPERIMENTAL End >32MB vs <=32MB .DipPcmLp                 ; [EXP-SSF2-v399]
    adda.l  d0,a0               ; Point a0 to 24-character wavetable name             ; [INST-v359]
    move.w  #$A06B,d4           ; Default yellow left border                          ; [INST-v359]
    move.w  #$E000,d6           ; Yellow neighbor text on pure-black Pal 3 box fill ; [INST-v362]
    tst.w   d7                  ; Center active row (offset 0)?                       ; [INST-v359]
    bne.w   .DipPcmNotCtr       ; Neighbor -> keep yellow                             ; [INST-v359]
    move.w  #$C000,d6           ; Center row -> crisp white text + '>' cursor         ; [INST-v359]
.DipPcmNotCtr:                  ; Check vertical P/C/M badge rows (offsets -1, 0, +1) ; [INST-v359]
    cmpi.w  #-1,d7              ; Below offset -1?                                    ; [INST-v359]
    blt.w   .DipPcmDraw         ; Yes -> standard border tile                         ; [INST-v359]
    cmpi.w  #1,d7               ; Above offset +1?                                    ; [INST-v359]
    bgt.w   .DipPcmDraw         ; Yes -> standard border tile                         ; [INST-v359]
    lea     BadgePcmTiles,a1    ; Point a1 to 'P', 'C', 'M' border tiles            ; [INST-v359]
    move.w  d7,d0               ; Offset -1..+1 -> index 0..2                         ; [INST-v359]
    addq.w  #1,d0               ; Shift -1..+1 -> 0..2                                ; [INST-v359]
    add.w   d0,d0               ; Word byte offset (0, 2, 4)                          ; [INST-v359]
    move.w  (a1,d0.w),d4        ; Load yellow P/C/M border letter                     ; [INST-v359]
    cmpi.w  #2,RAM_MENU_ROW     ; Is PCM box currently focused (row 2)?               ; [INST-v359]
    bne.w   .DipPcmDraw         ; Not focused -> keep yellow P/C/M                    ; [INST-v359]
    andi.w  #$9FFF,d4           ; Focused -> switch Pal 1 ($A000) -> Pal 2 ($C000)    ; [INST-v359]
    ori.w   #$C000,d4           ; Light up P/C/M badge crisp white!                   ; [INST-v359]
.DipPcmDraw:                    ; Draw PCM wheel row                                  ; [INST-v359]
    bsr.w   DrawInstBoxRow      ; Render row onto Plane B                             ; [INST-v359]
    addq.w  #1,d5               ; Advance screen row Y                                ; [INST-v359]
    addq.w  #1,d7               ; Advance signed offset                               ; [INST-v359]
    cmpi.w  #3,d7               ; Finished offsets -2..+2?                            ; [INST-v359]
    blt.w   .DipPcmLp           ; Loop for all 5 PCM rows                             ; [INST-v359]
    bsr.w   DrawInstDividerRow  ; Row 23: yellow divider rule before RESET/EXIT       ; [INST-v359]
    ; --- ROW 24: RESET ALL & ROW 25: EXIT MENU (Pal 0 $8000 white on $0002 navy) ---
    move.l  #$4C080003,VDP_CTRL ; Clear Plane A Row 24 Cols 4..35 behind RESET ALL  ; [INST-v368]
    moveq   #15,d0              ; 16 longwords = 32 tiles                           ; [INST-v368]
.ClrPa24: move.l #$00000000,VDP_DATA ; Wipe Plane A priority-1 tiles                ; [INST-v368]
    dbf     d0,.ClrPa24         ; Loop Row 24                                       ; [INST-v368]
    move.l  #$4C880003,VDP_CTRL ; Clear Plane A Row 25 Cols 4..35 behind EXIT MENU  ; [INST-v368]
    moveq   #15,d0              ; 16 longwords = 32 tiles                           ; [INST-v368]
.ClrPa25: move.l #$00000000,VDP_DATA ; Wipe Plane A priority-1 tiles                ; [INST-v368]
    dbf     d0,.ClrPa25         ; Loop Row 25                                       ; [INST-v368]
    move.w  #(24*64+4)*2,d1     ; Target Row 24 Col 4 (RESET ALL)                     ; [INST-v359]
    jsr     SetPlaneB           ; Position VDP write address                          ; [INST-v359]
    move.w  #$A06B,VDP_DATA     ; Col 4: yellow left border                           ; [INST-v359]
    move.w  #$A000,d3           ; Default yellow text                                 ; [INST-v359]
    move.w  #$A070,d4           ; Default blank cursor                                ; [INST-v359]
    cmpi.w  #3,RAM_MENU_ROW     ; Is RESET ALL focused (row 3)?                       ; [INST-v359]
    bne.w   .DipRstAttr         ; No -> keep yellow                                   ; [INST-v359]
    move.w  #$8000,d3           ; Crisp white text on $0002 navy background!        ; [INST-v367]
    move.w  #$808E,d4           ; Crisp white '>' cursor on $0002 navy background!  ; [INST-v367]
.DipRstAttr:                    ; Write RESET ALL row                                 ; [INST-v359]
    move.w  #$A070,VDP_DATA     ; Col 5: pure-black space                             ; [INST-v359]
    move.w  d4,VDP_DATA         ; Col 6: cursor or blank                              ; [INST-v359]
    move.w  #$A070,VDP_DATA     ; Col 7: pure-black space                             ; [INST-v359]
    lea     SingleMenuLabels+(26*14),a0 ; 'RESET ALL  :  ' label                     ; [INST-v359]
    moveq   #13,d1              ; 14-char label                                       ; [INST-v359]
    jsr     PrintMenuStr        ; Print RESET ALL label                               ; [INST-v359]
    lea     ValResetTxt,a0      ; '[PRESS L/R]  ' value                                ; [INST-v359]
    moveq   #12,d1              ; 13-char value                                       ; [INST-v359]
    jsr     PrintMenuStr        ; Print RESET ALL value                               ; [INST-v359]
    move.w  #$A06C,VDP_DATA     ; Col 35: yellow right border                         ; [INST-v359]
    move.w  #(25*64+4)*2,d1     ; Target Row 25 Col 4 (EXIT MENU)                     ; [INST-v359]
    jsr     SetPlaneB           ; Position VDP write address                          ; [INST-v359]
    move.w  #$A06B,VDP_DATA     ; Col 4: yellow left border                           ; [INST-v359]
    move.w  #$A000,d3           ; Default yellow text                                 ; [INST-v359]
    move.w  #$A070,d4           ; Default blank cursor                                ; [INST-v359]
    cmpi.w  #4,RAM_MENU_ROW     ; Is EXIT MENU focused (row 4)?                       ; [INST-v359]
    bne.w   .DipExtAttr         ; No -> keep yellow                                   ; [INST-v359]
    move.w  #$8000,d3           ; Crisp white text on $0002 navy background!        ; [INST-v367]
    move.w  #$808E,d4           ; Crisp white '>' cursor on $0002 navy background!  ; [INST-v367]
.DipExtAttr:                    ; Write EXIT MENU row                                 ; [INST-v359]
    move.w  #$A070,VDP_DATA     ; Col 5: pure-black space                             ; [INST-v359]
    move.w  d4,VDP_DATA         ; Col 6: cursor or blank                              ; [INST-v359]
    move.w  #$A070,VDP_DATA     ; Col 7: pure-black space                             ; [INST-v359]
    lea     SingleMenuLabels+(27*14),a0 ; 'EXIT MENU  :  ' label                     ; [INST-v359]
    moveq   #13,d1              ; 14-char label                                       ; [INST-v359]
    jsr     PrintMenuStr        ; Print EXIT MENU label                               ; [INST-v359]
    lea     ValExitTxt,a0       ; '[PRESS L/R/B]' value                                ; [INST-v359]
    moveq   #12,d1              ; 13-char value                                       ; [INST-v359]
    jsr     PrintMenuStr        ; Print EXIT MENU value                               ; [INST-v359]
    move.w  #$A06C,VDP_DATA     ; Col 35: yellow right border                         ; [INST-v359]
    bra.w   DrawInstFooter      ; Render Row 26 P1/P2 monitor footer & return         ; [INST-v360]
InstPage4ResetClose:            ; Handle RESET ALL (d5=3) or EXIT MENU (d5=4) on P4  ; [INST-v360]
    cmpi.w  #4,d5               ; Is EXIT MENU (4) selected?                          ; [INST-v360]
    beq.w   .Ip4Close           ; Yes -> close overlay                                ; [INST-v360]
    clr.w   RAM_EXT_INST_ON     ; Reset EXT INST = OFF (CC0)                          ; [INST-v360]
    clr.w   RAM_GTR_INST        ; Reset [GTR] to INST 00                              ; [INST-v360]
    move.w  #1,RAM_PNO_INST     ; Reset [PNO] to INST 01                              ; [INST-v360]
    ifne    HAS_EXP_32BIT_SSF2  ;EXPERIMENTAL Reset 32-bit PCM wave on Page 4 RESET ALL   ; [EXP-SSF2-v399]
    clr.l   RAM_PCM_WAV_L       ;EXPERIMENTAL Reset 32-bit wave index to WAV 00000          ; [EXP-SSF2-v399]
    endc                        ;EXPERIMENTAL End >32MB Page 4 RESET ALL                    ; [EXP-SSF2-v399]
    clr.w   RAM_PCM_WAV         ; Reset [PCM] to WAV 00                               ; [INST-v360]
    clr.w   RAM_INST_IDX        ; Sync active patch to 00                             ; [INST-v360]
    clr.w   RAM_MENU_PAGE       ; Return to Page 1                                    ; [INST-v360]
    clr.w   RAM_MENU_ROW        ; Reset cursor to Row 0                               ; [INST-v360]
    jsr     ApplyPalette        ; Restore standard navy box fill                      ; [INST-v360]
    jmp     DrawScreen          ; Redraw HUD & Page 1 overlay                         ; [INST-v360]
.Ip4Close:                      ; Close Page 4 overlay cleanly                        ; [INST-v360]
    clr.w   RAM_MENU_OPEN       ; Mark overlay closed                                 ; [INST-v360]
    jsr     ApplyPalette        ; Restore standard palette                            ; [INST-v360]
    jsr     ClearPlaneB         ; Clear Plane B                                       ; [INST-v363]
    jmp     DrawScreen          ; Reload ScaleColors ($C006..$C00A) on exit!        ; [INST-v363]
DrawInstFooter:                 ; Render Row 26 P1/P2 monitor bar on Page 4 (INST)    ; [INST-v360]
    move.w  #(26*64+4)*2,d1     ; VDP Row 26 Col 4                                    ; [INST-v360]
    jsr     SetPlaneB           ; Position VDP write pointer                          ; [INST-v360]
    move.w  #$B06D,VDP_DATA     ; Bottom-left corner                                  ; [INST-v360]
    move.w  #$A06A,VDP_DATA     ; Bottom rule                                         ; [INST-v360]
    move.w  #$A070,VDP_DATA     ; Space                                               ; [INST-v360]
    lea     PortP1Txt,a0        ; 'P1:' label                                         ; [INST-v360]
    move.w  #$A000,d3           ; Yellow palette                                      ; [INST-v360]
    moveq   #2,d1               ; 3 chars                                             ; [INST-v360]
    jsr     PrintMenuStr        ; Print 'P1:'                                         ; [INST-v360]
    move.w  RAM_PAD_CUR,d2      ; Pad 1 3-btn hex                                     ; [INST-v360]
    jsr     PrintHexByteB       ; Print Pad 1 hex                                     ; [INST-v360]
    move.w  #$A07D,VDP_DATA     ; '-' separator                                       ; [INST-v360]
    move.w  RAM_PAD1_6CUR,d2    ; Pad 1 6-btn hex                                     ; [INST-v360]
    jsr     PrintHexByteB       ; Print Pad 1 6-btn hex                               ; [INST-v360]
    lea     PortP2Txt,a0        ; '   P2:' label                                      ; [INST-v360]
    moveq   #5,d1               ; 6 chars                                             ; [INST-v360]
    jsr     PrintMenuStr        ; Print '   P2:'                                      ; [INST-v360]
    move.w  RAM_PAD2_CUR,d2     ; Pad 2 3-btn hex                                     ; [INST-v360]
    jsr     PrintHexByteB       ; Print Pad 2 hex                                     ; [INST-v360]
    move.w  #$A07D,VDP_DATA     ; '-' separator                                       ; [INST-v360]
    move.w  RAM_PAD2_6CUR,d2    ; Pad 2 6-btn hex                                     ; [INST-v360]
    jsr     PrintHexByteB       ; Print Pad 2 6-btn hex                               ; [INST-v360]
    lea     Footer60Tag,a0      ; ' [NTSC]' tag                                       ; [INST-v360]
    tst.w   RAM_IS_PAL          ; Check PAL flag                                      ; [INST-v360]
    beq.w   .DifHz              ; 0 -> NTSC                                           ; [INST-v360]
    lea     Footer50Tag,a0      ; ' [PAL] ' tag                                       ; [INST-v360]
.DifHz:                         ; Print TV standard tag                               ; [INST-v360]
    moveq   #6,d1               ; 7 chars                                             ; [INST-v360]
    jsr     PrintMenuStr        ; Print TV tag                                        ; [INST-v360]
    move.w  #$A070,VDP_DATA     ; Space                                               ; [INST-v360]
    move.w  #$A06A,VDP_DATA     ; Bottom rule                                         ; [INST-v360]
    move.w  #$B06E,VDP_DATA     ; Bottom-right corner                                 ; [INST-v360]
    rts                         ; Return from DrawInstPage4Overlay                    ; [INST-v360]
BadgeGtrTiles:  dc.w $A050+'G',$A050+'T',$A050+'R' ; Vertical GTR border badge tiles ; [INST-v359]
BadgePnoTiles:  dc.w $A050+'P',$A050+'N',$A050+'O' ; Vertical PNO border badge tiles ; [INST-v359]
BadgePcmTiles:  dc.w $A050+'P',$A050+'C',$A050+'M' ; Vertical PCM border badge tiles ; [INST-v359]
Page1TabTxt:    dc.b 'PAGE 1'
Page2TabTxt:    dc.b 'PAGE 2'
Page3TabTxt:    dc.b 'PAGE 3'
SingleMenuLabels:
    dc.b 'HARM INT   :  ','ROOT COLOR :  ','PCM DELAY  :  ','PCM PRIO   :  '
    dc.b 'PCM TUNE K :  ','PAL 60HZ   :  ','RING CHIME :  ','LFO VIBRATO:  '
    dc.b 'ARP PATTERN:  ','STEREO PAN :  ','TEMPERAMENT:  ','TEMP KEY   :  '
    dc.b 'MENU A BTN :  ','VISUAL MODE:  ','NUT BAR    :  ','P1 A/B/C   :  '
    dc.b 'EXT INST   :  ','GTR WARP   :  ','PNO WARP   :  ','AUTO VIBRATO: '
    dc.b 'VOICE DETUNE: ','SCALE ORDER:  ','COLOR THEME:  ','MIDI MODE  :  '
    dc.b 'MIDI KEYS  :  ','PORT 2 MODE:  ','RESET ALL  :  ','EXIT MENU  :  '
    dc.b 'MIDI SUSTAIN: ','MIDI CHAN  :  ','NUT COLOR  :  '
    dc.b ' LATCH CAP  : ',' SUS HUD    : ',' GM PATCH SRC:',' GM DRUMS 10 :','MIDI VELOCITY:',' GM CC7/CC10 :','ROOT STEP   : ','LINK ROLE   : ','PORT 1 MODE : ',' LINK SOURCE :','       [ ]    ','EXP PORT LINK:',' GM BANK   :  ' ; [GM-v370]
ValHarmNames:   dc.b '3RD (+2)     ','5TH (+4)     ','6TH (+5)     ','OCTAVE (+7)  ','2ND (+1)     '
ValRootNames:   dc.b 'BOTH         ','STRIP        ','OFF          '
ValPcmDlyNames: dc.b 'OFF          ','MATCHED FM   ','LEGACY FM    '
ValPcmPrioNames:dc.b 'LAST-NOTE    ','HIGH-NOTE    ','LOW-NOTE     ','FIRST-NOTE   '
ValNtscTag:     dc.b ' (NTSC)   '
ValPalTag:      dc.b ' (PAL)    '
ValAutoTxt:     dc.b 'AUTO (60HZ)  '
ValOffTxt:      dc.b 'OFF (50HZ)   '
ValChimeNames:  dc.b 'OFF          ','SONIC (L->R) ','TAILS (L->R) '
ValLfoNames:    dc.b 'OFF          ','SLOW (3.9HZ) ','NORM (5.5HZ) ','FAST (7.2HZ) ','SHRED (9.5HZ)'
ValArpDirNames: dc.b 'UP (1-2-3)   ','DOWN (3-2-1) ','UP-DOWN      '
ValStereoNames: dc.b 'NORMAL       ','OB-XA WIDE   ','PING-PONG    ','PIANO 5-V    ','PIANO 88(1-V)'
ValTempNames:   dc.b 'EQUAL 12-TET ','RAMEAU 1726  '
ValTempRotNames:dc.b 'FIXED C      ','FOLLOW ROOT  '
ValMenuANames:  dc.b 'SLOT CYCLE   ','DISABLED     '
ValVisNames:    dc.b 'BOOK LARGE   ','BOOK MEDIUM  ','BOOK SMALL   ','CLASSIC BLKS '
ValNutNames:    dc.b 'NONE         ','SIDES ONLY   ','ACROSS ONLY  ','SIDES+ACROSS '
ValP1ABCNames:  dc.b 'CONTROL      ','3 NOTES (-3) '
ValExtNames:    dc.b 'OFF (CC0)    ','ON (+128)    '
ValExtNaTxt:    dc.b 'N/A (CC0)    '
ValOpWarpNames: dc.b 'OFF (NORMAL) ','MYST         ','ALIEN        ','DRIFT        '
ValAutoVibNames:dc.b 'OFF (WHAMMY) ','SUBTLE       ','LUSH         ','DEEP         ','EXTREME      ','UNI SUBTLE   ','UNI LUSH     ','UNI DEEP     ','UNI EXTREME  '
ValDetuneNames: dc.b 'OFF          ','SUBTLE       ','LUSH         ','WIDE         ','HONKY-TONK   ','SOFT DRIFT   ','WARM DRIFT   ','WILD DRIFT   ','LUSH+DRIFT   '
ValScaleOrderNames: dc.b 'BURIED (MID) ','CORE 48      ','BOOK (END)   ','RANDOM (60)  '
ValColorNames:  dc.b 'STUDIO       ','LIGHT        ','SYNTH        ','TAILS        ','SONIC        '
ValMidiModeNames:dc.b 'SYNTH (14)   ','5-VOICE POLY ','GM MULTI     ' ; [GM-v322]
ValGmSrcNames:   dc.b 'AUTO WOPN/CC0','FORCE CC0    ','PANEL LOCK   ' ; [GM-v322]
GmBankNames:     dc.b 'WOPN (128)   ','RANDOM MIX   ','RANDOM CH    ','RANDOM BAR   ','CHAOS FULL   '
ValGmDrumsNames: dc.b 'ON (808/PSG) ','OFF (TONAL)  ','DRUMS ONLY   ' ; [GM-v322]
ValGmVelNames:   dc.b 'ON (DYNAMIC) ','OFF (FIXED)  ' ; [GM-v322]
ValGmCcMixNames: dc.b 'ON (VOL+PAN) ','OFF (IGNORED)' ; [GM-v324]
ValRootStepNames:dc.b 'DEFAULT (6/1)','BOTH 1-STEP  ','BOTH 6-KEY   ','BOTH FIFTHS  ','BOTH FOURTHS ' ; [UI-v325]
ValLinkRoleNames:dc.b 'OFF (SOLO)   ','MASTER (TX)  ','MASTER UNISON','SLAVE (RX)   ' ;same ; Link role names ; [LINK-v328]
ValPort1ModeNames:dc.b 'AUTO (TAP)   ','STANDARD     ','TEAM PLAYER  ' ; Port 1 mode names ; [TAP-v334]
ValLinkSrcNames: dc.b 'MIDI ONLY    ','ALL(MIDI+PAD)','PAD ONLY     ' ;same ; Link source names ; [TAP-v334]
ValExpLinkNames: dc.b 'OFF (DEFAULT)','LATCH $400000','BUS HOLD (YM)' ; Exp port link names ; [EXP-v340]
ValMandoEggNames:dc.b '             ','             ' ; Blank right value col ; [EGG-v339]
MandoSymChars:  dc.b ' ','*','+','-' ; Secret box symbol characters (0..3) ; [EGG-v339]
    even                        ; Keep word alignment ; [EGG-v339]
ValLatchCapNames:dc.b 'INFINITE     ','12S (720F)   '
ValSusHudNames:  dc.b 'HIDDEN       ','AUTO (MIDI)  ','ALWAYS       '
ValMidiKeysNames:dc.b 'CHROMATIC    ','SCALE SNAP   ','WHITE-DEGREE ','CHROM-DEGREE '
ValPort2ModeNames:dc.b 'AUTO         ','PAD ONLY     ','MIDI LOCKED  '
ValMidiSusNames:dc.b 'OFF          ','HOLD (CC64)  ','QUICK (0.5S) ','SHORT (1.5S) '
    dc.b 'MEDIUM (3.0S)','LONG (6.0S)  ','1-CHORD LATCH'
ValMidiChanNames:dc.b 'ALL (OMNI)   ','CH 01        ','CH 02        ','CH 03        '
    dc.b 'CH 04        ','CH 05        ','CH 06        ','CH 07        ','CH 08        '
    dc.b 'CH 09        ','CH 10        ','CH 11        ','CH 12        ','CH 13        '
    dc.b 'CH 14        ','CH 15        ','CH 16        '
ValNutColorNames:dc.b 'GREY ($0AAA) ','GOLD ($02AE) ','BRASS ($04CE)','BONE ($0CEE) '
    dc.b 'CYAN ($0EE2) ','MAGENTA($0E2E)','EMERALD($04E4)'
    even
NutColorPresets: dc.w $0AAA,$02AE,$04CE,$0CEE,$0EE2,$0E2E,$04E4 ; 0BGR CRAM colors
ValResetTxt:    dc.b '[PRESS L/R]  '
ValExitTxt:     dc.b '[PRESS L/R/B]'
PortP1Txt:      dc.b 'P1:'
PortP2Txt:      dc.b '   P2:'
Footer60Tag:    dc.b ' [NTSC]'
Footer50Tag:    dc.b ' [PAL] '
    even
PrintFixed:
    clr.w   d0
    move.b  (a0)+,d0
    move.w  d0,VDP_DATA
    dbf     d1,PrintFixed
    rts
Draw2x2:
    move.w  d0,d1
    jsr     SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d2,VDP_DATA
    move.w  d0,d1
    addi.w  #128,d1
    jsr     SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d2,VDP_DATA
    rts
PlotVBar3:
    move.w  d0,d1
    jsr     SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d0,d1
    addi.w  #128,d1
    jsr     SetPlaneA
    move.w  d2,VDP_DATA
    move.w  d0,d1
    addi.w  #256,d1
    jsr     SetPlaneA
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
MedPairMap:   dc.b 0,1,5,6,7,7,2,3,5,8,9,9,4,4,5,8,9,9,10,11,11,0,6,7,12,13,15,10,11,11,14,14,16,10,11,11
TitleBanner:  dc.b '12-TONE TORUS & M68K ALBUM ROM  CC0 '
ModeTagGtr:   dc.b ' [GTR]'
ModeTagPno:   dc.b ' [PNO]'
ModeTagPcm:   dc.b ' [PCM]'
ModeTagAlb:   dc.b ' [ALB]'
KeyNames:     dc.b ' [C]','[C#]',' [D]','[Eb]',' [E]',' [F]','[F#]',' [G]','[Ab]',' [A]','[Bb]',' [B]'
HelpBanner:   dc.b 'DPAD:SC A:MODE B:KEY C:---   ST:PLAY'
DedicationTxt:dc.b 'DEDICATED TO MIRCEA KITSUNE & MJ CC0'
PatchNames:
    dc.b 'INST 00: SHRED LEAD GTR     '
    dc.b 'INST 01: HARPSICHORD        '
    dc.b 'INST 02: JP86 SYNTHBRASS    '
    dc.b 'INST 03: G-FUNK WHISTLE     '
    dc.b 'INST 04: SLAP/PICK BASS     '
    dc.b 'INST 05: MJ VOX-CLAV        '
    dc.b 'INST 06: CATHEDRAL ORGAN    '
    dc.b 'INST 07: CLEAN NYLON GTR    '
    dc.b 'INST 08: PALM CHUG GTR      '
    dc.b 'INST 09: MOOG SUB BASS      '
    dc.b 'INST 10: TUBULAR BELL       '
    dc.b 'INST 11: SYNTH STRINGS      '
    dc.b 'INST 12: PINCH HARMONIC     '
    dc.b 'INST 13: FRETLESS BASS      '
    dc.b 'INST 14: 12-STR ACOUSTIC    '
    dc.b 'INST 15: CHOIR PAD          '
    dc.b 'INST 16: FUNK CLAVINET      '
    dc.b 'INST 17: ACID SYNTH LEAD    '
    dc.b 'INST 18: CELESTA CHIME      '
    dc.b 'INST 19: ORCHESTRA HORN     '
    dc.b 'INST 20: DOOM FUZZ GTR      '
    dc.b 'INST 21: METAL PICK BASS    '
    dc.b 'INST 22: ELECTRIC PIANO     '
    dc.b 'INST 23: EURO SYN PLUCK     '
    dc.b 'INST 24: JAPANESE KOTO      '
    dc.b 'INST 25: 80S FM MARIMBA     '
    dc.b 'INST 26: OBERHEIM BRASS     '
    dc.b 'INST 27: TALKBOX LEAD       '
    dc.b 'INST 28: 808 SUB SINE       '
    dc.b 'INST 29: GATED SYN STAB     '
    dc.b 'INST 30: CRYSTAL MUS BOX    '
    dc.b 'INST 31: HAMMOND B3 ORG     '
    dc.b 'INST 32: OBERHEIM JUMP      '
    dc.b 'INST 33: DX7 ELEC PIANO     '
    dc.b 'INST 34: MOOG TAURUS PDL    '
    dc.b 'INST 35: FAIRLIGHT ORCH     '
    dc.b 'INST 36: SHAMISEN           '
    dc.b 'INST 37: HARPSICHORD 2      '
    dc.b 'INST 38: HARPSICHORD 3      '
    dc.b 'INST 39: HARPSICHORD III    '
    even
OctNames:     dc.b ' OCT:1',' OCT:2',' OCT:3',' OCT:4',' OCT:5',' OCT:6',' OCT:7'
TuneNames:    dc.b ' 440HZ',' 432HZ',' 444HZ',' 415HZ','R440HZ','R432HZ','R444HZ','R415HZ'
    even
ArpSpeedTable:dc.w 6,4,3,2,1,18,12,9 ; 0=NRM(6),1=FST(4),2=SHD(3),3=HYP(2),4=60H(1),5=XSL(18),6=SLW(12),7=MED(9)
ArpSpdNames:  dc.b 'SP:NRM','SP:FST','SP:SHD','SP:HYP','SP:60H','SP:XSL','SP:SLW','SP:MED'
JamNames:     dc.b ' [OFF]',' [ROC]',' [DOM]',' [FNK]',' [GLP]',' [PNK]',' [HMR]'
    even
HarmStepTable:dc.w 2,4,5,7,1     ; 0=3rd (+2), 1=5th (+4), 2=6th (+5), 3=Octave (+7), 4=2nd (+1)
ArticNames:   dc.b '[POLY] ','[LEGA] ','[HARM] ','[DUAL] ','[DUAL+]','[P+ARP]','[D+ARP]','[TRIPL]','[TRPL+]','[T+ARP]','[T+HRM]','[TARPH]','[ARPH] ','[ARP]  '
SubNames:     dc.b 'PSG:OFF ','SUB:-1O ','SUB:-2O ','SUB:DUO ','5TH:+7  ','SUB+5TH ','3RD:MDN ','MDN+SUB ','6TH:PRS ','OCT:PRS ','YNG:3+O '
DlyNames:     dc.b 'DLY:OFF ','DLY:CHOR','DLY:SLAP','DLY:LONG'
SusHudNames:  dc.b '        ','SUS:HOLD','SUS:0.5S','SUS:1.5S','SUS:3.0S','SUS:6.0S','SUS:LTCH' ;same ; HUD sustain tags
LinkHudNames: dc.b '      ','[MSTR]','[UNIS]','[SLAV]' ; HUD Link Role badges ; [LINK-v328]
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
BookSpriteTiles:
    ; Tiles $00C0..$01FA (315 tiles = Wedges 0..10 all states + Wedge 11 off/on, strictly < $4000 VRAM)
    ; CRITICAL: Split at 315 (NOT 320) so all 9 tiles of Wedge 11 lit (315..323) stay contiguous!
    dc.l $00000000,$00000077,$00000774,$00077444,$00774444,$77444444,$74444444,$44444444
    dc.l $44444444,$44444444,$74444444,$77444444,$07744444,$00774444,$00077444,$00007444
    dc.l $00000744,$00000074,$00000007,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $77744444,$74444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$74444444,$07444444,$00744444,$00074447,$00007477
    dc.l $70000000,$70000000,$40000000,$47000000,$47000000,$44000000,$44700000,$44700000
    dc.l $44700000,$44400000,$44470000,$44470000,$44440000,$44440000,$44447000,$44447000
    dc.l $44444000,$44444700,$44444700,$44447700,$44777000,$77700000,$70000000,$00000000
    dc.l $00000000,$00000022,$00000223,$00022333,$00223333,$22333333,$23333333,$33333333
    dc.l $33333333,$33333333,$23333333,$22333333,$02233333,$00223333,$00022333,$00002333
    dc.l $00000233,$00000023,$00000002,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $22233333,$23333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$23333333,$02333333,$00233333,$00023332,$00002322
    dc.l $20000000,$20000000,$30000000,$32000000,$32000000,$33000000,$33200000,$33200000
    dc.l $33200000,$33300000,$33320000,$33320000,$33330000,$33330000,$33332000,$33332000
    dc.l $33333000,$33333200,$33333200,$33332200,$33222000,$22200000,$20000000,$00000000
    dc.l $00000000,$00000077,$00000775,$00077555,$00775555,$77555555,$75555555,$55555555
    dc.l $55555555,$55555555,$75555555,$77555555,$07755555,$00775555,$00077555,$00007555
    dc.l $00000755,$00000075,$00000007,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $77755555,$75555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$75555555,$07555555,$00755555,$00075557,$00007577
    dc.l $70000000,$70000000,$50000000,$57000000,$57000000,$55000000,$55700000,$55700000
    dc.l $55700000,$55500000,$55570000,$55570000,$55550000,$55550000,$55557000,$55557000
    dc.l $55555000,$55555700,$55555700,$55557700,$55777000,$77700000,$70000000,$00000000
    dc.l $00000077,$07777774,$07444444,$00744444,$00744444,$00744444,$00744444,$00074444
    dc.l $00074444,$00074444,$00004444,$00007444,$00007444,$00007444,$00000444,$00000744
    dc.l $00000744,$00000744,$00000044,$00000044,$00000074,$00000004,$00000004,$00000007
    dc.l $77777777,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$47777774,$77777777
    dc.l $77000000,$47777770,$44444470,$44444700,$44444700,$44444700,$44444700,$44447000
    dc.l $44447000,$44447000,$44440000,$44470000,$44470000,$44470000,$44400000,$44700000
    dc.l $44700000,$44700000,$44000000,$44000000,$47000000,$40000000,$40000000,$70000000
    dc.l $00000022,$02222223,$02333333,$00233333,$00233333,$00233333,$00233333,$00023333
    dc.l $00023333,$00023333,$00003333,$00002333,$00002333,$00002333,$00000333,$00000233
    dc.l $00000233,$00000233,$00000033,$00000033,$00000023,$00000003,$00000003,$00000002
    dc.l $22222222,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$32222223,$22222222
    dc.l $22000000,$32222220,$33333320,$33333200,$33333200,$33333200,$33333200,$33332000
    dc.l $33332000,$33332000,$33330000,$33320000,$33320000,$33320000,$33300000,$33200000
    dc.l $33200000,$33200000,$33000000,$33000000,$32000000,$30000000,$30000000,$20000000
    dc.l $00000077,$07777775,$07555555,$00755555,$00755555,$00755555,$00755555,$00075555
    dc.l $00075555,$00075555,$00005555,$00007555,$00007555,$00007555,$00000555,$00000755
    dc.l $00000755,$00000755,$00000055,$00000055,$00000075,$00000005,$00000005,$00000007
    dc.l $77777777,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$57777775,$77777777
    dc.l $77000000,$57777770,$55555570,$55555700,$55555700,$55555700,$55555700,$55557000
    dc.l $55557000,$55557000,$55550000,$55570000,$55570000,$55570000,$55500000,$55700000
    dc.l $55700000,$55700000,$55000000,$55000000,$57000000,$50000000,$50000000,$70000000
    dc.l $00000007,$00000007,$00000004,$00000074,$00000074,$00000044,$00000744,$00000744
    dc.l $00000744,$00000444,$00007444,$00007444,$00004444,$00004444,$00074444,$00074444
    dc.l $00044444,$00744444,$00744444,$00774444,$00077744,$00000777,$00000007,$00000000
    dc.l $44444777,$44444447,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444440,$44444400,$44444000,$74440000,$77400000
    dc.l $00000000,$77000000,$47700000,$44477000,$44447700,$44444477,$44444447,$44444444
    dc.l $44444444,$44444444,$44444447,$44444470,$44444700,$44447000,$44470000,$44400000
    dc.l $44000000,$40000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000002,$00000002,$00000003,$00000023,$00000023,$00000033,$00000233,$00000233
    dc.l $00000233,$00000333,$00002333,$00002333,$00003333,$00003333,$00023333,$00023333
    dc.l $00033333,$00233333,$00233333,$00223333,$00022233,$00000222,$00000002,$00000000
    dc.l $33333222,$33333332,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333330,$33333300,$33333000,$23330000,$22300000
    dc.l $00000000,$22000000,$32200000,$33322000,$33332200,$33333322,$33333332,$33333333
    dc.l $33333333,$33333333,$33333332,$33333320,$33333200,$33332000,$33320000,$33300000
    dc.l $33000000,$30000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000007,$00000007,$00000005,$00000075,$00000075,$00000055,$00000755,$00000755
    dc.l $00000755,$00000555,$00007555,$00007555,$00005555,$00005555,$00075555,$00075555
    dc.l $00055555,$00755555,$00755555,$00775555,$00077755,$00000777,$00000007,$00000000
    dc.l $55555777,$55555557,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555550,$55555500,$55555000,$75550000,$77500000
    dc.l $00000000,$77000000,$57700000,$55577000,$55557700,$55555577,$55555557,$55555555
    dc.l $55555555,$55555555,$55555557,$55555570,$55555700,$55557000,$55570000,$55500000
    dc.l $55000000,$50000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000007,$00000074,$00000744
    dc.l $00007444,$00074444,$00744444,$07444444,$74444444,$44444444,$74444444,$77444444
    dc.l $07744444,$00744444,$00774444,$00074444,$00077444,$00007770,$00000000,$00000000
    dc.l $00007744,$00077444,$00774444,$07744444,$77444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444447,$44447700,$77000000,$00000000,$00000000,$00000000
    dc.l $47700000,$44700000,$44470000,$44477000,$44447000,$44444700,$44444770,$44444470
    dc.l $44444477,$44444447,$44444447,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444477,$44477000,$77000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000002,$00000023,$00000233
    dc.l $00002333,$00023333,$00233333,$02333333,$23333333,$33333333,$23333333,$22333333
    dc.l $02233333,$00233333,$00223333,$00023333,$00022333,$00002220,$00000000,$00000000
    dc.l $00002233,$00022333,$00223333,$02233333,$22333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333332,$33332200,$22000000,$00000000,$00000000,$00000000
    dc.l $32200000,$33200000,$33320000,$33322000,$33332000,$33333200,$33333220,$33333320
    dc.l $33333322,$33333332,$33333332,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333322,$33322000,$22000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000007,$00000075,$00000755
    dc.l $00007555,$00075555,$00755555,$07555555,$75555555,$55555555,$75555555,$77555555
    dc.l $07755555,$00755555,$00775555,$00075555,$00077555,$00007770,$00000000,$00000000
    dc.l $00007755,$00077555,$00775555,$07755555,$77555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555557,$55557700,$77000000,$00000000,$00000000,$00000000
    dc.l $57700000,$55700000,$55570000,$55577000,$55557000,$55555700,$55555770,$55555570
    dc.l $55555577,$55555557,$55555557,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555577,$55577000,$77000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000077,$00074444,$74444444
    dc.l $74444444,$77444444,$77444444,$77444444,$77444444,$77444444,$77444444,$74444444
    dc.l $74444444,$00074444,$00000077,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000077,$00777444,$74444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$74444444,$00777444,$00000077,$00000000,$00000000,$00000000
    dc.l $00000000,$00000770,$07777470,$74444470,$44444470,$44444470,$44444477,$44444447
    dc.l $44444447,$44444447,$44444447,$44444447,$44444447,$44444447,$44444447,$44444447
    dc.l $44444447,$44444477,$44444470,$44444470,$74444470,$07777470,$00000770,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000022,$00023333,$23333333
    dc.l $23333333,$22333333,$22333333,$22333333,$22333333,$22333333,$22333333,$23333333
    dc.l $23333333,$00023333,$00000022,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000022,$00222333,$23333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$23333333,$00222333,$00000022,$00000000,$00000000,$00000000
    dc.l $00000000,$00000220,$02222320,$23333320,$33333320,$33333320,$33333322,$33333332
    dc.l $33333332,$33333332,$33333332,$33333332,$33333332,$33333332,$33333332,$33333332
    dc.l $33333332,$33333322,$33333320,$33333320,$23333320,$02222320,$00000220,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000077,$00075555,$75555555
    dc.l $75555555,$77555555,$77555555,$77555555,$77555555,$77555555,$77555555,$75555555
    dc.l $75555555,$00075555,$00000077,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000077,$00777555,$75555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$75555555,$00777555,$00000077,$00000000,$00000000,$00000000
    dc.l $00000000,$00000770,$07777570,$75555570,$55555570,$55555570,$55555577,$55555557
    dc.l $55555557,$55555557,$55555557,$55555557,$55555557,$55555557,$55555557,$55555557
    dc.l $55555557,$55555577,$55555570,$55555570,$75555570,$07777570,$00000770,$00000000
    dc.l $00000000,$00000000,$00007770,$00077444,$00074444,$00774444,$00744444,$07744444
    dc.l $77444444,$74444444,$44444444,$04444444,$00444444,$00044444,$00004444,$00000444
    dc.l $00000044,$00000004,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$77000000,$44447700,$44444447,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$07444444,$00744444,$00074444,$00007444,$00000744
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$77000000,$44477000,$44444477
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444447,$44444447,$44444477
    dc.l $44444470,$44444770,$44444700,$44447000,$44477000,$44470000,$44700000,$47700000
    dc.l $00000000,$00000000,$00002220,$00022333,$00023333,$00223333,$00233333,$02233333
    dc.l $22333333,$23333333,$33333333,$03333333,$00333333,$00033333,$00003333,$00000333
    dc.l $00000033,$00000003,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$22000000,$33332200,$33333332,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$02333333,$00233333,$00023333,$00002333,$00000233
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$22000000,$33322000,$33333322
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333332,$33333332,$33333322
    dc.l $33333320,$33333220,$33333200,$33332000,$33322000,$33320000,$33200000,$32200000
    dc.l $00000000,$00000000,$00007770,$00077555,$00075555,$00775555,$00755555,$07755555
    dc.l $77555555,$75555555,$55555555,$05555555,$00555555,$00055555,$00005555,$00000555
    dc.l $00000055,$00000005,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$77000000,$55557700,$55555557,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$07555555,$00755555,$00075555,$00007555,$00000755
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$77000000,$55577000,$55555577
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555557,$55555557,$55555577
    dc.l $55555570,$55555770,$55555700,$55557000,$55577000,$55570000,$55700000,$57700000
    dc.l $00000000,$00000007,$00000777,$00077744,$00774444,$00744444,$00744444,$00044444
    dc.l $00074444,$00074444,$00004444,$00004444,$00007444,$00007444,$00000444,$00000744
    dc.l $00000744,$00000744,$00000044,$00000074,$00000074,$00000004,$00000007,$00000007
    dc.l $77470000,$74447000,$44444700,$44444470,$44444447,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444447,$44444777
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$70000000,$47000000,$44700000
    dc.l $44470000,$44477000,$44447700,$44444770,$44444477,$44444447,$44444444,$44444444
    dc.l $44444444,$44444447,$44444477,$44447700,$44477000,$47700000,$77000000,$00000000
    dc.l $00000000,$00000002,$00000222,$00022233,$00223333,$00233333,$00233333,$00033333
    dc.l $00023333,$00023333,$00003333,$00003333,$00002333,$00002333,$00000333,$00000233
    dc.l $00000233,$00000233,$00000033,$00000023,$00000023,$00000003,$00000002,$00000002
    dc.l $22320000,$23332000,$33333200,$33333320,$33333332,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333332,$33333222
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$20000000,$32000000,$33200000
    dc.l $33320000,$33322000,$33332200,$33333220,$33333322,$33333332,$33333333,$33333333
    dc.l $33333333,$33333332,$33333322,$33332200,$33322000,$32200000,$22000000,$00000000
    dc.l $00000000,$00000007,$00000777,$00077755,$00775555,$00755555,$00755555,$00055555
    dc.l $00075555,$00075555,$00005555,$00005555,$00007555,$00007555,$00000555,$00000755
    dc.l $00000755,$00000755,$00000055,$00000075,$00000075,$00000005,$00000007,$00000007
    dc.l $77570000,$75557000,$55555700,$55555570,$55555557,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555557,$55555777
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$70000000,$57000000,$55700000
    dc.l $55570000,$55577000,$55557700,$55555770,$55555577,$55555557,$55555555,$55555555
    dc.l $55555555,$55555557,$55555577,$55557700,$55577000,$57700000,$77000000,$00000000
    dc.l $00000007,$00000004,$00000004,$00000074,$00000044,$00000044,$00000744,$00000744
    dc.l $00000744,$00000444,$00007444,$00007444,$00007444,$00004444,$00074444,$00074444
    dc.l $00074444,$00744444,$00744444,$00744444,$00744444,$07444444,$07777774,$00000077
    dc.l $77777777,$47777774,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$77777777
    dc.l $70000000,$40000000,$40000000,$47000000,$44000000,$44000000,$44700000,$44700000
    dc.l $44700000,$44400000,$44470000,$44470000,$44470000,$44440000,$44447000,$44447000
    dc.l $44447000,$44444700,$44444700,$44444700,$44444700,$44444470,$47777770,$77000000
    dc.l $00000002,$00000003,$00000003,$00000023,$00000033,$00000033,$00000233,$00000233
    dc.l $00000233,$00000333,$00002333,$00002333,$00002333,$00003333,$00023333,$00023333
    dc.l $00023333,$00233333,$00233333,$00233333,$00233333,$02333333,$02222223,$00000022
    dc.l $22222222,$32222223,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$22222222
    dc.l $20000000,$30000000,$30000000,$32000000,$33000000,$33000000,$33200000,$33200000
    dc.l $33200000,$33300000,$33320000,$33320000,$33320000,$33330000,$33332000,$33332000
    dc.l $33332000,$33333200,$33333200,$33333200,$33333200,$33333320,$32222220,$22000000
    dc.l $00000007,$00000005,$00000005,$00000075,$00000055,$00000055,$00000755,$00000755
    dc.l $00000755,$00000555,$00007555,$00007555,$00007555,$00005555,$00075555,$00075555
    dc.l $00075555,$00755555,$00755555,$00755555,$00755555,$07555555,$07777775,$00000077
    dc.l $77777777,$57777775,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$77777777
    dc.l $70000000,$50000000,$50000000,$57000000,$55000000,$55000000,$55700000,$55700000
    dc.l $55700000,$55500000,$55570000,$55570000,$55570000,$55550000,$55557000,$55557000
    dc.l $55557000,$55555700,$55555700,$55555700,$55555700,$55555570,$57777770,$77000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000004,$00000044
    dc.l $00000444,$00007444,$00074444,$00744444,$07444444,$74444444,$44444444,$44444444
    dc.l $44444444,$74444444,$77444444,$00774444,$00077444,$00000774,$00000077,$00000000
    dc.l $00000477,$00004447,$00044444,$00444444,$04444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$74444444,$77744444
    dc.l $00000000,$70000000,$77700000,$44777000,$44447700,$44444700,$44444700,$44444000
    dc.l $44447000,$44447000,$44440000,$44440000,$44470000,$44470000,$44400000,$44700000
    dc.l $44700000,$44700000,$44000000,$47000000,$47000000,$40000000,$70000000,$70000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000003,$00000033
    dc.l $00000333,$00002333,$00023333,$00233333,$02333333,$23333333,$33333333,$33333333
    dc.l $33333333,$23333333,$22333333,$00223333,$00022333,$00000223,$00000022,$00000000
    dc.l $00000322,$00003332,$00033333,$00333333,$03333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$23333333,$22233333
    dc.l $00000000,$20000000,$22200000,$33222000,$33332200,$33333200,$33333200,$33333000
    dc.l $33332000,$33332000,$33330000,$33330000,$33320000,$33320000,$33300000,$33200000
    dc.l $33200000,$33200000,$33000000,$32000000,$32000000,$30000000,$20000000,$20000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000005,$00000055
    dc.l $00000555,$00007555,$00075555,$00755555,$07555555,$75555555,$55555555,$55555555
    dc.l $55555555,$75555555,$77555555,$00775555,$00077555,$00000775,$00000077,$00000000
    dc.l $00000577,$00005557,$00055555,$00555555,$05555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$75555555,$77755555
    dc.l $00000000,$70000000,$77700000,$55777000,$55557700,$55555700,$55555700,$55555000
    dc.l $55557000,$55557000,$55550000,$55550000,$55570000,$55570000,$55500000,$55700000
    dc.l $55700000,$55700000,$55000000,$57000000,$57000000,$50000000,$70000000,$70000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000077,$00077444,$77444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$74444444,$74444444,$77444444
    dc.l $07444444,$07744444,$00744444,$00074444,$00077444,$00007444,$00000744,$00000774
    dc.l $00000000,$00000000,$00000000,$00000077,$00774444,$74444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444477,$44444770,$44447700,$44477000,$44770000
    dc.l $00000000,$00000000,$07770000,$44477000,$44447000,$44447700,$44444700,$44444770
    dc.l $44444477,$44444447,$44444444,$44444447,$44444470,$44444700,$44447000,$44470000
    dc.l $44700000,$47000000,$70000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000022,$00022333,$22333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$23333333,$23333333,$22333333
    dc.l $02333333,$02233333,$00233333,$00023333,$00022333,$00002333,$00000233,$00000223
    dc.l $00000000,$00000000,$00000000,$00000022,$00223333,$23333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333322,$33333220,$33332200,$33322000,$33220000
    dc.l $00000000,$00000000,$02220000,$33322000,$33332000,$33332200,$33333200,$33333220
    dc.l $33333322,$33333332,$33333333,$33333332,$33333320,$33333200,$33332000,$33320000
    dc.l $33200000,$32000000,$20000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000077,$00077555,$77555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$75555555,$75555555,$77555555
    dc.l $07555555,$07755555,$00755555,$00075555,$00077555,$00007555,$00000755,$00000775
    dc.l $00000000,$00000000,$00000000,$00000077,$00775555,$75555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555577,$55555770,$55557700,$55577000,$55770000
    dc.l $00000000,$00000000,$07770000,$55577000,$55557000,$55557700,$55555700,$55555770
    dc.l $55555577,$55555557,$55555555,$55555557,$55555570,$55555700,$55557000,$55570000
    dc.l $55700000,$57000000,$70000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$07700000,$07477770,$07444447,$07444444,$07444444,$77444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$77444444,$07444444,$07444444,$07444447,$07477770,$07700000,$00000000
    dc.l $00000000,$00000000,$00000000,$77000000,$44477700,$44444447,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444447,$44477700,$77000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$77000000,$44447000,$44444447
    dc.l $44444447,$44444477,$44444477,$44444477,$44444477,$44444477,$44444477,$44444447
    dc.l $44444447,$44447000,$77000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$02200000,$02322220,$02333332,$02333333,$02333333,$22333333,$23333333
    dc.l $23333333,$23333333,$23333333,$23333333,$23333333,$23333333,$23333333,$23333333
    dc.l $23333333,$22333333,$02333333,$02333333,$02333332,$02322220,$02200000,$00000000
    dc.l $00000000,$00000000,$00000000,$22000000,$33322200,$33333332,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333332,$33322200,$22000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$22000000,$33332000,$33333332
    dc.l $33333332,$33333322,$33333322,$33333322,$33333322,$33333322,$33333322,$33333332
    dc.l $33333332,$33332000,$22000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$07700000,$07577770,$07555557,$07555555,$07555555,$77555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$77555555,$07555555,$07555555,$07555557,$07577770,$07700000,$00000000
    dc.l $00000000,$00000000,$00000000,$77000000,$55577700,$55555557,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555557,$55577700,$77000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$77000000,$55557000,$55555557
    dc.l $55555557,$55555577,$55555577,$55555577,$55555577,$55555577,$55555577,$55555557
    dc.l $55555557,$55557000,$77000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000774,$00000744,$00007444,$00077444,$00074444,$00744444,$07744444,$07444444
    dc.l $77444444,$74444444,$74444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $77444444,$00077444,$00000077,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $44700000,$44470000,$44447000,$44444700,$44444470,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$74444444,$00774444,$00000077,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$40000000,$44000000
    dc.l $44400000,$44440000,$44444000,$44444400,$44444440,$44444444,$44444447,$44444477
    dc.l $44444770,$44444700,$44447700,$44447000,$44477000,$07770000,$00000000,$00000000
    dc.l $00000223,$00000233,$00002333,$00022333,$00023333,$00233333,$02233333,$02333333
    dc.l $22333333,$23333333,$23333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $22333333,$00022333,$00000022,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $33200000,$33320000,$33332000,$33333200,$33333320,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$23333333,$00223333,$00000022,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$30000000,$33000000
    dc.l $33300000,$33330000,$33333000,$33333300,$33333330,$33333333,$33333332,$33333322
    dc.l $33333220,$33333200,$33332200,$33332000,$33322000,$02220000,$00000000,$00000000
BookSpriteExtraTiles:
    ; Tiles $0001..$0009 (9 tiles = Wedge 11 lit) + $000A..$001B (18 tiles = 8x24 Strip cells)
    dc.l $00000775,$00000755,$00007555,$00077555,$00075555,$00755555,$07755555,$07555555
    dc.l $77555555,$75555555,$75555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $77555555,$00077555,$00000077,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $55700000,$55570000,$55557000,$55555700,$55555570,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$75555555,$00775555,$00000077,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$50000000,$55000000
    dc.l $55500000,$55550000,$55555000,$55555500,$55555550,$55555555,$55555557,$55555577
    dc.l $55555770,$55555700,$55557700,$55557000,$55577000,$07770000,$00000000,$00000000
    dc.l $77777777,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447
    dc.l $74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447
    dc.l $74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$77777777
    dc.l $77777777,$73333337,$73333337,$73333337,$73333337,$73333337,$73333337,$73333337
    dc.l $73333337,$73333337,$73333337,$73333337,$73333337,$73333337,$73333337,$73333337
    dc.l $73333337,$73333337,$73333337,$73333337,$73333337,$73333337,$73333337,$77777777
    dc.l $77777777,$75555557,$75555557,$75555557,$75555557,$75555557,$75555557,$75555557
    dc.l $75555557,$75555557,$75555557,$75555557,$75555557,$75555557,$75555557,$75555557
    dc.l $75555557,$75555557,$75555557,$75555557,$75555557,$75555557,$75555557,$77777777
    dc.l $77777777,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447
    dc.l $74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$77777777,$74444447
    dc.l $74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$77777777
    dc.l $77777777,$73333337,$73333337,$73333337,$73333337,$73333337,$73333337,$73333337
    dc.l $73333337,$73333337,$73333337,$73333337,$73333337,$73333337,$77777777,$74444447
    dc.l $74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$77777777
    dc.l $77777777,$75555557,$75555557,$75555557,$75555557,$75555557,$75555557,$75555557
    dc.l $75555557,$75555557,$75555557,$75555557,$75555557,$75555557,$77777777,$74444447
    dc.l $74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$74444447,$77777777
BookStripLargeTiles:
    dc.l $77777777,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$77777777
    dc.l $77000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$77000000
    dc.l $77777777,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$77777777
    dc.l $77000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$77000000
    dc.l $77777777,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$77777777
    dc.l $77000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$77000000
    dc.l $77777777,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$77777777,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$77777777
    dc.l $77000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$77000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$77000000
    dc.l $77777777,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$77777777,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$77777777
    dc.l $77000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$77000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$77000000
    dc.l $77777777,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$77777777,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$77777777
    dc.l $77000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$77000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$77000000
BookMedSingleTiles:
    dc.l $00000000,$00000000,$77777777,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$77777777,$00000000,$00000000
    dc.l $00000000,$00000000,$77000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$77000000,$00000000,$00000000
    dc.l $00000000,$00000000,$77777777,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$77777777,$00000000,$00000000
    dc.l $00000000,$00000000,$77000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$37000000,$37000000,$77000000,$00000000,$00000000
    dc.l $00000000,$00000000,$77777777,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$77777777,$00000000,$00000000
    dc.l $00000000,$00000000,$77000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$77000000,$00000000,$00000000
    dc.l $00000000,$00000000,$77777777,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$77777777,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$77777777,$00000000,$00000000
    dc.l $00000000,$00000000,$77000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$77000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$77000000,$00000000,$00000000
    dc.l $00000000,$00000000,$77777777,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$77777777,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$77777777,$00000000,$00000000
    dc.l $00000000,$00000000,$77000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000,$37000000
    dc.l $37000000,$37000000,$37000000,$77000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$77000000,$00000000,$00000000
    dc.l $00000000,$00000000,$77777777,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$77777777,$74444444,$74444444,$74444444,$74444444
    dc.l $74444444,$74444444,$74444444,$74444444,$74444444,$77777777,$00000000,$00000000
    dc.l $00000000,$00000000,$77000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$77000000,$47000000,$47000000,$47000000,$47000000
    dc.l $47000000,$47000000,$47000000,$47000000,$47000000,$77000000,$00000000,$00000000
    dc.l $00000000,$00000000,$77777777,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$77777777,$00000000,$00000000
    dc.l $08800000,$08800000,$77000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000,$57000000
    dc.l $57000000,$57000000,$57000000,$57000000,$57000000,$77000000,$08800000,$08800000
    dc.l $00000000,$00000000,$77777777,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$77777777,$00000000,$00000000
    dc.l $08800000,$08800000,$78800000,$58800000,$58800000,$58800000,$58800000,$58800000
    dc.l $58800000,$58800000,$58800000,$58800000,$58800000,$58800000,$58800000,$58800000
    dc.l $58800000,$58800000,$58800000,$58800000,$58800000,$58800000,$58800000,$58800000
    dc.l $58800000,$58800000,$58800000,$58800000,$58800000,$78800000,$08800000,$08800000
    dc.l $00000000,$00000000,$77777777,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555,$75555555
    dc.l $75555555,$75555555,$75555555,$75555555,$75555555,$77777777,$00000000,$00000000
    dc.l $08800000,$08800000,$78800000,$58800000,$58800000,$58800000,$58800000,$58800000
    dc.l $58800000,$58800000,$58800000,$58800000,$58800000,$58800000,$58800000,$58800000
    dc.l $58800000,$58800000,$58800000,$58800000,$58800000,$58800000,$58800000,$58800000
    dc.l $58800000,$58800000,$58800000,$58800000,$58800000,$78800000,$08800000,$08800000
    dc.l $00000000,$00000000,$77777777,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333,$73333333
    dc.l $73333333,$73333333,$73333333,$73333333,$73333333,$77777777,$00000000,$00000000
    dc.l $08800000,$08800000,$78800000,$38800000,$38800000,$38800000,$38800000,$38800000
    dc.l $38800000,$38800000,$38800000,$38800000,$38800000,$38800000,$38800000,$38800000
    dc.l $38800000,$38800000,$38800000,$38800000,$38800000,$38800000,$38800000,$38800000
    dc.l $38800000,$38800000,$38800000,$38800000,$38800000,$78800000,$08800000,$08800000
BookNutLgOut:
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
BookNutLgFlu:
    dc.l $00000000,$00000000,$00000000,$00000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$00000000,$00000000,$00000000,$00000000
BookNutSmFlu:
    dc.l $00000000,$00000000,$00000000,$00000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000,$88000000
    dc.l $88000000,$88000000,$88000000,$88000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
BookWedgeXY:
    dc.w 173,178
    dc.w 188,174
    dc.w 203,178
    dc.w 214,189
    dc.w 218,204
    dc.w 214,219
    dc.w 203,230
    dc.w 188,234
    dc.w 173,230
    dc.w 162,219
    dc.w 158,204
    dc.w 162,189
BookMedWedgeTiles:
    ; 288 tiles ($04D0..$05EF at VRAM $9A00..$BDFF): exact v179 Wedges 0..5 x 3 states x 16 tiles (32x32)
    dc.l $00000000,$00000000,$00000000,$00000000,$00000007,$00000077,$00007774,$00077444
    dc.l $00774444,$77444444,$74444444,$44444444,$44444444,$44444444,$74444444,$77444444
    dc.l $07744444,$00774444,$00077444,$00007744,$00000774,$00000077,$00000007,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000007,$00000777,$00077744,$07774444,$77444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$74444444,$77444444
    dc.l $07744444,$00774444,$00077444,$00007744,$00000774,$00000074,$00000007,$00000000
    dc.l $77744700,$44444700,$44444770,$44444470,$44444470,$44444470,$44444447,$44444447
    dc.l $44444447,$44444447,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444447,$44444777,$44447700,$74477000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$70000000,$70000000,$70000000,$70000000,$47000000,$47000000,$47000000
    dc.l $44000000,$44700000,$44700000,$44700000,$44400000,$44470000,$44470000,$44440000
    dc.l $44447000,$44447000,$44477000,$47777000,$77000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000002,$00000022,$00002223,$00022333
    dc.l $00223333,$22333333,$23333333,$33333333,$33333333,$33333333,$23333333,$22333333
    dc.l $02233333,$00223333,$00022333,$00002233,$00000223,$00000022,$00000002,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000002,$00000222,$00022233,$02223333,$22333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$23333333,$22333333
    dc.l $02233333,$00223333,$00022333,$00002233,$00000223,$00000023,$00000002,$00000000
    dc.l $22233200,$33333200,$33333220,$33333320,$33333320,$33333320,$33333332,$33333332
    dc.l $33333332,$33333332,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333332,$33333222,$33332200,$23322000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$20000000,$20000000,$20000000,$20000000,$32000000,$32000000,$32000000
    dc.l $33000000,$33200000,$33200000,$33200000,$33300000,$33320000,$33320000,$33330000
    dc.l $33332000,$33332000,$33322000,$32222000,$22000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000007,$00000077,$00007775,$00077555
    dc.l $00775555,$77555555,$75555555,$55555555,$55555555,$55555555,$75555555,$77555555
    dc.l $07755555,$00775555,$00077555,$00007755,$00000775,$00000077,$00000007,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000007,$00000777,$00077755,$07775555,$77555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$75555555,$77555555
    dc.l $07755555,$00775555,$00077555,$00007755,$00000775,$00000075,$00000007,$00000000
    dc.l $77755700,$55555700,$55555770,$55555570,$55555570,$55555570,$55555557,$55555557
    dc.l $55555557,$55555557,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555557,$55555777,$55557700,$75577000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$70000000,$70000000,$70000000,$70000000,$57000000,$57000000,$57000000
    dc.l $55000000,$55700000,$55700000,$55700000,$55500000,$55570000,$55570000,$55550000
    dc.l $55557000,$55557000,$55577000,$57777000,$77000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000077,$00077777,$00074444,$00074444,$00077444,$00007444
    dc.l $00007444,$00007444,$00007744,$00000744,$00000744,$00000744,$00000074,$00000074
    dc.l $00000074,$00000074,$00000007,$00000007,$00000007,$00000007,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$77777777,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$74444444
    dc.l $74444444,$74444444,$04444444,$07444444,$07444444,$00444444,$00447777,$00777777
    dc.l $00000000,$70000000,$77777777,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444447,$44444447,$44444440,$77777440,$77777770
    dc.l $00000000,$00000000,$77700000,$47777700,$44444700,$44444700,$44447700,$44447000
    dc.l $44447000,$44447000,$44477000,$44470000,$44470000,$44470000,$44700000,$44700000
    dc.l $44700000,$44700000,$47000000,$47000000,$47000000,$47000000,$40000000,$70000000
    dc.l $70000000,$70000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000022,$00022222,$00023333,$00023333,$00022333,$00002333
    dc.l $00002333,$00002333,$00002233,$00000233,$00000233,$00000233,$00000023,$00000023
    dc.l $00000023,$00000023,$00000002,$00000002,$00000002,$00000002,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$22222222,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$23333333
    dc.l $23333333,$23333333,$03333333,$02333333,$02333333,$00333333,$00332222,$00222222
    dc.l $00000000,$20000000,$22222222,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333332,$33333332,$33333330,$22222330,$22222220
    dc.l $00000000,$00000000,$22200000,$32222200,$33333200,$33333200,$33332200,$33332000
    dc.l $33332000,$33332000,$33322000,$33320000,$33320000,$33320000,$33200000,$33200000
    dc.l $33200000,$33200000,$32000000,$32000000,$32000000,$32000000,$30000000,$20000000
    dc.l $20000000,$20000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000077,$00077777,$00075555,$00075555,$00077555,$00007555
    dc.l $00007555,$00007555,$00007755,$00000755,$00000755,$00000755,$00000075,$00000075
    dc.l $00000075,$00000075,$00000007,$00000007,$00000007,$00000007,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$77777777,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$75555555
    dc.l $75555555,$75555555,$05555555,$07555555,$07555555,$00555555,$00557777,$00777777
    dc.l $00000000,$70000000,$77777777,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555557,$55555557,$55555550,$77777550,$77777770
    dc.l $00000000,$00000000,$77700000,$57777700,$55555700,$55555700,$55557700,$55557000
    dc.l $55557000,$55557000,$55577000,$55570000,$55570000,$55570000,$55700000,$55700000
    dc.l $55700000,$55700000,$57000000,$57000000,$57000000,$57000000,$50000000,$70000000
    dc.l $70000000,$70000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000007,$00000007,$00000007,$00000007,$00000074,$00000074,$00000074
    dc.l $00000044,$00000744,$00000744,$00000744,$00000444,$00007444,$00007444,$00004444
    dc.l $00074444,$00074444,$00077444,$00077774,$00000077,$00000000,$00000000,$00000000
    dc.l $00744777,$00744444,$07744444,$07444444,$07444444,$07444444,$74444444,$74444444
    dc.l $74444444,$74444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$74444444,$77744444,$00774444,$00077440
    dc.l $70000000,$77700000,$44777000,$44447770,$44444477,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444447,$44444470
    dc.l $44444700,$44447000,$44470000,$44700000,$47000000,$40000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$70000000,$77000000,$47770000,$44477000
    dc.l $44447700,$44444477,$44444447,$44444444,$44444444,$44444444,$44444447,$44444470
    dc.l $44444700,$44447000,$44470000,$44700000,$47000000,$70000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000002,$00000002,$00000002,$00000002,$00000023,$00000023,$00000023
    dc.l $00000033,$00000233,$00000233,$00000233,$00000333,$00002333,$00002333,$00003333
    dc.l $00023333,$00023333,$00022333,$00022223,$00000022,$00000000,$00000000,$00000000
    dc.l $00233222,$00233333,$02233333,$02333333,$02333333,$02333333,$23333333,$23333333
    dc.l $23333333,$23333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$23333333,$22233333,$00223333,$00022330
    dc.l $20000000,$22200000,$33222000,$33332220,$33333322,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333332,$33333320
    dc.l $33333200,$33332000,$33320000,$33200000,$32000000,$30000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$20000000,$22000000,$32220000,$33322000
    dc.l $33332200,$33333322,$33333332,$33333333,$33333333,$33333333,$33333332,$33333320
    dc.l $33333200,$33332000,$33320000,$33200000,$32000000,$20000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000007,$00000007,$00000007,$00000007,$00000075,$00000075,$00000075
    dc.l $00000055,$00000755,$00000755,$00000755,$00000555,$00007555,$00007555,$00005555
    dc.l $00075555,$00075555,$00077555,$00077775,$00000077,$00000000,$00000000,$00000000
    dc.l $00755777,$00755555,$07755555,$07555555,$07555555,$07555555,$75555555,$75555555
    dc.l $75555555,$75555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$75555555,$77755555,$00775555,$00077550
    dc.l $70000000,$77700000,$55777000,$55557770,$55555577,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555557,$55555570
    dc.l $55555700,$55557000,$55570000,$55700000,$57000000,$50000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$70000000,$77000000,$57770000,$55577000
    dc.l $55557700,$55555577,$55555557,$55555555,$55555555,$55555555,$55555557,$55555570
    dc.l $55555700,$55557000,$55570000,$55700000,$57000000,$70000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000007,$00000077,$00000774,$00007744,$00077444,$00774444,$07444444
    dc.l $74444444,$44444444,$44444444,$74444444,$77444444,$07744444,$00744444,$00774444
    dc.l $00074444,$00077444,$00007444,$00007744,$00007777,$00000000,$00000000,$00000000
    dc.l $00000000,$00000007,$00000077,$00000774,$00007744,$00077444,$00774444,$07744444
    dc.l $77444444,$74444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44447770,$47700000,$00000000,$00000000,$00000000,$00000000
    dc.l $77444770,$74444470,$44444447,$44444447,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444477
    dc.l $44477770,$77700000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$70000000,$77000000,$47000000,$47700000,$44770000
    dc.l $44470000,$44477000,$44447000,$44447700,$44444700,$44444770,$44444470,$44444477
    dc.l $44444447,$44444447,$44444447,$44444444,$44444444,$44444777,$44777700,$77000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000002,$00000022,$00000223,$00002233,$00022333,$00223333,$02333333
    dc.l $23333333,$33333333,$33333333,$23333333,$22333333,$02233333,$00233333,$00223333
    dc.l $00023333,$00022333,$00002333,$00002233,$00002222,$00000000,$00000000,$00000000
    dc.l $00000000,$00000002,$00000022,$00000223,$00002233,$00022333,$00223333,$02233333
    dc.l $22333333,$23333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33332220,$32200000,$00000000,$00000000,$00000000,$00000000
    dc.l $22333220,$23333320,$33333332,$33333332,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333322
    dc.l $33322220,$22200000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$20000000,$22000000,$32000000,$32200000,$33220000
    dc.l $33320000,$33322000,$33332000,$33332200,$33333200,$33333220,$33333320,$33333322
    dc.l $33333332,$33333332,$33333332,$33333333,$33333333,$33333222,$33222200,$22000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000007,$00000077,$00000775,$00007755,$00077555,$00775555,$07555555
    dc.l $75555555,$55555555,$55555555,$75555555,$77555555,$07755555,$00755555,$00775555
    dc.l $00075555,$00077555,$00007555,$00007755,$00007777,$00000000,$00000000,$00000000
    dc.l $00000000,$00000007,$00000077,$00000775,$00007755,$00077555,$00775555,$07755555
    dc.l $77555555,$75555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55557770,$57700000,$00000000,$00000000,$00000000,$00000000
    dc.l $77555770,$75555570,$55555557,$55555557,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555577
    dc.l $55577770,$77700000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$70000000,$77000000,$57000000,$57700000,$55770000
    dc.l $55570000,$55577000,$55557000,$55557700,$55555700,$55555770,$55555570,$55555577
    dc.l $55555557,$55555557,$55555557,$55555555,$55555555,$55555777,$55777700,$77000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000077,$00077444,$74444444,$74444444,$77444444,$77444444,$77444444,$77444444
    dc.l $77444444,$77444444,$77444444,$77444444,$77444444,$74444444,$74444444,$00077444
    dc.l $00000077,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000077,$00777744
    dc.l $74444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $74444444,$00777744,$00000077,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000777,$00777744,$77444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$77444444,$00777744,$00000777,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$07777000,$77447000,$44447000,$44447700,$44447700
    dc.l $44444700,$44444700,$44444700,$44444700,$44444700,$44444700,$44444700,$44444700
    dc.l $44444770,$44444700,$44444700,$44444700,$44444700,$44444700,$44444700,$44444700
    dc.l $44444700,$44447700,$44447700,$44447000,$77447000,$07777000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000022,$00022333,$23333333,$23333333,$22333333,$22333333,$22333333,$22333333
    dc.l $22333333,$22333333,$22333333,$22333333,$22333333,$23333333,$23333333,$00022333
    dc.l $00000022,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000022,$00222233
    dc.l $23333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $23333333,$00222233,$00000022,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000222,$00222233,$22333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$22333333,$00222233,$00000222,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$02222000,$22332000,$33332000,$33332200,$33332200
    dc.l $33333200,$33333200,$33333200,$33333200,$33333200,$33333200,$33333200,$33333200
    dc.l $33333220,$33333200,$33333200,$33333200,$33333200,$33333200,$33333200,$33333200
    dc.l $33333200,$33332200,$33332200,$33332000,$22332000,$02222000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000077,$00077555,$75555555,$75555555,$77555555,$77555555,$77555555,$77555555
    dc.l $77555555,$77555555,$77555555,$77555555,$77555555,$75555555,$75555555,$00077555
    dc.l $00000077,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000077,$00777755
    dc.l $75555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $75555555,$00777755,$00000077,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000777,$00777755,$77555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$77555555,$00777755,$00000777,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$07777000,$77557000,$55557000,$55557700,$55557700
    dc.l $55555700,$55555700,$55555700,$55555700,$55555700,$55555700,$55555700,$55555700
    dc.l $55555770,$55555700,$55555700,$55555700,$55555700,$55555700,$55555700,$55555700
    dc.l $55555700,$55557700,$55557700,$55557000,$77557000,$07777000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00007777,$00007744,$00007444,$00077444,$00074444
    dc.l $00774444,$00744444,$07744444,$77444444,$74444444,$44444444,$44444444,$04444444
    dc.l $00444444,$00074444,$00007444,$00000744,$00000074,$00000007,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$47700000,$44447770,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$74444444,$07444444
    dc.l $00744444,$00074444,$00007444,$00000744,$00000074,$00000007,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$77700000,$44477770
    dc.l $44444477,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444447,$44444447,$74444470,$07444770
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $77000000,$44777700,$44444777,$44444444,$44444444,$44444447,$44444447,$44444447
    dc.l $44444477,$44444470,$44444770,$44444700,$44447700,$44447000,$44477000,$44470000
    dc.l $44770000,$47700000,$47000000,$77000000,$70000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00002222,$00002233,$00002333,$00022333,$00023333
    dc.l $00223333,$00233333,$02233333,$22333333,$23333333,$33333333,$33333333,$03333333
    dc.l $00333333,$00023333,$00002333,$00000233,$00000023,$00000002,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$32200000,$33332220,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$23333333,$02333333
    dc.l $00233333,$00023333,$00002333,$00000233,$00000023,$00000002,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$22200000,$33322220
    dc.l $33333322,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333332,$33333332,$23333320,$02333220
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $22000000,$33222200,$33333222,$33333333,$33333333,$33333332,$33333332,$33333332
    dc.l $33333322,$33333320,$33333220,$33333200,$33332200,$33332000,$33322000,$33320000
    dc.l $33220000,$32200000,$32000000,$22000000,$20000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00007777,$00007755,$00007555,$00077555,$00075555
    dc.l $00775555,$00755555,$07755555,$77555555,$75555555,$55555555,$55555555,$05555555
    dc.l $00555555,$00075555,$00007555,$00000755,$00000075,$00000007,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$57700000,$55557770,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$75555555,$07555555
    dc.l $00755555,$00075555,$00007555,$00000755,$00000075,$00000007,$00000000,$00000000
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$77700000,$55577770
    dc.l $55555577,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555557,$55555557,$75555570,$07555770
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000
    dc.l $77000000,$55777700,$55555777,$55555555,$55555555,$55555557,$55555557,$55555557
    dc.l $55555577,$55555570,$55555770,$55555700,$55557700,$55557000,$55577000,$55570000
    dc.l $55770000,$57700000,$57000000,$77000000,$70000000,$00000000,$00000000,$00000000
BookMedWedgeXY:
    dc.w 164,168
    dc.w 183,163
    dc.w 203,168
    dc.w 218,183
    dc.w 223,202
    dc.w 218,222
    dc.w 202,236
    dc.w 183,241
    dc.w 163,236
    dc.w 148,221
    dc.w 143,202
    dc.w 148,182
BookMedWedgeBaseTile:
    dc.w $04D0
    dc.w $0500
    dc.w $0530
    dc.w $0560
    dc.w $0590
    dc.w $05C0
    dc.w $1CD0
    dc.w $1D00
    dc.w $1D30
    dc.w $1D60
    dc.w $1D90
    dc.w $1DC0
BookPlaneBXLCount:
    dc.w 565
BookPlaneBXLTiles:
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000077,$00007777
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000022,$00002222
    dc.l $00000000,$00000000,$00000000,$00000077,$00077777,$77777744,$77744444,$44444444
    dc.l $00000000,$00000000,$00000000,$00000022,$00022222,$22222233,$22233333,$33333333
    dc.l $00000000,$00000000,$00000000,$00000077,$00077777,$77777755,$77755555,$55555555
    dc.l $00000000,$00000007,$07777777,$77777744,$77444444,$77444444,$77444444,$77444444
    dc.l $00000000,$00000002,$02222222,$22222233,$72333333,$72333333,$72333333,$72333333
    dc.l $00000000,$00000007,$07777777,$77777755,$77555555,$77555555,$77555555,$77555555
    dc.l $00000000,$00000007,$07777777,$77777744,$27444444,$27444444,$27444444,$27444444
    dc.l $00000000,$00000002,$02222222,$22222233,$22333333,$22333333,$22333333,$22333333
    dc.l $00000000,$00000007,$07777777,$77777755,$27555555,$27555555,$27555555,$27555555
    dc.l $00000000,$77777777,$77777777,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $00000000,$22222222,$22222222,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $00000000,$77777777,$77777777,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $00000000,$00000077,$77777777,$77777444,$74444444,$74444444,$74444444,$74444444
    dc.l $00000000,$00000022,$22222222,$22222333,$23333333,$23333333,$23333333,$23333333
    dc.l $00000000,$00000077,$77777777,$77777555,$75555555,$75555555,$75555555,$75555555
    dc.l $00000000,$00000000,$00000000,$00000777,$00777777,$77777447,$77444447,$44444447
    dc.l $00000000,$00000000,$00000000,$00000227,$00222227,$22222337,$22333332,$33333332
    dc.l $00000000,$00000000,$00000000,$00000777,$00777777,$77777557,$77555557,$55555557
    dc.l $00000000,$00000000,$00000000,$00000772,$00777772,$77777442,$77444447,$44444447
    dc.l $00000000,$00000000,$00000000,$00000222,$00222222,$22222332,$22333332,$33333332
    dc.l $00000000,$00000000,$00000000,$00000772,$00777772,$77777552,$77555557,$55555557
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000007,$00000777,$00077774
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000002,$00000222,$00022223
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000007,$00000777,$00077775
    dc.l $00000000,$00000000,$00000077,$00000777,$00077774,$00777444,$07774444,$77744444
    dc.l $00000000,$00000000,$00000022,$00000222,$00022223,$00222333,$02223333,$22233333
    dc.l $00000000,$00000000,$00000077,$00000777,$00077775,$00777555,$07775555,$77755555
    dc.l $00777744,$77774444,$77444444,$74444444,$44444444,$44444444,$44444444,$44444444
    dc.l $00222233,$22223333,$22333333,$23333333,$33333333,$33333333,$33333333,$33333333
    dc.l $00777755,$77775555,$77555555,$75555555,$55555555,$55555555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $44444777,$44444774,$44444774,$44444774,$44447744,$44447744,$44447744,$44447744
    dc.l $33333277,$33333274,$33333274,$33333274,$33332744,$33332744,$33332744,$33337744
    dc.l $44775555,$44775555,$44775555,$44775555,$47755555,$47755555,$47755555,$77755555
    dc.l $22744444,$32744444,$32744444,$32744444,$33274444,$33274444,$33274444,$33224444
    dc.l $22233333,$32233333,$32233333,$32233333,$33223333,$33223333,$33223333,$33223333
    dc.l $22755555,$32755555,$32755555,$32755555,$33275555,$33275555,$33275555,$33225555
    dc.l $44444777,$44444775,$44444775,$44444775,$44447755,$44447755,$44447755,$44447755
    dc.l $33333277,$33333275,$33333275,$33333275,$33332755,$33332755,$33332755,$33337755
    dc.l $55555777,$55555775,$55555775,$55555775,$55557755,$55557755,$55557755,$55557755
    dc.l $44444477,$44444477,$44444477,$44444477,$44444774,$44444774,$44444774,$44444774
    dc.l $32744444,$32744444,$32744444,$37744444,$27444444,$27444444,$77444444,$77444444
    dc.l $44444477,$44444477,$44444477,$44444477,$44444775,$44444775,$44444775,$44444775
    dc.l $22333333,$22333333,$72333333,$72333333,$42233333,$47233333,$47233333,$47233333
    dc.l $22333333,$22333333,$22333333,$22333333,$32233333,$32233333,$32233333,$32233333
    dc.l $22333333,$22333333,$72333333,$72333333,$52233333,$57233333,$57233333,$57233333
    dc.l $47755555,$47755555,$47755555,$47755555,$77555555,$77555555,$77555555,$77555555
    dc.l $32755555,$32755555,$32755555,$37755555,$27555555,$27555555,$77555555,$77555555
    dc.l $55555577,$55555577,$55555577,$55555577,$55555775,$55555775,$55555775,$55555775
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444447
    dc.l $23333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555557
    dc.l $07777444,$77744444,$74444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $02222333,$22233333,$23333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $07777555,$77755555,$75555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $00000000,$00000007,$00000777,$00007777,$00777744,$07774444,$77744444,$77444444
    dc.l $00000000,$00000002,$00000222,$00002222,$00222233,$02223333,$22233333,$22333333
    dc.l $00000000,$00000007,$00000777,$00007777,$00777755,$07775555,$77755555,$77555555
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000007
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000002
    dc.l $00000077,$00000777,$00007774,$00077744,$00777744,$07777774,$77744777,$77444477
    dc.l $00000077,$00000777,$00007774,$00077744,$00227744,$02222774,$22233277,$22333327
    dc.l $00000077,$00000777,$00007774,$00077744,$00777744,$07777774,$77755777,$77555577
    dc.l $00000022,$00000222,$00002223,$00022233,$00772233,$07777223,$77744722,$77444472
    dc.l $00000022,$00000222,$00002223,$00022233,$00222233,$02222223,$22233222,$22333322
    dc.l $00000022,$00000222,$00002223,$00022233,$00772233,$07777223,$77755722,$77555572
    dc.l $00000077,$00000777,$00007775,$00077755,$00777755,$07777775,$77744777,$77444477
    dc.l $00000077,$00000777,$00007775,$00077755,$00227755,$02222775,$22233277,$22333327
    dc.l $00000077,$00000777,$00007775,$00077755,$00777755,$07777775,$77755777,$77555577
    dc.l $44444447,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444447
    dc.l $23333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$23333333
    dc.l $55555557,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555557
    dc.l $44444744,$44447744,$44447744,$44447744,$44477444,$44477444,$44477444,$44477444
    dc.l $33327444,$33327444,$33327444,$33377444,$33274444,$33274444,$33274444,$33744444
    dc.l $44444755,$44447755,$44447755,$44447755,$44477555,$44477555,$44477555,$44477555
    dc.l $33327444,$33327444,$33327444,$33322444,$33332744,$33332744,$33332744,$33333244
    dc.l $33233333,$33223333,$33223333,$33223333,$33322333,$33322333,$33322333,$33322333
    dc.l $33327555,$33327555,$33327555,$33322555,$33332755,$33332755,$33332755,$33333255
    dc.l $44477555,$44477555,$44477555,$44477555,$44775555,$44775555,$44775555,$44755555
    dc.l $33327555,$33327555,$33327555,$33377555,$33275555,$33275555,$33275555,$33755555
    dc.l $55555755,$55557755,$55557755,$55557755,$55577555,$55577555,$55577555,$55577555
    dc.l $44447444,$44477444,$44477444,$44477444,$44774444,$44774444,$44774444,$44774444
    dc.l $33337444,$33327444,$33327444,$33377444,$33274444,$33274444,$33274444,$33774444
    dc.l $44447755,$44447755,$44447755,$44447755,$44477555,$44477555,$44477555,$44475555
    dc.l $33324444,$33327444,$33327444,$33322444,$33332744,$33332744,$33332744,$33332244
    dc.l $33223333,$33223333,$33223333,$33223333,$33322333,$33322333,$33322333,$33332333
    dc.l $33325555,$33327555,$33327555,$33322555,$33332755,$33332755,$33332755,$33332255
    dc.l $44447555,$44477555,$44477555,$44477555,$44775555,$44775555,$44775555,$44775555
    dc.l $33337555,$33327555,$33327555,$33377555,$33275555,$33275555,$33275555,$33775555
    dc.l $55557555,$55577555,$55577555,$55577555,$55775555,$55775555,$55775555,$55775555
    dc.l $00000777,$00007774,$00077744,$00777444,$07777444,$77777744,$77447774,$74444777
    dc.l $00000777,$00007774,$00077744,$00277444,$02277444,$22227744,$22332774,$23333277
    dc.l $00000777,$00007774,$00077744,$00777444,$07777444,$77777744,$77557774,$75555777
    dc.l $00000222,$00002223,$00022233,$00722333,$07722333,$77772233,$77447223,$74444722
    dc.l $00000222,$00002223,$00022233,$00222333,$02222333,$22222233,$22332223,$23333222
    dc.l $00000222,$00002223,$00022233,$00722333,$07722333,$77772233,$77557223,$75555722
    dc.l $00000777,$00007775,$00077755,$00777555,$07777555,$77777755,$77447775,$74444777
    dc.l $00000777,$00007775,$00077755,$00277555,$02277555,$22227755,$22332775,$23333277
    dc.l $00000777,$00007775,$00077755,$00777555,$07777555,$77777755,$77557775,$75555777
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000007,$00000007
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000002,$00000002
    dc.l $00000007,$00000077,$00000777,$00007774,$00007744,$00077444,$00777444,$00774444
    dc.l $00000002,$00000022,$00000222,$00002223,$00002233,$00022333,$00222333,$00223333
    dc.l $00000007,$00000077,$00000777,$00007775,$00007755,$00077555,$00777555,$00775555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$74444447
    dc.l $23333332,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$75555557
    dc.l $44444477,$44444777,$44447774,$44477744,$44777444,$47774444,$77744444,$77444444
    dc.l $33333327,$33333277,$33332774,$33327744,$33277444,$32774444,$27744444,$77444444
    dc.l $44444477,$44444777,$44447775,$44477755,$44777555,$47775555,$77755555,$77555555
    dc.l $22333333,$72233333,$47223333,$44722333,$44472233,$44447223,$44444722,$44444472
    dc.l $22333333,$22233333,$32223333,$33222333,$33322233,$33332223,$33333222,$33333322
    dc.l $22333333,$72233333,$57223333,$55722333,$55572233,$55557223,$55555722,$55555572
    dc.l $33333327,$33333277,$33332775,$33327755,$33277555,$32775555,$27755555,$77555555
    dc.l $55555577,$55555777,$55557775,$55577755,$55777555,$57775555,$77755555,$77555555
    dc.l $44444447,$44444447,$44444477,$44444477,$44444474,$44444774,$44444774,$44444774
    dc.l $32744444,$32744444,$37744444,$37444444,$27444444,$27444444,$74444444,$74444444
    dc.l $44444447,$44444447,$44444477,$44444477,$44444475,$44444775,$44444775,$44444775
    dc.l $23333333,$23333333,$72333333,$72333333,$42333333,$42233333,$47233333,$47233333
    dc.l $23333333,$23333333,$22333333,$22333333,$32333333,$32233333,$32233333,$32233333
    dc.l $23333333,$23333333,$72333333,$72333333,$52333333,$52233333,$57233333,$57233333
    dc.l $47755555,$47755555,$47755555,$47555555,$77555555,$77555555,$75555555,$75555555
    dc.l $32755555,$32755555,$37755555,$37555555,$27555555,$27555555,$75555555,$75555555
    dc.l $55555557,$55555557,$55555577,$55555577,$55555575,$55555775,$55555775,$55555775
    dc.l $44444474,$44444474,$44444774,$44444774,$44444744,$44447744,$44447744,$44447744
    dc.l $33333374,$33333374,$33333274,$33333274,$33333744,$33332744,$33332744,$33337744
    dc.l $44775555,$44775555,$44775555,$44755555,$47755555,$47755555,$47555555,$47555555
    dc.l $32444444,$32444444,$32744444,$32744444,$33244444,$33274444,$33274444,$33224444
    dc.l $32333333,$32333333,$32233333,$32233333,$33233333,$33223333,$33223333,$33223333
    dc.l $32555555,$32555555,$32755555,$32755555,$33255555,$33275555,$33275555,$33225555
    dc.l $44444475,$44444475,$44444775,$44444775,$44444755,$44447755,$44447755,$44447755
    dc.l $33333375,$33333375,$33333275,$33333275,$33333755,$33332755,$33332755,$33337755
    dc.l $55555575,$55555575,$55555775,$55555775,$55555755,$55557755,$55557755,$55557755
    dc.l $44444447,$44444477,$44444777,$44447774,$44477744,$44777444,$47774444,$77744444
    dc.l $33333277,$33332774,$33327744,$33277444,$32774444,$27744444,$77444444,$74444444
    dc.l $44444447,$44444477,$44444777,$44447775,$44477755,$44777555,$47775555,$77755555
    dc.l $22744444,$32274444,$33227444,$33322744,$33332274,$33333227,$33333322,$33333332
    dc.l $22233333,$32223333,$33222333,$33322233,$33332223,$33333222,$33333322,$33333332
    dc.l $22755555,$32275555,$33227555,$33322755,$33332275,$33333227,$33333322,$33333332
    dc.l $44444777,$44447775,$44477755,$44777555,$47775555,$77755555,$77555555,$75555555
    dc.l $33333277,$33332775,$33327755,$33277555,$32775555,$27755555,$77555555,$75555555
    dc.l $55555557,$55555577,$55555777,$55557775,$55577755,$55777555,$57775555,$77755555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444447,$44444477
    dc.l $33333327,$33333332,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555557,$55555577
    dc.l $27444444,$74444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $22333333,$23333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $27555555,$75555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $00000077,$00000774,$00007774,$00077744,$00077444,$00774444,$07774444,$07744444
    dc.l $00000022,$00000223,$00002223,$00022233,$00022333,$00223333,$02223333,$02233333
    dc.l $00000077,$00000775,$00007775,$00077755,$00077555,$00775555,$07775555,$07755555
    dc.l $00000000,$00000000,$00000000,$00000000,$00000007,$00000007,$00000077,$00000077
    dc.l $00000000,$00000000,$00000000,$00000000,$00000002,$00000002,$00000022,$00000022
    dc.l $07774444,$07744444,$77444444,$77444444,$74444444,$74444444,$44444444,$44444444
    dc.l $02223333,$02233333,$22333333,$22333333,$23333333,$23333333,$33333333,$33333333
    dc.l $07775555,$07755555,$77555555,$77555555,$75555555,$75555555,$55555555,$55555555
    dc.l $00777744,$77777444,$77444444,$44444444,$44444444,$44444444,$74444444,$74444444
    dc.l $00222233,$22222333,$22333333,$33333333,$33333333,$33333333,$23333333,$23333333
    dc.l $00777755,$77777555,$77555555,$55555555,$55555555,$55555555,$75555555,$75555555
    dc.l $00000000,$00000007,$00077777,$77777777,$44444447,$44444447,$44444447,$44444447
    dc.l $00000000,$00000007,$00022227,$22222227,$33333337,$33333337,$33333332,$33333332
    dc.l $00000000,$00000007,$00077777,$77777777,$55555557,$55555557,$55555557,$55555557
    dc.l $00000000,$00000002,$00077772,$77777772,$44444442,$44444442,$44444447,$44444447
    dc.l $00000000,$00000002,$00022222,$22222222,$33333332,$33333332,$33333332,$33333332
    dc.l $00000000,$00000002,$00077772,$77777772,$55555552,$55555552,$55555557,$55555557
    dc.l $00000000,$00000000,$00007777,$77777777,$44444444,$44444444,$44444444,$44444444
    dc.l $00000000,$00000000,$00002222,$22222222,$33333333,$33333333,$33333333,$33333333
    dc.l $00000000,$00000000,$00007777,$77777777,$55555555,$55555555,$55555555,$55555555
    dc.l $00077774,$77777744,$77744444,$74444444,$74444444,$74444444,$77444444,$77444444
    dc.l $00022223,$22222233,$22233333,$23333333,$73333333,$73333333,$72333333,$72333333
    dc.l $00077775,$77777755,$77755555,$75555555,$75555555,$75555555,$77555555,$77555555
    dc.l $00077774,$77777744,$77744444,$74444444,$24444444,$24444444,$27444444,$27444444
    dc.l $00022223,$22222233,$22233333,$23333333,$23333333,$23333333,$22333333,$22333333
    dc.l $00077775,$77777755,$77755555,$75555555,$25555555,$25555555,$27555555,$27555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444447,$44444447,$44444477,$44444777
    dc.l $22233333,$22333333,$23333333,$23333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555557,$55555557,$55555577,$55555777
    dc.l $00000000,$00000000,$00000007,$00000007,$00000077,$00000077,$00000774,$00000774
    dc.l $00000000,$00000000,$00000002,$00000002,$00000022,$00000022,$00000223,$00000223
    dc.l $00000000,$00000000,$00000007,$00000007,$00000077,$00000077,$00000775,$00000775
    dc.l $00000774,$00000774,$00000774,$00007744,$00007744,$00007744,$00077444,$00077444
    dc.l $00000223,$00000223,$00000223,$00002233,$00002233,$00002233,$00022333,$00022333
    dc.l $00000775,$00000775,$00000775,$00007755,$00007755,$00007755,$00077555,$00077555
    dc.l $00000774,$00007744,$00077744,$00777444,$07777744,$77747774,$74444777,$44444477
    dc.l $00000223,$00002233,$00022233,$00772333,$07777233,$77747723,$74444772,$44444477
    dc.l $00000775,$00007755,$00077755,$00777555,$07777755,$77747775,$74444777,$44444477
    dc.l $00000774,$00007744,$00077744,$00227444,$02222744,$22232274,$23333227,$33333322
    dc.l $00000223,$00002233,$00022233,$00222333,$02222233,$22232223,$23333222,$33333322
    dc.l $00000775,$00007755,$00077755,$00227555,$02222755,$22232275,$23333227,$33333322
    dc.l $00000774,$00007744,$00077744,$00777444,$07777744,$77757774,$75555777,$55555577
    dc.l $00000223,$00002233,$00022233,$00772333,$07777233,$77757723,$75555772,$55555577
    dc.l $00000775,$00007755,$00077755,$00777555,$07777755,$77757775,$75555777,$55555577
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000007,$00000077,$00007777
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000002,$00000022,$00002222
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000007,$00000777
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000002,$00000222
    dc.l $00000077,$00000774,$00007774,$00077744,$00777774,$77774777,$77444477,$74444447
    dc.l $00000022,$00000223,$00002223,$00077233,$00777723,$77774772,$77444477,$74444447
    dc.l $00000077,$00000775,$00007775,$00077755,$00777775,$77774777,$77444477,$74444447
    dc.l $00000077,$00000774,$00007774,$00022744,$00222274,$22223227,$22333322,$23333332
    dc.l $00000022,$00000223,$00002223,$00022233,$00222223,$22223222,$22333322,$23333332
    dc.l $00000077,$00000775,$00007775,$00022755,$00222275,$22223227,$22333322,$23333332
    dc.l $00000077,$00000774,$00007774,$00077744,$00777774,$77775777,$77555577,$75555557
    dc.l $00000022,$00000223,$00002223,$00077233,$00777723,$77775772,$77555577,$75555557
    dc.l $00000077,$00000775,$00007775,$00077755,$00777775,$77775777,$77555577,$75555557
    dc.l $00007744,$00007744,$00007744,$00077444,$00077444,$00077444,$00774444,$00774444
    dc.l $00002233,$00002233,$00002233,$00022333,$00022333,$00022333,$00223333,$00223333
    dc.l $00007755,$00007755,$00007755,$00077555,$00077555,$00077555,$00775555,$00775555
    dc.l $00077777,$00777777,$00774444,$00774444,$00774444,$00774444,$00744444,$07744444
    dc.l $00072222,$00777777,$00774444,$00774444,$00774444,$00774444,$00744444,$07744444
    dc.l $00027777,$00222222,$00223333,$00223333,$00223333,$00223333,$00233333,$02233333
    dc.l $00022222,$00222222,$00223333,$00223333,$00223333,$00223333,$00233333,$02233333
    dc.l $00077777,$00777777,$00775555,$00775555,$00775555,$00775555,$00755555,$07755555
    dc.l $00072222,$00777777,$00775555,$00775555,$00775555,$00775555,$00755555,$07755555
    dc.l $44444444,$44444444,$44444444,$44444444,$44447777,$77777777,$77774444,$74444444
    dc.l $23333333,$22223333,$77772222,$44447772,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44447777,$77777777,$77775555,$75555555
    dc.l $33333333,$33333333,$33333333,$33333333,$33332227,$22227777,$77774444,$74444444
    dc.l $23333333,$22223333,$22222222,$33332222,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33332227,$22227777,$77775555,$75555555
    dc.l $44444447,$44447777,$77777777,$77775555,$55555555,$55555555,$55555555,$55555555
    dc.l $23333333,$22223333,$77772222,$55557772,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55557777,$77777777,$77775555,$75555555
    dc.l $44444444,$44444444,$44444444,$44447777,$47777777,$77774444,$44444444,$44444444
    dc.l $33333333,$33333333,$33333333,$22223333,$77722223,$44447772,$44444444,$44444444
    dc.l $44444444,$44444444,$44447777,$77777775,$77775555,$55555555,$55555555,$55555555
    dc.l $33333333,$33333333,$33332227,$22277774,$77774444,$44444444,$44444444,$44444444
    dc.l $33333333,$33333333,$22223333,$32222222,$33332222,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33332227,$22277775,$77775555,$55555555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44447777,$47777777,$77775555,$55555555,$55555555
    dc.l $33333333,$33333333,$33333333,$22223333,$77722223,$55557772,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55557777,$57777777,$77775555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444777,$44777777,$77774444
    dc.l $22774444,$33222277,$33333222,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $44447777,$77777755,$77755555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $33332277,$22777744,$77744444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $22223333,$33222222,$33333222,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33332277,$22777755,$77755555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444777,$44777777,$77775555
    dc.l $22775555,$33222277,$33333222,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555777,$55777777,$77775555
    dc.l $07744477,$07744444,$77444444,$77444444,$77444444,$74444444,$44444444,$44444444
    dc.l $02233322,$02233333,$22333333,$22333333,$22333333,$23333333,$33333333,$33333333
    dc.l $07755577,$07755555,$77555555,$77555555,$77555555,$75555555,$55555555,$55555555
    dc.l $00000000,$00000000,$00000000,$00000000,$00000007,$00000007,$00000077,$00000777
    dc.l $00000000,$00000000,$00000000,$00000000,$00000002,$00000002,$00000022,$00000222
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000007,$00000077
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000002,$00000022
    dc.l $00774447,$00774444,$07744444,$07744444,$77744444,$77444444,$74444444,$74444444
    dc.l $00223332,$00223333,$02233333,$02233333,$22233333,$22333333,$23333333,$23333333
    dc.l $00775557,$00775555,$07755555,$07755555,$77755555,$77555555,$75555555,$75555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444477,$44477777,$77777444
    dc.l $33322777,$27777444,$77444444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444477,$44477777,$77777555
    dc.l $22277444,$33322227,$33333322,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $22222333,$33322222,$33333322,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $22277555,$33322227,$33333322,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $44477777,$77777555,$77555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $33322777,$27777555,$77555555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555577,$55577777,$77777555
    dc.l $44444444,$44444444,$44444444,$44444777,$44777777,$77777444,$74444444,$44444444
    dc.l $33333333,$23333333,$77722333,$44777722,$44444777,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444777,$44777777,$77777555,$75555555,$55555555
    dc.l $33333333,$33333333,$33333333,$22233333,$77222233,$44477222,$44444447,$44444444
    dc.l $33333333,$23333333,$22222333,$33222222,$33333222,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$22233333,$77222233,$55577222,$55555557,$55555555
    dc.l $44444444,$44444447,$44477777,$77777755,$77755555,$55555555,$55555555,$55555555
    dc.l $33333333,$23333333,$77722333,$55777722,$55555777,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555777,$55777777,$77777555,$75555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44444447,$44477777,$77777774,$77744444,$44444444
    dc.l $33333333,$33333333,$33333333,$23333333,$77222333,$47777722,$44444777,$44444444
    dc.l $44444444,$44444777,$47777777,$77777555,$75555555,$55555555,$55555555,$55555555
    dc.l $33333333,$22233333,$77222223,$44477722,$44444447,$44444444,$44444444,$44444444
    dc.l $33333333,$22233333,$22222223,$33322222,$33333332,$33333333,$33333333,$33333333
    dc.l $33333333,$22233333,$77222223,$55577722,$55555557,$55555555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44444447,$44477777,$77777775,$77755555,$55555555
    dc.l $33333333,$33333333,$33333333,$23333333,$77222333,$57777722,$55555777,$55555555
    dc.l $55555555,$55555555,$55555555,$55555557,$55577777,$77777775,$77755555,$55555555
    dc.l $00777777,$07777777,$07744447,$07744444,$07744444,$07744444,$07444444,$77444444
    dc.l $00277777,$02222277,$02233332,$02233333,$02233333,$02233333,$02333333,$22333333
    dc.l $00777777,$07777777,$07755557,$07755555,$07755555,$07755555,$07555555,$77555555
    dc.l $00722222,$07777722,$07744447,$07744444,$07744444,$07744444,$07444444,$77444444
    dc.l $00222222,$02222222,$02233332,$02233333,$02233333,$02233333,$02333333,$22333333
    dc.l $00722222,$07777722,$07755557,$07755555,$07755555,$07755555,$07555555,$77555555
    dc.l $07744444,$07744444,$07744444,$07744444,$07744444,$07744444,$07744444,$07744444
    dc.l $02233333,$02233333,$02233333,$02233333,$02233333,$02233333,$02233333,$02233333
    dc.l $07755555,$07755555,$07755555,$07755555,$07755555,$07755555,$07755555,$07755555
    dc.l $00074444,$00074444,$00074444,$00774444,$00774444,$00774444,$00774444,$07777777
    dc.l $00074444,$00074444,$00074444,$00774444,$00774444,$00774444,$00774444,$02222277
    dc.l $00023333,$00023333,$00023333,$00223333,$00223333,$00223333,$00223333,$07777722
    dc.l $00023333,$00023333,$00023333,$00223333,$00223333,$00223333,$00223333,$02222222
    dc.l $00075555,$00075555,$00075555,$00775555,$00775555,$00775555,$00775555,$07777777
    dc.l $00075555,$00075555,$00075555,$00775555,$00775555,$00775555,$00775555,$02222277
    dc.l $00007444,$00007444,$00007444,$00077444,$00077444,$00077444,$00077444,$00777777
    dc.l $00002333,$00002333,$00002333,$00022333,$00022333,$00022333,$00072333,$00777777
    dc.l $00007555,$00007555,$00007555,$00077555,$00077555,$00077555,$00077555,$00777777
    dc.l $00007444,$00007444,$00007444,$00077444,$00077444,$00077444,$00027444,$00222222
    dc.l $00002333,$00002333,$00002333,$00022333,$00022333,$00022333,$00022333,$00222222
    dc.l $00007555,$00007555,$00007555,$00077555,$00077555,$00077555,$00027555,$00222222
    dc.l $44444477,$44444477,$44444477,$44444477,$44444477,$44444477,$44444477,$44444477
    dc.l $22333333,$22333333,$22333333,$22333333,$22333333,$22333333,$22333333,$22333333
    dc.l $55555577,$55555577,$55555577,$55555577,$55555577,$55555577,$55555577,$55555577
    dc.l $00074444,$00074444,$00074444,$00074444,$00774444,$00774444,$00774444,$00774444
    dc.l $00023333,$00023333,$00023333,$00023333,$00223333,$00223333,$00223333,$00223333
    dc.l $00075555,$00075555,$00075555,$00075555,$00775555,$00775555,$00775555,$00775555
    dc.l $00007444,$00007444,$00007444,$00007444,$00077444,$00077444,$00077444,$00077444
    dc.l $00002333,$00002333,$00002333,$00002333,$00022333,$00022333,$00022333,$00022333
    dc.l $00007555,$00007555,$00007555,$00007555,$00077555,$00077555,$00077555,$00077555
    dc.l $00777777,$00774444,$00774444,$00774444,$00774444,$00744444,$07744444,$07744444
    dc.l $00222222,$00223333,$00223333,$00223333,$00223333,$00233333,$02233333,$02233333
    dc.l $00777777,$00775555,$00775555,$00775555,$00775555,$00755555,$07755555,$07755555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44447777,$77777777,$77774444
    dc.l $22774444,$22222777,$33332222,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $44447777,$77777777,$77775555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $33332277,$22277777,$77774444,$44444444,$44444444,$44444444,$44444444,$44444444
    dc.l $22223333,$22222222,$33332222,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $33332277,$22277777,$77775555,$55555555,$55555555,$55555555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44447777,$77777777,$77775555
    dc.l $22775555,$22222777,$33332222,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55557777,$77777777,$77775555
    dc.l $44444444,$44444444,$44444444,$44447777,$77777774,$77774444,$44444444,$44444444
    dc.l $33333333,$33333333,$33333333,$22223333,$47722222,$44447772,$44444444,$44444444
    dc.l $44444444,$44444444,$44447777,$47777777,$77775555,$55555555,$55555555,$55555555
    dc.l $33333333,$33333333,$33332227,$32277777,$77774444,$44444444,$44444444,$44444444
    dc.l $33333333,$33333333,$22223333,$22222223,$33332222,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33332227,$32277777,$77775555,$55555555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44447777,$77777775,$77775555,$55555555,$55555555
    dc.l $33333333,$33333333,$33333333,$22223333,$57722222,$55557772,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55557777,$77777775,$77775555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444777,$44777777,$77774444,$44444444
    dc.l $33333333,$22223333,$44772222,$44444772,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444777,$44777777,$77775555,$55555555
    dc.l $33333333,$33333333,$33333333,$33333333,$33333227,$33227777,$77774444,$44444444
    dc.l $33333333,$22223333,$33222222,$33333222,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$33333227,$33227777,$77775555,$55555555
    dc.l $44444444,$44447777,$77777755,$77755555,$55555555,$55555555,$55555555,$55555555
    dc.l $33333333,$22223333,$55772222,$55555772,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555777,$55777777,$77775555,$55555555
    dc.l $07777777,$07744477,$07744444,$77444444,$77444444,$77444444,$74444444,$44444444
    dc.l $07772222,$07744477,$07744444,$77444444,$77444444,$77444444,$74444444,$44444444
    dc.l $02227777,$02233322,$02233333,$22333333,$22333333,$22333333,$23333333,$33333333
    dc.l $02222222,$02233322,$02233333,$22333333,$22333333,$22333333,$23333333,$33333333
    dc.l $07777777,$07755577,$07755555,$77555555,$77555555,$77555555,$75555555,$55555555
    dc.l $07772222,$07755577,$07755555,$77555555,$77555555,$77555555,$75555555,$55555555
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000007,$00000007,$00000077
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000002,$00000002,$00000022
    dc.l $00777777,$00774447,$00774444,$07744444,$07744444,$77744444,$77444444,$74444444
    dc.l $00222277,$00223332,$00223333,$02233333,$02233333,$22233333,$22333333,$23333333
    dc.l $00777777,$00775557,$00775555,$07755555,$07755555,$77755555,$77555555,$75555555
    dc.l $00777722,$00774447,$00774444,$07744444,$07744444,$77744444,$77444444,$74444444
    dc.l $00222222,$00223332,$00223333,$02233333,$02233333,$22233333,$22333333,$23333333
    dc.l $00777722,$00775557,$00775555,$07755555,$07755555,$77755555,$77555555,$75555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444477,$44477777,$77777444,$74444444
    dc.l $33333333,$33333333,$33333333,$33333333,$22333333,$77722333,$44477772,$44444447
    dc.l $44444447,$44477777,$77777555,$77555555,$55555555,$55555555,$55555555,$55555555
    dc.l $23333333,$72222333,$44477222,$44444477,$44444444,$44444444,$44444444,$44444444
    dc.l $23333333,$22222333,$33322222,$33333322,$33333333,$33333333,$33333333,$33333333
    dc.l $23333333,$72222333,$55577222,$55555577,$55555555,$55555555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444477,$44477777,$77777555,$75555555
    dc.l $33333333,$33333333,$33333333,$33333333,$22333333,$77722333,$55577772,$55555557
    dc.l $55555555,$55555555,$55555555,$55555555,$55555577,$55577777,$77777555,$75555555
    dc.l $44444444,$44444444,$44444447,$44477777,$77777744,$77744444,$44444444,$44444444
    dc.l $33333333,$33333333,$22233333,$77722233,$44477772,$44444447,$44444444,$44444444
    dc.l $44444444,$44444444,$44444447,$44477777,$77777755,$77755555,$55555555,$55555555
    dc.l $33333333,$33333333,$23333333,$72222333,$44777222,$44444777,$44444444,$44444444
    dc.l $33333333,$33333333,$22233333,$22222233,$33322222,$33333332,$33333333,$33333333
    dc.l $33333333,$33333333,$23333333,$72222333,$55777222,$55555777,$55555555,$55555555
    dc.l $44444444,$44444444,$44444777,$44777777,$77777555,$75555555,$55555555,$55555555
    dc.l $33333333,$33333333,$22233333,$77722233,$55577772,$55555557,$55555555,$55555555
    dc.l $55555555,$55555555,$55555557,$55577777,$77777755,$77755555,$55555555,$55555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444447,$44477777,$77777774,$77744444
    dc.l $22233333,$77772223,$44477777,$44444447,$44444444,$44444444,$44444444,$44444444
    dc.l $44444444,$44444444,$44444444,$44444444,$44444447,$44477777,$77777775,$77755555
    dc.l $33333333,$33333333,$33333333,$33333333,$23333333,$22222333,$47772222,$44444777
    dc.l $22233333,$22222223,$33322222,$33333332,$33333333,$33333333,$33333333,$33333333
    dc.l $33333333,$33333333,$33333333,$33333333,$23333333,$22222333,$57772222,$55555777
    dc.l $44444777,$47777777,$77777555,$75555555,$55555555,$55555555,$55555555,$55555555
    dc.l $22233333,$77772223,$55577777,$55555557,$55555555,$55555555,$55555555,$55555555
    dc.l $55555555,$55555555,$55555555,$55555555,$55555557,$55577777,$77777775,$77755555
    dc.l $07777777,$07744447,$07744444,$07744444,$07744444,$07444444,$77444444,$77444444
    dc.l $02222222,$02233332,$02233333,$02233333,$02233333,$02333333,$22333333,$22333333
    dc.l $07777777,$07755557,$07755555,$07755555,$07755555,$07555555,$77555555,$77555555
    dc.l $00000774,$00000774,$00007744,$00007744,$00007744,$00077444,$00077444,$00077777
    dc.l $00000774,$00000774,$00007744,$00007744,$00007744,$00077444,$00077444,$00022277
    dc.l $00000223,$00000223,$00002233,$00002233,$00002233,$00022333,$00022333,$00077722
    dc.l $00000223,$00000223,$00002233,$00002233,$00002233,$00022333,$00022333,$00022222
    dc.l $00000775,$00000775,$00007755,$00007755,$00007755,$00077555,$00077555,$00077777
    dc.l $00000775,$00000775,$00007755,$00007755,$00007755,$00077555,$00077555,$00022277
    dc.l $00000777,$00000774,$00007744,$00077744,$00777444,$07777744,$77747774,$74444777
    dc.l $00000222,$00000223,$00002233,$00022233,$00722333,$07772233,$77747223,$74444722
    dc.l $00000777,$00000775,$00007755,$00077755,$00777555,$07777755,$77747775,$74444777
    dc.l $00000777,$00000774,$00007744,$00077744,$00277444,$02227744,$22232774,$23333277
    dc.l $00000222,$00000223,$00002233,$00022233,$00222333,$02222233,$22232223,$23333222
    dc.l $00000777,$00000775,$00007755,$00077755,$00277555,$02227755,$22232775,$23333277
    dc.l $00000777,$00000774,$00007744,$00077744,$00777444,$07777744,$77757774,$75555777
    dc.l $00000222,$00000223,$00002233,$00022233,$00722333,$07772233,$77757223,$75555722
    dc.l $00000777,$00000775,$00007755,$00077755,$00777555,$07777755,$77757775,$75555777
    dc.l $00000077,$00000077,$00000774,$00007774,$00077744,$00777774,$77774777,$77444477
    dc.l $00000077,$00000077,$00000774,$00007774,$00022744,$00222274,$22223227,$22333322
    dc.l $00000077,$00000077,$00000774,$00007774,$00077744,$00777774,$77775777,$77555577
    dc.l $00000022,$00000022,$00000223,$00002223,$00077233,$00777723,$77774772,$77444477
    dc.l $00000022,$00000022,$00000223,$00002223,$00022233,$00222223,$22223222,$22333322
    dc.l $00000022,$00000022,$00000223,$00002223,$00077233,$00777723,$77775772,$77555577
    dc.l $00000077,$00000077,$00000775,$00007775,$00077755,$00777775,$77774777,$77444477
    dc.l $00000077,$00000077,$00000775,$00007775,$00022755,$00222275,$22223227,$22333322
    dc.l $00000077,$00000077,$00000775,$00007775,$00077755,$00777775,$77775777,$77555577
    dc.l $00007744,$00007744,$00077444,$00077444,$00077444,$00774444,$00774444,$00777777
    dc.l $00002233,$00002233,$00022333,$00022333,$00022333,$00223333,$00223333,$00772222
    dc.l $00007755,$00007755,$00077555,$00077555,$00077555,$00775555,$00775555,$00777777
    dc.l $00007744,$00007744,$00077444,$00077444,$00077444,$00774444,$00774444,$00227777
    dc.l $00002233,$00002233,$00022333,$00022333,$00022333,$00223333,$00223333,$00222222
    dc.l $00007755,$00007755,$00077555,$00077555,$00077555,$00775555,$00775555,$00227777
    dc.l $00000000,$00000000,$00000000,$00000007,$00000007,$00000077,$00000077,$00000774
    dc.l $00000000,$00000000,$00000000,$00000002,$00000002,$00000022,$00000022,$00000223
    dc.l $00000000,$00000000,$00000000,$00000007,$00000007,$00000077,$00000077,$00000775
    dc.l $07744444,$77444444,$77444444,$74444444,$74444444,$44444444,$44444444,$44444444
    dc.l $02233333,$22333333,$22333333,$23333333,$23333333,$33333333,$33333333,$33333333
    dc.l $07755555,$77555555,$77555555,$75555555,$75555555,$55555555,$55555555,$55555555
    dc.l $00007777,$00777744,$77777444,$77444444,$44444444,$44444444,$44444444,$74444444
    dc.l $00002222,$00222233,$22222333,$22333333,$33333333,$33333333,$33333333,$23333333
    dc.l $00007777,$00777755,$77777555,$77555555,$55555555,$55555555,$55555555,$75555555
    dc.l $00000000,$00000000,$00000007,$00077777,$77777777,$44444447,$44444447,$44444447
    dc.l $00000000,$00000000,$00000002,$00077722,$77777772,$44444442,$44444442,$44444442
    dc.l $00000000,$00000000,$00000007,$00022277,$22222227,$33333337,$33333337,$33333337
    dc.l $00000000,$00000000,$00000002,$00022222,$22222222,$33333332,$33333332,$33333332
    dc.l $00000000,$00000000,$00000007,$00077777,$77777777,$55555557,$55555557,$55555557
    dc.l $00000000,$00000000,$00000002,$00077722,$77777772,$55555552,$55555552,$55555552
    dc.l $00000000,$00000000,$00000000,$00007777,$77777777,$44444444,$44444444,$44444444
    dc.l $00000000,$00000000,$00000000,$00002222,$22222222,$33333333,$33333333,$33333333
    dc.l $00000000,$00000000,$00000000,$00007777,$77777777,$55555555,$55555555,$55555555
    dc.l $00000777,$00077774,$77777744,$77744444,$74444444,$74444444,$74444444,$77444444
    dc.l $00000777,$00077774,$77777744,$77744444,$74444444,$74444444,$24444444,$27444444
    dc.l $00000222,$00022223,$22222233,$22233333,$23333333,$23333333,$73333333,$72333333
    dc.l $00000222,$00022223,$22222233,$22233333,$23333333,$23333333,$23333333,$22333333
    dc.l $00000777,$00077775,$77777755,$77755555,$75555555,$75555555,$75555555,$77555555
    dc.l $00000777,$00077775,$77777755,$77755555,$75555555,$75555555,$25555555,$27555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444447,$44444447,$44444477
    dc.l $22333333,$23333333,$23333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555557,$55555557,$55555577
    dc.l $00000000,$00000007,$00000007,$00000077,$00000077,$00000774,$00000774,$00007744
    dc.l $00000000,$00000002,$00000002,$00000022,$00000022,$00000223,$00000223,$00002233
    dc.l $00000000,$00000007,$00000007,$00000077,$00000077,$00000775,$00000775,$00007755
    dc.l $00000077,$00000777,$00007774,$00007744,$00077444,$00777444,$00774444,$07774444
    dc.l $00000022,$00000222,$00002223,$00002233,$00022333,$00222333,$00223333,$02223333
    dc.l $00000077,$00000777,$00007775,$00007755,$00077555,$00777555,$00775555,$07775555
    dc.l $44444447,$44444447,$44444447,$44444477,$44444477,$44444474,$44444774,$44444774
    dc.l $23333333,$23333333,$23333333,$72333333,$72333333,$42333333,$42233333,$47233333
    dc.l $47755555,$47755555,$47555555,$77555555,$77555555,$75555555,$75555555,$75555555
    dc.l $32744444,$37744444,$37444444,$27444444,$27444444,$74444444,$74444444,$74444444
    dc.l $23333333,$23333333,$23333333,$22333333,$22333333,$32333333,$32233333,$32233333
    dc.l $32755555,$37755555,$37555555,$27555555,$27555555,$75555555,$75555555,$75555555
    dc.l $44444447,$44444447,$44444447,$44444477,$44444477,$44444475,$44444775,$44444775
    dc.l $23333333,$23333333,$23333333,$72333333,$72333333,$52333333,$52233333,$57233333
    dc.l $55555557,$55555557,$55555557,$55555577,$55555577,$55555575,$55555775,$55555775
    dc.l $44444477,$44444474,$44444474,$44444774,$44444774,$44444744,$44447744,$44447744
    dc.l $27444444,$32444444,$32444444,$32744444,$32744444,$33244444,$33274444,$33274444
    dc.l $44444477,$44444475,$44444475,$44444775,$44444775,$44444755,$44447755,$44447755
    dc.l $33332744,$33332744,$33333744,$33333274,$33333274,$33333374,$33333374,$33333327
    dc.l $22333333,$32333333,$32333333,$32233333,$32233333,$33233333,$33223333,$33223333
    dc.l $33332755,$33332755,$33333755,$33333275,$33333275,$33333375,$33333375,$33333327
    dc.l $44775555,$44775555,$44755555,$47755555,$47755555,$47555555,$47555555,$77555555
    dc.l $27555555,$32555555,$32555555,$32755555,$32755555,$33255555,$33275555,$33275555
    dc.l $55555577,$55555575,$55555575,$55555775,$55555775,$55555755,$55557755,$55557755
    dc.l $00000774,$00007774,$00077744,$00077444,$00774444,$07774444,$07744444,$77744444
    dc.l $00000223,$00002223,$00022233,$00022333,$00223333,$02223333,$02233333,$22233333
    dc.l $00000775,$00007775,$00077755,$00077555,$00775555,$07775555,$07755555,$77755555
    dc.l $00000777,$00007774,$00077744,$00777744,$07777774,$77744777,$77444477,$74444447
    dc.l $00000777,$00007774,$00027744,$00222744,$02222274,$22233227,$22333322,$23333332
    dc.l $00000777,$00007774,$00077744,$00777744,$07777774,$77755777,$77555577,$75555557
    dc.l $00000222,$00002223,$00072233,$00777233,$07777723,$77744772,$77444477,$74444447
    dc.l $00000222,$00002223,$00022233,$00222233,$02222223,$22233222,$22333322,$23333332
    dc.l $00000222,$00002223,$00072233,$00777233,$07777723,$77755772,$77555577,$75555557
    dc.l $00000777,$00007775,$00077755,$00777755,$07777775,$77744777,$77444477,$74444447
    dc.l $00000777,$00007775,$00027755,$00222755,$02222275,$22233227,$22333322,$23333332
    dc.l $00000777,$00007775,$00077755,$00777755,$07777775,$77755777,$77555577,$75555557
    dc.l $44444774,$44444744,$44447744,$44447744,$44447744,$44477444,$44477444,$44477444
    dc.l $33327444,$33327444,$33322444,$33332744,$33332744,$33332244,$33333244,$33333274
    dc.l $44477555,$44477555,$44477555,$44775555,$44775555,$44775555,$44755555,$47755555
    dc.l $32744444,$33744444,$33774444,$33274444,$33274444,$33377444,$33327444,$33327444
    dc.l $32233333,$33233333,$33223333,$33223333,$33223333,$33322333,$33322333,$33322333
    dc.l $32755555,$33755555,$33775555,$33275555,$33275555,$33377555,$33327555,$33327555
    dc.l $44444775,$44444755,$44447755,$44447755,$44447755,$44477555,$44477555,$44477555
    dc.l $33327555,$33327555,$33322555,$33332755,$33332755,$33332255,$33333255,$33333275
    dc.l $55555775,$55555755,$55557755,$55557755,$55557755,$55577555,$55577555,$55577555
    dc.l $44447744,$44447444,$44477444,$44477444,$44477444,$44774444,$44774444,$44774444
    dc.l $33274444,$33324444,$33327444,$33327444,$33327444,$33332744,$33332744,$33332744
    dc.l $44447755,$44447555,$44477555,$44477555,$44477555,$44775555,$44775555,$44775555
    dc.l $33274444,$33274444,$33274444,$33327444,$33327444,$33327444,$33337444,$33332744
    dc.l $33223333,$33223333,$33223333,$33322333,$33322333,$33322333,$33332333,$33332233
    dc.l $33275555,$33275555,$33275555,$33327555,$33327555,$33327555,$33337555,$33332755
    dc.l $44447755,$44447755,$44447755,$44477555,$44477555,$44477555,$44475555,$44775555
    dc.l $33275555,$33325555,$33327555,$33327555,$33327555,$33332755,$33332755,$33332755
    dc.l $55557755,$55557555,$55577555,$55577555,$55577555,$55775555,$55775555,$55775555
    dc.l $00007774,$00077744,$00777444,$07777444,$77777744,$77447774,$74444777,$44444477
    dc.l $00002223,$00022233,$00222333,$07722333,$77772233,$77447223,$74444722,$44444472
    dc.l $00007775,$00077755,$00777555,$07777555,$77777755,$77447775,$74444777,$44444477
    dc.l $00007774,$00077744,$00777444,$02277444,$22227744,$22332774,$23333277,$33333327
    dc.l $00002223,$00022233,$00222333,$02222333,$22222233,$22332223,$23333222,$33333322
    dc.l $00007775,$00077755,$00777555,$02277555,$22227755,$22332775,$23333277,$33333327
    dc.l $00007774,$00077744,$00777444,$07777444,$77777744,$77557774,$75555777,$55555577
    dc.l $00002223,$00022233,$00222333,$07722333,$77772233,$77557223,$75555722,$55555572
    dc.l $00007775,$00077755,$00777555,$07777555,$77777755,$77557775,$75555777,$55555577
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000077
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000000,$00000022
    dc.l $00000000,$00000077,$00000777,$00077774,$00777444,$07774444,$77744444,$74444444
    dc.l $00000000,$00000022,$00000222,$00022223,$00222333,$02223333,$22233333,$23333333
    dc.l $00000000,$00000077,$00000777,$00077775,$00777555,$07775555,$77755555,$75555555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444447,$44444477,$44447777
    dc.l $22223333,$22333333,$23333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555557,$55555577,$55557777
    dc.l $44444774,$44444774,$44444774,$44447744,$44447744,$44447744,$44447744,$44477444
    dc.l $32744444,$32744444,$32244444,$33274444,$33274444,$33274444,$33224444,$33327444
    dc.l $44444775,$44444775,$44444775,$44447755,$44447755,$44447755,$44447755,$44477555
    dc.l $33327444,$33337744,$33332744,$33332744,$33332744,$33333774,$33333274,$33333274
    dc.l $32233333,$32233333,$32233333,$33223333,$33223333,$33223333,$33223333,$33322333
    dc.l $33327555,$33337755,$33332755,$33332755,$33332755,$33333775,$33333275,$33333275
    dc.l $44477555,$44775555,$44775555,$44775555,$44775555,$47755555,$47755555,$47755555
    dc.l $32755555,$32755555,$32255555,$33275555,$33275555,$33275555,$33225555,$33327555
    dc.l $55555775,$55555775,$55555775,$55557755,$55557755,$55557755,$55557755,$55577555
    dc.l $44444477,$44444477,$44444477,$44444774,$44444774,$44444774,$44444774,$44447744
    dc.l $33332244,$33333274,$33333274,$33333274,$33333224,$33333327,$33333327,$33333327
    dc.l $44775555,$47755555,$47755555,$47755555,$47755555,$77555555,$77555555,$77555555
    dc.l $27444444,$27444444,$27444444,$37744444,$32744444,$32744444,$32744444,$33774444
    dc.l $22333333,$22333333,$22333333,$32233333,$32233333,$32233333,$32233333,$33223333
    dc.l $27555555,$27555555,$27555555,$37755555,$32755555,$32755555,$32755555,$33775555
    dc.l $44444477,$44444477,$44444477,$44444775,$44444775,$44444775,$44444775,$44447755
    dc.l $33332255,$33333275,$33333275,$33333275,$33333225,$33333327,$33333327,$33333327
    dc.l $55555577,$55555577,$55555577,$55555775,$55555775,$55555775,$55555775,$55557755
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$44444447,$44444777
    dc.l $22233333,$23333333,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$55555557,$55555777
    dc.l $00000007,$00000777,$00007777,$00777744,$07774444,$77744444,$77444444,$44444444
    dc.l $00000002,$00000222,$00002222,$00222233,$02223333,$22233333,$22333333,$33333333
    dc.l $00000007,$00000777,$00007777,$00777755,$07775555,$77755555,$77555555,$55555555
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000077,$00007777,$00777744
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000022,$00002222,$00222233
    dc.l $00000000,$00000000,$00000000,$00000000,$00000000,$00000077,$00007777,$00777755
    dc.l $00000000,$00000000,$00000077,$00077777,$77777744,$77744444,$44444444,$44444444
    dc.l $00000000,$00000000,$00000022,$00022222,$22222233,$22233333,$33333333,$33333333
    dc.l $00000000,$00000000,$00000077,$00077777,$77777755,$77755555,$55555555,$55555555
    dc.l $00000007,$07777777,$77777744,$77444444,$77444444,$77444444,$77444444,$77744444
    dc.l $00000007,$07777777,$77777744,$27444444,$27444444,$27444444,$22444444,$22744444
    dc.l $00000002,$02222222,$22222233,$72333333,$72333333,$72333333,$77333333,$77233333
    dc.l $00000002,$02222222,$22222233,$22333333,$22333333,$22333333,$22333333,$22233333
    dc.l $00000007,$07777777,$77777755,$77555555,$77555555,$77555555,$77555555,$77755555
    dc.l $00000007,$07777777,$77777755,$27555555,$27555555,$27555555,$22555555,$22755555
    dc.l $44444444,$44444444,$44444444,$44444444,$44444444,$44444444,$77777777,$77777777
    dc.l $22222222,$22222222,$33333333,$33333333,$33333333,$33333333,$33333333,$33333333
    dc.l $55555555,$55555555,$55555555,$55555555,$55555555,$55555555,$77777777,$77777777
    dc.l $00000077,$77777777,$77777444,$74444444,$74444444,$74444444,$74444444,$77444444
    dc.l $00000022,$22222222,$22222333,$23333333,$23333333,$23333333,$23333333,$22333333
    dc.l $00000077,$77777777,$77777555,$75555555,$75555555,$75555555,$75555555,$77555555
    dc.l $00000000,$00000000,$00000777,$00777777,$77777447,$77444447,$44444447,$44444447
    dc.l $00000000,$00000000,$00000772,$00777772,$77777447,$77444447,$44444447,$44444447
    dc.l $00000000,$00000000,$00000227,$00222227,$22222332,$22333332,$33333332,$33333332
    dc.l $00000000,$00000000,$00000222,$00222222,$22222332,$22333332,$33333332,$33333332
    dc.l $00000000,$00000000,$00000777,$00777777,$77777557,$77555557,$55555557,$55555557
    dc.l $00000000,$00000000,$00000772,$00777772,$77777557,$77555557,$55555557,$55555557
    dc.l $00000000,$00000000,$00000000,$00000000,$00000007,$00000777,$00077774,$07777444
    dc.l $00000000,$00000000,$00000000,$00000000,$00000002,$00000222,$00022223,$02222333
    dc.l $00000000,$00000000,$00000000,$00000000,$00000007,$00000777,$00077775,$07777555
BookPlaneBXLLUT:
    dc.w $0230,$0230,$0230,$0231,$0231,$0231,$0230,$0230,$0230
    dc.w $0232,$0232,$0232,$0233,$0233,$0233,$0234,$0234,$0234
    dc.w $0235,$0236,$0237,$0238,$0239,$023A,$0235,$0236,$0237
    dc.w $023B,$023B,$023B,$023C,$023C,$023C,$023D,$023D,$023D
    dc.w $023B,$023B,$023B,$023C,$023C,$023C,$023D,$023D,$023D
    dc.w $0A3E,$0A3E,$0A3E,$0A3F,$0A3F,$0A3F,$0A40,$0A40,$0A40
    dc.w $0A41,$0A42,$0A43,$0A44,$0A45,$0A46,$0A41,$0A42,$0A43
    dc.w $0A47,$0A47,$0A47,$0A48,$0A48,$0A48,$0A49,$0A49,$0A49
    dc.w $024A,$024A,$024A,$024B,$024B,$024B,$024C,$024C,$024C
    dc.w $024D,$024D,$024D,$024E,$024E,$024E,$024F,$024F,$024F
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0A53,$0A54,$1255,$0256,$0257,$0258,$0A59,$0A5A,$0A5B
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $025C,$1A5D,$025E,$0A5F,$0A60,$0A61,$1A62,$1A63,$0264
    dc.w $1A65,$1A65,$1A65,$0266,$0266,$0266,$1A67,$1A67,$1A67
    dc.w $0A68,$0A68,$0A68,$0A69,$0A69,$0A69,$0A6A,$0A6A,$0A6A
    dc.w $0A6B,$0A6B,$0A6B,$0A6C,$0A6C,$0A6C,$0A6D,$0A6D,$0A6D
    dc.w $0A6E,$0A6E,$0A6E,$0A6F,$0A6F,$0A6F,$0A6E,$0A6E,$0A6E
    dc.w $0270,$0271,$0272,$0273,$0274,$0275,$0276,$0277,$0278
    dc.w $0A79,$0A79,$0A79,$027A,$027A,$027A,$0A7B,$0A7B,$0A7B
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $127C,$0A7D,$127E,$027F,$1A80,$0281,$0A82,$0A83,$1284
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $1A85,$1A86,$0287,$1288,$0A89,$128A,$1A8B,$1A8C,$1A8D
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0A8E,$0A8F,$0A90,$0A91,$0A92,$0A93,$0A94,$0A95,$0A96
    dc.w $0A97,$0A97,$0A97,$0A98,$0A98,$0A98,$0A97,$0A97,$0A97
    dc.w $0299,$0299,$0299,$029A,$029A,$029A,$029B,$029B,$029B
    dc.w $129C,$129C,$129C,$029D,$029D,$029D,$129E,$129E,$129E
    dc.w $0A9F,$12A0,$0AA1,$02A2,$02A3,$02A4,$12A1,$12A5,$0AA6
    dc.w $0A65,$0A65,$0A65,$1266,$1266,$1266,$0A67,$0A67,$0A67
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $12A7,$0AA8,$12A9,$1AAA,$1AAB,$1AAC,$0AAD,$0AAE,$12AF
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $1AB0,$1AB1,$02B2,$12B3,$12B4,$12B5,$1AB6,$1AB7,$1AB8
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $02B9,$1ABA,$02BB,$12BC,$12BD,$12BE,$1ABF,$1AC0,$02C1
    dc.w $1AC2,$0AC3,$1AC4,$02C5,$02C6,$02C7,$1AC2,$0AC3,$1AC4
    dc.w $0AC8,$0AC8,$0AC8,$0AC9,$0AC9,$0AC9,$0ACA,$0ACA,$0ACA
    dc.w $02CB,$02CB,$02CB,$02CC,$02CC,$02CC,$02CB,$02CB,$02CB
    dc.w $02CD,$02CD,$02CD,$02CE,$02CE,$02CE,$02CF,$02CF,$02CF
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $1265,$1265,$1265,$0A66,$0A66,$0A66,$1267,$1267,$1267
    dc.w $0A9F,$12A0,$0AA1,$02A2,$02A3,$02A4,$12A1,$12A5,$0AA6
    dc.w $0A65,$0A65,$0A65,$1266,$1266,$1266,$0A67,$0A67,$0A67
    dc.w $1AD0,$1AD0,$1AD0,$1AD1,$1AD1,$1AD1,$1AD2,$1AD2,$1AD2
    dc.w $1AD3,$1AD4,$1AD5,$1AD6,$1AD7,$1AD8,$1AD3,$1AD4,$1AD5
    dc.w $12D9,$12D9,$12D9,$12DA,$12DA,$12DA,$12DB,$12DB,$12DB
    dc.w $12DC,$12DD,$12DE,$12DF,$12E0,$12E1,$12DC,$12DD,$12DE
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $02B9,$1ABA,$02BB,$12BC,$12BD,$12BE,$1ABF,$1AC0,$02C1
    dc.w $1AC2,$0AC3,$1AC4,$02C5,$02C6,$02C7,$1AC2,$0AC3,$1AC4
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $12E2,$12E2,$12E2,$0AE3,$0AE3,$0AE3,$12E4,$12E4,$12E4
    dc.w $0AE5,$0AE5,$0AE5,$0AE6,$0AE6,$0AE6,$0AE7,$0AE7,$0AE7
    dc.w $02E8,$02E8,$02E8,$02E9,$02E9,$02E9,$02EA,$02EA,$02EA
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $1265,$1265,$1265,$0A66,$0A66,$0A66,$1267,$1267,$1267
    dc.w $1AEB,$1AEC,$1AED,$1AEE,$1AEF,$1AF0,$1AF1,$1AF2,$1AF3
    dc.w $1AF4,$1AF4,$1AF4,$1AF5,$1AF5,$1AF5,$1AF4,$1AF4,$1AF4
    dc.w $12F6,$12F6,$12F6,$12F7,$12F7,$12F7,$12F6,$12F6,$12F6
    dc.w $12F8,$12F9,$12FA,$12FB,$12FC,$12FD,$12FE,$12FF,$1300
    dc.w $1AC2,$0AC3,$1AC4,$02C5,$02C6,$02C7,$1AC2,$0AC3,$1AC4
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0B01,$0B01,$0B01,$0B02,$0B02,$0B02,$0B03,$0B03,$0B03
    dc.w $0304,$0305,$0304,$0306,$0307,$0306,$0308,$0309,$0308
    dc.w $130A,$030B,$130C,$130D,$030E,$130F,$0B10,$0311,$1312
    dc.w $0B13,$0314,$1315,$1316,$1B17,$1318,$0B19,$031A,$0B1B
    dc.w $0B1C,$1B1D,$131E,$131F,$1B20,$1321,$0B22,$1B23,$0B24
    dc.w $1B25,$1B25,$1B25,$1B26,$1B26,$1B26,$1B27,$1B27,$1B27
    dc.w $1B28,$1B28,$1B28,$1B29,$1B29,$1B29,$1B28,$1B28,$1B28
    dc.w $132A,$132A,$132A,$132B,$132B,$132B,$132A,$132A,$132A
    dc.w $132C,$132C,$132C,$132D,$132D,$132D,$132E,$132E,$132E
    dc.w $032F,$1B30,$0331,$1332,$1333,$1334,$1B35,$1B36,$0337
    dc.w $0338,$1339,$033A,$0B3B,$133C,$0B3D,$1B3E,$133F,$0340
    dc.w $1B41,$1342,$0343,$0B44,$0B45,$0B46,$1B47,$1348,$1B49
    dc.w $0B4A,$0B4B,$0B4C,$0B4D,$0B4E,$0B4F,$0B4A,$0B4B,$0B4C
    dc.w $0350,$0350,$0350,$0351,$0351,$0351,$0352,$0352,$0352
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $1B53,$1B54,$1B53,$1B55,$1B56,$1B55,$1B57,$1B58,$1B57
    dc.w $1359,$135A,$135B,$135C,$135D,$135E,$1359,$135A,$135B
    dc.w $1A65,$1A65,$1A65,$0266,$0266,$0266,$1A67,$1A67,$1A67
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $035F,$035F,$035F,$0B60,$0B60,$0B60,$0361,$0361,$0361
    dc.w $0350,$0350,$0350,$0351,$0351,$0351,$0352,$0352,$0352
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0B62,$0B62,$0B62,$0B63,$0B63,$0B63,$0B64,$0B64,$0B64
    dc.w $0365,$0365,$0365,$0366,$0366,$0366,$0367,$0367,$0367
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $035F,$035F,$035F,$0B60,$0B60,$0B60,$0361,$0361,$0361
    dc.w $1368,$1368,$1368,$1369,$1369,$1369,$136A,$136A,$136A
    dc.w $036B,$136C,$1B6D,$1B6E,$136F,$1B70,$0371,$1372,$0373
    dc.w $0374,$0B75,$1B76,$1B77,$1378,$1B79,$037A,$0B7B,$037C
    dc.w $1B7D,$0B7E,$1B7F,$1B80,$0B81,$1B82,$0383,$0B84,$1B85
    dc.w $0B86,$0B87,$0B86,$0B88,$0B89,$0B88,$0B8A,$0B8B,$0B8A
    dc.w $0B8C,$0B8C,$0B8C,$0B8D,$0B8D,$0B8D,$0B8C,$0B8C,$0B8C
    dc.w $026E,$026E,$026E,$026F,$026F,$026F,$026E,$026E,$026E
    dc.w $038E,$038F,$0390,$0391,$0392,$0393,$038E,$038F,$0390
    dc.w $1394,$1B95,$0B96,$0397,$0398,$0399,$139A,$1B9B,$139C
    dc.w $0B9D,$1B9E,$0B9F,$03A0,$1BA1,$03A2,$13A3,$1BA4,$0BA5
    dc.w $0BA6,$1BA7,$0BA8,$03A9,$1BAA,$03AB,$13AC,$1BAD,$0BAE
    dc.w $1BAF,$1BAF,$1BAF,$1BB0,$1BB0,$1BB0,$1BB1,$1BB1,$1BB1
    dc.w $13B2,$13B3,$13B2,$13B4,$13B5,$13B4,$13B6,$13B7,$13B6
    dc.w $1A65,$1A65,$1A65,$0266,$0266,$0266,$1A67,$1A67,$1A67
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0BB8,$0BB9,$0BBA,$0BBB,$0BBC,$0BBD,$0BBE,$0BBF,$0BC0
    dc.w $0B2A,$0B2A,$0B2A,$0B2B,$0B2B,$0B2B,$0B2A,$0B2A,$0B2A
    dc.w $026E,$026E,$026E,$026F,$026F,$026F,$026E,$026E,$026E
    dc.w $03C1,$03C2,$03C3,$03C4,$03C5,$03C6,$03C7,$03C8,$03C9
    dc.w $0A79,$0A79,$0A79,$027A,$027A,$027A,$0A7B,$0A7B,$0A7B
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $1BCA,$1BCB,$1BCC,$1BCD,$1BCE,$1BCF,$1BCA,$1BCB,$1BCC
    dc.w $13D0,$13D0,$13D0,$13D1,$13D1,$13D1,$13D2,$13D2,$13D2
    dc.w $13D3,$13D3,$13D3,$13D4,$13D4,$13D4,$13D5,$13D5,$13D5
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $02B9,$12BC,$1ABF,$1ABA,$12BD,$1AC0,$02BB,$12BE,$02C1
    dc.w $1AC2,$02C5,$1AC2,$0AC3,$02C6,$0AC3,$1AC4,$02C7,$1AC4
    dc.w $0BD6,$0BD6,$0BD6,$0BD7,$0BD7,$0BD7,$0BD8,$0BD8,$0BD8
    dc.w $0BD9,$0BDA,$0BD9,$0BDB,$0BDC,$0BDB,$0BDD,$0BDE,$0BDD
    dc.w $03DF,$03DF,$03DF,$03E0,$03E0,$03E0,$03E1,$03E1,$03E1
    dc.w $03E2,$03E3,$03E2,$03E4,$03E5,$03E4,$03E6,$03E7,$03E6
    dc.w $129C,$129C,$129C,$029D,$029D,$029D,$129E,$129E,$129E
    dc.w $0A9F,$1AA2,$0AA1,$0AA0,$02A3,$0AA5,$12A1,$1AA4,$0AA6
    dc.w $0A65,$0A65,$0A65,$1266,$1266,$1266,$0A67,$0A67,$0A67
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $03E8,$03E8,$03E8,$1BE9,$1BE9,$1BE9,$03EA,$03EA,$03EA
    dc.w $1BEB,$1BEB,$1BEB,$1BEC,$1BEC,$1BEC,$1BED,$1BED,$1BED
    dc.w $13EE,$13EE,$13EE,$13EF,$13EF,$13EF,$13F0,$13F0,$13F0
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $02B9,$12BC,$1ABF,$1ABA,$12BD,$1AC0,$02BB,$12BE,$02C1
    dc.w $1AC2,$02C5,$1AC2,$0AC3,$02C6,$0AC3,$1AC4,$02C7,$1AC4
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $03F1,$0BF2,$1BF3,$1BF4,$0BF5,$1BF6,$03F7,$0BF8,$03F9
    dc.w $1A65,$1A65,$1A65,$0266,$0266,$0266,$1A67,$1A67,$1A67
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0BFA,$03FB,$0BFC,$1BFD,$03FE,$1BFF,$1400,$0401,$0C02
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $1265,$1265,$1265,$0A66,$0A66,$0A66,$1267,$1267,$1267
    dc.w $0A9F,$1AA2,$0AA1,$0AA0,$02A3,$0AA5,$12A1,$1AA4,$0AA6
    dc.w $0A65,$0A65,$0A65,$1266,$1266,$1266,$0A67,$0A67,$0A67
    dc.w $1C03,$1C03,$1C03,$1C04,$1C04,$1C04,$1C05,$1C05,$1C05
    dc.w $126E,$126E,$126E,$126F,$126F,$126F,$126E,$126E,$126E
    dc.w $1406,$1407,$1408,$1409,$140A,$140B,$140C,$140D,$140E
    dc.w $1AC2,$02C5,$1AC2,$0AC3,$02C6,$0AC3,$1AC4,$02C7,$1AC4
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $040F,$1410,$1C11,$0C12,$0C13,$0C14,$0415,$1416,$0417
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0C18,$0419,$0C1A,$1C1B,$1C1C,$1C1D,$141E,$041F,$0C20
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $1265,$1265,$1265,$0A66,$0A66,$0A66,$1267,$1267,$1267
    dc.w $1C21,$1C22,$1C23,$1C24,$1C25,$1C26,$1C27,$1C28,$1C29
    dc.w $1B8C,$1B8C,$1B8C,$1B8D,$1B8D,$1B8D,$1B8C,$1B8C,$1B8C
    dc.w $142A,$142A,$142A,$142B,$142B,$142B,$142A,$142A,$142A
    dc.w $142C,$142C,$142C,$142D,$142D,$142D,$142E,$142E,$142E
    dc.w $0C2F,$0C2F,$0C2F,$1430,$1430,$1430,$0C31,$0C31,$0C31
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $1C32,$1433,$1C34,$0C35,$1436,$0C37,$0438,$1439,$1C3A
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $143B,$043C,$0C3D,$1C3E,$1C3F,$1C40,$1441,$0442,$1443
    dc.w $0250,$0250,$0250,$0251,$0251,$0251,$0252,$0252,$0252
    dc.w $0444,$0444,$0444,$1C45,$1C45,$1C45,$0446,$0446,$0446
    dc.w $1C47,$1C47,$1C47,$1C48,$1C48,$1C48,$1C49,$1C49,$1C49
    dc.w $1AF6,$1AF6,$1AF6,$1AF7,$1AF7,$1AF7,$1AF6,$1AF6,$1AF6
    dc.w $144A,$144A,$144A,$144B,$144B,$144B,$144C,$144C,$144C
    dc.w $144D,$144D,$144D,$144E,$144E,$144E,$144F,$144F,$144F
    dc.w $1450,$1451,$1450,$1452,$1453,$1452,$1454,$1455,$1454
    dc.w $0456,$0456,$0456,$1457,$1457,$1457,$0458,$0458,$0458
    dc.w $0456,$0456,$0456,$1457,$1457,$1457,$0458,$0458,$0458
    dc.w $1C59,$1C59,$1C59,$1C5A,$1C5A,$1C5A,$1C5B,$1C5B,$1C5B
    dc.w $1C5C,$1C5D,$1C5C,$1C5E,$1C5F,$1C5E,$1C60,$1C61,$1C60
    dc.w $1C62,$1C62,$1C62,$1C63,$1C63,$1C63,$1C64,$1C64,$1C64
BookPlaneBXLMap:
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0002
    dc.b 0,0
    dc.w $0014
    dc.b 0,1
    dc.w $0026
    dc.b 1,1
    dc.w $0038
    dc.b 1,1
    dc.w $004A
    dc.b 1,1
    dc.w $005C
    dc.b 1,2
    dc.w $006E
    dc.b 2,2
    dc.w $0080
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0092
    dc.b 0,0
    dc.w $00A4
    dc.b 0,0
    dc.w $00B6
    dc.b 0,1
    dc.w $00C8
    dc.b 1,1
    dc.w $00DA
    dc.b 1,1
    dc.w $00EC
    dc.b 1,2
    dc.w $00FE
    dc.b 2,2
    dc.w $0110
    dc.b 2,2
    dc.w $0122
    dc.b 2,2
    dc.w $0134
    dc.b 2,2
    dc.w $0146
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,11
    dc.w $0158
    dc.b 0,0
    dc.w $016A
    dc.b 0,0
    dc.w $017C
    dc.b 0,0
    dc.w $018E
    dc.b 0,1
    dc.w $01A0
    dc.b 1,1
    dc.w $01B2
    dc.b 1,1
    dc.w $01C4
    dc.b 1,2
    dc.w $01D6
    dc.b 2,2
    dc.w $01E8
    dc.b 2,2
    dc.w $01FA
    dc.b 2,2
    dc.w $020C
    dc.b 2,3
    dc.w $021E
    dc.b 3,3
    dc.w $0230
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 11,11
    dc.w $0242
    dc.b 11,11
    dc.w $0254
    dc.b 0,11
    dc.w $0266
    dc.b 0,0
    dc.w $0278
    dc.b 0,0
    dc.w $028A
    dc.b 0,1
    dc.w $029C
    dc.b 1,1
    dc.w $02AE
    dc.b 1,1
    dc.w $02C0
    dc.b 1,2
    dc.w $02D2
    dc.b 2,2
    dc.w $02E4
    dc.b 2,2
    dc.w $02F6
    dc.b 2,3
    dc.w $0308
    dc.b 2,3
    dc.w $031A
    dc.b 3,3
    dc.w $032C
    dc.b 0,0
    dc.w $0000
    dc.b 11,11
    dc.w $033E
    dc.b 11,11
    dc.w $0350
    dc.b 11,11
    dc.w $0362
    dc.b 11,11
    dc.w $0374
    dc.b 0,11
    dc.w $0386
    dc.b 0,0
    dc.w $0398
    dc.b 0,0
    dc.w $03AA
    dc.b 0,1
    dc.w $03BC
    dc.b 1,1
    dc.w $03CE
    dc.b 1,2
    dc.w $03E0
    dc.b 2,2
    dc.w $03F2
    dc.b 2,3
    dc.w $0404
    dc.b 2,3
    dc.w $0416
    dc.b 3,3
    dc.w $0428
    dc.b 3,3
    dc.w $043A
    dc.b 3,3
    dc.w $044C
    dc.b 11,11
    dc.w $045E
    dc.b 11,11
    dc.w $0470
    dc.b 11,11
    dc.w $0482
    dc.b 11,11
    dc.w $0494
    dc.b 11,11
    dc.w $04A6
    dc.b 0,11
    dc.w $04B8
    dc.b 0,0
    dc.w $04CA
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 2,2
    dc.w $04DC
    dc.b 2,3
    dc.w $04EE
    dc.b 2,3
    dc.w $0500
    dc.b 3,3
    dc.w $0512
    dc.b 3,3
    dc.w $0524
    dc.b 3,3
    dc.w $0536
    dc.b 3,3
    dc.w $0548
    dc.b 10,11
    dc.w $055A
    dc.b 10,11
    dc.w $056C
    dc.b 10,11
    dc.w $057E
    dc.b 10,11
    dc.w $0590
    dc.b 11,11
    dc.w $05A2
    dc.b 11,11
    dc.w $05B4
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 3,3
    dc.w $05C6
    dc.b 3,3
    dc.w $05D8
    dc.b 3,4
    dc.w $05EA
    dc.b 3,4
    dc.w $05FC
    dc.b 3,4
    dc.w $060E
    dc.b 3,4
    dc.w $0620
    dc.b 10,10
    dc.w $0632
    dc.b 10,10
    dc.w $0644
    dc.b 10,10
    dc.w $0656
    dc.b 10,10
    dc.w $0668
    dc.b 10,11
    dc.w $067A
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 3,4
    dc.w $068C
    dc.b 4,4
    dc.w $069E
    dc.b 4,4
    dc.w $06B0
    dc.b 4,4
    dc.w $06C2
    dc.b 4,4
    dc.w $06D4
    dc.b 10,10
    dc.w $06E6
    dc.b 10,10
    dc.w $06F8
    dc.b 10,10
    dc.w $070A
    dc.b 10,10
    dc.w $071C
    dc.b 10,10
    dc.w $072E
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 4,4
    dc.w $0740
    dc.b 4,4
    dc.w $0752
    dc.b 4,4
    dc.w $0764
    dc.b 4,4
    dc.w $0776
    dc.b 4,4
    dc.w $0788
    dc.b 10,10
    dc.w $079A
    dc.b 9,10
    dc.w $07AC
    dc.b 9,10
    dc.w $07BE
    dc.b 9,10
    dc.w $07D0
    dc.b 9,10
    dc.w $07E2
    dc.b 9,9
    dc.w $07F4
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 5,5
    dc.w $0806
    dc.b 4,5
    dc.w $0818
    dc.b 4,5
    dc.w $082A
    dc.b 4,5
    dc.w $083C
    dc.b 4,5
    dc.w $084E
    dc.b 4,4
    dc.w $0860
    dc.b 9,10
    dc.w $0872
    dc.b 9,9
    dc.w $0884
    dc.b 9,9
    dc.w $0896
    dc.b 9,9
    dc.w $08A8
    dc.b 9,9
    dc.w $08BA
    dc.b 8,9
    dc.w $08CC
    dc.b 8,8
    dc.w $08DE
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 6,6
    dc.w $08F0
    dc.b 5,6
    dc.w $0902
    dc.b 5,5
    dc.w $0914
    dc.b 5,5
    dc.w $0926
    dc.b 5,5
    dc.w $0938
    dc.b 5,5
    dc.w $094A
    dc.b 4,5
    dc.w $095C
    dc.b 9,9
    dc.w $096E
    dc.b 9,9
    dc.w $0980
    dc.b 9,9
    dc.w $0992
    dc.b 9,9
    dc.w $09A4
    dc.b 8,9
    dc.w $09B6
    dc.b 8,9
    dc.w $09C8
    dc.b 8,8
    dc.w $09DA
    dc.b 7,8
    dc.w $09EC
    dc.b 7,7
    dc.w $09FE
    dc.b 6,7
    dc.w $0A10
    dc.b 6,6
    dc.w $0A22
    dc.b 5,6
    dc.w $0A34
    dc.b 5,5
    dc.w $0A46
    dc.b 5,5
    dc.w $0A58
    dc.b 5,5
    dc.w $0A6A
    dc.b 5,5
    dc.w $0A7C
    dc.b 0,0
    dc.w $0000
    dc.b 9,9
    dc.w $0A8E
    dc.b 9,9
    dc.w $0AA0
    dc.b 8,9
    dc.w $0AB2
    dc.b 8,9
    dc.w $0AC4
    dc.b 8,8
    dc.w $0AD6
    dc.b 7,8
    dc.w $0AE8
    dc.b 7,7
    dc.w $0AFA
    dc.b 7,7
    dc.w $0B0C
    dc.b 6,7
    dc.w $0B1E
    dc.b 6,6
    dc.w $0B30
    dc.b 6,6
    dc.w $0B42
    dc.b 5,6
    dc.w $0B54
    dc.b 5,5
    dc.w $0B66
    dc.b 5,5
    dc.w $0B78
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 9,9
    dc.w $0B8A
    dc.b 8,9
    dc.w $0B9C
    dc.b 8,9
    dc.w $0BAE
    dc.b 8,8
    dc.w $0BC0
    dc.b 8,8
    dc.w $0BD2
    dc.b 7,8
    dc.w $0BE4
    dc.b 7,7
    dc.w $0BF6
    dc.b 7,7
    dc.w $0C08
    dc.b 6,7
    dc.w $0C1A
    dc.b 6,6
    dc.w $0C2C
    dc.b 6,6
    dc.w $0C3E
    dc.b 6,6
    dc.w $0C50
    dc.b 5,6
    dc.w $0C62
    dc.b 5,5
    dc.w $0C74
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 8,8
    dc.w $0C86
    dc.b 8,8
    dc.w $0C98
    dc.b 8,8
    dc.w $0CAA
    dc.b 8,8
    dc.w $0CBC
    dc.b 7,8
    dc.w $0CCE
    dc.b 7,7
    dc.w $0CE0
    dc.b 7,7
    dc.w $0CF2
    dc.b 6,7
    dc.w $0D04
    dc.b 6,6
    dc.w $0D16
    dc.b 6,6
    dc.w $0D28
    dc.b 6,6
    dc.w $0D3A
    dc.b 6,6
    dc.w $0D4C
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 8,8
    dc.w $0D5E
    dc.b 8,8
    dc.w $0D70
    dc.b 7,8
    dc.w $0D82
    dc.b 7,7
    dc.w $0D94
    dc.b 7,7
    dc.w $0DA6
    dc.b 7,7
    dc.w $0DB8
    dc.b 6,7
    dc.w $0DCA
    dc.b 6,6
    dc.w $0DDC
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
    dc.b 0,0
    dc.w $0000
; SECTION 7: 48-SCALE COMPENDIUM DATA (ScaleTable & ScaleColors)
; ----------------------------------------------------------------------------
SCALE_COUNT equ 60
ScaleTable:
    dc.w $09AD
    dc.b '01/60 HARMONIC MINOR          '
    dc.b '1  2  B3  4  5  B6  7 * W - H - '
    dc.w $05B3
    dc.b '02/60 PHRYGIAN DOMINANT       '
    dc.b '1  B2  3  4  5  B6  B7 * H - AUG'
    dc.w $05AD
    dc.b '03/60 NATURAL MINOR (AEOLIAN) '
    dc.b '1  2  B3  4  5  B6  B7 * W - H -'
    dc.w $04E9
    dc.b '04/60 MINOR BLUES             '
    dc.b '1  B3  4  B5  5  B7 * M3 - W - H'
    dc.w $05AB
    dc.b '05/60 PHRYGIAN                '
    dc.b '1  B2  B3  4  5  B6  B7 * H - W '
    dc.w $056B
    dc.b '06/60 LOCRIAN                 '
    dc.b '1  B2  B3  4  B5  B6  B7 * H - W'
    dc.w $0249
    dc.b '07/60 DIMINISHED 7TH ARPEGGIO '
    dc.b '1  B3  B5  BB7 * M3 - M3 - M3 - '
    dc.w $09CD
    dc.b '08/60 HUNGARIAN MINOR         '
    dc.b '1  2  B3  #4  5  B6  7 * W - H -'
    dc.w $09B3
    dc.b '09/60 DOUBLE HARMONIC MAJOR   '
    dc.b '1  B2  3  4  5  B6  7 * H - AUG2'
    dc.w $0973
    dc.b '10/60 PERSIAN SCALE           '
    dc.b '1  B2  3  4  B5  B6  7 * H - AUG'
    dc.w $09AB
    dc.b '11/60 NEAPOLITAN MINOR        '
    dc.b '1  B2  B3  4  5  B6  7 * H - W -'
    dc.w $0AAB
    dc.b '12/60 NEAPOLITAN MAJOR        '
    dc.b '1  B2  B3  4  5  6  7 * H - W - '
    dc.w $0D53
    dc.b '13/60 ENIGMATIC SCALE         '
    dc.b '1  B2  3  #4  #5  #6  7 * H - AU'
    dc.w $06D9
    dc.b '14/60 HUNGARIAN MAJOR         '
    dc.b '1  #2  3  #4  5  6  B7 * AUG2 - '
    dc.w $06CD
    dc.b '15/60 UKRAINIAN DORIAN        '
    dc.b '1  2  B3  #4  5  6  B7 * W - H -'
    dc.w $05BB
    dc.b '16/60 FLAMENCO MODE           '
    dc.b '1  B2  B3  3  4  5  B6  B7 * H -'
    dc.w $05AB
    dc.b '17/60 ARABIC MAQAM BAYATI     '
    dc.b '1  B2  B3  4  5  B6  B7 * H - W '
    dc.w $0AB5
    dc.b '18/60 MAJOR (IONIAN)          '
    dc.b '1  2  3  4  5  6  7 * W - W - H '
    dc.w $06AD
    dc.b '19/60 DORIAN                  '
    dc.b '1  2  B3  4  5  6  B7 * W - H - '
    dc.w $0AD5
    dc.b '20/60 LYDIAN                  '
    dc.b '1  2  3  #4  5  6  7 * W - W - W'
    dc.w $06B5
    dc.b '21/60 MIXOLYDIAN              '
    dc.b '1  2  3  4  5  6  B7 * W - W - H'
    dc.w $04A9
    dc.b '22/60 MINOR PENTATONIC        '
    dc.b '1  B3  4  5  B7 * M3 - W - W - M'
    dc.w $0295
    dc.b '23/60 MAJOR PENTATONIC        '
    dc.b '1  2  3  5  6 * W - W - M3 - W -'
    dc.w $029D
    dc.b '24/60 BLUES MAJOR             '
    dc.b '1  2  B3  3  5  6 * W - H - H - '
    dc.w $018D
    dc.b '25/60 HIRAJOSHI               '
    dc.b '1  2  B3  5  B6 * W - H - M3 - H'
    dc.w $04A3
    dc.b '26/60 INSEN                   '
    dc.b '1  B2  4  5  B7 * H - M3 - W - M'
    dc.w $0463
    dc.b '27/60 IWATO                   '
    dc.b '1  B2  4  B5  B7 * H - M3 - H - '
    dc.w $028D
    dc.b '28/60 KUMOI                   '
    dc.b '1  2  B3  5  6 * W - H - M3 - W '
    dc.w $018B
    dc.b '29/60 PELOG (BALINESE)        '
    dc.b '1  B2  B3  5  B6 * H - W - M3 - '
    dc.w $0AAD
    dc.b '30/60 MELODIC MINOR (JAZZ MINO'
    dc.b '1  2  B3  4  5  6  7 * W - H - W'
    dc.w $055B
    dc.b '31/60 ALTERED (SUPER LOCRIAN) '
    dc.b '1  B2  B3  B4  B5  B6  B7 * H - '
    dc.w $06D5
    dc.b '32/60 LYDIAN DOMINANT         '
    dc.b '1  2  3  #4  5  6  B7 * W - W - '
    dc.w $06AB
    dc.b '33/60 PHRYGIAN #6 (DORIAN B2) '
    dc.b '1  B2  B3  4  5  6  B7 * H - W -'
    dc.w $0B55
    dc.b '34/60 LYDIAN AUGMENTED        '
    dc.b '1  2  3  #4  #5  6  7 * W - W - '
    dc.w $05B5
    dc.b '35/60 MIXOLYDIAN B6 (HINDU)   '
    dc.b '1  2  3  4  5  B6  B7 * W - W - '
    dc.w $056D
    dc.b '36/60 LOCRIAN #2              '
    dc.b '1  2  B3  4  B5  B6  B7 * W - H '
    dc.w $0555
    dc.b '37/60 WHOLE-TONE SCALE        '
    dc.b '1  2  3  #4  #5  B7 * W - W - W '
    dc.w $06DB
    dc.b '38/60 DIMINISHED (HALF-WHOLE) '
    dc.b '1  B2  B3  3  #4  5  6  B7 * H -'
    dc.w $0B6D
    dc.b '39/60 DIMINISHED (WHOLE-HALF) '
    dc.b '1  2  B3  4  B5  B6  6  7 * W - '
    dc.w $0999
    dc.b '40/60 AUGMENTED (HEXATONIC)   '
    dc.b '1  B3  3  5  #5  7 * M3 - H - M3'
    dc.w $0655
    dc.b '41/60 PROMETHEUS (MYSTIC)     '
    dc.b '1  2  3  #4  6  B7 * W - W - W -'
    dc.w $0EB5
    dc.b '42/60 DOMINANT BEBOP          '
    dc.b '1  2  3  4  5  6  B7  7 * W - W '
    dc.w $0089
    dc.b '43/60 MINOR TRIAD             '
    dc.b '1  B3  5 * M3 - M3 - P4         '
    dc.w $0091
    dc.b '44/60 MAJOR TRIAD             '
    dc.b '1  3  5 * M3 - M3 - P4          '
    dc.w $0049
    dc.b '45/60 DIMINISHED TRIAD        '
    dc.b '1  B3  B5 * M3 - M3 - AUG4      '
    dc.w $0111
    dc.b '46/60 AUGMENTED TRIAD         '
    dc.b '1  3  #5 * M3 - M3 - M3         '
    dc.w $0491
    dc.b '47/60 DOMINANT 7TH            '
    dc.b '1  3  5  B7 * M3 - M3 - M3 - W  '
    dc.w $0493
    dc.b '48/60 DOMINANT 7B9            '
    dc.b '1  B2  3  5  B7 * H - AUG2 - M3 '
    dc.w $09B5
    dc.b '49/60 HARMONIC MAJOR          '
    dc.b '1  2  3  4  5  B6  7 * W - W - H'
    dc.w $0CCB
    dc.b '50/60 ENIGMATIC MINOR         '
    dc.b '1  B2  B3  #4  5  #6  7 * H - W '
    dc.w $099B
    dc.b '51/60 COMPOSITE II            '
    dc.b '1  B2  B3  3  5  B6  7 * H - W -'
    dc.w $0A75
    dc.b '52/60 IONIAN B5               '
    dc.b '1  2  3  4  B5  6  7 * W - W - H'
    dc.w $096B
    dc.b '53/60 LOCRIAN NATURAL 7       '
    dc.b '1  B2  B3  4  B5  B6  7 * H - W '
    dc.w $06A5
    dc.b '54/60 DOMINANT SUS (HEXATONIC)'
    dc.b '1  2  4  5  6  B7 * W - M3 - W -'
    dc.w $04D3
    dc.b '55/60 TRITONE SCALE           '
    dc.b '1  B2  3  B5  5  B7 * H - M3 - W'
    dc.w $057B
    dc.b '56/60 8-TONE SPANISH          '
    dc.b '1  B2  B3  3  4  B5  B6  B7 * H '
    dc.w $0BB5
    dc.b '57/60 MAJOR BEBOP             '
    dc.b '1  2  3  4  5  #5  6  7 * W - W '
    dc.w $0891
    dc.b '58/60 MAJOR 7TH ARPEGGIO      '
    dc.b '1  3  5  7 * M3 - M3 - M3 - H   '
    dc.w $0889
    dc.b '59/60 MINOR-MAJOR 7TH ARPEGGIO'
    dc.b '1  B3  5  7 * M3 - M3 - M3 - H  '
    dc.w $0FFF
    dc.b '60/60 CHROMATIC SCALE         '
    dc.b '1 B2 2 B3 3 4 B5 5 B6 6 B7 7 * 1'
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
    dc.w $042C,$0004,$0228
    dc.w $004C,$0024,$0048
    dc.w $0C2A,$0202,$0826
    dc.w $0A80,$0220,$0840
    dc.w $0644,$0220,$0442
    dc.w $008C,$0022,$0048
    dc.w $0880,$0220,$0460
    dc.w $022A,$0002,$0006
    dc.w $0482,$0020,$0240
    dc.w $0482,$0220,$0260
    dc.w $0E46,$0402,$0824
    dc.w $022C,$0004,$0228

; ----------------------------------------------------------------------------
; SECTION 7B: 64-ENTRY MODULATION PLAYBOOK + 48-SCALE TRANSITIONS (168 B/ENTRY)
; ----------------------------------------------------------------------------
PLAYBOOK_COUNT equ 80
PlaybookTable:
    dc.b 'PB 01/80: NEOCLASSICAL V7B9 CA'
    dc.b 3,0
    dc.b 0,0
    dc.b 'STG 1/3: HARMONIC MINOR (+0)    '
    dc.b 1,7
    dc.b 'STG 2/3: PHRYGIAN DOMINANT (+7) '
    dc.b 6,11
    dc.b 'STG 3/3: DIMINISHED 7TH ARPEGGIO'
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 02/80: HEAVY METAL CHORUS L'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 18,0
    dc.b 'STG 2/3: DORIAN (+0)            '
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 03/80: DOOM & THRASH HALF-S'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 4,0
    dc.b 'STG 2/3: PHRYGIAN (+0)          '
    dc.b 5,0
    dc.b 'STG 3/3: LOCRIAN (+0)           '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 04/80: SYMMETRICAL DIMINISH'
    dc.b 3,0
    dc.b 0,0
    dc.b 'STG 1/3: HARMONIC MINOR (+0)    '
    dc.b 6,0
    dc.b 'STG 2/3: DIMINISHED 7TH ARPEGGIO'
    dc.b 0,3
    dc.b 'STG 3/3: HARMONIC MINOR (+3)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 05/80: BYZANTINE & ARABIC M'
    dc.b 3,0
    dc.b 1,0
    dc.b 'STG 1/3: PHRYGIAN DOMINANT (+0) '
    dc.b 8,0
    dc.b 'STG 2/3: DOUBLE HARMONIC MAJOR ('
    dc.b 7,5
    dc.b 'STG 3/3: HUNGARIAN MINOR (+5)   '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 06/80: JAPANESE KOTO & DARK'
    dc.b 3,0
    dc.b 4,0
    dc.b 'STG 1/3: PHRYGIAN (+0)          '
    dc.b 25,0
    dc.b 'STG 2/3: INSEN (+0)             '
    dc.b 24,0
    dc.b 'STG 3/3: HIRAJOSHI (+0)         '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 07/80: JAZZ-METAL & FUSION '
    dc.b 3,0
    dc.b 29,0
    dc.b 'STG 1/3: MELODIC MINOR (JAZZ MIN'
    dc.b 30,11
    dc.b 'STG 2/3: ALTERED (SUPER LOCRIAN)'
    dc.b 31,5
    dc.b 'STG 3/3: LYDIAN DOMINANT (+5)   '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 08/80: BAROQUE PICARDY THIR'
    dc.b 3,0
    dc.b 42,0
    dc.b 'STG 1/3: MINOR TRIAD (+0)       '
    dc.b 44,11
    dc.b 'STG 2/3: DIMINISHED TRIAD (+11) '
    dc.b 43,0
    dc.b 'STG 3/3: MAJOR TRIAD (+0)       '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 09/80: DISASSEMBLE (DETHKLO'
    dc.b 3,0
    dc.b 6,0
    dc.b 'STG 1/3: DIMINISHED 7TH ARPEGGIO'
    dc.b 4,0
    dc.b 'STG 2/3: PHRYGIAN (+0)          '
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 10/80: REMEMBER THE FIRE 19'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 0,0
    dc.b 'STG 2/3: HARMONIC MINOR (+0)    '
    dc.b 17,0
    dc.b 'STG 3/3: MAJOR (IONIAN) (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 11/80: M68K DAWN (JUDAS PRI'
    dc.b 3,0
    dc.b 0,0
    dc.b 'STG 1/3: HARMONIC MINOR (+0)    '
    dc.b 45,0
    dc.b 'STG 2/3: AUGMENTED TRIAD (+0)   '
    dc.b 43,0
    dc.b 'STG 3/3: MAJOR TRIAD (+0)       '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 12/80: SMOOTH DISASSEMBLER '
    dc.b 3,0
    dc.b 3,0
    dc.b 'STG 1/3: MINOR BLUES (+0)       '
    dc.b 18,0
    dc.b 'STG 2/3: DORIAN (+0)            '
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 13/80: NO KING / ASM FOR FR'
    dc.b 3,0
    dc.b 21,0
    dc.b 'STG 1/3: MINOR PENTATONIC (+0)  '
    dc.b 4,0
    dc.b 'STG 2/3: PHRYGIAN (+0)          '
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 14/80: UNDER BLOOD RED SKIE'
    dc.b 3,0
    dc.b 0,0
    dc.b 'STG 1/3: HARMONIC MINOR (+0)    '
    dc.b 1,7
    dc.b 'STG 2/3: PHRYGIAN DOMINANT (+7) '
    dc.b 0,3
    dc.b 'STG 3/3: HARMONIC MINOR (+3)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 15/80: BREAK THE VAULT (NWO'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 18,0
    dc.b 'STG 2/3: DORIAN (+0)            '
    dc.b 20,0
    dc.b 'STG 3/3: MIXOLYDIAN (+0)        '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 16/80: CLEAN-TO-HEAVY POWER'
    dc.b 3,0
    dc.b 2,0
    dc.b 'STG 1/3: NATURAL MINOR (AEOLIAN)'
    dc.b 37,0
    dc.b 'STG 2/3: DIMINISHED (HALF-WHOLE)'
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 17/80: HARMONIC MAJOR & ION'
    dc.b 4,0
    dc.b 17,0
    dc.b 'STG 1/4: MAJOR (IONIAN) (+0)    '
    dc.b 48,0
    dc.b 'STG 2/4: HARMONIC MAJOR (+0)    '
    dc.b 51,0
    dc.b 'STG 3/4: IONIAN B5 (+0)         '
    dc.b 57,0
    dc.b 'STG 4/4: MAJOR 7TH ARPEGGIO (+0)'
    dc.b 'PB 18/80: COMPOSITE II & ENIGM'
    dc.b 3,0
    dc.b 50,0
    dc.b 'STG 1/3: COMPOSITE II (+0)      '
    dc.b 49,0
    dc.b 'STG 2/3: ENIGMATIC MINOR (+0)   '
    dc.b 58,0
    dc.b 'STG 3/3: MINOR-MAJOR 7TH ARPEGGI'
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 19/80: 8-TONE SPANISH, DOMI'
    dc.b 3,0
    dc.b 53,0
    dc.b 'STG 1/3: DOMINANT SUS (HEXATONIC'
    dc.b 56,0
    dc.b 'STG 2/3: MAJOR BEBOP (+0)       '
    dc.b 55,0
    dc.b 'STG 3/3: 8-TONE SPANISH (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'PB 20/80: LOCRIAN NATURAL 7 & '
    dc.b 3,0
    dc.b 52,0
    dc.b 'STG 1/3: LOCRIAN NATURAL 7 (+0) '
    dc.b 54,0
    dc.b 'STG 2/3: TRITONE SCALE (+0)     '
    dc.b 0,0
    dc.b 'STG 3/3: HARMONIC MINOR (+0)    '
    dc.b 0,0
    dc.b '                                '
    dc.b 'TR 21/80: HARMONIC MINOR      '
    dc.b 4,0
    dc.b 0,0
    dc.b 'STG 1/4: HARMONIC MINOR (+0)    '
    dc.b 2,0
    dc.b 'STG 2/4: NATURAL MINOR (AEOLIAN)'
    dc.b 1,7
    dc.b 'STG 3/4: PHRYGIAN DOMINANT (+7) '
    dc.b 6,11
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 22/80: PHRYGIAN DOMINANT   '
    dc.b 4,0
    dc.b 1,0
    dc.b 'STG 1/4: PHRYGIAN DOMINANT (+0) '
    dc.b 15,0
    dc.b 'STG 2/4: FLAMENCO MODE (+0)     '
    dc.b 0,5
    dc.b 'STG 3/4: HARMONIC MINOR (+5)    '
    dc.b 8,0
    dc.b 'STG 4/4: DOUBLE HARMONIC MAJOR ('
    dc.b 'TR 23/80: NATURAL MINOR (AEOLI'
    dc.b 4,0
    dc.b 2,0
    dc.b 'STG 1/4: NATURAL MINOR (AEOLIAN)'
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 4,7
    dc.b 'STG 3/4: PHRYGIAN (+7)          '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 24/80: MINOR BLUES         '
    dc.b 4,0
    dc.b 3,0
    dc.b 'STG 1/4: MINOR BLUES (+0)       '
    dc.b 21,0
    dc.b 'STG 2/4: MINOR PENTATONIC (+0)  '
    dc.b 23,3
    dc.b 'STG 3/4: BLUES MAJOR (+3)       '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 25/80: PHRYGIAN            '
    dc.b 4,0
    dc.b 4,0
    dc.b 'STG 1/4: PHRYGIAN (+0)          '
    dc.b 16,0
    dc.b 'STG 2/4: ARABIC MAQAM BAYATI (+0'
    dc.b 5,7
    dc.b 'STG 3/4: LOCRIAN (+7)           '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 26/80: LOCRIAN             '
    dc.b 4,0
    dc.b 5,0
    dc.b 'STG 1/4: LOCRIAN (+0)           '
    dc.b 4,0
    dc.b 'STG 2/4: PHRYGIAN (+0)          '
    dc.b 4,5
    dc.b 'STG 3/4: PHRYGIAN (+5)          '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 27/80: DIMINISHED 7TH ARPEG'
    dc.b 4,0
    dc.b 6,0
    dc.b 'STG 1/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 13,0
    dc.b 'STG 2/4: HUNGARIAN MAJOR (+0)   '
    dc.b 6,3
    dc.b 'STG 3/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 0,1
    dc.b 'STG 4/4: HARMONIC MINOR (+1)    '
    dc.b 'TR 28/80: HUNGARIAN MINOR     '
    dc.b 4,0
    dc.b 7,0
    dc.b 'STG 1/4: HUNGARIAN MINOR (+0)   '
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 8,7
    dc.b 'STG 3/4: DOUBLE HARMONIC MAJOR ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 29/80: DOUBLE HARMONIC MAJO'
    dc.b 4,0
    dc.b 8,0
    dc.b 'STG 1/4: DOUBLE HARMONIC MAJOR ('
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 7,5
    dc.b 'STG 3/4: HUNGARIAN MINOR (+5)   '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 30/80: PERSIAN SCALE       '
    dc.b 4,0
    dc.b 9,0
    dc.b 'STG 1/4: PERSIAN SCALE (+0)     '
    dc.b 8,0
    dc.b 'STG 2/4: DOUBLE HARMONIC MAJOR ('
    dc.b 7,5
    dc.b 'STG 3/4: HUNGARIAN MINOR (+5)   '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 31/80: NEAPOLITAN MINOR    '
    dc.b 4,0
    dc.b 10,0
    dc.b 'STG 1/4: NEAPOLITAN MINOR (+0)  '
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 1,7
    dc.b 'STG 3/4: PHRYGIAN DOMINANT (+7) '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 32/80: NEAPOLITAN MAJOR    '
    dc.b 4,0
    dc.b 11,0
    dc.b 'STG 1/4: NEAPOLITAN MAJOR (+0)  '
    dc.b 10,0
    dc.b 'STG 2/4: NEAPOLITAN MINOR (+0)  '
    dc.b 34,7
    dc.b 'STG 3/4: MIXOLYDIAN B6 (HINDU) ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 33/80: ENIGMATIC SCALE     '
    dc.b 4,0
    dc.b 12,0
    dc.b 'STG 1/4: ENIGMATIC SCALE (+0)   '
    dc.b 9,0
    dc.b 'STG 2/4: PERSIAN SCALE (+0)     '
    dc.b 10,5
    dc.b 'STG 3/4: NEAPOLITAN MINOR (+5)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 34/80: HUNGARIAN MAJOR     '
    dc.b 4,0
    dc.b 13,0
    dc.b 'STG 1/4: HUNGARIAN MAJOR (+0)   '
    dc.b 37,0
    dc.b 'STG 2/4: DIMINISHED (HALF-WHOLE)'
    dc.b 38,7
    dc.b 'STG 3/4: DIMINISHED (WHOLE-HALF)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 35/80: UKRAINIAN DORIAN    '
    dc.b 4,0
    dc.b 14,0
    dc.b 'STG 1/4: UKRAINIAN DORIAN (+0)  '
    dc.b 13,0
    dc.b 'STG 2/4: HUNGARIAN MAJOR (+0)   '
    dc.b 0,7
    dc.b 'STG 3/4: HARMONIC MINOR (+7)    '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 36/80: FLAMENCO MODE       '
    dc.b 4,0
    dc.b 15,0
    dc.b 'STG 1/4: FLAMENCO MODE (+0)     '
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 5,7
    dc.b 'STG 3/4: LOCRIAN (+7)           '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 37/80: ARABIC MAQAM BAYATI '
    dc.b 4,0
    dc.b 16,0
    dc.b 'STG 1/4: ARABIC MAQAM BAYATI (+0'
    dc.b 4,0
    dc.b 'STG 2/4: PHRYGIAN (+0)          '
    dc.b 5,7
    dc.b 'STG 3/4: LOCRIAN (+7)           '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 38/80: MAJOR (IONIAN)      '
    dc.b 4,0
    dc.b 17,0
    dc.b 'STG 1/4: MAJOR (IONIAN) (+0)    '
    dc.b 41,0
    dc.b 'STG 2/4: DOMINANT BEBOP (+0)    '
    dc.b 20,7
    dc.b 'STG 3/4: MIXOLYDIAN (+7)        '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 39/80: DORIAN              '
    dc.b 4,0
    dc.b 18,0
    dc.b 'STG 1/4: DORIAN (+0)            '
    dc.b 2,0
    dc.b 'STG 2/4: NATURAL MINOR (AEOLIAN)'
    dc.b 2,7
    dc.b 'STG 3/4: NATURAL MINOR (AEOLIAN)'
    dc.b 3,0
    dc.b 'STG 4/4: MINOR BLUES (+0)       '
    dc.b 'TR 40/80: LYDIAN              '
    dc.b 4,0
    dc.b 19,0
    dc.b 'STG 1/4: LYDIAN (+0)            '
    dc.b 17,0
    dc.b 'STG 2/4: MAJOR (IONIAN) (+0)    '
    dc.b 17,7
    dc.b 'STG 3/4: MAJOR (IONIAN) (+7)    '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 41/80: MIXOLYDIAN          '
    dc.b 4,0
    dc.b 20,0
    dc.b 'STG 1/4: MIXOLYDIAN (+0)        '
    dc.b 41,0
    dc.b 'STG 2/4: DOMINANT BEBOP (+0)    '
    dc.b 18,7
    dc.b 'STG 3/4: DORIAN (+7)            '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 42/80: MINOR PENTATONIC    '
    dc.b 4,0
    dc.b 21,0
    dc.b 'STG 1/4: MINOR PENTATONIC (+0)  '
    dc.b 3,0
    dc.b 'STG 2/4: MINOR BLUES (+0)       '
    dc.b 22,3
    dc.b 'STG 3/4: MAJOR PENTATONIC (+3)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 43/80: MAJOR PENTATONIC    '
    dc.b 4,0
    dc.b 22,0
    dc.b 'STG 1/4: MAJOR PENTATONIC (+0)  '
    dc.b 23,0
    dc.b 'STG 2/4: BLUES MAJOR (+0)       '
    dc.b 21,9
    dc.b 'STG 3/4: MINOR PENTATONIC (+9)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 44/80: BLUES MAJOR         '
    dc.b 4,0
    dc.b 23,0
    dc.b 'STG 1/4: BLUES MAJOR (+0)       '
    dc.b 22,0
    dc.b 'STG 2/4: MAJOR PENTATONIC (+0)  '
    dc.b 3,9
    dc.b 'STG 3/4: MINOR BLUES (+9)       '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 45/80: HIRAJOSHI           '
    dc.b 4,0
    dc.b 24,0
    dc.b 'STG 1/4: HIRAJOSHI (+0)         '
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 26,2
    dc.b 'STG 3/4: IWATO (+2)             '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 46/80: INSEN               '
    dc.b 4,0
    dc.b 25,0
    dc.b 'STG 1/4: INSEN (+0)             '
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 27,10
    dc.b 'STG 3/4: KUMOI (+10)            '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 47/80: IWATO               '
    dc.b 4,0
    dc.b 26,0
    dc.b 'STG 1/4: IWATO (+0)             '
    dc.b 5,0
    dc.b 'STG 2/4: LOCRIAN (+0)           '
    dc.b 24,10
    dc.b 'STG 3/4: HIRAJOSHI (+10)        '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 48/80: KUMOI               '
    dc.b 4,0
    dc.b 27,0
    dc.b 'STG 1/4: KUMOI (+0)             '
    dc.b 23,0
    dc.b 'STG 2/4: BLUES MAJOR (+0)       '
    dc.b 25,2
    dc.b 'STG 3/4: INSEN (+2)             '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 49/80: PELOG (BALINESE)    '
    dc.b 4,0
    dc.b 28,0
    dc.b 'STG 1/4: PELOG (BALINESE) (+0)  '
    dc.b 4,0
    dc.b 'STG 2/4: PHRYGIAN (+0)          '
    dc.b 5,7
    dc.b 'STG 3/4: LOCRIAN (+7)           '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 50/80: MELODIC MINOR (JAZZ '
    dc.b 4,0
    dc.b 29,0
    dc.b 'STG 1/4: MELODIC MINOR (JAZZ MIN'
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 34,7
    dc.b 'STG 3/4: MIXOLYDIAN B6 (HINDU) ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 51/80: ALTERED (SUPER LOCRI'
    dc.b 4,0
    dc.b 30,0
    dc.b 'STG 1/4: ALTERED (SUPER LOCRIAN)'
    dc.b 5,0
    dc.b 'STG 2/4: LOCRIAN (+0)           '
    dc.b 32,3
    dc.b 'STG 3/4: PHRYGIAN #6 (DORIAN B2)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 52/80: LYDIAN DOMINANT     '
    dc.b 4,0
    dc.b 31,0
    dc.b 'STG 1/4: LYDIAN DOMINANT (+0)   '
    dc.b 40,0
    dc.b 'STG 2/4: PROMETHEUS (MYSTIC) (+0'
    dc.b 29,7
    dc.b 'STG 3/4: MELODIC MINOR (JAZZ MIN'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 53/80: PHRYGIAN #6 (DORIAN '
    dc.b 4,0
    dc.b 32,0
    dc.b 'STG 1/4: PHRYGIAN #6 (DORIAN B2)'
    dc.b 4,0
    dc.b 'STG 2/4: PHRYGIAN (+0)          '
    dc.b 35,7
    dc.b 'STG 3/4: LOCRIAN #2 (+7)        '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 54/80: LYDIAN AUGMENTED    '
    dc.b 4,0
    dc.b 33,0
    dc.b 'STG 1/4: LYDIAN AUGMENTED (+0)  '
    dc.b 19,0
    dc.b 'STG 2/4: LYDIAN (+0)            '
    dc.b 34,4
    dc.b 'STG 3/4: MIXOLYDIAN B6 (HINDU) ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 55/80: MIXOLYDIAN B6 (HINDU'
    dc.b 4,0
    dc.b 34,0
    dc.b 'STG 1/4: MIXOLYDIAN B6 (HINDU) ('
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 32,7
    dc.b 'STG 3/4: PHRYGIAN #6 (DORIAN B2)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 56/80: LOCRIAN #2          '
    dc.b 4,0
    dc.b 35,0
    dc.b 'STG 1/4: LOCRIAN #2 (+0)        '
    dc.b 2,0
    dc.b 'STG 2/4: NATURAL MINOR (AEOLIAN)'
    dc.b 32,5
    dc.b 'STG 3/4: PHRYGIAN #6 (DORIAN B2)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 57/80: WHOLE-TONE SCALE    '
    dc.b 4,0
    dc.b 36,0
    dc.b 'STG 1/4: WHOLE-TONE SCALE (+0)  '
    dc.b 40,0
    dc.b 'STG 2/4: PROMETHEUS (MYSTIC) (+0'
    dc.b 36,4
    dc.b 'STG 3/4: WHOLE-TONE SCALE (+4)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 58/80: DIMINISHED (HALF-WHO'
    dc.b 4,0
    dc.b 37,0
    dc.b 'STG 1/4: DIMINISHED (HALF-WHOLE)'
    dc.b 13,0
    dc.b 'STG 2/4: HUNGARIAN MAJOR (+0)   '
    dc.b 38,7
    dc.b 'STG 3/4: DIMINISHED (WHOLE-HALF)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 59/80: DIMINISHED (WHOLE-HA'
    dc.b 4,0
    dc.b 38,0
    dc.b 'STG 1/4: DIMINISHED (WHOLE-HALF)'
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 37,5
    dc.b 'STG 3/4: DIMINISHED (HALF-WHOLE)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 60/80: AUGMENTED (HEXATONIC'
    dc.b 4,0
    dc.b 39,0
    dc.b 'STG 1/4: AUGMENTED (HEXATONIC) ('
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 39,4
    dc.b 'STG 3/4: AUGMENTED (HEXATONIC) ('
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 61/80: PROMETHEUS (MYSTIC) '
    dc.b 4,0
    dc.b 40,0
    dc.b 'STG 1/4: PROMETHEUS (MYSTIC) (+0'
    dc.b 31,0
    dc.b 'STG 2/4: LYDIAN DOMINANT (+0)   '
    dc.b 29,7
    dc.b 'STG 3/4: MELODIC MINOR (JAZZ MIN'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 62/80: DOMINANT BEBOP      '
    dc.b 4,0
    dc.b 41,0
    dc.b 'STG 1/4: DOMINANT BEBOP (+0)    '
    dc.b 17,0
    dc.b 'STG 2/4: MAJOR (IONIAN) (+0)    '
    dc.b 18,7
    dc.b 'STG 3/4: DORIAN (+7)            '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 63/80: MINOR TRIAD         '
    dc.b 4,0
    dc.b 42,0
    dc.b 'STG 1/4: MINOR TRIAD (+0)       '
    dc.b 21,0
    dc.b 'STG 2/4: MINOR PENTATONIC (+0)  '
    dc.b 0,7
    dc.b 'STG 3/4: HARMONIC MINOR (+7)    '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 64/80: MAJOR TRIAD         '
    dc.b 4,0
    dc.b 43,0
    dc.b 'STG 1/4: MAJOR TRIAD (+0)       '
    dc.b 46,0
    dc.b 'STG 2/4: DOMINANT 7TH (+0)      '
    dc.b 11,7
    dc.b 'STG 3/4: NEAPOLITAN MAJOR (+7)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 65/80: DIMINISHED TRIAD    '
    dc.b 4,0
    dc.b 44,0
    dc.b 'STG 1/4: DIMINISHED TRIAD (+0)  '
    dc.b 6,0
    dc.b 'STG 2/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 0,7
    dc.b 'STG 3/4: HARMONIC MINOR (+7)    '
    dc.b 47,7
    dc.b 'STG 4/4: DOMINANT 7B9 (+7)      '
    dc.b 'TR 66/80: AUGMENTED TRIAD     '
    dc.b 4,0
    dc.b 45,0
    dc.b 'STG 1/4: AUGMENTED TRIAD (+0)   '
    dc.b 36,0
    dc.b 'STG 2/4: WHOLE-TONE SCALE (+0)  '
    dc.b 45,4
    dc.b 'STG 3/4: AUGMENTED TRIAD (+4)   '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 67/80: DOMINANT 7TH        '
    dc.b 4,0
    dc.b 46,0
    dc.b 'STG 1/4: DOMINANT 7TH (+0)      '
    dc.b 47,0
    dc.b 'STG 2/4: DOMINANT 7B9 (+0)      '
    dc.b 11,7
    dc.b 'STG 3/4: NEAPOLITAN MAJOR (+7)  '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 68/80: DOMINANT 7B9        '
    dc.b 4,0
    dc.b 47,0
    dc.b 'STG 1/4: DOMINANT 7B9 (+0)      '
    dc.b 1,0
    dc.b 'STG 2/4: PHRYGIAN DOMINANT (+0) '
    dc.b 38,7
    dc.b 'STG 3/4: DIMINISHED (WHOLE-HALF)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 69/80: HARMONIC MAJOR      '
    dc.b 4,0
    dc.b 48,0
    dc.b 'STG 1/4: HARMONIC MAJOR (+0)    '
    dc.b 0,0
    dc.b 'STG 2/4: HARMONIC MINOR (+0)    '
    dc.b 15,4
    dc.b 'STG 3/4: FLAMENCO MODE (+4)     '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 70/80: ENIGMATIC MINOR     '
    dc.b 4,0
    dc.b 49,0
    dc.b 'STG 1/4: ENIGMATIC MINOR (+0)   '
    dc.b 37,0
    dc.b 'STG 2/4: DIMINISHED (HALF-WHOLE)'
    dc.b 9,7
    dc.b 'STG 3/4: PERSIAN SCALE (+7)     '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 71/80: COMPOSITE II        '
    dc.b 4,0
    dc.b 50,0
    dc.b 'STG 1/4: COMPOSITE II (+0)      '
    dc.b 39,0
    dc.b 'STG 2/4: AUGMENTED (HEXATONIC) ('
    dc.b 9,7
    dc.b 'STG 3/4: PERSIAN SCALE (+7)     '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 72/80: IONIAN B5           '
    dc.b 4,0
    dc.b 51,0
    dc.b 'STG 1/4: IONIAN B5 (+0)         '
    dc.b 17,0
    dc.b 'STG 2/4: MAJOR (IONIAN) (+0)    '
    dc.b 41,7
    dc.b 'STG 3/4: DOMINANT BEBOP (+7)    '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 73/80: LOCRIAN NATURAL 7   '
    dc.b 4,0
    dc.b 52,0
    dc.b 'STG 1/4: LOCRIAN NATURAL 7 (+0) '
    dc.b 5,0
    dc.b 'STG 2/4: LOCRIAN (+0)           '
    dc.b 9,7
    dc.b 'STG 3/4: PERSIAN SCALE (+7)     '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 74/80: DOMINANT SUS (HEXATO'
    dc.b 4,0
    dc.b 53,0
    dc.b 'STG 1/4: DOMINANT SUS (HEXATONIC'
    dc.b 18,0
    dc.b 'STG 2/4: DORIAN (+0)            '
    dc.b 2,7
    dc.b 'STG 3/4: NATURAL MINOR (AEOLIAN)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 75/80: TRITONE SCALE       '
    dc.b 4,0
    dc.b 54,0
    dc.b 'STG 1/4: TRITONE SCALE (+0)     '
    dc.b 37,0
    dc.b 'STG 2/4: DIMINISHED (HALF-WHOLE)'
    dc.b 38,7
    dc.b 'STG 3/4: DIMINISHED (WHOLE-HALF)'
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 76/80: 8-TONE SPANISH      '
    dc.b 4,0
    dc.b 55,0
    dc.b 'STG 1/4: 8-TONE SPANISH (+0)    '
    dc.b 5,0
    dc.b 'STG 2/4: LOCRIAN (+0)           '
    dc.b 4,5
    dc.b 'STG 3/4: PHRYGIAN (+5)          '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 77/80: MAJOR BEBOP         '
    dc.b 4,0
    dc.b 56,0
    dc.b 'STG 1/4: MAJOR BEBOP (+0)       '
    dc.b 17,0
    dc.b 'STG 2/4: MAJOR (IONIAN) (+0)    '
    dc.b 15,4
    dc.b 'STG 3/4: FLAMENCO MODE (+4)     '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 78/80: MAJOR 7TH ARPEGGIO  '
    dc.b 4,0
    dc.b 57,0
    dc.b 'STG 1/4: MAJOR 7TH ARPEGGIO (+0)'
    dc.b 39,0
    dc.b 'STG 2/4: AUGMENTED (HEXATONIC) ('
    dc.b 17,7
    dc.b 'STG 3/4: MAJOR (IONIAN) (+7)    '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 79/80: MINOR-MAJOR 7TH ARPE'
    dc.b 4,0
    dc.b 58,0
    dc.b 'STG 1/4: MINOR-MAJOR 7TH ARPEGGI'
    dc.b 39,0
    dc.b 'STG 2/4: AUGMENTED (HEXATONIC) ('
    dc.b 1,7
    dc.b 'STG 3/4: PHRYGIAN DOMINANT (+7) '
    dc.b 6,0
    dc.b 'STG 4/4: DIMINISHED 7TH ARPEGGIO'
    dc.b 'TR 80/80: CHROMATIC SCALE     '
    dc.b 4,0
    dc.b 59,0
    dc.b 'STG 1/4: CHROMATIC SCALE (+0)   '
    dc.b 15,0
    dc.b 'STG 2/4: FLAMENCO MODE (+0)     '
    dc.b 15,7
    dc.b 'STG 3/4: FLAMENCO MODE (+7)     '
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
ExtPCMWaveBank:
    org $3FFFF
    dc.b $00

