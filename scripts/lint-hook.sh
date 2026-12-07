#!/bin/bash
# Stop/SubagentStop: jeder Fehler muss Exit 2 werden, damit Claude weiterarbeitet.
set -euo pipefail
lint_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)" || exit 2
eingabe=""
[ -t 0 ] || IFS= read -r -d '' eingabe || true
rc=0
"$lint_root/scripts/lint.sh" </dev/null >&2 || rc=$?
[ "$rc" -eq 0 ] && exit 0
# Ruff fehlt (rc 2) und der Hook hat schon einmal angehalten: nur warnen,
# sonst endet die Sitzung nie (frischer Klon ohne venv).
if [ "$rc" -eq 2 ] && [[ "$eingabe" =~ "stop_hook_active":[[:space:]]*true ]]; then
  echo "Lint-Gate übersprungen: Ruff nicht lauffähig." >&2
  exit 0
fi
echo "Lint-Gate fehlgeschlagen. Findings oder Ruff-Setup vor Fertigmeldung beheben." >&2
exit 2
