# Tugas Riset Informatika — Sistem Rekomendasi Jurusan Kuliah bagi Santri

**Nama Mahasiswa:** Irsyaad Nuur Wicaksana (`NPM 23081010241`)  
**Dosen Pengampu:** Dr. Basuki Rahmat, S.Si., MT.  
**Program Studi:** Informatika, Fakultas Ilmu Komputer, UPN "Veteran" Jawa Timur  
**Judul Penelitian:** *Sistem Rekomendasi Jurusan Kuliah Berdasarkan Nilai Akademik dan Preferensi Kampus Santri Menggunakan Model Hibrida Random Forest–AHP–SAW*

> **Catatan penting:** seluruh data pada kedua tugas adalah **sintetis (simulasi)**, bukan data santri nyata. Hasil eksperimen di UAS dan skor SUS (20 responden simulasi) hanya menguji kelayakan rangkaian metode, bukan temuan empiris. Ganti dengan data pesantren mitra sebelum dipublikasikan.

---

## Struktur Folder
```
.
├── README.md                  ← berkas ini
├── UTS/                       ← perencanaan riset
│   ├── 01_Proposal_Penelitian/
│   ├── 02_Dataset_Rencana_Riset_Kecil/
│   ├── 03_Research_Gap/
│   ├── 04_Research_Mind_Map/
│   ├── 05_Rencana_Evaluation_Metric/
│   └── 06_Referensi_Paper/
└── UAS/                       ← pelaksanaan dan pelaporan riset
    ├── 01_Draft_Paper_Publikasi/
    ├── 02_Dataset_dan_Eksperimen_Riset_Kecil/
    └── 03_PPT_Presentasi/
```

## Alur Tugas
| Tahap | Folder | Isi | Hasil |
|---|---|---|---|
| UTS | [`UTS/`](./UTS/README.md) | Proposal pra-skripsi, dataset rencana, research gap, mind map, rencana metrik evaluasi, 25 referensi | Rancangan penelitian |
| UAS | [`UAS/`](./UAS/README.md) | Draft paper SINTA 3, dataset dan eksperimen riset kecil, PPT 13 slide | Hasil eksperimen dan naskah |

## UTS — Perencanaan
1. [`01_Proposal_Penelitian/`](./UTS/01_Proposal_Penelitian/) — Proposal Pra-Skripsi (`.docx`) sesuai pedoman Fasilkom UPN "Veteran" Jawa Timur.
2. [`02_Dataset_Rencana_Riset_Kecil/`](./UTS/02_Dataset_Rencana_Riset_Kecil/) — Dataset sintetis: 600 santri mentah (592 setelah dibersihkan), 115 alternatif jurusan–kampus, contoh matriks dan bobot AHP, skrip pembangkit.
3. [`03_Research_Gap/`](./UTS/03_Research_Gap/) — Empat kesenjangan penelitian dan matriks *state-of-the-art* 2019–2026.
4. [`04_Research_Mind_Map/`](./UTS/04_Research_Mind_Map/) — Mind map riset (`.png`, `.svg`).
5. [`05_Rencana_Evaluation_Metric/`](./UTS/05_Rencana_Evaluation_Metric/) — Rumus dan kriteria keberhasilan: Accuracy, Macro F1, Top-k, Hit Rate@k, NDCG@k, CR AHP, SUS, SHAP, uji Friedman.
6. [`06_Referensi_Paper/`](./UTS/06_Referensi_Paper/) — 25 referensi gaya IEEE (`.docx`, `.csv`, `.xlsx`, `.bib`).

## UAS — Pelaksanaan
1. [`01_Draft_Paper_Publikasi/`](./UAS/01_Draft_Paper_Publikasi/) — Draft paper jurnal nasional SINTA 3 (`.docx` dan `.pdf`): abstrak ID/EN, 9 persamaan, 5 gambar, 9 tabel, 23 referensi.
2. [`02_Dataset_dan_Eksperimen_Riset_Kecil/`](./UAS/02_Dataset_dan_Eksperimen_Riset_Kecil/) — Dataset simulasi 597 santri (split 477/120), hasil eksperimen (`.xlsx` dan CSV), skrip dan notebook, 8 gambar, data SUS simulasi, laporan eksperimen.
3. [`03_PPT_Presentasi/`](./UAS/03_PPT_Presentasi/) — Slide presentasi 13 halaman 16:9 dengan catatan pembicara.

## Ringkasan Penelitian
Santri lulusan pesantren perlu memilih jurusan sekaligus kampus, tetapi penelitian rekomendasi jurusan yang ada belum memakai nilai mata pelajaran pesantren dan preferensi kampus. Model hibrida dua tahap yang diusulkan:

1. **Tahap 1, Random Forest:** memprediksi probabilitas kecocokan rumpun jurusan dari nilai rapor semester 1–5 (mata pelajaran umum dan pesantren) beserta fitur turunan.
2. **Tahap 2, SAW dengan bobot AHP:** memeringkat pasangan jurusan–kampus pada 5 kriteria (probabilitas kecocokan, kesesuaian kampus pilihan, akreditasi, keketatan, biaya); bobot diuji konsistensinya (CR ≤ 0,1).

## Ringkasan Hasil UAS (data sintetis, 597 santri)
| Aspek | Hasil |
|---|---|
| Komparasi algoritma | Macro F1 validasi silang: SVM 0,392, Gradient Boosting 0,386, Random Forest 0,369; pada data uji Random Forest tertinggi (0,384). Selisih tiga teratas lebih kecil dari simpangan baku antar lipatan; baseline 0,061 |
| Ablasi | Tanpa nilai pesantren: −0,036 macro F1; tanpa SMOTE: +0,009 (SMOTE tidak terbukti bermanfaat) |
| Kualitas peringkat | Hit Rate@5 pasangan jurusan–kampus naik dari 0,125 ke 0,333 (NDCG@5 0,073 ke 0,198), seluruhnya melalui kriteria kampus pilihan; tanpa peningkatan berarti pada tingkat program studi |
| AHP | Seluruh matriks konsisten; CR gabungan 0,0025; bobot terbesar C1 probabilitas kecocokan (0,361) |
| Kepentingan fitur | Matematika dan jenis peminatan paling berpengaruh |
| SUS | 73,9 (SD 11,3), responden simulasi |

## Penyesuaian dari Rancangan UTS ke UAS
- XGBoost diganti **HistGradientBoosting** (scikit-learn) dan SHAP diganti **permutation importance**, karena paket tidak tersedia saat eksperimen.
- SMOTE diimplementasikan sendiri (interpolasi k-tetangga terdekat, hanya pada data latih).
- Klasifikasi dievaluasi pada tingkat rumpun (7 kelas); Tahap 2 memeringkat alternatif dari tiga rumpun teratas Tahap 1.
- Dataset UAS (597 santri) dibangkitkan ulang dan berbeda dari dataset UTS (600 santri).

## Cara Menjalankan Ulang
```bash
pip install numpy pandas scikit-learn scipy matplotlib openpyxl

# Dataset UTS (benih acak 20261220)
python UTS/02_Dataset_Rencana_Riset_Kecil/generate_dataset.py UTS/02_Dataset_Rencana_Riset_Kecil/

# Dataset dan eksperimen UAS (hasil ke folder hasil/)
cd UAS/02_Dataset_dan_Eksperimen_Riset_Kecil
python bangkitkan_data_simulasi.py
python eksperimen_rekomendasi_santri.py
```
Eksperimen UAS memakai validasi silang bersarang sehingga butuh waktu cukup lama.
