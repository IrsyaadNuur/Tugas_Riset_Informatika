# Dataset Sintetis Rencana Riset: Sistem Rekomendasi Jurusan Kuliah bagi Santri

> **PERHATIAN: seluruh data pada folder ini adalah SINTETIS (simulasi), bukan data santri nyata.**
> Nama kampus, akreditasi, daya tampung, keketatan, dan biaya juga fiktif. Dataset ini hanya untuk
> membangun dan menguji alur pengolahan data, model, dan prototipe. Jangan melaporkan hasil model di
> atas data ini sebagai temuan penelitian. Ganti dengan data asli sebelum menyusun bab hasil.

## 1. Daftar File
1. [`santri_raw_dataset.csv`](./santri_raw_dataset.csv) — Data mentah (**600 baris × 59 kolom**): nilai rapor semester 1–5 untuk 10 mata pelajaran (5 umum, 5 pesantren), pilihan kampus, program studi dan kampus yang ditempuh. Sekitar 2,34% nilai sengaja dikosongkan.
2. [`santri_engineered_features.csv`](./santri_engineered_features.csv) — Data bersih hasil imputasi dan rekayasa fitur (**592 baris × 32 kolom**), lengkap dengan kolom `pembagian` dan `lipatan`.
3. [`kampus_program_studi_attributes.csv`](./kampus_program_studi_attributes.csv) — Atribut **115 alternatif jurusan–kampus** (10 kampus fiktif, 24 program studi) untuk tahap SAW.
4. [`ahp_matriks_perbandingan_contoh.csv`](./ahp_matriks_perbandingan_contoh.csv) — Matriks perbandingan berpasangan AHP contoh (5 × 5).
5. [`ahp_bobot_kriteria_contoh.csv`](./ahp_bobot_kriteria_contoh.csv) — Bobot kriteria, λmax, CI, CR (CR = 0,008).
6. [`generate_dataset.py`](./generate_dataset.py) — Skrip pembangkit (benih acak 20261220). Jalankan: `python generate_dataset.py <folder_keluaran>`.
7. Ringkasan statistik dan skema pembagian data ada pada bagian 2 dan 3 README ini; kolom lengkap dapat dilihat pada header masing-masing CSV.

## 2. Ringkasan
- **Santri:** 600 (lulusan 2020–2025); 592 setelah 8 santri dengan nilai kosong > 20% dikeluarkan.
- **Peminatan:** IPA 229, IPS 200, Keagamaan 163. **Jenis kelamin:** L 316, P 276.
- **Target (rumpun):** Keislaman 172, Teknik_Informatika 149, Kesehatan 61, Ekonomi_Bisnis 59, Hukum_Sosial 57, Pendidikan 51, Sains_Matematika 29, Bahasa_Sastra 14.
- **Rata-rata nilai:** umum 74,22; pesantren 73,84.

## 3. Skema Pembagian Data (berstrata menurut rumpun)
- **Data pengembangan (80%):** 474 santri, validasi silang 5 lipatan (kolom `lipatan` 1–5: 99, 96, 95, 93, 91 santri).
- **Data uji (20%):** 118 santri (`lipatan` = 0), dipakai sekali pada evaluasi akhir.
- Imputasi, standardisasi (KNN/SVM), dan SMOTE dilakukan di dalam setiap lipatan, bukan pada file.

## 4. Uji Kewajaran (bukan hasil penelitian)
Random Forest (300 pohon), 18 fitur nilai, validasi silang 5 lipatan pada data pengembangan: akurasi 0,599, macro F1 0,392; baseline kelas mayoritas 0,291.
