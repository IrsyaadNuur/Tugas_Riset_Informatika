# Analisis Kesenjangan Penelitian (Research Gap) dan Kebaruan Riset

*Analisis research gap dan matriks state-of-the-art: rekomendasi jurusan santri*

**Peneliti:** Irsyaad Nuur Wicaksana (NPM 23081010241)  
**Dosen Pengampu / Pembimbing:** Dr. Basuki Rahmat, S.Si., MT.  
**Program Studi:** Informatika — Fakultas Ilmu Komputer, UPN "Veteran" Jawa Timur

Penelitian rekomendasi jurusan yang ada sudah membuktikan bahwa nilai akademik dapat memprediksi jurusan, tetapi belum menjawab kebutuhan santri yang memilih jurusan sekaligus kampus. Dokumen ini merangkum empat kesenjangan penelitian beserta bukti dari literatur dan cara penelitian ini menjawabnya. Nomor referensi mengikuti daftar pustaka proposal.

---

## 1. Empat Kesenjangan Penelitian Utama (Research Gaps)

1.  **Santri dan nilai mata pelajaran pesantren belum menjadi subjek.** Penelitian terdahulu memakai mahasiswa sarjana \[2\], \[3\], pendaftar SNBP UNESA \[4\], siswa MAN Sumenep \[5\], dan siswa SMK \[6\]. Tidak satu pun memasukkan nilai mata pelajaran pesantren (fikih, bahasa Arab, tafsir–hadis) sebagai fitur. Padahal keputusan studi lanjut santri dipengaruhi restu kyai dan ustazah serta kebijakan perizinan kampus yang boleh dituju \[1\].

2.  **Preferensi kampus belum masuk ke proses rekomendasi.** Studi jurusan berhenti pada jurusan atau rumpun program studi \[2\]–\[6\]. Hanun dkk. \[4\] hanya memakai satu kampus (UNESA). Fard & Tabrizi \[24\] merekomendasikan pasangan universitas–program, tetapi untuk pendaftar pascasarjana, bukan calon mahasiswa sarjana dari pesantren.

3.  **Perbandingan algoritma dan evaluasi peringkat belum sistematis pada rekomendasi jurusan.** Sistem untuk siswa menengah memakai satu algoritma, yaitu Naive Bayes dan item-based \[5\] atau Decision Tree \[6\], dan diuji lewat uji pengguna atau SUS tanpa metrik peringkat seperti Hit Rate dan NDCG. Metrik peringkat baru dipakai pada rekomendasi jalur magang \[25\].

4.  **Nilai tambah tahap hibrida dan bobot preferensi belum diuji untuk memilih jurusan.** Mayatopani dkk. \[25\] menemukan hibrida tidak lebih baik daripada Random Forest saja, sedangkan Fard & Tabrizi \[24\] menemukan hibrida lebih baik. Hasil yang bertentangan ini menunjukkan bahwa manfaat tahap tambahan harus diuji, dan belum ada studi yang membobotkan kriteria kampus (akreditasi, keketatan, biaya) berdasarkan preferensi pengguna dengan AHP.

**Tabel 1.1** Kesenjangan dan Cara Penelitian Ini Menjawabnya

| No  | Kesenjangan                                                 | Cara menjawab                                                                                                                                     | Bagian proposal         |
|-----|-------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------|
| 1   | Santri dan nilai pesantren belum diteliti                   | Dataset santri dengan 5 mata pelajaran pesantren dan fitur turunan (selisih pesantren–umum, tren)                                                 | Bab III, subbab 3.2     |
| 2   | Preferensi kampus belum masuk rekomendasi                   | Tahap 2 memeringkat pasangan jurusan–kampus dengan SAW pada 5 kriteria, termasuk kecocokan kampus pilihan                                         | Bab III, subbab 3.4     |
| 3   | Perbandingan algoritma dan metrik peringkat belum ada       | Random Forest dibandingkan dengan XGBoost, Decision Tree, Naive Bayes, KNN, SVM; evaluasi dengan macro F1, Hit Rate@k, NDCG@5, dan SUS            | Bab III, subbab 3.5     |
| 4   | Nilai tambah tahap hibrida dan bobot preferensi belum diuji | Skenario ablasi (dengan dan tanpa SAW), bobot kriteria dari AHP dengan uji konsistensi CR ≤ 0,1, dan analisis sensitivitas terhadap bobot seragam | Bab III, subbab 3.4–3.6 |

