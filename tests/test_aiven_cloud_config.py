"""
Test-First (TDD) Suite untuk Migrasi Aiven Cloud PostgreSQL (Tanpa Docker).
Memastikan:
1. scripts/db_utils.py mendukung SSL (DW_SSLMODE) dan tidak bergantung pada database 'postgres'.
2. .env.example mengarah ke Aiven Cloud tanpa kredensial sensitif hardcoded.
3. Seluruh file Pentaho (.kjb & .ktr) terkonfigurasi untuk Aiven (SSL + batch insert cepat over WAN).
4. README.md dan etl/README_PENTAHO.md mendokumentasikan alur Aiven tanpa Docker.
"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ETL_DIR = ROOT_DIR / "etl"
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import db_utils  # noqa: E402

AIVEN_HOST = "dwbi-service-dwbi-project.i.aivencloud.com"
AIVEN_PORT = "13790"
AIVEN_DB = "defaultdb"
AIVEN_USER = "avnadmin"

ALL_PENTAHO_FILES = [
    "00_master_dw_etl.kjb",
    "01_load_dim_customer.ktr",
    "02_load_dim_product.ktr",
    "03_load_dim_location.ktr",
    "04_load_dim_shipping.ktr",
    "05_load_dim_country_lpi.ktr",
    "06_load_fact_order_shipment.ktr",
]

ALL_KTR_FILES = ALL_PENTAHO_FILES[1:]


def test_db_utils_supports_sslmode_and_aiven_auto_ssl(monkeypatch):
    monkeypatch.setattr(
        db_utils,
        "load_env_file",
        lambda: {
            "DW_CONNECTION_MODE": "tcp",
            "DW_HOST": AIVEN_HOST,
            "DW_PORT": AIVEN_PORT,
            "DW_DB": AIVEN_DB,
            "DW_USER": AIVEN_USER,
            "DW_PASSWORD": "dummy_password",
        },
    )
    cfg = db_utils.get_db_config()
    assert cfg.get("sslmode") == "require", (
        "Host *.aivencloud.com harus otomatis memakai sslmode='require'."
    )

    monkeypatch.setattr(
        db_utils,
        "load_env_file",
        lambda: {
            "DW_HOST": "localhost",
            "DW_SSLMODE": "disable",
        },
    )
    cfg_local = db_utils.get_db_config()
    assert cfg_local.get("sslmode") == "disable", "DW_SSLMODE eksplisit harus dihormati."


def test_db_utils_has_ping_database_without_requiring_postgres_db(monkeypatch):
    assert hasattr(db_utils, "ping_database"), (
        "db_utils.py harus menyediakan helper ping_database() agar tidak hardcode db='postgres'."
    )
    called_dbs = []

    def fake_run_sql_query(sql, db=None):
        called_dbs.append(db)
        if db == "defaultdb":
            return "PostgreSQL 18.7"
        raise RuntimeError(f"database {db} does not exist")

    monkeypatch.setattr(db_utils, "get_db_config", lambda: {"db": "defaultdb"})
    monkeypatch.setattr(db_utils, "run_sql_query", fake_run_sql_query)

    ver = db_utils.ping_database()
    assert "PostgreSQL" in ver
    assert called_dbs == ["defaultdb"], (
        f"ping_database() harus mencoba target DB dulu, bukan hardcode 'postgres': {called_dbs}"
    )


def test_env_example_configured_for_aiven_without_secrets():
    env_example = (ROOT_DIR / ".env.example").read_text(encoding="utf-8")
    assert AIVEN_HOST in env_example
    assert f"DW_PORT={AIVEN_PORT}" in env_example
    assert f"DW_DB={AIVEN_DB}" in env_example
    assert f"DW_USER={AIVEN_USER}" in env_example
    assert "DW_SSLMODE=require" in env_example
    assert "DW_PASSWORD=CHANGE_ME" in env_example


def test_all_pentaho_files_configured_for_aiven_ssl_and_batching():
    for name in ALL_PENTAHO_FILES:
        tree = ET.parse(ETL_DIR / name)
        root = tree.getroot()

        params = {
            p.findtext("name"): (p.findtext("default_value") or "")
            for p in root.findall(".//parameters/parameter")
        }
        assert params.get("DW_HOST") == AIVEN_HOST, f"{name}: DW_HOST default harus Aiven"
        assert params.get("DW_PORT") == AIVEN_PORT, f"{name}: DW_PORT default harus {AIVEN_PORT}"
        assert params.get("DW_DB") == AIVEN_DB, f"{name}: DW_DB default harus {AIVEN_DB}"
        assert params.get("DW_USER") == AIVEN_USER, f"{name}: DW_USER default harus {AIVEN_USER}"
        assert params.get("DW_SSLMODE") == "require", f"{name}: DW_SSLMODE default harus require"
        assert params.get("DW_PASSWORD") == "", f"{name}: DW_PASSWORD dilarang di-hardcode"

        attrs = {
            a.findtext("code"): a.findtext("attribute")
            for a in root.findall("./connection/attributes/attribute")
        }
        assert attrs.get("EXTRA_OPTION_POSTGRESQL.sslmode") == "${DW_SSLMODE}", (
            f"{name}: koneksi PostgreSQL wajib set EXTRA_OPTION_POSTGRESQL.sslmode=${{DW_SSLMODE}}"
        )
        assert attrs.get("EXTRA_OPTION_POSTGRESQL.reWriteBatchedInserts") == "true", (
            f"{name}: wajib aktifkan reWriteBatchedInserts=true agar batch insert cepat ke Aiven cloud"
        )


def test_pentaho_ktrs_use_cloud_fast_batched_table_output():
    for name in ALL_KTR_FILES:
        tree = ET.parse(ETL_DIR / name)
        root = tree.getroot()
        step_types = {s.findtext("type") for s in root.findall("./step")}
        assert "InsertUpdate" not in step_types, (
            f"{name}: hindari InsertUpdate row-by-row karena terlalu lambat over WAN ke Aiven; "
            "gunakan TableOutput batched."
        )
        table_outputs = [s for s in root.findall("./step") if s.findtext("type") == "TableOutput"]
        assert len(table_outputs) == 1, f"{name}: harus memiliki tepat 1 step TableOutput"
        assert table_outputs[0].findtext("use_batch") == "Y", (
            f"{name}: TableOutput wajib aktifkan use_batch=Y"
        )

    fact_tree = ET.parse(ETL_DIR / "06_load_fact_order_shipment.ktr")
    fact_out = [
        s for s in fact_tree.getroot().findall("./step") if s.findtext("type") == "TableOutput"
    ][0]
    assert fact_out.findtext("truncate") == "Y", (
        "06_load_fact_order_shipment.ktr wajib truncate=Y agar idempoten dan cepat saat re-run."
    )


def test_docs_document_aiven_without_docker():
    readme = (ROOT_DIR / "README.md").read_text(encoding="utf-8")
    pentaho_readme = (ETL_DIR / "README_PENTAHO.md").read_text(encoding="utf-8")
    assert "Aiven" in readme and AIVEN_HOST in readme
    assert "Aiven" in pentaho_readme and AIVEN_HOST in pentaho_readme
