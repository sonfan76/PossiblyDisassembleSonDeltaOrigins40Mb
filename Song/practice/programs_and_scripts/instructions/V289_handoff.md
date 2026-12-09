# Handoff: v289 -> v290+

## Frozen Baseline

* **Generator:** `generate_12_tone_torus-v289-cc0.py` (`chmod -w`, read-only). Always patch forward into `v290` via a standalone script.
* **Verified ROMs:** `12_tone_torus_v289_{cc0,cc0_album,wopn,wopn_album}.bin`
* **Assembler:** `/opt/BIN/vasmm68k_mot -Fbin -o <out.bin> <in.asm>`
* **Python:** `3.9` (no `match`/`case`, no `X | Y` unions, no 3.12 f-string nesting).
* **NEdit:** split scripts into short boxes so nothing clips.

## What Changed in v285..v289

* **Idle Pad 1 C:** no-op in Scale/Playbook modes (`.SNoC:`). Held-C dive-bomb (`RAM_ACTIVE_MASK != 0`), `3 NOTES` degree `-1` (`RAM_P1_ABC_NOTES != 0`), menu-close (`.HsiClose`), and `[ALB]` `.JNoC` stay intact.
* **HUD:** `HelpBanner` is `36` bytes (`'DPAD:SC A:MODE B:KEY C:---   ST:PLAY'`).
* **Settings (25 single-column items, 0..24):** `COLOR THEME` at row `22` (backed by existing `RAM_PAL_IDX` @ `$FF0006`), `RESET ALL` at `23` (clears `RAM_PAL_IDX` + calls `ApplyPalette`), `EXIT MENU` at `24`.
* **Palettes:** Genesis CRAM is `0BGR`, not RGB. Index `3` is `TAILS` (`$008E` fur orange + `$0EEE` white text). Index `4` (`SONIC`) is still `$0210` dark navy. `DrawScreen` overwrites `Col 3..5` with `ScaleColors`; `ApplyPalette` forces `Col 7 = $0666` and `Col 8 = RAM_NUT_COLOR`.
* **Row 27 footer:** `\_ P1:XX-XX   P2:XX-XX [NTSC] _/` (`32` tiles; `Footer50Tag = ' [PAL] '` matches). `.BotRule` was removed to fit row `25` inside `28` VDP rows (`0..27`).

## Invariants (Do Not Break)

* **PDF/Book & CLI parity:** anchor against `generate_12_tone_torus-v271-cc0.py` (`60` scales, `20` Playbook recipes), never `v35`. Touch nothing outside the generator fences.
* **Work RAM:** next free even word is still `$FF0156` (after `RAM_SCALE_ORDER` @ `$FF0152`, `RAM_RND_SEED` @ `$FF0154`).
* **Z80 & PCM:** `Z80DriverBin` (`185` B, SHA256 prefix `c4a8eaaa4e51`) untouched; `PCMWaveBank` keeps `cnop 0,$2000` (`$004000` `cc0`, `$006000` `wopn`); use unsized `jmp`/`jsr` across `PCMWaveBank`.
* **68k hygiene:** `even` after resized `dc.b` tables; write-only `VDP_DATA` clears; `eor` / `cmp` with `Dn`.
* **Scope discipline:** do not bundle drive-by edits (leave `PatchNames`, audio, Z80, and stale comments alone unless asked).

## Traps for v290+

* **Single-column wall:** item `26` forces 2-column Settings (H40 Columns `1..38` = `36` interior tiles = `18`/col: `2` cursor/pad + `8` label + `8` value).
* **Restoring `.BotRule`:** V-flipped corners are `$B06D` / `$B06E` + bottom-hugging rule `$A06A` (not `$A069` or `$A06F`). Set `moveq #(interior_cols - 1),d0` (e.g. `35` for Cols `1..38`).
* **Jukebox palette:** `LoadTrackMeta` still loads per-track `RAM_PAL_IDX` on song switch in `[ALB]`.
* **Open question:** album builds still emit `rom_hdr_end = "$003FFFFF"` (`4 MB`) without SSF2 bank init.

## Build & Verify (v289)

    python3 generate_12_tone_torus-v289-cc0.py --no-album --genesis-asm 12_tone_torus_v289_cc0.asm
    python3 generate_12_tone_torus-v289-cc0.py --genesis-asm 12_tone_torus_v289_cc0_album.asm
    python3 generate_12_tone_torus-v289-cc0.py --use-wopn --no-album --genesis-asm 12_tone_torus_v289_wopn.asm
    python3 generate_12_tone_torus-v289-cc0.py --use-wopn --genesis-asm 12_tone_torus_v289_wopn_album.asm

    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v289_cc0.bin 12_tone_torus_v289_cc0.asm
    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v289_cc0_album.bin 12_tone_torus_v289_cc0_album.asm
    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v289_wopn.bin 12_tone_torus_v289_wopn.asm
    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v289_wopn_album.bin 12_tone_torus_v289_wopn_album.asm

    python3 verify_rom.py \
      12_tone_torus_v289_cc0.bin \
      12_tone_torus_v289_cc0_album.bin \
      12_tone_torus_v289_wopn.bin \
      12_tone_torus_v289_wopn_album.bin
