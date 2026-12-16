"""
Test-First (TDD) Suite untuk Custom CLI (run.py) dan Dokumentasi Tim (README.md).
Memastikan seluruh command dwbi:* dari setup, generate, hingga testing tersedia,
berjalan baik, dan terdokumentasi di README.md.
"""

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
RUN_PY = ROOT_DIR / "run.py"
README_MD = ROOT_DIR / "README.md"

REQUIRED_COMMANDS = [
    "dwbi:list",
    "dwbi:setup",
    "dwbi:env",
    "dwbi:db:init",
    "dwbi:eda",
    "dwbi:generate:schema",
    "dwbi:generate:all",
    "dwbi:test:schema",
    "dwbi:test:etl",
    "dwbi:test:cli",
    "dwbi:test:dw",
    "dwbi:test",
    "dwbi:check",
]


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(RUN_PY), *args],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
    )


def test_run_py_exists_and_lists_all_commands():
    assert RUN_PY.exists(), "File custom CLI run.py belum dibuat di root proyek."
    res = run_cli("dwbi:list")
    assert res.returncode == 0, f"dwbi:list gagal: {res.stderr}"
    for cmd in REQUIRED_COMMANDS:
        assert cmd in res.stdout, f"Command {cmd} tidak tercantum di output dwbi:list"


def test_cli_unknown_command_fails_gracefully():
    res = run_cli("dwbi:tidak_ada")
    assert res.returncode != 0, "Command tidak dikenal harus mengembalikan exit code != 0"
    assert "dwbi:list" in (res.stdout + res.stderr), "Pesan error harus mengarahkan ke dwbi:list"


def test_cli_env_check_passes():
    res = run_cli("dwbi:env")
    assert res.returncode == 0, f"dwbi:env gagal: {res.stdout}\n{res.stderr}"
    assert "DataCoSupplyChainDataset.csv" in res.stdout
    assert "PostgreSQL" in res.stdout


def test_cli_generate_schema_produces_png():
    res = run_cli("dwbi:generate:schema")
    assert res.returncode == 0, f"dwbi:generate:schema gagal: {res.stdout}\n{res.stderr}"
    png = ROOT_DIR / "docs" / "star_schema.png"
    assert png.exists() and png.stat().st_size > 20_000


def test_readme_documents_setup_and_all_commands():
    assert README_MD.exists(), "File README.md belum dibuat di root proyek."
    content = README_MD.read_text(encoding="utf-8")
    for cmd in REQUIRED_COMMANDS:
        assert cmd in content, f"Command {cmd} belum didokumentasikan di README.md"
    assert "Docker" in content and "Tanpa Docker" in content, (
        "README.md harus memuat panduan setup fleksibel (Docker dan Tanpa Docker)."
    )
    assert "Pentaho" in content, "README.md harus memuat panduan uji Pentaho."
