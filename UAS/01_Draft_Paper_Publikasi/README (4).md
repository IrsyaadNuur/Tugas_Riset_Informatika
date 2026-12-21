# Draft Paper Publikasi (Standar Jurnal SINTA 3): Rekomendasi Jurusan Santri (`Random Forest–AHP–SAW`)

**Judul Paper:** *Sistem Rekomendasi Jurusan Kuliah Berdasarkan Nilai Akademik dan Preferensi Kampus Santri Menggunakan Model Hibrida Random Forest–AHP–SAW*  
**Judul (EN):** *A Study Program Recommendation System for Santri Based on Academic Grades and Campus Preferences Using a Hybrid Random Forest–AHP–SAW Model*  
**Penulis:** Irsyaad Nuur Wicaksana $^1$, Basuki Rahmat $^2$  
**Afiliasi:** Program Studi Informatika, Fakultas Ilmu Komputer, Universitas Pembangunan Nasional "Veteran" Jawa Timur  

---

## 1. File Utama di Folder Ini
- [`Draft_Paper_Publikasi_SINTA3_Sistem_Rekomendasi_Jurusan_Santri_Revisi.docx`](./Draft_Paper_Publikasi_SINTA3_Sistem_Rekomendasi_Jurusan_Santri_Revisi.docx) — Naskah draf format jurnal nasional terakreditasi SINTA 3, dengan Abstrak dwibahasa (ID/EN), 9 persamaan beserta paragraf penjelasan variabel, 5 gambar beserta paragraf penjelasan, 9 tabel, dan 23 referensi IEEE Style. Bab: 1 Pendahuluan, 2 Metode Penelitian, 3 Hasil dan Pembahasan, 4 Kesimpulan, 5 Daftar Pustaka.
- [`Draft_Paper_Publikasi_SINTA3_Sistem_Rekomendasi_Jurusan_Santri_Revisi.pdf`](./Draft_Paper_Publikasi_SINTA3_Sistem_Rekomendasi_Jurusan_Santri_Revisi.pdf) — Versi PDF.

## 2. Sorotan Hasil Eksperimen Utama pada Paper
Dataset simulasi 597 santri (477 pengembangan, 120 uji).
- **Macro F1 klasifikasi:** validasi silang SVM `0,392`, Gradient Boosting `0,386`, Random Forest `0,369`; pada data uji Random Forest tertinggi `0,384`. Ketiganya jauh di atas baseline kelas mayoritas (`0,061`) tetapi selisihnya lebih kecil daripada simpangan baku antar lipatan.
- **Top-3 accuracy Random Forest:** `0,867` pada data uji, sehingga tiga rumpun teratas layak menjadi kandidat Tahap 2.
- **Ablasi:** nilai mata pelajaran pesantren menaikkan macro F1 sebesar `0,036`; SMOTE tidak menambah kinerja (`+0,009` bila dihapus).
- **Kualitas peringkat:** tahap SAW menaikkan Hit Rate@5 pasangan jurusan–kampus dari `0,125` menjadi `0,333` dan NDCG@5 dari `0,073` menjadi `0,198`, seluruhnya melalui kriteria kampus pilihan; tidak ada peningkatan yang dapat dibedakan dari nol pada tingkat program studi.
- **AHP:** seluruh matriks konsisten; CR gabungan `0,0025` (batas `0,1`).
- **SUS (simulasi):** `73,9` (SD `11,3`), di atas ambang `68`.

## 3. Catatan Sebelum Submit
- Hasil berasal dari **data sintetis** dan SUS dari **responden simulasi**; ganti dengan data pesantren nyata dan uji pengguna sebenarnya.
- XGBoost diganti HistGradientBoosting dan SHAP diganti permutation importance; keduanya dicantumkan pada naskah.
- Pastikan format, jumlah halaman, dan gaya sitasi sesuai template jurnal yang dituju.
