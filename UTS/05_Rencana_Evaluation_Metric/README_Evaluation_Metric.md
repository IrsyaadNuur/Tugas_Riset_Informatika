# Rencana Evaluation Metric: Sistem Rekomendasi Jurusan Kuliah bagi Santri (Random Forest–AHP–SAW)

**Nama Mahasiswa:** Irsyaad Nuur Wicaksana (NPM 23081010241)  
**Dosen Pengampu:** Dr. Basuki Rahmat, S.Si., MT.  

---

## 1. Spesifikasi Metrik Evaluasi Kuantitatif

Model bekerja dalam dua tahap, sehingga metrik dibagi menjadi enam kelompok. Seluruh metrik dihitung pada **data uji akhir (20%)** yang tidak disentuh selama penyetelan. Pada tahap validasi, hasil dilaporkan sebagai rata-rata ± simpangan baku antar lipatan.

### A. Klasifikasi Jurusan (Tahap 1: Random Forest)

$K$ = jumlah kelas (jurusan/rumpun), $N$ = jumlah data uji, $TP_k, FP_k, FN_k$ = positif benar, positif salah, dan negatif salah pada kelas $k$.

#### a. Akurasi (*Accuracy*)
$$\text{Accuracy} = \frac{\sum_{k=1}^{K} TP_k}{N}$$

#### b. Presisi dan Recall per kelas
$$P_k = \frac{TP_k}{TP_k + FP_k}, \qquad R_k = \frac{TP_k}{TP_k + FN_k}$$

#### c. F1-score per kelas dan Macro F1-score (metrik utama)
$$F1_k = \frac{2 P_k R_k}{P_k + R_k}, \qquad \text{macro-}F1 = \frac{1}{K}\sum_{k=1}^{K} F1_k$$

#### d. Top-$k$ accuracy (dipakai $k = 3$)
$$\text{Top-}k = \frac{1}{N}\sum_{i=1}^{N} \mathbb{1}\left[ c_i \in \text{Top-}k(x_i) \right]$$

### B. Kualitas Daftar Peringkat (Tahap 2: AHP–SAW)

$U$ = himpunan santri uji, $i_u$ = jurusan (atau pasangan jurusan–kampus) yang sebenarnya ditempuh santri $u$.

#### e. Hit Rate@$k$ (dipakai $k = 3$ dan $k = 5$)
$$\text{HitRate@}k = \frac{1}{|U|}\sum_{u \in U} \mathbb{1}\left[ i_u \in \text{Top-}k(u) \right]$$

#### f. NDCG@$k$ (dipakai $k = 5$)
$$\text{DCG@}k = \sum_{j=1}^{k} \frac{rel_j}{\log_2 (j+1)}, \qquad \text{NDCG@}k = \frac{\text{DCG@}k}{\text{IDCG@}k}$$

Karena hanya ada satu jawaban benar per santri, $\text{IDCG@}k = 1$ dan nilai NDCG@$k$ santri $u$ sama dengan $1/\log_2(r_u + 1)$ bila jawaban benar berada di peringkat $r_u \le k$, atau 0 bila di luar.

> Dilaporkan pada dua tingkat (jurusan, dan pasangan jurusan–kampus), serta terpisah untuk kasus ketika kampus pilihan sama dengan kampus yang akhirnya ditempuh.

### C. Konsistensi Pembobotan AHP

#### g. Consistency Index dan Consistency Ratio
$$CI = \frac{\lambda_{max} - n}{n - 1}, \qquad CR = \frac{CI}{RI}$$

Untuk $n = 5$ kriteria, $RI = 1{,}12$. Matriks konsisten bila $CR \le 0{,}1$.

### D. Kebergunaan Sistem

#### h. System Usability Scale (SUS), minimal 20 santri
$$\text{SUS} = 2{,}5 \times \left[ \sum_{j \in \text{ganjil}} (s_j - 1) + \sum_{j \in \text{genap}} (5 - s_j) \right]$$

### E. Interpretabilitas Fitur

#### i. Kepentingan global SHAP
$$I_j = \frac{1}{N}\sum_{i=1}^{N} \left| \phi_j^{(i)} \right|$$

### F. Uji Statistik dan Ablasi

#### j. Statistik Friedman ($N$ lipatan, $m$ model, $\bar{R}_j$ peringkat rata-rata model $j$)
$$\chi_F^2 = \frac{12N}{m(m+1)}\left[ \sum_{j=1}^{m} \bar{R}_j^{\,2} - \frac{m(m+1)^2}{4} \right]$$

#### k. Selisih ablasi
$$\Delta M = M_{\text{lengkap}} - M_{\text{tanpa komponen}}$$

---

## 2. Kriteria Interpretasi dan Keberhasilan

Klasifikasi jurusan tidak memiliki ambang akurasi baku seperti MAPE, karena tingkat kesulitannya bergantung pada jumlah kelas dan sebaran data. Keberhasilan dinilai dengan pembanding berikut:

| Aspek | Kriteria | Makna bila terpenuhi |
| :--- | :--- | :--- |
| Random Forest sebagai model utama | Macro F1 lebih tinggi daripada baseline kelas mayoritas dan tidak kalah signifikan (uji Friedman) dari model pembanding terbaik | Random Forest layak dipakai pada data santri |
| Manfaat tahap SAW | Hit Rate@5 dan NDCG@5 daftar hibrida lebih baik daripada daftar probabilitas Random Forest saja | Preferensi kampus menambah kualitas rekomendasi |
| Konsistensi pakar | $CR \le 0{,}1$ pada setiap matriks AHP | Bobot kriteria dapat dipertanggungjawabkan |
| Kebergunaan | Skor SUS rata-rata $> 68$ | Sistem dinilai di atas rata-rata oleh santri |

> Bila tahap SAW tidak memperbaiki Hit Rate@5 dan NDCG@5, hal itu dilaporkan apa adanya sebagai temuan penelitian.

## 3. Hasil Pengujian
*Diisi setelah eksperimen selesai.*

## 4. Daftar File
- `Rencana_Evaluation_Metric_Sistem_Rekomendasi_Jurusan_Santri.docx` — dokumen lengkap beserta penjelasan tiap persamaan.
- `README_Evaluation_Metric.md` — ringkasan ini.
