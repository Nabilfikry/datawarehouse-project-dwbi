# Data Warehouse & Business Intelligence (DWBI 2026) — Logistik & Supply Chain

Proyek Tugas Besar mata kuliah **BBK3BAB3 – Data Warehouse dan Business Intelligence** untuk studi kasus **Logistik & Supply Chain** menggunakan perspektif Balanced Scorecard **Proses Internal**.

Panduan resmi mata kuliah tersedia di [`Panduan_Tugas_Besar_DWBI_2026.md`](Panduan_Tugas_Besar_DWBI_2026.md), rencana kerja 8 fase di [`docs/roadmap_pengerjaan.md`](docs/roadmap_pengerjaan.md), dan state proyek terkini di [`context.md`](context.md).

---

## 1. Arsitektur & Tujuan Proyek

- **Perspektif BSC:** Proses Internal
- **Objective:** Meningkatkan keandalan, ketepatan waktu, dan efisiensi proses pengiriman pesanan lintas layanan dan negara tujuan guna menekan risiko keterlambatan.
- **Data Utama:** `docs/DataCoSupplyChainDataset.csv` (180.519 order items / 65.752 order unik, Jan 2015 – Feb 2018)
- **Data Pendukung:** World Bank Logistics Performance Index (LPI) 2014–2018 + Metadata Negara (`Dataset/API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084/`, join coverage **99,81%** order)
- **Stack:** Aiven Cloud PostgreSQL 18 (`defaultdb` / schema `dw_logistics`, Tanpa Docker) · Pentaho Data Integration (PDI) · Python (EDA, Testing, Data Mining) · Looker Studio

### 6 KPI Proses Internal (Eksplisit, Level Order)

Seluruh KPI dihitung pada **level Order** (`N = 65.752` order unik; `62.897` terkirim non-canceled; `2.855` dibatalkan) melalui view `dw_logistics.vw_order_shipment` dan `dw_logistics.vw_kpi_summary` agar bebas *double-counting* (hasil EDA membuktikan 0 order berbeda status kirim antar-item). Spesifikasi lengkap (rumus SQL, justifikasi target, dan breakdown) tersedia di [`docs/bsc_dan_kpi.md`](docs/bsc_dan_kpi.md).

| Kode | Nama KPI | Formula Operasional (Level Order) | Kolom Sumber | Aktual Baseline | Target & Aturan | Status |
|---|---|---|---|---:|---|---|
| **KPI-1** | **On-Time Delivery (OTD) Rate** | `(Order Advance + On Time) / Order Terkirim (non-canceled) × 100%` | `is_on_time`, `is_canceled` | **42,69%** (`26.849 / 62.897`) | **≥ 85%** *(Tercapai jika ≥ 85%)* | **Tidak Tercapai** |
| **KPI-2** | **Rata-rata Durasi Pengiriman Aktual** | `AVG(days_shipping_real)` *(khusus order non-canceled)* | `days_shipping_real`, `is_canceled` | **3,50 hari** (`220.235 / 62.897`) | **≤ 3,00 hari** *(Tercapai jika ≤ 3,00)* | **Tidak Tercapai** |
| **KPI-3** | **Rata-rata Deviasi Jadwal (*Schedule Variance*)** | `AVG(days_shipping_real - days_shipment_scheduled)` *(non-canceled)* | `delay_days`, `is_canceled` | **+0,57 hari** (`+35.593 / 62.897`) | **≤ 0,00 hari** *(Tercapai jika ≤ 0,00)* | **Tidak Tercapai** |
| **KPI-4** | **Tingkat Pembatalan Pengiriman** | `Order Shipping canceled / Total Seluruh Order × 100%` | `is_canceled`, `order_status`, `payment_type` | **4,34%** (`2.855 / 65.752`) | **≤ 5,00%** *(Tercapai jika ≤ 5,00%)* | **Tercapai** *(100% dari kanal `TRANSFER`)* |
| **KPI-5** | **Rasio Risiko Keterlambatan & Deteksi Dini (Data Mining)** | `% Late_delivery_risk = 1` + `F1-Score` model klasifikasi pra-pengiriman | `late_delivery_risk`, `predicted_late_flag/prob` | Risiko **54,82%** (`36.048 / 65.752`) | Risiko **≤ 15%**, Model **F1 ≥ 75%** | **Tidak Tercapai** *(F1 diukur di Fase 5)* |
| **KPI-6** | **OTD Rate Negara Tujuan Ber-LPI Tinggi (≥ 3,50)** | `Order Tepat Waktu (LPI High) / Order Terkirim (LPI High) × 100%` | `is_on_time`, `is_canceled`, `dim_country_lpi.lpi_tier` | **42,59%** (`13.682 / 32.126`) | **≥ 85%** *(Tercapai jika ≥ 85%)* | **Tidak Tercapai** |

