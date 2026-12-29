# Thử nghiệm cảnh báo ngập Hà Nội (Đông Ngạc, Xuân Đỉnh)

Dự án cá nhân thử nghiệm bài toán cảnh báo ngập tại Hà Nội (trọng tâm phường Đông Ngạc, tham khảo thêm Xuân Đỉnh): rà soát lại nhãn ngập sơ bộ ban đầu với bài báo gốc, so sánh các nguồn dữ liệu mưa công khai và thử dự báo từ tối hôm trước.

> **Chưa dùng để cảnh báo thật được.** Khi chạy lại hai mùa mưa 2025-2026, chương trình dự đoán chỉ báo trúng 4 trên 9 ngày ngập và báo sai 31 lần. Khi có mưa lớn, hãy theo dõi thông báo chính thức của thành phố.

## Chạy thử

Cần Python 3.10 trở lên. Bốn script thử nghiệm offline chỉ cần cài tối thiểu `pip install pandas numpy scikit-learn` (không cần mạng, không cần `eccodes`/`numcodecs`); để chạy thêm `xem_mua.py`, `du_doan.py` hoặc các script tải dữ liệu thì cài đủ `requirements.txt` và cần có mạng.

```
pip install -r requirements.txt
cd mo-hinh
python xem_mua.py                 # mưa dự báo quanh Hà Nội từ giờ đến hết ngày mai
python du_doan.py                 # nguy cơ ngập Đông Ngạc cho ngày sắp tới
python du_doan.py 2025-10-07      # chạy lại một ngày đã qua
```

`du_doan.py` cảnh báo khi nguy cơ của ngày đó cao hơn ít nhất 95% số ngày đã học. Khi chạy lại một ngày cũ, mô hình không được học năm của ngày đó, nhưng vẫn học các năm sau (chạy lại 2025 thì có học 2026). Mô hình chỉ học các tháng 3 đến 10.

Bốn script thử nghiệm dùng dữ liệu có sẵn trong repo, không cần mạng (lâu nhất là `du_bao_truoc.py`, khoảng một phút trên máy 4 nhân):

```
python huan_luyen.py              # so hai nguồn mưa, dùng nhãn cũ
python huan_luyen_nhan_da_ra.py   # bảng ở mục 2
python du_bao_truoc.py            # bảng ở mục 3
python thu_diem_ngap.py           # kết quả ở mục 4
```

Các script đã chạy thử trên Linux với Python 3.13 (pandas 3.1.2, numpy 2.5.5, scikit-learn 1.10.0), Python 3.10 (pandas 2.3.3, numpy 2.2.6, scikit-learn 1.7.2) và trên Windows với Python 3.12 (pandas 3.1.2, numpy 2.6.0, scikit-learn 1.10.0, eccodes 2.51.0).

## Trong repo có gì

