# Exploratory Data Analysis (EDA) — Data Utama

**Sumber Data:** `DataCoSupplyChainDataset.csv` (*read-only*)  
**Skrip Reproduksi:** `scripts/eda_utama.py`  
**Perspektif BSC:** Proses Internal (Studi Kasus: Logistik & Supply Chain)

---

## 1. Profil Umum Dataset

| Aspek | Nilai Aktual |
|---|---|
| Jumlah baris | 180.519 baris |
| Jumlah kolom | 53 kolom |
| Grain data | **Order Item** (`Order Item Id`: 180.519 unik, 0 duplikat) |
| Jumlah order unik | 65.752 `Order Id` (1–5 item per order) |
| Konsistensi atribut pengiriman per order | **100% konsisten** (0 order berbeda status/durasi kirim antar-item) |
| Rentang tanggal order | `2015-01-01 00:00` s.d. `2018-01-31 23:38` (1.127 tanggal unik) |
| Rentang tanggal pengiriman | `2015-01-03 00:00` s.d. `2018-02-06 22:14` (1.131 tanggal unik) |
| Encoding file | `latin-1` (ISO-8859-1; gagal dibaca UTF-8 karena aksen Spanyol) |

---

## 2. Masalah Kualitas Data & Rencana Cleansing (ETL Pentaho)

1. **Missing Values:**
   - `Product Description`: **180.519 null (100%)** → *drop kolom*.
   - `Order Zipcode`: **155.679 null (86,24%)** → *drop kolom* (lokasi tujuan cukup direpresentasikan sampai `Order City`).
   - `Customer Lname`: **8 null (0,004%)** → imputasi string kosong saat membentuk nama lengkap.
   - `Customer Zipcode`: **3 null (0,002%)** → imputasi `'UNKNOWN'`.
   - **Catatan koordinat:** `Latitude` dan `Longitude` merupakan koordinat lokasi **pelanggan** (`Customer City/Country`, dengan nilai `'EE. UU.'` untuk United States dan `'Puerto Rico'`), bukan lokasi tujuan `Order City`. Oleh karena itu, kolom koordinat ditempatkan pada `dim_customer`.
2. **Kolom Konstan / Masking (Tidak Informatif):**
   - `Customer Email` (`XXXXXXXXX`), `Customer Password` (`XXXXXXXXX`), `Product Status` (`0`) → *drop kolom*.
3. **6 Pasang Kolom Duplikat (100% Identik):**
   - `Benefit per order` = `Order Profit Per Order`
   - `Sales per customer` = `Order Item Total`
   - `Customer Id` = `Order Customer Id`
   - `Product Card Id` = `Order Item Cardprod Id`
   - `Product Category Id` = `Category Id`
   - `Product Price` = `Order Item Product Price`
   - **Tindakan ETL:** Simpan hanya satu kolom representatif dari setiap pasangan.
4. **Inkonsistensi Whitespace & Bahasa:**
   - `Order Region` mengandung spasi berlebih di akhir/tengah (contoh: `'US Center '`, `'South of  USA '`, `'West of USA '`) → wajib `TRIM` dan normalisasi spasi ganda di Pentaho.
   - `Order Country` berisi **164 nama negara berbahasa Spanyol** (`Estados Unidos`, `Alemania`, `Reino Unido`, `Países Bajos`, dll.) → dipetakan ke nama Inggris standar & kode **ISO3** menggunakan `etl/country_mapping_es_to_en.csv` sebelum *join* ke World Bank LPI.
5. **Anomali Kategori Produk:**
   - `Category Name = 'Electronics'` muncul pada 2 ID berbeda karena berbeda departemen: `Category Id = 13` (`Department = Footwear`) dan `Category Id = 37` (`Department = Outdoors`). Simpan `category_id` dan `department_id` bersama pada `dim_product`.
6. **Validasi Logika Tanggal & Label Risiko:**
   - `shipping_date < order_date` = **0 baris** (valid).
   - Seluruh **4.423 baris** dengan kondisi `Days for shipping (real) > Days for shipment (scheduled)` namun `Late_delivery_risk = 0` adalah transaksi berstatus **`Shipping canceled`** (`CANCELED`: 2.107, `SUSPECTED_FRAUD`: 2.316). Untuk seluruh pengiriman aktif (non-canceled), `Late_delivery_risk = 1` identik 100% dengan `real > scheduled`.

---

## 3. Ringkasan Statistik Numerik (Level Order Item, N = 180.519)

