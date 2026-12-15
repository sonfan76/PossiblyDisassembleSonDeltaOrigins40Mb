# HANDOFF: 12-Tone Torus & M68K Free the Software Compendium / Genesis ROM (`v398`)

**Dedicated in memory of Mircea Kitsune & Michael Jackson \u2014 CC0 1.0 Universal Public Domain**  
**Current Unified Baseline:** `generate_12_tone_torus-v398-cc0.py`  
**Golden Audio Reference:** `generate_12_tone_torus-v155-cc0.py` (`Z80DriverBin` SHA-256 `1807f3dfd530`)  
**Previous PDF Baseline (Superseded):** `generate_12_tone_torus-v271-cc0.py`

---

## 1. Current Baseline Status (`v398`)

`generate_12_tone_torus-v398-cc0.py` is the **unified invariant baseline** for both the **WeasyPrint PDF/Book Compendium** and the **Sega Genesis / Mega Drive 68000 ROM Generator**.

### Verified Capabilities in `v398`
1. **All Linear ROM Tiers (`256 KB` \u2013 `4 MB` / `$0003FFFF` \u2013 `$003FFFFF`):**
   - Uses standard `"SEGA MEGA DRIVE "` header (`HAS_SSF2 = 0`).
   - Verified at `0.25 MiB` (`256 KB`), `0.50 MiB` (`512 KB`), `1.00 MiB`, `1.25 MiB`, `2.00 MiB` (SuperWOPN + TFI), and `4.00 MiB` (SuperWOPN + TFI + `2,048` AKWF waves).
2. **All SSF2 Bank-Switched Mega-ROM Tiers (`6 MB` \u2013 `32 MB` / `$005FFFFF` \u2013 `$01FFFFFF`):**
   - Automatically switches header at `$000100` to `"SEGA SSF        "` (`HAS_SSF2 = 1`) whenever `_total_est > 0x00400000` (`> 4 MiB`) and `_cap_end > 0x00400000`.
   - Initializes SSF2 mapper registers `$A130F3`\u2013`$A130FF` at boot (`Slots 1..6` pinned to `Pages 1..6` for `$000000`\u2013`$37FFFF`, `Slot 7` `$380000`\u2013`$3FFFFF` dynamically bank-switched via `$A130FF` across `Pages 7..63`).
   - Supports Mega EverDrive X3 save-safe ceiling (`--max-rom-mb 6.94` -> `$006EFFFF`) and Mega EverDrive Pro / X7 / BlastEm (`--max-rom-mb 31.94` -> `$01FEFFFF` or `32` -> `$01FFFFFF`).
   - Auto-sizes SSF2 ROMs to the smallest `512 KiB` page needed by default (`~8.0\u20138.5 MiB` for the entire unfiltered `AKWF.zip` + SuperWOPN + TFI + Album), with opt-in `--pad-to-max-rom` for full-ceiling boundary testing.
3. **Musical AKWF Wavetable Engine (`v395` + `v396` + `v398`):**
   - DC-offset removal (`x - mean`), `cycles = 4` pitch lock (`n <= 2048` covering `600`, `1024`, and `2048`-sample AKWF files), fundamental reinforcement, and subtle 4-cycle PPG/Fairlight chorus phase evolution (`--raw-pcm` opt-in preserves raw static single-cycle loops).
   - External `WAV 017+` waves are staged by the 68000 into free Z80 SRAM (`$A00B00..$A00EFF`, cached per wave change via `RAM_PCM_LOADED_WAV` `$FF02C4`) so Z80 never performs `$6000` ROM bank switches during `[PCM]` + 808 drum playback.
4. **PDF / Book Compendium (`v397` -> `v398`):**
   - 100% parity with `v271` when `--piano-uniform-off` is omitted (`none`).
   - New `--piano-uniform-off {none,interior,all,back}` CLI option colors inactive black keys on piano strips identically to inactive white keys for easier visual scale reading.

---

## 2. CRITICAL PITFALLS & LESSONS LEARNED (READ BEFORE TOUCHING ANYTHING)

Every pitfall below was hit during development (`v390`\u2013`v398`) and verified on real binaries in `vasmm68k_mot` and BlastEm. **Do NOT re-introduce any of these patterns.**

