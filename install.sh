#!/usr/bin/env bash
# Installs the harness for your user account. Safe to run again.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
command -v npx >/dev/null || { echo "Install Node.js first."; exit 1; }

PYTHON=""
if command -v python3 >/dev/null && python3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 8) else 1)"; then
  PYTHON=python3
elif command -v python >/dev/null && python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 8) else 1)"; then
  PYTHON=python
else
  echo "Install Python 3 first."
  exit 1
fi

exec "$PYTHON" "$HERE/scripts/harness_install.py" "$@"
