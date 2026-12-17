#!/usr/bin/env bash
set -euo pipefail

echo "=== Shyam Decode Animation Engine — Linux Cloud Setup ==="
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export SHYAM_DECODE_ROOT="$REPO_ROOT"

# 1. System packages (best-effort if apt-get and sudo/root are available)
if command -v apt-get >/dev/null 2>&1; then
  SUDO=""
  if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then
    SUDO="sudo"
  fi
  if [ "$(id -u)" -eq 0 ] || [ -n "$SUDO" ]; then
    echo "[1/5] Installing system dependencies (ffmpeg, fonts)..."
    $SUDO apt-get update -qq || true
    $SUDO apt-get install -y -qq ffmpeg fonts-dejavu-core fonts-liberation || true
  fi
fi

# 2. Python virtual environment
echo "[2/5] Setting up Python virtual environment..."
python3 -m venv "$REPO_ROOT/.venv"
# shellcheck disable=SC1091
source "$REPO_ROOT/.venv/bin/activate"
python -m pip install --upgrade pip -q
pip install -r "$REPO_ROOT/requirements.txt" -q

# 3. Node.js dependencies for ai-reels-studio
if command -v npm >/dev/null 2>&1; then
  echo "[3/5] Installing Node.js dependencies..."
  (cd "$REPO_ROOT/ai-reels-studio" && npm ci --ignore-scripts || npm install --ignore-scripts)
  if [ "${INSTALL_CHROMIUM:-0}" = "1" ]; then
    echo "[3b/5] Installing Playwright Chromium..."
    (cd "$REPO_ROOT/ai-reels-studio" && npx playwright install chromium)
  fi
else
  echo "[3/5] WARNING: npm not found; skipping Node.js setup."
fi

# 4. Run verification tests
echo "[4/5] Running verification suites..."
python -m pytest "$REPO_ROOT/qa/reel-quality/tests" -q
python -m unittest discover -s "$REPO_ROOT/retention_studio/tests" -p "test_*.py"
(cd "$REPO_ROOT/ai-reels-studio" && python -m unittest discover -s tests -p "test_*.py")

if command -v node >/dev/null 2>&1; then
  (cd "$REPO_ROOT/ai-reels-studio" && node tools/lint-motion.mjs production/scene-manifest.json src)
fi

echo "[5/5] Setup complete! Activate with: source .venv/bin/activate"
