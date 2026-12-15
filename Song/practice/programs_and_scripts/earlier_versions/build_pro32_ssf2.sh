#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
V="${1:-398}"
EXTRA_WAV="${2:-}"

python3 "generate_12_tone_torus-v${V}-cc0.py" --use-wopn --no-album \
  --max-rom-mb 31.94 --pad-to-max-rom \
  --tfi-patches patches/gmpatches/gm.wopn \
                patches/gmpatches/gs-by-papiezak-and-sneakernets.wopn \
                patches/gmpatches/Doom32x-fixx.wopn \
                patches/gmpatches/gems-fmlib-gmize.wopn \
                patches/gmpatches/FMTowns.wopn \
                patches/gmpatches/Tomsoft.wopn \
                patches/gmpatches/Nineko.wopn \
                patches/tfi_patches_clean.zip \
  --pcm-waves AKWF.zip ${EXTRA_WAV} --max-pcm-waves 29000 \
  --genesis-asm "12_tone_torus_v${V}_pro32_ssf2.asm"

/opt/BIN/vasmm68k_mot -Fbin -o "12_tone_torus_v${V}_pro32_ssf2.bin" "12_tone_torus_v${V}_pro32_ssf2.asm"
python3 verify_rom.py "12_tone_torus_v${V}_pro32_ssf2.bin"
blastem "12_tone_torus_v${V}_pro32_ssf2.bin"
