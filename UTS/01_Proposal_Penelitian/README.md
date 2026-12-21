# Proposal Penelitian (Pra-Skripsi)

**Nama Mahasiswa:** Irsyaad Nuur Wicaksana (`NPM 23081010241`)  
**Dosen Pembimbing:** Dr. Basuki Rahmat, S.Si., MT.  
**Program Studi:** Informatika, Fakultas Ilmu Komputer, UPN "Veteran" Jawa Timur  
**Judul:** *Sistem Rekomendasi Jurusan Kuliah Berdasarkan Nilai Akademik dan Preferensi Kampus Santri dengan Model Hibrida Random Forest–AHP–SAW*

---

## Berkas
- `Proposal_Penelitian_Pra_Skripsi_Irsyaad Nuur Wicaksana_23081010241.docx` — proposal lengkap (15 tabel, 7 gambar).

## Struktur Dokumen
| Bagian | Isi |
|---|---|
| Halaman awal | Lembar persetujuan, surat pernyataan orisinalitas, abstrak (ID/EN), kata pengantar, daftar tabel, daftar gambar |
| **Bab I** Pendahuluan | Latar belakang, rumusan masalah, tujuan, manfaat, batasan masalah |
| **Bab II** Tinjauan Pustaka | Penelitian terdahulu; landasan teori (sistem rekomendasi hibrida, algoritma klasifikasi, SMOTE dan interpretabilitas, AHP dan SAW, metrik evaluasi, konteks pendidikan santri, validasi silang); pemilihan metode |
| **Bab III** Metodologi | Tahapan penelitian, pengumpulan data dan rekayasa fitur, praproses dan pembagian data, model hibrida RF–AHP–SAW, skenario pengujian dan evaluasi, ancaman validitas |
| Daftar Pustaka | Gaya IEEE |

## Ringkasan
Model dua tahap: **Random Forest** memprediksi kecocokan rumpun jurusan dari nilai rapor semester 1–5 (mata pelajaran umum dan pesantren), lalu **SAW dengan bobot AHP** memeringkat pasangan jurusan–kampus pada lima kriteria. Pembanding: XGBoost, Decision Tree, Naive Bayes, KNN, SVM. Evaluasi: validasi silang bersarang, ablasi, Hit Rate@k, NDCG@5, SUS.

## Berkas Terkait
- Research gap: [`../03_Research_Gap/`](../03_Research_Gap/)
- Rencana metrik evaluasi: [`../05_Rencana_Evaluation_Metric/`](../05_Rencana_Evaluation_Metric/)
- Hasil pelaksanaan (UAS): [`../../UAS/`](../../UAS/)
