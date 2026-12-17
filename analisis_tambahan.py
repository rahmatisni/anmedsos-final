"""Analisis pendukung paper (dijalankan setelah `python3 analisis.py analisis`).

Menghasilkan tabel di outputs/tables/:
  tambahan_topik_triangulasi.csv     - topik NMF x relevansi, sentimen, aspek, ruas
  tambahan_selisih_proporsi.csv      - IK 95% selisih proporsi negatif (Newcombe, skor Wilson)
  tambahan_sensitivitas_manusia.csv  - proporsi negatif per aspek, label manusia saja vs semua
  tambahan_anchoring_indobert.csv    - kesesuaian label A dan B dengan saran IndoBERT
  tambahan_bali_mandara.csv          - unggahan Bali Mandara: kata pemandangan dan aspek
  tambahan_c_model_akhir.csv         - nilai C model akhir relevansi dan sentimen
"""
import importlib.util, json, math, re, sys
import numpy as np, pandas as pd

sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("an", "analisis.py"); an = importlib.util.module_from_spec(spec); spec.loader.exec_module(an)
CFG = json.load(open("config.json", encoding="utf-8"))
T = "outputs/tables/"
Z = 1.959964

def wilson(k, n):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + Z*Z/n; c = (p + Z*Z/(2*n)) / d; h = Z*math.sqrt(p*(1-p)/n + Z*Z/(4*n*n)) / d
    return c - h, c + h

def newcombe(k1, n1, k2, n2):
    p1, p2 = k1/n1, k2/n2; l1, u1 = wilson(k1, n1); l2, u2 = wilson(k2, n2); d = p1 - p2
    return d, d - math.sqrt((p1-l1)**2 + (u2-p2)**2), d + math.sqrt((u1-p1)**2 + (p2-l2)**2)

s = pd.read_csv("data/processed/sentimen_final.csv", dtype={"post_id": str, "conversation_id": str})
rel = s[s.relevan == 1].copy()
pc = an.PencocokAspek(CFG["aspek_layanan"])
rel["aspek"] = rel.text_clean.fillna("").map(lambda t: "|".join(pc.cari(t)))
pa = rel.assign(aspek=rel.aspek.str.split("|")).explode("aspek"); pa = pa[pa.aspek != ""]
pr = rel.assign(ruas=rel.ruas.fillna("").str.split("|")).explode("ruas"); pr = pr[pr.ruas != ""]

# 1. topik
t = pd.read_csv("data/processed/topik_per_unggahan.csv", dtype={"post_id": str})[["post_id", "topik"]]
m = t.merge(s[["post_id", "relevan", "sentimen"]], on="post_id", how="left").merge(rel[["post_id", "aspek", "ruas"]], on="post_id", how="left")
kata = pd.read_csv(T + "kata_utama_topik_K6.csv").set_index("topik")["kata_utama"] if "kata_utama" in pd.read_csv(T + "kata_utama_topik_K6.csv").columns else None
rows = []
for k, g in m.groupby("topik"):
    r = g[g.relevan == 1]
    asp = r.aspek.fillna("").str.split("|").explode(); asp = asp[asp != ""].value_counts()
    ru = r.ruas.fillna("").str.split("|").explode(); ru = ru[ru != ""].value_counts()
    rows.append(dict(topik=k, kata_utama=(kata.get(k, "") if kata is not None else ""), n=len(g), n_relevan=len(r),
                     persen_relevan=round(100*len(r)/len(g), 1),
                     persen_negatif_relevan=round(100*(r.sentimen == "negatif").mean(), 1) if len(r) else np.nan,
                     persen_relevan_beraspek=round(100*(r.aspek.fillna("") != "").mean(), 1) if len(r) else np.nan,
                     aspek_teratas="; ".join(f"{a} {v}" for a, v in asp.head(3).items()),
                     ruas_teratas="; ".join(f"{a} {v}" for a, v in ru.head(3).items())))
an.simpan_tabel(pd.DataFrame(rows), "tambahan_topik_triangulasi.csv")

