#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

V="${1:-422}"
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

# 1) 4.00 MiB Flat Linear
python3 "$PY" --no-album --max-rom-mb 4.00 --pad-to-max-rom \
  --use-wopn --tfi-patches "${WOPNS[@]}" \
  --pcm-waves AKWF.zip --genesis-asm "12_tone_torus_v${V}_4mb.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_4mb.bin" "12_tone_torus_v${V}_4mb.asm"

# 2) 6.94 MiB Mega EverDrive X3 (STD-SSF2, all 6 SSF2 pages filled)
python3 "$PY" --no-album --max-rom-mb 6.94 --pad-to-max-rom \
  --use-wopn --tfi-patches "${WOPNS[@]}" \
  --pcm-waves AKWF.zip --max-pcm-waves 28000 --genesis-asm "12_tone_torus_v${V}_x3_7mb.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_x3_7mb.bin" "12_tone_torus_v${V}_x3_7mb.asm"

python3 verify_rom.py "12_tone_torus_v${V}_4mb.bin" "12_tone_torus_v${V}_x3_7mb.bin"
rm -f "12_tone_torus_v${V}_4mb.asm" "12_tone_torus_v${V}_x3_7mb.asm"
ls -lh "12_tone_torus_v${V}_4mb.bin" "12_tone_torus_v${V}_x3_7mb.bin"
