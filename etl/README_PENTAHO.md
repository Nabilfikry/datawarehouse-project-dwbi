# Panduan Pengujian ETL Pentaho Data Integration (PDI / Spoon) — Aiven Cloud (Tanpa Docker)

## 1. Prasyarat sebelum Menjalankan di Pentaho
1. **Database Aiven Cloud PostgreSQL sudah aktif (Tanpa Docker):**
   - **Host:** `dwbi-service-dwbi-project.i.aivencloud.com`
   - **Port:** `13790`
   - **Database:** `defaultdb`
   - **Schema:** `dw_logistics` *(seluruh 7 tabel Star Schema, 2 views, 9 indeks, `dim_date` 1.461 hari, dan seed `lpi_sk = 0` sudah ter-deploy)*
   - **User:** `avnadmin`
   - **SSL Mode:** `require`
2. **Driver JDBC PostgreSQL:** Pastikan file `postgresql-42.x.x.jar` sudah ditaruh di folder `<PDI_HOME>/lib/` lalu restart Spoon jika baru disalin.

## 2. Daftar File Pentaho di `etl/` (Sudah Dioptimalkan untuk Cloud WAN)
Seluruh transformasi memakai `EXTRA_OPTION_POSTGRESQL.sslmode=${DW_SSLMODE}`, `EXTRA_OPTION_POSTGRESQL.reWriteBatchedInserts=true`, dan `TableOutput` batched (menggantikan *row-by-row* `InsertUpdate`) agar proses load ke Aiven Cloud berjalan cepat dan tetap idempoten:

- `00_master_dw_etl.kjb` — **Master Job** (menjalankan seluruh dimensi lalu fakta secara berurutan).
- `01_load_dim_customer.ktr` — Cleansing `Customer Lname`, `Customer Zipcode`, `EE. UU.` → `United States`, deduplikasi + cached lookup + batched insert `20.652` customer.
- `02_load_dim_product.ktr` — Deduplikasi + cached lookup + batched insert `118` produk unik beserta `category_id` & `department_id`.
- `03_load_dim_location.ktr` — Normalisasi spasi ganda `Order Region` + *Stream Lookup* `country_mapping_es_to_en.csv` (164 negara → ISO3) + batched insert `3.772` lokasi.
- `04_load_dim_shipping.ktr` — Deduplikasi + cached lookup + batched insert kombinasi `shipping_mode`, `delivery_status`, `order_status`, `payment_type`.
- `05_load_dim_country_lpi.ktr` — Ekstrak World Bank LPI (`skip 4` baris metadata), filter agregat via `Metadata_Country`, terapkan fallback tahun, *Row Normaliser* (2014/2016/2018), hitung `lpi_tier`, lalu batched insert.
- `06_load_fact_order_shipment.ktr` — Hitung `order_date_key`, `shipping_date_key`, `delay_days`, `is_on_time`, `is_late`, `is_canceled`, *Database Lookup* ter-cache ke 6 dimensi (fallback `lpi_sk = 0`), lalu batched `TableOutput` (`truncate=Y`, `commit=5000`) untuk `180.519` baris fakta.

## 3. Cara Uji di Pentaho Spoon (Tanpa Docker)
1. Buka **Spoon** → `File` → `Open` → pilih `etl/00_master_dw_etl.kjb`.
2. Klik **Run** (`F9`). Seluruh parameter koneksi Aiven (`DW_HOST`, `DW_PORT=13790`, `DW_DB=defaultdb`, `DW_USER=avnadmin`, `DW_SSLMODE=require`) sudah terisi otomatis.
3. Cukup isi **`DW_PASSWORD`** (password Aiven `avnadmin` dari admin tim / Aiven Console), lalu klik **Launch**.
4. Ambil **screenshot**:
   - Canvas `00_master_dw_etl.kjb` saat semua ikon hijau (`Success`).
   - Canvas `03_load_dim_location.ktr`, `05_load_dim_country_lpi.ktr`, dan `06_load_fact_order_shipment.ktr` untuk bukti transformasi *cleansing* & integrasi LPI di Bab 5 laporan.

## 4. Verifikasi Otomatis Setelah Uji Pentaho
Pastikan `.env` sudah diisi dengan password Aiven, lalu jalankan suite pengujian output berikut dari root proyek:

```bash
python3 run.py dwbi:test:dw
```

Jika seluruh test lulus, jumlah baris seluruh dimensi/fakta dan angka `dw_logistics.vw_kpi_summary` di Aiven Cloud dijamin 100% cocok dengan hasil EDA.
