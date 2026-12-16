# TUGAS BESAR
**BBK3BAB3 – Data Warehouse dan Business Intelligence** *(Tugas Besar DWBI 2026)*

---

## 1. Tujuan

Mahasiswa mampu menganalisis dan membangun data warehouse dari hasil proses ETL, serta menerapkan metode data mining untuk menyelesaikan permasalahan pada studi kasus. Hasilnya disajikan dalam dashboard untuk menjawab KPI yang diturunkan dari objective.

---

## 2. Pilihan Studi Kasus*

| Domain | Perspektif BSC Relevan | Contoh KPI |
|---|---|---|
| **Retail & E-commerce** | Keuangan, Pelanggan | Pertumbuhan penjualan, nilai rata-rata transaksi, tingkat pembelian ulang, skor ulasan, prediksi churn pelanggan |
| **Kesehatan** | Pelanggan (pasien), Proses Internal | Rata-rata lama rawat inap, tingkat readmisi 30 hari, rasio pasien per tenaga medis, prediksi risiko readmisi |
| **Pendidikan** | Pelanggan (mahasiswa), Pembelajaran & Pertumbuhan | Tingkat kelulusan tepat waktu, rata-rata nilai, angka putus studi, prediksi mahasiswa berisiko gagal |
| **Logistik & Supply Chain** | Proses Internal, Pelanggan | Ketepatan waktu pengiriman, rata-rata durasi kirim, biaya per pengiriman, prediksi keterlambatan |
| **Pariwisata & Perhotelan** | Keuangan, Pelanggan | Tingkat hunian kamar, ADR (average daily rate), tingkat pembatalan, prediksi pembatalan reservasi |

*\*ditentukan oleh dosen kelas*

---

## 3. Sumber Data

- **Data utama:** diambil dari portal data terbuka, misalnya Kaggle, BPS, Google Dataset Search, dll
- **Data pendukung:** data tambahan yang melengkapi data utama dan turut diintegrasikan ke data warehouse

---

## 4. Komponen Pekerjaan dan Penilaian

| No | Komponen Pekerjaan | Bobot |
|---|---|---|
| 1 | Memilih satu perspektif Balanced Scorecard dan menurunkannya menjadi KPI | 5% |
| 2 | Merancang data warehouse berbentuk star schema dan mengimplementasikannya di RDBMS | 5% |
| 3 | Melakukan ETL dari sumber data utama dan pendukung ke data warehouse (Tool: Pentaho) | 5% |
| 4 | Mengolah data dengan satu metode data mining prediktif (mis. klasifikasi, regresi) pada satu atau lebih KPI | 5% |
| 5 | Menyajikan hasil data warehouse dan data mining dalam dashboard yang menarik untuk menjawab KPI, disertai rekomendasi bagi tim eksekutif (Tools: Power BI, Tableau, Data Studio, Metabase) | 10% |
| | **Total** | **30%** |

---

## 5. Struktur Laporan

Laporan disusun dengan urutan berikut:

1. **Sampul (Cover)**
2. **Perumusan Objective, Balanced Scorecard, dan KPI**  
   Menetapkan tujuan utama (objective) analisis berdasarkan salah satu perspektif Balanced Scorecard, lalu menyusun minimal 5 KPI
3. **Analisis Sumber Data**  
   Menjelaskan sumber data utama dan pendukung, disertai exploratory data analysis (EDA) untuk memahami karakteristik data serta mengidentifikasi masalah dan pola awal
4. **Star Schema**  
   Mendefinisikan elemen star schema: tabel fakta, tabel dimensi, dan measures yang relevan. Menerapkan rancangan star schema ke RDBMS menggunakan perintah Data Definition Language
5. **Implementasi ETL**  
   Menjalankan Extract, Transform, Load (ETL) untuk memindahkan dan membersihkan data dari sumber ke data warehouse
6. **Implementasi Data Mining**  
   Menerapkan teknik data mining prediktif untuk menghasilkan insight yang mendukung pengukuran KPI (misal: klasifikasi/ regresi)
7. **Perancangan Dashboard KPI**  
   Membangun dashboard interaktif yang memvisualisasikan KPI untuk mendukung pengambilan keputusan berbasis data. Setiap KPI wajib terjawab dengan status tercapai atau tidak tercapai
8. **Pembagian Tugas Anggota Tim**  
   Menjelaskan pembagian tugas dan tanggung jawab setiap anggota
9. **Lampiran Bukti Penggunaan AI**  
   Melampirkan bukti penggunaan AI selama pengerjaan, berupa link percakapan/ file HTML hasil ekspor. Sebutkan juga tahap pengerjaan yang dibantu AI (mis. EDA, penulisan DDL, ETL, pemodelan, dashboard)

---

## 6. Ketentuan dan Pengumpulan

- **Anggota kelompok:** 4 mahasiswa per kelompok
- **Batas pengumpulan:** akhir minggu ke-14, melalui LMS
- **Format file:** PDF dengan nama `TugasBesar-KelasXX-KelompokXX.pdf` (contoh: `TugasBesar-Kelas01-Kelompok10.pdf`)
- **Dashboard:** cantumkan tautan dashboard yang dapat diakses secara online di dalam laporan
- **Bukti penggunaan AI:** wajib dilampirkan dalam laporan penggunaan AI
- **Demo:** dilaksanakan pada pekan ke-15 dan ke-16 sesuai jadwal dari dosen kelas
