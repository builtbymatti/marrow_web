#!/usr/bin/env sh
set -eu

python3 tools/dither_brand.py assets/process-source/raw.png \
  --output-dir assets/process-branded \
  --suffix "" \
  --ink "#242022" \
  --paper "#F3F3F3" \
  --black-point 18 \
  --white-point 249 \
  --gamma 1.08 \
  --threshold 0.66 \
  --strength 0.78 \
  --crop-threshold 246 \
  --crop-padding 0.045 \
  --max-size 1400 \
  --pixel-scale 5 \
  --transparent

python3 tools/dither_brand.py assets/process-source/refined.png \
  --output-dir assets/process-branded \
  --suffix "" \
  --ink "#9A8D90" \
  --paper "#F3F3F3" \
  --black-point 18 \
  --white-point 249 \
  --gamma 1.08 \
  --threshold 0.66 \
  --strength 0.78 \
  --crop-threshold 246 \
  --crop-padding 0.045 \
  --max-size 1400 \
  --pixel-scale 5 \
  --transparent

python3 tools/dither_brand.py assets/process-source/kept.png \
  --output-dir assets/process-branded \
  --suffix "" \
  --ink "#A50104" \
  --paper "#F3F3F3" \
  --black-point 18 \
  --white-point 249 \
  --gamma 1.08 \
  --threshold 0.66 \
  --strength 0.78 \
  --crop-threshold 246 \
  --crop-padding 0.045 \
  --max-size 1400 \
  --pixel-scale 5 \
  --transparent