**Tujuan Bisnis & Operasional Pembuatan 6 KPI (Keputusan Eksekutif):**
Keenam KPI dirancang sebagai satu rangkaian kendali *order-to-delivery* agar tim eksekutif dan operasional dapat mengambil keputusan berbasis data:
- **Menjaga keandalan & kecepatan layanan (`KPI-1` & `KPI-2`):** Menilai pemenuhan janji kirim dan kecepatan pemrosesan aktual untuk melindungi retensi pelanggan serta kapasitas operasional.
- **Kalibrasi SLA & harga layanan (`KPI-3`):** Membedakan operasional lambat vs SLA tidak realistis—menjadi dasar revisi SLA `First Class` (OTD 0,00%, selalu 2 hari vs SLA 1 hari) dan `Second Class` (OTD 20,01%, 2–6 hari vs SLA 2 hari).
- **Menekan kebocoran pendapatan & fraud (`KPI-4`):** Meski agregat `4,34%` memenuhi target `≤ 5,00%`, **100%** pembatalan (`2.855` order) dan **100%** `SUSPECTED_FRAUD` (`1.488` order) berasal hanya dari pembayaran **`TRANSFER`** (batal 15,79%), sehingga kontrol anti-fraud dapat langsung difokuskan ke kanal ini.
- **Mitigasi proaktif sebelum pengiriman (`KPI-5`):** Mengubah pemantauan dari reaktif menjadi proaktif lewat model klasifikasi pra-pengiriman (*early warning*) untuk memprioritaskan pesanan berisiko tinggi sebelum SLA terlanggar.
- **Isolasi faktor internal vs eksternal (`KPI-6`):** Menguji apakah keterlambatan disebabkan infrastruktur negara tujuan; karena OTD pada negara ber-LPI tinggi tetap **42,59%**, terbukti bottleneck bersifat internal sehingga anggaran perbaikan difokuskan ke proses & SLA internal perusahaan.

*(Uraian lengkap tujuan bisnis, operasional, dan analitik tersedia di [`docs/bsc_dan_kpi.md`](docs/bsc_dan_kpi.md).)*

---

## 2. Struktur Folder Proyek

```text
.
├── run.py                          # Custom CLI runner untuk seluruh tim (setup, generate, test)
├── requirements.txt                # Dependency Python (.venv)
├── docker-compose.yml              # Opsional: PostgreSQL 17 via Docker
├── .env.example                    # Template konfigurasi koneksi PostgreSQL
├── agent.md                        # Aturan kerja agen AI & standar TDD proyek
├── context.md                      # Memori konteks proyek terbaru (auto-pruned)
├── Panduan_Tugas_Besar_DWBI_2026.md
├── Dataset/
│   └── API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084/   # Data pendukung World Bank LPI
├── docs/
│   ├── DataCoSupplyChainDataset.csv               # Data utama (read-only)
│   ├── bsc_dan_kpi.md                             # Spesifikasi eksplisit BSC, Objective & 6 KPI (Bab 2)
│   ├── eda_data_utama.md                          # Hasil EDA data utama (Bab 3)
│   ├── eda_data_pendukung_lpi.md                  # Hasil EDA LPI & KPI #6 (Bab 3)
│   ├── star_schema.png                            # Diagram Star Schema resolusi tinggi (Bab 4)
│   └── roadmap_pengerjaan.md                      # Roadmap 8 fase + kriteria keberhasilan
├── sql/
│   └── ddl_star_schema.sql                        # DDL PostgreSQL (6 dimensi, 1 fakta, 2 views)
├── etl/
│   ├── country_mapping_es_to_en.csv               # Lookup 164 negara Spanyol -> Inggris & ISO3
│   ├── 00_master_dw_etl.kjb                       # Master Job Pentaho
│   ├── 01_load_dim_customer.ktr                   # Load dim_customer
│   ├── 02_load_dim_product.ktr                    # Load dim_product
│   ├── 03_load_dim_location.ktr                   # Load dim_location + mapping ISO3
│   ├── 04_load_dim_shipping.ktr                   # Load dim_shipping
│   ├── 05_load_dim_country_lpi.ktr                # Load dim_country_lpi (World Bank LPI)
│   ├── 06_load_fact_order_shipment.ktr            # Load fact_order_shipment
│   └── README_PENTAHO.md                          # Langkah uji & screenshot Pentaho
├── scripts/
│   ├── db_utils.py                                # Konektor fleksibel Docker / Non-Docker PostgreSQL
│   ├── eda_utama.py                               # Skrip reproduksi EDA DataCo
│   ├── eda_lpi.py                                 # Skrip reproduksi EDA World Bank LPI
│   └── generate_star_schema_png.py                # Generator docs/star_schema.png
└── tests/
    ├── test_star_schema.py                        # Pengujian DB, tabel, FK, seed & PNG Star Schema
    ├── test_pentaho_etl_files.py                  # Pengujian XML, encoding & hop file .ktr/.kjb
    ├── test_cli.py                                # Pengujian custom CLI & kelengkapan README
    ├── test_kpi_docs.py                           # Pengujian konsistensi dokumentasi 6 KPI
    └── test_dw_etl_output.py                      # Pengujian isi DW & 6 KPI setelah ETL Pentaho
```

