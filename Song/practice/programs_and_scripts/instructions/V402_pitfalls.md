# 12-Tone Torus & M68K Free The Software \u2014 Engineering Pitfalls & Lessons Learned (`v391`\u2013`v402`)

A field guide to the hardware, assembler, banking, and workflow traps we hit while scaling from a `512 KiB` flat ROM to a `4 GiB+` cartridge-banked Genesis workstation\u2014and how each one was permanently solved.

---

## 1. Sega Genesis Hardware, Z80 & SSF2 Banking Pitfalls

1. **Duplicate `.SbExtWave:` Branches (`<=32 MiB` vs `>32 MiB`) Playing FM Data as PCM Audio (`v401` -> `v402`):**
   * *The Trap:* In `v399`, `.SbExtWave:` was split into two separate `HAS_SSF2` paths (`HAS_EXP_32BIT_SSF2 == 1` for `>32 MiB` and `HAS_EXP_32BIT_SSF2 == 0` for `<=32 MiB`). In `v401`, adding `FM32_PAGE_CNT` only to the `>32 MiB` path left `<=32 MiB` builds (`6.94 MiB` X3 and `10 MiB` `fm_auto`) mapping Slot 7 (`$A130FF`) to Page `7` (Slot 6 FM patch bytes) instead of Page `7 + FM32_PAGE_CNT` (`Page 11`, `ExtPCMWaveBank`), causing `AKWF` PCM waves to buzz loudly.
   * *The Rule:* Any change to Slot 7 page resolution MUST be applied identically to **both** `HAS_EXP_32BIT_SSF2 == 1` and `HAS_EXP_32BIT_SSF2 == 0` paths inside `.SbExtWave:`.

2. **Z80 `$A00F0B` Bank Cache Staleness After Staging `WAV 017+` Into `$A00B00` (`v396` -> `v398`):**
   * *The Trap:* `.SbExtWave` pointed Z80 `$0F0C/$0F0D` at `$0B00` (Z80 SRAM) without invalidating `$A00F0B` (which still held `$00` for Bank 0). Switching back to built-in `WAV 00..16` hit `.SbBankKeep` (`$00 == $00`), leaving `$0F0C/$0F0D` stuck in Z80 SRAM instead of restoring `PCMWaveBank`.
   * *The Rule:* Any routine that modifies `$A00F0C/$0F0D` directly MUST write `$FF` to `$A00F0B` so `.SbSetBaseAddr` always restores ROM bank pointers.

3. **Per-Sample Z80 `$6000` Bank Thrashing vs Z80 SRAM Staging (`v396`):**
   * *The Trap:* Switching the Z80 `$6000` bank register mid-playback between Bank 0 drums (`DACKickPCM`/`DACSnarePCM`) and SSF2 `ExtPCMWaveBank` (`$380000+`) caused timing jitter and clicks.
   * *The Rule:* Stage the active `1,024`-byte `WAV 017+` waveform into free Z80 SRAM (`$A00B00..$A00EFF`, byte-wide writes only!) once on wave change (`RAM_PCM_LOADED_WAV` at `$FF02C4`), keeping `Z80DriverBin` (`$0000..$00B8`, `Z80=1807f3dfd530`) and `PCMWaveBank` (`$002000`) 100% untouched.

4. **Using `cnop 0,$8000` in `vasm` Shifting `ORG $000200` (`v396`):**
   * *The Trap:* `cnop 0,$8000` inside Bank 0 caused `vasm` alignment padding to shift pinned Z80 audio symbols (`PCMWaveBank=$002000`).
   * *The Rule:* Use explicit `dcb.b ((*+$7FFF)&~$7FFF)-*,$00` padding instead of `cnop` when aligning `32 KiB` boundaries.

5. **16-Bit Signed Index Wrap (`>= 32,768` / Bit 15 Set) on Large Patch Banks (`v400`+):**
   * *The Trap:* Once FM libraries exceed `32,768` (`$8000`) patches, any 68000 `ext.l` or `muls.w` treats the 16-bit index as negative, causing out-of-bounds reads or wrong octave/pitch offsets (e.g., the deferred `Chor` first-note low harmony bug at `INST >= 32,000`).
   * *The Rule:* Always zero-extend (`andi.l #$FFFF,d0`) and use unsigned `mulu.w` / 32-bit shifts (`lsl.l`) on patch and wave indices.

