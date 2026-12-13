## 3. KEY WORK RAM EQUATES & RECENT CHANGES (`v340`\u2013`v347`)
* **`$FF0214` (`RAM_ROOT_STEP`):** Page 3 ID `37` (`0=DEFAULT 6/1`, `1=BOTH 1-STEP`, `2=BOTH 6-KEY`, `3=BOTH FIFTHS`, `4=BOTH FOURTHS`).
* **`$FF0216` (`RAM_PORT1_MODE`):** Page 3 ID `39` (`0=AUTO TAP`, `1=STANDARD`, `2=TEAM PLAYER`).
* **`$FF021A` (`RAM_LINK_SRC`):** Page 3 ID `40` (`0=MIDI ONLY`, `1=ALL(MIDI+PAD)`, `2=PAD ONLY`).
* **`$FF021C` (`RAM_MANDOLIN_XYZ`):** Secret Page 2 Row 23 ID `41` (`0=[ ]`, `1=[*] 30Hz`, `2=[+] 15Hz`, `3=[-] 10Hz` Pad 2 X-Y-Z tremolo).
* **`$FF0220` (`RAM_LINK_ROLE`):** Page 3 ID `38` (`0=OFF SOLO`, `1=MASTER TX`, `2=MASTER UNISON`, `3=SLAVE RX`), 64B TX/RX FIFOs at `$FF0222..$FF02AD`.
* **`$FF02BA` (`RAM_EXP_LINK_ON`):** Page 3 ID `42` (`EXP PORT LINK:` \u2014 `0=OFF (DEFAULT)`, `1=LATCH $400000` with `$400002` open-bus `$FF` guard `(stat & $81) == $01`, `2=BUS HOLD (YM)` mirroring `$A04000..$A04003` -> `$404000..$404003` in `MASTER UNISON` and halting Slave on `stop #$2700`).
* **`$FF02BC` (`RAM_A_UD_MODE`):** Hidden flag (`0=±10 PATCHES` default, `1=OFF`). Implemented in `.AChkU`/`.AChkD` (`v346`), isolated from `P1 A/B/C = 3 NOTES (-3)`.
* **Joypad Overflow Fix (`v347`):** `ForwardJoypadLink` counts held bits in `d7` (`.FjlCntLp`) and only overflows to Slave in `MASTER (TX)` when `popcount >= 4`. *(Archival note in ASM: `v334` checked `cmpi.w #3,d6` by button index instead of popcount, which routed Pad 2 + P1 A/B/C to Slave while keeping Pad 1 X/Y/Z local\u2014available if a Split-Pad mode is ever wanted.)*

---

## 4. BUILD & VERIFICATION COMMANDS
```bash
# Assemble 512 KB Scale-Only ROM
python3 generate_12_tone_torus-v347-cc0.py --no-album --genesis-asm 12_tone_torus_v347.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v347.bin 12_tone_torus_v347.asm

# Assemble 4 MB Full Album + WOPN2 GM/XG Bank ROM
python3 generate_12_tone_torus-v347-cc0.py --use-wopn --genesis-asm 12_tone_torus_v347_wopn.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v347_wopn.bin 12_tone_torus_v347_wopn.asm

# Assemble 32 KB Expansion Port Slave Stub ROM
python3 generate_12_tone_torus-v347-cc0.py --slave-stub-asm slave_stub_v347.asm
/opt/BIN/vasmm68k_mot -Fbin -o slave_stub_v347.bin slave_stub_v347.asm

# Verify Z80 SHA256 & 8KB PCMWaveBank Alignment
python3 verify_rom.py 12_tone_torus_v347.bin 12_tone_torus_v347_album.bin 12_tone_torus_v347_wopn.bin 12_tone_torus_v347_noalbum_wopn.bin
```

---

## 5. PLANNED NEXT FEATURES (BACKLOG)
1. **Multi-Bank External FM Patch Loader (`v348`):** Extend `FMPatchBank` + `PatchNames` beyond slot `255` (up to `2048` or `4096` patches; 50 bytes/patch = ~100\u2013200 KB in 4 MB ROM) with build-time parsers for `.opm` (VOPM / Project 2612 `@:N` packs, translating YM2151 OPM to YM2612 OPN), `.fui` (Furnace FM blocks), `.tfi` (42B), `.dmp` (51B), `.vgi` (43B), and `.wopn` swaps, plus fast bank-jump browsing (`A + Up/Down` ±64 or Page 1 `FM BANK` selector).
2. **Project `README.md`:** Comprehensive documentation covering all 42 settings across Pages 1\u20133, `./start_dual_genesis_studio.py`, `.wopn`/`.scl` customization, and Expansion Port hardware options (`--slave-stub-asm`).
3. **Optional Split-Pad Dual-Genesis Mode:** Expose the `d6 >= 3` routing in `ForwardJoypadLink` as a `LINK SOURCE` option (`PAD 2 -> SLAVE`).
