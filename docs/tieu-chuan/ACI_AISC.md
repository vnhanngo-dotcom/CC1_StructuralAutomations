# Thư viện tiêu chuẩn — bộ Mỹ (ACI, AISC, ASCE)

Tiêu chuẩn cơ sở cho bảng tính bộ Mỹ (sheet `DanhMuc_ACI_AISC` của danh mục bảng tính, bản P04). Việc D-01 trong `PhanCong.md`. Theo QD02 mục 4, file này chỉ ghi số hiệu, bản, tên và nguồn. Cập nhật ngày 16/12/2026, người lập: Đức.

> **File PDF và `.md` của tiêu chuẩn chỉ nằm trên máy, không đưa lên git.** Chép vào `docs/tieu-chuan/ACI/`, `docs/tieu-chuan/AISC/`, `docs/tieu-chuan/ASCE/`.

## 1. Danh mục

| Số hiệu | Bản | Tên | Vai trò | Bảng tính dùng |
|---|---|---|---|---|
| ACI 318 | 19 (chốt N-03); có bản Inch-Pound và bản SI (ACI 318M-19) | Building Code Requirements for Structural Concrete (ACI 318-19) and Commentary (ACI 318R-19) | Chính: bê tông cốt thép | A07, B01–B04, C01–C03, S01–S02, F01, F02, F04, F07, M06, X01–X03, X05 |
| ANSI/AISC 360 | 22 (chốt N-03) | Specification for Structural Steel Buildings | Chính: kết cấu thép | M01–M07 |
| ASCE/SEI 7 | 22 (chốt D25) | Minimum Design Loads and Associated Criteria for Buildings and Other Structures | Chính: tải trọng, tổ hợp, kiểm tra tổng thể | L01–L05, L07, L08, A01–A05 |
| AISC Steel Construction Manual | 16th Edition | Steel Construction Manual | Phụ: bảng tra tiết diện thép (QD02 mục 3) | 0003 |
| AISC Design Guide 1 | Chốt khi làm M06 | Base Connection Design for Steel Structures (3rd Ed.); bản 2nd Ed. có tên Base Plate and Anchor Rod Design | Phụ | M06 |
| ASTM A615/A615M | Chốt khi làm 0003 | Standard Specification for Deformed and Plain Carbon-Steel Bars for Concrete Reinforcement | Phụ: cấp cốt thép | 0003 |

Tên ACI 318-19, AISC 360-22, ASCE 7-22 đã đối chiếu với trang bìa của file PDF ngày 16/12/2026; bản SI của ACI 318-19 đối chiếu ngày 17/12/2026. Bản dùng cho từng bảng tính lấy theo cột "Tiêu chuẩn sử dụng" của sheet `DanhMuc_ACI_AISC`.

## 2. Nguồn

Các file PDF là **tài liệu tham khảo**: chỉ xét đúng số hiệu, bản và tên tiêu chuẩn (chốt 16/12/2026).

| Số hiệu | File trên máy | Ghi chú |
|---|---|---|
| ACI 318-19 (SI) | `ACI/ACI-318M-19-Metric.pdf` | Bản SI (bìa ghi "International System of Units SI"). Trùng từng byte với bản trong thư viện công ty `ACI318/ACI-318M-19-Metric.pdf` |
| ACI 318-19 (Inch-Pound) | `ACI/ACI 318-19 Building Code Requirements and Commentary for Structural Concrete.pdf` | Bản Inch-Pound |
| AISC 360-22 | `AISC/AISC360-22.pdf` | Bản quét, không có lớp chữ |
| ASCE 7-22 | `ASCE/ASCE 7-22.pdf` | |

Thư viện tiêu chuẩn Mỹ của công ty: `D:\cc1.vn\CC1_PhongThietKe-BIM - 2000_ThuVien-ThietKe\2010_TieuChuan-QuyChuan\2110_TieuChuan-QuyChuan\2114_TieuChuanMy`.

## 3. Đơn vị

Có cả hai bản ACI 318-19: bản SI và bản Inch-Pound. Hai bản có cùng số trang PDF cho mọi chương, mục (đối chiếu 226 bookmark ngày 17/12/2026), nên trang ghi trong tài liệu phương pháp dùng được cho cả hai. Đầu vào ca kiểm ghi theo SI (QD03 mục 2). Hệ đơn vị dùng khi tính chốt trong tài liệu phương pháp của từng bảng tính (B01: lựa chọn L1 của D-02). Công thức thực nghiệm chỉ đúng trong một hệ đơn vị (ví dụ √f'c) phải lấy đúng công thức của bản cùng hệ đơn vị.

## 4. Cách dùng

Giống bộ TCVN (`README.md` mục 3): số liệu, công thức phải đọc trên trang PDF. Ghi số điều khoản (ví dụ `ACI 318-19 §22.5.5.1`, `ASCE 7-22 §12.8.6`) vào tài liệu phương pháp và thuyết minh `TM_*`.
