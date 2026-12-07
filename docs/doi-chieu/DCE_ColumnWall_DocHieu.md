# Đọc hiểu toàn bộ file DCE tính cột, vách (08. DCE_ColumnWall_2020.xlsm)

> Đọc ngày 01/12/2026. Đọc tĩnh trên bản sao: ô, công thức, ghi chú ô, đồ thị, VBA. **Không mở Excel, không chạy macro hay add-in, không dịch ngược add-in.**
> Theo kiến trúc mục 13 (D5), file này là **bản đặc tả**: không chép mã VBA, công thức hay mẫu của DCE. Công thức của bảng tính CC1 viết lại từ TCVN 5574:2018.
> Chi tiết cách tính cột và số liệu đối chiếu: [DCE_Column_DacTa.md](DCE_Column_DacTa.md). Mục 8 dưới đây ghi các phát hiện mới hơn bản đó.

## 1. Bức tranh chung

File gồm bốn tầng việc. Mũi tên "add-in" là phần chạy bằng lệnh của DCE, **không nằm trong file** (file không có nút bấm, không có ribbon riêng).

| Bước | Từ → đến | Ai làm | Thấy trong file |
|---|---|---|---|
| 1. Lấy số liệu | ETABS → `PIERFORCES`, `PIERSECTION`, `STORY DATA` | add-in | Chỉ thấy dữ liệu |
| 2. Khai thép | `ColumnDesign`, `WallDesign` | kỹ sư, có tự đề xuất số thanh | Công thức ô |
| 3. Tính | uốn dọc, biểu đồ tương tác, cắt | add-in + công thức ô | Cắt là công thức gọi hàm; nén uốn ghi giá trị tĩnh (bản dự án mới hơn gọi hàm ngay trong ô) |
| 4. Xuất | `TM Column`, `TM Wall`; `Column Detail`, `Wall Detail` cho bản vẽ AutoCAD | VBA cũ + add-in | Dữ liệu |

Nội lực SAP2000, SAFE: file không có chỗ nhận riêng.

## 2. Thành phần của file

| Thành phần | Số lượng | Ghi chú |
|---|---|---|
| Sheet | 13 (4 hiện: `WallDesign`, `ColumnDesign`, `Wall Detail`, `Column Detail`) | Không sheet nào khóa |
| Module VBA | 3 có mã (`DCE_Function`, `InTMTT`, `GopPier`) + `ThisWorkbook` | Module của 13 sheet trống; không có UserForm |
| Hàm add-in được gọi trong ô | 7 (bản dự án mới hơn: thêm 3) | Mục 5 |
| Đồ thị | 2 trên `Design`: biểu đồ tương tác (O, A, B) và mặt cắt bố trí thép | |
| Ảnh | Logo trên `Design`; trên `TinhCat` là ảnh viết tay giải thích σ = N / (Ab + (Es/Eb)·As) | |
| Ghi chú ô | 4 sheet nhập | Mục 7, là tài liệu hướng dẫn nhập quan trọng |
| Danh sách chọn | `DATA` (tiêu chuẩn, tùy chọn Prokon, liên kết đầu), `Design` (tiêu chuẩn, loại tiết diện), `Wall Detail` | |
| Tên vùng | 70, trong đó 58 hỏng `#REF!`; không tên nào cần cho tính toán | Không mang sang CC1 |

## 3. Các sheet

### 3.1 Dữ liệu vào

| Sheet | Nội dung |
|---|---|
| `PIERFORCES` | Story, Column, Output Case, Station, P, V2, V3, T, M2, M3. File gốc là nội lực cột; file dự án vách là nội lực pier (Station `Top`, `Bottom`) |
| `PIERSECTION` | Story, Label, góc trục, chiều dài, tiết diện, kích thước, vật liệu, tọa độ |
| `STORY DATA` | Tên tầng, chiều cao, cao độ, tầng chủ, tầng tương tự, tên trong bản vẽ |
| `DATA_CORE` | Trống |

### 3.2 `DATA_CONCRETE&REBAR`

| Vùng cột | Nội dung |
|---|---|
| C–I | Bê tông TCVN: B, Rbn, Rb, Rbt, Eb |
| K–Q | Thép TCVN: Rsn, Rs, Rsc, Rsw, γs, Es (có cả mác cũ CI–CIII, AI–AIII) |
| S–AG | Bê tông Eurocode |
| AH–AL | Gộp cột, danh sách tổ hợp tính và tổ hợp động đất, tiền tố tên cột, tùy chọn tự động |
| AN–AP | **Tham số cài đặt** (mục 6) |
| AR–AS | Khai báo xuất Prokon (gồm "Column Braced", "Omit slenderness momen", "Allow angled neutral axis", liên kết hai đầu) |
| AU–AZ | Tọa độ chuột và thời gian chờ để điều khiển Prokon tự động |
| BB–BE | Tên file GenCol; thông số bóc khối lượng, nối thép, vùng tới hạn H/4 |
| BG–BL | Bảng số thanh theo cạnh (cột chữ nhật, cột tròn) |
| BN–BU | Bảng vùng biên vách: chiều dài biên đề xuất = max(0,15·L; 1,5·t), làm tròn lên bội số 50; số thanh biên, giữa |
| DB–EB | Vị trí đai móc, đai kín tăng cường theo số thanh |

