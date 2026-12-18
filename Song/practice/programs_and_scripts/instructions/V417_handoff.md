# 12-Tone Torus \u2014 `v417` Technical Handoff & Architecture Reference

## 1. Current Baseline & Verified Invariants
* **Active Generator:** `generate_12_tone_torus-v417-cc0.py` (promoted from `v416r`, CC0 / Public Domain).
* **Audio Engine Invariance (`v155` Baseline):**
  * `Z80DriverBin` (`$0000..$00B8`, 185 bytes, ~37.6 kHz DAC loop + `$00AB` `JR Z,+9`) is byte-for-byte unchanged (`Z80=1807f3dfd530`).
  * Bank-0 Z80 PCM assets (`DACKickPCM`, `DACSnarePCM`, `PCMWaveBank` WAV `000..016`) remain pinned below `$008000`; WAV `017+` stage at `$A00B00` with `$A00F0B=$FF` cache reset.
  * `EQUAL 12-TET` + `RAMEAU 1726` tuning tables (`440/432/444/415 Hz`, `K=206` NTSC / `208` PAL) and built-in CC0 FM patches (`INST 00..35` + `36..39`) are bit-identical to `v155`.
* **PDF & Print-on-Demand Invariance (`v413` Baseline):**
  * All Python code outside `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` .. `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR` is **100% byte-for-byte identical** to `generate_12_tone_torus-v413-cc0.py` (`719K` `--book` PDF verified).
* **Archived Checkpoint Bundles in `~/test3/testmore/`:**
  * `archive417_builds.tar.zst` \u2014 All 9 verified `v417` ROMs (`0.25 MiB` CC0 up to `255.94 MiB` SSF2).
  * `archive414_416_scripts.tar.zst` \u2014 Historical `v414`, `v415`, and `v416a..r` generator and patcher scripts.
  * `test_v413.tar.zst` \u2014 `v413` PDF/Book baseline archive.
## 2. Memory Maps (Work RAM, VRAM `$8000`, CRAM)

### Work RAM State (`$FF02F2..$FF1E0F`)

| Address | Symbol | Size | Purpose |
|---|---|---|---|
| `$FF02F2` | `RAM_SUBSCREEN` | word | `0` = Main Torus, `1` = Guitar Atlas, `2` = FM Synth Editor (`3` reserved for future WAV Editor) |
| `$FF02F4` | `RAM_FMSYN_SLOT` | word | Legacy `USR` slot cursor (`0..127`) |
| `$FF02F6` | `RAM_FMSYN_ROW` | word | `0` = Browse Mode (`USR/INST` drum), `1` = `GLOBAL`, `2..11` = `MUL..AM`, `12` = `COPY FROM`, `13` = `USR BANK` |
| `$FF02F8` | `RAM_FMSYN_COL` | word | Active column `0..3` (`ALG/FB/AMS/FMS` on Row 1; `OP1..OP4` on Rows `2..11`) |
| `$FF02FA` | `RAM_USR_BANK_ON` | word | `0` = `OFF (ROM INST)`, `1` = `ON (USR BANK)` override |
| `$FF02FC` | `RAM_FMSYN_PREV_SUB` | word | Return subscreen (`0` = Torus, `1` = Atlas) when exiting FM Synth Editor |
| `$FF0300` | `RAM_USR_PATCH_BANK` | `6,912B` | `128 × 54B` (`26B` YM2612 regs `$30..$9C,$B0,$B4` + `28B` `'USR XXX: <19-char title>'`) |
| `$FF1E00` | `RAM_USR_COUNT` | word | Number of materialized Copy-on-Edit `USR` patches (`0..128`; boots at `0`) |
| `$FF1E02` | `RAM_FMSYN_SRC_L` | long | Active 32-bit/16-bit source instrument index in FM Synth Editor |
| `$FF1E06` | `RAM_FMSYN_OVERSCR` | word | Edge over-scroll counter in Lock-In Edit Mode |
| `$FF1E08` | `RAM_FMSYN_EXIT_GUARD` | word | Extra `Up`/`Down` presses past top/bottom required to unlock to Browse Mode (default `= 2`) |
| `$FF1E0A` | `RAM_FMSYN_IS_GHOST` | word | `1` when editing an active Ghost `USR` copy inside `RAM_SUBSCREEN == 2`, `0` otherwise |
| `$FF1E0C` | `RAM_FMSYN_GHOST_USR` | word | Target `USR` slot (`0..127`) for active Ghost copy |
| `$FF1E0E` | `RAM_FMSYN_STICKY` | word | `0` (default) = scrolling in Browse Mode retires Ghost lock; `1` = keep Ghost locked |

### VRAM `$8000` Shared Dynamic Cache (`RAM_ATLAS_VRAM_OK`)
* `RAM_ATLAS_VRAM_OK == 1`: Guitar Atlas tiles (`143` tiles at `$0400..$048E`).
* `RAM_ATLAS_VRAM_OK == 2`: FM Synth Editor tiles (`72` tiles = `2,304B` at `$0400..$0447`):
  * `$0400..$041F` (`32` tiles): `8` angles × `2×2` (`16×16`) guitar-amp global knobs (`Pal 0` bright focused, `Pal 3` `$6000` shaded unfocused).
  * `$0420..$0427` (`8` tiles): Bright active-scale `8×8` operator knobs (focused dial).
  * `$0428..$042F` (`8` tiles): Center `8×8` operator knobs (unfocused dials).
  * `$0430..$0437` (`8` tiles): Dimmed `8×8` mini-knobs for `-2/-1` & `+1/+2` neighbor rows.
  * `$0438..$0447` (`16` tiles): YM2612 Algorithm `0..7` routing blocks (`1..4` modulator/carrier) & bus wires.
