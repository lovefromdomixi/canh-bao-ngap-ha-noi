"""Huan luyen lai voi nhan Dong Ngac da doi chieu bai bao goc (nhan_dong_ngac_da_ra.csv).
Chay: python huan_luyen_nhan_da_ra.py <NCKH_datasets>/dataset_ai_from_scratch   (can: pandas scikit-learn)
Cung tap, cung cach chia nhu ban cu; chi doi nhan va nguon mua. Dung mua cua chinh ngay do, nen chua phai du bao truoc."""
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")

data, here = Path(sys.argv[1]), Path(__file__).parent
d = pd.read_csv(data / "processed/ward_daily_binary.csv")
old = json.loads((data / "models/model_metadata.json").read_text(encoding="utf-8"))["feature_columns"]
im = pd.read_csv(here / "mua_imerg_ha_noi.csv")
near = im[im.lat.isin([21.05, 21.15]) & (im.lon == 105.75)].groupby("date_utc").mm.mean()
x = pd.DataFrame({"imerg_d0": near, "imerg_max_region": im.groupby("date_utc").mm.max()})
x.index = pd.to_datetime(x.index)
x = x.asfreq("D")
x["imerg_dm1"] = x.imerg_d0.shift(1)
x["imerg_2d"] = x.imerg_d0 + x.imerg_dm1
x["imerg_prev3"] = x.imerg_d0.shift(1).rolling(3).sum()
x["imerg_reg_2dmax"] = x.imerg_max_region.rolling(2).max()
new = [f for f in old if "rain" not in f] + list(x.columns)

d = d.assign(date=pd.to_datetime(d.date_local), y_ra=d.y_ward.astype(float)).merge(x, left_on="date", right_index=True, how="left")
for ngay, v in pd.read_csv(here / "nhan_dong_ngac_da_ra.csv").set_index("ngay").nhan_moi.items():
    d.loc[d.date_local == ngay, "y_ra"] = v          # o trong = khong ro, loai khoi hoc va cham
d = d[(d.in_u_rain == 1) & d.y_ra.notna()]
te = d[d.is_holdout == 1]

def make(m):
    if m == "LogisticRegression":
        return make_pipeline(SimpleImputer(), StandardScaler(), LogisticRegression(C=0.05, max_iter=3000))
    return make_pipeline(SimpleImputer(), ExtraTreesClassifier(400, min_samples_leaf=5, random_state=42, n_jobs=-1))

def counts(y, p, t):
    q = p >= t
    return int((q & (y == 1)).sum()), int((q & (y == 0)).sum()), int((~q & (y == 1)).sum())

print("Cham tren 2025-2026 bang nhan da ra;", int(te.y_ra.sum()), "ngay ngap /", len(te), "ngay")
for rain, feats in [("ERA5 (cu)", old), ("IMERG (moi)", new)]:
    for m in ["LogisticRegression", "ExtraTrees"]:
        for lab in ["y_ward", "y_ra"]:
            tr = d[d.is_holdout == 0].reset_index(drop=True)
            y, oof = tr[lab].values, np.zeros(len(tr))
            for i, j in StratifiedGroupKFold(5, shuffle=True, random_state=42).split(tr, y, tr.storm_episode_id):
                oof[j] = make(m).fit(tr[feats].iloc[i], y[i]).predict_proba(tr[feats].iloc[j])[:, 1]
            t = max(np.unique(oof), key=lambda t: (lambda c: c[0] / max(1, sum(c)))(counts(y, oof, t)))
            p = make(m).fit(tr[feats], y).predict_proba(te[feats])[:, 1]
            a, b, c = counts(te.y_ra.values, p, t)
            print(f"{rain:12s}{m:19s}hoc {'nhan cu' if lab == 'y_ward' else 'nhan da ra':11s} PR-AUC {average_precision_score(te.y_ra, p):.3f}  bat {a}  bao sai {b}  bo lot {c}")