## 2. Flashcart, ROM Ceiling & Assembler Pitfalls

1. **Mega EverDrive X3 `7 MiB` (`$006EFFFF`) Hard Ceiling vs `8 MiB` (`$007FFFFF`):**
   * *The Trap:* Padding an X3 ROM to a full `7.00` or `8.00 MiB` breaks loading on the Mega EverDrive X3 (`7 MiB` max ROM size, with top `64 KiB` reserved -> `$006EFFFF` = `6.94 MiB`).
   * *The Rule:* Always keep `--max-rom-mb 6.94` (`$006EFFFF`) as the default CLI ceiling (giving `6` full `512 KiB` SSF2 pages: `Pages 7..12`, `$380000`\u2013`$67FFFF`). Never exceed `6.94 MiB` for X3 builds.

2. **Why `6.94 MiB` X3 Holds `3,072` `AKWF` Waves (`WAV 3088`) While `AKWF_violin` Needs `8.00 MiB+`:**
   * *The Trap:* `AKWF.zip` (`4,353` waves, `4,457,472` bytes = `4.25 MiB`) sorts alphabetically, placing `AKWF_violin` near wave `#4,100\u20134,353`. Without `--max-pcm-waves 28000`, the CLI defaults to `2,048` waves (`WAV 2064: ALTO SAX`); with `--max-pcm-waves 28000`, `6.94 MiB` X3 fits `3,072` waves (`WAV 3088`), while `8.00 MiB` (`complete_auto`) and `31.94 MiB` (`pro32`) fit all `4,353` waves past `AKWF_violin`.

3. **32-Bit `vasm` & Genesis ROM Header `$FFFEFFFF` (`4 GiB - 64 KiB`) Ceiling (`v401`):**
   * *The Trap:* A 16-bit XTE page index (`$A130FC`/`$A130FE`) addresses `32 GiB` (`65,536` pages), but both the Sega Genesis header's `ROM End` longword (`$0001A4`) and `/opt/BIN/vasmm68k_mot -Fbin` cap a single assembled `.bin` at `$FFFEFFFF` (`4,095.94 MiB`, `8,192` pages).
   * *The Rule:* Cap single-pass `vasm` builds at `4095.94` (`$FFFEFFFF`), and handle `>4 GiB` (`32 GiB` / `2 TiB`) via a post-`vasm` sidecar appender (`--xte-sidecar`) unless testing raw 64-bit `.asm` output (`--vasm-insanity`).

4. **Ungated Experimental Features Breaking Stock Emulators & Flashcarts:**
   * *The Trap:* Stock emulators (stock BlastEm, Genesis Plus GX) and current flashcarts only support 8-bit SSF2 (`$A130F3`\u2013`$A130FF`, `<= 128 MiB`). Emitting 16-bit `$A130FC`/`$A130FE` word writes unconditionally would break normal builds.
   * *The Rule:* Gate all experimental mapper instructions strictly behind `ifne HAS_XTE_EXPERIMENTAL` (`0` by default) so `vasm` omits every single byte unless `--xte-experimental` or `--max-rom-mb > 128` is explicitly passed.

---

## 3. Tooling & AI Collaboration Pitfalls

1. **String Anchor Spacing & Missing Equates in `make_v*.py` Patchers:**
   * *The Trap:* Exact string replacements against a `~986 KB` Python file fail immediately on extra alignment spaces (e.g., `0}        ;EXPERIMENTAL`) or missing assembly `equ` constants (`FM32_PAGE_CNT` causing `vasm error 3007`).
   * *The Rule:* Always assert `text.count(old) == 1` in `make_v*.py`, verify every new assembly symbol has a matching `equ` definition, and run `assert code.split("# === BEGIN SEGA GENESIS")[0] == v398_pdf_part` before writing output.

2. **Context Size Limits on `~986 KB` Generator Files & Terminal Pasting:**
   * *The Trap:* Uploading or loading the entire `~986 KB` `generate_12_tone_torus-v*.py` file late in a long chat session can exceed single-turn context limits, and `cat << 'EOF'` commands pasted into `nedit` leave a trailing `EOF` syntax error.
   * *The Rule:* Extract targeted slices with `grep -n -C 25` or `sed -n 'START,ENDp'` when sharing code from the generator, and always format code blocks as clean `<= 90`-line boxes ready for direct `nedit` paste (no `cat << 'EOF'` wrappers).


