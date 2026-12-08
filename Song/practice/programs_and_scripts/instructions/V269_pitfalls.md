# Engineering Pitfalls & Hardware Landmines (`12-Tone Torus` / Sega Genesis 68000 + Z80)

> **Purpose:** Hard-won lessons from `v153` through `v269`. Any AI or developer modifying `generate_12_tone_torus-v269-cc0.py` MUST check every rule below before writing code or assembly.

---

## 1. Motorola 68000 Assembly & Alignment Pitfalls

### \u274c Pitfall 1: Missing `even` Before `dc.w` / `dc.l` Data Tables (`AERR` -> `DFFFFE` Freeze)
* **What happened (`v268`):** Adding an odd-length string (`Footer50Tag: dc.b '   [PAL]  '`) placed `ArpSpeedTable` (`$0000DCE3`) and `HarmStepTable` (`$0000DD4D`) at odd ROM addresses because `vasmm68k_mot` does **not** auto-align `dc.w`. Reading a word (`move.w (a0,d0.w),RAM_ARP_TIMER`) triggered 68000 **Vector 3 (`Address Error`)**, pushing 14 bytes onto `SP` while `IntReturn` (`rte`) only popped 6 bytes\u2014corrupting the stack and freezing BlastEm / real hardware at `DFFFFE`.
* **Rule:** Always place `even` before every `dc.w` or `dc.l` label, and run the `vasm -L` odd-address check on every build:
  ```bash
  python3 -c 'import subprocess,os; subprocess.run(["/opt/BIN/vasmm68k_mot","-Fbin","-L","chk.lst","-o","/dev/null","12_tone_torus_v269_wopn.asm"],check=True); txt=open("chk.lst").read().split("Symbols by name:")[1]; words=[l.strip() for l in txt.splitlines() if " A:" in l and int(l.split(" A:")[1].split()[0],16)%2==1 and any(k in l for k in ("Table","Colors","Coords","Tiles","LUT","Bank","Ptrs","Data"))]; assert not words, words; os.remove("chk.lst")'
  ```

### \u274c Pitfall 2: 24-Byte Stride Mismatch in `PatchNames`
* **What happened (`v263`):** `'INST 36: JAPANESE SHAMISEN'` was **26 characters** instead of **24 characters**. Because `DrawScreen` indexes `PatchNames` via `mulu.w #24,d0`, every `.wopn` instrument name after it (`INST 128..255`) shifted by `+2` bytes, displaying 2 trailing characters from the previous instrument at the start of `INST`.
* **Rule:** Every single entry in `PatchNames` (`INST 00..255`) MUST be **exact 24 ASCII characters**. Always pad with spaces and verify `len(entry) == 24`.

### \u274c Pitfall 3: Clobbered CPU Condition Codes (`Z` Flag) Before `beq`/`bne`
* **What happened (`v261` draft):** Branching to `.Lfp0Dispatch` after `cmpi.w #1,RAM_MODE` left the 68000 `Z` flag reflecting the `cmpi.w` result instead of `d0` (`RAM_GTR_WARP`), causing `beq.w .Lfp0RegOK` to fall through into `DRIFT` even when warp was `0`.
* **Rule:** Always execute `tst.w d0` immediately before conditional branches at shared dispatch labels.

### \u274c Pitfall 4: 16-Bit `bsr.w` / `bra.w` Overflow (`+/- 32 KB` Limit)
* **What happened (`v154`):** Adding `cnop 0,$2000` before `PCMWaveBank` pushed `InitVDP`, `DrawScreen`, `DrawSettingsOverlay`, and `HandleSettingsInput` past `+32 KB` from `EntryPoint`/`MainLoop`.
* **Rule:** Always use 32-bit `jsr` (not `bsr.w`) when calling routines across the `PCMWaveBank` boundary.

### \u274c Pitfall 5: Reserved CC0 Slot Count (`FMPatchBank` vs `PatchNames`)
* **Rule:** `INST 128..255` starts at index `128` (`128 * 26` in `FMPatchBank`, `128 * 24` in `PatchNames`). Whenever `N` built-in CC0 patches exist (`currently N = 40` for `INST 00..39`), the reserved padding MUST be `(128 - N) * 26` and `(128 - N) * 24` (`currently 88 * 26` and `88 * 24`).

---

## 2. Z80 DAC Driver & `PCMWaveBank` Pitfalls

