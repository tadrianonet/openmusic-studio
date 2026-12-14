#!/usr/bin/env bash
# Starts the pinned ACE-Step Gradio UI on loopback only.
# Does not create a public share link and does not update the pinned revision.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
UPSTREAM="${ROOT}/engines/acestep/upstream"
UV="${HOME}/.local/bin/uv"

if [[ ! -x "${UV}" ]]; then
  echo "uv not found at ${UV}" >&2
  exit 1
fi
if [[ ! -d "${UPSTREAM}/.venv" ]]; then
  echo "ACE-Step environment missing: ${UPSTREAM}/.venv" >&2
  exit 1
fi

export PATH="${HOME}/.local/bin:${PATH}"
export ACESTEP_LM_BACKEND="mlx"
export TOKENIZERS_PARALLELISM="false"
export ACESTEP_PROJECT_ROOT="${UPSTREAM}"
export ACESTEP_CHECKPOINTS_DIR="${ROOT}/data/acestep/checkpoints"
export GRADIO_ANALYTICS_ENABLED="False"
export HF_HUB_DISABLE_TELEMETRY="1"

mkdir -p "${ACESTEP_CHECKPOINTS_DIR}"

cd "${UPSTREAM}"
export PYTHONPATH="${UPSTREAM}${PYTHONPATH:+:${PYTHONPATH}}"
exec "${UPSTREAM}/.venv/bin/python" -m acestep.acestep_v15_pipeline \
  --port 7860 \
  --server-name 127.0.0.1 \
  --language pt \
  --config_path acestep-v15-turbo \
  --init_llm false \
  --backend mlx
