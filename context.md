# Konteks Proyek — Tugas Besar DWBI 2026

> **Aturan file ini:** Hanya menyimpan state proyek **terbaru dan aktif**. Saat ada keputusan baru, progres selesai, atau perubahan file, perbarui bagian terkait dan **hapus informasi lama yang sudah tidak relevan**.

---

## 1. Identitas & Target Proyek

- **Mata Kuliah:** BBK3BAB3 – Data Warehouse dan Business Intelligence (2026)
- **Studi Kasus:** Logistik & Supply Chain
- **Repository GitHub:** `https://github.com/Nabilfikry/datawarehouse-project-dwbi`
- **Tim:** 4 mahasiswa per kelompok
- **Batas Pengumpulan:** Akhir minggu ke-14 (PDF `TugasBesar-KelasXX-KelompokXX.pdf` + tautan dashboard online + lampiran bukti penggunaan AI)
- **Demo:** Pekan ke-15 dan ke-16

### Target Struktur Laporan & Bukti Visual Wajib
1. **Sampul (Cover)**
2. **Perumusan Objective, Balanced Scorecard, dan KPI** — 1 perspektif BSC (`Proses Internal`) + 6 KPI & target
3. **Analisis Sumber Data** — Data utama + data pendukung + EDA
4. **Star Schema** — Tabel fakta, tabel dimensi, measures, DDL PostgreSQL + **PNG/SS Star Schema** (`docs/star_schema.png` sudah tersedia)
5. **Implementasi ETL** — Extract, Transform, Load ke PostgreSQL + **wajib SS proses ETL di Pentaho**
6. **Implementasi Data Mining** — Klasifikasi `Late_delivery_risk` + **wajib PNG visualisasi evaluasi model**
7. **Perancangan Dashboard KPI** — Dashboard interaktif online (Looker Studio), tiap KPI terjawab `Tercapai` / `Tidak Tercapai` + rekomendasi eksekutif + **wajib PNG/SS dashboard**
8. **Pembagian Tugas Anggota Tim** — Peran & tanggung jawab 4 anggota
9. **Lampiran Bukti Penggunaan AI** — Link percakapan / file HTML ekspor + daftar tahap yang dibantu AI

---

## 2. Keputusan Aktif

- **Perspektif Balanced Scorecard:** **Proses Internal**
- **Objective:** Meningkatkan keandalan, ketepatan waktu, dan efisiensi proses pengiriman pesanan lintas layanan dan negara tujuan guna menekan risiko keterlambatan.
- **Daftar 6 KPI Final (Level Order; spesifikasi penuh di `docs/bsc_dan_kpi.md`):**
  1. **`KPI-1` On-Time Delivery (OTD) Rate:** `(Advance + On Time) / Order Terkirim × 100%` | Target: **≥ 85%** | Aktual: **42,69%** (`26.849 / 62.897`, *Tidak Tercapai*)
  2. **`KPI-2` Rata-rata Durasi Pengiriman Aktual:** `AVG(Days for shipping (real))` (non-canceled) | Target: **≤ 3,00 hari** | Aktual: **3,50 hari** (`220.235 / 62.897`, *Tidak Tercapai*)
  3. **`KPI-3` Rata-rata Deviasi Jadwal (Schedule Variance):** `AVG(real - scheduled)` (non-canceled) | Target: **≤ 0,00 hari** | Aktual: **+0,57 hari** (`+35.593 / 62.897`, *Tidak Tercapai*)
  4. **`KPI-4` Tingkat Pembatalan Pengiriman:** `Order Shipping canceled / Total Order × 100%` | Target: **≤ 5,00%** | Aktual: **4,34%** (`2.855 / 65.752`, *Tercapai*)
  5. **`KPI-5` Rasio Risiko Keterlambatan & Deteksi Dini (Data Mining):** `% Late_delivery_risk = 1` + F1-Score model klasifikasi | Target: Risiko **≤ 15%**, Model **F1 ≥ 75%** | Aktual risiko: **54,82%** (`36.048 / 65.752`, *Tidak Tercapai*; model diukur di Fase 5)
  6. **`KPI-6` OTD Rate Negara Tujuan Ber-LPI Tinggi (Integrasi LPI):** OTD pada negara tujuan skor LPI ≥ 3,5 | Target: **≥ 85%** | Aktual: **42,59%** (`13.682 / 32.126`, *Tidak Tercapai*)
