#!/bin/bash
# Deterministisches Lint-Gate; installiert nichts und verändert keine Quellen.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 64

if [ "$#" -ne 0 ]; then
  echo "Aufruf: scripts/lint.sh (ohne Argumente)" >&2
  exit 64
fi

if [ -x .venv/bin/ruff ]; then
  ruff_bin=.venv/bin/ruff
elif [ -x .venv-test/bin/ruff ]; then
  ruff_bin=.venv-test/bin/ruff
elif command -v ruff >/dev/null 2>&1; then
  ruff_bin=ruff
else
  echo "Ruff fehlt: requirements_lint.txt in eine lokale venv installieren." >&2
  exit 2
fi

# Explizite Konfiguration und Ziele: keine fremde Konfiguration, keine .story,
# keine venvs, kein Cache und keine automatischen Korrekturen.
exec "$ruff_bin" check --config .ruff.toml --no-cache --no-fix \
  --output-format concise custom_components tests scripts
