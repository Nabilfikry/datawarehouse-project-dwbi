"""
Test-First (TDD) Suite untuk kelengkapan & konsistensi dokumentasi BSC & 6 KPI.
Memastikan KPI ditulis eksplisit dan konsisten di docs/bsc_dan_kpi.md, README.md,
docs/roadmap_pengerjaan.md, dan context.md.
"""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BSC_KPI_DOC = ROOT_DIR / "docs" / "bsc_dan_kpi.md"
README_MD = ROOT_DIR / "README.md"
ROADMAP_MD = ROOT_DIR / "docs" / "roadmap_pengerjaan.md"
CONTEXT_MD = ROOT_DIR / "context.md"

KPI_CODES = ["KPI-1", "KPI-2", "KPI-3", "KPI-4", "KPI-5", "KPI-6"]
KPI_ACTUALS = ["42,69%", "3,50", "+0,57", "4,34%", "54,82%", "42,59%"]
KPI_TARGETS = ["85%", "3,00", "0,00", "5,00%", "15%", "75%"]


def test_dedicated_bsc_kpi_doc_exists_and_is_explicit():
    assert BSC_KPI_DOC.exists(), "Dokumen khusus docs/bsc_dan_kpi.md belum dibuat."
    text = BSC_KPI_DOC.read_text(encoding="utf-8")
    assert "Proses Internal" in text
    assert "65.752" in text and "62.897" in text
    for code in KPI_CODES:
        assert code in text, f"{code} tidak tercantum di docs/bsc_dan_kpi.md"
    for val in KPI_ACTUALS:
        assert val in text, f"Angka aktual {val} tidak tercantum di docs/bsc_dan_kpi.md"
    for tgt in KPI_TARGETS:
        assert tgt in text, f"Target {tgt} tidak tercantum di docs/bsc_dan_kpi.md"
    assert "Tercapai" in text and "Tidak Tercapai" in text
    assert "vw_order_shipment" in text and "vw_kpi_summary" in text
    assert "Tujuan Bisnis" in text and "Keputusan Eksekutif" in text
    assert "proaktif" in text.lower() and "internal" in text.lower() and "eksternal" in text.lower()


def test_readme_contains_explicit_kpi_details():
    text = README_MD.read_text(encoding="utf-8")
    assert "docs/bsc_dan_kpi.md" in text, "README.md harus menautkan docs/bsc_dan_kpi.md"
    for code in KPI_CODES:
        assert code in text, f"{code} belum ditulis eksplisit di README.md"
    for val in KPI_ACTUALS:
        assert val in text, f"Angka aktual {val} belum tercantum di README.md"
    for tgt in KPI_TARGETS:
        assert tgt in text, f"Target {tgt} belum tercantum di README.md"
    assert "Formula" in text or "Rumus" in text
    assert "Tujuan Bisnis" in text and "Keputusan Eksekutif" in text


def test_roadmap_and_context_reference_bsc_kpi_doc():
    roadmap_text = ROADMAP_MD.read_text(encoding="utf-8")
    context_text = CONTEXT_MD.read_text(encoding="utf-8")
    assert "bsc_dan_kpi.md" in roadmap_text, "docs/roadmap_pengerjaan.md harus merujuk docs/bsc_dan_kpi.md"
    assert "bsc_dan_kpi.md" in context_text, "context.md harus merujuk docs/bsc_dan_kpi.md"
    for code in KPI_CODES:
        assert code in roadmap_text, f"{code} belum eksplisit di docs/roadmap_pengerjaan.md"
