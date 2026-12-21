# -*- coding: utf-8 -*-
"""
Eksperimen Riset Kecil: Sistem Rekomendasi Jurusan Kuliah Santri
Model hibrida Random Forest - AHP - SAW  (Irsyaad Nuur Wicaksana, 23081010241)

PERINGATAN: Dataset_Riset_Kecil_Santri.xlsx sheet 1-8 adalah DATA SIMULASI.
Angka hasil skrip ini adalah uji kelayakan pipeline, BUKAN temuan empiris tentang santri.

Pemakaian:
    python eksperimen_rekomendasi_santri.py            # jalankan semua (hasil model disimpan di cache/)
Skrip dapat dijalankan berulang; model yang sudah selesai dilewati.

Catatan lingkungan: xgboost, imbalanced-learn, dan shap tidak tersedia saat skrip ini dijalankan, sehingga
  - XGBoost  -> HistGradientBoostingClassifier (gradient boosting pohon, sklearn)  [pengganti]
  - SMOTE    -> implementasi sendiri (interpolasi k-tetangga terdekat, hanya pada data latih tiap lipatan)
  - SHAP     -> kepentingan fitur Random Forest + permutation importance per kelompok mata pelajaran
Bila paket asli tersedia, ganti bagian tersebut agar sesuai proposal.
"""
import os, sys, time, warnings
import numpy as np, pandas as pd, joblib
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier, NearestNeighbors
from sklearn.svm import SVC
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import StratifiedKFold, RandomizedSearchCV, GridSearchCV
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix

warnings.filterwarnings("ignore")
SEED = 42
XLSX = os.environ.get("SANTRI_XLSX", os.path.join(os.path.dirname(os.path.abspath(__file__)), "Dataset_Riset_Kecil_Santri.xlsx"))
OUT = os.environ.get("SANTRI_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hasil"))
CACHE = os.path.join(OUT, "cache")
FIG = os.path.join(OUT, "figures")
for d in (OUT, CACHE, FIG):
    os.makedirs(d, exist_ok=True)
NJ = max(1, (os.cpu_count() or 2))

# ----------------------------------------------------------------------------- data
dev = pd.read_excel(XLSX, "2_Santri_Pengembangan_80").reset_index(drop=True)
uji = pd.read_excel(XLSX, "3_Santri_Uji_20").reset_index(drop=True)
alt = pd.read_excel(XLSX, "4_Atribut_Kampus_Prodi").reset_index(drop=True)
ahp_sheet = pd.read_excel(XLSX, "6_AHP_Matriks_Pakar")
ahp_saw_sheet = pd.read_excel(XLSX, "7_AHP_Bobot_SAW")

UMUM = ["mtk", "bind", "bing", "pem"]
PES = ["fikih", "barab", "tafsir", "akidah", "ski"]
SEM = np.arange(1, 6)


def _cols(m):
    return [f"{m}_s{s}" for s in SEM]


def _slope(v):
    ok = ~np.isnan(v)
    return np.polyfit(SEM[ok], v[ok], 1)[0] if ok.sum() >= 2 else np.nan


def build_features(df, use_pes=True):
    """Fitur dihitung ulang dari nilai rapor yang teramati (nilai kosong tidak diisi dulu),
    agar tidak memakai kolom turunan yang dihitung dari nilai sebelum dikosongkan."""
    X = pd.DataFrame(index=df.index)
    groups = {"umum": UMUM} | ({"pes": PES} if use_pes else {})
    for g in groups.values():
        for m in g:
            for c in _cols(m):
                X[c] = df[c].astype(float)
    X["peminatan_IPA"] = (df["peminatan"] == "IPA").astype(float)
    for name, g in groups.items():
        allc = [c for m in g for c in _cols(m)]
        X[f"rata_{name}"] = df[allc].mean(axis=1)
        sem_means = np.vstack([df[[f"{m}_s{s}" for m in g]].mean(axis=1).values for s in SEM]).T
        X[f"tren_{name}"] = [_slope(r) for r in sem_means]
    if use_pes:
        X["selisih_pes_umum"] = X["rata_pes"] - X["rata_umum"]
    return X


def feature_group(col):
    base = col.split("_s")[0] if "_s" in col and col.split("_s")[-1].isdigit() else col
    if base in UMUM + PES:
        return base
    if col == "peminatan_IPA":
        return "peminatan"
    return "fitur_turunan"


