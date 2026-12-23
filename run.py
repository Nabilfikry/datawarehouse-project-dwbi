#!/usr/bin/env python3
"""
Custom CLI Runner — Tugas Besar DWBI 2026 (Logistik & Supply Chain)

Contoh penggunaan:
  Linux/macOS : python3 run.py dwbi:list
                python3 run.py dwbi:test
  Windows     : py run.py dwbi:list
                py run.py dwbi:test
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))


def get_venv_python() -> Path:
    if os.name == "nt":
        candidate = ROOT_DIR / ".venv" / "Scripts" / "python.exe"
    else:
        candidate = ROOT_DIR / ".venv" / "bin" / "python"
    return candidate if candidate.exists() else Path(sys.executable)


def run_cmd(cmd: list[str], label: str) -> int:
    print(f"\n==> [{label}] {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=ROOT_DIR)
    return res.returncode


def cmd_list(_extra: list[str]) -> int:
    print("Daftar Custom Command DWBI 2026 (gunakan `python3 run.py <command>` atau `py run.py <command>`):\n")
    for name, (_, desc) in COMMANDS.items():
        print(f"  {name:24s} {desc}")
    print("\nOpsi tambahan untuk `dwbi:test`:")
    print("  --with-dw                Sertakan test output isi Data Warehouse (dijalankan setelah ETL Pentaho)")
    return 0


def cmd_setup(_extra: list[str]) -> int:
    venv_dir = ROOT_DIR / ".venv"
    if not venv_dir.exists():
        rc = run_cmd([sys.executable, "-m", "venv", ".venv"], "Buat virtualenv .venv")
        if rc != 0:
            return rc
    py = str(get_venv_python())
    rc = run_cmd([py, "-m", "pip", "install", "--upgrade", "pip"], "Upgrade pip")
    if rc != 0:
        return rc
    return run_cmd([py, "-m", "pip", "install", "-r", "requirements.txt"], "Install requirements.txt")


def cmd_env(_extra: list[str]) -> int:
    from db_utils import get_db_config, ping_database, resolve_connection_mode

    cfg = get_db_config()
    venv_py = get_venv_python()
    print("=== Cek Environment Proyek DWBI 2026 ===")
    print(f"Python aktif    : {sys.executable}")
    print(f"Python .venv    : {venv_py} ({'OK' if '.venv' in str(venv_py) else 'BELUM DIBUAT -> jalankan dwbi:setup'})")
    print(f"File .env       : {'ADA' if (ROOT_DIR / '.env').exists() else 'Belum ada (pakai default/.env.example)'}")

    dataco = ROOT_DIR / "docs" / "DataCoSupplyChainDataset.csv"
    lpi = ROOT_DIR / "Dataset" / "API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084" / "API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084.csv"
    print(f"Dataset Utama   : DataCoSupplyChainDataset.csv -> {'OK' if dataco.exists() else 'MISSING'}")
    print(f"Dataset LPI     : API_LP.LPI.OVRL.XQ...csv     -> {'OK' if lpi.exists() else 'MISSING'}")
    print(f"Docker CLI      : {'OK' if shutil.which('docker') else 'Tidak terpasang (mode non-Docker tetap didukung)'}")
    print(f"Browser PNG     : {'OK' if (shutil.which('google-chrome') or shutil.which('chromium')) else 'Chrome/Chromium tidak ditemukan'}")

    try:
        mode = resolve_connection_mode(cfg)
        ping = ping_database()
        short_ver = ping.splitlines()[0][:60] if ping else "Connected"
        print(
            f"PostgreSQL      : OK (mode={mode}, host={cfg['host']}:{cfg['port']}, "
            f"db={cfg['db']}, ssl={cfg['sslmode']}, user={cfg['user']}) -> {short_ver}"
        )
        return 0
    except Exception as exc:
        print(f"PostgreSQL      : GAGAL ({exc})")
        return 1


def cmd_db_init(_extra: list[str]) -> int:
    from db_utils import ensure_database_exists, execute_sql_file, get_db_config, resolve_connection_mode

    cfg = get_db_config()
    mode = resolve_connection_mode(cfg)
    print(f"==> [DB Init] Mode koneksi: {mode} | Target DB: {cfg['db']} | Schema: {cfg['schema']}")
    created = ensure_database_exists()
    print(f"Database '{cfg['db']}': {'baru dibuat' if created else 'sudah ada'}")
    ddl_path = ROOT_DIR / "sql" / "ddl_star_schema.sql"
    execute_sql_file(ddl_path)
    print(f"DDL berhasil dieksekusi: {ddl_path.name}")
    return 0


def cmd_eda(_extra: list[str]) -> int:
    py = str(get_venv_python())
    rc = run_cmd([py, "scripts/eda_utama.py"], "EDA Data Utama (DataCo)")
    if rc != 0:
        return rc
    return run_cmd([py, "scripts/eda_lpi.py"], "EDA Data Pendukung (World Bank LPI)")


def cmd_generate_schema(_extra: list[str]) -> int:
    py = str(get_venv_python())
    return run_cmd([py, "scripts/generate_star_schema_png.py"], "Generate docs/star_schema.png")


def cmd_generate_all(extra: list[str]) -> int:
    for fn in (cmd_eda, cmd_generate_schema):
        rc = fn(extra)
        if rc != 0:
            return rc
    return 0


def _run_pytest(targets: list[str], extra: list[str]) -> int:
    py = str(get_venv_python())
    cmd = [py, "-m", "pytest", *targets, "-v", *extra]
    return run_cmd(cmd, f"Pytest ({', '.join(targets)})")


def cmd_test_schema(extra: list[str]) -> int:
    return _run_pytest(["tests/test_star_schema.py"], extra)


def cmd_test_etl(extra: list[str]) -> int:
    return _run_pytest(["tests/test_pentaho_etl_files.py"], extra)


def cmd_test_cli(extra: list[str]) -> int:
    return _run_pytest(["tests/test_cli.py"], extra)


def cmd_test_dw(extra: list[str]) -> int:
    return _run_pytest(["tests/test_dw_etl_output.py"], extra)


def cmd_test(extra: list[str]) -> int:
    with_dw = "--with-dw" in extra
    pytest_args = [a for a in extra if a != "--with-dw"]
    targets = [
        "tests/test_star_schema.py",
        "tests/test_pentaho_etl_files.py",
        "tests/test_aiven_cloud_config.py",
        "tests/test_cli.py",
        "tests/test_kpi_docs.py",
    ]
    if with_dw:
        targets.append("tests/test_dw_etl_output.py")
    return _run_pytest(targets, pytest_args)


def cmd_check(extra: list[str]) -> int:
    for fn in (cmd_env, cmd_generate_schema, cmd_test):
        rc = fn(extra)
        if rc != 0:
            return rc
    return 0


COMMANDS = {
    "dwbi:list": (cmd_list, "Tampilkan daftar seluruh command custom proyek"),
    "dwbi:setup": (cmd_setup, "Buat virtual environment .venv dan install requirements.txt"),
    "dwbi:env": (cmd_env, "Cek kesiapan Python, dataset, dan koneksi PostgreSQL (Docker/non-Docker)"),
    "dwbi:db:init": (cmd_db_init, "Buat database dwbi_logistics dan eksekusi sql/ddl_star_schema.sql"),
    "dwbi:eda": (cmd_eda, "Jalankan EDA data utama (DataCo) dan data pendukung (World Bank LPI)"),
    "dwbi:generate:schema": (cmd_generate_schema, "Generate diagram PNG Star Schema (docs/star_schema.png)"),
    "dwbi:generate:all": (cmd_generate_all, "Jalankan seluruh generator proyek (EDA + PNG Star Schema)"),
    "dwbi:test:schema": (cmd_test_schema, "Uji Star Schema PostgreSQL, FK, seed data, dan PNG"),
    "dwbi:test:etl": (cmd_test_etl, "Uji struktur XML, encoding, dan hop seluruh file Pentaho (.ktr/.kjb)"),
    "dwbi:test:cli": (cmd_test_cli, "Uji seluruh command custom CLI dan kelengkapan README.md"),
    "dwbi:test:dw": (cmd_test_dw, "Uji output isi Data Warehouse & 6 KPI (jalankan SETELAH uji ETL Pentaho)"),
    "dwbi:test": (cmd_test, "Jalankan semua test kesiapan (tambahkan --with-dw untuk uji isi DW)"),
    "dwbi:check": (cmd_check, "Pipeline cek cepat: dwbi:env -> dwbi:generate:schema -> dwbi:test"),
}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] in ("-h", "--help", "help"):
        return cmd_list([])

    command = argv[1]
    extra = argv[2:]
    if command not in COMMANDS:
        print(f"Error: Command '{command}' tidak dikenal.", file=sys.stderr)
        print("Jalankan `python3 run.py dwbi:list` untuk melihat daftar command yang tersedia.", file=sys.stderr)
        return 2

    handler, _ = COMMANDS[command]
    return handler(extra)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
