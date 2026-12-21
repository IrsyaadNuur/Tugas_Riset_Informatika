# 02 — Dataset dan Eksperimen Riset Kecil

| Berkas | Isi |
|---|---|
| `Dataset_Riset_Kecil_Santri.xlsx` | Dataset simulasi: 597 santri, split 477/120, atribut kampus, matriks AHP pakar |
| `bangkitkan_data_simulasi.py` | Pembangkit data simulasi |
| `eksperimen_rekomendasi_santri.py` | Seluruh eksperimen (komparasi, ablasi, peringkat, AHP, fitur) |
| `Eksperimen_Santri.ipynb` | Notebook untuk menjalankan skrip dan menampilkan hasil |
| `Hasil_Eksperimen_Santri.xlsx`, `hasil_csv/` | Tabel hasil (12 sheet, juga dalam CSV) |
| `SUS_simulasi.csv` | Jawaban SUS 20 responden simulasi (rata-rata 73,9; SD 11,3) |
| `figures/` | `gambar1–5` (diagram dan kepentingan fitur pada paper), `fig6–8` (grafik hasil) |
| `Laporan_Eksperimen_Santri.docx` | Laporan ringkas hasil eksperimen |

Menjalankan ulang: `python bangkitkan_data_simulasi.py` lalu `python eksperimen_rekomendasi_santri.py` (hasil ke folder `hasil/`).
