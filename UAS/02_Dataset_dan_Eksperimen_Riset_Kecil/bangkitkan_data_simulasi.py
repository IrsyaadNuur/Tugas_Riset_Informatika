# -*- coding: utf-8 -*-
"""
Pembangkit data SIMULASI santri (versi 2: lebih natural / tidak kaku).
Mengganti sheet 1, 2, 3, dan 8 pada Dataset_Riset_Kecil_Santri.xlsx. Sheet 4-7 dan 9 tidak diubah.

Arah sebab-akibat dibalik dari versi lama: nilai rapor TIDAK lagi dibangkitkan dari rumpun.
Setiap santri punya sifat laten (kemampuan umum, kuantitatif, verbal, keagamaan, sains), nilai rapor
dibangkitkan dari sifat itu (+ pengaruh pesantren, tren, noise), lalu rumpun dipilih lewat model logit
yang memuat noise besar (minat, dorongan keluarga/kyai, peluang) sehingga profil nilai antarrumpun
saling tumpang-tindih. PERINGATAN: ini tetap data simulasi, bukan temuan tentang santri.
"""
import sys, numpy as np, pandas as pd, openpyxl

SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 2026
SRC = sys.argv[1] if len(sys.argv) > 1 else "Dataset_Riset_Kecil_Santri_lama.xlsx"
DST = sys.argv[2] if len(sys.argv) > 2 else "Dataset_Riset_Kecil_Santri.xlsx"
rng = np.random.RandomState(SEED)

alt = pd.read_excel(SRC, "4_Atribut_Kampus_Prodi")
ref = pd.read_excel(SRC, "5_Referensi_Prodi_Rumpun")
RUMPUN = ref.drop_duplicates("rumpun_kode").set_index("rumpun_kode")["rumpun"].to_dict()
PRODI = ref.set_index("prodi_id")
KAMPUS = sorted(alt.kampus_id.unique())
off = alt.groupby("prodi_id").kampus_id.apply(list).to_dict()
ket = alt.groupby("kampus_id").keketatan.mean()
ket_z = ((ket - ket.mean()) / ket.std()).to_dict()

UMUM = ["mtk", "bind", "bing", "pem"]
PES = ["fikih", "barab", "tafsir", "akidah", "ski"]
SEM = np.arange(1, 6)
N0 = 625
CL = ["TEK", "SNS", "KES", "PND", "SIB", "EKB", "HSP"]

# ------------------------------------------------------------------ sifat laten
pes = rng.choice(["P-01", "P-02", "P-03"], N0, p=[0.44, 0.34, 0.22])
ang = rng.choice([2022, 2023, 2024, 2025], N0, p=[0.22, 0.26, 0.28, 0.24])
# efek pesantren: P-01 menekankan keagamaan, P-02 seimbang, P-03 menekankan umum; P-03 paling mahal bagi santri? (sensitif biaya)
P_REL = {"P-01": 0.45, "P-02": 0.0, "P-03": -0.35}
P_GEN = {"P-01": -0.15, "P-02": 0.0, "P-03": 0.25}
P_LEV = {"P-01": 1.0, "P-02": -0.5, "P-03": 0.3}  # selisih tingkat kemurahan penilaian (poin)

a = rng.randn(N0)                                  # kemampuan akademik umum
def trait(rho):                                    # sifat khusus berkorelasi rho dengan a
    return rho * a + np.sqrt(1 - rho ** 2) * rng.randn(N0)
q, v, r, sc = trait(0.55), trait(0.55), trait(0.35), trait(0.60)
r = r + np.array([P_REL[p] for p in pes])
q = q + np.array([P_GEN[p] for p in pes]) * 0.8
sc = sc + np.array([P_GEN[p] for p in pes]) * 0.5
lev = np.array([P_LEV[p] for p in pes]) + 1.2 * rng.randn(N0)   # keketatan guru/penilaian per santri

