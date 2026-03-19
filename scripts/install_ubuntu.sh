#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_DIR="$ROOT_DIR/assistant"
VENV_DIR="$ROOT_DIR/.venv"

export DEBIAN_FRONTEND=noninteractive
sudo apt-get update -y
sudo apt-get install -y --no-install-recommends \
  python3 python3-venv python3-pip python3-dev build-essential curl ca-certificates

python3 -m venv "$VENV_DIR"
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

python -m pip install --upgrade pip setuptools wheel
pip install -r "$APP_DIR/requirements.txt"

echo "✅ Ubuntu installation complete."
echo "Activate env: source $VENV_DIR/bin/activate"
echo "Run CLI: python $ROOT_DIR/main.py"
echo "Run API: python $ROOT_DIR/main.py --mode api --host 0.0.0.0 --port 8000"