### \u274c Pitfall 6: Moving `PCMWaveBank` Across a `$8000` (32 KB) Boundary
* **What happened (`v153`):** `Z80DriverBin` loads only a single 32 KB bank into `$6000` (`$A00F0A/$0F0B`) and indexes wavetables via `ADD HL,DE`. If the 8 KB (`$2000`) `PCMWaveBank` straddles `$008000` or `$010000`, `DE + HL` wraps into Z80 RAM (`$0000`), silencing `[PCM]` permanently after drum hits.
* **Rule:** Keep `cnop 0,$2000` immediately before `PCMWaveBank:` so the 8 KB table never crosses a `$8000` boundary.

### \u274c Pitfall 7: Altering `Z80DriverBin` Instruction Offsets
* **What happened (`v154`):** A relative jump `JR Z,+7` at `$00AD` landed mid-instruction at `$00B4`, derailing Z80 execution into `$8000+` banked ROM.
* **Rule:** `Z80DriverBin` (`$0000..$00B8`, 185 bytes) is cycle-counted (~37.6 kHz). **NEVER** add, remove, or reorder bytes inside `Z80DriverBin`.

### \u274c Pitfall 8: Stale Drum Counter When Turning Drums Off Mid-Hit
* **Rule:** `SyncPCMToZ80` and `.JamOff` must always clear `$A00F04` and `$A00F05` when `RAM_DAC_REM == 0` so turning 808 drums off never leaves a pending drum transfer in Z80 RAM.

---

## 3. Sega Genesis ROM Size & SSF2 Mapper Pitfalls

### \u274c Pitfall 9: Setting `rom_hdr_end = $003FFFFF` (4 MB) Without SSF2 Mapper Init
* **What happened (`v268` album build):** Any ROM header end address `> $001FFFFF` (`2 MB`) activates the Super Street Fighter II (`SSF2`) bank mapper in BlastEm and flashcarts. Without initializing `$A130F3..$A130FF` at boot, upper banks remain unmapped and crash at `DFFFFE`.
* **Rule:**
  * Use `$0007FFFF` (`512 KB`) for `--no-album` builds and `$001FFFFF` (`2 MB` flat linear ROM, zero mapper needed) for album builds up to 2 MB.
  * Only use `> 2 MB` (`4 MB..32 MB`) if `"SEGA SSF"` is placed in the header (`$100`) and `$A130F3..$A130FF` bank registers are initialized in `EntryPoint`.

---

## 4. VDP, Menu & WOPN2 Pitfalls

### \u274c Pitfall 10: VDP Tile `$0070` vs `$0000`
* **What happened (`v264` draft):** Tile `$0070` is a solid purple block (`$0000` is transparent empty tile `0`, `$0020` is ASCII space). Writing `$0070` to clear Plane A cells draws purple squares.

### \u274c Pitfall 11: Settings Overlay Row Count & `DrawSettingsOverlay` Branch Indices
* **Rule:** The Settings Overlay currently has **21 rows (`0..20`)** occupying VDP rows `3..23` (with divider on Row `24`, P1/P2 monitor on Row `25`, and bottom border on Row `26` inside the 28-row NTSC screen). Adding a row requires updating:
  1. Wrap limits in `HandleSettingsInput` (`#20` and `#21`)
  2. Every `cmpi.w #N,d0` / `cmpi.w #N,d6` row index in `HandleSettingsInput` and `DrawSettingsOverlay`
  3. `MenuLabels` (exact 14 bytes per label) and `Val*Names` (exact 13 bytes per value)

### \u274c Pitfall 12: WOPN2 Operator & Envelope Layout
* **Rule:** In `libOPNMIDI` (`wopn_file.c`), `inst[35]` is `fbalg` (`$B0`), `inst[36]` is `lfosens` (`$B4`), and `inst[37 + i*7]` stores operators in native YM2612 order (`Op1, Op3, Op2, Op4`) with `SL/RR` (`$80`) at byte `4` and `D2R` (`$70`) at byte `5` \u2014 requiring `(0,1,2,3,5,4)` register mapping for normal GM/XG playback (`WopnWarpBank` and `WopnAlienBank` intentionally preserve legacy `v249` `MYST` and `v257` `ALIEN` layouts).

### \u274c Pitfall 13: Never Modify PDF/Book Code Above `# === BEGIN SEGA GENESIS`
* **Rule:** Always read the previous version script **read-only**, generate a new versioned file via a standalone `make_vXXX.py` script, and run `run_exhaustive_tests_v269.py` (`63/63 PASS`) before considering any change complete.