# peminatan: dipengaruhi kemampuan kuantitatif/sains tetapi jauh dari deterministik
ipa_logit = 0.35 * q + 0.35 * sc + 0.10 * a + rng.randn(N0) * 1.0 + 0.1
ipa = rng.rand(N0) < 1 / (1 + np.exp(-ipa_logit))
peminatan = np.where(ipa, "IPA", "IPS")

# ------------------------------------------------------------------ nilai rapor
BASE = {"mtk": 76.0, "bind": 81.0, "bing": 77.5, "pem": 78.0,
        "fikih": 82.0, "barab": 79.0, "tafsir": 83.0, "akidah": 85.0, "ski": 84.0}
W = {  # bobot: (a, q, v, r, sc)
    "mtk": (3.2, 3.6, 0.0, 0.0, 0.8), "bind": (3.2, 0.0, 3.2, 0.3, 0.0),
    "bing": (3.2, 0.0, 3.0, 0.0, 0.0), "pem": (3.2, 0.8, 0.5, 0.0, 2.6),
    "fikih": (2.8, 0.0, 0.4, 3.0, 0.0), "barab": (2.8, 0.0, 1.4, 2.4, 0.0),
    "tafsir": (2.8, 0.0, 0.8, 2.8, 0.0), "akidah": (2.6, 0.0, 0.2, 2.6, 0.0),
    "ski": (2.6, 0.0, 1.0, 2.2, 0.0)}
G = {}
sub_eff = {m: rng.randn(N0) * 2.0 for m in BASE}            # kekhasan santri pada satu mapel (menetap)
slope = rng.randn(N0) * 0.8 + 0.3                           # tren umum tiap santri (poin per semester)
slope_pes = slope * 0.5 + rng.randn(N0) * 0.7
jump = (rng.rand(N0) < 0.05) * rng.choice([-1, 1], N0) * rng.uniform(3, 7, N0)  # sebagian santri naik/turun tajam
jump_sem = rng.randint(2, 5, N0)
for m, b in BASE.items():
    wa, wq, wv, wr, ws = W[m]
    mu = b + lev * (0.6 if m in PES else 1.0) + wa * a + wq * q + wv * v + wr * r + ws * sc + sub_eff[m]
    if m == "pem":   # mapel peminatan: IPA vs IPS berbeda
        mu = mu + np.where(ipa, 0.5 * sc * 0 + 0.0, 1.0) + np.where(ipa, -1.0, 1.5) * 0.5 * v
    for s in SEM:
        sl = slope_pes if m in PES else slope
        mu_s = mu + sl * (s - 3) + np.where(s >= jump_sem, jump, 0.0)
        raw = mu_s + rng.randn(N0) * 2.6 + rng.standard_t(5, N0) * 0.8
        # sebagian guru membulatkan ke kelipatan 5
        heap = rng.rand(N0) < 0.10
        raw = np.where(heap, np.round(raw / 5) * 5, raw)
        G[f"{m}_s{s}"] = np.clip(np.round(raw), 50, 100)
grades = pd.DataFrame(G)

# ------------------------------------------------------------------ pilihan rumpun (noise besar)
sig = lambda x: x
import os
SIGS = float(os.environ.get('SIGS', '3.4')); GN = float(os.environ.get('GN', '0.35'))
PEMF = float(os.environ.get('PEMF', '0.45'))   # pengaruh peminatan dilemahkan agar tidak hampir menentukan rumpun
logit = {
    "TEK": 0.95 * q + 0.35 * sc + 0.15 * a + PEMF * np.where(ipa, 0.7, -0.5) - 0.15,
    "SNS": 0.90 * sc + 0.45 * q + 0.25 * a + PEMF * np.where(ipa, 0.9, -0.9) - 0.75,
    "KES": 0.55 * sc + 0.65 * a + 0.15 * q + PEMF * np.where(ipa, 0.8, -0.8) - 0.55,
    "PND": 0.25 * r + 0.30 * v + 0.10 * a + 0.55,
    "SIB": 0.95 * r + 0.35 * v - 0.35 * q + PEMF * np.where(ipa, -0.3, 0.4) - 0.05,
    "EKB": 0.35 * v + 0.35 * q + 0.20 * a + PEMF * np.where(ipa, -0.1, 0.35) + 0.15,
    "HSP": 0.55 * v + 0.15 * r + PEMF * np.where(ipa, -0.45, 0.55) - 0.35,
}
# dorongan lingkungan pesantren
for k, d_ in {"P-01": {"SIB": 0.5, "PND": 0.3, "KES": -0.2},
              "P-03": {"TEK": 0.3, "EKB": 0.3, "SIB": -0.3}}.items():
    for c, val in d_.items():
        logit[c] = logit[c] + np.where(pes == k, val, 0.0)
