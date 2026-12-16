# HANDOFF: `generate_12_tone_torus-v399-cc0.py` (v399 Baseline -> v400+ Roadmap)

## 1. Current Verified Baseline (`v399`)
- **Active Unified Generator:** `generate_12_tone_torus-v399-cc0.py` (Python 3.9+ on Devuan Linux, built from `v398` via `make_v399.py`).
- **Assembler:** `/opt/BIN/vasmm68k_mot -Fbin -o <out.bin> <in.asm>`
- **Verifier:** `verify_rom.py` (validates `LINEAR`, `STD-SSF2`, and `EXP-8BIT-SSF2` headers at `$0001A3`, `Z80DriverBin` SHA-256 `1807f3dfd530`, and Bank-0 `PCMWaveBank` alignment `$002000 < $008000`).
- **Build Scripts:**
  - `build_exp_ssf2.sh` (runs byte-for-byte SHA-256 parity check `v398 == v399` on `6.94 MiB` & `31.94 MiB` before building experimental `> 32 MiB` ROMs)
  - `build_x3_ssf2.sh`, `build_full_ssf2.sh`, `build_pro32_ssf2.sh`, `build_all_v398.sh` (pass `399` as `$1`, e.g. `./build_pro32_ssf2.sh 399`)
- **Archived `128M` Build:** `archive399_exp128.tar.zst` (`7.2 MiB`, verified with `zstd -t`).

## 2. What Changed in `v399` (Opt-In Experimental 8-Bit SSF2: `47.94`\u2013`128 MiB`)
- **Zero Impact on Standard Builds (`0.25`\u2013`32 MiB`):**
  - `HAS_EXP_32BIT_SSF2` evaluates to `0` whenever `_end_addr  ; [EXP-SSF2-v399]` inside `ifne HAS_EXP_32BIT_SSF2 ... else ... endc` so standard `<= 32 MiB` builds skip it completely.
  - Note on stock BlastEm: `127.94 MiB` boots cleanly at `60.1 fps`, though stock BlastEm masks `$A130FF` writes to 6 bits (`& $3F`, first `32 MiB`); full `> 32 MiB` page access requires an unmasked 8-bit `$A130Fx` emulator/core.

## 3. Hard Invariants (DO NOT BREAK IN `v400+`)
1. **Z80 Audio Baseline (`v155` Parity):** `Z80DriverBin` (`$0000..$00B8`, 185 bytes, SHA-256 `1807f3dfd530`) is cycle-counted (~37.6 kHz). NEVER alter its byte count or instructions.
2. **Bank-0 Contiguous Audio (`< $008000`):** `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (`WAV 00..16`, `17,408 B`) MUST remain contiguous below `$008000` ahead of `PCMWaveNames` and `FMPatchBank`.
3. **Z80 SRAM Wave Staging (`$A00B00..$A00EFF`):** `WAV 017+` copy into Z80 SRAM once per wave change (`RAM_PCM_LOADED_WAV` `$FF02C4` / `RAM_PCM_LOADED_L` `$FF02CA`) and write `$FF` to `$A00F0B` so returning to `WAV 00..16` restores `PCMWaveBank`.
4. **Assembler Alignment Rule:** Inside `org $000200`, ALWAYS use `dcb.b ((*+$7FFF)&~$7FFF)-*,$00`\u2014NEVER `cnop 0,$8000` or `cnop 0,$2000` (which shifts `org $000200` in `vasm`).
5. **PDF/Book Compendium Parity (`v398` Baseline):** All code above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` must remain byte-for-byte identical to `generate_12_tone_torus-v398-cc0.py` unless explicitly requested.
6. **Patcher Delivery Style:** Always deliver standalone Python 3.9+ patch scripts (`make_v400.py`, etc.) in fenced code blocks under ~100 lines per box for easy `nedit` copy/paste, and NEVER run `vasm` inside the patcher script itself.
## 4. Planned Next-Session Features (`v400+` Roadmap)
1. **Optional SSF2 Slot 6 (`$A130FD`) FM Patch Banking (`HAS_SSF2_FM_BANK`):**
   - Strictly opt-in (`0` on all standard builds so `<= 32 MiB` stays 100% byte-for-byte identical to `v398`/`v399`).
   - Pages `FMPatchBank` + `PatchNames` (`INST 512+`) through SSF2 **Slot 6 (`$A130FD` -> `$300000`\u2013`$37FFFF`, `512 KiB` window)** using 32-bit patch indices (`RAM_INST_IDX_L`, `RAM_GTR_INST_L`, `RAM_PNO_INST_L`) so `.tfi`/`.wopn` collections can exceed `32,256` unique patches without touching Bank 0 (`< $008000` drums/WAV `00..16`) or Slot 7 (`ExtPCMWaveBank` at `$380000`+).
