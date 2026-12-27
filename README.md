# Thử nghiệm cảnh báo ngập Hà Nội (Đông Ngạc, Xuân Đỉnh)

Dự án cá nhân để thử nâng cấp phần cảnh báo ngập của một dự án có sẵn (bộ dữ liệu `NCKH_datasets`, phường Đông Ngạc): rà lại nhãn ngập với bài báo gốc, thay nguồn mưa, và thử dự báo từ tối hôm trước.

> **Chưa dùng để cảnh báo thật được.** Khi chạy lại hai mùa mưa 2025-2026, chương trình dự đoán chỉ báo trúng 4 trên 9 ngày ngập và báo sai 32 lần. Khi có mưa lớn, hãy theo dõi thông báo chính thức của thành phố.

## Chạy thử

Cần Python 3.10 trở lên và có mạng.

```
pip install -r requirements.txt
cd mo-hinh
python xem_mua.py                 # mưa dự báo quanh Hà Nội từ giờ đến hết ngày mai
python du_doan.py                 # nguy cơ ngập Đông Ngạc cho ngày sắp tới
python du_doan.py 2025-10-07      # chạy lại một ngày đã qua
```

`du_doan.py` cảnh báo khi nguy cơ của ngày đó cao hơn ít nhất 95% số ngày đã học. Khi chạy lại một ngày cũ, mô hình không được học năm của ngày đó. Mô hình chỉ học các tháng 3 đến 10.

Các script đã chạy được trên Linux với Python 3.13, chưa thử trên Windows.

## Trong repo có gì

| Đường dẫn | Nội dung |
|---|---|
| `mo-hinh/` | Thư mục chứa script mô hình/dự đoán và bộ dữ liệu CSV đã xử lý (*Modeling/inference scripts and processed CSV datasets*) |
| `mo-hinh/xem_mua.py` | In mưa dự báo GFS mới nhất theo từng khung 6 giờ (*Print latest 6-hour GFS rainfall forecast*) |
| `mo-hinh/du_doan.py` | Dự đoán nguy cơ ngập Đông Ngạc từ mưa dự báo GFS (*Predict Dong Ngac flood risk from GFS forecast*) |
| `mo-hinh/huan_luyen.py` | So mưa ERA5 với mưa vệ tinh IMERG, dùng nhãn cũ (*) (*Compare ERA5 vs. IMERG with original labels*) |
| `mo-hinh/huan_luyen_nhan_da_ra.py` | Huấn luyện lại với nhãn đã rà (*) (*Retrain models with audited labels*) |
| `mo-hinh/du_bao_truoc.py` | Thử dự báo trước, chỉ dùng số liệu có trước khi ngập (*) (*Day-ahead / early forecast experiment*) |
| `mo-hinh/thu_diem_ngap.py` | Thử mô hình cho từng điểm ngập toàn Hà Nội (không đạt) (*Per-location Hanoi flood modeling, negative result*) |
| `mo-hinh/nhan_dong_ngac_da_ra.csv` | Nhãn ngập Đông Ngạc: nhãn cũ, nhãn mới, lý do, link bài báo (*Audited Dong Ngac flood labels & news links*) |
| `mo-hinh/tran_mua_ha_noi.csv` | 50 trận mưa ở Hà Nội 2018-2026, điểm ngập và nguồn (*50 Hanoi rain events 2018–2026, flooded sites & sources*) |
| `mo-hinh/nhan_diem_x_tran.csv` | Bảng 44 điểm ngập x 50 trận, kèm lượng mưa (*44 flood sites × 50 events matrix with rainfall*) |
| `mo-hinh/mua_imerg_ha_noi.csv` | Mưa vệ tinh theo ngày, 1/2018 đến 12/2026 (*Daily NASA IMERG satellite rainfall, 2018–2026*) |
| `mo-hinh/mua_du_bao_gfs.csv` | Mưa dự báo tối hôm trước, các tháng mùa mưa 4/2021 đến 10/2026 (*Prior-evening GFS forecast rainfall, 2021–2026*) |
| `tai-du-lieu/` | Hai script tải thêm mưa IMERG (`tai_mua_imerg.py`) và GFS (`tai_mua_gfs.py`) (*NASA IMERG & NOAA GFS data download scripts*) |
| `xuan-dinh/` | 14 trận mưa ở Xuân Đỉnh theo báo chí (`tran-mua-ngap-xuan-dinh-tu-bao-chi.xlsx`) và mẫu ghi nhận ngập tại chỗ (`mau-thu-thap-ngap-xuan-dinh.xlsx`) (*Xuan Dinh news records & field logging template*) |
| `README.md` | Tài liệu tổng quan, hướng dẫn chạy thử và kết quả (*Overview, usage & results*) |
| `requirements.txt` | Các thư viện Python cần cài: `pandas`, `numpy`, `scikit-learn`, `requests`, `eccodes`, `numcodecs` (*Python dependencies*) |
| `.gitignore` | Bỏ qua cache Python, `.venv/`, file tải thêm `*_moi.csv` và `NCKH_datasets/` (*Git ignore rules*) |
| `LICENSE` | Giấy phép mã nguồn mở MIT (*MIT License*) |

