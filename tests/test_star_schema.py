"""
Test-First (TDD) Suite untuk Fase 3: Star Schema PostgreSQL & Diagram PNG.
Fleksibel berjalan baik dengan Docker PostgreSQL maupun PostgreSQL lokal/cloud.
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from db_utils import get_db_config, resolve_connection_mode, run_sql_query  # noqa: E402

CFG = get_db_config()
DB_NAME = CFG["db"]
SCHEMA = CFG["schema"]


def test_postgres_connection_available():
    mode = resolve_connection_mode(CFG)
    assert mode in ("docker", "tcp", "psql")
    out = run_sql_query("SELECT 1;", db="postgres")
    assert out == "1", f"Koneksi PostgreSQL ({mode}) gagal merespons."


def test_database_and_schema_exist():
    out = run_sql_query(f"SELECT 1 FROM pg_database WHERE datname = '{DB_NAME}';", db="postgres")
    assert out == "1", f"Database {DB_NAME} belum dibuat."

    schema_out = run_sql_query(
        f"SELECT schema_name FROM information_schema.schemata WHERE schema_name = '{SCHEMA}';"
    )
    assert schema_out == SCHEMA, f"Schema {SCHEMA} belum ada di database {DB_NAME}."


def test_all_tables_and_views_exist():
    expected_tables = {
        "dim_date",
        "dim_customer",
        "dim_product",
        "dim_location",
        "dim_shipping",
        "dim_country_lpi",
        "fact_order_shipment",
    }
    tables_raw = run_sql_query(
        f"SELECT table_name FROM information_schema.tables "
        f"WHERE table_schema = '{SCHEMA}' AND table_type = 'BASE TABLE';"
    )
    actual_tables = set(tables_raw.splitlines()) if tables_raw else set()
    assert expected_tables.issubset(actual_tables), (
        f"Tabel hilang: {expected_tables - actual_tables}"
    )

    expected_views = {"vw_order_shipment", "vw_kpi_summary"}
    views_raw = run_sql_query(
        f"SELECT table_name FROM information_schema.views WHERE table_schema = '{SCHEMA}';"
    )
    actual_views = set(views_raw.splitlines()) if views_raw else set()
    assert expected_views.issubset(actual_views), (
        f"View hilang: {expected_views - actual_views}"
    )


def test_dim_date_and_lpi_seed_populated():
    dim_date_cnt = int(run_sql_query(f"SELECT COUNT(*) FROM {SCHEMA}.dim_date;"))
    assert dim_date_cnt == 1461, f"Expected 1461 hari (2015-2018), got {dim_date_cnt}"

    unk_row = run_sql_query(
        f"SELECT country_iso3 || '|' || lpi_tier FROM {SCHEMA}.dim_country_lpi WHERE lpi_sk = 0;"
    )
    assert unk_row == "UNK|Unknown", f"Fallback row lpi_sk=0 tidak valid: {unk_row}"


def test_fact_foreign_keys_complete():
    fk_raw = run_sql_query(
        f"""
        SELECT DISTINCT ccu.table_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.constraint_column_usage ccu
          ON tc.constraint_name = ccu.constraint_name
         AND tc.table_schema = ccu.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
          AND tc.table_schema = '{SCHEMA}'
          AND tc.table_name = 'fact_order_shipment';
        """
    )
    referenced_dims = set(fk_raw.splitlines()) if fk_raw else set()
    expected_dims = {
        "dim_date",
        "dim_customer",
        "dim_product",
        "dim_location",
        "dim_shipping",
        "dim_country_lpi",
    }
    assert expected_dims == referenced_dims, (
        f"FK Star Schema tidak lengkap. Diharapkan {expected_dims}, aktual {referenced_dims}"
    )


def test_star_schema_png_generated():
    png_path = ROOT_DIR / "docs" / "star_schema.png"
    assert png_path.exists(), "File docs/star_schema.png belum dibuat untuk Bab 4 laporan."
    assert png_path.stat().st_size > 20_000, "Ukuran docs/star_schema.png terlalu kecil / tidak valid."
    with open(png_path, "rb") as f:
        sig = f.read(8)
    assert sig == b"\x89PNG\r\n\x1a\n", "docs/star_schema.png bukan file PNG yang valid."