## 3. FM Synth Editor (`RAM_SUBSCREEN = 2`) & Copy-on-Edit `USR 000..127`

### Entry & `[PCM]` Safeguard
* Open via **Settings (`Mode + Start`) \u2192 Page 4 (`INST`) \u2192 Row 4 (`FM SYNTH ED:`)**.
* When `RAM_MODE == 2` (`[PCM]`), Row 4 renders dimmed (`$0001` Pal 3 grey tiles, `'N/A (FM ONLY)'`) and ignores `Left`/`Right`.
* `FmSynCaptureActiveInst` loads the active `[GTR]` or `[PNO]` instrument (`CC0`, `.wopn`, `.tfi`, or existing `USR`) into `RAM_FMSYN_SRC_L` on entry.

### Two-Mode Navigation
1. **Browse Mode (`RAM_FMSYN_ROW == 0`):**
   * `Up` / `Down`: Rolls the instrument drum (`-2, -1` / Center / `+1, +2`) with turbo steps (`A` = `±10`, `Mode` = `±100`, `A + Mode` = `±1,000`) and syncs live YM2612 playback (`X`/`Y`/`Z`/`Start`/MIDI).
   * `A` or `Right`: Locks into **Edit Mode** (`Row 1 = GLOBAL`).
2. **Lock-In Edit Mode (`RAM_FMSYN_ROW = 1..13`):**
   * `Up` / `Down`: Navigates `GLOBAL (ALG..FMS)` \u2192 `OP1..OP4 (MUL, DT, TL, RS, AR, D1R, D2R, SL, RR, AM)` \u2192 `COPY FROM` \u2192 `USR BANK`.
   * `Left` / `Right`: Moves columns `0..3`, bridging seamlessly between `[ALG FB AMS FMS]` (left) and `[OP1 OP2 OP3 OP4]` (right).
   * `A + Left/Right`: Edits the focused dial (`Mode + A + Left/Right` steps `±10` on `TL`) and pushes all `26` registers onto YM2612 `Ch0..2` (`FmSynSyncLiveYM`).
   * Unlock to Browse Mode: Press **`B`** anytime, or tap `Up`/`Down` past the top/bottom edge **`RAM_FMSYN_EXIT_GUARD` (`2`)** extra times.

### Copy-on-Edit & Dual-Tag Index Encoding
* First dial edit on a ROM patch (`FmSynEnsureGhostUsr`) clones its `26B` YM2612 data + `19B` title into `RAM_USR_PATCH_BANK[RAM_USR_COUNT]` and increments `RAM_USR_COUNT`.
* **Dual-Tag Encoding (`$01008000..$0100807F`):** Sets **bit 24** (32-bit SSF2/FM32 path) and **bit 15** (16-bit `WOPN`/`CC0` path, safe because `EXT_INST_MAX <= 32,255 = $7DFF`).
* Both `LoadFMPatch0` (Voices 1\u20133) and `LoadFMPatch1` (Voices 4\u20135), plus `FM32_StepPatch32`, `InstStepPatch`, `.AChkLFm16`/`.AChkRFm16`, and HUD name printers resolve `USR 000..127` at the end of the instrument line (`INST 39 / EXT_INST_MAX <-> USR 000..N-1 <-> INST 00`).
## 4. Build Commands, Stress Verification & Future Roadmap

### Standard & SSF2 Regression Suite
```bash
cd ~/test3/testmore/
bash build_normal_401.sh 417
bash build_test_401.sh 417
```

### Giant `5.0 GiB` (`5119.94 MiB`) FEVERDREAM Sidecar Build (`$A130F1` / `$A130FE`)
```bash
python3 generate_12_tone_torus-v417-cc0.py --no-album \
  --ssf2-fm-bank --xte-experimental --feverdream-5gb-to-2tb-sidecar \
  --max-rom-mb 5119.94 --pad-to-max-rom \
  --use-wopn --tfi-patches \
    patches/gmpatches/gm.wopn patches/gmpatches/gs-by-papiezak-and-sneakernets.wopn \
    patches/gmpatches/Doom32x-fixx.wopn patches/gmpatches/gems-fmlib-gmize.wopn \
    patches/gmpatches/FMTowns.wopn patches/gmpatches/Tomsoft.wopn \
    patches/gmpatches/Nineko.wopn patches/tfi_patches_clean.zip \
  --max-tfi-patches 65535 --pcm-waves AKWF.zip --max-pcm-waves 127488 \
  --genesis-asm test_fd_5gb_417.asm
/opt/BIN/vasmm68k_mot -Fbin -o test_fd_5gb_417.bin test_fd_5gb_417.asm
python3 verify_rom.py test_fd_5gb_417.bin
cat test_fd_5gb_417.feverdream.bin >> test_fd_5gb_417.bin
```

### Next-Phase Ideas
1. **Interactive `WAV SYNTH ED` (`RAM_SUBSCREEN = 3`):** Unlock Page 4 Row 4 when `RAM_MODE == 2` (`[PCM]`) to open a dedicated `1,024`-sample 8-bit PCM waveform oscilloscope/draw/normalize/reverse editor in Work RAM (`RAM_USR_WAV_BANK`).
2. **SRAM (`$200001`) Persistence for `USR 000..127`:** Optional battery-backed SRAM save/load for created `USR` FM patches across power cycles.
3. **Open-Hardware Spirit (`Ashes of the 24-Bit Bus`):** Keep every `$A130F1` / `$A130FE` bank register, Z80 driver byte, and `68000` routine cleanly documented and CC0/free for anyone building on the 24-bit bus.
