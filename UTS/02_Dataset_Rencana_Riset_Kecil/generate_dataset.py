"""Pembangkit dataset SINTETIS untuk penelitian sistem rekomendasi jurusan santri.
Seluruh data adalah simulasi (bukan data santri nyata). Benih acak tetap agar reproduksibel.
"""
import numpy as np
import pandas as pd
import os, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261220)

N = 600
SEM = [1, 2, 3, 4, 5]
UMUM = ["Matematika", "Bahasa_Indonesia", "Bahasa_Inggris", "IPA", "IPS"]
PESANTREN = ["Fikih", "Bahasa_Arab", "Tafsir_Hadis", "Akidah_Akhlak", "SKI"]
MAPEL = UMUM + PESANTREN

# ---------------- Atribut kampus & program studi (fiktif) ----------------
RUMPUN_PRODI = {
    "Teknik_Informatika": ["Informatika", "Sistem_Informasi", "Teknik_Industri"],
    "Sains_Matematika": ["Matematika", "Biologi", "Kimia"],
    "Ekonomi_Bisnis": ["Manajemen", "Akuntansi", "Ekonomi_Syariah"],
    "Pendidikan": ["PAI", "PGMI", "Pendidikan_Bahasa_Inggris"],
    "Kesehatan": ["Keperawatan", "Farmasi", "Kesehatan_Masyarakat"],
    "Hukum_Sosial": ["Ilmu_Hukum", "Hukum_Keluarga_Islam", "Ilmu_Komunikasi"],
    "Keislaman": ["Ilmu_Al_Quran_Tafsir", "Ushuluddin", "Perbandingan_Mazhab"],
    "Bahasa_Sastra": ["Bahasa_dan_Sastra_Arab", "Sastra_Inggris", "Sastra_Indonesia"],
}
PRODI_RUMPUN = {p: r for r, ps in RUMPUN_PRODI.items() for p in ps}
PRODI = list(PRODI_RUMPUN)
RUMPUN = list(RUMPUN_PRODI)

KAMPUS = [  # kode fiktif, jenis
    ("Kampus_A", "PTN"), ("Kampus_B", "PTN"), ("Kampus_C", "PTN"),
    ("Kampus_D", "PTKIN"), ("Kampus_E", "PTKIN"), ("Kampus_F", "PTKIN"),
    ("Kampus_G", "PTS"), ("Kampus_H", "PTS"), ("Kampus_I", "PTS"), ("Kampus_J", "PTS"),
]
AKRED_SKOR = {"Unggul": 3, "Baik_Sekali": 2, "Baik": 1}
akred_p = {"PTN": [0.45, 0.45, 0.10], "PTKIN": [0.25, 0.55, 0.20], "PTS": [0.10, 0.45, 0.45]}

rows = []
for k, jenis in KAMPUS:
    n_off = rng.integers(9, 15)
    offered = rng.choice(PRODI, size=n_off, replace=False)
    for p in offered:
        akred = rng.choice(list(AKRED_SKOR), p=akred_p[jenis])
        cap = int(rng.integers(30, 121))
        ratio = {"PTN": rng.uniform(5, 20), "PTKIN": rng.uniform(2, 8), "PTS": rng.uniform(0.5, 2.0)}[jenis]
        ukt = {"PTN": rng.uniform(2.5, 9), "PTKIN": rng.uniform(2.5, 7), "PTS": rng.uniform(5, 15)}[jenis]
        rows.append(dict(kampus=k, jenis_kampus=jenis, program_studi=p, rumpun=PRODI_RUMPUN[p],
                         akreditasi=akred, skor_akreditasi=AKRED_SKOR[akred], daya_tampung=cap,
                         peminat=int(round(cap * ratio)), keketatan=round(ratio, 2),
                         biaya_juta_per_semester=round(ukt, 2), tahun_data=2026, sumber_data="SINTETIS"))
kampus_df = pd.DataFrame(rows)
kampus_df["keketatan"] = (kampus_df["peminat"] / kampus_df["daya_tampung"]).round(2)
kampus_df.insert(0, "id_alternatif", [f"ALT{str(i+1).zfill(3)}" for i in range(len(kampus_df))])
kampus_df.to_csv(f"{OUT}/kampus_program_studi_attributes.csv", index=False)