| Đường dẫn | Nội dung |
|---|---|
| `mo-hinh/` | Thư mục chứa script mô hình/dự đoán và bộ dữ liệu CSV đã xử lý (*Modeling/inference scripts and processed CSV datasets*) |
| `mo-hinh/xem_mua.py` | In mưa dự báo GFS mới nhất theo từng khung 6 giờ (*Print latest 6-hour GFS rainfall forecast*) |
| `mo-hinh/du_doan.py` | Dự đoán nguy cơ ngập Đông Ngạc từ mưa dự báo GFS (*Predict Dong Ngac flood risk from GFS forecast*) |
| `mo-hinh/huan_luyen.py` | So mưa ECMWF IFS với mưa vệ tinh IMERG, dùng nhãn cũ (*Compare ECMWF IFS vs. IMERG with original labels*) |
| `mo-hinh/huan_luyen_nhan_da_ra.py` | Huấn luyện lại với nhãn đã rà (*Retrain models with audited labels*) |
| `mo-hinh/du_bao_truoc.py` | Thử dự báo trước, chỉ dùng số liệu có trước khi ngập (*Day-ahead / early forecast experiment*) |
| `mo-hinh/thu_diem_ngap.py` | Thử mô hình cho từng điểm ngập toàn Hà Nội (không đạt) (*Per-location Hanoi flood modeling, negative result*) |
| `mo-hinh/nhan_dong_ngac_da_ra.csv` | Nhãn ngập Đông Ngạc: nhãn cũ, nhãn mới, lý do, link bài báo (*Audited Dong Ngac flood labels & news links*) |
| `mo-hinh/tran_mua_ha_noi.csv` | 50 trận mưa ở Hà Nội 2018-2026, điểm ngập và nguồn (*50 Hanoi rain events 2018–2026, flooded sites & sources*) |
| `mo-hinh/nhan_diem_x_tran.csv` | Bảng 44 điểm ngập x 50 trận, kèm lượng mưa (*44 flood sites × 50 events matrix with rainfall*) |
| `mo-hinh/mua_imerg_ha_noi.csv` | Mưa vệ tinh theo ngày, 1/2018 đến 12/2026 (*Daily NASA IMERG satellite rainfall, 2018–2026*) |
| `mo-hinh/mua_du_bao_gfs.csv` | Mưa dự báo tối hôm trước, các tháng mùa mưa 4/2021 đến 10/2026 (*Prior-evening GFS forecast rainfall, 2021–2026*) |
| `mo-hinh/thoi_tiet_ifs_ha_noi.csv` | Thời tiết theo giờ ECMWF IFS 9 km quanh Đông Ngạc (mưa, độ ẩm, nhiệt độ, khí áp, độ ẩm đất), 3/2021 đến 10/2026 (*Hourly ECMWF IFS weather, 2021–2026*) |
| `tai-du-lieu/` | Ba script tải thêm mưa IMERG (`tai_mua_imerg.py`), mưa GFS (`tai_mua_gfs.py`) và thời tiết theo giờ (`tai_thoi_tiet_ifs.py`, cần cài thêm `omfiles` và `s3fs`) (*NASA IMERG, NOAA GFS & ECMWF IFS data download scripts*) |
| `xuan-dinh/` | 14 trận mưa ở Xuân Đỉnh theo báo chí (`tran-mua-ngap-xuan-dinh-tu-bao-chi.xlsx`) và mẫu ghi nhận ngập tại chỗ (`mau-thu-thap-ngap-xuan-dinh.xlsx`) (*Xuan Dinh news records & field logging template*) |
| `README.md` | Tài liệu tổng quan, hướng dẫn chạy thử và kết quả (*Overview, usage & results*) |
| `requirements.txt` | Các thư viện Python cần cài: `pandas`, `numpy`, `scikit-learn`, `requests`, `eccodes`, `numcodecs` (*Python dependencies*) |
| `.gitignore` | Bỏ qua cache Python, `.venv/` và file tải thêm `*_moi.csv` (*Git ignore rules*) |
| `LICENSE` | Giấy phép mã nguồn mở MIT (*MIT License*) |

Về các file nhãn:

