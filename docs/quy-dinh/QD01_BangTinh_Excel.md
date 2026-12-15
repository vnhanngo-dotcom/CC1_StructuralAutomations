# QD01 — Quy định bảng tính Excel

> Áp dụng cho **mọi** bảng tính trong `templates/` của mọi bộ tiêu chuẩn (TCVN, ACI, AISC). Bản v2.1, 15/12/2026.
> Bảng tính không đúng quy định này không qua được cổng **G1** (QD03).

## 1. File

| Mục | Quy định |
|---|---|
| Định dạng | `.xlsx`. Chỉ dùng `.xlsm` khi có VBA đã được duyệt (mục 6) |
| Tên file | Theo ISO 19650, kiến trúc mục 5: `XXX-CC1-XX-XX-CA-S-<Số>_<MoTa>.xlsx`, ví dụ `templates/TCVN/XXX-CC1-XX-XX-CA-S-1101_DamBTCT.xlsx`, `templates/ACI/XXX-CC1-XX-XX-CA-S-1201_RCBeam.xlsx`. Số và mô tả lấy đúng theo sheet `DanhMuc_TCVN` hoặc `DanhMuc_ACI_AISC` của file danh mục |
| Dùng cho dự án | Đổi `XXX` thành mã dự án, `XX` thành khối, tầng: `DHIA-CC1-T1-ZZ-CA-S-1101_DamBTCT.xlsx` |
| Trạng thái, lần sửa | **Không** ghi vào tên file. Ghi ở `00_ThongTin`: `BT_TrangThai` (S0, S3, A1…), `BT_Rev` (P01.01, P01, C01…). File mẫu phát hành gắn git tag (QD04). Bản cũ lấy lại từ tag |
| Bản nháp | Để ở `templates/_nhap/`, không qua cổng, không dùng cho dự án |
| Liên kết ngoài | **Cấm** liên kết sang workbook khác. Hệ số được công cụ đẩy giá trị vào |
| Tính lại | File luôn lưu kèm giá trị đã tính; mở được khi máy không có add-in hoặc chặn macro |

## 2. Sheet

| Tiền tố | Nội dung | Ai ghi |
|---|---|---|
| `00_ThongTin` | Các trường tên ISO 19650 (dự án, đơn vị, khối, tầng, loại, bộ môn, số), mã bảng, tên bảng, tiêu chuẩn và bản, trạng thái, lần sửa, ngày, người lập | Người nhập |
| `THDL` | Tham số, bảng tra vật liệu của tiêu chuẩn | Cố định theo mẫu, ô tham số người nhập |
| `IN_*` | Dữ liệu đọc từ phần mềm (ETABS…), dán nguyên bảng, không sửa tay | Công cụ / người dán |
| `TT_*` | Tính: mỗi cấu kiện một hàng (T3); cột trung gian gom nhóm, thu gọn | Công thức |
| `KQ_*` | Kết quả tổng hợp, cờ ngoại lệ | Công thức |
| `TM_*` | Thuyết minh từng bước cho một cấu kiện, một tổ hợp (T2) | Công thức, chỉ lấy số từ `TT_*` |
| `KT_*` | Bản ghi kiểm tay (cấu kiện, tổ hợp, lệch, người, ngày) | Người nhập |

Sheet hiện có của D01, C01 (`TinhDam`, `TinhCot`, `NoiLuc`, `KetQua`, `Report`…) đổi tên theo bảng này khi làm việc **H-06** (dùng Excel để đổi tên, mọi tham chiếu tự cập nhật). Bảng tính mới của ACI, AISC dùng tiền tố ngay từ đầu.

## 3. Header và định dạng

**Header 6 mục ở dòng 1–3 đã chốt** (kiến trúc v1.2 mục 4.5): logo CC1, tên dự án (`DA_Ten`), bảng tính (tên file ISO và `BT_Ten`), ngày lập (`BT_Ngay`), Rev (`BT_Rev`), người lập (`BT_NguoiLap`). Ô header là công thức trỏ vùng tên, khóa, không gõ tay. Dòng 4 trống cao 6pt, nội dung từ dòng 5. Đóng băng và lặp in dòng 1–4. Chân trang trái `<tên file ISO> · <lần sửa>`, phải `Trang &P/&N`.