2. **Opt-In `XTE_EXPERIMENTAL` Mapper (`> 128 MiB`, up to `32 Gigabit` / `4 GiB` 13-bit & `32 GiB` 16-bit):**
   - **Important Warning:** NOT supported on real Sega Genesis hardware, flashcarts, or stock emulators\u2014strictly an opt-in sandbox (`HAS_XTE_EXP_MAPPER`, `0` by default) for 64-bit Linux + source-patched BlastEm / Genesis Plus GX experimentation.
   - Uses a 16-bit word page latch (`move.w d2,$A130FE` or `$400000`) to address `8,192` pages (`4 GiB` / `32 Gigabit`, 32-bit x86 Linux kernel address ceiling) up to `65,536` pages (`32 GiB` / `256 Gigabit`).
   - Every added assembly line must prefix its comment with `;XTE_EXPERIMENTAL <desc> ; [XTE-SSF2-v400]`.
3. **Future Backlog \u2014 Embedded `play_mid`-Quality MIDI Streamer (`--midi-tracks`):**
   - Keep `album_tracks_v39.py` intact for backward compatibility while optionally compiling raw `.mid` delta-tick byte streams (`$90`/`$80`/`$C0`/`$B0`/`$E0`) into SSF2 pages and feeding them straight into `ProcessMIDIByte` (`GM MULTI`) on VBlank.
## 5. Exact Gating & Implementation Blueprint for `v400+` (`make_v400.py`)
Both features are **strictly opt-in** and must leave every existing build (`0.25`\u2013`32 MiB` standard AND `47.94`\u2013`128 MiB` `HAS_EXP_32BIT_SSF2`) **100% byte-for-byte identical** when their flags are off.

### A. Optional SSF2 Slot 6 (`$A130FD`) FM Patch Banking (`HAS_SSF2_FM_BANK`)
- **Trigger Condition (Python):** Enable ONLY when `_use_ssf2` is True AND explicit opt-in flag `--ssf2-fm-bank` (or `_tfi_total_cnt > 32256`) is active. Otherwise `HAS_SSF2_FM_BANK equ 0`.
- **Conditional Assembly Gating:** Wrap every added line in `ifne HAS_SSF2_FM_BANK ... else ... endc`, keeping the `else` branch verbatim from `v399` and prefixing every new ASM comment with `;OPT-FM-BANK <desc> ; [FM-SSF2-v400]`.
- **Memory & Mapper Layout (`$300000`\u2013`$37FFFF`, `512 KiB` Slot 6):**
  - Keep `INST 00..511` (`CC0 0..39` + `WOPN 128..255` + `WopnWarpBank`/`WopnAlienBank`) pinned in Bank 0/1 linear space so existing `0..511` paths never bank-switch.
  - Place `ExtFMPatchBank` (`26 B`/patch) + `ExtPatchNames` (`28 B`/patch) on dedicated SSF2 pages mapped on-demand into **Slot 6 (`$A130FD` -> `$300000`\u2013`$37FFFF`)** (`9,481` patches × `54 B` per `512 KiB` page).
  - Allocate 32-bit Work RAM mirrors starting at `$FF02CE` (`RAM_INST_IDX_L`, `RAM_GTR_INST_L`, `RAM_PNO_INST_L`) and use pure 68000 32-bit shifts (`(idx << 5) - (idx << 2)` for `× 28`, `(idx << 4) + (idx << 3) + (idx << 1)` for `× 26`) in `LoadFMPatch0`, `LoadFMPatch1`, `DrawScreen`, and `DrawInstPage4Overlay`.
  - **Drum Safety:** Never write to `$A130FF` (Slot 7) or touch Bank 0 (`< $008000`), keeping Z80 drums and `WAV 00..16` 100% isolated.