L = np.vstack([logit[c] for c in CL]).T
import os
SIGS=float(os.environ.get('SIGS','3.4')); GN=float(os.environ.get('GN','0.35'))
INT = np.array([float(x) for x in os.environ.get('INT','-0.6,-1.4,-0.4,0.5,-0.9,0.6,0.3').split(',')])   # intersep rumpun (popularitas), tidak ikut diskala
HARD = np.array([-0.15, -0.75, -0.55, 0.55, -0.05, 0.15, -0.35])   # konstanta bawaan pada logit di atas
L = SIGS * (L - HARD) + INT + rng.gumbel(0, GN, L.shape)                       # minat, restu keluarga, peluang: noise besar
rum = np.array(CL)[np.argmax(L, axis=1)]

# ------------------------------------------------------------------ prodi dalam rumpun
PW = {"P01": 1.0, "P02": 0.9, "P03": 0.5, "P04": 0.7,
      "P05": 0.9, "P06": 1.0, "P07": 0.6,
      "P08": 0.25, "P09": 0.8, "P10": 1.0, "P11": 0.6,
      "P12": 1.0, "P13": 0.9, "P14": 1.0, "P15": 0.7,
      "P16": 1.0, "P17": 0.9, "P18": 0.5, "P19": 0.7,
      "P20": 1.2, "P21": 0.7, "P22": 0.8, "P23": 0.9,
      "P24": 0.9, "P25": 0.8, "P26": 0.9}
PTRAIT = {"P01": q + 0.2 * a, "P02": q * 0.5, "P03": q * 0.4 - 0.2 * v, "P04": q * 0.4,
          "P05": q + 0.3 * sc, "P06": sc, "P07": sc * 0.6 + q * 0.4,
          "P08": 1.6 * a + sc * 0.4, "P09": sc * 0.5 + q * 0.2, "P10": -0.2 * a + 0.2 * r,
          "P11": 0.1 * v,
          "P12": 0.2 * v, "P13": 0.5 * q, "P14": 0.4 * r, "P15": 0.3 * r,
          "P16": 0.5 * v, "P17": 0.6 * r, "P18": 0.2 * v, "P19": 0.5 * v + 0.2 * a,
          "P20": 0.5 * r, "P21": 0.9 * r + 0.5 * v, "P22": -0.1 * a, "P23": 0.9 * q,
          "P24": 0.8 * r + 0.2 * a, "P25": 0.8 * v + 0.5 * r, "P26": 0.5 * v}
prodi = np.empty(N0, dtype=object)
for c in CL:
    ids = list(ref[ref.rumpun_kode == c].prodi_id)
    idx = np.where(rum == c)[0]
    S = np.vstack([np.log(PW[p]) + 0.8 * PTRAIT[p][idx] for p in ids]).T + rng.gumbel(0, 0.9, (len(idx), len(ids)))
    prodi[idx] = np.array(ids)[np.argmax(S, axis=1)]

