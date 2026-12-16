# Peraturan Agen Proyek — Tugas Besar DWBI 2026

Dokumen ini menjadi panduan kerja wajib bagi agen AI selama membantu pengerjaan proyek **Tugas Besar BBK3BAB3 – Data Warehouse dan Business Intelligence (Studi Kasus: Logistik & Supply Chain)**.

---

## 1. Manajemen Konteks Dinamis (`context.md`)

1. **Baca sebelum bertindak:** Setiap awal sesi atau sebelum mengambil keputusan teknis, baca `context.md` terlebih dahulu untuk menyelaraskan pekerjaan dengan kondisi terbaru proyek.
2. **Perbarui otomatis setiap ada perubahan:** Setelah keputusan diambil, komponen selesai, file baru dibuat, atau arah desain berubah, langsung perbarui `context.md`.
3. **Hapus konteks usang secara otomatis (Auto-Pruning):**
   - `context.md` hanya menyimpan **kondisi terkini yang aktif dipakai** (*single source of truth*).
   - Hapus segera opsi yang ditolak, keputusan lama yang sudah diganti, catatan eksperimen gagal yang tidak lagi relevan, placeholder yang sudah terisi, atau referensi file yang sudah dihapus.
   - Jangan mengubah `context.md` menjadi log historis/changelog panjang. Ganti isi lama langsung dengan keadaan terbaru.
4. **Tetap ringkas & terstruktur:** Simpan fakta kunci, keputusan aktif, skema/arsitektur terbaru, inventaris file aktif, dan langkah berikutnya saja—jangan menempelkan data mentah berukuran besar.

---

## 2. Kepatuhan terhadap Panduan Tugas Besar

Seluruh keluaran wajib mengacu pada `Panduan_Tugas_Besar_DWBI_2026.md`:

1. **Perspektif BSC & KPI (5%):** Gunakan **satu** perspektif Balanced Scorecard (`Proses Internal` atau `Pelanggan`) dan turunkan minimal **5 KPI** yang realistis, terukur dari dataset, serta memiliki nilai target yang jelas agar dapat dievaluasi status **tercapai / tidak tercapai**.
2. **Sumber Data (Wajib Utama + Pendukung):** Integrasikan data utama dengan minimal **1 data pendukung eksternal** dari sumber terbuka yang valid dan memiliki *join key* jelas ke data utama. Jangan mengarang data fiktif tanpa dasar.
3. **Star Schema & RDBMS (5%):** Rancang tabel fakta, tabel dimensi, *grain*, dan *measures* yang konsisten, lalu implementasikan melalui perintah DDL pada RDBMS yang dipilih.
4. **ETL dengan Pentaho (5%):** Seluruh proses *Extract, Transform, Load* (pembersihan data, standarisasi, *join* data pendukung, pengisian tabel dimensi & fakta) dirancang untuk dijalankan di **Pentaho Data Integration (PDI)**.
5. **Data Mining Prediktif (5%):** Terapkan minimal satu metode prediktif (klasifikasi atau regresi) yang mendukung pengukuran KPI.
6. **Dashboard KPI (10%):** Sajikan hasil DW dan data mining dalam dashboard interaktif (Power BI / Tableau / Looker Studio / Metabase) yang menampilkan status tiap KPI (tercapai/tidak tercapai) beserta rekomendasi eksekutif.
7. **Bukti Penggunaan AI:** Bantu dokumentasikan tahap pekerjaan yang dibantu AI bila diminta untuk lampiran laporan.

---

## 3. Aturan Integritas Data & Teknis

1. **Berbasis bukti nyata:** Dilarang mengarang nama kolom, angka statistik, hasil EDA, atau skor evaluasi model. Selalu verifikasi langsung dari file dataset atau hasil eksekusi skrip.
2. **Dataset mentah bersifat *read-only*:** Jangan pernah menimpa atau memodifikasi file mentah (`DataCoSupplyChainDataset.csv` dan dataset pendukung mentah). Simpan hasil olahan di file/folder terpisah.
3. **Anti *Data Leakage* pada Data Mining:** Saat memodelkan prediksi keterlambatan (`Late_delivery_risk`), dilarang memasukkan fitur pasca-pengiriman (`Delivery Status`, `Days for shipping (real)`, `shipping date (DateOrders)`) sebagai input model.
4. **Penanganan kualitas data yang konsisten:**
   - Selalu gunakan encoding `latin-1` saat membaca `DataCoSupplyChainDataset.csv`.
   - Tangani kolom redundan, kolom kosong/konstan, format tanggal, dan normalisasi nama negara berbahasa Spanyol pada kolom `Order Country` secara eksplisit di tahap transformasi/ETL.
5. **Kode & dokumentasi bersih:** Tulis skrip, query SQL, dan dokumentasi laporan dalam format yang rapi, dapat direproduksi, dan mudah dijelaskan saat demo pekan ke-15/16.
6. **Wajib Test-First (TDD):** Setiap kali akan membuat fitur, skrip, skema database, pipeline ETL, atau model baru, **buat pengujian (`tests/`) terlebih dahulu** sebelum menulis implementasinya, pastikan tes memvalidasi kriteria keberhasilan/goal, lalu jalankan tes hingga lulus penuh setelah implementasi selesai.

---

## 4. Aturan Kolaborasi & Perubahan

1. **Konfirmasi keputusan arsitektural:** Sebelum masuk ke implementasi besar (DDL, pipeline ETL, pemodelan akhir, atau struktur laporan), pastikan keputusan kunci (perspektif BSC, daftar KPI & target, data pendukung, RDBMS target, dan tools dashboard) sudah disepakati pengguna.
2. **Keamanan file:** Jangan menghapus file proyek (kode, dataset, laporan, atau hasil model) tanpa persetujuan pengguna. Penghapusan otomatis tanpa izin hanya berlaku untuk **entri usang di dalam `context.md`**.
