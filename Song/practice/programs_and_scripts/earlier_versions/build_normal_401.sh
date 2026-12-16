#!/usr/bin/env bash
set -euo pipefail

V="${1:-401}"
PY="generate_12_tone_torus-v${V}-cc0.py"
VASM="/opt/BIN/vasmm68k_mot"
WOPNS=(
  patches/gmpatches/gm.wopn
  patches/gmpatches/gs-by-papiezak-and-sneakernets.wopn
  patches/gmpatches/Doom32x-fixx.wopn
  patches/gmpatches/gems-fmlib-gmize.wopn
  patches/gmpatches/FMTowns.wopn
  patches/gmpatches/Tomsoft.wopn
  patches/gmpatches/Nineko.wopn
  patches/tfi_patches_clean.zip
)

# 1) Normal CC0 (0.50 MiB, no album)
python3 "$PY" --no-album --max-rom-mb 0.50 --genesis-asm "12_tone_torus_v${V}_normal_cc0.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_normal_cc0.bin" "12_tone_torus_v${V}_normal_cc0.asm"

# 2) Album CC0 (0.50 MiB, includes 35-track album)
python3 "$PY" --max-rom-mb 0.50 --genesis-asm "12_tone_torus_v${V}_album_cc0.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_album_cc0.bin" "12_tone_torus_v${V}_album_cc0.asm"

# 3) Normal 4.00 MiB Flat Linear (works on all carts & emulators)
python3 "$PY" --no-album --max-rom-mb 4.00 --pad-to-max-rom \
  --use-wopn --tfi-patches "${WOPNS[@]}" \
  --pcm-waves AKWF.zip --genesis-asm "12_tone_torus_v${V}_4mb.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_4mb.bin" "12_tone_torus_v${V}_4mb.asm"

## 4) Normal 6.94 MiB Mega EverDrive X3 (STD-SSF2)
#python3 "$PY" --no-album --max-rom-mb 6.94 --pad-to-max-rom \
#  --use-wopn --tfi-patches "${WOPNS[@]}" \
#  --pcm-waves AKWF.zip --genesis-asm "12_tone_torus_v${V}_x3_7mb.asm"
#"$VASM" -Fbin -o "12_tone_torus_v${V}_x3_7mb.bin" "12_tone_torus_v${V}_x3_7mb.asm"
# 4) Normal 6.94 MiB Mega EverDrive X3 (STD-SSF2, fills all 6 SSF2 pages -> 3,072 PCM waves)
python3 "$PY" --no-album --max-rom-mb 6.94 --pad-to-max-rom \
  --use-wopn --tfi-patches "${WOPNS[@]}" \
  --pcm-waves AKWF.zip --max-pcm-waves 28000 --genesis-asm "12_tone_torus_v${V}_x3_7mb.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_x3_7mb.bin" "12_tone_torus_v${V}_x3_7mb.asm"


# 5) Complete Auto-Sized Build (shrinks cleanly to exact used SSF2 pages)
python3 "$PY" --no-album --max-rom-mb 31.94 \
  --use-wopn --tfi-patches "${WOPNS[@]}" \
  --pcm-waves AKWF.zip --max-pcm-waves 28000 --genesis-asm "12_tone_torus_v${V}_complete_auto.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_complete_auto.bin" "12_tone_torus_v${V}_complete_auto.asm"

# 6) Complete 31.94 MiB (32 MiB) Mega EverDrive Pro Build
python3 "$PY" --no-album --max-rom-mb 31.94 --pad-to-max-rom \
  --use-wopn --tfi-patches "${WOPNS[@]}" \
  --pcm-waves AKWF.zip --max-pcm-waves 28000 --genesis-asm "12_tone_torus_v${V}_pro32.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_pro32.bin" "12_tone_torus_v${V}_pro32.asm"

python3 verify_rom.py \
  "12_tone_torus_v${V}_normal_cc0.bin" \
  "12_tone_torus_v${V}_album_cc0.bin" \
  "12_tone_torus_v${V}_4mb.bin" \
  "12_tone_torus_v${V}_x3_7mb.bin" \
  "12_tone_torus_v${V}_complete_auto.bin" \
  "12_tone_torus_v${V}_pro32.bin"