| Kolom | Min | Q1 | Median | Mean | Q3 | Max | Std Dev | Negatif |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Days for shipping (real)` | 0,00 | 2,00 | 3,00 | 3,50 | 5,00 | 6,00 | 1,62 | 0 |
| `Days for shipment (scheduled)` | 0,00 | 2,00 | 4,00 | 2,93 | 4,00 | 4,00 | 1,37 | 0 |
| `Order Item Quantity` | 1,00 | 1,00 | 1,00 | 2,13 | 3,00 | 5,00 | 1,45 | 0 |
| `Order Item Product Price` | 9,99 | 50,00 | 59,99 | 141,23 | 199,99 | 1.999,99 | 139,73 | 0 |
| `Order Item Discount` | 0,00 | 5,40 | 14,00 | 20,66 | 29,99 | 500,00 | 21,80 | 0 |
| `Order Item Total` | 7,49 | 104,38 | 163,99 | 183,11 | 247,40 | 1.939,99 | 120,04 | 0 |
| `Order Profit Per Order` | -4.274,98 | 7,00 | 31,52 | 21,97 | 64,80 | 911,80 | 104,43 | 33.784 |

---

## 4. Temuan Pola Operasional (Level Order, N = 65.752)

### A. Performa Berdasarkan `Shipping Mode` (Order Non-Canceled, N = 62.897)

| Shipping Mode | SLA (Hari) | Avg Real (Hari) | Deviasi (Hari) | OTD Rate | Distribusi Durasi Aktual | Jumlah Order |
|---|---:|---:|---:|---:|---|---:|
| **First Class** | 1 | 2,00 | +1,00 | **0,00%** | 100% selesai 2 hari | 9.602 |
| **Second Class** | 2 | 4,00 | +2,00 | **20,01%** | Merata 2–6 hari (~20% tiap hari) | 12.256 |
| **Same Day** | 0 | 0,48 | +0,48 | **51,63%** | 0 hari (51,6%), 1 hari (48,4%) | 3.407 |
| **Standard Class** | 4 | 3,99 | -0,01 | **60,15%** | Merata 2–6 hari (~20% tiap hari) | 37.632 |

> **Insight Kunci 1:** Akar masalah utama keterlambatan bukan pada musiman bulan (OTD stabil 42,1%–43,9% sepanjang 12 bulan) maupun segmen pelanggan (42,3%–42,8%), melainkan pada **ketidaksesuaian SLA layanan `First Class` dan `Second Class`**. Layanan `First Class` selalu membutuhkan 2 hari meski SLA ditetapkan 1 hari, sedangkan `Second Class` memiliki distribusi durasi pengiriman identik dengan `Standard Class` (2–6 hari) meski SLA-nya hanya 2 hari.

### B. Pembatalan Pengiriman & Hubungan dengan Metode Pembayaran (`Type`)

| Metode Pembayaran | Jumlah Order | OTD Rate | Cancellation Rate | Suspected Fraud Rate |
|---|---:|---:|---:|---:|
| `CASH` | 7.249 | 43,27% | 0,00% | 0,00% |
| `DEBIT` | 25.340 | 42,52% | 0,00% | 0,00% |
| `PAYMENT` | 15.086 | 42,59% | 0,00% | 0,00% |
| **`TRANSFER`** | **18.077** | **42,79%** | **15,79%** | **8,23%** |

> **Insight Kunci 2:** **100% pembatalan pengiriman** (2.855 order) dan **100% transaksi `SUSPECTED_FRAUD`** (1.488 order, atau 52,1% dari seluruh pembatalan) terjadi secara eksklusif pada metode pembayaran **`TRANSFER`**.

### C. Kinerja Geografis (Ringkasan Region)
- OTD terendah: **Central Africa (39,96%)**, **East Africa (40,92%)**, **South of USA (41,17%)**, **West Asia (41,50%)**, **Western Europe (41,60%)**.
- OTD tertinggi: **Canada (47,42%)**, **West Africa (46,68%)**, **Caribbean (44,41%)**, **Southern Europe (44,10%)**, **Northern Europe (44,00%)**.
- Analisis lanjutan terhadap infrastruktur & bea cukai negara tujuan akan diperkaya setelah integrasi dataset pendukung **World Bank LPI 2014–2018**.

---

## 5. Kesiapan Dimensi Star Schema

| Tabel Dimensi | Natural Key | Estimasi Jumlah Baris | Inkonsistensi Atribut |
|---|---|---:|---:|
| `dim_date` | `full_date` (YYYYMMDD) | ~1.133 hari (2015–2018) | 0 |
| `dim_customer` | `Customer Id` | 20.652 | 0 |
| `dim_product` | `Product Card Id` | 118 | 0 |
| `dim_location` | `(Market, Order Region, Order Country, Order State, Order City)` | 3.772 | 0 (setelah `TRIM` spasi) |
| `dim_shipping` | `(Shipping Mode, Delivery Status, Order Status, Type)` | ~108 kombinasi | 0 |
| `dim_country_lpi` | `(country_iso3, lpi_year)` | ~480 baris (160+ negara × 3 tahun LPI) | Menunggu file LPI |
