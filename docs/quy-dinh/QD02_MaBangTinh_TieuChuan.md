# QD02 — Mã bảng tính và bộ tiêu chuẩn

> Bản v2.0, 15/12/2026. Thêm mã mới phải qua PR và Nhân duyệt. Không dùng lại mã đã bỏ.

## 1. Quy tắc mã

`<Mã>` = nhóm cấu kiện + số thứ tự hai chữ số. Cùng một mã ở các bộ tiêu chuẩn khác nhau là **cùng loại cấu kiện**, khác công thức:

`D01` + `TCVN` → `D01_TCVN_Dam.xlsx` · `D01` + `ACI` → `D01_ACI_Beam.xlsx`

Tên ngắn: bộ TCVN viết tiếng Việt không dấu, bộ ACI, AISC viết tiếng Anh.

## 2. Danh mục

### 2.1 Chung

| Mã | Nội dung | TCVN | ACI / ASCE |
|---|---|---|---|
| P04 | Tải trọng và tổ hợp | Huy (nháp: `templates/_nhap/P04_TaiTrong_ToHop_nhap.xlsx`) | Khi dự án yêu cầu |

### 2.2 Bê tông cốt thép

| Mã | Cấu kiện | TCVN 5574:2018 | ACI 318-19 |
|---|---|---|---|
| D01 | Dầm: uốn, cắt, xoắn, nứt, võng | Huy — đang có (bản 15) | Đức |
| C01 | Cột, vách: nén uốn xiên, uốn dọc | Huy — đang có (bản 5) | Đức |
| S01 | Sàn: uốn, chọc thủng, võng | Huy | Đức |
| M01 | Móng đơn, móng băng | Huy | Đức |
| M02 | Đài cọc | Huy | Đức |

### 2.3 Kết cấu thép

| Mã | Cấu kiện | AISC 360-22 | TCVN 5575:2024 |
|---|---|---|---|
| K01 | Cấu kiện chịu kéo, chịu nén đúng tâm | Đức | Sau |
| K02 | Cấu kiện chịu uốn (dầm) | Đức | Sau |
| K03 | Cấu kiện nén uốn, kéo uốn | Đức | Sau |
| K04 | Liên kết bu lông | Đức | Sau |
| K05 | Liên kết hàn | Đức | Sau |
| K06 | Bản đế chân cột, bu lông neo | Đức | Sau |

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
