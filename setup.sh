#!/usr/bin/env bash
set -euo pipefail

echo "=== Shyam Decode Animation Engine — Reproducible Linux Setup ==="
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export SHYAM_DECODE_ROOT="$REPO_ROOT"
export PIP_CACHE_DIR="${PIP_CACHE_DIR:-$REPO_ROOT/.cache/pip}"
export npm_config_cache="${npm_config_cache:-$REPO_ROOT/.cache/npm}"
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-$REPO_ROOT/.cache/ms-playwright}"
mkdir -p "$PIP_CACHE_DIR" "$npm_config_cache" "$PLAYWRIGHT_BROWSERS_PATH"

# 1. Inspect environment & optional non-interactive system packages (no mandatory sudo)
if command -v apt-get >/dev/null 2>&1; then
  CAN_APT=0
  SUDO=""
  if [ "$(id -u)" -eq 0 ]; then
    CAN_APT=1
  elif command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
    CAN_APT=1
    SUDO="sudo"
  fi
  if [ "$CAN_APT" -eq 1 ]; then
    echo "[1/5] Installing system packages (ffmpeg, DejaVu/Liberation fonts)..."
    $SUDO apt-get update -qq
    $SUDO apt-get install -y -qq ffmpeg fonts-dejavu-core fonts-liberation
  else
    echo "[1/5] Skipping apt-get (no root/passwordless sudo). Checking preinstalled tools..."
  fi
fi

# 2. Python virtual environment (idempotent)
echo "[2/5] Setting up workspace-local Python venv (.venv)..."
if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 is required but not found." >&2
  exit 1
fi
if [ ! -d "$REPO_ROOT/.venv" ]; then
  python3 -m venv "$REPO_ROOT/.venv"
fi
# shellcheck disable=SC1091
source "$REPO_ROOT/.venv/bin/activate"
python -m pip install --upgrade pip -q
pip install -r "$REPO_ROOT/requirements.txt" -q

# 3. Node.js dependencies for ai-reels-studio
echo "[3/5] Installing Node.js dependencies..."
if ! command -v npm >/dev/null 2>&1; then
  echo "ERROR: npm is required for TypeScript/Chromium rendering." >&2
  exit 1
fi
(cd "$REPO_ROOT/ai-reels-studio" && npm ci --ignore-scripts)
if [ "${INSTALL_CHROMIUM:-0}" = "1" ]; then
  echo "[3b/5] Installing Playwright Chromium into $PLAYWRIGHT_BROWSERS_PATH..."
  (cd "$REPO_ROOT/ai-reels-studio" && npx playwright install chromium)
fi

# 4. Preflight health check (never silently bypasses missing critical dependencies)
echo "[4/5] Running environment preflight..."
python "$REPO_ROOT/scripts/sd_cli.py" preflight

# 5. Verification suites
echo "[5/5] Running verification suites..."
python -m pytest "$REPO_ROOT/qa/reel-quality/tests" -q
python -m unittest discover -s "$REPO_ROOT/retention_studio/tests" -p "test_*.py"
(cd "$REPO_ROOT/ai-reels-studio" && python -m unittest discover -s tests -p "test_*.py")
(cd "$REPO_ROOT/ai-reels-studio" && node tools/lint-motion.mjs production/scene-manifest.json src && npm run check)

echo "=== Setup & Verification Complete ==="
