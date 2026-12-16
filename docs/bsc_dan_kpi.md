# Perumusan Objective, Balanced Scorecard, dan KPI (Bab 2 Laporan)

**Studi Kasus:** Logistik & Supply Chain  
**Perspektif Balanced Scorecard (BSC):** **Proses Internal (*Internal Business Process*)**  
**Sumber Data Utama:** `docs/DataCoSupplyChainDataset.csv` (`180.519` order items / `65.752` order unik, Jan 2015 – Feb 2018)  
**Sumber Data Pendukung:** World Bank Logistics Performance Index (LPI) 2014–2018 (`LP.LPI.OVRL.XQ`)

---

## 1. Alasan Pemilihan Perspektif Balanced Scorecard

Sesuai `Panduan_Tugas_Besar_DWBI_2026.md`, perspektif BSC yang relevan untuk studi kasus **Logistik & Supply Chain** adalah *Proses Internal* dan *Pelanggan*. Proyek ini menetapkan **Proses Internal** sebagai satu-satunya perspektif BSC karena:
1. Seluruh kekuatan inti dataset berada pada metrik operasional pemenuhan dan pengiriman (`Shipping Mode`, `Days for shipping (real)`, `Days for shipment (scheduled)`, `Delivery Status`, `Order Status`, `Late_delivery_risk`, dan `Type` pembayaran).
2. Integrasi skor **World Bank LPI** memungkinkan pembedaan objektif antara hambatan **proses internal perusahaan (SLA & pemrosesan)** vs **infrastruktur logistik negara tujuan**.

---

## 2. Objective Utama

> **Objective:** Meningkatkan keandalan, ketepatan waktu, dan efisiensi proses pengiriman pesanan lintas layanan (*shipping mode*) dan negara tujuan guna menekan keterlambatan serta pembatalan pengiriman.

---

## 3. Tujuan Bisnis, Operasional, dan Strategis Pembuatan 6 KPI

Keenam KPI tidak disusun sebagai angka terpisah, melainkan sebagai **satu sistem kendali menyeluruh (*end-to-end*)** pada alur *order-to-delivery* agar manajemen dan tim logistik bisa menjawab 4 pertanyaan kritis: *seberapa andal layanan kita saat ini, di mana akar masalahnya, bagaimana mencegahnya sebelum terjadi, dan ke mana anggaran perbaikan harus diarahkan.*

### A. Tiga Pilar Tujuan
1. **Tujuan Bisnis (Manajemen & Tim Eksekutif):**
   - Menjaga kepercayaan dan retensi pelanggan melalui janji waktu kirim yang realistis dan ditepati.
   - Melindungi pendapatan serta margin dari kebocoran transaksi gagal dan *suspected fraud* (khususnya kanal `TRANSFER`).
   - Memastikan alokasi anggaran perbaikan tepat sasaran dengan memisahkan masalah **internal** perusahaan vs kendala **eksternal** negara tujuan.
2. **Tujuan Operasional (Tim Logistik, Gudang & Supply Chain):**
   - Mengukur kecepatan siklus pemrosesan aktual (`lead time`) dan mendeteksi *bottleneck* spesifik pada tiap kelas layanan (`First Class`, `Second Class`, `Same Day`, `Standard Class`).
   - Mengubah pola kerja dari **reaktif** (baru tahu terlambat setelah barang tiba) menjadi **proaktif** lewat *early warning* prediksi keterlambatan sebelum pengiriman dilepas.
3. **Tujuan Analitik & Arsitektur DWBI:**
   - Memanfaatkan Data Warehouse (Star Schema) untuk agregasi bersih di level Order tanpa *double-counting*.
   - Membuktikan nilai tambah integrasi data eksternal (**World Bank LPI**) dan **Data Mining prediktif** untuk mendukung keputusan berbasis bukti nyata (*data-driven decision making*).

### B. Pemetaan Tiap KPI ke Tujuan Bisnis & Keputusan Eksekutif

