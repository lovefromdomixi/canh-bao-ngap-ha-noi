"""In du bao mua GFS moi nhat quanh Ha Noi, tung khung 6 gio, tu bay gio den het ngay mai.
Chay luc nao cung duoc:  python xem_mua.py      Can: pip install requests eccodes"""
from datetime import datetime, timedelta, timezone
import eccodes, requests

KHO = "https://noaa-gfs-bdp-pds.s3.amazonaws.com/"
VN = timezone(timedelta(hours=7))

def link(ban, gio):
    return f"{KHO}gfs.{ban:%Y%m%d}/{ban:%H}/atmos/gfs.t{ban:%H}z.pgrb2.0p25.f{gio:03d}"

def ban_moi_nhat():
    t = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    t -= timedelta(hours=t.hour % 6)
    for _ in range(8):
        if requests.head(link(t, 60) + ".idx", timeout=60).status_code == 200:
            return t
        t -= timedelta(hours=6)
    raise SystemExit("Khong tim thay ban GFS nao trong 2 ngay qua, kiem tra mang.")

def mua(ban, gio):
    r = requests.get(link(ban, gio) + ".idx", timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    dong = r.text.splitlines()
    i = next(i for i, s in enumerate(dong) if f":APCP:surface:{gio-6}-{gio} hour acc" in s)
    dau = dong[i].split(":")[1]
    cuoi = int(dong[i + 1].split(":")[1]) - 1 if i + 1 < len(dong) else ""
    r = requests.get(link(ban, gio), headers={"Range": f"bytes={dau}-{cuoi}"}, timeout=120)
    r.raise_for_status()
    g = eccodes.codes_new_from_message(r.content)
    v = eccodes.codes_get_values(g).reshape(721, 1440)[274:279, 421:426]   # o vuong 1 do quanh Ha Noi
    eccodes.codes_release(g)
    return v.mean(), v.max()

def chay():
    ban = ban_moi_nhat()
    nay = datetime.now(VN)
    het = (nay + timedelta(days=2)).replace(hour=0, minute=0, second=0, microsecond=0)
    print(f"Ban GFS phat hanh {ban.astimezone(VN):%Hh %d/%m/%Y} (gio VN)")
    for gio in range(6, 61, 6):
        b = (ban + timedelta(hours=gio)).astimezone(VN)
        a = b - timedelta(hours=6)
        if b <= nay or a >= het:
            continue
        kq = mua(ban, gio)
        if kq is None:
            print(f"{a:%d/%m %Hh} -> {b:%d/%m %Hh}: chua co du lieu tren kho NOAA (404)")
            continue
        tb, lon = kq
        print(f"{a:%d/%m %Hh} -> {b:%d/%m %Hh}: trung binh {tb:5.1f} mm, noi nhieu nhat {lon:5.1f} mm")

if __name__ == "__main__":
    chay()
