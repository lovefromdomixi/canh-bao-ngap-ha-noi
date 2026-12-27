"""Tai mua du bao NOAA GFS 0,25 do quanh Ha Noi, ban phat hanh 19h (gio VN) hom truoc, tu kho cong khai cua NOAA.
Chay: python tai_mua_gfs.py 2021-04-01 2021-04-30     -> mua_du_bao_moi.csv     (can: pandas requests eccodes)
Cot: apcp12/18/24/30 = mua 6 gio (01-07h, 07-13h, 13-19h, 19h-01h gio VN), cape, pwat;
     _pt = o giua, _mean / _max = trung binh / lon nhat trong o vuong 1 do."""
import sys
from concurrent.futures import ThreadPoolExecutor
import eccodes, pandas as pd, requests

KHO = "https://noaa-gfs-bdp-pds.s3.amazonaws.com/"

def mot_ngay(ngay):
    truoc, dong_kq = ngay - pd.Timedelta(days=1), {"date_local": ngay.date()}
    for gio in (12, 18, 24, 30):
        url = f"{KHO}gfs.{truoc:%Y%m%d}/12/atmos/gfs.t12z.pgrb2.0p25.f{gio:03d}"
        r = requests.get(url + ".idx", timeout=60)
        if r.status_code == 404:
            return dong_kq                           # kho khong co ban nay, de trong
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
            for duoi, so in (("pt", v[2, 2]), ("mean", v.mean()), ("max", v.max())):
                dong_kq[f"{ten}_{duoi}"] = round(float(so), 2)
    return dong_kq

with ThreadPoolExecutor(8) as p:
    kq = pd.DataFrame(p.map(mot_ngay, pd.date_range(sys.argv[1], sys.argv[2])))
kq.to_csv("mua_du_bao_moi.csv", index=False)
print(len(kq), "ngay -> mua_du_bao_moi.csv")
