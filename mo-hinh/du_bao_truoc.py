"""Thu du bao truoc: chi dung so lieu co truoc ngay ngap, tren MOI ngay thang 3-10 tu 4/2021 den 10/2026.
Chay: python du_bao_truoc.py <NCKH_datasets>/dataset_ai_from_scratch   (can: pandas scikit-learn)
Hoc 2021-2024, thu 2025-2026. mua_du_bao_gfs.csv: ban GFS phat hanh 19h (gio VN) hom truoc, mua 6 gio mot, tu 01h den 01h hom sau.
Luu y: ERA5 that ra cham khoang 5 ngay; khi chay that phai thay bang so lieu cap nhat nhanh hon."""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")

data, here = Path(sys.argv[1]), Path(__file__).parent
cols = ["relative_humidity_2m_pct", "dew_point_2m_c", "temperature_2m_c", "surface_pressure_hpa", "soil_moisture_0_7cm", "soil_moisture_7_28cm"]
h = pd.read_csv(data / "raw/meteo_hydro/openmeteo_hourly.csv", usecols=["timestamp_local", "precipitation_mm"] + cols)
h["t"] = pd.to_datetime(h.timestamp_local.str[:19])
h = h.drop(columns="timestamp_local").groupby("t").mean().asfreq("h")

def era5(cut, shift=0):
    """Moi so lieu truoc gio `cut` cua ngay D (cut=0: het ngay hom truoc)."""
    r, o = h.precipitation_mm, pd.DataFrame(index=h.index)
    for n in (6, 24, 72, 168):
        o[f"mua_{n}h"] = r.rolling(n).sum()
    o["mua_1h_max24"] = r.rolling(24).max()
    for c in cols:
        o[c] = h[c].rolling(6).mean()
    o["ap_giam_24h"] = h.surface_pressure_hpa - h.surface_pressure_hpa.shift(24)
    o = o[o.index.hour == (cut - 1) % 24]
    o.index = (o.index + pd.Timedelta(hours=1)).normalize()
    return o.shift(-shift)

im = pd.read_csv(here / "mua_imerg_ha_noi.csv")
g = pd.DataFrame({"gan": im[im.lat.isin([21.05, 21.15]) & (im.lon == 105.75)].groupby("date_utc").mm.mean(), "max": im.groupby("date_utc").mm.max()})
g.index = pd.to_datetime(g.index)
g = g.asfreq("D")

def imerg(lag):
    """lag=2: ket thuc 07h hom truoc; lag=1: ket thuc 07h ngay D; lag=0: ca ngay D."""
    s = g.shift(lag)
    return pd.DataFrame({"im_gan": s.gan, "im_max": s["max"], "im_3d": s.gan.rolling(3).sum(), "im_7d": s.gan.rolling(7).sum()})

f = pd.read_csv(here / "mua_du_bao_gfs.csv", index_col="date_local", parse_dates=True)
gfs = pd.DataFrame({"gfs_cape": f.cape_mean, "gfs_pwat": f.pwat_mean})
for s in ("mean", "max"):
    a = f[[f"apcp{k}_{s}" for k in (12, 18, 24, 30)]]
    gfs[f"gfs_tong_{s}"], gfs[f"gfs_6h_{s}"] = a.sum(axis=1), a.max(axis=1)
mua_he = pd.DataFrame({"mua_he": f.index.month.isin(range(5, 10)).astype(int)}, index=f.index)

y = pd.read_csv(data / "processed/ward_daily_binary.csv", index_col="date_local", parse_dates=True).y_ward.astype(float)
for ngay, v in pd.read_csv(here / "nhan_dong_ngac_da_ra.csv", index_col="ngay", parse_dates=True).nhan_moi.items():
    y[ngay] = v
y = y.reindex(f.index).dropna()
year = y.index.year

arms = {"So lieu den 24h hom truoc": [era5(0), imerg(2)],
        "  + du bao mua GFS": [era5(0), imerg(2), gfs],
        "So lieu den 7h sang": [era5(7), imerg(1)],
        "  + du bao mua GFS (7h)": [era5(7), imerg(1), gfs],
        "Doi chieu: so lieu ca ngay ngap": [era5(0, shift=1), imerg(0)]}

def make(m):
    if m == "LR":
        return make_pipeline(StandardScaler(), LogisticRegression(C=0.05, max_iter=3000))
    return ExtraTreesClassifier(400, min_samples_leaf=5, random_state=42, n_jobs=-1)

def by_year(X, y, m):
    o = pd.Series(0.0, y.index)
    for n in set(y.index.year):
        k = y.index.year == n
        o[k] = make(m).fit(X[~k], y[~k]).predict_proba(X[k])[:, 1]
    return o

def counts(y, p, t):
    q = p >= t
    return int((q & (y == 1)).sum()), int((q & (y == 0)).sum()), int((~q & (y == 1)).sum())

old, new = year <= 2024, year >= 2025
print(f"{len(y)} ngay, {int(y.sum())} ngay ngap; tap thu 2025-2026: {new.sum()} ngay, {int(y[new].sum())} ngay ngap")
print(f"Khong hoc, chi xep hang theo tong mua GFS: PR-AUC {average_precision_score(y, gfs.gfs_tong_mean[y.index]):.3f}")
for name, parts in arms.items():
    X = pd.concat([mua_he] + [p.add_suffix(f"_{i}") for i, p in enumerate(parts)], axis=1, sort=True).reindex(y.index)
    for m in ("LR", "ET"):
        o = by_year(X[old], y[old], m)
        t = max(o.unique(), key=lambda t: (lambda c: c[0] / max(1, sum(c)))(counts(y[old], o, t)))
        p = make(m).fit(X[old], y[old]).predict_proba(X[new])[:, 1]
        a, b, c = counts(y[new].values, p, t)
        full = by_year(X, y, m)
        warn = full.groupby(year).rank(ascending=False) <= pd.Series(1, y.index).groupby(year).transform("size") * 0.05
        print(f"{name:33s}{m} | 2025-26: PR-AUC {average_precision_score(y[new], p):.3f} bat {a} bao sai {b} bo lot {c} | luan phien 6 nam: PR-AUC {average_precision_score(y, full):.3f} ROC {roc_auc_score(y, full):.3f}, canh bao 5% so ngay thi bat {int((warn & (y == 1)).sum())}/{int(y.sum())}")