---

## 3. Panduan Setup Fleksibel (Untuk Seluruh Tim)

Proyek ini mendukung **dua cara setup** (dengan Docker maupun tanpa Docker) dengan tujuan, skema database, dan hasil pengujian yang sama persis.

> **Catatan perintah Python:**
> - **Linux / macOS:** gunakan `python3 run.py ...`
> - **Windows:** gunakan `py run.py ...`

### Langkah 1 — Clone Repository & Siapkan Python `.venv`

```bash
git clone https://github.com/Nabilfikry/datawarehouse-project-dwbi.git
cd datawarehouse-project-dwbi

# Buat virtual environment (.venv) dan install seluruh library Python
python3 run.py dwbi:setup
```

### Langkah 2 — Pilih Setup PostgreSQL (Utama: Aiven Cloud Tanpa Docker)

#### Opsi A: Tanpa Docker — Aiven Cloud PostgreSQL *(Direkomendasikan untuk Seluruh Tim)*
Database Star Schema **sudah aktif dan ter-deploy di Aiven Cloud** (`dwbi-project` / `dwbi-service`), sehingga seluruh anggota tim dan Looker Studio langsung memakai satu database bersama tanpa perlu menginstal Docker maupun PostgreSQL lokal:

1. Salin `.env.example` menjadi `.env`, lalu isi **`DW_PASSWORD`** saja (minta password ke admin tim / Aiven Console):
   ```env
   DW_CONNECTION_MODE=tcp
   DW_HOST=dwbi-service-dwbi-project.i.aivencloud.com
   DW_PORT=13790
   DW_DB=defaultdb
   DW_SCHEMA=dw_logistics
   DW_USER=avnadmin
   DW_PASSWORD=ISI_PASSWORD_AIVEN_DI_SINI
   DW_SSLMODE=require
   ```
   *(Jangan pernah commit file `.env` — sudah otomatis diabaikan oleh `.gitignore`.)*
2. Karena DDL Star Schema sudah terpasang di Aiven (`defaultdb` → schema `dw_logistics`), tim bisa langsung lanjut ke `dwbi:env` & `dwbi:test` (atau jalankan `dwbi:db:init` kapan pun untuk memastikan DDL idempoten).

#### Opsi B: Menggunakan Docker Lokal *(Cadangan / Offline)*
- Jika ingin menjalankan PostgreSQL lokal di laptop, aktifkan blok Docker di `.env` (`DW_CONNECTION_MODE=docker`, `DW_HOST=localhost`, `DW_PORT=5432`, `DW_DB=dwbi_logistics`, `DW_USER=admin`, `DW_SSLMODE=disable`) lalu jalankan:
  ```bash
  docker compose up -d
  ```

### Langkah 3 — Inisialisasi Database & Verifikasi Kesiapan

```bash
# 1. Cek kesiapan Python, dataset, dan koneksi PostgreSQL
python3 run.py dwbi:env

# 2. Buat database dwbi_logistics dan eksekusi sql/ddl_star_schema.sql
python3 run.py dwbi:db:init

# 3. Jalankan seluruh pengujian kesiapan (Star Schema, file Pentaho, CLI)
python3 run.py dwbi:test
```

---

## 4. Daftar Lengkap Custom Command (`run.py`)

Semua aktivitas rutin—mulai dari setup, inisialisasi DB, EDA, generate diagram PNG, hingga pengujian otomatis—dapat dijalankan lewat satu pintu `run.py`:

| Command | Fungsi |
|---|---|
| `python3 run.py dwbi:list` | Menampilkan daftar seluruh command yang tersedia |
| `python3 run.py dwbi:setup` | Membuat `.venv` dan menginstal seluruh paket di `requirements.txt` |
| `python3 run.py dwbi:env` | Memeriksa kesiapan Python, `.venv`, dataset, dan koneksi PostgreSQL |
| `python3 run.py dwbi:db:init` | Membuat database `dwbi_logistics` dan mengeksekusi `sql/ddl_star_schema.sql` |
| `python3 run.py dwbi:eda` | Menjalankan EDA data utama (`DataCo`) dan data pendukung (`World Bank LPI`) |
| `python3 run.py dwbi:generate:schema` | Menghasilkan ulang diagram Star Schema resolusi tinggi (`docs/star_schema.png`) |
| `python3 run.py dwbi:generate:all` | Menjalankan seluruh tahap generate (EDA + diagram PNG Star Schema) |
| `python3 run.py dwbi:test:schema` | Menguji keberadaan database, 7 tabel, 2 views, FK, seed `dim_date`/`dim_country_lpi`, dan `docs/star_schema.png` |
| `python3 run.py dwbi:test:etl` | Menguji validitas XML, encoding `ISO-8859-1`, mapping negara, koneksi, dan hop seluruh file `.ktr`/`.kjb` |
| `python3 run.py dwbi:test:cli` | Menguji seluruh custom command CLI dan kelengkapan dokumentasi `README.md` |
| `python3 run.py dwbi:test:dw` | Menguji jumlah baris seluruh tabel DW (`180.519` fakta, `65.752` order) & akurasi 6 KPI **setelah ETL Pentaho dijalankan** |
| `python3 run.py dwbi:test` | Menjalankan semua test kesiapan (`schema` + `etl` + `cli`). Tambahkan `--with-dw` untuk sekaligus menguji isi DW |
| `python3 run.py dwbi:check` | Paket verifikasi cepat: `dwbi:env` → `dwbi:generate:schema` → `dwbi:test` |

---

## 5. Panduan Uji ETL di Pentaho Data Integration (PDI / Spoon)

Seluruh file transformasi dan master job sudah disiapkan di folder `etl/`. Detail lengkap ada di [`etl/README_PENTAHO.md`](etl/README_PENTAHO.md).

1. Pastikan driver JDBC PostgreSQL (`postgresql-42.x.x.jar`) sudah berada di `<PDI_HOME>/lib/`.
2. Buka **Pentaho Spoon** → `File` → `Open` → pilih `etl/00_master_dw_etl.kjb`.
3. Tekan **Run (`F9`)**: parameter koneksi **Aiven Cloud** (`DW_HOST=dwbi-service-dwbi-project.i.aivencloud.com`, `DW_PORT=13790`, `DW_DB=defaultdb`, `DW_USER=avnadmin`, `DW_SSLMODE=require`) sudah terisi otomatis — Anda cukup mengisi **`DW_PASSWORD`** lalu jalankan.
4. Seluruh transformasi sudah dioptimalkan untuk cloud (cached lookup + batched `TableOutput` + `reWriteBatchedInserts=true`) sehingga proses load ke Aiven berjalan cepat.
5. Ambil **screenshot** canvas `00_master_dw_etl.kjb` serta transformasi kunci (`03_load_dim_location.ktr`, `05_load_dim_country_lpi.ktr`, `06_load_fact_order_shipment.ktr`) untuk **Bab 5 Laporan**.
6. Verifikasi otomatis hasil load Data Warehouse di Aiven:
   ```bash
   python3 run.py dwbi:test:dw
   ```
   Semua assertion harus **PASSED** (`fact_order_shipment = 180.519`, `vw_order_shipment = 65.752`, LPI coverage `65.625` order, dan 6 angka KPI cocok 100% dengan EDA).

---

## 6. Standar Kerja Tim (Test-First / TDD)

1. **Test-First Wajib:** Sebelum menambah fitur, tabel, transformasi ETL, atau skrip Data Mining baru, buat pengujian di folder `tests/` terlebih dahulu untuk mendefinisikan goal, pastikan gagal (*Red*), kerjakan implementasi, lalu jalankan `python3 run.py dwbi:test` hingga 100% lulus (*Green*).
2. **Dataset Mentah *Read-Only*:** Jangan pernah mengubah `docs/DataCoSupplyChainDataset.csv` maupun file World Bank di `Dataset/`.
3. **Anti *Data Leakage* (Fase Data Mining):** Saat membangun model klasifikasi `late_delivery_risk`, dilarang memakai fitur pasca-pengiriman (`delivery_status`, `days_shipping_real`, `shipping_date_key`).
4. **Sinkronisasi Konteks:** Setiap selesai satu fase di [`docs/roadmap_pengerjaan.md`](docs/roadmap_pengerjaan.md), perbarui [`context.md`](context.md) dan hapus catatan lama yang sudah tidak dipakai.