### B. Opt-In `XTE_EXPERIMENTAL` 16-Bit Page Mapper (`> 128 MiB`, `4 GiB` / `32 GiB`)
- **Trigger Condition (Python):** Enable ONLY when explicit `--xte-experimental` flag is passed AND `--max-rom-mb` is `> 128.0` (e.g., `256`, `512`, `1024`, `2048`, `4096` [`32 Gigabit`], up to `32768` [`32 GiB`]). Otherwise `HAS_XTE_EXP_MAPPER equ 0`.
- **Mandatory Comment Tag:** Every added assembly line MUST prefix its comment with `;XTE_EXPERIMENTAL <desc> ; [XTE-SSF2-v400]`, and `ifne HAS_XTE_EXP_MAPPER ... else ... endc` must leave the `else` branch (`v399`) completely untouched.
- **Hardware / Emulator Contract:**
  - Not valid on real consoles, flashcarts, or stock emulators.
  - Uses a 16-bit word page write (`move.w d2,$A130FE` or `$400000`) to select `512 KiB` pages `7..8191` (`4 GiB` / `32 Gigabit`) or `7..65535` (`32 GiB`) into Slot 7 (`$380000`\u2013`$3FFFFF`), paired with a matching C patch in a custom source-built BlastEm / Genesis Plus GX binary.
  - Note: Generating `> 128 MiB` `.asm` text files requires streaming/writing binary chunks or a 64-bit Linux host with sufficient RAM/disk (`4 GiB` ROM = `4,294,967,296` bytes).
## 6. Custom Open-Source Emulator Patch Guide (BlastEm & Genesis Plus GX)
*Note: Build custom emulator binaries under `/opt/BIN/blastem-xte` (or local `./blastem-xte`) so stock `/usr/bin/blastem` stays untouched.*

### A. BlastEm (C Source \u2014 `romdb.c` / `mem.c` / `m68k_core`)
1. **ROM Load Size Cap (`romdb.c` / `blastem.c`):**
   - Stock BlastEm caps `load_rom()` / `MAX_ROM_SIZE` (`32 MiB` / `0x2000000`) and allocates ROM buffers with `malloc`/`fread`.
   - On 64-bit Devuan Linux, raise `MAX_ROM_SIZE` (e.g., `0x100000000ULL` for `4 GiB` / `32 Gigabit`) or switch `load_rom()` to `mmap(..., PROT_READ, MAP_PRIVATE, fd, 0)` so multi-hundred-MiB / `4 GiB` ROMs map instantaneously with zero RAM duplication.
2. **8-Bit SSF2 (`128 MiB`) vs. `XTE_EXPERIMENTAL` 16-Bit Latch (`4 GiB`\u2013`32 GiB`):**
   - In BlastEm's SSF2 write handler (`ssf2_write_b` in `romdb.c`), stock BlastEm masks the written byte:
     `uint32_t bank = value & 0x3F;` (`64 pages × 512 KiB = 32 MiB`).
   - **For `v399` `128 MiB` (`HAS_EXP_32BIT_SSF2`):** Change `& 0x3F` to `& 0xFF` (`256 pages × 512 KiB = 128 MiB`) and ensure `rom_size` is padded/checked against `(bank + 1) * 0x80000`.
   - **For `v400` `XTE_EXPERIMENTAL` (`> 128 MiB`):** Add a 16-bit word write handler `ssf2_write_w` on `$A130FE` (Slot 7 word latch, `move.w d2,$A130FE`) computing `uint64_t offset = ((uint64_t)value) << 19;` (`value * 512 KiB`) into the `mmap`'d ROM pointer for `$380000`\u2013`$3FFFFF`.

