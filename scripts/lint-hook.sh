#!/bin/bash
# Stop/SubagentStop: jeder Fehler muss Exit 2 werden, damit Claude weiterarbeitet.
set -euo pipefail
lint_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)" || exit 2
if "$lint_root/scripts/lint.sh" </dev/null >&2; then
  exit 0
fi
# Auch wiederholte Abschlussversuche brauchen einen erfolgreichen Lint-Lauf.
echo "Lint-Gate fehlgeschlagen. Findings oder Ruff-Setup vor Fertigmeldung beheben." >&2
exit 2
