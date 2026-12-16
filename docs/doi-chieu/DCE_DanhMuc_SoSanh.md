# So sánh danh mục bảng tính với bộ file Excel của DCE Pro

> Ngày 15/12/2026. Nguồn: tên file và tên sheet của 143 file trong `C:\Dce Pro\Excel` (đọc, không mở công thức, không chép nội dung).
> Chỉ so **phạm vi**, chưa so kết quả tính. Danh mục: `docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx` (P03, 76 bảng tính).

## 1. Đã khớp

| DCE | Danh mục |
|---|---|
| 02 SeismicLoad (có bản 2025) | 6105 Động đất |
| 03 WindLoad (gió tĩnh, gió động, QCVN 02) | 6103, 6106 |
| 04 CheckBasicDesign (chuyển vị gió, động đất; xoắn; lật do gió; tỷ số vách) | 7101, 7103, 7105, 7107 |
| 05 MongDon (có bản TCVN 9362:2026) | 4101 |
| 08 ColumnWall | 2101, 2102 |
| 09 Beam | 1101 |
| 10.1 SctCoc theo TCVN 10304:2025 | 4103 |
| 12 Slab, 13 DaiCoc | 3101, 3102, 4102 |
| 02 CreateLoadCombination | 6104, 6204 |

Bản tiêu chuẩn trùng: TCVN 2737:2023, 9386-1:2025, 9362:2026, 10304:2025, 5575:2024.

## 2. Lệch nhỏ — bổ sung nội dung kiểm tra

- **4103 Sức chịu tải cọc:** thêm chọn số lượng cọc, độ cứng lò xo cọc để gán vào ETABS/SAFE, sức chịu tải khi có động đất.
- **6105 Động đất:** thêm phân loại hệ kết cấu, hệ số kw, xác định q.
- **4101 Móng nông:** thêm kiểm tra trạng thái giới hạn II (áp lực tiêu chuẩn R_tc).
- **7105 Lật do gió:** DCE xếp vào nhóm kiểm tra cơ bản; danh mục đang để đợt 3.

## 3. Lệch lớn — DCE có, danh mục chưa có

| Thiếu | DCE có | Đề xuất |
|---|---|---|
| Gió lên mái và bao che | ~25 file: mái dốc 1, 2 phía, vòm, bằng, 4 phía, mái che, tường chắn mái, biển quảng cáo; ASCE 7 cho mái, tường chắn mái | Thêm 6108 (TCVN), 6208 (ASCE 7-22) |
| Kết cấu thép TCVN 5575:2024 | Dầm, cột I, hộp, ống, C, T; thanh kéo nén; ~15 kiểu liên kết; chân cột khớp, ngàm; nút giàn | Danh mục mới có 3 bảng, để v3 |
| Cấu kiện nhà công nghiệp | Xà gồ mái, tường; ty giằng; giằng cáp; dầm cầu trục; chuyển vị ngang, đứng khung nhà công nghiệp | Chưa có |
| Sàn liên hợp tôn sàn, sàn thép | Có (TCVN) | Chưa có (bộ Mỹ có 5307) |
| Chịu lửa kết cấu thép | Xà gồ C, Z; I, hộp, ống, 2V; hệ số Am/V | Chưa có |
| Lanh tô, ô văng | Gộp với cầu thang | Chưa có |
| Thuyết minh chung | Bìa, tiêu chuẩn, vật liệu, tải trọng, tổ hợp | Có thể thêm 0004 Cơ sở thiết kế |
| Chỉ số vật liệu (bê tông, thép / m² sàn) | CONCRETE USAGE INDEX | Có thể thêm 7108 |

**Đã quyết 16/12/2026: có làm nhà công nghiệp khung thép theo TCVN.** Danh mục P04 thêm L08 gió mái (6108, 6208), A08 chuyển vị khung nhà công nghiệp (7108), S03 sàn liên hợp tôn sàn (3103), M04–M06, M08–M14 thép TCVN (5104–5106, 5108–5114); M01–M03 TCVN đưa từ v3 vào đợt 2. Mã trong bảng trên là số cũ của lần sửa P03. Cùng ngày (P05): thêm 0004 cơ sở thiết kế, 0005 chỉ số vật liệu, X06 lanh tô ô văng; bổ sung nội dung mục 2 vào F03, L05, F01; A05 lên đợt 2. M10, M14, S03 tham chiếu Eurocode (EN 1993-1-3, EN 1993-1-2, EN 1994-1-1).

## 4. Không đưa vào danh mục (ngoài phạm vi v2)

Thống kê thép, tối ưu cắt thép, tiên lượng, dự toán; vẽ CAD (khung, mặt bằng, cọc khoan nhồi, bu lông neo); file đọc dữ liệu ETABS/SAP; file sửa lỗi add-in.