# ---------------- Santri ----------------
abil_names = ["math", "sci", "ips", "bahasa", "arab", "diniyah"]
C = np.full((6, 6), 0.35) + np.eye(6) * 0.65
Z = rng.multivariate_normal(np.zeros(6), C, size=N)
g = Z.mean(axis=1)

AFF = {  # afinitas rumpun terhadap kemampuan
    "Teknik_Informatika": dict(math=1.0, sci=0.5, bahasa=0.3),
    "Sains_Matematika": dict(sci=1.0, math=0.7),
    "Ekonomi_Bisnis": dict(math=0.5, ips=0.6, bahasa=0.3),
    "Pendidikan": dict(bahasa=0.5, diniyah=0.3, ips=0.3),
    "Kesehatan": dict(sci=1.0, bahasa=0.3),
    "Hukum_Sosial": dict(ips=1.0, bahasa=0.5, diniyah=0.3),
    "Keislaman": dict(diniyah=1.0, arab=0.7),
    "Bahasa_Sastra": dict(arab=0.6, bahasa=0.6),
}
prior = {"Teknik_Informatika": 0.8, "Sains_Matematika": 0.1, "Ekonomi_Bisnis": 0.6, "Pendidikan": 0.5,
         "Kesehatan": 0.2, "Hukum_Sosial": 0.3, "Keislaman": 0.8, "Bahasa_Sastra": -0.2}
idx = {a: i for i, a in enumerate(abil_names)}
score = np.zeros((N, len(RUMPUN)))
for j, r in enumerate(RUMPUN):
    for a, w in AFF[r].items():
        score[:, j] += w * Z[:, idx[a]]
    score[:, j] += prior[r]
gumbel = -np.log(-np.log(rng.uniform(size=score.shape)))
rumpun_idx = np.argmax(2.5 * score + gumbel, axis=1)
rumpun = np.array(RUMPUN)[rumpun_idx]

# nilai per mapel
base = {"Matematika": ("math", 8), "Bahasa_Indonesia": ("bahasa", 6), "Bahasa_Inggris": ("bahasa", 7),
        "IPA": ("sci", 8), "IPS": ("ips", 7), "Fikih": ("diniyah", 6), "Bahasa_Arab": ("arab", 7),
        "Tafsir_Hadis": ("diniyah", 6), "Akidah_Akhlak": ("diniyah", 5), "SKI": ("diniyah", 5)}
peminatan = np.where(np.isin(rumpun, ["Teknik_Informatika", "Sains_Matematika", "Kesehatan"]), "IPA",
                     np.where(np.isin(rumpun, ["Keislaman", "Bahasa_Sastra"]), "Keagamaan", "IPS"))
flip = rng.uniform(size=N) < 0.12
alt = {"IPA": "IPS", "IPS": "IPA", "Keagamaan": "IPS"}
peminatan = np.where(flip, [alt[x] for x in peminatan], peminatan)

grades = {}
for m in MAPEL:
    a, sd = base[m]
    mu = 74 + sd * Z[:, idx[a]] + 3.0 * g
    if m in ("IPA", "Matematika"):
        mu = mu + np.where(peminatan == "IPA", 2.0, -1.0)
    if m == "IPS":
        mu = mu + np.where(peminatan == "IPS", 2.0, -1.0)
    drift = rng.normal(0.4, 0.3, size=N)  # tren per santri
    for s in SEM:
        v = mu + drift * (s - 3) + rng.normal(0, 2.5, size=N)
        grades[f"{m}_S{s}"] = np.clip(np.round(v), 50, 100)
G = pd.DataFrame(grades)