## 2. Matriks Perbandingan State-of-the-Art (2019–2026)

Tujuh penelitian berikut adalah yang paling dekat dengan rekomendasi jurusan berbasis nilai. Seluruh isinya diambil dari halaman sumber yang dibuka (lihat bagian 3). Baris terakhir menunjukkan posisi penelitian ini.

**Tabel 2.1** Matriks Perbandingan State-of-the-Art

| Ref.   | Penulis & Tahun                                          | Objek dan Data                                                                                          | Metode                                                                | Fitur Input                                                                                                      | Metrik Evaluasi                                                          | Keterbatasan / Celah Penelitian                                                                                                                  |
|--------|----------------------------------------------------------|---------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| \[2\]  | Alsayed dkk. (2021), Applied Sciences                    | Pemilihan jurusan sarjana                                                                               | Decision Tree, Extra Trees, Random Forest, Gradient Boosting, SVM     | Nilai sekolah menengah, nilai tes masuk, nilai kuliah, pengalaman kerja, gaji                                    | Kinerja klasifikasi; korelasi Spearman antar variabel                    | Tidak memeringkat kampus dan bukan subjek santri                                                                                                 |
| \[3\]  | Beaulac & Rosenthal (2019), Research in Higher Education | Rekam mata kuliah mahasiswa sebuah universitas di Kanada selama 10 tahun                                | Random Forest                                                         | Mata kuliah yang diambil beserta nilainya                                                                        | Akurasi prediksi; kepentingan variabel                                   | Memakai nilai kuliah, bukan rapor sebelum masuk; tanpa preferensi kampus                                                                         |
| \[4\]  | Hanun dkk. (2026), Rapids UNESA                          | 4.797 pendaftar SNBP UNESA 2024                                                                         | Random Forest, XGBoost, CatBoost + SMOTE                              | Nilai rapor semester 1–5 pada 13 mata pelajaran, pilihan program studi 1 dan 2, rata-rata dan selisih nilai      | Akurasi, macro precision, recall, F1, confusion matrix                   | Satu kampus; tanpa pemeringkatan kampus dan tanpa mata pelajaran pesantren                                                                       |
| \[5\]  | Aisyiah dkk. (2023), JEDUMATIC                           | Siswa MAN Sumenep                                                                                       | Hibrida Naive Bayes + item-based similarity                           | Nilai rapor                                                                                                      | Uji fungsional, uji tampilan, uji pengguna, MAE                          | Uji Naive Bayes tidak dapat dijalankan karena data awal tidak valid; algoritma tunggal; tanpa atribut kampus                                     |
| \[6\]  | Anwari & Sukirman (2024), JUTIF                          | Pendaftar SMK Muhammadiyah 2 Klaten Utara, 5 jurusan                                                    | Decision Tree (C4.5)                                                  | Nilai Matematika, IPA, Bahasa Indonesia, Bahasa Inggris (kategori A–D)                                           | SUS, uji validitas Pearson                                               | Data kecil dan hanya 4 mata pelajaran; tanpa metrik peringkat                                                                                    |
| \[24\] | Fard & Tabrizi (2026), arXiv                             | Sekitar 13.000 catatan pendaftar pascasarjana (GradCafe 2021–2025) diperkaya data peringkat universitas | XGBoost + kNN residual, rekomendasi universitas–program, SHAP         | Profil pendaftar dan atribut universitas                                                                         | Akurasi uji (sekitar 87%); kenaikan rata-rata probabilitas diterima      | Data pascasarjana yang 84,53% berasal dari AS; bukan santri; tanpa bobot preferensi pengguna                                                     |
| \[25\] | Mayatopani dkk. (2026), IJACSA                           | 197 profil mahasiswa satu institusi di Indonesia; jalur magang                                          | Hibrida content-based, sinyal rekan sebaya, dan Random Forest         | Rekam akademik, gaya belajar, kuesioner minat, keterlibatan LMS                                                  | Precision@1, MRR, nDCG@3, uji t berpasangan                              | Bukan jurusan kuliah; hibrida tidak melampaui Random Forest saja; label pakar dengan kesepakatan sedang (κ = 0,36)                               |
| Usulan | Penelitian ini (2026)                                    | Santri lulusan pesantren mitra                                                                          | Hibrida Random Forest + AHP–SAW, dibandingkan dengan 5 algoritma lain | Nilai rapor 5 semester pada 10 mata pelajaran (umum dan pesantren), fitur turunan, preferensi dan atribut kampus | Akurasi, macro F1, top-3 accuracy, Hit Rate@k, NDCG@5, SUS, SHAP, ablasi | Menjawab keempat gap: subjek santri, preferensi kampus, perbandingan algoritma dengan metrik peringkat, dan pengujian nilai tambah tahap hibrida |

