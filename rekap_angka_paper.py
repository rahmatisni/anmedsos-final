#!/usr/bin/env python3
"""Rekap angka paper dari data anmedsos-final yang tidak tersimpan di tabel keluaran analisis.py.

Pemakaian: python3 rekap_angka_paper.py   ->  outputs/tables/rekap_angka_paper.csv
"""
import json, math, sys, importlib.util
from pathlib import Path
import pandas as pd
from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parent
sys.argv = [sys.argv[0]]
spec = importlib.util.spec_from_file_location("analisis", ROOT / "analisis.py")
an = importlib.util.module_from_spec(spec); spec.loader.exec_module(an)
cfg = json.load(open(ROOT / "config.json", encoding="utf-8-sig")); an.CFG.update(cfg); an.A.update(cfg["analisis"])
D = lambda p: ROOT / p
rows = []
def catat(bagian, indikator, nilai, sumber): rows.append(dict(bagian_paper=bagian, indikator=indikator, nilai=nilai, sumber=sumber))
def wilson(k, n, z=1.959963984540054):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (c - h), 1), round(100 * (c + h), 1)

SF = "data/processed/sentimen_final.csv"
s = pd.read_csv(D(SF), dtype={"post_id": str}); t = pd.to_datetime(s.created_at, utc=True)
catat("IV.A", "unggahan bersih", len(s), SF)
catat("IV.A", "balasan", int(s.reply_to_post_id.notna().sum()), SF)
catat("IV.A", "tanggal paling awal", str(t.min().date()), SF)
catat("IV.A", "tanggal paling akhir", str(t.max().date()), SF)
catat("IV.A", "unggahan tahun 2025", int((t.dt.year == 2025).sum()), SF)
catat("IV.A", "unggahan Oktober-November 2026", int((t >= "2026-10-01").sum()), SF)
log = pd.read_csv(D("data/raw/log_crawling.csv")); kk = log.groupby("kata_kunci")["jumlah"].sum()
catat("III.B", "jumlah kata kunci", int(kk.size), "data/raw/log_crawling.csv")
catat("III.B", "waktu crawling (UTC)", f"{log.waktu.min()} s.d. {log.waktu.max()}", "data/raw/log_crawling.csv")
catat("IV.A", "kata kunci mencapai batas 1.000", int((kk >= 1000).sum()), "data/raw/log_crawling.csv")
catat("IV.A", "kata kunci tanpa hasil", "; ".join(kk[kk == 0].index), "data/raw/log_crawling.csv")
ex = pd.read_csv(D("data/interim/unggahan_akun_dikecualikan.csv"))
catat("III.B", "unggahan akun dikecualikan", len(ex), "data/interim/unggahan_akun_dikecualikan.csv")
for a in ["meta.ai", "official.jmnusantara", "official.jmmetropolitan", "official.jsb_", "jasamarga_semarangsolo"]:
    x = s[s.username == a]
    catat("Keterbatasan", f"akun {a}: unggahan / relevan", f"{len(x)} / {int(x.relevan.sum())}", SF)

A = pd.read_excel(D("data/anotasi/anotasi_A.xlsx"), dtype={"post_id": str}); B = pd.read_excel(D("data/anotasi/anotasi_B.xlsx"), dtype={"post_id": str})
m = A.merge(B, on="post_id", suffixes=("_A", "_B")); SA = "data/anotasi/anotasi_A.xlsx + anotasi_B.xlsx"
catat("IV.B", "relevansi: n / kesepakatan (%) / kappa", f"{len(m)} / {100*(m.relevan_A==m.relevan_B).mean():.1f} / {cohen_kappa_score(m.relevan_A, m.relevan_B):.3f}", SA)
k = m[(m.relevan_A == 1) & (m.relevan_B == 1)].dropna(subset=["sentimen_A", "sentimen_B"])
catat("IV.B", "sentimen: n / kesepakatan (%) / kappa", f"{len(k)} / {100*(k.sentimen_A==k.sentimen_B).mean():.1f} / {cohen_kappa_score(k.sentimen_A, k.sentimen_B):.3f}", SA)
catat("III.C", "kolom saran_model di lembar A / B", f"{'saran_model' in A.columns} / {'saran_model' in B.columns}", SA)
pl = pd.read_excel(D("data/anotasi/perbedaan_label.xlsx"))
catat("III.C", "baris perbedaan label yang didiskusikan", len(pl), "data/anotasi/perbedaan_label.xlsx")
lab = pd.read_csv(D("data/processed/label_final.csv"))
catat("IV.B", "label akhir / relevan", f"{len(lab)} / {int(lab.relevan.sum())}", "data/processed/label_final.csv")
for c in ("negatif", "netral", "positif"):
    catat("IV.B", f"label relevan {c}", int((lab.sentimen == c).sum()), "data/processed/label_final.csv")