# ------------------------------------------------------------------ kampus pilihan dan kampus ditempuh
kp1, kp2, kamp = [], [], []
for i in range(N0):
    base = {k: 0.0 for k in KAMPUS}
    for k in KAMPUS:
        jenis = k.split("-")[0]
        base[k] += {"PTN": 0.7 + 0.35 * a[i], "PTKIN": 0.5 + 0.3 * (rum[i] in ("SIB", "PND", "HSP")) * 1.5 + 0.2 * r[i],
                    "PTS": -0.7 - 0.25 * a[i]}[jenis]
        if pes[i] == "P-03" and jenis == "PTS":
            base[k] -= 0.4
    sc_ = np.array([base[k] for k in KAMPUS]) + rng.gumbel(0, 1.0, len(KAMPUS))
    order = np.argsort(-sc_)
    p1, p2 = KAMPUS[order[0]], KAMPUS[order[1]]
    kp1.append(p1); kp2.append(p2)
    opts = off[prodi[i]]
    u = np.array([2.4 * (k == p1) + 1.1 * (k == p2) - 0.7 * max(0.0, ket_z[k] - (0.35 * a[i] + 0.3)) * 1.4
                  + (0.5 if k.startswith("PTKIN") and rum[i] in ("SIB", "PND") else 0.0)
                  for k in opts]) + rng.gumbel(0, 1.0, len(opts))
    kamp.append(opts[int(np.argmax(u))])
kp1, kp2, kamp = np.array(kp1), np.array(kp2), np.array(kamp)

# bobot preferensi (akreditasi, biaya, keketatan): berbeda menurut latar santri
mu_pref = np.vstack([0.28 + 0.04 * (a > 0.5), 0.34 + 0.12 * (pes == "P-03") + 0.05 * (rum == "PND"), np.zeros(N0)]).T
mu_pref[:, 2] = 1 - mu_pref[:, 0] - mu_pref[:, 1]
pref = np.vstack([rng.dirichlet(4.0 * m) for m in mu_pref])

# ------------------------------------------------------------------ nilai kosong (belum diimputasi)
gcols = list(grades.columns)
obs = grades.copy()
cellmask = rng.rand(N0, len(gcols)) < 0.014                  # kosong acak per sel
obs = obs.mask(cellmask)
for i in range(N0):
    if rng.rand() < 0.030:                                    # satu semester tidak ada (mutasi/izin/rapor hilang)
        s = rng.randint(1, 6)
        obs.loc[i, [c for c in gcols if c.endswith(f"_s{s}")]] = np.nan
    if rng.rand() < 0.050:                                    # satu mapel kosong beberapa semester
        m = rng.choice(list(BASE)); k = rng.randint(2, 5)
        ss = rng.choice(SEM, k, replace=False)
        obs.loc[i, [f"{m}_s{s}" for s in ss]] = np.nan
    if rng.rand() < 0.022:                                    # santri pindahan: dua semester awal kosong
        obs.loc[i, [c for c in gcols if c.endswith(("_s1", "_s2"))]] = np.nan
pct = obs.isna().mean(axis=1).values * 100

# ------------------------------------------------------------------ rakit tabel
def mean_obs(df, cols): return df[cols].mean(axis=1)
def slope_(df, subj):
    out = []
    for i in range(len(df)):
        xs, ys = [], []
        for s in SEM:
            vv = df.loc[df.index[i], [f"{m}_s{s}" for m in subj]].astype(float).mean()
            if not np.isnan(vv): xs.append(s); ys.append(vv)
        out.append(np.polyfit(xs, ys, 1)[0] if len(xs) >= 2 else np.nan)
    return np.array(out)
cu = [f"{m}_s{s}" for m in UMUM for s in SEM]; cp = [f"{m}_s{s}" for m in PES for s in SEM]
tab = pd.DataFrame({"kode_santri": [f"S{i + 1:04d}" for i in range(N0)], "pesantren_kode": pes,
                    "angkatan_lulus": ang, "peminatan": peminatan})