### Pitfall 1: NEVER Insert Variable-Length Tables Above `PCMWaveBank` (`v391` -> `v392` Fix)
- **What Happened:** When `--pcm-waves AKWF.zip` loaded `2,048` waves, `PCMWaveNames` (`2,065 * 28 = 57,820` bytes) sat *between* `DACSnarePCM` and `PCMWaveBank` (`WAV 00..16`, `17 KB`), shoving `PCMWaveBank` up to `$012000` (Bank 2) while `DACKickPCM` + `DACSnarePCM` sat in Bank 0 (`< $008000`). This caused Z80 `$6000` bank contention during simultaneous drums + `[HARM]`/`[PCM]` on `4 MB+` builds.
- **The Rule:** `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (`WAV 00..16`, `19 KB` total) **MUST** remain contiguously in Bank 0 (`< $008000`, currently at `$003Axx..$007Fxx`). `PCMWaveNames` MUST stay **after** `PCMWaveBank` (where 32-bit `adda.l` handles any table size).

### Pitfall 2: NEVER Use `cnop 0,$8000` (or `cnop 0,$2000`) Inside `org $000200` (`v395` -> `v396` Fix)
- **What Happened:** Emitting `cnop 0,$8000` before `ExtPCMWaveBank` caused `vasmm68k_mot` to promote the alignment of the **entire parent `org $000200` section** to `32,768` bytes (`org0003:200(acrwx32768)`), inserting `32 KB` of padding at `$000200` and shoving `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` across `$008000` whenever even **1** external `.wav` file was compiled in!
- **Note on `vasm` Syntax:** `vasmm68k_mot` also rejects `org (*+$7FFF)&~$7FFF` (`error 31: expression must be constant`).
- **The Rule:** Always use constant-relative `dcb.b ((*+$7FFF)&~$7FFF)-*,$00` for 32 KB alignment inside `org $000200`. It pads only at the end of the section without altering `org $000200` alignment (`acrwx2`).

### Pitfall 3: Z80 `$6000` Bank Switching Cannot Directly Address `> 4 MB` & Chokes When Mixed With Bank 0 Drums (`v396` Fix)
- **What Happened:**
  1. On Mega Drive hardware, Z80 `$6000` has 9 bits (`A23..A15`), where `A22`/`A23` map to 68000 I/O and Work RAM\u2014not cartridge ROM above `4 MB` (`$3FFFFF`). SSF2 uses `$A130FF` to map 512 KiB pages `7..63` into Slot 7 (`$380000`\u2013`$3FFFFF`), which Z80 *can* reach via `$6000`.
  2. However, when `[PCM]` (`$0F00 == 1`) played an external `AKWF` wave (`$380000+`) simultaneously with an 808 drum (`$0F04 > 0` in Bank 0), `Z80DriverBin` had to flip `$6000` back and forth 18 times per sample (`676,800` bank writes/sec), choking the Z80 loop and causing drums to drop out or crunch.
- **The Rule:** Keep `Z80DriverBin` (`$0000..$00B8`, SHA-256 `1807f3dfd530`) 100% untouched. In `.SbExtWave`, the 68000 copies the active `1,024`-byte `WAV 017+` wavetable into unused Z80 SRAM (`$A00B00..$A00EFF`) **once on wave change** (gated by `RAM_PCM_LOADED_WAV` `$FF02C4`) and points Z80 `$0F0C/$0F0D` at `$0B00` with `$0F01 = 0`. Z80 plays `WAV 017+` from local Z80 SRAM with **zero `$6000` bank switches**.

### Pitfall 4: Always Invalidate `$A00F0B = $FF` When Using Z80 SRAM `$0B00` (`v396` -> `v398` Fix)
- **What Happened:** `.SbExtWave` set `$A00F0C/$0F0D = $0B00` while leaving `$A00F0A/$0F0B = $00/$00` (Bank 0). When the player scrolled back down to CC0 `WAV 00..16` (which also sits in Bank 0 `$00/$00`), `.SbSetBaseAddr` saw `$00 == $00`, jumped to `.SbBankKeep`, and left `$A00F0C/$0F0D` stuck at `$0B00`\u2014causing `WAV 00` to play the last AKWF wave and `WAV 01..16` to read `$0F00..$4EFF` (silence/mailbox).
- **The Rule:** `.SbExtWave` **MUST** write `move.b #$FF,$A00F0B` (invalid bank sentinel) so returning to `WAV 00..16` always triggers `.SbBankChanged` and restores `PCMWaveBank` (`$8000+`).

### Pitfall 5: SSF2 Exact-Cap `org` Overlap in `vasmm68k_mot` (`v392` -> `v393` Fix)
- **What Happened:** When `ExtPCMWaveBank` (`$380000 + len(_ext_pcm_waves)*1024`) filled all the way to `_end_addr + 1` (e.g., `3,520` waves = `$370000` bytes -> `$380000 + $370000 = $6F0000` on `--max-rom-mb 6.94`), emitting `org $6effff` + `dc.b $00` triggered `fatal error 3001: sections must not overlap`.
- **The Rule:** Guard the trailing `org` pad byte with:
  `if not (_use_ssf2 and (0x00380000 + len(_ext_pcm_waves) * 1024) >= (_end_addr + 1)):`

