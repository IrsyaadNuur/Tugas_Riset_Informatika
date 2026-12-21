# Folder Tugas UTS — Riset Informatika

**Nama Mahasiswa:** Irsyaad Nuur Wicaksana (`NPM 23081010241`)  
**Dosen Pengampu:** Dr. Basuki Rahmat, S.Si., MT.  
**Judul Penelitian:** *Sistem Rekomendasi Jurusan Kuliah Berdasarkan Nilai Akademik dan Preferensi Kampus Santri dengan Model Hibrida Random Forest–AHP–SAW*

---

## Daftar Subfolder Tugas UTS
1. [`01_Proposal_Penelitian/`](./01_Proposal_Penelitian/) — Proposal Penelitian (Pra-Skripsi) lengkap sesuai Pedoman Fasilkom UPN "Veteran" Jawa Timur (`.docx` & `README.md`).
2. [`02_Dataset_Rencana_Riset_Kecil/`](./02_Dataset_Rencana_Riset_Kecil/) — Dataset **sintetis** santri (`600` baris mentah; `592` baris × `32` kolom setelah rekayasa fitur), atribut `115` alternatif jurusan–kampus, contoh matriks dan bobot AHP, skrip pembangkit, serta README yang memuat kamus data dan ringkasan statistik (`.csv`, `.py`, & `README.md`).
3. [`03_Research_Gap/`](./03_Research_Gap/) — Analisis 4 kesenjangan penelitian (*Research Gaps*) dan tabel matriks *State-of-the-Art* penelitian terdahulu (`.docx` & `README.md`).
4. [`04_Research_Mind_Map/`](./04_Research_Mind_Map/) — Diagram visual *Research Mind Map* resolusi tinggi (`.png`, `.svg`, `.mmd`, & `README.md`).
5. [`05_Rencana_Evaluation_Metric/`](./05_Rencana_Evaluation_Metric/) — Dokumen spesifikasi dan rumus metrik evaluasi: Accuracy, Macro F1, Top-k, Hit Rate@k, NDCG@k, Consistency Ratio AHP, SUS, SHAP, dan uji Friedman (`.docx` & `README.md`).
6. [`06_Referensi_Paper/`](./06_Referensi_Paper/) — Daftar 25 referensi (gaya IEEE) dalam format `.docx`, `.csv`, `.xlsx`, dan `.bib`, beserta `README.md`.

---

## Ringkasan Penelitian
Santri yang lulus dari pesantren perlu memilih jurusan sekaligus kampus, tetapi penelitian rekomendasi jurusan yang ada belum memakai nilai mata pelajaran pesantren dan preferensi kampus. Penelitian ini mengusulkan model hibrida dua tahap:

1. **Tahap 1, Random Forest:** memprediksi probabilitas kecocokan rumpun jurusan dari nilai rapor 5 semester pada 10 mata pelajaran (5 umum, 5 pesantren) dan fitur turunannya.
2. **Tahap 2, AHP–SAW:** memeringkat pasangan jurusan–kampus dengan 5 kriteria (probabilitas kecocokan, kesesuaian kampus pilihan, akreditasi, keketatan, biaya). Bobot kriteria dihitung dengan AHP dan diuji konsistensinya (CR ≤ 0,1).

Pembanding Tahap 1 adalah XGBoost, Decision Tree, Naive Bayes, KNN, dan SVM. Evaluasi memakai validasi silang bersarang, ablasi (dengan dan tanpa SAW), dan uji kebergunaan SUS.

## Catatan Penting
- **Data pada `02_Dataset_Rencana_Riset_Kecil/` adalah SINTETIS (simulasi), bukan data santri nyata.** Nama kampus, akreditasi, daya tampung, keketatan, dan biaya juga fiktif. Dataset hanya dipakai untuk membangun dan menguji alur pengolahan data, model, dan prototipe. Ganti dengan data asli sebelum menyusun bab hasil.
- Hasil pengujian belum tersedia dan akan diisi setelah eksperimen pada data asli selesai. Angka uji kewajaran pada data sintetis bukan temuan penelitian.
- Daftar pustaka belum diverifikasi ulang seluruhnya; sebagian entri belum memiliki DOI atau halaman. Periksa sebelum dikumpulkan.

## Cara Membangkitkan Ulang Dataset Sintetis
```bash
pip install numpy pandas
python 02_Dataset_Rencana_Riset_Kecil/generate_dataset.py 02_Dataset_Rencana_Riset_Kecil/
```
Benih acak tetap (`20261220`), sehingga hasilnya selalu sama.