tab = pd.concat([tab, obs], axis=1)
tab["rata_umum"] = mean_obs(obs, cu).round(3)
tab["rata_pesantren"] = mean_obs(obs, cp).round(3)
tab["selisih_pesantren_umum"] = (tab.rata_pesantren - tab.rata_umum).round(3)
tab["tren_umum"] = slope_(obs, UMUM).round(3)
tab["tren_pesantren"] = slope_(obs, PES).round(3)
tab["kampus_pilihan_1"], tab["kampus_pilihan_2"] = kp1, kp2
tab["bobot_pref_akreditasi"] = pref[:, 0].round(3)
tab["bobot_pref_biaya"] = pref[:, 1].round(3)
tab["bobot_pref_keketatan"] = pref[:, 2].round(3)
tab["rumpun_kode"] = rum
tab["rumpun"] = [RUMPUN[c] for c in rum]
tab["prodi_id"] = prodi
tab["prodi"] = [PRODI.loc[p, "prodi"] for p in prodi]
tab["kampus_ditempuh"] = kamp
tab["alt_ditempuh"] = [f"{k}|{p}" for k, p in zip(kamp, prodi)]
assert tab.alt_ditempuh.isin(set(alt.alt_id)).all()

keep = pct <= 20.0
excl = pd.DataFrame({"kode_santri": tab.kode_santri[~keep].values, "persen_kosong": pct[~keep].round(1)})
tab = tab[keep].reset_index(drop=True)
# nomor santri tetap berurutan setelah pengeluaran? (tidak: kode asli dipertahankan agar jejak sheet 8 jelas)

# pembagian berstrata 80:20 menurut rumpun + fold CV 5 lipatan pada data pengembangan
from sklearn.model_selection import train_test_split, StratifiedKFold
idx_dev, idx_te = train_test_split(np.arange(len(tab)), test_size=0.2, stratify=tab.rumpun_kode, random_state=42)
tab["himpunan"] = "dev"
tab.loc[idx_te, "himpunan"] = "uji"
dev = tab[tab.himpunan == "dev"].copy().reset_index(drop=True)
uji = tab[tab.himpunan == "uji"].copy().reset_index(drop=True)
fold = np.zeros(len(dev), int)
for f, (_, va) in enumerate(StratifiedKFold(5, shuffle=True, random_state=42).split(dev, dev.rumpun_kode)):
    fold[va] = f
dev["fold_cv"] = fold
full = pd.concat([tab.drop(columns="himpunan").assign(himpunan=tab.himpunan)], axis=0)
full["fold_cv"] = np.nan
full.loc[full.himpunan == "dev", "fold_cv"] = np.nan
fc = dict(zip(dev.kode_santri, dev.fold_cv))
full["fold_cv"] = full.kode_santri.map(fc)

# ------------------------------------------------------------------ tulis ke Excel (sheet lain dibiarkan)
wb = openpyxl.load_workbook(SRC)
def rewrite(name, df):
    ws = wb[name]
    ws.delete_rows(2, ws.max_row)
    cols = [c.value for c in ws[1]]
    for row in df.reindex(columns=cols).itertuples(index=False):
        ws.append([None if (isinstance(x, float) and np.isnan(x)) else (x.item() if hasattr(x, "item") else x) for x in row])
rewrite("1_Santri_Lengkap", full)
rewrite("2_Santri_Pengembangan_80", dev)
rewrite("3_Santri_Uji_20", uji)
rewrite("8_Santri_Dikeluarkan", excl)
rd = wb["README"]
cnt = {"1_Santri_Lengkap": len(full), "2_Santri_Pengembangan_80": len(dev), "3_Santri_Uji_20": len(uji),
       "8_Santri_Dikeluarkan": len(excl)}
for row in rd.iter_rows():
    if row[0].value in cnt:
        row[1].value = cnt[row[0].value]
wb.save(DST)

print("N awal", N0, "| dipertahankan", len(tab), "| dikeluarkan", len(excl), "| dev", len(dev), "| uji", len(uji))
print(tab.rumpun_kode.value_counts().to_dict())
print(pd.crosstab(tab.rumpun_kode, tab.peminatan).T)
print(tab.groupby("rumpun_kode")[["rata_umum", "rata_pesantren"]].agg(["mean", "std"]).round(1))
print("pil1=ditempuh", (tab.kampus_pilihan_1 == tab.kampus_ditempuh).mean().round(3),
      "pil2=ditempuh", (tab.kampus_pilihan_2 == tab.kampus_ditempuh).mean().round(3))
print("sel kosong %", round(tab[gcols].isna().mean().mean() * 100, 2))
