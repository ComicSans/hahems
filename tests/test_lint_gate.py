"""Lint-Einstieg und blockierende Abschluss-Hooks ohne echte Ruff-Ausführung."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def lint_repo(tmp_path, monkeypatch):
    # Leerzeichen im Pfad prüfen zugleich die Quoting-Grenzen der Shell-Skripte.
    root = tmp_path / "lint repo"
    (root / "scripts").mkdir(parents=True)
    for name in ("lint.sh", "lint-hook.sh"):
        shutil.copy2(REPO / "scripts" / name, root / "scripts" / name)
    shutil.copy2(REPO / ".ruff.toml", root / ".ruff.toml")
    # Kein systemweit installiertes Ruff in den Tests verwenden.
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "dirname").symlink_to(shutil.which("dirname"))
    monkeypatch.setenv("PATH", str(bin_dir))
    return root


def _ruff(root, location=".venv/bin"):
    binary = root / location / "ruff"
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.write_text(
        '#!/bin/bash\npwd\nprintf "%s\\n" "$@"\n'
        'exit "${HEMS_TEST_RUFF_STATUS:-0}"\n',
        encoding="utf-8",
    )
    binary.chmod(0o755)
    return binary


def _run(root, script, *args, payload=""):
    return subprocess.run(
        ["/bin/bash", str(root / "scripts" / script), *args],
        cwd=root.parent,
        input=payload,
        text=True,
        capture_output=True,
        check=False,
    )


@pytest.mark.parametrize("status", [0, 1, 2, 7])
def test_lint_traegt_exitcode_und_prueft_aus_fremdem_arbeitsverzeichnis(
    lint_repo, monkeypatch, status,
):
    _ruff(lint_repo)
    monkeypatch.setenv("HEMS_TEST_RUFF_STATUS", str(status))
    result = _run(lint_repo, "lint.sh")
    assert result.returncode == status
    lines = result.stdout.splitlines()
    assert Path(lines[0]).resolve() == lint_repo.resolve()
    assert lines[1:] == [
        "check", "--config", ".ruff.toml", "--no-cache", "--no-fix",
        "--output-format", "concise", "custom_components", "tests", "scripts",
    ]


@pytest.mark.parametrize("location", [".venv-test/bin", "../bin"])
def test_lint_findet_ruff_auch_ohne_standard_venv(lint_repo, location):
    _ruff(lint_repo, location)
    assert _run(lint_repo, "lint.sh").returncode == 0


def test_lint_waehlt_projekt_venv_vor_alternativen(lint_repo):
    _ruff(lint_repo)
    fallback = _ruff(lint_repo, ".venv-test/bin")
    fallback.write_text("#!/bin/bash\nexit 99\n", encoding="utf-8")
    assert _run(lint_repo, "lint.sh").returncode == 0


def test_lint_ohne_ruff_ist_rot(lint_repo):
    result = _run(lint_repo, "lint.sh")
    assert result.returncode == 2
    assert "requirements_lint.txt" in result.stderr


def test_lint_erlaubt_keine_gate_umgehung_per_argument(lint_repo):
    _ruff(lint_repo)
    result = _run(lint_repo, "lint.sh", "--exit-zero")
    assert result.returncode == 64
    assert not result.stdout


@pytest.mark.parametrize("status", [0, 1, 2, 7, 127])
@pytest.mark.parametrize("retry", [False, True])
def test_hook_blockiert_fehler_auch_beim_erneuten_abschluss(
    lint_repo, monkeypatch, status, retry,
):
    _ruff(lint_repo)
    monkeypatch.setenv("HEMS_TEST_RUFF_STATUS", str(status))
    result = _run(
        lint_repo, "lint-hook.sh", payload=json.dumps({"stop_hook_active": retry}),
    )
    assert result.returncode == (0 if status == 0 else 2)
    assert not result.stdout
    if status:
        assert "Lint-Gate fehlgeschlagen" in result.stderr


@pytest.mark.parametrize("retry", [False, True])
def test_hook_blockiert_fehlendes_ruff(lint_repo, retry):
    result = _run(
        lint_repo, "lint-hook.sh", payload=json.dumps({"stop_hook_active": retry}),
    )
    assert result.returncode == 2
    assert "requirements_lint.txt" in result.stderr
    assert "Lint-Gate fehlgeschlagen" in result.stderr


def test_hook_prueft_bei_jedem_abschluss_neu(lint_repo, monkeypatch):
    _ruff(lint_repo)
    assert _run(lint_repo, "lint-hook.sh").returncode == 0
    monkeypatch.setenv("HEMS_TEST_RUFF_STATUS", "1")
    assert _run(lint_repo, "lint-hook.sh").returncode == 2


@pytest.mark.parametrize("event", ["Stop", "SubagentStop"])
@pytest.mark.parametrize("status", [1, 2])
@pytest.mark.parametrize("retry", [False, True])
def test_registrierter_hook_ruft_das_gate_auf(
    lint_repo, monkeypatch, event, status, retry,
):
    _ruff(lint_repo)
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(lint_repo))
    monkeypatch.setenv("HEMS_TEST_RUFF_STATUS", str(status))
    settings = json.loads((REPO / ".claude/settings.json").read_text(encoding="utf-8"))
    handler = settings["hooks"][event][0]["hooks"][0]
    assert handler["type"] == "command"
    result = subprocess.run(
        ["/bin/bash", "-c", handler["command"]],
        cwd=lint_repo.parent,
        input=json.dumps({"stop_hook_active": retry}),
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 2
    assert "Lint-Gate fehlgeschlagen" in result.stderr
