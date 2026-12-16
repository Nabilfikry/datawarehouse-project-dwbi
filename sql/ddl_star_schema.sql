-- =============================================================================
-- DDL Star Schema Data Warehouse - Logistik & Supply Chain (PostgreSQL)
-- Tugas Besar BBK3BAB3 - Data Warehouse dan Business Intelligence (2026)
-- Perspektif BSC : Proses Internal
-- Sumber Utama   : DataCoSupplyChainDataset.csv (Grain: Order Item)
-- Sumber Pendukung: World Bank Logistics Performance Index (LPI) 2014, 2016, 2018
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS dw_logistics;
SET search_path TO dw_logistics;

-- =============================================================================
-- 1. DIMENSION TABLES
-- =============================================================================

-- 1.1 Dimensi Waktu (Role-Playing Dimension untuk Order Date & Shipping Date)
CREATE TABLE IF NOT EXISTS dim_date (
    date_key        INTEGER PRIMARY KEY,         -- Format YYYYMMDD (contoh: 20180131)
    full_date       DATE NOT NULL UNIQUE,
    day_of_month    SMALLINT NOT NULL,
    day_of_week     SMALLINT NOT NULL,           -- 1 = Senin .. 7 = Minggu (ISODOW)
    day_name        VARCHAR(15) NOT NULL,
    is_weekend      BOOLEAN NOT NULL,
    week_of_year    SMALLINT NOT NULL,
    month_num       SMALLINT NOT NULL,
    month_name      VARCHAR(15) NOT NULL,
    quarter_num     SMALLINT NOT NULL,
    year_num        SMALLINT NOT NULL,
    year_month      CHAR(7) NOT NULL             -- Format YYYY-MM
);

-- 1.2 Dimensi Pelanggan
CREATE TABLE IF NOT EXISTS dim_customer (
    customer_sk         SERIAL PRIMARY KEY,
    customer_id         INTEGER NOT NULL UNIQUE, -- Natural Key dari DataCo
    customer_full_name  VARCHAR(150) NOT NULL,
    customer_segment    VARCHAR(30) NOT NULL,    -- Consumer, Corporate, Home Office
    customer_city       VARCHAR(100),
    customer_state      VARCHAR(50),
    customer_country    VARCHAR(80),             -- Normalisasi 'EE. UU.' -> 'United States'
    customer_zipcode    VARCHAR(20),
    customer_latitude   NUMERIC(10, 6),          -- Koordinat lokasi customer (DataCo)
    customer_longitude  NUMERIC(10, 6)
);

-- 1.3 Dimensi Produk (Denormalisasi Produk + Kategori + Departemen)
CREATE TABLE IF NOT EXISTS dim_product (
    product_sk          SERIAL PRIMARY KEY,
    product_card_id     INTEGER NOT NULL UNIQUE, -- Natural Key (118 produk unik)
    product_name        VARCHAR(200) NOT NULL,
    category_id         INTEGER NOT NULL,
    category_name       VARCHAR(100) NOT NULL,
    department_id       INTEGER NOT NULL,
    department_name     VARCHAR(100) NOT NULL,
    product_price       NUMERIC(12, 2) NOT NULL
);

-- 1.4 Dimensi Lokasi Tujuan Pengiriman (Normalisasi Bahasa Spanyol -> Inggris & ISO3)
CREATE TABLE IF NOT EXISTS dim_location (
    location_sk         SERIAL PRIMARY KEY,
    market              VARCHAR(50) NOT NULL,    -- Africa, Europe, LATAM, Pacific Asia, USCA
    order_region        VARCHAR(80) NOT NULL,    -- Sudah di-TRIM & normalisasi spasi
    order_country_es    VARCHAR(100) NOT NULL,   -- Nama asli berbahasa Spanyol di DataCo
    order_country_en    VARCHAR(100) NOT NULL,   -- Nama standar Inggris (World Bank)
    country_iso3        CHAR(3) NOT NULL,        -- Join key ke dim_country_lpi
    order_state         VARCHAR(100) NOT NULL,
    order_city          VARCHAR(120) NOT NULL,
    CONSTRAINT uq_dim_location UNIQUE (market, order_region, order_country_es, order_state, order_city)
);

