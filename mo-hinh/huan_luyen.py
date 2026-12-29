"""So mua ECMWF IFS voi mua ve tinh IMERG khi nhan biet ngap Dong Ngac, hoc va cham bang nhan cu.
Chay: python huan_luyen.py      (can: pandas scikit-learn)
Hoc 2021-2024, kiem tra 2025-2026, chi cac thang 3-10. Mua la mua cua chinh ngay do, nen day la nhan biet, chua phai du bao truoc."""
import warnings
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")

here = Path(__file__).parent
ngay = pd.read_csv(here / "mua_du_bao_gfs.csv", parse_dates=["date_local"]).date_local      # cac ngay thang 3-10, tu 4/2021 den 10/2026
nhan = pd.read_csv(here / "nhan_dong_ngac_da_ra.csv", index_col="ngay", parse_dates=True)[["nhan_cu", "nhan_moi"]]
nhan = nhan.reindex(ngay, fill_value=0)              # ngay khong co trong file = khong thay bao ghi ngap; o trong van la khong ro

h = pd.read_csv(here / "thoi_tiet_ifs_ha_noi.csv", index_col="gio_vn", parse_dates=True)
r = h.pop("precipitation_mm")
khac = h.rolling(6).mean().assign(ap_giam_24h=h.pressure_msl_hpa.diff(24))              # so lieu khong phai mua, trung binh 6 gio cuoi ngay
khac = khac[khac.index.hour == 23]
khac.index = khac.index.normalize()

def mua(d0):
    """Mua trong ngay, hom truoc, 2 ngay gop lai, 3 ngay truoc do."""
    return pd.DataFrame({"d0": d0, "dm1": d0.shift(1), "2d": d0 + d0.shift(1), "prev3": d0.shift(1).rolling(3).sum()})

im = pd.read_csv(here / "mua_imerg_ha_noi.csv", parse_dates=["date_utc"])
near = im[im.lat.isin([21.05, 21.15]) & (im.lon == 105.75)].groupby("date_utc").mm.mean()
region = im.groupby("date_utc").mm.max()
nguon = {"IFS": mua(r.resample("D").sum()).assign(max_1h=r.resample("D").max(), max_3h=r.rolling(3).sum().resample("D").max()),
         "IMERG": mua(near).assign(max_region=region, reg_2dmax=region.rolling(2).max())}
nguon = {ten: khac.join(x).reindex(ngay).assign(mua_he=ngay.dt.month.isin(range(5, 10)).astype(int).values) for ten, x in nguon.items()}

def make(m):
    if m == "Hoi quy logistic":
        return make_pipeline(StandardScaler(), LogisticRegression(C=0.05, max_iter=3000))
    return ExtraTreesClassifier(400, min_samples_leaf=5, random_state=42, n_jobs=-1)

def thu(x, y_hoc, y_cham, m):
    """Hoc 2021-2024, cham 2025-2026. Canh bao khi nguy co cao hon it nhat 95% so ngay da hoc (nguy co cua moi nam do mo hinh khong hoc nam do tinh)."""
    cu, moi = x.index.year <= 2024, x.index.year >= 2025
    o = pd.Series(0.0, x.index[cu])
    for n in range(2021, 2025):
        k = x.index.year == n
        o[k[cu]] = make(m).fit(x[cu & ~k], y_hoc[cu & ~k]).predict_proba(x[k])[:, 1]
    p = make(m).fit(x[cu], y_hoc[cu]).predict_proba(x[moi])[:, 1]
    q, y = np.array([(o < v).mean() for v in p]) >= 0.95, y_cham[moi].values
    return f"PR-AUC {average_precision_score(y, p):.3f} | bat dung {int((q & (y == 1)).sum())}/{int(y.sum())}, bao sai {int((q & (y == 0)).sum())}"

if __name__ == "__main__":
    y = nhan.nhan_cu
    print("Nhan cu:", int(y[y.index.year >= 2025].sum()), "ngay ngap /", int((y.index.year >= 2025).sum()), "ngay cua 2025-2026")
    for ten, x in nguon.items():
        for m in ("Hoi quy logistic", "ExtraTrees"):
            print(f"mua {ten:6s}{m:17s}| {thu(x, y, y, m)}")
