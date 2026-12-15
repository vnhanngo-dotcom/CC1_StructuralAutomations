# QD02 — Mã bảng tính và bộ tiêu chuẩn

> Bản v2.2, 15/12/2026. Thêm mã mới phải qua PR và Nhân duyệt. Không dùng lại mã, số đã bỏ.
> Danh sách đầy đủ kèm tên file: sheet `DanhMuc_TCVN`, `DanhMuc_ACI_AISC` trong `docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx` (sinh từ `tools/danh_muc_bang_tinh.py`; sửa danh mục thì sửa script rồi chạy lại).

## 1. Quy tắc mã và số

`<Mã>` = chữ cái nhóm + hai chữ số. Cùng một mã ở các bộ tiêu chuẩn khác nhau là **cùng loại việc**, khác công thức. Mỗi cặp (mã, bộ) có một **số 4 chữ số** dùng trong tên file ISO 19650 (kiến trúc mục 5).

| Chữ số 1: nhóm | Chữ cái mã |
|---|---|
| 0 chung (mẫu, thư viện) | — |
| 1 dầm | D |
| 2 cột, vách | C |
| 3 sàn | S |
| 4 móng, cọc | M |
| 5 kết cấu thép | K |
| 6 tải trọng | P |
| 7 kiểm tra tổng thể | T |
| 8 cấu kiện khác (cầu thang, tường hầm, tường chắn, bể, neo) | X |

**Chữ số 2: bộ** — 0 chung · 1 TCVN · 2 ACI/ASCE · 3 AISC. **Hai số cuối** = số của mã (D01 → 01, P04 → 04).
Không dùng chữ G cho mã (trùng tên cổng G0–G5). Số 9 còn trống.

`D01` + `TCVN` → `XXX-CC1-XX-XX-CA-S-1101_DamBTCT.xlsx` · `P04` + `TCVN` → `…-6104_TaiTrongToHop.xlsx` · `T01` + `ASCE` → `…-7201_StoryDrift.xlsx`

Mô tả: bộ TCVN viết tiếng Việt không dấu, bộ ACI, AISC viết tiếng Anh.

## 2. Danh mục

**Danh mục đầy đủ (76 bảng tính, lần sửa P03):** hai bảng sheet `DanhMuc_TCVN` (Huy) và `DanhMuc_ACI_AISC` (Đức), mỗi bảng có cột tiêu chuẩn sử dụng, trong `docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx`, gồm nội dung, kiểm tra chính, đầu vào, người phụ trách, đợt, giai đoạn. Sheet `LuongTinh` xếp bảng tính theo luồng thiết kế. Bảng dưới chỉ là tóm tắt mã.

| Mã | Việc | TCVN (Huy) | ACI / ASCE / AISC (Đức) |
|---|---|---|---|
| P01–P07 | Tĩnh tải, hoạt tải, gió tĩnh, tổ hợp, động đất, gió động, áp lực đất nước | TCVN 2737:2023, TCVN 9386-1:2025 | ASCE 7-22 (không có P06: đã gồm trong P03) |
| T01–T07 | Chuyển vị ngang, P-Delta, tính đều đặn, kiểm tra mô hình, lật trượt, gia tốc đỉnh, sơ bộ tiết diện | TCVN 5574, 9386-1, 2737 | ASCE 7-22, ACI 318-19 (không có T06) |
| D01–D04 | Dầm; dầm cao; console ngắn; dầm có lỗ mở | TCVN 5574:2018 | ACI 318-19 |
| C01–C03 | Cột vách; vách lõi chịu cắt; nút khung | TCVN 5574:2018, 9386-1:2025 | ACI 318-19 (Ch.18 kháng chấn để v3) |
| S01–S02 | Sàn có dầm; sàn phẳng, chọc thủng | TCVN 5574:2018 | ACI 318-19 |
| M01–M07 | Móng nông; đài cọc; sức chịu tải cọc; móng bè; lún; cọc chịu tải ngang; thân cọc | TCVN 5574, 9362:2026, 10304:2025 | ACI 318-19 cho M01, M02, M04, M07 |
| K01–K07 | Kéo nén; dầm; nén uốn; bu lông; hàn; bản đế; dầm liên hợp | TCVN 5575:2024 cho K01–K03 (v3) | AISC 360-22 |
| X01–X05 | Cầu thang; tường tầng hầm; tường chắn; bể chứa; neo trong bê tông | TCVN 5574, 9362 (X01–X04) | ACI 318-19 (X01–X03, X05) |

**Đợt:** Đợt 1 = kế hoạch đã chốt đến quý 2/2027 (17 bảng tính). Đợt 2 = sau bản đầu (39). Đợt 3 = khi dự án cần (17). v3 = ngoài v2 (3). Thứ tự trong đợt 2 chốt khi phát hành bản đầu.

Thêm, bỏ hay đổi đợt của một bảng tính: sửa mảng `ITEMS` trong `tools/danh_muc_bang_tinh.py`, chạy lại, nộp PR. Script sinh lại file Excel và danh sách bảng tính trên trang tiến độ (`docs/tien-do/index.html`); tiến độ từng bảng tính ghi ở mục `TIENDO` của trang đó.

## 3. Phiên bản tiêu chuẩn

| Bộ | Tiêu chuẩn | Bản | Ghi chú |
|---|---|---|---|
| TCVN | TCVN 5574 | 2018 | Không dùng bản PDF có lớp chữ lưu hành trên mạng (xem `docs/tieu-chuan/README.md`) |
| TCVN | TCVN 2737 | 2023 | |
| TCVN | TCVN 9386-1 | 2025 | Động đất |
| TCVN | TCVN 9362 | 2026 | Nền nhà và công trình |
| TCVN | TCVN 10304 | 2025 | Móng cọc |
| ASCE | ASCE 7 | **22** (chốt 15/12/2026) | Tải trọng, tổng thể bộ Mỹ |
| TCVN | TCVN 5575 | 2024 | Cần xác nhận bản đã công bố |
| ACI | ACI 318 | **19** (chốt 15/12/2026) | |
| AISC | AISC 360 | **22** (chốt 15/12/2026) | Kèm AISC Steel Construction Manual 16th cho bảng tra tiết diện |

Mỗi bảng tính ghi **bản tiêu chuẩn** ở `00_ThongTin` (`BT_TieuChuan`). Một bảng tính chỉ theo một bản.

## 4. Thư viện tiêu chuẩn

- Mục lục TCVN: `docs/tieu-chuan/README.md`. File PDF, `.md` chuyển đổi **không lên git** (bản quyền).
- Bộ ACI, AISC: Đức lập mục lục tương tự ở `docs/tieu-chuan/ACI_AISC.md`, chỉ ghi số hiệu, bản, nguồn mua hợp pháp; không đưa nội dung lên git.
- Bảng tra tiết diện thép (W, HSS, I, H…): chỉ đưa lên git khi nguồn cho phép phân phối lại; ghi rõ nguồn trong tài liệu phương pháp.