-- 1.5 Dimensi Layanan, Status Pengiriman & Pembayaran (Junk/Status Dimension)
CREATE TABLE IF NOT EXISTS dim_shipping (
    shipping_sk         SERIAL PRIMARY KEY,
    shipping_mode       VARCHAR(30) NOT NULL,    -- Same Day, First Class, Second Class, Standard Class
    scheduled_days_sla  SMALLINT NOT NULL,       -- 0, 1, 2, 4
    delivery_status     VARCHAR(30) NOT NULL,    -- Advance shipping, Shipping on time, Late delivery, Shipping canceled
    order_status        VARCHAR(30) NOT NULL,    -- COMPLETE, CLOSED, PENDING, CANCELED, SUSPECTED_FRAUD, dll.
    payment_type        VARCHAR(20) NOT NULL,    -- CASH, DEBIT, PAYMENT, TRANSFER
    CONSTRAINT uq_dim_shipping UNIQUE (shipping_mode, delivery_status, order_status, payment_type)
);

-- 1.6 Dimensi Data Pendukung: World Bank Logistics Performance Index (LPI 2014, 2016, 2018)
-- Sumber: API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084.csv + Metadata_Country_API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084.csv
-- Aturan mapping tahun di ETL Pentaho:
--   order_year 2015 -> lpi_year 2014 (fallback 2016 / 2018)
--   order_year 2016 -> lpi_year 2016 (fallback 2014 / 2018)
--   order_year 2017 -> lpi_year 2016 (fallback 2018 / 2014)
--   order_year 2018 -> lpi_year 2018 (fallback 2016 / 2014)
-- Baris fallback lpi_sk = 0 digunakan untuk 10 negara/wilayah tanpa skor LPI pada 2014-2018.
CREATE TABLE IF NOT EXISTS dim_country_lpi (
    lpi_sk                  SERIAL PRIMARY KEY,
    country_iso3            CHAR(3) NOT NULL,
    country_name_en         VARCHAR(100) NOT NULL,
    wb_region               VARCHAR(80),             -- Region World Bank (dari Metadata_Country)
    income_group            VARCHAR(50),             -- Klasifikasi pendapatan World Bank
    lpi_year                SMALLINT NOT NULL,       -- 2014, 2016, 2018 (0 untuk Unknown)
    lpi_overall             NUMERIC(4, 2),           -- LP.LPI.OVRL.XQ (skala 1.00 - 5.00)
    lpi_tier                VARCHAR(20) NOT NULL,    -- High (>= 3.50), Medium (2.75-3.49), Low (< 2.75), Unknown
    CONSTRAINT uq_dim_country_lpi UNIQUE (country_iso3, lpi_year)
);

-- Baris default Unknown agar FK tidak pernah NULL saat negara tidak memiliki skor LPI
INSERT INTO dim_country_lpi (lpi_sk, country_iso3, country_name_en, wb_region, income_group, lpi_year, lpi_tier)
VALUES (0, 'UNK', 'Unknown / Not Ranked', 'Unknown', 'Unknown', 0, 'Unknown')
ON CONFLICT (country_iso3, lpi_year) DO NOTHING;

-- =============================================================================
-- 2. FACT TABLE (Grain: 1 baris = 1 Order Item / 180.519 baris)
-- =============================================================================

CREATE TABLE IF NOT EXISTS fact_order_shipment (
    shipment_fact_sk            BIGSERIAL PRIMARY KEY,
    order_item_id               INTEGER NOT NULL UNIQUE,   -- Grain key (180.519 unik)
    order_id                    INTEGER NOT NULL,          -- Degenerate Dimension (65.752 unik)

    -- Foreign Keys ke Dimensi
    order_date_key              INTEGER NOT NULL REFERENCES dim_date(date_key),
    shipping_date_key           INTEGER NOT NULL REFERENCES dim_date(date_key),
    customer_sk                 INTEGER NOT NULL REFERENCES dim_customer(customer_sk),
    product_sk                  INTEGER NOT NULL REFERENCES dim_product(product_sk),
    location_sk                 INTEGER NOT NULL REFERENCES dim_location(location_sk),
    shipping_sk                 INTEGER NOT NULL REFERENCES dim_shipping(shipping_sk),
    lpi_sk                      INTEGER NOT NULL DEFAULT 0 REFERENCES dim_country_lpi(lpi_sk),

    -- Atribut waktu granular untuk fitur Data Mining (jam pemesanan)
    order_hour                  SMALLINT NOT NULL CHECK (order_hour BETWEEN 0 AND 23),

    -- Measures Operasional Pengiriman (Proses Internal)
    days_shipping_real          SMALLINT NOT NULL CHECK (days_shipping_real >= 0),
    days_shipment_scheduled     SMALLINT NOT NULL CHECK (days_shipment_scheduled >= 0),
    delay_days                  SMALLINT NOT NULL,         -- days_shipping_real - days_shipment_scheduled
    is_on_time                  SMALLINT NOT NULL CHECK (is_on_time IN (0, 1)),
    is_late                     SMALLINT NOT NULL CHECK (is_late IN (0, 1)),
    is_canceled                 SMALLINT NOT NULL CHECK (is_canceled IN (0, 1)),
    late_delivery_risk          SMALLINT NOT NULL CHECK (late_delivery_risk IN (0, 1)),

    -- Measures Transaksi & Finansial Pendukung
    order_item_quantity         SMALLINT NOT NULL CHECK (order_item_quantity > 0),
    order_item_discount         NUMERIC(12, 2) NOT NULL,
    order_item_discount_rate    NUMERIC(6, 4) NOT NULL,
    sales                       NUMERIC(12, 2) NOT NULL,
    order_item_total            NUMERIC(12, 2) NOT NULL,
    order_profit_per_order      NUMERIC(12, 2) NOT NULL,
    order_item_profit_ratio     NUMERIC(8, 4) NOT NULL,

    -- Output Integrasi Data Mining Prediktif (diisi setelah pemodelan klasifikasi)
    predicted_late_prob         NUMERIC(6, 4),
    predicted_late_flag         SMALLINT CHECK (predicted_late_flag IN (0, 1))
);