(*) Cần thêm bộ dữ liệu `NCKH_datasets`, không có trong repo này:

```
python huan_luyen_nhan_da_ra.py <thư mục NCKH_datasets>/dataset_ai_from_scratch
```

Về các file nhãn:

- `nhan_moi` để trống nghĩa là không rõ, và ngày đó không dùng để học hay chấm điểm.
- Trong `tran_mua_ha_noi.csv`, `mot phan` nghĩa là báo chỉ nêu một số điểm, nên điểm không được nhắc tới **không** có nghĩa là không ngập. Cột `ghi_chu` phần lớn viết bằng tiếng Anh.

## Phần nào lấy từ dự án gốc

Lấy từ `NCKH_datasets`:

- Nhãn ngập Đông Ngạc ban đầu (cột `nhan_cu`).
- Danh sách đặc trưng, tập ngày mưa và cách chia học/kiểm tra mà `huan_luyen.py` và `huan_luyen_nhan_da_ra.py` dùng lại.
- Mưa ERA5 theo giờ, dùng khi huấn luyện và để tính các cột `era5_*` trong `nhan_diem_x_tran.csv`.
- Một số dòng trong mẫu ghi nhận Xuân Đỉnh dẫn lại bài báo từ bộ dữ liệu này.

Phần làm mới trong repo này: rà nhãn Đông Ngạc, danh sách 50 trận mưa toàn Hà Nội, dữ liệu IMERG và GFS, toàn bộ script, và phần Xuân Đỉnh.

## Kết quả

### 1. Rà nhãn Đông Ngạc

- 2 ngày "có ngập" bị sai: 29/7/2026 và 16/9/2026.
- 2 ngày thực ra là ngày đăng bài: 16/9/2023 (ngập ngày 14/9) và 8/9/2024 (ngập ngày 7/9).
- Thêm 8 ngày ngập bị sót.
- 2 ngày bị loại: 11/8/2022 (không rõ ngập từ lúc nào) và 2/10/2025 (nước chưa rút từ trận trước).
- 3 ngày chưa kiểm chứng được, giữ nhãn cũ: 9/8/2019, 20/5/2024, 16/9/2024.

Sau khi rà có 27 ngày ngập, trước đó là 23.

### 2. Nhận biết ngập khi đã biết mưa của chính ngày đó

Học đến hết 2024, kiểm tra trên 270 ngày mưa của 2025-2026, trong đó có 8 ngày ngập. Tất cả đều chấm bằng nhãn đã rà.

| Mưa | Mô hình | Nhãn để học | PR-AUC | Bắt đúng | Báo sai |
|---|---|---|---|---|---|
| ERA5 | Hồi quy logistic | cũ | 0,352 | 3/8 | 5 |
| ERA5 | Hồi quy logistic | đã rà | 0,387 | 3/8 | 4 |
| ERA5 | ExtraTrees | cũ | 0,410 | 5/8 | 11 |
| ERA5 | ExtraTrees | đã rà | 0,470 | 5/8 | 11 |
| IMERG | Hồi quy logistic | cũ | 0,523 | 3/8 | 6 |
| IMERG | Hồi quy logistic | đã rà | 0,543 | 3/8 | 4 |
| IMERG | ExtraTrees | cũ | 0,464 | 6/8 | 12 |
| IMERG | ExtraTrees | đã rà | 0,485 | 5/8 | 8 |