- `nhan_cu` là nhãn sơ bộ ban đầu trước khi rà soát lại từng ngày theo bài báo gốc; `nhan_moi` là nhãn sau khi rà (`nhan_moi` để trống nghĩa là không rõ, và ngày đó không dùng để học hay chấm điểm).
- `trang_thai`: `xac_nhan` (bài báo khớp nhãn cũ), `them_moi` (ngày ngập bị sót), `sua_ngay` (nhầm ngày đăng bài với ngày ngập), `sai` (nhãn cũ sai), `loai` (không rõ có ngập không, hoặc không rõ ngập từ ngày nào), `nuoc_chua_rut` (nước còn lại từ trận trước), `chua_kiem_chung` (không tìm được bài báo nào xác nhận).
- Đông Ngạc ở đây là [phường mới từ 1/7/2025](https://thuviennhadat.vn/bat-dong-san/phuong-dong-ngac-doi-thanh-phuong-gi-tu-1-7-2025-21804.html), rộng hơn phường cũ: gồm Ecohome, Kẻ Vẽ, Phố Viên và cả [khu Resco](https://muaban.net/blog/khu-do-thi-handi-resco-co-nhue-xuan-dinh-606907/). Bốn ngày ngập chỉ dựa vào Resco: 28/9/2023, 5/6/2024, 5/8/2025, 28/5/2026.
- Trong `tran_mua_ha_noi.csv`, `mot phan` nghĩa là báo chỉ nêu một số điểm, nên điểm không được nhắc tới **không** có nghĩa là không ngập. Cột `ghi_chu` phần lớn viết bằng tiếng Anh, số dùng thay tên điểm (ví dụ 122) là mã `point_id` trong `nhan_diem_x_tran.csv`.
- Các cột mưa trong `nhan_diem_x_tran.csv` tính bằng mm. `imerg_day_max` là mưa ngày lớn nhất (kể cả hôm trước trận), `imerg_2day_max` là tổng 2 ngày liền lớn nhất, `imerg_prev3d` là tổng 3 ngày trước nữa. `ifs_1h`, `ifs_3h`, `ifs_24h` là mưa lớn nhất trong 1, 3, 24 giờ liền của trận, `ifs_prev3d` là tổng 3 ngày trước trận.

## Tính độc lập của dữ liệu

Toàn bộ dữ liệu dùng để huấn luyện và đánh giá trong repo đều lấy trực tiếp từ các nguồn công khai (ECMWF IFS 9 km của Open-Meteo giấy phép CC BY 4.0, NASA GPM IMERG, NOAA GFS, danh sách điểm ngập của Công ty Thoát nước Hà Nội và báo chí công khai); mọi script đều chạy độc lập hoàn toàn từ các tệp có sẵn trong repo.

- Trong `nhan_dong_ngac_da_ra.csv`, cột `nhan_cu` giữ lại nhãn sơ bộ ban đầu để so sánh với cột `nhan_moi` sau khi rà soát từng ngày bằng link bài báo gốc.
- Bản đầu của repo ghi nhầm cột mưa theo giờ trong `nhan_diem_x_tran.csv` là "ERA5", nhưng đối chiếu toàn bộ 50 trận thì số liệu trùng với **ECMWF IFS 9 km** (trung bình 3 điểm lưới quanh Đông Ngạc), nên đã đổi tên thống nhất sang `ifs_*`.

## Kết quả

### 1. Rà nhãn Đông Ngạc

- 2 ngày "có ngập" bị sai: 29/7/2026 và 16/9/2026.
- 2 ngày thực ra là ngày đăng bài: 16/9/2023 (ngập ngày 14/9) và 8/9/2024 (ngập ngày 7/9).
- Thêm 12 ngày ngập bị sót.
- 3 ngày bị loại: 11/8/2022 và 25/8/2025 (không rõ ngập từ lúc nào), 2/10/2025 (nước chưa rút từ trận trước).
- 3 ngày không tìm được bài báo nào xác nhận, nay để trống: 9/8/2019, 20/5/2024, 16/9/2024.
- 7 ngày trước ghi "không ngập", nay để trống vì không rõ: 29/5/2022, 13/9/2023, 27/8/2025, 1/10/2025, 6/10/2025, 8/10/2025, 29/3/2026.

Sau khi rà có 27 ngày ngập, ngày nào cũng có link bài báo. Trước đó là 23.

### 2. Nhận biết ngập khi đã biết mưa của chính ngày đó

Học 2021-2024, kiểm tra trên 483 ngày của 2025-2026 (các tháng 3 đến 10), trong đó có 9 ngày ngập (đoán bừa thì PR-AUC khoảng 0,019). Tất cả đều chấm bằng nhãn đã rà. Cảnh báo khi nguy cơ cao hơn ít nhất 95% số ngày đã học, giống `du_doan.py`. Ngoài mưa, dòng nào cũng dùng thêm nhiệt độ, độ ẩm, khí áp và độ ẩm đất của ECMWF IFS.

| Mưa | Mô hình | Nhãn để học | PR-AUC | Bắt đúng | Báo sai |
|---|---|---|---|---|---|
| ECMWF IFS | Hồi quy logistic | cũ | 0,249 | 6/9 | 21 |
| ECMWF IFS | Hồi quy logistic | đã rà | 0,259 | 6/9 | 22 |
| ECMWF IFS | ExtraTrees | cũ | 0,268 | 6/9 | 26 |
| ECMWF IFS | ExtraTrees | đã rà | 0,488 | 6/9 | 18 |
| IMERG | Hồi quy logistic | cũ | 0,541 | 6/9 | 17 |
| IMERG | Hồi quy logistic | đã rà | 0,543 | 6/9 | 14 |
| IMERG | ExtraTrees | cũ | 0,524 | 6/9 | 15 |
| IMERG | ExtraTrees | đã rà | 0,550 | 6/9 | 15 |

IMERG có vẻ tốt hơn: số ngày bắt đúng bằng nhau nhưng PR-AUC cao hơn và ít báo sai hơn. Nhãn đã rà giúp rõ nhất ở ExtraTrees với mưa IFS. Tuy vậy 9 ngày ngập là quá ít để kết luận chắc chắn, và ExtraTrees có yếu tố ngẫu nhiên: thử 5 giá trị `random_state` thì số bắt đúng lệch nhiều nhất 1, số báo sai lệch tới 8 và PR-AUC lệch tới 0,1.

### 3. Dự báo trước

Cũng học 2021-2024, kiểm tra trên 483 ngày của 2025-2026 và dùng ngưỡng 95% như mục 2. Số liệu có trước gồm thời tiết ECMWF IFS và mưa IMERG. Cột cuối kiểm tra luân phiên cả 6 năm (học 5 năm, thử năm còn lại): nếu mỗi năm chỉ cảnh báo 5% số ngày thì bắt được bao nhiêu trong 26 ngày ngập.

| Số liệu được dùng | Mô hình | Bắt đúng | Báo sai | Bắt đúng cả 6 năm |
|---|---|---|---|---|
| Chỉ nhìn tổng mưa dự báo GFS | Không học | 4/9 | 36 | 14/26 |
| Đến 24h hôm trước | Hồi quy logistic | 3/9 | 19 | 9/26 |
| Đến 24h hôm trước | ExtraTrees | 3/9 | 20 | 10/26 |
| Đến 24h hôm trước + mưa dự báo GFS | Hồi quy logistic | 5/9 | 31 | 14/26 |
| Đến 24h hôm trước + mưa dự báo GFS | ExtraTrees | 5/9 | 30 | 14/26 |
| Đến 7h sáng ngày ngập | Hồi quy logistic | 4/9 | 23 | 12/26 |
| Đến 7h sáng ngày ngập | ExtraTrees | 5/9 | 22 | 12/26 |
| Đến 7h sáng ngày ngập + mưa dự báo GFS | Hồi quy logistic | 5/9 | 34 | 16/26 |
| Đến 7h sáng ngày ngập + mưa dự báo GFS | ExtraTrees | 5/9 | 28 | 16/26 |
| Đối chiếu: mưa của cả ngày ngập | Hồi quy logistic | 6/9 | 13 | 21/26 |
| Đối chiếu: mưa của cả ngày ngập | ExtraTrees | 6/9 | 14 | 20/26 |

Khi dự báo từ tối hôm trước, học máy chưa hơn rõ cách đơn giản là xếp hạng các ngày theo tổng mưa GFS: kiểm tra luân phiên 6 năm thì cùng bắt được 14/26 ngày ngập, còn PR-AUC là 0,226 đến 0,240 so với 0,293. Đổi `random_state` của ExtraTrees 5 lần thì số bắt đúng lệch nhiều nhất 1, số báo sai lệch nhiều nhất 3.

`du_doan.py` là bản rút gọn chỉ dùng GFS và học mọi năm trừ năm cần dự đoán, nên có kết quả riêng: 35 cảnh báo trong hai mùa 2025-2026, trúng 4/9 ngày ngập, 31 báo sai. Chỉ nhìn tổng mưa GFS theo cùng cách đó cũng ra 35 cảnh báo, trúng 4/9, 31 báo sai, dù không phải đúng những ngày đó.

### 4. Mô hình cho từng điểm ngập toàn Hà Nội

Không đạt. Chỉ 15/50 trận dùng được, với 618 nhãn và 46 nhãn ngập. Khi thử trên năm 2026, PR-AUC cao nhất là 0,050 (đoán bừa khoảng 0,019). Một lý do là trong mỗi trận, cả 44 điểm dùng chung một giá trị mưa `ifs_*` và nhiều nhất 4 giá trị IMERG, nên mô hình gần như không phân biệt được điểm này với điểm kia.

## Hạn chế

- **Quá ít ngày ngập.** Thêm hay bớt một hai ngày là kết quả thay đổi rõ.
- **Nhãn lấy từ báo chí.** Ngày không có bài báo được coi là không ngập, nên có thể sót trận ngập nhỏ.
- **Mô hình học ở Đông Ngạc, không phải Xuân Đỉnh.** Với Xuân Đỉnh chỉ nên xem để tham khảo. Báo chí mới cho 3 trận ngập có nguồn rõ, nên chưa huấn luyện riêng được.
- **Điều kiện thoát nước đã đổi.** Năm 2026 khu Ngoại Giao Đoàn - Xuân Tảo có công trình chống ngập, khu Resco và Ecohome cũng vậy ([xong trong quý 2/2026](https://vnexpress.net/thay-doi-tai-nhung-ron-ngap-cu-o-ha-noi-5121814.html)), nên các trận trước và sau đó không cùng điều kiện. Đây có thể là một lý do khiến 19 trên 20 cảnh báo của năm 2026 bị sai.
- **Mưa rào cục bộ dễ bị bỏ sót hoặc lệch giờ.** Ngày 30/3/2026 có ngập nhưng GFS chỉ báo 0,2 mm, vì dồn mưa vào ngày 29/3 (11,4 mm). Ngày 29/5/2022 trạm Cầu Giấy đo 181,5 mm nhưng IMERG quanh Hà Nội cao nhất chỉ 33,8 mm.
- **Bảng dự báo trước chưa chạy thật hằng ngày.** Theo [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), số liệu ECMWF IFS cập nhật 6 giờ một lần nên về nguyên tắc làm được, nhưng repo mới chạy thật với GFS (`du_doan.py`).

## Nguồn dữ liệu

- Mưa vệ tinh: NASA GPM IMERG, lấy từ kho công khai NASA POWER trên AWS.
- Mưa dự báo: NOAA GFS 0,25 độ, lấy từ kho công khai của NOAA trên AWS.
- Thời tiết theo giờ: ECMWF IFS 9 km từ [Open-Meteo.com](https://open-meteo.com/), lấy từ kho công khai trên AWS, giấy phép [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). `thoi_tiet_ifs_ha_noi.csv` là trung bình của 3 điểm lưới quanh Đông Ngạc, độ ẩm tính từ nhiệt độ và điểm sương.
- Tên và tọa độ điểm ngập: bản đồ điểm úng ngập của Công ty Thoát nước Hà Nội (thoatnuochanoi.vn), xem ngày 26/12/2026.
- Thông tin ngập: báo chí, link từng bài nằm trong các file nhãn.