## 3. Sumber dan Catatan Keterbatasan

Halaman sumber yang dibuka untuk menyusun matriks:

- \[1\] [Muslimah & Afifin (2026), Jurnal MADINASIKA](https://www.ejournal.unma.ac.id/index.php/madinasika/article/download/17496/8103/75727)

- \[2\] [Alsayed dkk. (2021), Applied Sciences](https://doaj.org/article/d8d2c63b4741407fb9431dc661d3a99e)

- \[3\] [Beaulac & Rosenthal (2019), arXiv 1802.03418](https://arxiv.org/abs/1802.03418)

- \[4\] [Hanun dkk. (2026), Rapids UNESA](https://ejournal.unesa.ac.id/index.php/rapids/article/download/80396/56364/215881)

- \[5\] [Aisyiah dkk. (2023), JEDUMATIC](https://journal.trunojoyo.ac.id/jedumatic/article/view/24776/0)

- \[6\] [Anwari & Sukirman (2024), JUTIF](https://jutif.if.unsoed.ac.id/index.php/jurnal/article/download/1327/480)

- \[24\] [Fard & Tabrizi (2026), arXiv 2603.29881](https://arxiv.org/abs/2603.29881)

- \[25\] [Mayatopani dkk. (2026), IJACSA 17(11)](https://thesai.org/Downloads/Volume17No11/Paper_68-Design_and_Development_of_X_HyRec_Edu.pdf)

Catatan yang perlu diperiksa sebelum dipakai di proposal:


- Aisyiah dkk. \[5\]: tahun terbitnya 2023 pada kutipan, tetapi metadata halaman menulis 2024. Cocokkan dengan versi terbit.

- Beaulac & Rosenthal \[3\]: halaman arXiv tidak menyebut nama jurnal; “Research in Higher Education” berasal dari DOI dan perlu diperiksa ulang.

- Fard & Tabrizi \[24\]: preprint arXiv tanpa nama jurnal dan tahun pada halamannya; tahun 2026 disimpulkan dari nomor arXiv.

- Hanun dkk. \[4\] dan Mayatopani dkk. \[25\] punya selisih angka antara tabel dan kesimpulan; yang dipakai adalah angka tabel.

- Alsayed dkk. \[2\], Beaulac & Rosenthal \[3\], dan Fard & Tabrizi \[24\]: rincian metrik tidak seluruhnya tercantum pada halaman yang dibaca, sehingga kolom metriknya ditulis garis besar.