### 3.3 `ColumnDesign` (một hàng một đoạn cột)

| Cột | Nội dung | Loại |
|---|---|---|
| A–F | Tên, từ tầng, đến tầng, cạnh X (t33), cạnh Y (t22), chiều cao | Vào |
| G–I | Hệ số chiều dài tính toán, lớp bảo vệ, đường kính | Vào |
| J–M | Số thanh X, Y, tổng, hàm lượng | Đề xuất, tính |
| N–T | Vật liệu | Tra bảng |
| U–Z | Tỷ số nén (giới hạn 0,65) | N nhập, kiểm |
| AA–AN | Đai, cắt hai phương | Hàm add-in |
| AO | Tên nhóm | Vào |
| AP–BB | Tổ hợp nguy hiểm, e0, Ncr, góc, M tính, **FS** | Add-in ghi |
| BC–BH | Tùy chọn, GenCol, FS Prokon | Phụ |

### 3.4 `WallDesign` (một hàng một đoạn vách)

| Cột | Nội dung |
|---|---|
| A–F | Pier, từ tầng, đến tầng, cạnh ngắn, cạnh dài, chiều cao |
| G–P | Chiều dài vùng biên, phần giữa, ψ, lớp bảo vệ, đường kính (một số, hoặc `biên/giữa`), số thanh biên theo cạnh dài, khoảng cách, số thanh theo bề dày, hàm lượng biên |
| Q–U | Số thanh giữa, khoảng cách, hàm lượng giữa, tổng số thanh, hàm lượng chung |
| V–AB | Vật liệu |
| AC–AF | Tỷ số nén (giới hạn 0,4) |
| AG–AT | Đai vòng, đai biên, đai móc, số nhánh; cắt phương chính và phương phụ |
| AU–BH | Tên nhóm; kết quả nén uốn giống cột (**FS** ở BH) |
| BI–BN | Tùy chọn, GenCol, FS Prokon |

File gốc đã lưu 12 đoạn (C14, C5, tiết diện 200×800); trong đó `TM Wall` có hàng FS < 1.

### 3.5 `Design` (kiểm chi tiết một đoạn)

Nhập một tiết diện (chữ nhật, tròn, vách): kích thước, bố trí thép, vật liệu. Bên phải trình bày từng bước: độ lệch tâm → D, Ncr → η → M*x, M*y. Bảng dưới liệt kê **mọi tổ hợp** kèm FS, lấy nhỏ nhất. Có 33 điểm biểu đồ tương tác, tọa độ từng thanh thép và hai đồ thị. Giá trị D do add-in ghi vào.

### 3.6 `TinhCat`

Kiểm cắt một tiết diện, **công thức để mở** theo (93)–(96) và 8.1.3.3.2. Đây là sheet duy nhất đọc được toàn bộ logic cắt.

### 3.7 `TM Column`, `TM Wall`

Bảng thuyết minh một trang ngang: thông tin dự án, ý nghĩa FS, lớp bảo vệ, ψ, rồi mỗi đoạn một hàng (bố trí thép, tổ hợp nguy hiểm, nội lực, FS, đai, cắt).

### 3.8 `Column Detail`, `Wall Detail` (dữ liệu triển khai bản vẽ)

| Nhóm | Nội dung |
|---|---|
| Cấu kiện | Pier, tầng đầu, tầng cuối, số tầng giống nhau, chiều cao, kích thước (vách thêm vùng biên) |
| Thép | Số thanh mỗi cạnh, hai lớp; đường kính (`biên/giữa`); đai bao, đai biên, đai móc dạng `T8-100/200` |
| Hình học nút | Cao dầm trái/phải, kích thước dầm giao, lệch trục, chiều dày sàn, lệch trục cột, góc quay |
| Nối, neo | Mã nối/không nối, chiều dài nối theo d, neo vào dầm; cao độ; chiều cao móng, thép neo móng |
| Bản vẽ | Tên nhóm, số lượng cấu kiện, vị trí nhánh đai ưu tiên, khoảng đai dày cách sàn, chiều dài cắt thép |
| Khối lượng | Thép dọc, đai, nối (kg) |
| Dầm giao | Tối đa 10 dầm |

## 4. VBA