IMERG và nhãn đã rà có vẻ tốt hơn, nhưng 8 ngày ngập là quá ít để kết luận chắc chắn.

### 3. Dự báo trước

Kiểm tra trên 485 ngày của 2025-2026, có 9 ngày ngập.

| Số liệu được dùng | Mô hình | Bắt đúng | Báo sai |
|---|---|---|---|
| Đến 24h hôm trước | Hồi quy logistic | 0/9 | 2 |
| Đến 24h hôm trước | ExtraTrees | 2/9 | 11 |
| Đến 24h hôm trước + mưa dự báo GFS | Hồi quy logistic | 3/9 | 11 |
| Đến 24h hôm trước + mưa dự báo GFS | ExtraTrees | 4/9 | 14 |
| Đến 7h sáng ngày ngập | Hồi quy logistic | 4/9 | 6 |
| Đến 7h sáng ngày ngập | ExtraTrees | 4/9 | 52 |
| Đến 7h sáng ngày ngập + mưa dự báo GFS | Hồi quy logistic | 4/9 | 12 |
| Đến 7h sáng ngày ngập + mưa dự báo GFS | ExtraTrees | 5/9 | 24 |
| Đối chiếu: mưa của cả ngày ngập | Hồi quy logistic | 6/9 | 15 |
| Đối chiếu: mưa của cả ngày ngập | ExtraTrees | 6/9 | 11 |

Khi dự báo từ tối hôm trước, học máy chưa hơn cách đơn giản là xếp hạng các ngày theo tổng mưa GFS (PR-AUC 0,139 đến 0,158 so với 0,171 khi kiểm tra luân phiên 6 năm).

`du_doan.py` là bản rút gọn chỉ dùng GFS, có kết quả riêng: 36 cảnh báo trong hai mùa 2025-2026, trúng 4/9 ngày ngập, 32 báo sai.

### 4. Mô hình cho từng điểm ngập toàn Hà Nội

Không đạt. Chỉ 15/50 trận dùng được, với 618 nhãn và 46 nhãn ngập. Khi thử trên năm 2026, PR-AUC cao nhất là 0,049.

## Hạn chế

- **Quá ít ngày ngập.** Thêm hay bớt một hai ngày là kết quả thay đổi rõ.
- **Nhãn lấy từ báo chí.** Ngày không có bài báo được coi là không ngập, nên có thể sót trận ngập nhỏ.
- **Mô hình học ở Đông Ngạc, không phải Xuân Đỉnh.** Với Xuân Đỉnh chỉ nên xem để tham khảo. Báo chí mới cho 3 trận ngập có nguồn rõ, nên chưa huấn luyện riêng được.
- **Điều kiện thoát nước đã đổi.** Năm 2026 khu Ngoại Giao Đoàn - Xuân Tảo có công trình chống ngập, nên các trận trước và sau đó không cùng điều kiện.
- **GFS dễ bỏ sót mưa rào cục bộ.** Ví dụ ngày 30/3/2026 có ngập nhưng GFS chỉ báo 0,2 mm.
- **ERA5 ra chậm khoảng 5 ngày**, nên các kết quả có dùng ERA5 trong bảng dự báo trước chưa chạy thật hằng ngày được.

## Nguồn dữ liệu

- Mưa vệ tinh: NASA GPM IMERG, lấy từ kho công khai NASA POWER trên AWS.
- Mưa dự báo: NOAA GFS 0,25 độ, lấy từ kho công khai của NOAA trên AWS.
- Mưa ERA5: Open-Meteo / Copernicus, qua bộ dữ liệu gốc.
- Tên và tọa độ điểm ngập: bản đồ điểm úng ngập của Công ty Thoát nước Hà Nội (thoatnuochanoi.vn), xem ngày 26/12/2026.
- Thông tin ngập: báo chí, link từng bài nằm trong các file nhãn.
