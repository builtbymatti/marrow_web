#!/usr/bin/env sh
set -eu

python3 tools/prepare_agent_icons.py \
  assets/agent-claude.png \
  assets/agent-opencode.png \
  assets/agent-hermes.png \
  assets/agent-codex.png \
  --output-dir assets/agent-clear \
  --ink "#A50104" \
  --paper "#F3F3F3" \
  --canvas-size 96 \
  --padding 4