-- =============================================================================
-- 3. INDEXES (Optimasi Query OLAP & Dashboard Looker Studio)
-- =============================================================================

CREATE INDEX IF NOT EXISTS idx_fact_order_id          ON fact_order_shipment(order_id);
CREATE INDEX IF NOT EXISTS idx_fact_order_date        ON fact_order_shipment(order_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_shipping_date     ON fact_order_shipment(shipping_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_customer          ON fact_order_shipment(customer_sk);
CREATE INDEX IF NOT EXISTS idx_fact_product           ON fact_order_shipment(product_sk);
CREATE INDEX IF NOT EXISTS idx_fact_location          ON fact_order_shipment(location_sk);
CREATE INDEX IF NOT EXISTS idx_fact_shipping          ON fact_order_shipment(shipping_sk);
CREATE INDEX IF NOT EXISTS idx_fact_lpi               ON fact_order_shipment(lpi_sk);
CREATE INDEX IF NOT EXISTS idx_dim_location_iso3      ON dim_location(country_iso3);

-- =============================================================================
-- 4. POPULATE dim_date (2015-01-01 s.d. 2018-12-31)
-- =============================================================================

INSERT INTO dim_date (
    date_key, full_date, day_of_month, day_of_week, day_name,
    is_weekend, week_of_year, month_num, month_name, quarter_num, year_num, year_month
)
SELECT
    TO_CHAR(d, 'YYYYMMDD')::INTEGER                   AS date_key,
    d::DATE                                           AS full_date,
    EXTRACT(DAY FROM d)::SMALLINT                     AS day_of_month,
    EXTRACT(ISODOW FROM d)::SMALLINT                  AS day_of_week,
    TRIM(TO_CHAR(d, 'Day'))                           AS day_name,
    EXTRACT(ISODOW FROM d) IN (6, 7)                  AS is_weekend,
    EXTRACT(WEEK FROM d)::SMALLINT                    AS week_of_year,
    EXTRACT(MONTH FROM d)::SMALLINT                   AS month_num,
    TRIM(TO_CHAR(d, 'Month'))                         AS month_name,
    EXTRACT(QUARTER FROM d)::SMALLINT                 AS quarter_num,
    EXTRACT(YEAR FROM d)::SMALLINT                    AS year_num,
    TO_CHAR(d, 'YYYY-MM')                             AS year_month
FROM generate_series('2015-01-01'::DATE, '2018-12-31'::DATE, INTERVAL '1 day') AS d
ON CONFLICT (date_key) DO NOTHING;

-- =============================================================================
-- 5. ANALYTICAL VIEWS (Siap Pakai untuk Looker Studio & Verifikasi 6 KPI)
-- =============================================================================

-- 5.1 View Level Order (1 baris = 1 Order Id, mencegah double-counting KPI pengiriman)
CREATE OR REPLACE VIEW vw_order_shipment AS
SELECT
    f.order_id,
    MIN(f.order_date_key)                   AS order_date_key,
    MIN(f.shipping_date_key)                AS shipping_date_key,
    MIN(f.customer_sk)                      AS customer_sk,
    MIN(f.location_sk)                      AS location_sk,
    MIN(f.shipping_sk)                      AS shipping_sk,
    MIN(f.lpi_sk)                           AS lpi_sk,
    COUNT(f.order_item_id)                  AS item_count,
    SUM(f.order_item_quantity)              AS total_quantity,
    SUM(f.sales)                            AS total_sales,
    SUM(f.order_item_total)                 AS total_net_sales,
    SUM(f.order_profit_per_order)           AS total_profit,
    MAX(f.days_shipping_real)               AS days_shipping_real,
    MAX(f.days_shipment_scheduled)          AS days_shipment_scheduled,
    MAX(f.delay_days)                       AS delay_days,
    MAX(f.is_on_time)                       AS is_on_time,
    MAX(f.is_late)                          AS is_late,
    MAX(f.is_canceled)                      AS is_canceled,
    MAX(f.late_delivery_risk)               AS late_delivery_risk,
    AVG(f.predicted_late_prob)              AS predicted_late_prob,
    MAX(f.predicted_late_flag)              AS predicted_late_flag
FROM fact_order_shipment f
GROUP BY f.order_id;

-- 5.2 View Evaluasi Status 6 KPI Proses Internal (Tercapai / Tidak Tercapai)
CREATE OR REPLACE VIEW vw_kpi_summary AS
WITH base AS (
    SELECT
        o.*,
        l.lpi_overall,
        l.lpi_tier
    FROM vw_order_shipment o
    JOIN dim_country_lpi l ON o.lpi_sk = l.lpi_sk
)
SELECT
    1 AS kpi_no,
    'On-Time Delivery (OTD) Rate (%)' AS kpi_name,
    ROUND(100.0 * SUM(CASE WHEN is_canceled = 0 AND is_on_time = 1 THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN is_canceled = 0 THEN 1 ELSE 0 END), 0), 2) AS actual_value,
    85.00 AS target_value,
    '>= 85%' AS target_rule,
    CASE WHEN (100.0 * SUM(CASE WHEN is_canceled = 0 AND is_on_time = 1 THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN is_canceled = 0 THEN 1 ELSE 0 END), 0)) >= 85.0
         THEN 'Tercapai' ELSE 'Tidak Tercapai' END AS status
