# Fase Pengerjaan Proyek — Tugas Besar DWBI 2026

**Studi Kasus:** Logistik & Supply Chain | **Perspektif BSC:** Proses Internal  
**Stack Aktif:** DataCo + World Bank LPI → Pentaho (PDI) → PostgreSQL (`dw_logistics`) → Data Mining (Klasifikasi `Late_delivery_risk`) → Looker Studio

---

## Ringkasan Status Saat Ini

| Fase | Nama Fase | Status |
|---|---|---|
| **Fase 1** | Perumusan Objective, BSC & KPI | **Selesai** |
| **Fase 2** | Analisis Sumber Data & EDA (Utama + LPI) | **Selesai** |
| **Fase 3** | Perancangan Star Schema & DDL PostgreSQL | **Selesai** *(ter-deploy di `dwbi_logistics` + `docs/star_schema.png`)* |
| **Fase 4** | Implementasi ETL di Pentaho (PDI) | **File Siap Uji** *(`.ktr`/`.kjb` selesai, menunggu uji Spoon + SS)* |
| **Fase 5** | Pemodelan Data Mining Prediktif | **Belum** |
| **Fase 6** | Perancangan Dashboard KPI Online | **Belum** |
| **Fase 7** | Penyusunan Laporan Akhir & Bukti AI | **Belum** |
| **Fase 8** | Persiapan & Pelaksanaan Demo (Pekan 15–16) | **Belum** |

---

## Rincian Tiap Fase (Awal s.d. Akhir)

### Fase 1 — Perumusan Objective, Balanced Scorecard & KPI *(Bab 2 Laporan)*
- **Status:** Selesai
- **Yang Harus Dilakukan:**
  1. Tetapkan 1 perspektif BSC yang relevan (`Proses Internal`) dan 1 Objective utama.
  2. Turunkan 6 KPI terukur pada level Order (`KPI-1` s.d. `KPI-6`) beserta formula, baseline aktual, target realistis, dan aturan evaluasi `Tercapai`/`Tidak Tercapai`:
     - `KPI-1` On-Time Delivery Rate (target ≥ 85%, aktual 42,69% — Tidak Tercapai)
     - `KPI-2` Rata-rata Durasi Pengiriman Aktual (target ≤ 3,00 hari, aktual 3,50 hari — Tidak Tercapai)
     - `KPI-3` Rata-rata Deviasi Jadwal / Schedule Variance (target ≤ 0,00 hari, aktual +0,57 hari — Tidak Tercapai)
     - `KPI-4` Tingkat Pembatalan Pengiriman (target ≤ 5,00%, aktual 4,34% — Tercapai)
     - `KPI-5` Rasio Risiko Keterlambatan & Deteksi Dini Data Mining (target risiko ≤ 15% & F1 ≥ 75%, aktual risiko 54,82% — Tidak Tercapai)
     - `KPI-6` OTD Rate Negara Tujuan Ber-LPI Tinggi ≥ 3,50 (target ≥ 85%, aktual 42,59% — Tidak Tercapai)
- **Output:**
  - Spesifikasi lengkap Bab 2 di `docs/bsc_dan_kpi.md`, ringkasan di `README.md`, dan state di `context.md`.
- **Kriteria Keberhasilan:**
  - Seluruh 6 KPI berasal dari 1 perspektif BSC (`Proses Internal`).
  - Setiap KPI memiliki rumus jelas (level Order via `vw_order_shipment` agar bebas *double-counting*) dan ambang target tegas sehingga bisa dinilai `Tercapai` atau `Tidak Tercapai`.

---

### Fase 2 — Analisis Sumber Data & EDA *(Bab 3 Laporan)*
- **Status:** Selesai
- **Yang Harus Dilakukan:**
  1. Verifikasi data utama (`docs/DataCoSupplyChainDataset.csv`) dan data pendukung eksternal (`Dataset/API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084/`).
  2. Jalankan EDA statistik, identifikasi masalah kualitas data (*encoding*, missing values, kolom redundan, inkonsistensi teks/bahasa, anomali kategori), dan pola awal keterlambatan/pembatalan.
  3. Uji *join coverage* negara Spanyol → Inggris/ISO3 terhadap World Bank LPI 2014–2018.
- **Output:**
  - Skrip & dokumen EDA: `scripts/eda_utama.py`, `docs/eda_data_utama.md`, `scripts/eda_lpi.py`, `docs/eda_data_pendukung_lpi.md`.
  - Tabel mapping negara: `etl/country_mapping_es_to_en.csv`.
- **Kriteria Keberhasilan:**
  - 100% (164/164) negara di DataCo terpetakan ke ISO3.
  - Join coverage LPI minimal > 95% order (aktual tercapai **99,81%**).
  - Masalah data & akar masalah KPI (SLA `First/Second Class`, `TRANSFER` fraud/canceled) terdokumentasi berbasis angka aktual.

