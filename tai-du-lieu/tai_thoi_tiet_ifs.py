"""Tai thoi tiet theo gio ECMWF IFS 9 km quanh Dong Ngac (trung binh 3 o luoi) tu kho cong khai cua Open-Meteo, khong can tai khoan.
Chay: python tai_thoi_tiet_ifs.py 2021-03-01 2026-10-31     -> thoi_tiet_ifs_moi.csv     (can: pip install pandas omfiles s3fs)
gio_vn la gio VN; precipitation_mm la mua cua 1 gio ngay truoc do; gio chua toi (neu co) la so du bao.
Du lieu cua Open-Meteo.com, giay phep CC BY 4.0."""
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, s3fs
from omfiles import OmFileReader

KHO = "openmeteo/data/ecmwf_ifs/"
O_LUOI = (1935660, 1939597, 1939598)              # (21.125, 105.732), (21.054, 105.716), (21.054, 105.807)
BIEN = {"precipitation": 1, "temperature_2m": 1, "dew_point_2m": 1, "pressure_msl": 1, "soil_moisture_0_to_7cm": 3, "soil_moisture_7_to_28cm": 3}
fs = s3fs.S3FileSystem(anon=True, default_block_size=65536, default_cache_type="none")

def mot_file(duong_dan):
    """Moi file la mot nam (year_2021) hoac mot doan 504 gio tinh tu 1/1/1970 (chunk_900), gio UTC."""
    ten = duong_dan.split("/")[-1][:-3]
    f = OmFileReader.from_fsspec(fs, duong_dan)
    a = np.stack([f[0, o:o + 1, 0:f.shape[2]].ravel() for o in O_LUOI], axis=1)
    dau = pd.Timestamp(f"{ten[5:]}-01-01") if ten.startswith("year") else pd.Timestamp(0) + pd.Timedelta(hours=504 * int(ten[6:]))
    return pd.DataFrame(a, index=pd.date_range(dau, periods=len(a), freq="h"))

def can_tai(duong_dan):
    loai, so = duong_dan.split("/")[-1][:-3].split("_")
    if loai == "year":
        return dau.year <= int(so) <= cuoi.year
    return loai == "chunk" and dau < pd.Timestamp(0) + pd.Timedelta(hours=504 * (int(so) + 1)) and pd.Timestamp(0) + pd.Timedelta(hours=504 * int(so)) < cuoi

dau, cuoi = pd.Timestamp(sys.argv[1]) - pd.Timedelta(hours=7), pd.Timestamp(sys.argv[2]) + pd.Timedelta(hours=17)     # sang gio UTC
x = {}
with ThreadPoolExecutor(16) as p:
    for bien, le in BIEN.items():
        t = pd.concat(p.map(mot_file, filter(can_tai, fs.ls(KHO + bien)))).dropna().sort_index()    # cho giap hai file co gio de trong
        t = t[~t.index.duplicated()]
        x[bien] = t[(t.index >= dau) & (t.index < cuoi)].round(le)

mu = lambda t: 17.625 * t / (243.04 + t)            # cong thuc Magnus, tinh do am tu nhiet do va diem suong
do_am = 100 * np.exp(mu(x["dew_point_2m"]) - mu(x["temperature_2m"]))
kq = pd.DataFrame({"precipitation_mm": x["precipitation"].mean(axis=1).round(3),
                   "relative_humidity_2m_pct": do_am.clip(upper=100).mean(axis=1).round(1),
                   "dew_point_2m_c": x["dew_point_2m"].mean(axis=1).round(2),
                   "temperature_2m_c": x["temperature_2m"].mean(axis=1).round(2),
                   "pressure_msl_hpa": (x["pressure_msl"].mean(axis=1) / 100).round(2),
                   "soil_moisture_0_7cm": x["soil_moisture_0_to_7cm"].mean(axis=1).round(4),
                   "soil_moisture_7_28cm": x["soil_moisture_7_to_28cm"].mean(axis=1).round(4)})
kq.index = (kq.index + pd.Timedelta(hours=7)).rename("gio_vn")
kq.to_csv("thoi_tiet_ifs_moi.csv")
print(len(kq), "gio -> thoi_tiet_ifs_moi.csv")