| Kode | Fokus Pengukuran | Pertanyaan Bisnis yang Dijawab | Dampak & Keputusan Eksekutif yang Didorong |
|---|---|---|---|
| **KPI-1** | Keandalan pemenuhan janji (*OTD Rate*) | Berapa persen pesanan yang benar-benar sampai tepat/lebih cepat dari SLA? | Menetapkan prioritas perbaikan layanan; mengevaluasi kelayakan promosi & janji pengiriman ke pelanggan. |
| **KPI-2** | Kecepatan siklus aktual (*Avg Lead Time*) | Berapa lama waktu nyata yang dibutuhkan operasional untuk mengirim pesanan? | Mengukur kapasitas pemrosesan gudang/kurir dan menjadi acuan efisiensi waktu kirim absolut. |
| **KPI-3** | Akurasi komitmen SLA (*Schedule Variance*) | Apakah keterlambatan disebabkan operasional lambat atau SLA terlalu agresif? | Dasar **kalibrasi ulang SLA** `First Class` (1→2 hari) & `Second Class` (2→4 hari) serta evaluasi ulang tarif layanan premium. |
| **KPI-4** | Kebocoran operasional & risiko fraud (*Cancellation Rate*) | Berapa porsi pesanan gagal kirim akibat pembatalan atau indikasi *fraud*? | Pengetatan verifikasi pembayaran & kontrol *anti-fraud* terfokus pada kanal **`TRANSFER`** (sumber 100% pembatalan & fraud). |
| **KPI-5** | Deteksi dini proaktif (*Predictive Late Risk*) | Pesanan mana yang berisiko tinggi terlambat **sebelum** barang dikirim? | Implementasi *early warning system* untuk memprioritaskan *picking/packing* atau mengalihkan ekspedisi pada order berisiko tinggi. |
| **KPI-6** | Isolasi faktor internal vs eksternal (*High-LPI OTD*) | Apakah keterlambatan dipicu buruknya logistik negara tujuan atau masalah internal? | Mencegah salah investasi: karena OTD negara LPI tinggi tetap 42,59%, anggaran difokuskan ke pembenahan **proses & SLA internal**, bukan sekadar mengganti koridor/mitra luar negeri. |

---

## 4. Aturan Metodologi & Unit Pengukuran (Level Order)

- **Grain Tabel Fakta (`fact_order_shipment`):** **Order Item** (`180.519` baris) agar seluruh dimensi produk dan nilai finansial tidak kehilangan detail.
- **Unit Evaluasi KPI Pengiriman (`vw_order_shipment`):** **Order** (`65.752` `order_id` unik; terdiri dari `62.897` order terkirim non-canceled dan `2.855` order `Shipping canceled`).
- **Dasar Teknis:** Hasil EDA membuktikan **0 order** memiliki perbedaan status atau durasi pengiriman antar-item dalam satu `order_id`. Evaluasi di level Order mencegah *double-counting* pada pesanan multi-item (1–5 item per order).
- **Pembagian Populasi Order:**
  - `Advance shipping`: `15.127` order
  - `Shipping on time`: `11.722` order → total tepat waktu = **`26.849` order**
  - `Late delivery`: **`36.048` order**
  - `Shipping canceled`: **`2.855` order** (`CANCELED` = `1.367` + `SUSPECTED_FRAUD` = `1.488`)

---

## 5. Ringkasan 6 KPI Proses Internal