Y_DEV, Y_UJI = dev["rumpun_kode"].values, uji["rumpun_kode"].values
CLASSES = np.array(sorted(set(Y_DEV)))

# ----------------------------------------------------------------------------- SMOTE & wrapper
def smote_resample(X, y, k=5, seed=SEED):
    rng = np.random.RandomState(seed)
    cls, cnt = np.unique(y, return_counts=True)
    nmax = cnt.max()
    Xs, ys = [X], [y]
    for c, n in zip(cls, cnt):
        need = nmax - n
        if need <= 0 or n < 2:
            continue
        Xc = X[y == c]
        kk = min(k, n - 1)
        idx = NearestNeighbors(n_neighbors=kk + 1).fit(Xc).kneighbors(Xc, return_distance=False)[:, 1:]
        base = rng.randint(0, n, need)
        nb = idx[base, rng.randint(0, kk, need)]
        lam = rng.rand(need, 1)
        Xs.append(Xc[base] + lam * (Xc[nb] - Xc[base]))
        ys.append(np.full(need, c))
    return np.vstack(Xs), np.concatenate(ys)


class SmoteModel(BaseEstimator, ClassifierMixin):
    """Urutan di dalam lipatan: imputasi -> (standardisasi KNN/SVM) -> SMOTE -> model. Semua dipelajari dari data latih saja."""

    def __init__(self, pre=None, model=None, smote=True, k=5, seed=SEED):
        self.pre, self.model, self.smote, self.k, self.seed = pre, model, smote, k, seed

    def fit(self, X, y):
        self.pre_ = clone(self.pre)
        Xt = self.pre_.fit_transform(X)
        y = np.asarray(y)
        if self.smote:
            Xt, y = smote_resample(Xt, y, self.k, self.seed)
        self.model_ = clone(self.model).fit(Xt, y)
        self.classes_ = self.model_.classes_
        return self

    def predict_proba(self, X):
        return self.model_.predict_proba(self.pre_.transform(X))

    def predict(self, X):
        return self.model_.predict(self.pre_.transform(X))


MODELS = {
    "RF": ("Random Forest", 15),
    "GB": ("Gradient Boosting (pengganti XGBoost)", 8),
    "DT": ("Decision Tree", 12),
    "NB": ("Naive Bayes", 3),
    "KNN": ("KNN", 10),
    "SVM": ("SVM", 10),
}


def make(name, smote=True):
    scale = name in ("KNN", "SVM")
    pre = Pipeline([("imp", SimpleImputer(strategy="median"))] + ([("sc", StandardScaler())] if scale else []))
    if name == "RF":
        m = RandomForestClassifier(random_state=SEED, n_jobs=1)
        sp = {"model__n_estimators": [100, 200, 300, 500], "model__max_depth": [5, 10, 15, 20, None],
              "model__max_features": ["sqrt", "log2"], "model__min_samples_leaf": [1, 2, 4],
              "model__class_weight": [None, "balanced"]}
    elif name == "GB":
        m = HistGradientBoostingClassifier(random_state=SEED, early_stopping=False)
        sp = {"model__learning_rate": [0.01, 0.05, 0.1], "model__max_depth": [3, 5, 7],
              "model__max_iter": [100, 300, 500], "model__max_features": [0.7, 0.8, 1.0]}
    elif name == "DT":
        m = DecisionTreeClassifier(random_state=SEED)
        sp = {"model__criterion": ["gini", "entropy"], "model__max_depth": [3, 5, 10, None],
              "model__min_samples_leaf": [1, 2, 4]}
    elif name == "NB":
        m = GaussianNB()
        sp = {"model__var_smoothing": [1e-9, 1e-8, 1e-7]}
    elif name == "KNN":
        m = KNeighborsClassifier()
        sp = {"model__n_neighbors": [3, 5, 7, 9, 11], "model__weights": ["uniform", "distance"]}
    elif name == "SVM":
        m = SVC(probability=True, random_state=SEED)
        sp = {"model__C": [0.1, 1, 10, 100], "model__kernel": ["linear", "rbf"], "model__gamma": ["scale", "auto"]}
    return SmoteModel(pre=pre, model=m, smote=smote), sp


def tune(name, smote=True):
    est, sp = make(name, smote)
    cv = StratifiedKFold(3, shuffle=True, random_state=SEED)
    size = int(np.prod([len(v) for v in sp.values()]))
    n_iter = MODELS[name][1]
    if size <= n_iter:
        return GridSearchCV(est, sp, cv=cv, scoring="f1_macro", n_jobs=NJ)
    return RandomizedSearchCV(est, sp, n_iter=n_iter, cv=cv, scoring="f1_macro", random_state=SEED, n_jobs=NJ)


