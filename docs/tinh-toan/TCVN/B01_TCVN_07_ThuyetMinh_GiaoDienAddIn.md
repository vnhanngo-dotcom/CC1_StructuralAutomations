# B01 Dầm — Phần 7: thuyết minh và giao diện cho add-in C#

> Trạng thái: **bản đầu**, ngày 27/11/2026. Anh Huy chốt: add-in viết bằng **C# (Excel-DNA)**; trước mắt thuyết minh làm bằng sheet công thức, chừa sẵn chỗ để add-in nối vào.

## 1. Sheet thuyết minh `TM_Dam` (đã có trong file)

- Ô **C6** (tên `TM_Chon`): chọn một dòng "dầm-nhịp | vị trí", danh sách lấy từ `TD_Khoa`.
- Ô **D6** (tên `TM_Idx`): số thứ tự hàng trong TinhDam, `=MATCH(TM_Chon,TD_Khoa,0)`.
- Mọi giá trị: `=INDEX(TinhDam!<cột>, TM_Idx)`. Sheet chỉ trình bày, không tính lại.
- Nội dung: I. Thông số · II–III. Thép dọc M âm / M dương · IV. Cắt · V. Xoắn · VI–VII. Nứt thép trên / dưới · VIII. Võng. Cột B tên đại lượng, cột C ký hiệu/công thức (canh phải), D giá trị, E đơn vị, F kiểm tra hoặc điều khoản TCVN.
- In: khổ A4 đứng, header CC1 lặp mỗi trang.

## 2. Tên vùng add-in dùng (giữ ổn định, không đổi tên)

| Tên | Trỏ tới | Add-in dùng để |
|---|---|---|
| `TD_Khoa` | Cột khóa ẩn ở TinhDam (`Tên dầm-nhịp | vị trí`) | Lấy danh sách mọi mặt cắt |
| `TD_HangDau` | Ô đầu tiên của bảng tính trong TinhDam | Biết bảng bắt đầu ở hàng nào |
| `TM_Chon` | TM_Dam!C6 | Đặt lần lượt từng mặt cắt để in / xuất |
| `TM_Idx` | TM_Dam!D6 | Kiểm tra mặt cắt hợp lệ |
| `HS_*` | Ô nhập (ở TinhDam hoặc THDL) | Đẩy giá trị từ `00_HoSoDuAn` vào (kiến trúc mục 4.2) |
| `VL_*` | Vật liệu tính ra | Đọc khi xuất Word |
| `BT_*`, `DA_*` | 00_ThongTin | Header, Rev, mã băm |

Tên sheet cố định: `BEAM FORCES`, `BEAM FORCES TT`, `BEAM FORCES DH`, `FRAME SECTION PROPERTIES`, `FRAME ASSIGNMENTS SUMMARY`, `LocNoiLuc`, `TinhDam`, `TM_Dam`, `THDL`, `00_ThongTin`.

## 3. Các lệnh add-in dự kiến

| Lệnh | Việc | Đọc / ghi |
|---|---|---|
| Lấy nội lực ETABS | Đọc qua CSI API, ghi 3 sheet BEAM FORCES và 2 sheet FRAME | Ghi |
| Lọc nội lực | Lọc y chang DCE từ BEAM FORCES vào LocNoiLuc | Ghi |
| In thuyết minh | Lặp `TD_Khoa` → đặt `TM_Chon` → tính lại → xuất PDF từng mặt cắt hoặc gộp một file | Ghi ô `TM_Chon`, xuất file |
| Xuất Word | Như trên nhưng điền mẫu Word có content controls (kiến trúc mục 11) | Xuất file |
| Ẩn/hiện cột theo cách tính FS | Thu gọn nhóm cột As hoặc Mu theo `HS_CachTinhFS` | Định dạng |
| Đẩy tham số dự án | Ghi `HS_*`, `DA_*` từ `00_HoSoDuAn`, cập nhật mã băm | Ghi |

## 4. Quy ước để không phải sửa file khi có add-in

1. Add-in tìm ô theo **tên vùng và tên sheet**, không theo địa chỉ ô cố định. Thêm hoặc dời cột trong TinhDam không làm hỏng add-in.
2. File vẫn là **.xlsx**; add-in là file `.xll` cài riêng. Người không cài add-in vẫn mở, xem và in được.
3. Khi đổi bố cục bảng tính thì giữ nguyên các tên ở mục 2.