- **Data Utama:** `docs/DataCoSupplyChainDataset.csv` (*read-only*)
- **Data Pendukung Eksternal:** `Dataset/API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084/` (World Bank LPI Overall `LP.LPI.OVRL.XQ` 2014–2018 + Metadata Country)
- **RDBMS Target:** **Aiven Cloud PostgreSQL 18.7** (`dwbi-project` / `dwbi-service`, `free-1-1gb`, `do-sfo`) — host `dwbi-service-dwbi-project.i.aivencloud.com:13790`, database `defaultdb`, schema `dw_logistics`, user `avnadmin`, `sslmode=require` (**tanpa Docker**, siap konek tim & Looker Studio; Docker/lokal tetap didukung sebagai cadangan via `.env` & `scripts/db_utils.py`)
- **Tool ETL:** **Pentaho Data Integration (PDI)** — seluruh `.ktr` & `.kjb` sudah dikonfigurasi untuk Aiven Cloud (`SSL` + batched `TableOutput` + `reWriteBatchedInserts=true`), siap diuji langsung di Spoon cukup dengan mengisi `DW_PASSWORD`
- **Metode Data Mining Prediktif:** **Klasifikasi `Late_delivery_risk`**
- **Tool Dashboard:** **Looker Studio (Google Data Studio)**
- **Disiplin Rekayasa:** Wajib **Test-First (TDD)** sebelum setiap fitur baru (`python3 run.py dwbi:test`).

---

## 3. Arsitektur Star Schema Aktif (`sql/ddl_star_schema.sql` & `docs/star_schema.png`)

- **Fact Table:** `fact_order_shipment` (grain: **Order Item**, `180.519` baris, `order_id` degenerate dimension, kolom prediksi `predicted_late_prob` & `predicted_late_flag`)
- **Dimension Tables (6 dimensi):**
  1. `dim_date` — Role-playing (`order_date_key` & `shipping_date_key`), 1.461 hari (2015–2018) terisi
  2. `dim_customer` — 20.652 customer unik + `customer_latitude/longitude`
  3. `dim_product` — 118 produk unik (`category_id` & `department_id`)
  4. `dim_location` — 3.772 lokasi tujuan unik (`Order Region` trimmed, `Order Country` Spanyol → Inggris + `country_iso3`)
  5. `dim_shipping` — `shipping_mode`, `scheduled_days_sla`, `delivery_status`, `order_status`, `payment_type`
  6. `dim_country_lpi` — World Bank LPI Overall 2014/2016/2018, `wb_region`, `income_group`, `lpi_tier` (fallback `lpi_sk = 0` aktif)
- **Analytical Views:** `vw_order_shipment` (level Order `65.752` baris) & `vw_kpi_summary` (evaluasi 6 KPI).

---

## 4. Temuan Kunci EDA (`docs/eda_data_utama.md` & `docs/eda_data_pendukung_lpi.md`)

- **Akar keterlambatan:** `First Class` OTD **0,00%** (2 hari vs SLA 1 hari); `Second Class` OTD **20,01%** (2–6 hari vs SLA 2 hari); `Same Day` 51,63%; `Standard Class` 60,15%.
- **Bukti LPI:** Cakupan join LPI **99,81% order** (`65.625/65.752`; `154/164` negara). OTD negara LPI `High` (42,59%) identik dengan `Medium` (42,56%) dan `Low` (43,15%), membuktikan bottleneck berasal dari internal SLA.
- **Akar pembatalan:** **100%** pembatalan (`2.855` order) & **100%** `SUSPECTED_FRAUD` (`1.488` order) terjadi hanya pada `payment_type = TRANSFER`.
- **Anti *Data Leakage*:** Dilarang memasukkan `Delivery Status`, `Days for shipping (real)`, atau `shipping date (DateOrders)` sebagai fitur klasifikasi `Late_delivery_risk`.

---

## 5. Progres Pengerjaan