def topk_acc(proba, classes, y, k=3):
    top = np.argsort(-proba, axis=1)[:, :k]
    return float(np.mean([y[i] in classes[top[i]] for i in range(len(y))]))


def metrics(y, proba, classes):
    pred = classes[np.argmax(proba, axis=1)]
    return {"acc": accuracy_score(y, pred), "macro_f1": f1_score(y, pred, average="macro"),
            "top3": topk_acc(proba, classes, y)}


VARIANTS = {  # key -> (model, smote, use_pes)
    "RF": ("RF", True, True), "GB": ("GB", True, True), "DT": ("DT", True, True),
    "NB": ("NB", True, True), "KNN": ("KNN", True, True), "SVM": ("SVM", True, True),
    "RF_tanpa_pesantren": ("RF", True, False), "RF_tanpa_SMOTE": ("RF", False, True),
}


def run_variant(key):
    path = os.path.join(CACHE, f"{key}.joblib")
    if os.path.exists(path):
        return joblib.load(path)
    name, smote, use_pes = VARIANTS[key]
    t0 = time.time()
    Xd, Xu = build_features(dev, use_pes), build_features(uji, use_pes)
    outer = StratifiedKFold(5, shuffle=True, random_state=SEED)
    folds, oof = [], np.zeros((len(Xd), len(CLASSES)))
    for f, (tr, va) in enumerate(outer.split(Xd, Y_DEV)):
        fp = os.path.join(CACHE, f"{key}_lipatan{f}.joblib")   # cache per lipatan: dapat dilanjutkan bila terhenti
        if os.path.exists(fp):
            p, m_ = joblib.load(fp)
        else:
            s = tune(name, smote).fit(Xd.iloc[tr], Y_DEV[tr])
            p = s.predict_proba(Xd.iloc[va])
            m_ = metrics(Y_DEV[va], p, s.classes_)
            joblib.dump((p, m_), fp)
        oof[va] = p
        folds.append(m_)
    fp = os.path.join(CACHE, f"{key}_akhir.joblib")
    if os.path.exists(fp):
        s = joblib.load(fp)
    else:
        s = tune(name, smote).fit(Xd, Y_DEV)
        joblib.dump(s, fp)
    ptest = s.predict_proba(Xu)
    res = {"key": key, "folds": folds, "oof": oof, "test": metrics(Y_UJI, ptest, s.classes_),
           "test_proba": ptest, "classes": s.classes_, "best_params": s.best_params_,
           "final_model": s.best_estimator_, "features": list(Xd.columns), "secs": time.time() - t0}
    joblib.dump(res, path)
    print(f"[selesai] {key}: CV macro-F1={np.mean([x['macro_f1'] for x in folds]):.3f} "
          f"| uji macro-F1={res['test']['macro_f1']:.3f} | {res['secs']:.0f} dtk", flush=True)
    return res


def run_baseline():
    outer = StratifiedKFold(5, shuffle=True, random_state=SEED)
    Xd, Xu = build_features(dev), build_features(uji)
    folds = []
    for tr, va in outer.split(Xd, Y_DEV):
        d = DummyClassifier(strategy="prior").fit(Xd.iloc[tr], Y_DEV[tr])
        folds.append(metrics(Y_DEV[va], d.predict_proba(Xd.iloc[va]), d.classes_))
    d = DummyClassifier(strategy="prior").fit(Xd, Y_DEV)
    return folds, metrics(Y_UJI, d.predict_proba(Xu), d.classes_)


# ----------------------------------------------------------------------------- AHP
RI = {1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32}


def ahp(M):
    n = M.shape[0]
    vals, vecs = np.linalg.eig(M)
    i = int(np.argmax(vals.real))
    w = np.abs(vecs[:, i].real)
    w /= w.sum()
    lam = float(vals[i].real)
    ci = (lam - n) / (n - 1)
    return w, lam, ci, ci / RI[n]


