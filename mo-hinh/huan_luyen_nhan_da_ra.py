"""Hoc lai voi nhan Dong Ngac da doi chieu bai bao goc, cham bang nhan da ra (bang o muc 2 cua README).
Chay: python huan_luyen_nhan_da_ra.py      (can: pandas scikit-learn)
Du lieu va mo hinh lay tu huan_luyen.py. Dung mua cua chinh ngay do, nen chua phai du bao truoc."""
from huan_luyen import nguon, nhan, thu

ro = nhan.nhan_moi.notna()                           # o trong = khong ro, loai khoi hoc va cham
y = nhan[ro]
thu_nghiem = y.nhan_moi[y.index.year >= 2025]
print(f"Cham tren 2025-2026 bang nhan da ra: {int(thu_nghiem.sum())} ngay ngap / {len(thu_nghiem)} ngay, doan bua thi PR-AUC khoang {thu_nghiem.mean():.3f}")
for ten, x in nguon.items():
    for m in ("Hoi quy logistic", "ExtraTrees"):
        for lab in ("nhan_cu", "nhan_moi"):
            print(f"mua {ten:6s}{m:17s}hoc {lab:9s}| {thu(x[ro], y[lab], y.nhan_moi, m)}")