cvb = pd.read_csv(D("outputs/tables/cv_sentimen_indobert.csv")); cvl = pd.read_csv(D("outputs/tables/cv_sentimen_linearsvc.csv"))
mm = cvb.merge(cvl[cvl.model == "TF-IDF-LinearSVC"], on="fold", suffixes=("_bert", "_svc"))
catat("IV.C", "lipatan LinearSVC > IndoBERT (macro-F1)", f"{int((mm.macro_f1_svc > mm.macro_f1_bert).sum())} dari {len(mm)}", "outputs/tables/cv_sentimen_*.csv")
catat("IV.C", "macro-F1 per lipatan LinearSVC", "; ".join(f"{v:.3f}" for v in mm.macro_f1_svc), "outputs/tables/cv_sentimen_linearsvc.csv")
catat("IV.C", "macro-F1 per lipatan IndoBERT", "; ".join(f"{v:.3f}" for v in mm.macro_f1_bert), "outputs/tables/cv_sentimen_indobert.csv")
f = pd.read_csv(D("data/processed/folds_sentimen.csv"))
catat("IV.C", "ukuran lipatan sentimen", "; ".join(f"{i}: {n}" for i, n in f.fold.value_counts().sort_index().items()), "data/processed/folds_sentimen.csv")
rel = s[s.relevan == 1].copy()
for sl in ("manusia", "model"):
    d = rel[rel.sumber_label == sl].sentimen.value_counts(normalize=True)
    for c in ("negatif", "positif"):
        catat("IV.C", f"porsi {c} data berlabel {sl} (%)", round(100 * d.get(c, 0), 1), SF)

pc = an.PencocokAspek(cfg["aspek_layanan"]); rel["aspek"] = rel.text_clean.fillna("").map(lambda x: an.gabung(pc.cari(x)))
catat("IV.F", "relevan total / manusia / model", f"{len(rel)} / {int((rel.sumber_label=='manusia').sum())} / {int((rel.sumber_label=='model').sum())}", SF)
catat("IV.F", "relevan dengan sedikitnya satu aspek", int((rel.aspek != "").sum()), SF + " + config.json")
pas = rel[rel.aspek != ""].assign(aspek=lambda d: d.aspek.str.split("|")).explode("aspek")
catat("IV.F", "pasangan unggahan-aspek", len(pas), SF + " + config.json")
ct = pd.crosstab(pas.aspek, pas.sentimen)
for a, x in ct.iterrows():
    n = int(x.sum()); lo, hi = wilson(int(x.get("negatif", 0)), n)
    catat("IV.F", f"{a}: n / negatif (%) / IK95", f"{n} / {100*x.get('negatif',0)/n:.1f} / {lo}-{hi}", SF + " + config.json")

catat("IV.G", "relevan yang menyebut ruas", int(rel.ruas.notna().sum()), SF)
r2 = pd.read_csv(D("outputs/tables/rq2_sentimen_per_ruas.csv"))
catat("IV.G", "ruas dibandingkan (n>=30)", int(r2.dibandingkan.sum()), "outputs/tables/rq2_sentimen_per_ruas.csv")
for ruas in r2[r2.dibandingkan].sort_values("proporsi_negatif", ascending=False).ruas.head(2):
    neg = rel[rel.ruas.fillna("").str.split("|").map(lambda r: ruas in r) & (rel.sentimen == "negatif")]
    catat("IV.G", f"{ruas}: negatif / beraspek", f"{len(neg)} / {int((neg.aspek!='').sum())}", SF + " + config.json")
    for a, n in neg[neg.aspek != ""].aspek.str.split("|").explode().value_counts().items():
        catat("IV.G", f"{ruas}: negatif menyinggung {a}", int(n), SF + " + config.json")
for fname, col in [("tinjau_pemetaan_aspek", "aspek_koreksi"), ("baca_ulang_aspek_prioritas", "keluhan_layanan"), ("baca_ulang_ruas_teratas", "keluhan_layanan")]:
    x = pd.read_excel(D(f"data/anotasi/{fname}.xlsx"))
    catat("IV.E", f"{fname}: baris terisi ({col})", f"{int(x[col].notna().sum())} dari {len(x)}", f"data/anotasi/{fname}.xlsx")
out = pd.DataFrame(rows); out.to_csv(D("outputs/tables/rekap_angka_paper.csv"), index=False, encoding="utf-8")
print(out.to_string(index=False))
