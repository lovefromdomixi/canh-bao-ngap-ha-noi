"""Thu mo hinh theo tung diem ngap toan Ha Noi (44 diem x 50 tran) tu nhan_diem_x_tran.csv.
Chay: python thu_diem_ngap.py      (can: pandas scikit-learn)
Chi dung cac tran co danh sach diem ngap day du. Ket qua KHONG dat, giu lai de tham khao."""
import warnings
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")

d = pd.read_csv(Path(__file__).parent / "nhan_diem_x_tran.csv")
u = d[(d.completeness != "partial") & d.label.notna()].copy()
u["label"] = u.label.astype(int)
print(f"{u.storm.nunique()} tran dung duoc, {len(u)} nhan, {u.label.sum()} nhan ngap")

era5 = ["era5_1h", "era5_3h", "era5_24h", "era5_prev3d"]
imerg = ["imerg_day_max", "imerg_2day_max", "imerg_prev3d"]
u[era5 + imerg] = np.log1p(u[era5 + imerg].clip(lower=0))
arms = {"chi tan suat ngap cua diem": ["freq"], "mua ERA5": era5, "mua IMERG": imerg,
        "ERA5 + tan suat": era5 + ["freq"], "IMERG + tan suat": imerg + ["freq"]}

def freq(tr, x):
    """Ti le tran ma diem do tung ngap trong tap hoc, keo ve trung binh khi it so lieu."""
    b, n = tr.label.mean(), tr.groupby("point_id").label.agg(["sum", "count"])
    return [(n["sum"].get(i, 0) + 3 * b) / (n["count"].get(i, 0) + 3) for i in x.point_id]

def fit_predict(tr, te, cols):
    tr, te = tr.copy(), te.copy()
    te["freq"], tr["freq"] = freq(tr, te), 0.0
    for s in tr.storm.unique():                      # tan suat cua dong hoc khong tinh chinh tran do
        m = tr.storm == s
        tr.loc[m, "freq"] = freq(tr[~m], tr[m])
    m = make_pipeline(StandardScaler(), LogisticRegression(C=0.3, max_iter=2000)).fit(tr[cols], tr.label)
    return m.predict_proba(te[cols])[:, 1]

cu, moi = u[u.start < "2026-01-01"], u[u.start >= "2026-01-01"]
print(f"ti le nhan ngap: {u.label.mean():.3f} (ca tap), {moi.label.mean():.3f} (nam 2026)")
for ten, cols in arms.items():
    p = np.zeros(len(u))
    for s in u.storm.unique():
        k = (u.storm == s).values
        p[k] = fit_predict(u[~k], u[k], cols)
    q = fit_predict(cu, moi, cols)
    print(f"{ten:28s} bo tung tran: PR-AUC {average_precision_score(u.label, p):.3f} ROC {roc_auc_score(u.label, p):.3f}"
          f" | hoc den 2025, thu 2026: PR-AUC {average_precision_score(moi.label, q):.3f} ROC {roc_auc_score(moi.label, q):.3f}")
