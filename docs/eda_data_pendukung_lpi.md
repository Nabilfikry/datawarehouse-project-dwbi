# Exploratory Data Analysis (EDA) — Data Pendukung World Bank LPI & Integrasi

**Sumber Data Pendukung:** `Dataset/API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084/API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084.csv` + `Metadata_Country_API_LP.LPI.OVRL.XQ_DS2_en_csv_v2_257084.csv` (World Bank WDI, indikator `LP.LPI.OVRL.XQ`)  
**Skrip Reproduksi:** `scripts/eda_lpi.py`

---

## 1. Profil Data Pendukung World Bank LPI (2014–2018)

- **Format File:** CSV wide-format dengan 4 baris header metadata sebelum kolom tabel; encoding `utf-8-sig`.
- **Jumlah Baris Mentah:** 266 baris (terdiri dari negara berdaulat dan agregat regional/pendapatan seperti `AFE`, `WLD`).
- **Indikator:** `Logistics performance index: Overall (1=low to 5=high)` (`LP.LPI.OVRL.XQ`), dipublikasikan setiap 2 tahun pada rentang studi kasus (**2014, 2016, 2018**).
- **Statistik Skor Negara (non-agregat):**
  - Tahun **2014**: 159 negara | min `1,77` | mean `2,89` | max `4,12`
  - Tahun **2016**: 159 negara | min `1,60` | mean `2,88` | max `4,23`
  - Tahun **2018**: 159 negara | min `1,95` | mean `2,86` | max `4,20`
- **Atribut Tambahan (`Metadata_Country`):** `Region` (`wb_region`) dan `IncomeGroup` (`income_group`), dipisahkan pada baris tanpa `Region` untuk membuang entitas agregat saat ETL.

---

## 2. Hasil Join & Cakupan Integrasi dengan DataCo

- **Aturan Pemetaan Tahun LPI di ETL:**
  - Order tahun `2015` → LPI `2014` *(fallback 2016 / 2018)*
  - Order tahun `2016` → LPI `2016` *(fallback 2014 / 2018)*
  - Order tahun `2017` → LPI `2016` *(fallback 2018 / 2014)*
  - Order tahun `2018` → LPI `2018` *(fallback 2016 / 2014)*
- **Cakupan Negara:** **154 dari 164 negara** di DataCo (93,90%) memiliki skor LPI valid. 10 negara/wilayah tidak memiliki skor LPI 2014–2018 (`Barbados`, `Belize`, `Eswatini`, `French Guiana`, `Guadeloupe`, `Martinique`, `South Sudan`, `Suriname`, `Taiwan, China`, `Western Sahara`) dan otomatis dipetakan ke fallback `lpi_sk = 0` (`Unknown`).
- **Cakupan Order:** **65.625 dari 65.752 order (99,81%)** berhasil mendapatkan skor LPI resmi World Bank; hanya 127 order (0,19%) masuk kategori `Unknown`.

---

## 3. Evaluasi KPI #6 & Insight Integrasi

| LPI Tier (Skor Overall) | Jumlah Order | Order Terkirim | OTD Rate | Avg Durasi Aktual | Cancellation Rate |
|---|---:|---:|---:|---:|---:|
| **High (≥ 3,50)** *(KPI #6)* | 33.617 | 32.126 | **42,59%** | 3,50 hari | 4,44% |
| **Medium (2,75 – 3,49)** | 20.674 | 19.790 | 42,56% | 3,51 hari | 4,28% |
| **Low (< 2,75)** | 11.334 | 10.860 | 43,15% | 3,50 hari | 4,18% |
| **Unknown** | 127 | 121 | 47,93% | 3,45 hari | 4,72% |

> **Status KPI #6 (OTD Negara Ber-LPI Tinggi ≥ 3,50):** Aktual **42,59%** vs Target **≥ 85%** → **Tidak Tercapai**.  
> **Insight Utama Integrasi:** Negara tujuan dengan infrastruktur & sistem logistik terbaik di dunia (LPI `High`, seperti AS, Jerman, Inggris, Jepang) justru mencatat OTD **42,59%**—hampir identik dengan negara LPI `Medium` (42,56%) dan `Low` (43,15%). Hal ini membuktikan secara empiris bahwa keterlambatan disebabkan oleh **faktor internal perusahaan (penetapan SLA terlalu agresif pada `First Class` & `Second Class`)**, bukan oleh hambatan infrastruktur negara tujuan.
