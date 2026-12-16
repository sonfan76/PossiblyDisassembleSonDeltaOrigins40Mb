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

# Test A: Slot 6 ($A130FD) FM Patch Banking on Mega EverDrive X3 (6.94 MiB)
python3 "$PY" --no-album --ssf2-fm-bank --max-rom-mb 6.94 --pad-to-max-rom \
  --use-wopn --tfi-patches "${WOPNS[@]}" \
  --pcm-waves AKWF.zip --max-pcm-waves 28000 --genesis-asm "12_tone_torus_v${V}_test_slot6_fm_x3.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_test_slot6_fm_x3.bin" "12_tone_torus_v${V}_test_slot6_fm_x3.asm"

# Test B: Slot 6 ($A130FD) FM Patch Banking Auto-Sized (exact used pages)
python3 "$PY" --no-album --ssf2-fm-bank --max-rom-mb 31.94 \
  --use-wopn --tfi-patches "${WOPNS[@]}" \
  --pcm-waves AKWF.zip --max-pcm-waves 28000 --genesis-asm "12_tone_torus_v${V}_test_slot6_fm_auto.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_test_slot6_fm_auto.bin" "12_tone_torus_v${V}_test_slot6_fm_auto.asm"

# Test C: Nutso 255.94 MiB (256 MiB) XTE-EXPERIMENTAL 16-Bit Word Mapper ($A130F0-$A130FE) + Slot 6 FM
python3 "$PY" --no-album --ssf2-fm-bank --xte-experimental \
  --max-rom-mb 255.94 --pad-to-max-rom \
  --use-wopn --tfi-patches "${WOPNS[@]}" \
  --pcm-waves AKWF.zip --max-pcm-waves 28000 --genesis-asm "12_tone_torus_v${V}_test_nutso_xte_256mb.asm"
"$VASM" -Fbin -o "12_tone_torus_v${V}_test_nutso_xte_256mb.bin" "12_tone_torus_v${V}_test_nutso_xte_256mb.asm"

python3 verify_rom.py \
  "12_tone_torus_v${V}_test_slot6_fm_x3.bin" \
  "12_tone_torus_v${V}_test_slot6_fm_auto.bin" \
  "12_tone_torus_v${V}_test_nutso_xte_256mb.bin"