| Thành phần | Quy định |
|---|---|
| Phông header | Segoe UI |
| Phông sheet tính | Arial (Nhân chốt 15/12/2026) |
| Màu | Chỉ bảng màu CC1: `#106B3C`, `#0A4F2C`, `#E8F5EE`, `#FF3100`, `#FDEAE6`, `#B8860B`, `#FFF6E5`, `#3B3838`, `#888884`, `#E0E0DC`, `#F0F0EE`, `#F8F8F6`. **Cấm** `#005BAC`, `#F5B82E` |
| Nghĩa màu | Xanh `#E8F5EE` = đạt · vàng `#FFF6E5` = cần xem / số tay · đỏ `#FDEAE6` = không đạt, lỗi, CŨ · xám `#F0F0EE` = tiêu đề bảng, trung tính |
| Trạng thái | Luôn có chữ (OK, Not OK, KIỂM LẠI, TAY…). Không dùng màu một mình |

## 4. Ô và vùng tên

| Loại ô | Kiểu | Khóa |
|---|---|---|
| Ô nhập | Chữ xanh `#106B3C`, nền `#F8F8F6`, viền `#E0E0DC` (Nhân chốt 15/12/2026) | Không |
| Ô nhập tay (mục 5) | Nền trắng khi trống; tự đổi `#FFF6E5` + chữ **TAY** khi có số | Không |
| Ô công thức | Chữ `#3B3838` | Có (sau khi qua G1) |
| Ô cần đối chiếu | Nền cam / vàng theo nghĩa màu | Có |

**Vùng tên:** `DA_*` (dự án), `BT_*` (bảng tính), `HS_*` (hệ số, tham số nhập), `VL_*` (vật liệu tra bảng), `NL_*` (nội lực), `TD_*` (tiết diện). Tên vùng là giao diện với công cụ và engine giai đoạn N: **không đổi tên vùng đã phát hành** mà không ghi trong tài liệu phương pháp.

**Đơn vị:** nhập, hiển thị kN, kN·m, mm, m (chiều dài cấu kiện), MPa, mm², cm². Đơn vị in ở cột hoặc hàng kề ô nhập. Số lưu dạng số. Đổi đơn vị Anh (ACI, AISC) nằm trong cột trung gian có ghi rõ.

**Dấu:** nội lực nhập **theo dấu ETABS** (P âm là nén). Bảng tính tự đổi dấu cho công thức, ghi rõ ở hàng đổi dấu.

## 5. Nhập tay trên bảng tính chính

Mọi ô lấy số tự động mà kỹ sư có thể muốn kiểm (kích thước, thép, nội lực) phải có ô **Nhập tay** đi kèm:

```
Ô dùng để tính = IF(AND(HS_DungSoTay="Có", <ô tay> <> ""), <ô tay>, <số tự động>)
```

- **Không** bắt người dùng gõ đè lên công thức.
- Ô tay có số: định dạng có điều kiện tô `#FFF6E5`, ô kề hiện **TAY**.
- Công tắc chung `HS_DungSoTay` (Có/Không) ở `THDL`: chuyển để so kết quả tay với tự động.
- Header dòng 3 (hoặc ô trạng thái) hiện **"Có n ô nhập tay"** khi n > 0. Chân trang in ghi tương tự.
- Bảng tính theo hàng (`TT_*`): các cột tay gom thành một nhóm thu gọn cạnh cột nhãn. Dòng không có nhãn ETABS thì tính hoàn toàn bằng số tay.
- Vật liệu tra bảng (`VL_*`) **không** có ô tay.

## 6. Macro (VBA) và hàm tự viết

- Mặc định **không** dùng VBA. Bảng tính phải tính đúng bằng công thức thuần.
- VBA chỉ được dùng cho việc **lặp lại**: chạy nhiều tổ hợp, cập nhật danh sách, vẽ biểu đồ. VBA không được là nơi duy nhất chứa một công thức tính: mọi công thức trong VBA phải có bản công thức Excel ở `TT_*`/`TM_*`, và ca kiểm phải so hai bản.
- Không mở Excel ngầm, không ghi file ngoài thư mục `TEMP` của người dùng, phải dọn sạch khi lỗi hoặc dừng.
- Dùng VBA phải được Nhân duyệt trong PR (ghi lý do trong tài liệu phương pháp).
- UDF (Excel-DNA) chỉ từ giai đoạn N.

## 7. Bảng tính tự kiểm trước khi gửi PR

- [ ] Không có ô lỗi (`#VALUE!`, `#REF!`, `#N/A`…) trong sheet tính, kết quả, thuyết minh.
- [ ] Header đúng 6 mục, vùng tên đúng.
- [ ] Để trống mọi ô tay thì kết quả trùng bản trước (trừ chỗ cố ý đổi).
- [ ] Ca kiểm trong `tests/cases/<TC>/<Mã>/` chạy khớp (QD03).
- [ ] Đã lưu với giá trị tính sẵn, đã đóng Excel (không còn file `~$*`).
