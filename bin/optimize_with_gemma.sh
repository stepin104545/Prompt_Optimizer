#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
export PYTHONPATH="${ROOT_DIR}/src${PYTHONPATH:+:${PYTHONPATH}}"
exec python3 -m prompt_optimizer optimize \
  --dataset "${ROOT_DIR}/data/golden_dataset.jsonl" \
  --context "${ROOT_DIR}/config/use_case.json" \
  --base-prompt "${ROOT_DIR}/prompts/base_prompt.md" \
  --target-score 0.95 \
  --max-iterations 6 \
  --out "${ROOT_DIR}/runs/gemma" \
  "$@"
