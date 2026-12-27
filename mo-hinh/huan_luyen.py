"""So sanh mo hinh cu (mua ERA5) va moi (mua IMERG) tren cung nhan, cung tap kiem tra 2025-2026.
Chay: python huan_luyen.py <thu muc NCKH_datasets>/dataset_ai_from_scratch   (can: pandas scikit-learn)
Luu y: mua IMERG la mua cua chinh ngay do (07h hom nay den 07h hom sau), nen day la nhan biet, chua phai du bao truoc."""
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")

data = Path(sys.argv[1])
d = pd.read_csv(data / "processed/ward_daily_binary.csv")
old = json.loads((data / "models/model_metadata.json").read_text(encoding="utf-8"))["feature_columns"]

im = pd.read_csv(Path(__file__).parent / "mua_imerg_ha_noi.csv")
near = im[im.lat.isin([21.05, 21.15]) & (im.lon == 105.75)].groupby("date_utc").mm.mean()
x = pd.DataFrame({"imerg_d0": near, "imerg_max_region": im.groupby("date_utc").mm.max()})
x.index = pd.to_datetime(x.index)
x = x.asfreq("D")
x["imerg_dm1"] = x.imerg_d0.shift(1)
x["imerg_2d"] = x.imerg_d0 + x.imerg_dm1
x["imerg_prev3"] = x.imerg_d0.shift(1).rolling(3).sum()
x["imerg_reg_2dmax"] = x.imerg_max_region.rolling(2).max()
new = [f for f in old if "rain" not in f] + list(x.columns)

d = d.assign(date=pd.to_datetime(d.date_local)).merge(x, left_on="date", right_index=True, how="left")
d = d[d.in_u_rain == 1]
tr, te = d[d.is_holdout == 0], d[d.is_holdout == 1]
y, yt = tr.y_ward.values, te.y_ward.values

def make(name):
    if name == "LogisticRegression":
        return make_pipeline(SimpleImputer(), StandardScaler(), LogisticRegression(C=0.05, max_iter=3000))
    return make_pipeline(SimpleImputer(), ExtraTreesClassifier(400, min_samples_leaf=5, random_state=42, n_jobs=-1))

def counts(y, p, t):
    a = p >= t
    return (a & (y == 1)).sum(), (a & (y == 0)).sum(), (~a & (y == 1)).sum()

for label, cols in {"cu (ERA5)": old, "moi (IMERG)": new}.items():
    for name in ("LogisticRegression", "ExtraTrees"):
        oof = np.zeros(len(tr))
        for i, j in StratifiedGroupKFold(5, shuffle=True, random_state=42).split(tr, y, tr.storm_episode_id):
            oof[j] = make(name).fit(tr[cols].iloc[i], y[i]).predict_proba(tr[cols].iloc[j])[:, 1]
        # nguong chon tren tap huan luyen, khong nhin tap kiem tra
        t = max(np.unique(oof), key=lambda t: counts(y, oof, t)[0] / sum(counts(y, oof, t)))
        p = make(name).fit(tr[cols], y).predict_proba(te[cols])[:, 1]
        tp, fp, fn = counts(yt, p, t)
        print(f"{label:12s} {name:19s} CV PR-AUC {average_precision_score(y, oof):.3f} | kiem tra PR-AUC "
              f"{average_precision_score(yt, p):.3f} ROC {roc_auc_score(yt, p):.3f} | bat dung {tp}/{tp+fn}, bao thua {fp}")