### Pitfall 6: `ApplyPalette` Overwrites Active Scale Colors (`$C006..$C00A`)
- **What Happened:** `ApplyPalette` writes 8 words to CRAM `$C000..$C00E`, overwriting CRAM Colors 3\u20135 (`$C006..$C00A`) until `DrawScreen` runs.
- **The Rule:** Whenever closing menus or changing themes, always call `DrawScreen` after `ApplyPalette` so `ScaleColors` reloads into `$C006..$C00A`.

### Pitfall 7: `v271` PDF Parity Assertions in Older Patchers
- Older `make_v3xx.py` scripts asserted PDF parity against `generate_12_tone_torus-v271-cc0.py`. Because `v397`/`v398` added `--piano-uniform-off` to the PDF/Book section, **all `v399+` patchers MUST assert PDF/Book parity against `generate_12_tone_torus-v398-cc0.py`** (not `v271`).
## 3. Complete `v398` ROM & Work RAM Map

### 68000 Cartridge Address Space
| Address Range | Size | Contents / Mapper Role |
| :--- | :--- | :--- |
| `$000000`\u2013`$0001FF` | `512 B` | 68000 Vector Table + Sega Header (`SEGA MEGA DRIVE ` or `SEGA SSF        `) |
| `$000200`\u2013`$007FFF` | `31.5 KB` | Boot, TMSS, SSF2 Init (`$A130F3`\u2013`$A130FF`), MainLoop, Sequencer, **Bank-0 Contiguous Audio (`DACKickPCM` + `DACSnarePCM` + `PCMWaveBank` WAV 00..16)** |
| `$008000`\u2013`$1Bxxxx` | `~1.7 MB` | `PCMWaveNames`, `FMPatchBank` (CC0 0..39 + WOPN 128..255 + WopnWarp/Alien + TFI 512+), VDP/Sprite/Book/Playbook/Scale Tables |
| `$1Bxxxx`\u2013`$2Dxxxx` | `~1.1 MB` | Optional 35-Track `AlbumData` (`TrackData_01`..`TrackData_35`, omitted with `--no-album`) |
| `$2Dxxxx`\u2013`$37FFFF` | `~640 KB` | Free linear headroom below SSF2 Slot 7 (`<= 3.5 MiB` total before Slot 7) |
| `$380000`\u2013`$3FFFFF` | `512 KB` | **SSF2 Slot 7 (`$A130FF`):** Dynamically maps `ExtPCMWaveBank` (`WAV 017+`) across `Pages 7..63` (`512` waves/page, up to `29,184` waves in `32 MiB`) |

### Z80 Address Space (`$A00000`\u2013`$A01FFF`)
| Z80 Address | 68000 Address | Size | Purpose |
| :--- | :--- | :--- | :--- |
| `$0000`\u2013`$00B8` | `$A00000`\u2013`$A000B8` | `185 B` | `Z80DriverBin` (~37.6 kHz cycle-counted phase-accumulator + 808 drum DAC mixer) |
| `$0B00`\u2013`$0EFF` | `$A00B00`\u2013`$A00EFF` | `1,024 B` | **Staged `WAV 017+` PCM Wavetable Buffer** (written by 68000 on wave change) |
| `$0F00`\u2013`$0F0F` | `$A00F00`\u2013`$A00F0F` | `16 B` | Control Mailbox (`$0F00`=gate, `$0F01`=wave_off, `$0F02/$03`=step, `$0F04/$05`=drum_rem, `$0F06/$07`=drum_ptr, `$0F08/$09`=drum_bank, `$0F0A/$0B`=pcm_bank [`$FF`=Z80 SRAM], `$0F0C/$0D`=pcm_base, `$0F0E`=bank_cache) |
| `$1F00` | `$A01F00` | \u2014 | Z80 Stack Pointer (`SP`) top |