### B. Genesis Plus GX (C Source \u2014 `core/cart_hw/ssf2.c` & `core/loadrom.c`)
1. **ROM Buffer Limit (`core/loadrom.c`):**
   - Increase `MAXROMSIZE` from `32 * 1024 * 1024` (`0x2000000`) to `0x100000000ULL` (64-bit `size_t` / `mmap` pointer) when detecting `"SEGA SSF        "` at `$0100`.
2. **Mapper Register (`core/cart_hw/ssf2.c`):**
   - In `ssf2_mapper_w(uint32 address, uint32 data)`, stock code uses `uint8 page = data & 0x3F;` (`page << 19`).
   - Change `& 0x3F` to `& 0xFF` for `128 MiB` 8-bit SSF2, and add a 16-bit word write hook on `$A130FE` (`uint64 offset = ((uint64)(data & 0xFFFF)) << 19;`) for `XTE_EXPERIMENTAL` (`4 GiB` / `32 GiB`).

### C. Exact BlastEm C Patch Reference (`romdb.c` & `blastem.c`)

1. **Raise `MAX_ROM_SIZE` / Use 64-Bit `size_t` in `blastem.c` (`load_rom`):**
```c
// In blastem.c: allow > 32 MiB SSF2 / XTE_EXPERIMENTAL ROMs (up to 4 GiB / 32 GiB on 64-bit Linux)
#ifndef MAX_ROM_SIZE
#define MAX_ROM_SIZE 0x800000000ULL /* 32 GiB ceiling (covers 128 MiB 8-bit SSF2 & 4 GiB 32-Gbit XTE) */
#endif
// Ensure rom_size is size_t (64-bit) rather than uint32_t when reading > 2 GiB files:
// fseeko(f, 0, SEEK_END); size_t filesize = (size_t)ftello(f); fseeko(f, 0, SEEK_SET);
```

2. **8-Bit SSF2 (`128 MiB`) + `XTE_EXPERIMENTAL` 16-Bit Word Latch (`$A130FE`) in `romdb.c`:**
```c
/* Stock BlastEm romdb.c masks SSF2 page writes to 6 bits (32 MiB):
   uint32_t offset = (value & 0x3F) << 19;
   Replace ssf2_write_b and add ssf2_write_w for Slot 7 (\$380000-\$3FFFFF): */

static void *ssf2_write_b(uint32_t address, void *context, uint8_t value)
{
    m68k_context *m68k = context;
    uint32_t slot = (address & 0x0F) >> 1; /* A130F1..A130FF -> slots 0..7 */
    if (slot == 0) return context;
    /* 8-bit SSF2: full 0..255 pages (128 MiB) instead of 6-bit (value & 0x3F) */
    uint64_t offset = ((uint64_t)value) << 19;
    genesis_context *gen = m68k->system;
    if (offset + 0x80000ULL <= gen->header.rom_size) {
        m68k->mem_pointers[slot] = (uint16_t *)((uint8_t *)gen->cart + offset);
        m68k_invalidate_code_range(m68k, slot * 0x80000, (slot + 1) * 0x80000);
    }
    return context;
}

static void *ssf2_write_w(uint32_t address, void *context, uint16_t value)
{
    m68k_context *m68k = context;
    /* XTE_EXPERIMENTAL: 16-bit word write to \$A130FE maps Slot 7 (\$380000-\$3FFFFF) up to 32 GiB */
    if ((address & 0x0E) == 0x0E) {
        uint64_t offset = ((uint64_t)value) << 19; /* value * 512 KiB (0..65535 -> 32 GiB) */
        genesis_context *gen = m68k->system;
        if (offset + 0x80000ULL <= gen->header.rom_size) {
            m68k->mem_pointers[7] = (uint16_t *)((uint8_t *)gen->cart + offset);
            m68k_invalidate_code_range(m68k, 0x380000, 0x400000);
        }
        return context;
    }
    return ssf2_write_b(address | 1, context, (uint8_t)value);
}
```
*(Register `ssf2_write_w` alongside `ssf2_write_b` on `$A130F0`\u2013`$A130FF` in `romdb.c`'s SSF2 `memmap_chunk` entry, and install the compiled binary to `/opt/BIN/blastem-xte` so `/usr/bin/blastem` remains 100% stock.)*