| Kode | Nama KPI | Rumus Singkat (Level Order) | Aktual Baseline | Target | Status Awal |
|---|---|---|---:|---:|---|
| **KPI-1** | On-Time Delivery (OTD) Rate | `(Advance + On Time) / Order Terkirim × 100%` | **42,69%** (`26.849 / 62.897`) | **≥ 85%** | **Tidak Tercapai** |
| **KPI-2** | Rata-rata Durasi Pengiriman Aktual | `AVG(days_shipping_real)` *(non-canceled)* | **3,50 hari** (`220.235 / 62.897`) | **≤ 3,00 hari** | **Tidak Tercapai** |
| **KPI-3** | Rata-rata Deviasi Jadwal (*Schedule Variance*) | `AVG(days_shipping_real - days_shipment_scheduled)` *(non-canceled)* | **+0,57 hari** (`+35.593 / 62.897`) | **≤ 0,00 hari** | **Tidak Tercapai** |
| **KPI-4** | Tingkat Pembatalan Pengiriman (*Cancellation Rate*) | `Order Shipping canceled / Total Order × 100%` | **4,34%** (`2.855 / 65.752`) | **≤ 5,00%** | **Tercapai** |
| **KPI-5** | Rasio Risiko Keterlambatan & Deteksi Dini (Data Mining) | `% Late_delivery_risk = 1` + F1-Score model klasifikasi | Risiko **54,82%** (`36.048 / 65.752`) | Risiko **≤ 15%**, Model **F1 ≥ 75%** | **Tidak Tercapai** *(model diukur di Fase 5)* |
| **KPI-6** | OTD Rate Negara Tujuan Ber-LPI Tinggi (≥ 3,50) | `Order Tepat Waktu (LPI High) / Order Terkirim (LPI High) × 100%` | **42,59%** (`13.682 / 32.126`) | **≥ 85%** | **Tidak Tercapai** |

---

## 6. Spesifikasi Detail Tiap KPI

### KPI-1 — On-Time Delivery (OTD) Rate
- **Tujuan Bisnis:** Mengukur persentase pengiriman yang berhasil sampai sebelum atau tepat pada jadwal SLA yang dijanjikan.
- **Populasi & Sumber Kolom:** Seluruh order terkirim (`delivery_status <> 'Shipping canceled'`, `N = 62.897`) dari `vw_order_shipment` (`is_on_time`, `is_canceled`).
- **Rumus Matematis:**
  $$\text{OTD Rate} = \frac{\text{Jumlah Order (Advance shipping + Shipping on time)}}{\text{Jumlah Order Terkirim (non-canceled)}} \times 100\%$$
- **Implementasi SQL (`dw_logistics.vw_kpi_summary`):**
  ```sql
  ROUND(100.0 * SUM(CASE WHEN is_canceled = 0 AND is_on_time = 1 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN is_canceled = 0 THEN 1 ELSE 0 END), 0), 2)
  ```
- **Aktual Baseline:** `(15.127 + 11.722) / 62.897 = 26.849 / 62.897 = 42,69%`.
- **Target & Justifikasi:** **≥ 85%** — ambang batas standar minimum layanan logistik kompetitif (industri ritel/e-commerce umumnya menargetkan 85–95%).
- **Aturan Evaluasi:** `Tercapai` jika OTD Rate **≥ 85%**; `Tidak Tercapai` jika **< 85%**.
- **Status Aktual:** **Tidak Tercapai** (gap `-42,31` poin persentase). Breakdown kritis: `First Class` **0,00%**, `Second Class` **20,01%**, `Same Day` **51,63%**, `Standard Class` **60,15%**.

---

### KPI-2 — Rata-rata Durasi Pengiriman Aktual (*Average Shipping Lead Time*)
- **Tujuan Bisnis:** Mengukur kecepatan rata-rata proses pengiriman dari tanggal pemesanan hingga barang dikirimkan.
- **Populasi & Sumber Kolom:** Order terkirim non-canceled (`N = 62.897`) dari `vw_order_shipment` (`days_shipping_real`, `is_canceled`).
- **Rumus Matematis:**
  $$\text{Avg Shipping Lead Time} = \frac{\sum \text{days\_shipping\_real}}{\text{Jumlah Order Terkirim (non-canceled)}}$$
- **Implementasi SQL (`dw_logistics.vw_kpi_summary`):**
  ```sql
  ROUND(AVG(CASE WHEN is_canceled = 0 THEN days_shipping_real END), 2)
  ```
- **Aktual Baseline:** `220.235 / 62.897 = 3,50 hari` (dibandingkan rata-rata jadwal SLA sebesar `2,94 hari`).
- **Target & Justifikasi:** **≤ 3,00 hari** — selaras dengan rata-rata jadwal SLA eksisting perusahaan (`2,94 hari`).
- **Aturan Evaluasi:** `Tercapai` jika rata-rata durasi **≤ 3,00 hari**; `Tidak Tercapai` jika **> 3,00 hari**.
- **Status Aktual:** **Tidak Tercapai** (lebih lambat `0,50 hari` dari target).

