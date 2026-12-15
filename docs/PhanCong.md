# Phân công và danh sách việc

> Cập nhật 15/12/2026 bởi Nhân. Thứ tự ưu tiên là **đề xuất**, Nhân chỉnh khi duyệt tuần.
> Mức tiến độ theo QD03 mục 5: Planned · Implemented · SelfChecked · Reviewed · Gx.
> Trang theo dõi tiến độ đọc từ file này. Chỉ sửa file này qua PR.

## 1. Vai trò

| Người | Vai trò | Phạm vi | Nhánh |
|---|---|---|---|
| **Nhân** | Duyệt, merge `main` hằng tuần; chốt phương pháp, quy định | Toàn repo | `nhan/*` |
| **Huy** (`PTHoanghuy`) | Hoàn thiện bộ **TCVN** | `templates/TCVN`, `docs/tinh-toan/TCVN`, `tests/cases/TCVN`, `tools/c01`, `tools/d01` | `huy/*` |
| **Đức** | Xây bộ **ACI 318-19**, **AISC 360-22** | `templates/ACI`, `templates/AISC`, `docs/tinh-toan/ACI`, `docs/tinh-toan/AISC`, `tests/cases/ACI`, `tests/cases/AISC`, `tools/aci`, `tools/aisc` | `duc/*` |

## 2. Danh sách việc

### Nhân

| ID | Việc | Mức | Ghi chú |
|---|---|---|---|
| N-01 | Cài đặt GitHub: nhánh mặc định `main`, bảo vệ `main`, mời Huy, Đức | Planned | QD04 mục 5 |
| N-02 | ~~Chốt phương pháp C01 TCVN (P1–P3)~~ | Giao Huy | 15/12: Nhân giao Huy tự chốt (việc H-03), duyệt ở G0 |
| N-03 | Chốt phông, màu ô nhập, bản ACI/AISC, hạn nộp, dung sai | Đã chốt 15/12 | Arial thân sheet, Segoe UI header; ô nhập chữ xanh nền `#F8F8F6`; ACI 318-19, AISC 360-22; nộp 24:00 thứ Bảy; ±3% tạm |
| N-04 | Duyệt dự án back-test do Huy, Đức đề xuất | Planned | Huy, Đức đề xuất trong báo cáo tuần |

### Huy — bộ TCVN

| ID | Việc | Mức | Phụ thuộc |
|---|---|---|---|
| H-01 | Sắp xếp theo cấu trúc v2: bảng tính vào `templates/TCVN/` đặt tên theo QD01 (một file mỗi mã), tài liệu vào `docs/tinh-toan/TCVN/`, cập nhật đường dẫn trong skill `tinhdam` và script | Planned | Bản cũ đã có tag `D01-TCVN-b15`, `C01-TCVN-b5` |
| H-02 | Đưa ca kiểm vào `tests/cases/TCVN/`: D01 (3 bộ DCE đã có), C01 (từ `ndm_ref.py` và DCE); sửa `tools/d01/run_tests.ps1` bỏ phụ thuộc thư mục tạm | Planned | H-01 |
| H-03 | C01: tự chốt phương án P1–P3 (đề xuất của tài liệu: (C) biến dạng 8.1.2.7), cập nhật tài liệu phương pháp (G0) | Planned | |
| H-04 | C01: thêm nhập tay vào `TinhCot_NL` theo QD01 mục 5 | Planned | H-01 |
| H-05 | D01: thêm nhóm cột nhập tay vào `TinhDam` theo QD01 mục 5 | Planned | H-01 |
| H-06 | D01, C01: đổi tên sheet theo QD01 mục 2, tự kiểm G1 | Planned | H-04, H-05 |
| H-07 | C01: rà VBA bản 5 theo QD01 mục 6 (Excel ngầm, file tạm), đề xuất giữ hay bỏ | Planned | |
| H-08 | P04 tải và tổ hợp (mốc M1) | Planned | Sau khi D01, C01 qua G2 |
| H-09 | S01 sàn TCVN | Planned | Sau H-08 |

### Đức — bộ ACI, AISC

| ID | Việc | Mức | Phụ thuộc |
|---|---|---|---|
| D-01 | Mục lục tiêu chuẩn `docs/tieu-chuan/ACI_AISC.md` (ACI 318-19, AISC 360-22) | Planned | |
| D-02 | ACI D01 dầm: tài liệu phương pháp (G0) | Planned | D-01 |
| D-03 | ACI D01 dầm: bảng tính `templates/ACI/D01_ACI_Beam.xlsx` (G1) | Planned | D-02 duyệt |
| D-04 | ACI D01 dầm: ≥ 3 ca kiểm + ca biên (G2) | Planned | D-03 |
| D-05 | ACI C01 cột: tài liệu phương pháp, chọn cách tính nén uốn hai phương (G0) | Planned | D-02 |
| D-06 | AISC K02 dầm thép chịu uốn: tài liệu phương pháp (G0) | Planned | D-04 (ACI trước) |
| D-07 | AISC K02: bảng tính và ca kiểm (G1, G2) | Planned | D-06 duyệt |
| D-08 | AISC K01, K03: kéo, nén, nén uốn | Planned | D-07 |

## 3. Trạng thái cổng

| Mã / Bộ | G0 | G1 | G2 | G3 | G4 | G5 | Ghi chú |
|---|---|---|---|---|---|---|---|
| D01 / TCVN | Chờ duyệt | Chưa | Chưa | Có bằng chứng sơ bộ | Chưa | Chưa | Bản 15. Đã đối chiếu DCE 3 bộ số, chưa có ca kiểm trong `tests/` |
| C01 / TCVN | Chờ H-03 | Chưa | Chưa | Đang làm | Chưa | Chưa | Bản 5. Python độc lập khớp tài liệu (FS 0,985 vách C14) |
| P04 / TCVN | Chưa | Chưa | Chưa | Chưa | Chưa | Chưa | Có bản nháp |
| D01 / ACI | Chưa | | | | | | |
| C01 / ACI | Chưa | | | | | | |
| K02 / AISC | Chưa | | | | | | |
| K01, K03 / AISC | Chưa | | | | | | |

## 4. Nhật ký duyệt tuần

| Tuần | PR đã merge | Ghi chú của Nhân |
|---|---|---|
| 2026-W51 | Khung v2.0 (Nhân) | Bắt đầu quy trình |
