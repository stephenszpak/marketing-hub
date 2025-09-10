#!/usr/bin/env bash
set -euo pipefail

VENV_DIR="apps/api/.venv"
REQ_FILE="apps/api/requirements.txt"

echo "[install_api] Ensuring virtual environment at ${VENV_DIR}"
if [ ! -d "$VENV_DIR" ]; then
  if command -v python3 >/dev/null 2>&1; then
    python3 -m venv "$VENV_DIR" || true
  fi
fi

if [ -x "$VENV_DIR/bin/pip" ]; then
  echo "[install_api] Installing API deps into venv"
  "$VENV_DIR/bin/pip" install -r "$REQ_FILE"
else
  echo "[install_api] No venv available; attempting --user install"
  if command -v python3 >/dev/null 2>&1; then
    python3 -m pip install --user -r "$REQ_FILE" || echo 'Python deps skipped'
  else
    echo "python3 not found; skipping Python deps"
  fi
fi