def ahp_all():
    mats = [ahp_sheet.iloc[i * 5:(i + 1) * 5][["C1", "C2", "C3", "C4", "C5"]].apply(pd.to_numeric).values
            for i in range(4)]
    names = ["Pakar-1 (Guru BK)", "Pakar-2 (Pengasuh pesantren)", "Pakar-3 (Guru BK senior)"]
    rows = []
    for nm, M in zip(names, mats[:3]):
        w, lam, ci, cr = ahp(M)
        rows.append([nm, *w, lam, ci, cr, cr <= 0.1])
    G = np.exp(np.mean([np.log(M) for M in mats[:3]], axis=0))  # rata-rata geometrik
    w, lam, ci, cr = ahp(G)
    rows.append(["Gabungan (rata-rata geometrik)", *w, lam, ci, cr, cr <= 0.1])
    t = pd.DataFrame(rows, columns=["pakar", "C1_prob", "C2_kampus", "C3_akreditasi", "C4_keketatan", "C5_biaya",
                                    "lambda_max", "CI", "CR", "konsisten(CR<=0.1)"])
    return t, w


# ----------------------------------------------------------------------------- SAW ranking
A_ID, A_KAMP, A_PROD = alt["alt_id"].values, alt["kampus_id"].values, alt["prodi_id"].values
A_RUMP = alt["rumpun_kode"].values
A_AKR = alt["akreditasi_skor"].values.astype(float)
A_KET = alt["keketatan"].values.astype(float)
A_BIA = alt["biaya_per_semester_rp"].values.astype(float)
for d_ in (dev, uji):
    assert d_["alt_ditempuh"].isin(set(A_ID)).all(), "alt_ditempuh tidak ada di tabel atribut kampus"


def saw(c, mask, w):
    c1, c2, c3, c4, c5 = c
    def ben(x):
        mx = x[mask].max()
        return x / mx if mx > 0 else np.zeros_like(x)
    def cost(x):
        return x[mask].min() / np.maximum(x, 1e-9)
    R = np.vstack([ben(c1), ben(c2), ben(c3), cost(c4), cost(c5)])
    return (np.asarray(w)[:, None] * R).sum(0)


def _rank_of(seq, truth):
    _, first = np.unique(seq, return_index=True)
    dedup = seq[np.sort(first)]
    pos = np.where(dedup == truth)[0]
    return pos[0] + 1 if len(pos) else np.inf


def _met(r):
    return float(r <= 3), float(r <= 5), (1 / np.log2(r + 1) if r <= 5 else 0.0)


def eval_ranking(df, proba, classes, method, m=3, w=None, reps=1, seed=SEED):
    """method: 'RF' (hanya probabilitas C1) atau 'SAW' (C1..C5 berbobot w; w dapat berupa fungsi santri->bobot)."""
    rng = np.random.RandomState(seed)
    cidx = {c: i for i, c in enumerate(classes)}
    rcol = np.array([cidx[r] for r in A_RUMP])
    rows = []
    for i in range(len(df)):
        p = proba[i]
        top = np.argsort(-p)[:m]
        mask = np.isin(rcol, top)
        pil1, pil2 = df["kampus_pilihan_1"].iat[i], df["kampus_pilihan_2"].iat[i]
        c1 = p[rcol]
        c2 = np.where(A_KAMP == pil1, 1.0, np.where(A_KAMP == pil2, 0.5, 0.0))
        if method == "RF":
            score, R = c1, reps
        else:
            wi = w(df.iloc[i]) if callable(w) else w
            score, R = saw((c1, c2, A_AKR, A_KET, A_BIA), mask, wi), 1
        idxs = np.where(mask)[0]
        acc = np.zeros((3, 3))
        for _ in range(R):
            order = idxs[np.lexsort((rng.rand(len(idxs)), -score[idxs]))]
            acc += np.array([_met(_rank_of(A_ID[order], df["alt_ditempuh"].iat[i])),
                             _met(_rank_of(A_PROD[order], df["prodi_id"].iat[i])),
                             _met(_rank_of(A_RUMP[order], df["rumpun_kode"].iat[i]))])
        acc /= R
        rows.append(acc.ravel())
    cols = [f"{lv}_{mt}" for lv in ("pair", "prodi", "rumpun") for mt in ("HR@3", "HR@5", "NDCG@5")]
    return pd.DataFrame(rows, columns=cols)