# jurusan & kampus
prodi_choice, kampus_choice, pil1, pil2 = [], [], [], []
kampus_list = [k for k, _ in KAMPUS]
jenis_of = dict(KAMPUS)
for i in range(N):
    r = rumpun[i]
    ps = RUMPUN_PRODI[r]
    p = rng.choice(ps, p=np.array([0.5, 0.3, 0.2]))
    prodi_choice.append(p)
    pref_w = np.array([{"PTN": 1.0, "PTKIN": 1.0, "PTS": 0.6}[jenis_of[k]] for k in kampus_list])
    if r in ("Keislaman", "Bahasa_Sastra", "Pendidikan"):
        pref_w = pref_w * np.array([0.7 if jenis_of[k] == "PTN" else 1.6 if jenis_of[k] == "PTKIN" else 1.0 for k in kampus_list])
    pref_w = pref_w / pref_w.sum()
    c1, c2 = rng.choice(kampus_list, size=2, replace=False, p=pref_w)
    pil1.append(c1); pil2.append(c2)
    offers = kampus_df[kampus_df.program_studi == p]["kampus"].tolist()
    u = rng.uniform()
    if c1 in offers and u < 0.55:
        kc = c1
    elif c2 in offers and u < 0.75:
        kc = c2
    else:
        kc = rng.choice(offers)
    kampus_choice.append(kc)

raw = pd.DataFrame({
    "id_santri": [f"S{str(i+1).zfill(4)}" for i in range(N)],
    "jenis_kelamin": rng.choice(["L", "P"], size=N, p=[0.52, 0.48]),
    "peminatan": peminatan,
    "tahun_lulus": rng.choice([2020, 2021, 2022, 2023, 2024, 2025], size=N),
})
raw = pd.concat([raw, G], axis=1)
raw["pilihan_kampus_1"] = pil1
raw["pilihan_kampus_2"] = pil2
raw["program_studi_ditempuh"] = prodi_choice
raw["kampus_ditempuh"] = kampus_choice
raw["sumber_data"] = "SINTETIS"

# nilai hilang acak ~2% (hanya kolom nilai)
mask = rng.uniform(size=G.shape) < 0.02
raw_vals = raw[G.columns].mask(mask)
raw[G.columns] = raw_vals
# beberapa santri dengan terlalu banyak nilai kosong (untuk uji kriteria inklusi >20%)
bad = rng.choice(N, size=8, replace=False)
for b in bad:
    cols = rng.choice(G.columns, size=int(0.3 * len(G.columns)), replace=False)
    raw.loc[b, cols] = np.nan
raw.to_csv(f"{OUT}/santri_raw_dataset.csv", index=False)

# ---------------- Fitur ----------------
df = raw.copy()
df["jumlah_nilai_kosong"] = df[G.columns].isna().sum(axis=1)
df["persen_nilai_kosong"] = (df["jumlah_nilai_kosong"] / len(G.columns) * 100).round(2)
df = df[df["persen_nilai_kosong"] <= 20].reset_index(drop=True)

for m in MAPEL:
    cols = [f"{m}_S{s}" for s in SEM]
    # imputasi: rata-rata nilai mapel yang sama pada semester lain milik santri itu
    rowmean = df[cols].mean(axis=1)
    for c in cols:
        df[c] = df[c].fillna(rowmean)
    df[f"{m}_mean"] = df[cols].mean(axis=1)

def slope(vals):
    x = np.array(SEM) - 3
    return (x * (vals - vals.mean(axis=1, keepdims=True))).sum(axis=1) / (x ** 2).sum()

df["rata_umum"] = df[[f"{m}_mean" for m in UMUM]].mean(axis=1)
df["rata_pesantren"] = df[[f"{m}_mean" for m in PESANTREN]].mean(axis=1)
df["selisih_pesantren_umum"] = df["rata_pesantren"] - df["rata_umum"]
sem_umum = np.column_stack([df[[f"{m}_S{s}" for m in UMUM]].mean(axis=1) for s in SEM])
sem_pes = np.column_stack([df[[f"{m}_S{s}" for m in PESANTREN]].mean(axis=1) for s in SEM])
df["tren_umum"] = slope(sem_umum)
df["tren_pesantren"] = slope(sem_pes)
df["rata_eksakta"] = df[["Matematika_mean", "IPA_mean"]].mean(axis=1)
df["rata_bahasa"] = df[["Bahasa_Indonesia_mean", "Bahasa_Inggris_mean", "Bahasa_Arab_mean"]].mean(axis=1)
df["rata_diniyah"] = df[["Fikih_mean", "Tafsir_Hadis_mean", "Akidah_Akhlak_mean", "SKI_mean"]].mean(axis=1)
df["rumpun_ditempuh"] = df["program_studi_ditempuh"].map(PRODI_RUMPUN)
df["kampus_sesuai_pilihan_1"] = (df["kampus_ditempuh"] == df["pilihan_kampus_1"]).astype(int)
df["kampus_sesuai_pilihan_2"] = (df["kampus_ditempuh"] == df["pilihan_kampus_2"]).astype(int)

