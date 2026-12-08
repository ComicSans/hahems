# Review contract

Maßstab für den Reviewer: Er bekommt diese Datei mit Ticket, Abnahme und Diff (Stufen: `~/.claude/regeln/review.md`, keine Storybloq-Lenses). Ein Befund nennt den verletzten Grundsatz oder `correctness` (blockiert immer). Befunde im selben Ticket beheben; ohne `approve` kein Commit. Die Themen unter „Outside this contract“ prüft der Reviewer trotzdem; dort gilt seine eigene Einstufung.

## Outside this contract

accessibility, performance, data-safety

## Coherence
Die Änderung passt zum vorhandenen Entwurf: ein Konzept hat einen Ort; keine zweite Kopie, keine Logik in der falschen Schicht.
Blocking: major

## Uniformity
Gleiches sieht gleich aus: Benennung, Fehlerformen, Dateiaufteilung und Schnittstellen folgen dem Bestand.
Blocking: major

## Maintainability
Der nächste Leser kann sicher ändern: Absicht steht dort, wo sie nicht offensichtlich ist; nichts Totes, nicht größer als nötig.
Blocking: major

## Robustness
Verhält sich bei echten Eingaben und Fehlern richtig: Grenzen, Fehlendes, Nebenläufigkeit, Teilausfall, Neustart, kein Datenverlust.
Blocking: blocking

## Security
Fremde Eingaben bekommen nicht mehr Rechte als gewollt; keine Geheimnisse in Code oder Logs.
Blocking: blocking

## Quality
Belegt, dass es tut, was behauptet wird: Tests scheitern ohne die Änderung; die Beschreibung passt zum Diff.
Blocking: major

## Projekt
- Vor Fertigmeldung ist `scripts/lint.sh` grün; Tests über `scripts/test.sh`.
- Release: Git-Tag und Version in `manifest.json` stimmen überein (`docs/technik/RELEASING.md`).
