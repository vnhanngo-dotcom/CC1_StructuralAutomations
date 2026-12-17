# Phân công và danh sách việc

> Cập nhật 15/12/2026 bởi Nhân (theo kiến trúc v2.1). Thứ tự ưu tiên là **đề xuất**, Nhân chỉnh khi duyệt tuần.
> Mức tiến độ theo QD03 mục 5: Planned · Implemented · SelfChecked · Reviewed · Gx.
> Trang theo dõi tiến độ đọc từ file này. Chỉ sửa file này qua PR.

## 1. Vai trò

| Người | Vai trò | Phạm vi | Nhánh |
|---|---|---|---|
| **Nhân** | Duyệt, merge `main` hằng tuần; chốt phương pháp, quy định | Toàn repo | `nhan/*` |
| **Huy** (`PTHoanghuy`) | Hoàn thiện bộ **TCVN** | `templates/TCVN`, `docs/tinh-toan/TCVN`, `tests/cases/TCVN`, `tools/c01`, `tools/b01` | `huy/*` |
| **Đức** | Xây bộ **ACI 318-19**, **AISC 360-22** | `templates/ACI`, `templates/ASCE`, `templates/AISC`, `docs/tinh-toan/ACI`, `docs/tinh-toan/AISC`, `tests/cases/ACI`, `tests/cases/AISC`, `tools/aci`, `tools/aisc` | `duc/*` |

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
| H-01 | Sắp xếp theo cấu trúc v2.1. **Đã làm (Nhân, 15/12/2026):** bảng tính vào `templates/TCVN/` (`B01_TCVN_RCBeam.xlsx` = Beam-Rev12, `C01_TCVN_RCColumnWall.xlsm` = Column-Rev06; lấy từ nhánh `claude/bang-tinh-toan-cot-dce-3d67a1` của Huy cùng `tools/c01` và tài liệu C01_02–04), bỏ các bản cũ (tag `B01-TCVN-rev12`, `C01-TCVN-rev06`), cập nhật skill `tinhdam`; tài liệu vào `docs/tinh-toan/TCVN/` (`B01_TCVN_0x_*`, `C01_TCVN_0x_*`); `tools/d01` → `tools/b01`; ô `BT_Ma` của B01 đổi `D01` → `B01`; `run_tests.ps1` mặc định chạy trên file B01 hiện hành. **Huy còn chạy:** sinh lại file danh mục Excel, ca kiểm B01 và C01 trên file tên mới (xem PR #1) | Done, chờ Huy chạy kiểm | Bản cũ đã có tag `D01-TCVN-b15`, `C01-TCVN-b5` |
| H-10 | Dựng `0001_CalcTemplate`: header, `00_ThongTin` theo ISO 19650 (vùng tên `BT_DonVi`, `BT_Khoi`, `BT_Tang`, `BT_Loai`, `BT_BoMon`, `BT_So` chốt trong việc này, kiến trúc mục 5.2), `THDL`, kiểu ô, nhập tay (QD01) | Planned | Giai đoạn 0 |
| H-11 | Viết `tools/kiem/chay_ca_kiem.ps1`: chạy mọi ca kiểm JSON qua vùng tên, mã thoát 0/1/2 | Planned | Giai đoạn 0 |
| H-12 | Viết `tools/kiem/so_khac_excel.py` từ `tools/b01/xl_dump.py`: so từng ô hai bản khi mở PR | Planned | Giai đoạn 1 |
| H-02 | Đưa ca kiểm vào `tests/cases/TCVN/`: B01 (3 bộ DCE đã có), C01 (từ `ndm_ref.py` và DCE); sửa `tools/b01/run_tests.ps1` bỏ phụ thuộc thư mục tạm | Planned | H-01 |
| H-03 | C01: tự chốt phương án P1–P3 (đề xuất của tài liệu: (C) biến dạng 8.1.2.7), cập nhật tài liệu phương pháp (G0) | Planned | |
| H-04 | C01: thêm nhập tay vào `TinhCot_NL` theo QD01 mục 5 | Planned | H-01 |
| H-05 | B01: thêm nhóm cột nhập tay vào `TinhDam` theo QD01 mục 5 | Planned | H-01 |
| H-06 | B01, C01: đổi tên sheet theo QD01 mục 2, tự kiểm G1 | Planned | H-04, H-05 |
| H-07 | C01: rà VBA bản 5 theo QD01 mục 6 (Excel ngầm, file tạm), đề xuất giữ hay bỏ | Planned | |
| H-08 | L04 tải và tổ hợp (số 6104) | Planned | Giai đoạn 3 |
| H-09 | S01 sàn TCVN (số 3101) | Planned | Giai đoạn 3 |

### Đức — bộ ACI, AISC

| ID | Việc | Mức | Phụ thuộc |
|---|---|---|---|
| D-01 | Mục lục tiêu chuẩn `docs/tieu-chuan/ACI_AISC.md` (ACI 318-19, AISC 360-22) | Implemented | Giai đoạn 0. 16/12: ghi số hiệu, bản, tên, nguồn theo QD02 mục 4; tên đã đối chiếu với PDF; ACI dùng bản Inch-Pound, hàm chuyển đơn vị làm sau |
| D-09 | Viết `tools/kiem/kiem_ten_file.py`: kiểm tên file theo ISO 19650 và `00_ThongTin` | Planned | Giai đoạn 0 |
| D-02 | ACI B01 dầm: tài liệu phương pháp (G0) | Planned | D-01 |
| D-03 | ACI B01 dầm: bảng tính `templates/ACI/B01_ACI_RCBeam.xlsx` từ `0001_CalcTemplate` (G1) | Planned | D-02 duyệt, H-10 |
| D-04 | ACI B01 dầm: ≥ 3 ca kiểm + ca biên (G2) | Planned | D-03 |
| D-05 | ACI C01 cột: tài liệu phương pháp, chọn cách tính nén uốn hai phương (G0) | Planned | D-02 |
| D-06 | AISC M02 dầm thép chịu uốn: tài liệu phương pháp (G0) | Planned | D-04 (ACI trước) |
| D-07 | AISC M02: bảng tính và ca kiểm (G1, G2) | Planned | D-06 duyệt |
| D-08 | AISC M01, M03: kéo, nén, nén uốn | Planned | D-07 |

## 3. Trạng thái cổng

| Mã / Bộ | G0 | G1 | G2 | G3 | G4 | G5 | Ghi chú |
|---|---|---|---|---|---|---|---|
| B01 / TCVN | Chờ duyệt | Chưa | Chưa | Có bằng chứng sơ bộ | Chưa | Chưa | Bản 15. Đã đối chiếu DCE 3 bộ số, chưa có ca kiểm trong `tests/` |
| C01 / TCVN | Chờ H-03 | Chưa | Chưa | Đang làm | Chưa | Chưa | Bản 5. Python độc lập khớp tài liệu (FS 0,985 vách C14) |
| L04 / TCVN | Chưa | Chưa | Chưa | Chưa | Chưa | Chưa | Có bản nháp |
| B01 / ACI | Chưa | | | | | | |
| C01 / ACI | Chưa | | | | | | |
| M02 / AISC | Chưa | | | | | | |
| M01, M03 / AISC | Chưa | | | | | | |

## 4. Nhật ký duyệt tuần

| Tuần | PR đã merge | Ghi chú của Nhân |
|---|---|---|
| 2026-W51 | Khung v2.0 (Nhân) | Bắt đầu quy trình |