# 2. selisih proporsi
def hit(df, kol, nama):
    g = df[df[kol] == nama]; return int((g.sentimen == "negatif").sum()), len(g)
pas = [("aspek", "kondisi jalan", "rest area"), ("aspek", "rest area", "transaksi tol"), ("aspek", "transaksi tol", "lalu lintas"),
       ("aspek", "lalu lintas", "layanan petugas"),
       ("ruas", "Jakarta-Cikampek II Elevated (MBZ)", "JORR (Lingkar Luar Jakarta)"), ("ruas", "Jakarta-Cikampek II Elevated (MBZ)", "Jakarta-Tangerang"),
       ("ruas", "JORR (Lingkar Luar Jakarta)", "Jakarta-Tangerang"), ("ruas", "Jakarta-Tangerang", "Jakarta-Cikampek"),
       ("ruas", "JORR (Lingkar Luar Jakarta)", "Jakarta-Cikampek")]
rows = []
for kol, a, b in pas:
    df = pa if kol == "aspek" else pr
    k1, n1 = hit(df, kol, a); k2, n2 = hit(df, kol, b); d, lo, hi = newcombe(k1, n1, k2, n2)
    rows.append(dict(tingkat=kol, a=a, b=b, neg_a=k1, n_a=n1, neg_b=k2, n_b=n2, selisih_poin=round(100*d, 1),
                     ik95_bawah=round(100*lo, 1), ik95_atas=round(100*hi, 1), berbeda=bool(lo > 0 or hi < 0),
                     irisan_unggahan=len(set(df[df[kol] == a].post_id) & set(df[df[kol] == b].post_id))))
an.simpan_tabel(pd.DataFrame(rows), "tambahan_selisih_proporsi.csv")

# 3. sensitivitas label manusia
rows = []
for a, g in pa.groupby("aspek"):
    h = g[g.sumber_label == "manusia"]; kh, nh = int((h.sentimen == "negatif").sum()), len(h); ka, na = int((g.sentimen == "negatif").sum()), len(g)
    lo, hi = wilson(kh, nh)
    rows.append(dict(aspek=a, n_semua=na, persen_neg_semua=round(100*ka/na, 1), n_manusia=nh, neg_manusia=kh,
                     persen_neg_manusia=round(100*kh/nh, 1) if nh else np.nan, ik95_bawah=round(100*lo, 1), ik95_atas=round(100*hi, 1)))
an.simpan_tabel(pd.DataFrame(rows).sort_values("persen_neg_semua", ascending=False), "tambahan_sensitivitas_manusia.csv")

# 4. anchoring
A_ = pd.read_excel("data/anotasi/anotasi_A.xlsx", dtype=str); B_ = pd.read_excel("data/anotasi/anotasi_B.xlsx", dtype=str)
sar = pd.read_csv("data/anotasi/saran_model.csv", dtype={"post_id": str})[["post_id", "saran_model"]]
x = A_[["post_id", "relevan", "sentimen"]].merge(B_[["post_id", "relevan", "sentimen"]], on="post_id", suffixes=("_A", "_B")).merge(sar, on="post_id")
from sklearn.metrics import cohen_kappa_score
rows = []
both = x[(x.relevan_A == "1") & (x.relevan_B == "1")]
for nama, sub, col in [("A, relevan menurut A", x[x.relevan_A == "1"], "sentimen_A"), ("B, relevan menurut B", x[x.relevan_B == "1"], "sentimen_B"),
                       ("A, relevan menurut keduanya", both, "sentimen_A"), ("B, relevan menurut keduanya", both, "sentimen_B")]:
    sub = sub.dropna(subset=[col]); sm = sub.saran_model.str.strip().str.lower(); lab = sub[col].str.strip().str.lower()
    rows.append(dict(anotator=nama, n=len(sub), sama_dengan_saran=int((sm == lab).sum()), persen_sama=round(100*(sm == lab).mean(), 1),
                     kappa_vs_saran=round(cohen_kappa_score(lab, sm), 3)))
