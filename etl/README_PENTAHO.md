# Panduan Pengujian ETL Pentaho Data Integration (PDI / Spoon)

## 1. Prasyarat sebelum Menjalankan di Pentaho
1. **Database PostgreSQL aktif:** Container Docker `postgres-db` (`localhost:5432`, database `dwbi_logistics`, schema `dw_logistics`, user `admin`) sudah berjalan dan DDL sudah terpasang.
2. **Driver JDBC PostgreSQL:** Pastikan file `postgresql-42.x.x.jar` sudah ditaruh di folder `<PDI_HOME>/lib/` lalu restart Spoon jika baru disalin.

## 2. Daftar File Pentaho di `etl/`
- `00_master_dw_etl.kjb` — **Master Job** (menjalankan seluruh dimensi lalu fakta secara berurutan).
- `01_load_dim_customer.ktr` — Cleansing `Customer Lname`, `Customer Zipcode`, `EE. UU.` → `United States`, deduplikasi `20.652` customer.
- `02_load_dim_product.ktr` — Deduplikasi `118` produk unik beserta `category_id` & `department_id`.
- `03_load_dim_location.ktr` — Normalisasi spasi ganda `Order Region` + *Stream Lookup* `country_mapping_es_to_en.csv` (164 negara → ISO3), hasil `3.772` lokasi.
- `04_load_dim_shipping.ktr` — Deduplikasi kombinasi `shipping_mode`, `delivery_status`, `order_status`, `payment_type`.
- `05_load_dim_country_lpi.ktr` — Ekstrak World Bank LPI (`skip 4` baris metadata), filter agregat via `Metadata_Country`, terapkan fallback tahun, *Row Normaliser* (2014/2016/2018), hitung `lpi_tier`.
- `06_load_fact_order_shipment.ktr` — Hitung `order_date_key`, `shipping_date_key`, `delay_days`, `is_on_time`, `is_late`, `is_canceled`, *Database Lookup* ke 6 dimensi (fallback `lpi_sk = 0`), load `180.519` baris fakta.

## 3. Cara Uji di Pentaho Spoon
1. Buka **Spoon** → `File` → `Open` → pilih `etl/00_master_dw_etl.kjb`.
2. Klik **Run** (`F9`), lalu isi parameter **`DW_PASSWORD`** sesuai password container `postgres-db` (host `localhost`, port `5432`, database `dwbi_logistics`, user `admin` sudah terisi otomatis).
3. Jalankan job dan ambil **screenshot**:
   - Canvas `00_master_dw_etl.kjb` saat semua ikon hijau (`Success`).
   - Canvas `03_load_dim_location.ktr`, `05_load_dim_country_lpi.ktr`, dan `06_load_fact_order_shipment.ktr` untuk bukti transformasi *cleansing* & integrasi LPI di Bab 5 laporan.

## 4. Verifikasi Otomatis Setelah Uji Pentaho
Setelah Pentaho selesai berjalan, jalankan suite pengujian output berikut dari root proyek:

```bash
.venv/bin/pytest tests/test_dw_etl_output.py -v
```

Jika seluruh test lulus, jumlah baris seluruh dimensi/fakta dan angka `dw_logistics.vw_kpi_summary` dijamin 100% cocok dengan hasil EDA.