| Thủ tục | Việc | Được dùng? | Ghi chú |
|---|---|---|---|
| `Workbook_Open` | Bật tính tự động, nạp add-in | Chạy khi mở file | |
| `EnsureDceAddinLoaded` | Tìm và nạp file `.xll` 32 hoặc 64 bit ở đường dẫn cố định `C:\Dce Pro\V.2020\` | Có | |
| `xlCalculation…` (4 thủ tục) | Tắt, bật cập nhật màn hình và tính toán | Được gọi bởi macro in | |
| `ThepX`, `ThepY` | Đề xuất số thanh theo bước khoảng 150 mm (cạnh ≤ 200 lấy 2; tròn chia chu vi) | Trùng tên hàm add-in; bản dự án vách gọi bản VBA | |
| `HamLuongThep`, `HamLuongThepVach` | Hàm lượng thép cột chữ nhật, tròn, vách (biên, giữa) | Không ô nào gọi | |
| `check_dai_khang_chan` | Tỷ số cơ học của cốt đai hạn chế biến dạng vùng biên (kiểu Eurocode 8), đọc chuỗi đai | Không ô nào gọi | Cường độ quy đổi từ B bằng đa thức; không mang sang |
| `check_ham_luong_dai_vs_hl_bung` | Hàm lượng đai bụng ≥ max(0,1 %; 25 % hàm lượng thép đứng) | Không ô nào gọi | |
| `InTMDangBangColumn`, `InTMDangBangWall` | Chép bảng tính sang sheet thuyết minh, đặt vùng in | **Không chạy được trên file này** | Gọi sheet `Column design`, `Wall design` (có dấu cách) trong khi tên thật viết liền; địa chỉ cột theo bố cục cũ |
| `Gop_Pier_Column`, `Gop_Pier_Wall` | Gộp tên các cấu kiện có dữ liệu triển khai giống hệt nhau | Không rõ | **Có vẻ cũ:** xóa vùng `AF9:AJ100` rồi ghi kết quả, trong khi bố cục hiện tại cột AF là "As bố trí" |

Chú thích tiếng Việt trong VBA lỗi bảng mã.

## 5. Hàm add-in

Mã nằm trong `DCE Excel-AddIn64.xll`, **không đọc**. Dưới đây là tham số suy từ công thức ô.

| Hàm | Đầu vào | Đầu ra | Mức hiểu |
|---|---|---|---|
| `ThepX` (4), `ThepY` (3) | Tên cấu kiện, cạnh, (cạnh kia), bước 150 | Số thanh | Có bản VBA cùng tên |
| `TimBtak` (2) | Chuỗi ψ, phương `"X"`/`"Y"` | Hệ số chiều dài tính toán từng phương (nhận dạng `β1/β2`) | Suy từ ghi chú ô |
| `TinhHamLuongTrenDuongKinh` (1) | Danh sách đường kính thanh | Tổng diện tích thép | Suy từ cách dùng |
| `Column_TCVN_TinhCat` (19) | Hai cạnh, chiều cao, đường kính dọc, lớp bảo vệ, hàm lượng, Rb, Rbt, đai ngoài, đai trong, ngưỡng đường kính, hai Rsw, số nhánh, N, a, Eb, Es | [Q] | Khớp logic `TinhCat` ở các hàng đã thử |
| `Wall_TCVN_TinhCatPhuongChinh` (17) | Như trên, chỉ đai vòng; N, a | [Q] trong mặt phẳng vách | Khớp đoạn đã thử: Qb ≤ 2,5·Rbt·b·h0 cộng 0,75·qsw·h0 khi a = 0 |
| `Wall_TCVN_TinhCatPhuongPhu` (20) | Thêm đai biên, đai móc, số nhánh đai móc | [Q] ngoài mặt phẳng | Khớp đoạn đã thử |
| `BDTT_TCVN_COLUMN` (20) *(bản mới hơn)* | N, M33, M22, hai cạnh, số thanh X, Y, đường kính, lớp bảo vệ, chiều cao, ψ, Rb, γb, Eb, Rsn, γs, Es, **tên đại lượng cần lấy**, bỏ mô men độ mảnh, **cho trục trung hòa nghiêng** | `e0_x`, `e0_y`, `Ncr_x`, `Ncr_y`, `GocXoay`, `Mttx`, `Mtty`, `Mdesign`, `FS` | Tái lập được (mục 8) |
| `BDTT_TCVN_COTTRON` (16) | Như trên cho cột tròn, không có hai tùy chọn cuối | Như trên | Chưa kiểm |
| `BDTT_EC_COLUMN` (20) | Bản Eurocode | `Maddx`, `MimpQDX`… | Ngoài phạm vi |

Tên đối số do add-in đăng ký có thể xem trong hộp thoại **fx** của Excel khi add-in đã nạp. Việc đó do kỹ sư tự làm.

## 6. Tham số cài đặt (file gốc)

| Tham số | Giá trị | Dùng cho |
|---|---|---|
| Tiêu chuẩn | TCVN (chọn được Eurocode) | Toàn file |
| Mác thép dọc | CB500 | |
| γs, γc, αcc (EC) | 1,15; 1,5; 0,85 | Eurocode |
| FS yêu cầu | 1 | Ngưỡng |
| γb | 0,85 | Nén uốn TCVN |
| γc, αcc cho tỷ số nén | 1,2; 1 | Kiểm tỷ số nén |
| Đường kính tự chọn | 14, 16, 20, 25, 32 | Tự chọn thép |
| Đai d ≤ 8; d > 8 | CB240-T (170); CB400-V (280) | Cắt |
| Tiêu chuẩn Prokon | file gốc Eurocode 2; file dự án SP 63.13330.2018 | Xuất Prokon |
| `Omit Slenderness momen` | 0 | Truyền vào hàm biểu đồ tương tác |
| **`Allow angled neutral axis`** (`AO27`) | **0** | Truyền vào hàm biểu đồ tương tác |
| Tính đai theo TCVN | file gốc 0; file dự án 1 | |
| Khoảng cách a tính tới H/2; bước nhảy a của pier | 1; 200 mm | Cắt |

## 7. Quy tắc nhập (từ ghi chú ô)

| Ô nhập | Quy tắc |
|---|---|
| ψ | `β1/β2`: β1 cho phương gây thêm M22, β2 cho M33 |
| Lớp bảo vệ | Tính đến mép thép chủ gần nhất |
| Số thanh cột | Số âm: thép dồn về hai đầu cạnh tương ứng |
| Đường kính vách | `32/20`: biên 32, giữa 20 |
| Tên cấu kiện | Nhiều tên cách nhau bằng `;` |
| Đai | `T8-100/200`: dày/thưa |
| Vị trí nhánh đai | `3;5` đai móc tại thanh 3 và 5; `2-6` đai kín từ thanh 2 đến 6 |
| Nối thép | `0/40` nối tại tầng, dài 40d; `1` không nối; `2/30` neo vào dầm 30d; các biến thể dùng dấu gạch đứng |
| Cắt chẵn thép | Liệt kê chiều dài thanh |
| Rsc | Ghi chú nêu thép chịu nén trên 400 MPa lấy 400, **nhưng bảng và đường tương tác dùng 435** cho CB500 |

## 8. Cách tính và các phát hiện

Tóm tắt (chi tiết ở bản đặc tả cột):

1. e0 = max(M/N; H/600; cạnh/30; 10 mm), áp đồng thời hai phương. Với vách, h/30 lấy theo cả chiều dài vách.
2. D = kb·Eb·I + 0,7·Es·Is; kb theo (47) với δe chặn 0,15 đến 1,5; **φL hằng số** (2,0 trong các bảng thuyết minh đã kiểm).
3. η = 1/(1 − N/Ncr) khi L0/i ≥ 14.
4. M gộp = √(M*x² + M*y²), một góc α; FS = OB/OA trên đường tương tác 33 điểm, nội suy thẳng.

**Đã tái lập khớp** (e0, Ncr, M tính): 14 đoạn cột của file gốc (700×200); file dự án `VACH W1` gồm 11 đoạn vách 200×5000 và 142 hàng sheet cột (12 kích thước chữ nhật).

**Đường tương tác khi `AO27` = 0:** mô hình sau khớp FS trong 2,5 % trên 142 hàng cột và 11 đoạn vách của file dự án: khối ứng suất chữ nhật 0,8x, tiết diện phẳng, **trục trung hòa nghiêng đúng bằng góc α của mô men gộp** (không tìm góc để mô men chịu được cùng hướng mô men tác dụng), so hình chiếu mô men chịu được lên hướng α. Mô tả "trục trung hòa gần vuông góc cạnh dài" ở bản đặc tả cột là mô tả cũ, kém chính xác hơn.

Tính uốn xiên tìm đúng góc trục trung hòa cho FS thấp hơn: ở `VACH W1` từ 1,78 đến 2,54 (DCE 2,58 đến 32,95); ở sheet cột của file dự án có 14 hàng FS DCE ≥ 1 trong khi trị tự tính < 1. Các số tự tính **chưa được kỹ sư kiểm**; chưa chạy thử DCE với `AO27` = 1.

## 9. Những gì chưa đọc được

- Mã trong add-in và các lệnh trên ribbon của DCE (lấy nội lực ETABS, chạy kiểm, vẽ AutoCAD, hộp thoại `DCESETUP`).
- Cách add-in lọc tổ hợp và chọn khoảng cách a khi cắt.
- Cột tròn, Eurocode: không có số liệu đã kiểm.
- Cách dữ liệu `Detail` thành bản vẽ (nằm trong phần AutoCAD của DCE).
- Quy ước trục t2, t3 trên mô hình ETABS.
