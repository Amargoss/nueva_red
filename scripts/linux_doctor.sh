#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ ! -d .venv ]]; then
  echo "❌ .venv not found. Run ./scripts/install_ubuntu.sh first."
  exit 1
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "[1/4] Dependency sanity"
python - <<'PY'
mods = ["fastapi", "jwt", "coverage", "psycopg", "requests"]
missing = []
for m in mods:
    try:
        __import__(m)
    except Exception:
        missing.append(m)
if missing:
    raise SystemExit(f"Missing modules: {missing}")
print("OK")
PY

echo "[2/4] Tests + coverage"
python -m coverage run -m pytest
python -m coverage report --include='assistant/interface/*,assistant/orchestrator/*,assistant/executor/*,assistant/security/*,assistant/memory/*,assistant/marketplace/*,assistant/scalability/*,assistant/governance/*' --fail-under=80

echo "[3/4] Compile"
python -m compileall assistant main.py

echo "[4/4] Runtime query"
python main.py --query "send an email update" >/tmp/avi08_doctor.out

echo "✅ Linux doctor passed"