---

### KPI-3 — Rata-rata Deviasi Jadwal (*Average Schedule Variance / Delay Days*)
- **Tujuan Bisnis:** Mengukur selisih rata-rata antara realisasi pengiriman dan jadwal SLA (positif = terlambat, nol = tepat waktu, negatif = lebih cepat).
- **Populasi & Sumber Kolom:** Order terkirim non-canceled (`N = 62.897`) dari `vw_order_shipment` (`delay_days = days_shipping_real - days_shipment_scheduled`).
- **Rumus Matematis:**
  $$\text{Avg Schedule Variance} = \frac{\sum (\text{days\_shipping\_real} - \text{days\_shipment\_scheduled})}{\text{Jumlah Order Terkirim (non-canceled)}}$$
- **Implementasi SQL (`dw_logistics.vw_kpi_summary`):**
  ```sql
  ROUND(AVG(CASE WHEN is_canceled = 0 THEN delay_days END), 2)
  ```
- **Aktual Baseline:** `+35.593 / 62.897 = +0,57 hari` *(khusus 36.048 order yang terlambat, rata-rata keterlambatan mencapai `+1,62 hari`)*.
- **Target & Justifikasi:** **≤ 0,00 hari** — rata-rata realisasi tidak boleh melampaui komitmen SLA yang dijanjikan.
- **Aturan Evaluasi:** `Tercapai` jika deviasi **≤ 0,00 hari**; `Tidak Tercapai` jika **> 0,00 hari**.
- **Status Aktual:** **Tidak Tercapai**. Hanya layanan `Standard Class` (`-0,01 hari`) yang memenuhi target; `Second Class` terburuk (`+2,00 hari`), disusul `First Class` (`+1,00 hari`) dan `Same Day` (`+0,48 hari`).

---

### KPI-4 — Tingkat Pembatalan Pengiriman (*Shipping Cancellation Rate*)
- **Tujuan Bisnis:** Memantau proporsi pesanan yang gagal dikirim karena pembatalan order maupun indikasi kecurangan (*suspected fraud*).
- **Populasi & Sumber Kolom:** Seluruh order (`N = 65.752`) dari `vw_order_shipment` (`is_canceled`) dan `dim_shipping` (`order_status`, `payment_type`).
- **Rumus Matematis:**
  $$\text{Shipping Cancellation Rate} = \frac{\text{Jumlah Order (Delivery Status = Shipping canceled)}}{\text{Total Seluruh Order}} \times 100\%$$
- **Implementasi SQL (`dw_logistics.vw_kpi_summary`):**
  ```sql
  ROUND(100.0 * SUM(is_canceled) / NULLIF(COUNT(*), 0), 2)
  ```
- **Aktual Baseline:** `2.855 / 65.752 = 4,34%` (terdiri dari `CANCELED` `1.367` order dan `SUSPECTED_FRAUD` `1.488` order).
- **Target & Justifikasi:** **≤ 5,00%** — batas toleransi pembatalan operasional lintas kanal pembayaran.
- **Aturan Evaluasi:** `Tercapai` jika tingkat pembatalan **≤ 5,00%**; `Tidak Tercapai` jika **> 5,00%**.
- **Status Aktual:** **Tercapai** (`4,34% ≤ 5,00%`). Namun temuan penting: **100%** pembatalan dan `SUSPECTED_FRAUD` terjadi hanya pada metode pembayaran **`TRANSFER`** (tingkat pembatalan khusus kanal `TRANSFER` mencapai **15,79%**).

---

