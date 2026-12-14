#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
V="${1:-390}"
MAX_WAV="${2:-2100}"

python3 "generate_12_tone_torus-v${V}-cc0.py" --use-wopn --no-album \
  --tfi-patches patches/gmpatches/gm.wopn \
                patches/gmpatches/gs-by-papiezak-and-sneakernets.wopn \
                patches/gmpatches/Doom32x-fixx.wopn \
                patches/gmpatches/gems-fmlib-gmize.wopn \
                patches/gmpatches/FMTowns.wopn \
                patches/gmpatches/Tomsoft.wopn \
                patches/gmpatches/Nineko.wopn \
                patches/tfi_patches_clean.zip \
  --pcm-waves AKWF.zip --max-pcm-waves "${MAX_WAV}" \
  --genesis-asm "12_tone_torus_v${V}_mega4mb.asm"

/opt/BIN/vasmm68k_mot -Fbin -o "12_tone_torus_v${V}_mega4mb.bin" "12_tone_torus_v${V}_mega4mb.asm"
python3 verify_rom.py "12_tone_torus_v${V}_mega4mb.bin"
blastem "12_tone_torus_v${V}_mega4mb.bin"
