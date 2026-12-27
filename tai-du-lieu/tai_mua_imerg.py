"""Tai mua ve tinh NASA IMERG theo ngay quanh Ha Noi (16 o 0,1 do) tu kho cong khai cua NASA POWER, khong can tai khoan.
Chay: python tai_mua_imerg.py 2018-01-01 2026-12-24     -> mua_imerg_moi.csv     (can: numpy requests numcodecs)
Ngay tinh theo UTC, tuc tu 07h sang ngay do den 07h sang hom sau gio VN."""
import csv, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import numpy as np, requests
from numcodecs import Blosc

KHO = "https://nasa-power.s3.amazonaws.com/imerg/spatial/power_imerg_daily_spatial_utc.zarr/IMERG_PRECTOT/"
VI_DO, KINH_DO = (20.85, 20.95, 21.05, 21.15), (105.65, 105.75, 105.85, 105.95)

def mot_ngay(d):
    r = requests.get(f"{KHO}{(d - date(1998, 1, 1)).days}.1.1", timeout=120)
    if r.status_code in (403, 404):
        return []                                    # chua co so lieu ngay nay
    r.raise_for_status()
    a = np.frombuffer(Blosc().decode(r.content), "<f4").reshape(900, 1800) / 100 + 1000
    return [(d, la, lo, round(float(a[round((la + 89.95) * 10) - 900, round((lo + 179.95) * 10) - 1800]), 2))
            for la in VI_DO for lo in KINH_DO]

dau, cuoi = map(date.fromisoformat, sys.argv[1:3])
ngays = [dau + timedelta(days=i) for i in range((cuoi - dau).days + 1)]
with ThreadPoolExecutor(8) as p, open("mua_imerg_moi.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["date_utc", "lat", "lon", "mm"])
    n = 0
    for dong in p.map(mot_ngay, ngays):
        w.writerows(dong)
        n += bool(dong)
print(f"{n}/{len(ngays)} ngay co so lieu -> mua_imerg_moi.csv")