# pembagian data: 80% pengembangan (5 lipatan berstrata) dan 20% uji, berstrata menurut rumpun
split = np.empty(len(df), dtype=object)
fold = np.zeros(len(df), dtype=int)
r2 = np.random.default_rng(7)
for r in RUMPUN:
    ids = np.where(df["rumpun_ditempuh"].values == r)[0]
    r2.shuffle(ids)
    n_test = max(1, int(round(0.2 * len(ids))))
    test_ids, dev_ids = ids[:n_test], ids[n_test:]
    split[test_ids] = "uji"
    split[dev_ids] = "pengembangan"
    fold[dev_ids] = (np.arange(len(dev_ids)) % 5) + 1
df["pembagian"] = split
df["lipatan"] = fold

keep = (["id_santri", "jenis_kelamin", "peminatan", "tahun_lulus"]
        + [f"{m}_mean" for m in MAPEL]
        + ["rata_umum", "rata_pesantren", "selisih_pesantren_umum", "tren_umum", "tren_pesantren",
           "rata_eksakta", "rata_bahasa", "rata_diniyah",
           "pilihan_kampus_1", "pilihan_kampus_2", "program_studi_ditempuh", "rumpun_ditempuh",
           "kampus_ditempuh", "kampus_sesuai_pilihan_1", "kampus_sesuai_pilihan_2",
           "pembagian", "lipatan", "sumber_data"])
out = df[keep].copy()
num = out.select_dtypes("number").columns.difference(["tahun_lulus", "kampus_sesuai_pilihan_1", "kampus_sesuai_pilihan_2", "lipatan"])
out[num] = out[num].round(4)
out.to_csv(f"{OUT}/santri_engineered_features.csv", index=False)

# ---------------- AHP ----------------
A = np.ones((5, 5))
pw = {(0, 1): 2, (0, 2): 3, (0, 3): 4, (0, 4): 4, (1, 2): 2, (1, 3): 3, (1, 4): 3, (2, 3): 2, (2, 4): 2, (3, 4): 1}
for (i, j), v in pw.items():
    A[i, j] = v; A[j, i] = 1 / v
ev, evec = np.linalg.eig(A)
k = np.argmax(ev.real); w = np.abs(evec[:, k].real); w /= w.sum()
lam = ev.real[k]; CI = (lam - 5) / 4; CR = CI / 1.12
names = ["C1_Probabilitas_Kecocokan", "C2_Kesesuaian_Kampus_Pilihan", "C3_Akreditasi", "C4_Keketatan", "C5_Biaya"]
jenis = ["benefit", "benefit", "benefit", "cost", "cost"]
ahp = pd.DataFrame(A, columns=names, index=names).round(4)
ahp.index.name = "kriteria"
ahp.to_csv(f"{OUT}/ahp_matriks_perbandingan_contoh.csv")
pd.DataFrame({"kriteria": names, "jenis": jenis, "bobot": w.round(4),
              "lambda_max": round(lam, 4), "CI": round(CI, 4), "CR": round(CR, 4),
              "sumber_data": "SINTETIS_CONTOH"}).to_csv(f"{OUT}/ahp_bobot_kriteria_contoh.csv", index=False)

print("raw", raw.shape, "engineered", out.shape, "kampus", kampus_df.shape)
print(out["rumpun_ditempuh"].value_counts())
print(out["pembagian"].value_counts())
print("CR", CR, "w", w.round(3))