- [x] **Fase 1:** Objective & 6 KPI Proses Internal beserta target
- [x] **Fase 2:** EDA data utama & data pendukung World Bank LPI (`scripts/eda_utama.py`, `scripts/eda_lpi.py`, `docs/eda_*.md`)
- [x] **Fase 3:** Star Schema PostgreSQL ter-deploy di **Aiven Cloud** (`dwbi-service` → `defaultdb` / `dw_logistics`) + `docs/star_schema.png` + verifikasi 7 tabel, 2 views, 9 indeks, 1.461 `dim_date`, dan 6 FK lulus
- [x] **Persiapan Tim & Tooling:** `.venv`, `requirements.txt`, `.env.example` (Aiven default tanpa Docker), `scripts/db_utils.py` (SSL + `ping_database`), custom CLI `run.py`, `README.md`, `tests/test_aiven_cloud_config.py`
- [x] **Fase 4 (File Pentaho Cloud-Ready):** `etl/00_master_dw_etl.kjb` & `etl/01..06_*.ktr` (Aiven SSL + cached lookup + batched `TableOutput`) + `etl/README_PENTAHO.md` *(menunggu uji eksekusi di Spoon & screenshot Bab 5 oleh tim)*
- [ ] **Fase 4 (Eksekusi & Verifikasi DW):** Jalankan `etl/00_master_dw_etl.kjb` di Pentaho (isi `DW_PASSWORD` Aiven) lalu verifikasi via `python3 run.py dwbi:test:dw`
- [ ] **Fase 5:** Pemodelan Data Mining Klasifikasi `Late_delivery_risk` (TDD) + PNG evaluasi & simpan prediksi ke DW
- [ ] **Fase 6:** Dashboard KPI Looker Studio online + PNG dashboard + rekomendasi eksekutif
- [ ] **Fase 7 & 8:** Laporan akhir 9 bab + lampiran bukti AI + Demo pekan 15–16

---

## 6. Inventaris File Aktif

- `README.md` — Panduan lengkap tim, setup fleksibel (Docker/non-Docker), & referensi command `run.py`
- `run.py` — Custom CLI runner (`dwbi:list`, `dwbi:setup`, `dwbi:env`, `dwbi:db:init`, `dwbi:eda`, `dwbi:generate:*`, `dwbi:test*`, `dwbi:check`)
- `agent.md` & `context.md` — Peraturan agen (termasuk TDD) & konteks terbaru proyek
- `Panduan_Tugas_Besar_DWBI_2026.md` & `.pdf` — Pedoman resmi tugas besar
- `docker-compose.yml`, `.env.example`, `requirements.txt`, `.gitignore` — Infrastruktur & environment tim
- `docs/DataCoSupplyChainDataset.csv` & `Dataset/API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084/` — Sumber data mentah (*read-only*)
- `docs/bsc_dan_kpi.md`, `docs/eda_data_utama.md`, `docs/eda_data_pendukung_lpi.md`, `docs/roadmap_pengerjaan.md`, `docs/star_schema.png` — Dokumentasi & bukti Bab 2–4
- `sql/ddl_star_schema.sql` — DDL PostgreSQL (`dw_logistics`)
- `etl/country_mapping_es_to_en.csv`, `etl/00_master_dw_etl.kjb`, `etl/01..06_*.ktr`, `etl/README_PENTAHO.md` — Aset ETL Pentaho
- `scripts/db_utils.py`, `scripts/eda_utama.py`, `scripts/eda_lpi.py`, `scripts/generate_star_schema_png.py` — Skrip utilitas & generator
- `tests/test_star_schema.py`, `tests/test_pentaho_etl_files.py`, `tests/test_aiven_cloud_config.py`, `tests/test_cli.py`, `tests/test_kpi_docs.py`, `tests/test_dw_etl_output.py` — Suite pengujian otomatis (`pytest`)

---

## 7. Langkah Berikutnya

1. Anggota tim (Naffi/Devrizal) mengisi `.env` dengan `DW_PASSWORD` Aiven, membuka `etl/00_master_dw_etl.kjb` di **Pentaho Spoon**, tekan `F9` + isi `DW_PASSWORD`, ambil screenshot Bab 5, lalu verifikasi via `python3 run.py dwbi:test:dw`.
2. Lanjut ke **Fase 5 (Data Mining Klasifikasi `Late_delivery_risk`)** dengan pola Test-First (`tests/test_data_mining.py` terlebih dahulu).
3. Lanjut ke **Fase 6 (Dashboard Looker Studio)** dan **Fase 7 (Laporan Akhir 9 Bab)**.