def top_alts(df, proba, classes, w, m=3, k=5):
    """Daftar k alternatif teratas SAW per santri (urutan deterministik; seri dipecah menurut indeks alternatif)."""
    cidx = {c: i for i, c in enumerate(classes)}
    rcol = np.array([cidx[r] for r in A_RUMP])
    out = []
    for i in range(len(df)):
        p = proba[i]
        mask = np.isin(rcol, np.argsort(-p)[:m])
        pil1, pil2 = df["kampus_pilihan_1"].iat[i], df["kampus_pilihan_2"].iat[i]
        c2 = np.where(A_KAMP == pil1, 1.0, np.where(A_KAMP == pil2, 0.5, 0.0))
        score = saw((p[rcol], c2, A_AKR, A_KET, A_BIA), mask, w)
        idxs = np.where(mask)[0]
        out.append(idxs[np.lexsort((idxs, -score[idxs]))][:k])
    return out


def sensitivitas_bobot(df, proba, classes, w_a, w_b, m=3, k=5):
    """Seberapa besar daftar top-k berubah bila bobot AHP (w_a) diganti bobot lain (w_b).
    posisi_berubah  = proporsi slot (santri x posisi 1..k) yang diisi alternatif berbeda;
    diganti         = proporsi alternatif top-k bobot w_a yang tidak ada lagi di top-k bobot w_b."""
    A = top_alts(df, proba, classes, w_a, m, k)
    B = top_alts(df, proba, classes, w_b, m, k)
    slot = chg = tot = rep = n_item = 0
    for a_, b_ in zip(A, B):
        for j in range(max(len(a_), len(b_))):
            slot += 1
            chg += int(j >= len(a_) or j >= len(b_) or a_[j] != b_[j])
        rep += len(set(a_) - set(b_)); n_item += len(a_)
    return chg / slot, rep / n_item


def boot_ci(diff, n=2000, seed=SEED):
    rng = np.random.RandomState(seed)
    d = np.asarray(diff)
    bs = [d[rng.randint(0, len(d), len(d))].mean() for _ in range(n)]
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


