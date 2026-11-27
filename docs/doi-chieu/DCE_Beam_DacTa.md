# Đặc tả rút từ file DCE tính dầm (DCE_Beam_2020.xlsm)

> Đọc ngày 27/11/2026, bản `C:\Dce Pro\Excel\File V.2020\09. DCE_Beam_2020.xlsm`.
> Theo kiến trúc mục 13 (D5), DCE **chỉ dùng làm đặc tả và đối chiếu**. Tài liệu này ghi bố cục, luồng dữ liệu và tham số học được. Không chép mã VBA, công thức hay template của DCE. Công thức của bảng tính CC1 viết lại từ TCVN 5574:2018.

## 1. Kết luận chính

1. **Phần tính thật nằm trong add-in biên dịch** `C:\Dce Pro\V.2020\DCE Excel-AddIn64.xll`, gọi qua các hàm `_xll.Beam_*`. Không xem được công thức bên trong; chỉ thấy tham số đầu vào và kết quả.
2. **VBA trong file là mã cũ**: chú thích ghi TCVN 5574:2012 (φb2 = 2, φb3 = 0,6, φb4 = 1,5); module tính võng nứt trỏ tới sheet `TongHopDL` không có trong file. Có lỗi: hai hàm tính cốt dọc gán `Rsc` bằng `Rs`. **Không dùng VBA này làm cơ sở.**
3. Khi mở file, `Workbook_Open` tự nạp add-in DCE. Không có mã tải mạng hay ghi file.
4. Hơn 300 vùng tên rác (`#REF!`, tên rác từ file khác). Bảng tính CC1 không mang sang.

## 2. Cấu trúc file

| Sheet | Hiện | Vai trò |
|---|---|---|
| `ProgramName`, `BEAM FORCES`, `FRAME SECTION PROPERTIES`, `FRAME ASSIGNMENTS SUMMARY`, `POINT COORDINATES`, `BEAM CONNECTIVITY DATA`, `PIERSECTION`, `Gird` | Ẩn | Bảng xuất thô từ ETABS (ví dụ ETABS 2015, đơn vị kN-m). `BEAM FORCES`: Story, Beam, Combo, Station, P, V2, V3, T, M2, M3 |
| `NoiLuc` | Ẩn | Bao nội lực theo từng dầm ETABS, chia 3 vùng **Start / Mid / End** theo tỷ lệ nhịp (gối 0,25L, nhịp 0,125L lấy từ tham số). Ba bảng: tính bền, nứt-võng ngắn hạn, nứt-võng dài hạn. Mỗi vùng: M min, M max, Q, T kèm M và Q đồng thời |
| `THDL` | Ẩn | Tham số chung: tiêu chuẩn (TCVN/EC), bê tông, thép, lớp bảo vệ, giới hạn nứt, hệ số an toàn thép chọn, hàm lượng tối thiểu, độ ẩm, tải dài hạn, bảng vật liệu và bảng đai theo bề rộng dầm |
| `BanVe` | Hiện | Danh sách dầm từ bản vẽ CAD: tên dầm-nhịp, kích thước, chiều dài thông thủy, tọa độ CAD và ETABS, trục, gối. Ánh xạ dầm CAD ↔ dầm ETABS |
| `TinhDam` | Hiện | **Sheet tính chính**: 3 hàng mỗi nhịp (Start, Mid, End), mỗi hàng một mặt cắt |
| `TM_CT_TCVN` | Ẩn | Thuyết minh chi tiết một dầm theo TCVN, có số điều khoản |
| `ThuyetMinh`, `BocTachKL` | Ẩn | Thuyết minh tổng, bóc khối lượng |
| `ThuVienChonThep` | Hiện | Thư viện tổ hợp thép theo bề rộng dầm (chạy suốt + 4 lớp), diện tích, trọng tâm, hàm lượng |
| `GiaCuongChanThep` | Hiện | Chiều dài chuẩn thép gia cường theo nhịp |
| `BEAM DCE`, `DCE_Pro_Beam`, `TM_AUTOCAD*`, `DL_DCE` | Ẩn/hiện | Dữ liệu cho vẽ CAD: thép trên/dưới theo vị trí, đai, neo, giật cấp, dầm giao, bảng thống kê thép |

## 3. Sheet tính chính `TinhDam` (bố cục học được)

Mỗi mặt cắt một hàng. Nhóm cột:

| Nhóm | Nội dung |
|---|---|
| Nhận dạng | Tên dầm-nhịp, mark, b, h, L, nhãn ETABS, vị trí Start/Mid/End |
| Trọng tâm cốt thép | a' (trên), a (dưới) tính từ lớp bảo vệ, đai, đường kính và số thanh từng lớp |
| Thép trên | M, [M], A's cần, As cần, chọn tối đa 5 lớp (n, d), As chọn, μ%, hệ số dư FS |
| Thép dưới | Như thép trên |
| Thép đai | Q, số nhánh, loại đai, d, s, Rsw, Es; [Qmax], s max, Q bê tông, s cấu tạo, [Q], kết luận |
| Xoắn | T, M và Q đồng thời, các khả năng chịu xoắn theo sơ đồ, kết luận |
| Thép giá, nứt, võng | Thép giá theo chiều cao dầm; M dài hạn và tổng tải; bề rộng vết nứt trên/dưới; độ võng và giới hạn |

Người dùng nhập tay: số thanh và đường kính từng lớp, đường kính và bước đai. Còn lại là công thức.

## 4. Tham số dùng chung (`THDL`)

Bê tông (Rb, Rbt, Rb,ser, Rbt,ser, Eb, γb), thép dọc và thép đai (Rs, Rsc, Rsw, Es), ξR tính từ εb2 và εs,el, μmax, lớp bảo vệ trên/dưới, khoảng hở giữa hai lớp thép, giới hạn nứt dài hạn/ngắn hạn trên/dưới, hệ số an toàn thép chọn, hàm lượng tối thiểu, loại tải thiết kế, độ ẩm môi trường, cấu tạo kháng chấn, tỷ lệ chia vùng gối/nhịp.

## 5. Điều nên làm khác trong bảng tính CC1

| DCE | CC1 |
|---|---|
| Tính trong add-in đóng | Công thức Excel thuần, biến trung gian để ở cột, gom nhóm và ẩn (theo yêu cầu kỹ sư, khớp mục 4.2 kiến trúc) |
| VBA ghi TCVN 5574:2012 | Mỗi công thức ghi số điều TCVN 5574:2018 |
| Đọc thẳng bảng ETABS bằng tên cột cố định | Bộ nối đổi ETABS / SAP2000 / SAFE về **một bảng nội lực chuẩn** (`IN_NoiLuc`) |
| Header, màu tự do | Header và màu theo quy định CC1 (kiến trúc mục 4.5, 18) |
| Vùng tên rác | Chỉ dùng vùng tên `HS_*`, `VL_*`, `DA_*`, `BT_*` |