---

### Fase 3 — Perancangan Star Schema & Implementasi RDBMS *(Bab 4 Laporan)*
- **Status:** Selesai *(ter-deploy di `dwbi_logistics` + `docs/star_schema.png`, 6/6 test lulus)*
- **Yang Harus Dilakukan:**
  1. Definisikan grain fakta (`Order Item`), 6 dimensi (`dim_date`, `dim_customer`, `dim_product`, `dim_location`, `dim_shipping`, `dim_country_lpi`), dan measures.
  2. Eksekusi `sql/ddl_star_schema.sql` di PostgreSQL (lokal atau cloud seperti Neon/Supabase agar bisa langsung diakses Looker Studio).
  3. Buat diagram ERD Star Schema dalam format **PNG** (dari DBeaver/pgAdmin atau generator diagram).
- **Output:**
  - `sql/ddl_star_schema.sql` ter-deploy di PostgreSQL (`dw_logistics`).
  - Gambar **PNG/SS Star Schema** (memperlihatkan tabel fakta, 6 dimensi, PK/FK, dan measures) untuk Bab 4.
- **Kriteria Keberhasilan:**
  - Seluruh 7 tabel inti (`1` fakta + `6` dimensi) dan 2 views (`vw_order_shipment`, `vw_kpi_summary`) terbuat di PostgreSQL tanpa error.
  - `dim_date` terisi lengkap (2015–2018) dan `dim_country_lpi` memiliki baris fallback `lpi_sk = 0`.
  - Diagram PNG terbaca jelas, mencantumkan grain, PK, FK, dan relasi bintang.

---

### Fase 4 — Implementasi ETL di Pentaho Data Integration *(Bab 5 Laporan)*
- **Status:** Belum dimulai
- **Yang Harus Dilakukan:**
  1. Rancang alur ETL Pentaho (`.ktr` / `.kjb`) untuk:
     - *Extract:* baca `DataCoSupplyChainDataset.csv` (`latin-1`), `API_LP.LPI.OVRL.XQ...csv` (`utf-8-sig`, skip 4 baris), `Metadata_Country...csv`, dan `etl/country_mapping_es_to_en.csv`.
     - *Transform:* drop kolom kosong/konstan & 6 kolom duplikat, `TRIM` whitespace `Order Region`, normalisasi `'EE. UU.'` → `'United States'`, imputasi `Customer Lname`/`Zipcode`, unpivot tahun LPI (2014/2016/2018), hitung `delay_days`, `is_on_time`, `is_late`, `is_canceled`, dan *lookup* surrogate keys.
     - *Load:* muat seluruh tabel dimensi terlebih dahulu, lalu muat `fact_order_shipment` ke PostgreSQL.
  2. Jalankan job/transformation hingga selesai dan verifikasi hasil via `SELECT * FROM dw_logistics.vw_kpi_summary;`.
  3. Ambil **screenshot alur transformation/job & log eksekusi sukses di Pentaho**.
- **Output:**
  - File transformasi & job Pentaho (`etl/*.ktr`, `etl/*.kjb`).
  - Database PostgreSQL `dw_logistics` terisi penuh.
  - **Screenshot (PNG) pipeline ETL Pentaho** untuk Bab 5.
- **Kriteria Keberhasilan:**
  - ETL berjalan tanpa error (0 baris gagal/reject).
  - Jumlah baris tepat: `fact_order_shipment = 180.519`, `vw_order_shipment = 65.752`, `dim_customer = 20.652`, `dim_product = 118`, `dim_location = 3.772`.
  - Hasil query `vw_kpi_summary` cocok 100% dengan angka baseline EDA.

---

### Fase 5 — Implementasi Data Mining Prediktif *(Bab 6 Laporan)*
- **Status:** Belum dimulai
- **Yang Harus Dilakukan:**
  1. Tarik dataset modeling dari `dw_logistics` (PostgreSQL), lakukan split latih/uji (mis. stratified/time-based split) **tanpa fitur *data leakage*** (`Delivery Status`, `Days for shipping (real)`, `shipping date` wajib dibuang).
  2. Latih dan bandingkan beberapa model klasifikasi untuk target `late_delivery_risk` (mis. Logistic Regression, Random Forest, XGBoost/Gradient Boosting), sertakan skor LPI negara sebagai fitur eksternal.
  3. Evaluasi metrik (Accuracy, Precision, Recall, **F1-Score**, ROC-AUC) dan buat visualisasi **PNG** (Confusion Matrix, ROC Curve, Feature Importance).
  4. Simpan hasil prediksi (`predicted_late_prob`, `predicted_late_flag`) kembali ke `fact_order_shipment` di PostgreSQL.
- **Output:**
  - Skrip/notebook modeling (`scripts/train_model.py`).
  - Gambar **PNG evaluasi & feature importance model** untuk Bab 6.
  - Kolom `predicted_late_prob` & `predicted_late_flag` terisi di `fact_order_shipment`.