### Recent Work RAM Additions (`$FF02B0`\u2013`$FF02C5`)
- `RAM_EXP_LINK_ON` (`$FF02BA`): `0=OFF (DEFAULT)`, `1=LATCH $400000`, `2=BUS HOLD (YM)`
- `RAM_A_UD_MODE` (`$FF02BC`): `0=+-10 PATCHES (default)`, `1=OFF`
- `RAM_GM_BANK_SEL` (`$FF02BE`): `0=WOPN 128`, `1..N=GM TFI banks`, `N+1..N+4=Random modes`
- `RAM_GM_BANK_LIVE` (`$FF02C0`): `1=Live mid-song GM BANK remap (default)`, `0=Next $C0`
- `RAM_MANDO_KILL` (`$FF02C2`): `0=Mandolin alternates with backing note`, `1=Legacy v389`
- `RAM_PCM_LOADED_WAV` (`$FF02C4`): Cached `WAV 017+` index in Z80 SRAM `$A00B00` (`$FFFF` = invalidated)

---

## 4. Key CLI Flags (`generate_12_tone_torus-v398-cc0.py`)

### ROM Build Flags
- `--genesis-asm FILE.asm`: Export 68000 assembly ROM source.
- `--no-album`: Omit `album_tracks_v39.py` (keeps ROM compact for synth/instrument builds).
- `--use-wopn` / `--wopn-bank FILE.wopn`: Load external WOPN2 bank into `INST 128..255`.
- `--tfi-patches PATH [PATH ...]`: Load `.tfi`, `.wopn`, folders, `.zip`, or `.pk3` archives into `INST 512+`.
- `--raw-tfi`: Skip silent `.tfi` fade-out filter & TL loudness normalization.
- `--pcm-waves PATH [PATH ...]`: Load `.wav`/`.pcm`/`.raw`/`.bin`/`.zip`/`.pk3` into `WAV 017+`.
- `--max-pcm-waves N`: Cap external PCM wavetables (default `2048`; use `29000` for unfiltered).
- `--raw-pcm`: Keep unaltered static single-cycle waveforms (skip 4-cycle PPG chorus & fundamental boost).
- `--max-rom-mb FLOAT`: Upper ROM ceiling in MiB (`0.25`, `0.5`, `1`, `1.25`, `2`, `4`, `6`, `6.5`, `6.94`, `7`, `8`, `16`, `24`, `31.5`, `31.94`, `32`). Default: `6.94`.
- `--pad-to-max-rom`: Pad binary to full `--max-rom-mb` ceiling for flashcart/emulator boundary testing.
- `--slave-stub-asm FILE.asm`: Export 32 KB Option 3 Expansion Port Slave Stub ROM.

### PDF / Book Compendium Flags
- `--book`: Include Front Cover + Interior + Back Cover.
- `--theme light --covers-theme grimoire`: Ink-saving studio white interior with pitch-black grimoire covers.
- `--atlas --atlas-per-page 5`: Append 12-key 24-fret multi-instrument atlas (5 entries/page).
- `--transitions`: Append 20-recipe Modulation Playbook + 60-scale Transition Atlas.
- `--piano-uniform-off {none,interior,all,back}`: Color inactive black keys identically to inactive white keys (`none`=default dark black keys, `interior`=inside pages only, `all`=inside + back cover, `back`=back cover only).

---

## 5. Build Scripts & Verification Workflow

### Existing & New Build Scripts (Defaulting to `v398`)
| Script | Target Output | Ceiling / Size | Album | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `build_superwopn_tfi.sh` | `*_superwopn_tfi.bin` | `2.00 MiB` Linear | No | Full SuperWOPN + `.tfi` banks, no WAVs |
| `build_megawopnwav.sh` | `*_megamb.bin` | `4.00 MiB` Linear | No | SuperWOPN + `.tfi` + `2,100` AKWF waves |
| `build_x3_ssf2.sh` | `*_x3_ssf2.bin` | `6.94 MiB` SSF2 | No | Mega EverDrive X3 save-safe ceiling (`3,520` WAVs) |
| `build_full_ssf2.sh` | `*_full_ssf2.bin` | `~8.0 MiB` Auto SSF2 | No | Every AKWF wave + SuperWOPN + `.tfi`, auto-trimmed |
| `build_pro32_ssf2.sh` | `*_pro32_ssf2.bin` | `31.94 MiB` Padded SSF2 | No | Mega EverDrive Pro full-PSRAM boundary test |
| `build_album_ssf2.sh` | `*_album_ssf2.bin` | `~8.5 MiB` Auto SSF2 | Yes | Complete unfiltered library + 35-track Album |

### Master Grimoire PDF Command (With Uniform Off-Keys)
```bash
python3 generate_12_tone_torus-v398-cc0.py --book --theme light --covers-theme grimoire \
  --atlas --atlas-per-page 5 --transitions --piano-uniform-off all \
  -o 12_tone_torus_master_grimoire_7pp_140pp-v398_uniform.pdf