### KPI-5 — Rasio Risiko Keterlambatan & Akurasi Deteksi Dini (*Predictive Late Delivery Risk — Data Mining*)
- **Tujuan Bisnis:** Menekan proporsi pesanan berisiko terlambat sekaligus memastikan sistem mampu mendeteksi pesanan berisiko **sebelum barang dikirim** menggunakan model klasifikasi prediktif.
- **Populasi & Sumber Kolom:** Seluruh order (`N = 65.752`) dari `vw_order_shipment` (`late_delivery_risk`, `predicted_late_prob`, `predicted_late_flag`) dengan fitur pra-pengiriman (anti *data leakage*).
- **Rumus Matematis:**
  1. **Rasio Historis:** $\text{Late Risk Rate} = \frac{\sum \text{late\_delivery\_risk}}{\text{Total Order}} \times 100\%$
  2. **Performa Model Klasifikasi (Fase 5):** $\text{F1-Score} = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$ pada kelas positif (`late_delivery_risk = 1`).
- **Implementasi SQL (`dw_logistics.vw_kpi_summary`):**
  ```sql
  ROUND(100.0 * SUM(late_delivery_risk) / NULLIF(COUNT(*), 0), 2)
  ```
- **Aktual Baseline:** Rasio risiko historis `36.048 / 65.752 = 54,82%`. Nilai F1-Score model diisi setelah Fase 5 (Data Mining).
- **Target & Justifikasi:** Rasio risiko **≤ 15%** (selaras dengan target OTD ≥ 85%) dan performa model deteksi dini **F1-Score ≥ 75%** agar peringatan dini layak dipakai operasional.
- **Aturan Evaluasi:**
  - Komponen risiko operasional: `Tercapai` jika **≤ 15%**, `Tidak Tercapai` jika **> 15%**.
  - Komponen model prediktif: `Tercapai` jika **F1-Score ≥ 75%** (bebas *data leakage*), `Tidak Tercapai` jika **< 75%**.
- **Status Aktual:** Risiko operasional **Tidak Tercapai** (`54,82%`); performa model menunggu Fase 5.

---

### KPI-6 — OTD Rate Negara Tujuan Ber-LPI Tinggi (*High-LPI Destination OTD — Integrasi World Bank LPI*)
- **Tujuan Bisnis:** Memverifikasi efektivitas proses internal pada koridor negara tujuan yang memiliki infrastruktur & kinerja logistik terbaik dunia (skor World Bank LPI Overall **≥ 3,50**), sehingga jelas apakah keterlambatan disebabkan faktor eksternal negara tujuan atau internal perusahaan.
- **Populasi & Sumber Kolom:** Order terkirim non-canceled menuju negara kategori `lpi_tier = 'High'` (`lpi_overall ≥ 3,50`, `N = 32.126` order terkirim dari `33.617` total order LPI High) hasil *join* `vw_order_shipment` × `dim_country_lpi`.
- **Rumus Matematis:**
  $$\text{High-LPI OTD Rate} = \frac{\text{Jumlah Order Tepat Waktu (LPI Tier = High)}}{\text{Jumlah Order Terkirim Non-Canceled (LPI Tier = High)}} \times 100\%$$
- **Implementasi SQL (`dw_logistics.vw_kpi_summary`):**
  ```sql
  ROUND(100.0 * SUM(CASE WHEN is_canceled = 0 AND lpi_tier = 'High' AND is_on_time = 1 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN is_canceled = 0 AND lpi_tier = 'High' THEN 1 ELSE 0 END), 0), 2)
  ```
- **Aktual Baseline:** `13.682 / 32.126 = 42,59%` *(dibandingkan LPI Medium `42,56%` dan LPI Low `43,15%`)*.
- **Target & Justifikasi:** **≥ 85%** — negara ber-LPI tinggi memiliki bea cukai dan infrastruktur logistik unggul sehingga seharusnya mencapai target OTD penuh.
- **Aturan Evaluasi:** `Tercapai` jika High-LPI OTD Rate **≥ 85%**; `Tidak Tercapai` jika **< 85%**.
- **Status Aktual:** **Tidak Tercapai** (`42,59%`). Temuan ini membuktikan bahwa keterlambatan bersifat sistemik dari **proses internal / penetapan SLA perusahaan**, bukan karena rendahnya kualitas logistik negara tujuan.