- **Kriteria Keberhasilan:**
  - Tidak ada fitur pasca-pengiriman (*zero data leakage*) dalam fitur latih.
  - Model memenuhi target KPI #5 (**F1-Score ≥ 75%**) atau terdokumentasi jujur perbandingan antar-algoritma jika performa dibahas sebagai insight.
  - Probabilitas risiko prediksi tersedia di DW untuk divisualisasikan di dashboard.

---

### Fase 6 — Perancangan Dashboard KPI & Rekomendasi Eksekutif *(Bab 7 Laporan)*
- **Status:** Belum dimulai
- **Yang Harus Dilakukan:**
  1. Hubungkan **Looker Studio** ke sumber data DW (langsung ke PostgreSQL cloud seperti Neon/Supabase, atau sinkronisasi tabel/view agregat `vw_order_shipment`, `vw_kpi_summary`, dan dimensi terkait).
  2. Bangun dashboard interaktif (filter tahun, market/region, `shipping_mode`, `lpi_tier`) yang menjawab **6 KPI secara eksplisit dengan indikator `Tercapai` / `Tidak Tercapai`**.
  3. Sertakan panel analisis akar masalah (`Shipping Mode` SLA gap, `TRANSFER` fraud/cancellation, perbandingan LPI tier) dan panel hasil prediksi Data Mining.
  4. Susun rekomendasi eksekutif berbasis data (revisi SLA `First/Second Class`, verifikasi pembayaran `TRANSFER`, mitigasi dini order berisiko tinggi).
  5. Pastikan dashboard dapat diakses online (publish/share link) dan ambil **screenshot PNG dashboard**.
- **Output:**
  - Tautan dashboard **Looker Studio** aktif yang dapat diakses publik/dosen saat pengumpulan & demo.
  - Gambar **PNG/SS dashboard lengkap** + tabel status KPI + poin rekomendasi eksekutif untuk Bab 7.
- **Kriteria Keberhasilan:**
  - Seluruh 6 KPI (`KPI-1` s.d. `KPI-6` sesuai `docs/bsc_dan_kpi.md`) tampil jelas beserta target, angka aktual, dan status (`Tercapai` / `Tidak Tercapai`).
  - Filter interaktif berfungsi tanpa error agregasi (*double-counting* tidak terjadi karena berbasis level Order).
  - Tautan dashboard online bisa dibuka dari luar akun pemilik (mode view).

---

### Fase 7 — Penyusunan Laporan Akhir & Lampiran Bukti AI *(Bab 1–9 Laporan)*
- **Status:** Belum dimulai
- **Yang Harus Dilakukan:**
  1. Gabungkan seluruh materi menjadi laporan 9 bab sesuai urutan di `Panduan_Tugas_Besar_DWBI_2026.pdf`:
     - Bab 1 Sampul, Bab 2 Objective/BSC/KPI, Bab 3 Analisis Sumber Data & EDA, Bab 4 Star Schema (+ PNG), Bab 5 ETL Pentaho (+ SS), Bab 6 Data Mining (+ PNG), Bab 7 Dashboard KPI (+ PNG, link online, rekomendasi), Bab 8 Pembagian Tugas 4 Anggota, Bab 9 Lampiran Bukti Penggunaan AI (link/file HTML ekspor + daftar tahap yang dibantu AI).
  2. Ekspor ke PDF dengan format nama `TugasBesar-KelasXX-KelompokXX.pdf`.
- **Output:**
  - File PDF laporan final `TugasBesar-KelasXX-KelompokXX.pdf` + file HTML/link bukti AI.
- **Kriteria Keberhasilan:**
  - Semua 9 bab lengkap, urutan sesuai panduan, seluruh gambar (Star Schema, Pentaho, Data Mining, Dashboard) terbaca jelas, link Looker Studio aktif, dan dikumpulkan sebelum batas **akhir minggu ke-14**.

---

### Fase 8 — Persiapan & Pelaksanaan Demo *(Pekan 15–16)*
- **Status:** Belum dimulai
- **Yang Harus Dilakukan:**
  1. Siapkan alur demo end-to-end (database PostgreSQL aktif, file Pentaho siap ditunjukkan, skrip/hasil model, dan Looker Studio terbuka).
  2. Setiap anggota memahami bagiannya serta mampu menjelaskan keputusan desain (alasan level Order, normalisasi negara Spanyol→ISO3, anti-data-leakage, dan temuan LPI vs SLA internal).
- **Output:**
  - Presentasi/demo langsung berjalan lancar pada pekan ke-15/16.
- **Kriteria Keberhasilan:**
  - Seluruh komponen (DW, ETL Pentaho, model prediktif, dashboard online) berjalan konsisten dan pertanyaan penguji terjawab berbasis data.
