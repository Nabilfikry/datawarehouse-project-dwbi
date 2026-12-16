"""
Acceptance Test Suite untuk Output Data Warehouse (dijalankan SETELAH uji ETL Pentaho).
Fleksibel berjalan dengan Docker PostgreSQL maupun PostgreSQL lokal/cloud.
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from db_utils import get_db_config, run_sql_query  # noqa: E402

SCHEMA = get_db_config()["schema"]


def test_dimension_row_counts():
    counts = {
        "dim_customer": 20652,
        "dim_product": 118,
        "dim_location": 3772,
    }
    for tbl, expected in counts.items():
        actual = int(run_sql_query(f"SELECT COUNT(*) FROM {SCHEMA}.{tbl};"))
        assert actual == expected, f"{tbl}: expected {expected} rows, got {actual}"

    lpi_cnt = int(run_sql_query(f"SELECT COUNT(*) FROM {SCHEMA}.dim_country_lpi WHERE lpi_sk > 0;"))
    assert lpi_cnt >= 450, f"dim_country_lpi terisi terlalu sedikit: {lpi_cnt}"


def test_fact_and_order_view_counts():
    fact_cnt = int(run_sql_query(f"SELECT COUNT(*) FROM {SCHEMA}.fact_order_shipment;"))
    assert fact_cnt == 180519, f"Expected 180519 items, got {fact_cnt}"

    ord_cnt = int(run_sql_query(f"SELECT COUNT(*) FROM {SCHEMA}.vw_order_shipment;"))
    assert ord_cnt == 65752, f"Expected 65752 unique orders, got {ord_cnt}"


def test_lpi_join_coverage_in_dw():
    matched_orders = int(
        run_sql_query(f"SELECT COUNT(*) FROM {SCHEMA}.vw_order_shipment WHERE lpi_sk > 0;")
    )
    assert matched_orders == 65625, (
        f"Expected 65625 orders matched to LPI (99.81%), got {matched_orders}"
    )


def test_kpi_summary_matches_eda_baseline():
    raw = run_sql_query(
        f"SELECT kpi_no || '|' || actual_value || '|' || status FROM {SCHEMA}.vw_kpi_summary ORDER BY kpi_no;"
    )
    rows = {}
    for line in raw.splitlines():
        no, val, status = line.split("|")
        rows[int(no)] = (float(val), status)

    assert rows[1] == (42.69, "Tidak Tercapai")
    assert rows[2] == (3.50, "Tidak Tercapai")
    assert rows[3] == (0.57, "Tidak Tercapai")
    assert rows[4] == (4.34, "Tercapai")
    assert rows[5] == (54.82, "Tidak Tercapai")
    assert rows[6] == (42.59, "Tidak Tercapai")
