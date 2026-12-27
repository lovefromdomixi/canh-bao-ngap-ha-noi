"""Du doan nguy co ngap phuong Dong Ngac tu ban du bao mua GFS phat hanh 19h (gio VN) toi hom truoc.
  python du_doan.py               du doan cho ngay sap toi (theo ban GFS moi nhat da co)
  python du_doan.py 2025-10-07    chay lai mot hay nhieu ngay da qua (mo hinh khong duoc hoc nam cua ngay do)
Can: pip install pandas scikit-learn requests eccodes.  Hai file csv phai nam cung thu muc."""
import sys, warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path
import eccodes, pandas as pd, requests
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
here = Path(__file__).parent
KHO = "https://noaa-gfs-bdp-pds.s3.amazonaws.com/"

def tai_gfs(ngay):
    """Trung binh va lon nhat trong o vuong 1 do quanh Ha Noi, tu ban GFS 12Z cua ngay hom truoc."""
    truoc = ngay - timedelta(days=1)
    kq = {}
    for gio in (12, 18, 24, 30):
        url = f"{KHO}gfs.{truoc:%Y%m%d}/12/atmos/gfs.t12z.pgrb2.0p25.f{gio:03d}"
        r = requests.get(url + ".idx", timeout=60)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        dong = r.text.splitlines()
        can = {f"apcp{gio}": f":APCP:surface:{gio-6}-{gio} hour acc"}
        if gio == 18:
            can |= {"cape": ":CAPE:surface:", "pwat": ":PWAT:entire atmosphere"}
        for ten, khoa in can.items():
            i = next(i for i, s in enumerate(dong) if khoa in s)
            dau = dong[i].split(":")[1]
            cuoi = int(dong[i + 1].split(":")[1]) - 1 if i + 1 < len(dong) else ""
            r = requests.get(url, headers={"Range": f"bytes={dau}-{cuoi}"}, timeout=120)
            r.raise_for_status()
            g = eccodes.codes_new_from_message(r.content)
            v = eccodes.codes_get_values(g).reshape(721, 1440)[274:279, 421:426]   # 21.5-20.5 N, 105.25-106.25 E
            eccodes.codes_release(g)
            kq[ten + "_mean"], kq[ten + "_max"] = float(v.mean()), float(v.max())
    return kq

def dac_trung(f):
    x = pd.DataFrame({"mua_he": f.index.month.isin(range(5, 10)).astype(int), "cape": f.cape_mean, "pwat": f.pwat_mean}, index=f.index)
    for s in ("mean", "max"):
        a = f[[f"apcp{k}_{s}" for k in (12, 18, 24, 30)]]
        x[f"tong_{s}"], x[f"max6h_{s}"] = a.sum(axis=1), a.max(axis=1)
    return x

def hoc(x, y):
    return make_pipeline(StandardScaler(), LogisticRegression(C=0.05, max_iter=3000)).fit(x, y)

gfs = pd.read_csv(here / "mua_du_bao_gfs.csv", index_col="date_local", parse_dates=True)
nhan = pd.read_csv(here / "nhan_dong_ngac_da_ra.csv", index_col="ngay", parse_dates=True).nhan_moi
X = dac_trung(gfs)
y = pd.Series(0.0, X.index)
y.update(nhan[nhan.index.isin(y.index)])
bo = nhan.index[nhan.isna()]                      # ngay khong ro: khong dung de hoc
hoc_duoc = ~X.index.isin(bo)

def du_doan(ngay, x):
    k = hoc_duoc & (X.index.year != ngay.year)
    m = hoc(X[k], y[k])
    p = m.predict_proba(x)[0, 1]
    return p, float((m.predict_proba(X[k])[:, 1] < p).mean() * 100)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        ngays = [pd.Timestamp(a) for a in sys.argv[1:]]
    else:
        nay = pd.Timestamp(datetime.now(timezone(timedelta(hours=7))).date())
        ngays = [nay + timedelta(days=1)]
    for ngay in ngays:
        if ngay in gfs.index:
            f = gfs.loc[[ngay]]
        else:
            t = tai_gfs(ngay)
            if t is None and len(sys.argv) == 1:  # ban toi nay chua co -> du doan cho hom nay
                ngay -= timedelta(days=1)
                t = tai_gfs(ngay)
            if t is None:
                print(f"{ngay:%d/%m/%Y}: chua co ban GFS cho ngay nay (thuong co khoang 23h dem hom truoc)")
                continue
            f = pd.DataFrame([t], index=[ngay])
        x = dac_trung(f)
        p, hang = du_doan(ngay, x)
        that = ""
        if ngay in bo:
            that = " | thuc te: khong ro"
        elif ngay in nhan.index:
            that = " | thuc te: " + ("CO NGAP" if nhan[ngay] == 1 else "khong ngap")
        elif ngay in gfs.index:
            that = " | thuc te: khong thay bao ghi ngap"
        mua = " (ngoai mua mua, mo hinh chua hoc thang nay)" if not 3 <= ngay.month <= 10 else ""
        print(f"{ngay:%d/%m/%Y}: GFS bao mua {x.tong_mean.iloc[0]:5.1f} mm | nguy co cao hon {hang:5.1f}% so ngay da hoc -> {'CANH BAO' if hang >= 95 else 'khong canh bao'}{that}{mua}")
