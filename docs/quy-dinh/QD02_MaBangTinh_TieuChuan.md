# QD02 — Mã bảng tính và bộ tiêu chuẩn

> Bản v2.2, 15/12/2026. Thêm mã mới phải qua PR và Nhân duyệt. Không dùng lại mã, số đã bỏ.
> Danh sách đầy đủ kèm tên file: sheet `DanhMuc_TCVN`, `DanhMuc_ACI_AISC` trong `docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx` (sinh từ `tools/danh_muc_bang_tinh.py`; sửa danh mục thì sửa script rồi chạy lại).

## 1. Quy tắc mã và số

`<Mã>` = chữ cái tiếng Anh của nhóm + hai chữ số. Cùng một mã ở các bộ tiêu chuẩn khác nhau là **cùng loại việc**, khác công thức. Tên file mẫu: `<Mã>_<Bộ>_<MoTa>` (kiến trúc mục 5.1). Mỗi cặp (mã, bộ) còn có một **số 4 chữ số** để ghép tên ISO 19650 khi xuất cho dự án (kiến trúc mục 5.2).

| Chữ số 1: nhóm | Chữ cái mã |
|---|---|
| 0 chung (mẫu, thư viện) | — |
| 1 dầm (Beam) | B |
| 2 cột, vách (Column, wall) | C |
| 3 sàn (Slab) | S |
| 4 móng, cọc (Foundation) | F |
| 5 kết cấu thép (steel Member) | M |
| 6 tải trọng (Load) | L |
| 7 kiểm tra tổng thể (Analysis check) | A |
| 8 cấu kiện khác (Misc: cầu thang, tường hầm, tường chắn, bể, neo) | X |

**Chữ số 2: bộ** — 0 chung · 1 TCVN · 2 ACI/ASCE · 3 AISC. **Hai số cuối** = số của mã (B01 → 01, L04 → 04).
Không dùng chữ G cho mã (trùng tên cổng G0–G5). Số 9 còn trống.

`B01` + `TCVN` → `B01_TCVN_RCBeam.xlsx` (số 1101) · `L04` + `TCVN` → `L04_TCVN_LoadCombination.xlsx` (số 6104) · `A01` + `ASCE` → `A01_ASCE_StoryDrift.xlsx` (số 7201)

Mô tả: tiếng Anh, giống nhau ở mọi bộ (cột "Tên file mẫu" trong danh mục). Mã cũ trước 15/12/2026: P→L, T→A, D→B, M→F, K→M (C, S, X giữ nguyên); tag cũ như `D01-TCVN-b15` giữ nguyên tên.

## 2. Danh mục

**Danh mục đầy đủ (93 bảng tính, lần sửa P05):** hai bảng sheet `DanhMuc_TCVN` (Huy) và `DanhMuc_ACI_AISC` (Đức), mỗi bảng có cột tiêu chuẩn sử dụng, trong `docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx`, gồm nội dung, kiểm tra chính, đầu vào, người phụ trách, đợt, giai đoạn. Sheet `LuongTinh` xếp bảng tính theo luồng thiết kế. Bảng dưới chỉ là tóm tắt mã.

| Mã | Việc | TCVN (Huy) | ACI / ASCE / AISC (Đức) |
|---|---|---|---|
| L01–L08 | Tĩnh tải, hoạt tải, gió tĩnh, tổ hợp, động đất, gió động, áp lực đất nước; gió lên mái, bao che | TCVN 2737:2023, TCVN 9386-1:2025 | ASCE 7-22 (không có L06: đã gồm trong L03) |
| A01–A08 | Chuyển vị ngang, P-Delta, tính đều đặn, kiểm tra mô hình, lật trượt, gia tốc đỉnh, sơ bộ tiết diện; chuyển vị khung nhà công nghiệp | TCVN 5574, 9386-1, 2737, 5575 | ASCE 7-22, ACI 318-19 (không có A06, A08) |
| B01–B04 | Dầm; dầm cao; console ngắn; dầm có lỗ mở | TCVN 5574:2018 | ACI 318-19 |
| C01–C03 | Cột vách; vách lõi chịu cắt; nút khung | TCVN 5574:2018, 9386-1:2025 | ACI 318-19 (Ch.18 kháng chấn để v3) |
| S01–S03 | Sàn có dầm; sàn phẳng, chọc thủng; sàn liên hợp tôn sàn | TCVN 5574:2018 (S03 thêm 5575:2024, EN 1994-1-1) | ACI 318-19 (không có S03) |
| F01–F07 | Móng nông; đài cọc; sức chịu tải cọc; móng bè; lún; cọc chịu tải ngang; thân cọc | TCVN 5574, 9362:2026, 10304:2025 | ACI 318-19 cho F01, F02, F04, F07 |
| M01–M14 | Kéo nén; dầm; nén uốn; bu lông; hàn; chân cột, bản đế; dầm liên hợp; liên kết mô men; liên kết chịu cắt; xà gồ; dầm cầu trục; giàn; giằng; chịu lửa | TCVN 5575:2024 cho M01–M06, M08–M14 (nhà công nghiệp khung thép); M10 thêm EN 1993-1-3, M14 thêm EN 1993-1-2 | AISC 360-22 cho M01–M07 |
| X01–X06 | Cầu thang; tường tầng hầm; tường chắn; bể chứa; neo trong bê tông; lanh tô, ô văng | TCVN 5574, 9362 (X01–X04, X06) | ACI 318-19 (X01–X03, X05) |
| 0001–0005 | Dùng chung: mẫu bảng tính, mẫu đối chiếu, thư viện vật liệu, cơ sở thiết kế, chỉ số vật liệu | Huy | Đức dùng lại |

**Đợt:** Đợt 1 = kế hoạch đã chốt đến quý 2/2027 (17 bảng tính). Đợt 2 = sau bản đầu (51). Đợt 3 = khi dự án cần (25). Thép TCVN cho nhà công nghiệp đưa từ v3 vào đợt 2, đợt 3 ngày 16/12/2026 (đối chiếu bộ file DCE); cùng ngày thêm 0004, 0005, X06, đưa A05 lên đợt 2. Thép thành mỏng, chịu lửa, sàn liên hợp tham chiếu Eurocode (TCVN chưa có mục riêng). Thứ tự trong đợt 2 chốt khi phát hành bản đầu.

Thêm, bỏ hay đổi đợt của một bảng tính: sửa mảng `ITEMS` trong `tools/danh_muc_bang_tinh.py` (mỗi dòng: số, mã, mô tả file, tiêu chuẩn, nội dung, kiểm tra chính, đầu vào, đợt, giai đoạn, bản hiện có, ghi chú), chạy `python -P tools/danh_muc_bang_tinh.py docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx docs/assets/cc1_logo_header.png`, nộp PR. Script sinh lại file Excel và danh sách bảng tính trên trang tiến độ (`docs/tien-do/index.html`); tiến độ từng bảng tính ghi ở mục `TIENDO` của trang đó.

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