an.simpan_tabel(pd.DataFrame(rows), "tambahan_anchoring_indobert.csv")

# 5. Bali Mandara
pola = re.compile(r"(?<![a-z])(view|pemandangan|sunset|sunrise|pantai|laut|mangrove|indah|estetik|panorama)(?![a-z])")
b = rel[rel.ruas.fillna("").str.contains("Bali Mandara", regex=False)].copy()
b["pemandangan"] = b.text.fillna("").str.lower().map(lambda z: bool(pola.search(z)))
rows = []
for sen, g in b.groupby("sentimen"):
    rows.append(dict(sentimen=sen, n=len(g), menyebut_pemandangan=int(g.pemandangan.sum()), persen_pemandangan=round(100*g.pemandangan.mean(), 1),
                     beraspek=int((g.aspek != "").sum()), persen_beraspek=round(100*(g.aspek != "").mean(), 1)))
an.simpan_tabel(pd.DataFrame(rows), "tambahan_bali_mandara.csv")

# 6. C model akhir
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
data = pd.read_csv("data/interim/threads_bersih.csv", dtype={"post_id": str})
label = pd.read_csv("data/processed/label_final.csv", dtype={"post_id": str})
bl = data.merge(label, on="post_id"); rl = bl[bl.relevan == 1]
def grid(): return GridSearchCV(Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)), ("clf", LinearSVC(class_weight="balanced"))]),
                                {"clf__C": CFG["analisis"]["grid_c"]}, scoring="f1_macro", cv=GroupKFold(n_splits=3), n_jobs=-1)
c_rel = grid().fit(bl.text_clean.values, bl.relevan.astype(str).values, groups=bl.conversation_id.values).best_params_["clf__C"]
c_sen = grid().fit(rl.text_clean.values, rl.sentimen.values, groups=rl.conversation_id.values).best_params_["clf__C"]
cv = pd.concat([pd.read_csv(T + "cv_relevansi_linearsvc.csv"), pd.read_csv(T + "cv_sentimen_linearsvc.csv")])
cvc = cv[cv.model == "TF-IDF-LinearSVC"].groupby("tugas").C.apply(lambda z: "; ".join(map(str, z)))
an.simpan_tabel(pd.DataFrame([dict(tugas="relevansi", C_model_akhir=c_rel, C_per_lipatan=cvc.get("relevansi")),
                              dict(tugas="sentimen", C_model_akhir=c_sen, C_per_lipatan=cvc.get("sentimen"))]), "tambahan_c_model_akhir.csv")

# 7. kinerja dengan dan tanpa penyamaran nama ruas (lipatan dan lingkungan yang sama)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import f1_score
an.CFG.update(CFG); an.A.update(CFG["analisis"]); an.A["samarkan_ruas_untuk_model"] = True
def cv_f1(df, kol, ycol):
    X = np.asarray(df[kol]); y = np.asarray(df[ycol].astype(str)); g = np.asarray(df.conversation_id)
    sg = StratifiedGroupKFold(n_splits=CFG["analisis"]["n_fold"], shuffle=True, random_state=CFG["analisis"]["seed"]); f = []
    for tr, te in sg.split(X, y, g): f.append(f1_score(y[te], grid().fit(X[tr], y[tr], groups=g[tr]).predict(X[te]), average="macro"))
    return round(float(np.mean(f)), 3), round(float(np.std(f, ddof=1)), 3)
rows = []
for df, yc, tugas in [(bl, "relevan", "relevansi"), (rl, "sentimen", "sentimen")]:
    df = df.copy(); df["asli"] = df.text_clean.fillna(""); df["samar"] = df.asli.map(an.samarkan_ruas)
    for kol, nama in [("asli", "tanpa penyamaran"), ("samar", "nama ruas disamarkan")]:
        m_, s_ = cv_f1(df, kol, yc); rows.append(dict(tugas=tugas, teks=nama, macro_f1=m_, sd=s_))
an.simpan_tabel(pd.DataFrame(rows), "tambahan_uji_penyamaran_cv.csv")
