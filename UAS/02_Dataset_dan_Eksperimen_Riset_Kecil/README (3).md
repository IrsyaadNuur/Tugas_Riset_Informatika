# Dataset dan Eksperimen Riset Kecil (UAS): Rekomendasi Jurusan Santri (`Random Forest–AHP–SAW`)

**Nama Mahasiswa:** Irsyaad Nuur Wicaksana (NPM 23081010241)  
**Dosen Pengampu:** Dr. Basuki Rahmat, S.Si., MT.  

> **PERHATIAN:** seluruh data dan hasil pada folder ini berasal dari **simulasi (data sintetis)**, bukan data santri nyata. Skor SUS berasal dari 20 responden simulasi. Hasil hanya menguji kelayakan rangkaian metode dan tidak boleh dilaporkan sebagai temuan empiris.

---

## 1. Ringkasan Hasil Pengujian

### a. Komparasi Algoritma Klasifikasi Rumpun (7 kelas)
Validasi silang bersarang 5 lipatan pada 477 data pengembangan, lalu evaluasi akhir pada 120 data uji.

| Model | Akurasi (CV) | Macro F1 (CV) | Top-3 (CV) | Akurasi (uji) | Macro F1 (uji) | Top-3 (uji) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Random Forest (Usulan)** | 0,447 | 0,369 | 0,830 | 0,467 | **0,384** | **0,867** |
| Gradient Boosting* | 0,467 | 0,386 | 0,820 | 0,425 | 0,331 | 0,833 |
| Decision Tree | 0,363 | 0,314 | 0,708 | 0,317 | 0,261 | 0,783 |
| Naive Bayes | 0,279 | 0,258 | 0,734 | 0,333 | 0,314 | 0,708 |
| KNN | 0,241 | 0,230 | 0,671 | 0,342 | 0,332 | 0,608 |
| SVM | 0,470 | **0,392** | **0,843** | 0,467 | 0,368 | 0,850 |
| Baseline kelas mayoritas | 0,273 | 0,061 | 0,612 | 0,275 | 0,062 | 0,617 |

\*HistGradientBoosting (scikit-learn), pengganti XGBoost. Selisih tiga model teratas lebih kecil daripada simpangan baku antar lipatan (0,035–0,054), sehingga tidak cukup untuk menyatakan salah satunya lebih baik. Uji Friedman: χ² = 21,11; p = 0,0008.

### b. Studi Ablasi (Macro F1)
| Konfigurasi | CV | Uji | Selisih CV | Selisih uji |
| :--- | :---: | :---: | :---: | :---: |
| Model lengkap | 0,369 | 0,384 | — | — |
| Tanpa nilai mapel pesantren | 0,333 | 0,348 | −0,036 | −0,037 |
| Tanpa SMOTE | 0,379 | 0,397 | +0,009 | +0,012 |

### c. Kualitas Daftar Rekomendasi (data uji, n = 120)
| Tingkat | Model | Hit Rate@3 | Hit Rate@5 | NDCG@5 |
| :--- | :--- | :---: | :---: | :---: |
| Pasangan jurusan–kampus | RF saja | 0,073 | 0,125 | 0,073 |
| Pasangan jurusan–kampus | **Hibrida RF–AHP–SAW** | **0,200** | **0,333** | **0,198** |
| Program studi | RF saja | 0,407 | 0,540 | 0,340 |
| Program studi | Hibrida RF–AHP–SAW | 0,400 | 0,550 | 0,352 |

Peningkatan pada tingkat pasangan seluruhnya berasal dari kriteria kampus pilihan (C2); pada tingkat program studi selisihnya tidak dapat dibedakan dari nol.

### d. Bobot AHP dan Kebergunaan
- Bobot gabungan: C1 kecocokan jurusan 0,361 · C2 kampus pilihan 0,240 · C3 akreditasi 0,174 · C5 biaya 0,132 · C4 keketatan 0,092.
- CR gabungan 0,0025 (Pakar-1 0,008; Pakar-2 0,012; Pakar-3 0,009), semuanya ≤ 0,1.
- SUS simulasi 20 responden: rata-rata 73,9 (SD 11,3); 15 dari 20 responden di atas 68.

## 2. Grafik Visualisasi Hasil Eksperimen
### a. Perbandingan Macro F1 Enam Algoritma
![Komparasi Model](./figures/fig6_komparasi_model.png)

### b. Studi Ablasi Klasifikasi
![Ablasi](./figures/fig8_ablasi.png)

### c. Kualitas Peringkat: Hibrida vs Random Forest Saja
![Kualitas Peringkat](./figures/fig7_kualitas_peringkat.png)

### d. Kepentingan Kelompok Fitur (Permutation Importance)
![Kepentingan Fitur](./figures/gambar5_kepentingan_fitur.png)

### e. Diagram Metodologi dan Arsitektur Model
![Metodologi](./figures/gambar1_metodologi.png)
![Arsitektur Hibrida](./figures/gambar3_arsitektur_hibrida.png)

## 3. Daftar File di Folder Ini
- [`Dataset_Riset_Kecil_Santri.xlsx`](./Dataset_Riset_Kecil_Santri.xlsx) — Dataset simulasi 597 santri dari 3 pesantren (51 fitur, 7 rumpun, 26 program studi), dibagi 477 data pengembangan dan 120 data uji. Sheet: `1_Santri_Lengkap`, `2_Santri_Pengembangan_80`, `3_Santri_Uji_20`, `4_Atribut_Kampus_Prodi`, `5_Referensi_Prodi_Rumpun`, `6_AHP_Matriks_Pakar`, `7_AHP_Bobot_SAW`, `8_Santri_Dikeluarkan` (28 santri dengan nilai kosong > 20%), `9_Daya_Tampung_PTN_2026`.
- [`Hasil_Eksperimen_Santri.xlsx`](./Hasil_Eksperimen_Santri.xlsx) — 12 sheet hasil eksperimen; tiap sheet juga tersedia sebagai CSV pada folder [`hasil_csv/`](./hasil_csv/).
- [`bangkitkan_data_simulasi.py`](./bangkitkan_data_simulasi.py) — Skrip pembangkit dataset simulasi.
- [`eksperimen_rekomendasi_santri.py`](./eksperimen_rekomendasi_santri.py) & [`Eksperimen_Santri.ipynb`](./Eksperimen_Santri.ipynb) — Kode eksperimen dan notebook (notebook belum dieksekusi; sel dijalankan dengan menghapus tanda `#`).
- [`SUS_simulasi.csv`](./SUS_simulasi.csv) — Jawaban 10 butir SUS dan skor 20 responden simulasi.
- [`Laporan_Eksperimen_Santri.docx`](./Laporan_Eksperimen_Santri.docx) — Laporan hasil eksperimen dalam format Word.
- [`figures/`](./figures/) — 8 gambar: `gambar1–5` (diagram dan kepentingan fitur pada paper) dan `fig6–8` (grafik hasil).

## 4. Penyesuaian dari Rancangan Proposal
XGBoost diganti HistGradientBoosting, SHAP diganti permutation importance, SMOTE diimplementasikan sendiri, klasifikasi dievaluasi pada tingkat rumpun, dan Tahap 2 memeringkat alternatif dari tiga rumpun teratas Tahap 1.

## 5. Menjalankan Ulang
```bash
pip install numpy pandas scikit-learn scipy matplotlib openpyxl
python bangkitkan_data_simulasi.py
python eksperimen_rekomendasi_santri.py   # hasil ke folder hasil/ (butuh waktu lama)
```
