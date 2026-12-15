# QD02 — Mã bảng tính và bộ tiêu chuẩn

> Bản v2.1, 15/12/2026. Thêm mã mới phải qua PR và Nhân duyệt. Không dùng lại mã, số đã bỏ.
> Danh sách đầy đủ kèm tên file: sheet `DanhMuc` trong `docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx` (sinh từ `tools/danh_muc_bang_tinh.py`; sửa danh mục thì sửa script rồi chạy lại).

## 1. Quy tắc mã

`<Mã>` = nhóm cấu kiện + số thứ tự hai chữ số. Cùng một mã ở các bộ tiêu chuẩn khác nhau là **cùng loại cấu kiện**, khác công thức:

Mỗi cặp (mã, bộ) có một **số 4 chữ số** dùng trong tên file ISO 19650 (kiến trúc mục 5): nhóm + bộ + thứ tự.

| Chữ số 1: nhóm | 0 chung · 1 dầm (D) · 2 cột vách (C) · 3 sàn (S) · 4 móng, cọc (M) · 5 thép (K) |
|---|---|
| **Chữ số 2: bộ** | 0 chung · 1 TCVN · 2 ACI/ASCE · 3 AISC |
| **Hai số cuối** | Số thứ tự trong nhóm, theo số của mã (D01 → 01, M03 → 03) |

`D01` + `TCVN` → `XXX-CC1-XX-XX-CA-S-1101_DamBTCT.xlsx` · `D01` + `ACI` → `XXX-CC1-XX-XX-CA-S-1201_RCBeam.xlsx`

Mô tả: bộ TCVN viết tiếng Việt không dấu, bộ ACI, AISC viết tiếng Anh.

## 2. Danh mục

### 2.1 Chung

| Mã | Nội dung | TCVN | ACI / ASCE |
|---|---|---|---|
| 0001 | Mẫu khởi tạo bảng tính (dùng chung) | Huy dựng | Đức dùng lại |
| 0002 | Mẫu đối chiếu công cụ ngoài | Huy dựng | Đức dùng lại |
| P04 | Tải trọng và tổ hợp | Huy, số 0101 (nháp: `templates/_nhap/P04_TaiTrong_ToHop_nhap.xlsx`) | Khi dự án yêu cầu, số 0201 |

### 2.2 Bê tông cốt thép

| Mã | Cấu kiện | TCVN 5574:2018 | ACI 318-19 |
|---|---|---|---|
| D01 | Dầm: uốn, cắt, xoắn, nứt, võng | Huy — đang có (bản 15) | Đức |
| C01 | Cột, vách: nén uốn xiên, uốn dọc | Huy — đang có (bản 5) | Đức |
| S01 | Sàn: uốn, chọc thủng, võng | Huy | Đức |
| M01 | Móng đơn, móng băng | Huy | Đức |
| M02 | Đài cọc | Huy | Đức (sau v2) |
| M03 | Sức chịu tải cọc (TCVN 10304:2025) | Huy | — |

### 2.3 Kết cấu thép

| Mã | Cấu kiện | AISC 360-22 | TCVN 5575:2024 |
|---|---|---|---|
| K01 | Cấu kiện chịu kéo, chịu nén đúng tâm | Đức | Sau |
| K02 | Cấu kiện chịu uốn (dầm) | Đức | v3 |
| K03 | Cấu kiện nén uốn, kéo uốn | Đức | Sau |
| K04 | Liên kết bu lông | Đức (sau v2) | Sau |
| K05 | Liên kết hàn | Đức (sau v2) | Sau |
| K06 | Bản đế chân cột, bu lông neo | Đức (sau v2) | Sau |

Thứ tự ưu tiên trong mỗi bộ do Nhân chốt ở `PhanCong.md`. Đức: ACI D01 trước, rồi ACI C01, sau đó AISC.

## 3. Phiên bản tiêu chuẩn

| Bộ | Tiêu chuẩn | Bản | Ghi chú |
|---|---|---|---|
| TCVN | TCVN 5574 | 2018 | Không dùng bản PDF có lớp chữ lưu hành trên mạng (xem `docs/tieu-chuan/README.md`) |
| TCVN | TCVN 2737 | 2023 | |
| TCVN | TCVN 5575 | 2024 | Cần xác nhận bản đã công bố |
| ACI | ACI 318 | **19** (chốt 15/12/2026) | |
| AISC | AISC 360 | **22** (chốt 15/12/2026) | Kèm AISC Steel Construction Manual 16th cho bảng tra tiết diện |

Mỗi bảng tính ghi **bản tiêu chuẩn** ở `00_ThongTin` (`BT_TieuChuan`). Một bảng tính chỉ theo một bản.

## 4. Thư viện tiêu chuẩn

- Mục lục TCVN: `docs/tieu-chuan/README.md`. File PDF, `.md` chuyển đổi **không lên git** (bản quyền).
- Bộ ACI, AISC: Đức lập mục lục tương tự ở `docs/tieu-chuan/ACI_AISC.md`, chỉ ghi số hiệu, bản, nguồn mua hợp pháp; không đưa nội dung lên git.
- Bảng tra tiết diện thép (W, HSS, I, H…): chỉ đưa lên git khi nguồn cho phép phân phối lại; ghi rõ nguồn trong tài liệu phương pháp.