# ----------------------------------------------------------------------------- main
def main():
    for k in VARIANTS:
        run_variant(k)
    R = {k: run_variant(k) for k in VARIANTS}
    print("\nSemua model selesai; menyusun analisis...", flush=True)

    # --- Skenario 1: komparasi algoritma
    base_f, base_t = run_baseline()
    rows_cv, rows_te, fm = [], [], {}
    for k in ["RF", "GB", "DT", "NB", "KNN", "SVM"]:
        f = pd.DataFrame(R[k]["folds"])
        fm[MODELS[k][0]] = f["macro_f1"].values
        rows_cv.append([MODELS[k][0], f.acc.mean(), f.acc.std(), f.macro_f1.mean(), f.macro_f1.std(), f.top3.mean(), f.top3.std()])
        t = R[k]["test"]
        rows_te.append([MODELS[k][0], t["acc"], t["macro_f1"], t["top3"], str(R[k]["best_params"])])
    bf = pd.DataFrame(base_f)
    rows_cv.append(["Baseline kelas mayoritas", bf.acc.mean(), bf.acc.std(), bf.macro_f1.mean(), bf.macro_f1.std(), bf.top3.mean(), bf.top3.std()])
    rows_te.append(["Baseline kelas mayoritas", base_t["acc"], base_t["macro_f1"], base_t["top3"], "-"])
    t_cv = pd.DataFrame(rows_cv, columns=["Model", "Akurasi (rata2)", "Akurasi (sd)", "Macro-F1 (rata2)", "Macro-F1 (sd)", "Top-3 (rata2)", "Top-3 (sd)"])
    t_te = pd.DataFrame(rows_te, columns=["Model", "Akurasi uji", "Macro-F1 uji", "Top-3 uji", "Hiperparameter terpilih"])
    M = np.vstack(list(fm.values())).T
    chi, pf = stats.friedmanchisquare(*[M[:, j] for j in range(M.shape[1])])
    ranks = pd.DataFrame({"Model": list(fm), "Rata-rata peringkat (1=terbaik)": stats.rankdata(-M, axis=1).mean(0)})
    friedman = pd.DataFrame([["Friedman chi2", chi], ["p-value", pf], ["jumlah lipatan", M.shape[0]], ["jumlah model", M.shape[1]]], columns=["uji", "nilai"])

    # --- Skenario 2: ablasi (komponen klasifikasi)
    rows = []
    for k, lab in [("RF", "RF lengkap (usulan)"), ("RF_tanpa_pesantren", "Tanpa nilai mapel pesantren"), ("RF_tanpa_SMOTE", "Tanpa SMOTE")]:
        f = pd.DataFrame(R[k]["folds"])
        rows.append([lab, f.macro_f1.mean(), f.macro_f1.std(), R[k]["test"]["macro_f1"], R[k]["test"]["acc"], R[k]["test"]["top3"]])
    ab = pd.DataFrame(rows, columns=["Konfigurasi", "Macro-F1 CV (rata2)", "Macro-F1 CV (sd)", "Macro-F1 uji", "Akurasi uji", "Top-3 uji"])
    ab["Selisih macro-F1 CV vs lengkap"] = ab["Macro-F1 CV (rata2)"] - ab.loc[0, "Macro-F1 CV (rata2)"]
    ab["Selisih macro-F1 uji vs lengkap"] = ab["Macro-F1 uji"] - ab.loc[0, "Macro-F1 uji"]

    # --- Skenario 4: AHP
    t_ahp, w_ahp = ahp_all()
    w_sheet = ahp_saw_sheet["bobot_ahp_gabungan"].values
    w_uni = np.full(5, 0.2)
    print("Bobot AHP gabungan (dihitung ulang):", np.round(w_ahp, 4), "| sheet 7:", np.round(w_sheet, 4), flush=True)

    def w_personal(row):  # santri menyesuaikan bobot C3..C5 sesuai preferensinya, total bobot C3..C5 tetap
        pref = np.array([row["bobot_pref_akreditasi"], row["bobot_pref_keketatan"], row["bobot_pref_biaya"]], float)
        pref = pref / pref.sum()
        w = w_ahp.copy()
        w[2:] = w_ahp[2:].sum() * pref
        return w

    # --- Skenario 3: kualitas peringkat
    classes = R["RF"]["classes"]
    methods = {"RF saja (tanpa SAW)": ("RF", None), "Hibrida RF+SAW (bobot AHP)": ("SAW", w_ahp),
               "Hibrida RF+SAW (bobot seragam)": ("SAW", w_uni), "Hibrida RF+SAW (bobot AHP + preferensi santri)": ("SAW", w_personal)}
    sets = {"Data uji (n=%d)" % len(uji): (uji, R["RF"]["test_proba"]), "Pengembangan, prediksi out-of-fold (n=%d)" % len(dev): (dev, R["RF"]["oof"])}
    rank_rows, per = [], {}
    for sname, (df, pr) in sets.items():
        for mname, (kind, w) in methods.items():
            r = eval_ranking(df, pr, classes, kind, m=3, w=w, reps=50)
            per[(sname, mname)] = r
            for lv in ("pair", "prodi", "rumpun"):
                rank_rows.append([sname, mname, {"pair": "Jurusan-kampus", "prodi": "Program studi", "rumpun": "Rumpun"}[lv],
                                  r[f"{lv}_HR@3"].mean(), r[f"{lv}_HR@5"].mean(), r[f"{lv}_NDCG@5"].mean()])
    t_rank = pd.DataFrame(rank_rows, columns=["Himpunan", "Metode", "Tingkat", "Hit Rate@3", "Hit Rate@5", "NDCG@5"])
    ci_rows = []
    for sname in sets:
        base = per[(sname, "RF saja (tanpa SAW)")]
        for mname in list(methods)[1:]:
            h = per[(sname, mname)]
            for lv in ("pair", "prodi"):
                for mt in ("HR@5", "NDCG@5"):
                    d, lo, hi = boot_ci(h[f"{lv}_{mt}"].values - base[f"{lv}_{mt}"].values)
                    ci_rows.append([sname, mname, {"pair": "Jurusan-kampus", "prodi": "Program studi"}[lv], mt, d, lo, hi, "ya" if lo > 0 or hi < 0 else "tidak"])
    t_ci = pd.DataFrame(ci_rows, columns=["Himpunan", "Metode", "Tingkat", "Metrik", "Selisih vs RF saja", "CI95 bawah", "CI95 atas", "CI tidak melewati 0"])

    # sensitivitas jumlah rumpun kandidat m
    sens = []
    for mm in (2, 3, 5, 7):
        for mname in ("RF saja (tanpa SAW)", "Hibrida RF+SAW (bobot AHP)"):
            kind, w = methods[mname]
            r = eval_ranking(uji, R["RF"]["test_proba"], classes, kind, m=mm, w=w, reps=50)
            sens.append([mm, mname, r["pair_HR@5"].mean(), r["pair_NDCG@5"].mean(), r["prodi_HR@5"].mean(), r["prodi_NDCG@5"].mean()])
    t_sens = pd.DataFrame(sens, columns=["m (rumpun kandidat)", "Metode", "HR@5 jurusan-kampus", "NDCG@5 jurusan-kampus", "HR@5 prodi", "NDCG@5 prodi"])

    # subgrup: kampus pilihan = kampus ditempuh (dilaporkan terpisah sesuai proposal)
    sub = []
    for sname, (df, pr) in sets.items():
        same1 = (df["kampus_pilihan_1"] == df["kampus_ditempuh"]).values
        same2 = (df["kampus_pilihan_2"] == df["kampus_ditempuh"]).values
        grp = {"Pilihan-1 = kampus ditempuh": same1, "Pilihan-2 = kampus ditempuh": (~same1) & same2, "Bukan pilihan 1/2": (~same1) & (~same2)}
        for mname in ("RF saja (tanpa SAW)", "Hibrida RF+SAW (bobot AHP)"):
            r = per[(sname, mname)]
            for g, msk in grp.items():
                if msk.sum():
                    sub.append([sname, mname, g, int(msk.sum()), r.loc[msk, "pair_HR@5"].mean(), r.loc[msk, "pair_NDCG@5"].mean()])
    t_sub = pd.DataFrame(sub, columns=["Himpunan", "Metode", "Subgrup", "n", "HR@5 jurusan-kampus", "NDCG@5 jurusan-kampus"])

    # sensitivitas bobot AHP -> bobot seragam (dihitung di skrip ini agar angka naskah dapat direproduksi)
    pb, dg = sensitivitas_bobot(uji, R["RF"]["test_proba"], classes, w_ahp, w_uni)
    t_sw = pd.DataFrame([["Data uji", len(uji), pb, dg]],
                        columns=["Himpunan", "n santri", "Posisi top-5 berubah (bobot seragam vs AHP)",
                                 "Alternatif top-5 diganti (bobot seragam vs AHP)"])
    print(f"Sensitivitas bobot: posisi berubah={pb:.3f}, alternatif diganti={dg:.3f}", flush=True)

    # --- Skenario 6: kepentingan fitur
    fm_rf = R["RF"]["final_model"]
    feats = R["RF"]["features"]
    Xu = build_features(uji)
    gmap = pd.Series([feature_group(c) for c in feats], index=feats)
    imp_impurity = pd.Series(fm_rf.model_.feature_importances_, index=feats).groupby(gmap).sum()
    rng = np.random.RandomState(SEED)
    base_f1 = f1_score(Y_UJI, fm_rf.predict(Xu), average="macro")
    perm = {}
    for g in gmap.unique():
        cs = list(gmap.index[gmap == g])
        drops = []
        for _ in range(30):
            Xp = Xu.copy()
            Xp[cs] = Xp[cs].values[rng.permutation(len(Xp))]
            drops.append(base_f1 - f1_score(Y_UJI, fm_rf.predict(Xp), average="macro"))
        perm[g] = (np.mean(drops), np.std(drops))
    t_imp = pd.DataFrame({"Kelompok fitur": list(perm), "Kepentingan Gini (RF)": [imp_impurity[g] for g in perm],
                          "Penurunan macro-F1 (permutasi)": [perm[g][0] for g in perm], "sd permutasi": [perm[g][1] for g in perm]}
                         ).sort_values("Penurunan macro-F1 (permutasi)", ascending=False)

    # --- simpan Excel
    with pd.ExcelWriter(os.path.join(OUT, "Hasil_Eksperimen_Santri.xlsx")) as xw:
        t_cv.to_excel(xw, sheet_name="S1_komparasi_CV", index=False)
        t_te.to_excel(xw, sheet_name="S1_komparasi_uji", index=False)
        ranks.to_excel(xw, sheet_name="S1_peringkat_Friedman", index=False)
        friedman.to_excel(xw, sheet_name="S1_uji_Friedman", index=False)
        ab.to_excel(xw, sheet_name="S2_ablasi_klasifikasi", index=False)
        t_rank.to_excel(xw, sheet_name="S3_kualitas_peringkat", index=False)
        t_ci.to_excel(xw, sheet_name="S3_selisih_CI_bootstrap", index=False)
        t_sens.to_excel(xw, sheet_name="S3_sensitivitas_m", index=False)
        t_sub.to_excel(xw, sheet_name="S3_subgrup_kampus", index=False)
        t_sw.to_excel(xw, sheet_name="S3_sensitivitas_bobot", index=False)
        t_ahp.to_excel(xw, sheet_name="S4_AHP_konsistensi", index=False)
        t_imp.to_excel(xw, sheet_name="S6_kepentingan_fitur", index=False)
    for nm, t in [("S1_cv", t_cv), ("S1_uji", t_te), ("S2", ab), ("S3_rank", t_rank), ("S3_ci", t_ci), ("S3_sens", t_sens), ("S3_sub", t_sub), ("S3_sw", t_sw), ("S4", t_ahp), ("S6", t_imp), ("S1_rank", ranks)]:
        t.to_csv(os.path.join(CACHE, f"tabel_{nm}.csv"), index=False)
    print(f"Friedman chi2={chi:.3f}, p={pf:.4f}", flush=True)

    # --- gambar
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    # 1. komparasi
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(t_cv))
    ax.bar(x - 0.2, t_cv["Macro-F1 (rata2)"], 0.4, yerr=t_cv["Macro-F1 (sd)"], capsize=3, label="CV 5-lipatan (rata-rata ± sd)", color="#3b6ea5")
    ax.bar(x + 0.2, t_te["Macro-F1 uji"], 0.4, label="Data uji 20%", color="#e08a3c")
    ax.set_xticks(x); ax.set_xticklabels([n.replace(" (pengganti XGBoost)", "*").replace("Baseline kelas mayoritas", "Baseline") for n in t_cv["Model"]], rotation=25, ha="right")
    ax.set_ylabel("Macro-F1"); ax.set_title("Komparasi algoritma (data simulasi)"); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig1_komparasi_model.png"), dpi=160); plt.close(fig)
    # 2. confusion matrix
    pred = classes[np.argmax(R["RF"]["test_proba"], axis=1)]
    cm = confusion_matrix(Y_UJI, pred, labels=classes)
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.imshow(cm, cmap="Blues")
    for i in range(len(classes)):
        for j in range(len(classes)):
            ax.text(j, i, cm[i, j], ha="center", va="center", color="white" if cm[i, j] > cm.max() / 2 else "black")
    ax.set_xticks(range(len(classes))); ax.set_xticklabels(classes); ax.set_yticks(range(len(classes))); ax.set_yticklabels(classes)
    ax.set_xlabel("Prediksi"); ax.set_ylabel("Aktual"); ax.set_title("Confusion matrix Random Forest (data uji)")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig2_confusion_matrix_rf.png"), dpi=160); plt.close(fig)
    # 3. peringkat
    sn = list(sets)[0]
    sel = t_rank[(t_rank["Himpunan"] == sn) & (t_rank["Tingkat"] == "Jurusan-kampus")]
    fig, ax = plt.subplots(figsize=(8, 4))
    xx = np.arange(len(sel)); wdt = 0.27
    for j, (c, col) in enumerate([("Hit Rate@3", "#7aa6c2"), ("Hit Rate@5", "#3b6ea5"), ("NDCG@5", "#e08a3c")]):
        ax.bar(xx + (j - 1) * wdt, sel[c], wdt, label=c, color=col)
    ax.set_xticks(xx); ax.set_xticklabels([m.replace("Hibrida ", "Hibrida\n").replace(" (", "\n(") for m in sel["Metode"]], fontsize=8)
    ax.set_title("Kualitas peringkat jurusan-kampus (data uji, m=3)"); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig3_kualitas_peringkat.png"), dpi=160); plt.close(fig)
    # 4. kepentingan fitur
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ti = t_imp.iloc[::-1]
    ax.barh(ti["Kelompok fitur"], ti["Penurunan macro-F1 (permutasi)"], xerr=ti["sd permutasi"], color="#3b6ea5", capsize=2)
    ax.set_xlabel("Penurunan macro-F1 saat kelompok fitur diacak"); ax.set_title("Kepentingan kelompok fitur (permutasi, data uji)")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig4_kepentingan_fitur.png"), dpi=160); plt.close(fig)

    pd.set_option("display.width", 220, "display.max_columns", 30, "display.float_format", "{:.4f}".format)
    for nm, t in [("S1 CV", t_cv), ("S1 UJI", t_te.drop(columns=["Hiperparameter terpilih"])), ("PERINGKAT FRIEDMAN", ranks), ("S2 ABLASI", ab), ("AHP", t_ahp),
                  ("S3 PERINGKAT", t_rank), ("S3 CI", t_ci), ("S3 SENS", t_sens), ("S3 SUBGRUP", t_sub), ("S6 FITUR", t_imp)]:
        print(f"\n===== {nm} =====\n{t.to_string(index=False)}")


if __name__ == "__main__":
    main()
