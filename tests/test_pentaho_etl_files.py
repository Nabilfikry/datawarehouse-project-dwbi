"""
Test-First (TDD) Suite untuk Fase 4: Validasi struktur file Pentaho ETL (.ktr & .kjb).
Memastikan seluruh file Pentaho valid XML, bebas step/hop menggantung,
menggunakan encoding tepat, serta memakai koneksi PostgreSQL terparameterisasi.
"""

import xml.etree.ElementTree as ET
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ETL_DIR = ROOT_DIR / "etl"

EXPECTED_KTRS = [
    "01_load_dim_customer.ktr",
    "02_load_dim_product.ktr",
    "03_load_dim_location.ktr",
    "04_load_dim_shipping.ktr",
    "05_load_dim_country_lpi.ktr",
    "06_load_fact_order_shipment.ktr",
]
EXPECTED_KJB = "00_master_dw_etl.kjb"


def test_pentaho_files_exist():
    for name in EXPECTED_KTRS + [EXPECTED_KJB]:
        p = ETL_DIR / name
        assert p.exists(), f"File Pentaho tidak ditemukan: {p}"
    readme = ETL_DIR / "README_PENTAHO.md"
    assert readme.exists(), "Panduan uji Pentaho etl/README_PENTAHO.md belum dibuat."


def test_ktr_xml_integrity_and_hops():
    for name in EXPECTED_KTRS:
        p = ETL_DIR / name
        tree = ET.parse(p)
        root = tree.getroot()
        assert root.tag == "transformation", f"{name}: root tag harus <transformation>"

        steps = {s.findtext("name") for s in root.findall("./step")}
        assert len(steps) >= 2, f"{name}: minimal harus punya 2 step"

        # Validasi semua hop menunjuk step yang benar-benar ada
        hops = root.findall("./order/hop")
        assert len(hops) >= 1, f"{name}: minimal harus ada 1 hop"
        for h in hops:
            frm = h.findtext("from")
            to = h.findtext("to")
            assert frm in steps, f"{name}: hop 'from' tidak dikenal: {frm}"
            assert to in steps, f"{name}: hop 'to' tidak dikenal: {to}"

        # Validasi koneksi PostgreSQL mengarah ke dwbi_logistics / parameter DW_DB
        conns = root.findall("./connection")
        assert len(conns) >= 1, f"{name}: harus mendefinisikan koneksi PostgreSQL"
        pg_conns = [c for c in conns if c.findtext("type") == "POSTGRESQL"]
        assert pg_conns, f"{name}: koneksi bertipe POSTGRESQL tidak ditemukan"
        for c in pg_conns:
            db_val = c.findtext("database") or ""
            assert ("dwbi_logistics" in db_val) or ("DW_DB" in db_val), (
                f"{name}: database koneksi tidak mengarah ke dwbi_logistics: {db_val}"
            )


def test_dataco_ktrs_use_latin1_encoding():
    dataco_ktrs = [
        "01_load_dim_customer.ktr",
        "02_load_dim_product.ktr",
        "03_load_dim_location.ktr",
        "04_load_dim_shipping.ktr",
        "06_load_fact_order_shipment.ktr",
    ]
    for name in dataco_ktrs:
        text = (ETL_DIR / name).read_text(encoding="utf-8")
        assert "DataCoSupplyChainDataset.csv" in text, f"{name}: tidak membaca DataCoSupplyChainDataset.csv"
        assert "ISO-8859-1" in text or "latin-1" in text.lower(), (
            f"{name}: wajib set encoding ISO-8859-1 / latin-1 untuk DataCo CSV"
        )


def test_lpi_ktr_reads_world_bank_files():
    text = (ETL_DIR / "05_load_dim_country_lpi.ktr").read_text(encoding="utf-8")
    assert "API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084.csv" in text
    assert "Metadata_Country_API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084.csv" in text


def test_location_ktr_uses_country_mapping():
    text = (ETL_DIR / "03_load_dim_location.ktr").read_text(encoding="utf-8")
    assert "country_mapping_es_to_en.csv" in text


def test_master_kjb_orchestrates_all_ktrs():
    p = ETL_DIR / EXPECTED_KJB
    tree = ET.parse(p)
    root = tree.getroot()
    assert root.tag == "job", "Root tag master job harus <job>"

    entries = {e.findtext("name"): e for e in root.findall("./entries/entry")}
    assert "Start" in entries or any(
        e.findtext("type") == "SPECIAL" for e in entries.values()
    ), "Master job harus memiliki entry Start"

    kjb_text = p.read_text(encoding="utf-8")
    for ktr in EXPECTED_KTRS:
        assert ktr in kjb_text, f"{EXPECTED_KJB}: belum memanggil {ktr}"

    for hop in root.findall("./hops/hop"):
        frm = hop.findtext("from")
        to = hop.findtext("to")
        assert frm in entries, f"{EXPECTED_KJB}: hop 'from' tidak dikenal: {frm}"
        assert to in entries, f"{EXPECTED_KJB}: hop 'to' tidak dikenal: {to}"
