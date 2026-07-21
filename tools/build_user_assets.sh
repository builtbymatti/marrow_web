#!/usr/bin/env sh
set -eu

python3 tools/clean_user_dither.py \
  assets/process-user/raw.png \
  assets/process-user/refined.png \
  assets/process-user/kept.png \
  --output-dir assets/process-display \
  --ink "#A50104" \
  --paper "#F3F3F3" \
  --cell-size 3
