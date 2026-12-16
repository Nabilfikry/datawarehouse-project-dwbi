#!/usr/bin/env python3
"""
Generate diagram Star Schema resolusi tinggi (docs/star_schema.png)
untuk Bab 4 Laporan Tugas Besar DWBI 2026 menggunakan Chromium headless.
"""

import subprocess
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PNG = ROOT_DIR / "docs" / "star_schema.png"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1600px;
    height: 1060px;
    background: #f8fafc;
    font-family: 'Segoe UI', Roboto, Arial, sans-serif;
    color: #0f172a;
    position: relative;
    overflow: hidden;
  }
  .header {
    padding: 20px 36px 12px;
    background: #0f172a;
    color: #f8fafc;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .header h1 { font-size: 22px; font-weight: 700; letter-spacing: 0.2px; }
  .header p { font-size: 13px; color: #94a3b8; margin-top: 3px; }
  .badge-hdr {
    background: #1e293b;
    border: 1px solid #334155;
    padding: 7px 14px;
    border-radius: 6px;
    font-size: 12px;
    color: #e2e8f0;
  }
  .canvas {
    position: relative;
    width: 1600px;
    height: 985px;
  }
  svg.lines {
    position: absolute;
    inset: 0;
    width: 1600px;
    height: 985px;
    pointer-events: none;
  }
  .tbl {
    position: absolute;
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
    overflow: hidden;
    font-size: 12px;
  }
  .tbl.fact {
    border: 2.5px solid #1d4ed8;
    box-shadow: 0 8px 24px rgba(29, 78, 216, 0.16);
  }
  .tbl.lpi {
    border: 2px solid #0f766e;
  }
  .tbl-head {
    padding: 8px 12px;
    font-weight: 700;
    font-size: 13px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #1e293b;
    color: #ffffff;
  }
  .tbl.fact .tbl-head { background: #1d4ed8; }
  .tbl.lpi .tbl-head { background: #0f766e; }
  .tbl-tag {
    font-size: 10px;
    font-weight: 600;
    padding: 2px 6px;
    border-radius: 4px;
    background: rgba(255,255,255,0.2);
  }
  .tbl-body { padding: 6px 0; }
  .row {
    display: flex;
    justify-content: space-between;
    padding: 3px 12px;
    border-bottom: 1px solid #f1f5f9;
    line-height: 1.35;
  }
  .row:last-child { border-bottom: none; }
  .col-name { font-family: 'Consolas', 'Fira Code', monospace; font-size: 11.5px; }
  .col-type { color: #64748b; font-family: 'Consolas', monospace; font-size: 10.5px; margin-left: 8px; }
  .key {
    display: inline-block;
    font-size: 9.5px;
    font-weight: 700;
    padding: 1px 4px;
    border-radius: 3px;
    margin-right: 5px;
  }
  .pk { background: #fef3c7; color: #92400e; border: 1px solid #f59e0b; }
  .fk { background: #dbeafe; color: #1e40af; border: 1px solid #60a5fa; }
  .dd { background: #ede9fe; color: #5b21b6; border: 1px solid #a78bfa; }
  .sec-div {
    background: #f8fafc;
    color: #475569;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    padding: 4px 12px;
    border-top: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
  }
  .legend {
    position: absolute;
    bottom: 16px;
    left: 36px;
    right: 36px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 11.5px;
    color: #334155;
  }
</style>
</head>
<body>
  <div class="header">
    <div>
      <h1>Star Schema Data Warehouse — Logistik &amp; Supply Chain (dw_logistics)</h1>
      <p>RDBMS: PostgreSQL | Sumber Utama: DataCoSupplyChainDataset (180.519 items / 65.752 orders) | Pendukung: World Bank LPI 2014–2018</p>
    </div>
    <div class="badge-hdr">Perspektif BSC: Proses Internal | Grain Fact: Order Item</div>
  </div>

  <div class="canvas">
    <svg class="lines" viewBox="0 0 1600 985">
      <defs>
        <marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 Z" fill="#475569" />
        </marker>
        <marker id="arrow-lpi" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 Z" fill="#0f766e" />
        </marker>
      </defs>
      <!-- dim_date (top-left) -> order_date_key & shipping_date_key -->
      <path d="M 415 120 L 505 120 L 505 182 L 575 182" fill="none" stroke="#475569" stroke-width="2" marker-end="url(#arrow)" />
      <path d="M 415 142 L 490 142 L 490 205 L 575 205" fill="none" stroke="#475569" stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#arrow)" />
      <text x="425" y="110" font-size="10.5" fill="#334155" font-weight="600">Role-Playing (2 FK)</text>

      <!-- dim_customer (mid-left) -> customer_sk -->
      <path d="M 415 430 L 520 430 L 520 228 L 575 228" fill="none" stroke="#475569" stroke-width="2" marker-end="url(#arrow)" />

      <!-- dim_product (bottom-left) -> product_sk -->
      <path d="M 415 725 L 538 725 L 538 251 L 575 251" fill="none" stroke="#475569" stroke-width="2" marker-end="url(#arrow)" />

      <!-- dim_location (top-right) -> location_sk -->
      <path d="M 1185 130 L 1095 130 L 1095 274 L 1025 274" fill="none" stroke="#475569" stroke-width="2" marker-end="url(#arrow)" />

      <!-- dim_shipping (mid-right) -> shipping_sk -->
      <path d="M 1185 430 L 1075 430 L 1075 297 L 1025 297" fill="none" stroke="#475569" stroke-width="2" marker-end="url(#arrow)" />

      <!-- dim_country_lpi (bottom-right) -> lpi_sk -->
      <path d="M 1185 715 L 1055 715 L 1055 320 L 1025 320" fill="none" stroke="#0f766e" stroke-width="2.2" marker-end="url(#arrow-lpi)" />
      <text x="1085" y="705" font-size="10.5" fill="#0f766e" font-weight="700">Eksternal LPI</text>
    </svg>

    <!-- LEFT: dim_date -->
    <div class="tbl" style="left: 36px; top: 24px; width: 379px;">
      <div class="tbl-head"><span>dim_date</span><span class="tbl-tag">DIM (1.461 rows)</span></div>
      <div class="tbl-body">
        <div class="row"><span class="col-name"><span class="key pk">PK</span>date_key</span><span class="col-type">INTEGER (YYYYMMDD)</span></div>
        <div class="row"><span class="col-name">full_date</span><span class="col-type">DATE</span></div>
        <div class="row"><span class="col-name">day_of_month / day_of_week</span><span class="col-type">SMALLINT</span></div>
        <div class="row"><span class="col-name">day_name / is_weekend</span><span class="col-type">VARCHAR / BOOL</span></div>
        <div class="row"><span class="col-name">week_of_year / month_num</span><span class="col-type">SMALLINT</span></div>
        <div class="row"><span class="col-name">month_name / quarter_num</span><span class="col-type">VARCHAR / SMALLINT</span></div>
        <div class="row"><span class="col-name">year_num / year_month</span><span class="col-type">SMALLINT / CHAR(7)</span></div>
      </div>
    </div>

    <!-- LEFT: dim_customer -->
    <div class="tbl" style="left: 36px; top: 326px; width: 379px;">
      <div class="tbl-head"><span>dim_customer</span><span class="tbl-tag">DIM (20.652 rows)</span></div>
      <div class="tbl-body">
        <div class="row"><span class="col-name"><span class="key pk">PK</span>customer_sk</span><span class="col-type">SERIAL</span></div>
        <div class="row"><span class="col-name">customer_id (NK)</span><span class="col-type">INTEGER</span></div>
        <div class="row"><span class="col-name">customer_full_name</span><span class="col-type">VARCHAR(150)</span></div>
        <div class="row"><span class="col-name">customer_segment</span><span class="col-type">VARCHAR(30)</span></div>
        <div class="row"><span class="col-name">customer_city / state</span><span class="col-type">VARCHAR</span></div>
        <div class="row"><span class="col-name">customer_country / zipcode</span><span class="col-type">VARCHAR</span></div>
        <div class="row"><span class="col-name">customer_latitude / longitude</span><span class="col-type">NUMERIC(10,6)</span></div>
      </div>
    </div>

    <!-- LEFT: dim_product -->
    <div class="tbl" style="left: 36px; top: 626px; width: 379px;">
      <div class="tbl-head"><span>dim_product</span><span class="tbl-tag">DIM (118 rows)</span></div>
      <div class="tbl-body">
        <div class="row"><span class="col-name"><span class="key pk">PK</span>product_sk</span><span class="col-type">SERIAL</span></div>
        <div class="row"><span class="col-name">product_card_id (NK)</span><span class="col-type">INTEGER</span></div>
        <div class="row"><span class="col-name">product_name</span><span class="col-type">VARCHAR(200)</span></div>
        <div class="row"><span class="col-name">category_id / category_name</span><span class="col-type">INT / VARCHAR</span></div>
        <div class="row"><span class="col-name">department_id / department_name</span><span class="col-type">INT / VARCHAR</span></div>
        <div class="row"><span class="col-name">product_price</span><span class="col-type">NUMERIC(12,2)</span></div>
      </div>
    </div>

    <!-- CENTER: fact_order_shipment -->
    <div class="tbl fact" style="left: 575px; top: 44px; width: 450px;">
      <div class="tbl-head"><span>fact_order_shipment</span><span class="tbl-tag">FACT (180.519 rows)</span></div>
      <div class="tbl-body">
        <div class="row"><span class="col-name"><span class="key pk">PK</span>shipment_fact_sk</span><span class="col-type">BIGSERIAL</span></div>
        <div class="row"><span class="col-name">order_item_id (Grain Key)</span><span class="col-type">INTEGER UNIQUE</span></div>
        <div class="row"><span class="col-name"><span class="key dd">DD</span>order_id</span><span class="col-type">INTEGER (65.752 unik)</span></div>
        <div class="sec-div">Foreign Keys (Ke 6 Dimensi)</div>
        <div class="row"><span class="col-name"><span class="key fk">FK</span>order_date_key</span><span class="col-type">INT → dim_date</span></div>
        <div class="row"><span class="col-name"><span class="key fk">FK</span>shipping_date_key</span><span class="col-type">INT → dim_date</span></div>
        <div class="row"><span class="col-name"><span class="key fk">FK</span>customer_sk</span><span class="col-type">INT → dim_customer</span></div>
        <div class="row"><span class="col-name"><span class="key fk">FK</span>product_sk</span><span class="col-type">INT → dim_product</span></div>
        <div class="row"><span class="col-name"><span class="key fk">FK</span>location_sk</span><span class="col-type">INT → dim_location</span></div>
        <div class="row"><span class="col-name"><span class="key fk">FK</span>shipping_sk</span><span class="col-type">INT → dim_shipping</span></div>
        <div class="row"><span class="col-name"><span class="key fk">FK</span>lpi_sk</span><span class="col-type">INT → dim_country_lpi</span></div>
        <div class="sec-div">Measures Operasional Pengiriman (KPI Proses Internal)</div>
        <div class="row"><span class="col-name">order_hour</span><span class="col-type">SMALLINT (0..23)</span></div>
        <div class="row"><span class="col-name">days_shipping_real / scheduled</span><span class="col-type">SMALLINT</span></div>
        <div class="row"><span class="col-name">delay_days (real - scheduled)</span><span class="col-type">SMALLINT</span></div>
        <div class="row"><span class="col-name">is_on_time / is_late / is_canceled</span><span class="col-type">SMALLINT (0/1)</span></div>
        <div class="row"><span class="col-name">late_delivery_risk</span><span class="col-type">SMALLINT (0/1)</span></div>
        <div class="sec-div">Measures Transaksi &amp; Output Data Mining</div>
        <div class="row"><span class="col-name">order_item_quantity / discount / rate</span><span class="col-type">SMALLINT / NUMERIC</span></div>
        <div class="row"><span class="col-name">sales / order_item_total</span><span class="col-type">NUMERIC(12,2)</span></div>
        <div class="row"><span class="col-name">order_profit_per_order / profit_ratio</span><span class="col-type">NUMERIC</span></div>
        <div class="row"><span class="col-name">predicted_late_prob / predicted_late_flag</span><span class="col-type">NUMERIC / SMALLINT</span></div>
      </div>
    </div>

    <!-- RIGHT: dim_location -->
    <div class="tbl" style="left: 1185px; top: 24px; width: 379px;">
      <div class="tbl-head"><span>dim_location</span><span class="tbl-tag">DIM (3.772 rows)</span></div>
      <div class="tbl-body">
        <div class="row"><span class="col-name"><span class="key pk">PK</span>location_sk</span><span class="col-type">SERIAL</span></div>
        <div class="row"><span class="col-name">market</span><span class="col-type">VARCHAR(50)</span></div>
        <div class="row"><span class="col-name">order_region (trimmed)</span><span class="col-type">VARCHAR(80)</span></div>
        <div class="row"><span class="col-name">order_country_es</span><span class="col-type">VARCHAR(100)</span></div>
        <div class="row"><span class="col-name">order_country_en</span><span class="col-type">VARCHAR(100)</span></div>
        <div class="row"><span class="col-name">country_iso3</span><span class="col-type">CHAR(3)</span></div>
        <div class="row"><span class="col-name">order_state / order_city</span><span class="col-type">VARCHAR</span></div>
      </div>
    </div>

    <!-- RIGHT: dim_shipping -->
    <div class="tbl" style="left: 1185px; top: 332px; width: 379px;">
      <div class="tbl-head"><span>dim_shipping</span><span class="tbl-tag">DIM (~108 rows)</span></div>
      <div class="tbl-body">
        <div class="row"><span class="col-name"><span class="key pk">PK</span>shipping_sk</span><span class="col-type">SERIAL</span></div>
        <div class="row"><span class="col-name">shipping_mode</span><span class="col-type">VARCHAR(30)</span></div>
        <div class="row"><span class="col-name">scheduled_days_sla</span><span class="col-type">SMALLINT (0,1,2,4)</span></div>
        <div class="row"><span class="col-name">delivery_status</span><span class="col-type">VARCHAR(30)</span></div>
        <div class="row"><span class="col-name">order_status</span><span class="col-type">VARCHAR(30)</span></div>
        <div class="row"><span class="col-name">payment_type</span><span class="col-type">VARCHAR(20)</span></div>
      </div>
    </div>

    <!-- RIGHT: dim_country_lpi -->
    <div class="tbl lpi" style="left: 1185px; top: 598px; width: 379px;">
      <div class="tbl-head"><span>dim_country_lpi</span><span class="tbl-tag">DIM EKSTERNAL (LPI)</span></div>
      <div class="tbl-body">
        <div class="row"><span class="col-name"><span class="key pk">PK</span>lpi_sk</span><span class="col-type">SERIAL (0=Unknown)</span></div>
        <div class="row"><span class="col-name">country_iso3 (NK)</span><span class="col-type">CHAR(3)</span></div>
        <div class="row"><span class="col-name">country_name_en</span><span class="col-type">VARCHAR(100)</span></div>
        <div class="row"><span class="col-name">wb_region</span><span class="col-type">VARCHAR(80)</span></div>
        <div class="row"><span class="col-name">income_group</span><span class="col-type">VARCHAR(50)</span></div>
        <div class="row"><span class="col-name">lpi_year (NK)</span><span class="col-type">SMALLINT (2014/16/18)</span></div>
        <div class="row"><span class="col-name">lpi_overall</span><span class="col-type">NUMERIC(4,2)</span></div>
        <div class="row"><span class="col-name">lpi_tier</span><span class="col-type">High / Medium / Low</span></div>
      </div>
    </div>

    <div class="legend">
      <div>
        <span class="key pk">PK</span> Primary Key (Surrogate Key) &nbsp;&nbsp;
        <span class="key fk">FK</span> Foreign Key &nbsp;&nbsp;
        <span class="key dd">DD</span> Degenerate Dimension
      </div>
      <div><strong>Analytical Views:</strong> <code>vw_order_shipment</code> (agregasi level Order: 65.752 baris) &bull; <code>vw_kpi_summary</code> (evaluasi status 6 KPI)</div>
    </div>
  </div>
</body>
</html>
"""


def main():
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(HTML_TEMPLATE)
        tmp_path = Path(tmp.name)

    try:
        subprocess.run(
            [
                "google-chrome",
                "--headless",
                "--disable-gpu",
                "--no-sandbox",
                f"--screenshot={OUT_PNG}",
                "--window-size=1600,1060",
                "--force-device-scale-factor=2",
                tmp_path.as_uri(),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    finally:
        tmp_path.unlink(missing_ok=True)

    print(f"Generated {OUT_PNG} ({OUT_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