FROM base
UNION ALL
SELECT
    2,
    'Rata-rata Durasi Pengiriman Aktual (Hari)',
    ROUND(AVG(CASE WHEN is_canceled = 0 THEN days_shipping_real END), 2),
    3.00,
    '<= 3.00 hari',
    CASE WHEN AVG(CASE WHEN is_canceled = 0 THEN days_shipping_real END) <= 3.00
         THEN 'Tercapai' ELSE 'Tidak Tercapai' END
FROM base
UNION ALL
SELECT
    3,
    'Rata-rata Deviasi Jadwal / Schedule Variance (Hari)',
    ROUND(AVG(CASE WHEN is_canceled = 0 THEN delay_days END), 2),
    0.00,
    '<= 0.00 hari',
    CASE WHEN AVG(CASE WHEN is_canceled = 0 THEN delay_days END) <= 0.00
         THEN 'Tercapai' ELSE 'Tidak Tercapai' END
FROM base
UNION ALL
SELECT
    4,
    'Tingkat Pembatalan Pengiriman (%)',
    ROUND(100.0 * SUM(is_canceled) / NULLIF(COUNT(*), 0), 2),
    5.00,
    '<= 5.00%',
    CASE WHEN (100.0 * SUM(is_canceled) / NULLIF(COUNT(*), 0)) <= 5.00
         THEN 'Tercapai' ELSE 'Tidak Tercapai' END
FROM base
UNION ALL
SELECT
    5,
    'Rasio Risiko Keterlambatan - Late Delivery Risk (%)',
    ROUND(100.0 * SUM(late_delivery_risk) / NULLIF(COUNT(*), 0), 2),
    15.00,
    '<= 15.00%',
    CASE WHEN (100.0 * SUM(late_delivery_risk) / NULLIF(COUNT(*), 0)) <= 15.00
         THEN 'Tercapai' ELSE 'Tidak Tercapai' END
FROM base
UNION ALL
SELECT
    6,
    'OTD Rate Negara Tujuan Ber-LPI Tinggi (>= 3.50) (%)',
    ROUND(100.0 * SUM(CASE WHEN is_canceled = 0 AND lpi_tier = 'High' AND is_on_time = 1 THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN is_canceled = 0 AND lpi_tier = 'High' THEN 1 ELSE 0 END), 0), 2),
    85.00,
    '>= 85%',
    CASE
        WHEN SUM(CASE WHEN is_canceled = 0 AND lpi_tier = 'High' THEN 1 ELSE 0 END) = 0 THEN 'Menunggu Data LPI'
        WHEN (100.0 * SUM(CASE WHEN is_canceled = 0 AND lpi_tier = 'High' AND is_on_time = 1 THEN 1 ELSE 0 END)
             / NULLIF(SUM(CASE WHEN is_canceled = 0 AND lpi_tier = 'High' THEN 1 ELSE 0 END), 0)) >= 85.0
        THEN 'Tercapai' ELSE 'Tidak Tercapai'
    END
FROM base;
