# CLAUDE.md

Regeln für Claude Code in diesem Repo. Was HEMS ist und wie man es einrichtet,
steht in `README.md`; Release über HACS in `docs/technik/RELEASING.md`.

## Was das ist

HEMS: Home-Assistant-Custom-Integration (`custom_components/hems`), verteilt über
HACS. Das Repo ist öffentlich (Ausnahme REMOTE in `~/GitHub/local-ci/ausnahmen.tsv`):
nichts Internes, keine Zugangsdaten, keine echten Hausdaten in Tests oder Doku.

## Regeln

- Lint vor Fertigmeldung: `scripts/lint.sh` (ohne Argumente). Prüft die Python-
  Quellen in `custom_components/`, `tests/` und `scripts/`, ohne Installation,
  Cache oder Auto-Fix. Exit 0 heißt sauber, jeder andere Exit ist rot; es gibt
  keine Findings-Baseline. Ruff aus `requirements_lint.txt` vorher in `.venv`
  installieren; alternativ werden `.venv-test` und danach `PATH` verwendet.
  `.ruff.toml` erzwingt die passende Version.
- Die versionierten Claude-Code-Hooks `Stop` und `SubagentStop` in
  `.claude/settings.json` rufen `scripts/lint-hook.sh` auf. Dieser prüft bei
  jedem Abschlussversuch neu und blockiert Fehler mit Exit 2 (auch fehlendes
  oder falsches Ruff). Nach Änderungen an Hooks Claude Code neu starten.
  Andere Coder rufen `scripts/lint.sh` vor ihrer Fertigmeldung direkt auf.
- Tests: `scripts/test.sh` (pytest in `.venv`, über die Lauf-Warteschlange); der
  pre-push-Hook von local-ci ruft es auf.
- Release: Tag und `manifest.json`-Version stimmen überein (`docs/technik/RELEASING.md`);
  veröffentlicht wird nur nach Tobias' Ja.
- Global gilt `~/.claude/CLAUDE.md`.

## Doku

WAS (Produkt) in `docs/produkt/`, WIE (Technik) in `docs/technik/`.
