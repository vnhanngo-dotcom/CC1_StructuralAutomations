# Đặc tả rút từ file DCE tính cột (DCE_ColumnWall_2020.xlsm)

> Đọc ngày 01/12/2026, bản `C:\Dce Pro\Excel\File V.2020\08. DCE_ColumnWall_2020.xlsm`.
> Đọc tĩnh trên bản sao: công thức ô, giá trị đã lưu và VBA. **Không mở Excel, không chạy macro hay add-in.**
> Theo kiến trúc mục 13 (D5), DCE **chỉ dùng làm đặc tả và đối chiếu**. Không chép mã VBA, công thức hay template của DCE. Công thức của bảng tính CC1 viết lại từ TCVN 5574:2018.
> Phạm vi: **chỉ phần cột**. Phần vách (`WallDesign`, `Wall Detail`, `TM Wall`) chưa đọc.

Mức tin cậy ghi trong tài liệu:

| Nhãn | Nghĩa |
|---|---|
| **[Ô]** | Đọc trực tiếp từ công thức trong ô |
| **[Khớp số]** | Không thấy công thức; suy ra rồi tính lại khớp số đã lưu |
| **[Suy đoán]** | Gần khớp hoặc chưa đủ dữ liệu; phải chạy thử trên DCE |

## 1. Kết luận chính

1. **Phần tính quan trọng nằm trong add-in** `C:\Dce Pro\V.2020\DCE Excel-AddIn64.xll`: biểu đồ tương tác, cắt (`Column_TCVN_TinhCat`), hệ số chiều dài tính toán (`TimBtak`), số thanh khi ngoài bảng tra. File không có mã tính N–M.
2. Cột tính theo **một tiết diện chữ nhật hoặc tròn, thép đều chu vi, một đường kính**. Kiểm hai tiết diện đầu và chân của mỗi đoạn.
3. Uốn dọc, độ lệch tâm và mô men tính: **tái lập khớp tuyệt đối trên 14/14 đoạn cột** trong file.
4. Uốn xiên: gộp `M = √(Mx² + My²)` rồi tra trên một đường tương tác. **Đường này cao hơn khả năng chịu uốn xiên em tự tính**: 3/14 đoạn DCE báo đạt (FS ≥ 1) nhưng tính uốn xiên ra FS < 1 (mục 8). Đây là phát hiện từ một file, tiết diện dẹt 700×200; cần chạy thử trên DCE để xác nhận.
5. Nhãn điều khoản trong file lẫn giữa TCVN 2012 và 2018.

## 2. Cấu trúc file

| Sheet | Hiện | Vai trò |
|---|---|---|
| `DATA_CONCRETE&REBAR` | Ẩn | Bảng vật liệu TCVN và EC, tham số chung, bảng số thanh theo cạnh, vị trí đai phụ |
| `PIERFORCES` | Ẩn | Nội lực từ ETABS: Story, Column, Output Case, Station, P, V2, V3, T, M2, M3. Tên sheet là "pier" nhưng bố cục là bảng nội lực **cột** |
| `PIERSECTION` | Ẩn | Tiết diện và tọa độ từng đoạn cột: Story, Label, góc trục, chiều dài, tên tiết diện, kích thước, vật liệu |
| `STORY DATA` | Ẩn | Tầng, chiều cao, cao độ, tầng tương tự |
| `ColumnDesign` | Hiện | **Bảng tính chính**: một hàng mỗi đoạn cột (tầng) |
| `Design` | Ẩn | Kiểm chi tiết một đoạn cột: từng bước TCVN, 33 điểm biểu đồ tương tác, FS của mọi tổ hợp |
| `TinhCat` | Ẩn | Kiểm cắt chi tiết một tiết diện, công thức mở |
| `TM Column` | Ẩn | Thuyết minh dạng bảng (có kết quả đã lưu của 14 đoạn) |
| `Column Detail` | Hiện | Dữ liệu vẽ và bóc thép cột |
| `WallDesign`, `Wall Detail`, `TM Wall`, `DATA_CORE` | | Vách, ngoài phạm vi |

File có ba module VBA liên quan: nạp add-in khi mở file, tính số thanh thép và hàm lượng, gộp cột giống nhau, in thuyết minh; thêm hai hàm kiểm đai vùng biên kháng chấn (công thức ô của `ColumnDesign` không gọi).

## 3. Dữ liệu vào và quy ước

- **Tiết diện đầu và chân:** `Station` nhỏ nhất là *Bottom*, lớn nhất là *Top*. Không xét tiết diện giữa. **[Khớp số]**
- **Dấu lực dọc:** đảo dấu P của ETABS, nén dương. **[Khớp số]**
- **Mô men:** DCE gọi `Mx` = M3 và `My` = M2. **[Khớp số]**
- **Ghép cạnh với mô men:** cạnh X (700, cột "X T33") đi với **M2** và V3; cạnh Y (200, "Y T22") đi với **M3** và V2. **[Khớp số]** File không cho biết t3/t2 của tiết diện ETABS: **phải kiểm trên mô hình** rằng M2 đúng là mô men gây uốn theo cạnh 700.
- **Tổ hợp:** chạy mọi tổ hợp, lấy tiết diện có FS nhỏ nhất ("Case nguy hiểm nhất"). **[Ô]**

## 4. Vật liệu và tham số

| Tham số | Giá trị trong file | Ghi chú |
|---|---|---|
| Bê tông | B22.5: Rb = 13, Rbt = 1,0, Eb = 29 000 MPa | Gõ sẵn trong bảng. Nội suy B20–B25 của Bảng 7, 10 cho Rbt = 0,975, Eb = 28 750 |
| γb | 0,85 | Nhân vào Rb (hệ số đổ bê tông theo phương đứng, γb3). Phần cắt dùng Rb = 13, Rbt = 1,0, **không nhân** |
| Thép dọc | CB500: Rs = Rsc = 435, Es = 200 000 | Bảng 13: Rsc = 400 chỉ khi xét tải ngắn hạn |
| Thép đai | d ≤ 8: CB240-T, Rsw = 170; d > 8: CB400-V, Rsw = 280 | Ngưỡng đường kính là tham số |
| Đường kính thép tự chọn | 14, 16, 20, 25, 32 | |
| Hệ số chiều dài tính toán ψ | 0,8 (theo từng hàng) | L0 = ψ·H, H là chiều cao đoạn cột (không trừ dầm) |
| Bảng vật liệu | Có cả thép cũ CI–CIII, AI–AIII | Không mang sang CC1 |

## 5. Bố trí thép dọc

- Số thanh mỗi cạnh tra bảng theo bề rộng cạnh (700 → 7, 200 → 2); ngoài bảng thì chia theo bước khoảng 150 mm, cạnh ≤ 200 lấy 2 thanh, kết quả luôn là số lẻ. Cột tròn: chu vi chia 150 mm. **[Ô]** + VBA
- Tổng số thanh chữ nhật = 2·nx + 2·ny − 4. Hàm lượng μ = As,tot / (Cx·Cy). **[Ô]**
- Tâm thanh cách mép: **a = c_bv + d/2** (30 + 8 = 38 mm với φ16). Đường kính đai không cộng vào. **[Khớp số]**

## 6. Nén lệch tâm: độ lệch tâm và uốn dọc

Chiều dài tính toán L0 = ψ·H. Hai phương tính độc lập.

| Bước | Cách DCE | TCVN 5574:2018 | Tin cậy |
|---|---|---|---|
| Lệch tâm ngẫu nhiên | ea = max(H/600; C/30), C là cạnh theo phương đang xét | 8.1.2.2.4 | [Ô] |
| Lệch tâm tính toán | e0 = max(M/N; ea; 10 mm), **áp đồng thời cả hai phương** | 8.1.2.2.4 | [Ô] |
| Độ cứng | D = kb·Eb·I + 0,7·Es·Is; Is gồm cả mô men quán tính riêng của từng thanh | (46) | [Khớp số] |
| kb | 0,15 / (φL·(0,3 + δe)), δe = e0/h, chặn dưới 0,15 | (47) | [Khớp số]; chặn trên 1,5 chưa gặp |
| φL | **Hằng số**, không tính theo tải dài hạn: `TM Column` dùng 2,0; sheet `Design` dùng 1,9 | (48): φL = 1 + ML1/ML ≤ 2 | [Khớp số]; không thấy ô đặt giá trị |
| Lực tới hạn | Ncr = π²·D / L0² | (45) | [Ô] |
| Hệ số uốn dọc | η = 1 khi L0/i < 14 (i = 0,288h); ngược lại η = 1/(1 − N/Ncr); N ≥ Ncr thì báo tăng tiết diện | (44), 8.1.2.1.2 | [Ô] |
| Mô men tính | M*x = N·η·e0 theo cạnh Y; M*y = N·η·e0 theo cạnh X | (41) | [Ô] |
| Mô men gộp | M = √(M*x² + M*y²), góc α = arctan(M*y / M*x) | Không có trong TCVN | [Ô] + [Khớp số] |

Hàng đoạn cột chân (H = 500 mm) vẫn tính như trên.

## 7. Biểu đồ tương tác và hệ số FS

- Add-in trả **33 điểm (N, M)** từ nén thuần đến kéo thuần, theo góc α của cặp nội lực. **[Ô]** (giá trị lưu)
- **Nén thuần** = Rb·(A − As) + Rsc·As. **[Khớp số]** tuyệt đối.
- **Kéo thuần** = −As·(Rs − Rb): vẫn trừ phần bê tông tại vị trí thanh thép ngay cả khi tiết diện chịu kéo, khác Rs·As của công thức (52) khoảng 2,5 %. **[Khớp số]** tuyệt đối.
- **FS = OB/OA** trên mặt phẳng (N, M): A là cặp nội lực (N, M gộp), B là giao của tia OA với đường tương tác, **nội suy thẳng giữa hai điểm liền kề**. FS ≥ 1 là đạt. **[Khớp số]** tuyệt đối.
- Điểm nén lớn thưa (từ 2 633 xuống 2 193 kN không có điểm giữa), nên nội suy thẳng ảnh hưởng đến FS ở vùng này.
- **Hình dạng đường tương tác [Suy đoán]:** gần khớp với mô hình khối ứng suất chữ nhật cao 0,8x, tiết diện phẳng, εcu = 0,0035, thanh thép trừ diện tích bê tông, **trục trung hòa gần vuông góc với cạnh dài** (nghiêng khoảng 5° trong mô phỏng) thay vì tìm góc nghiêng sao cho Mx/My đúng với nội lực. Sai số trên 31 điểm trung gian khoảng 2 kNm; FS mô phỏng thấp hơn DCE 0,2–2,4 % trên 14 đoạn.

## 8. Uốn xiên: chênh lệch phát hiện

Em tự tính lại với cùng vật liệu, cùng thép, cùng N và M*x, M*y: tiết diện phẳng, khối chữ nhật 0,8x, **xoay trục trung hòa đến khi hướng mô men chịu được trùng hướng mô men tác dụng** (góc trục trung hòa tìm được khoảng 23–27° ở đoạn chân cột C14).

- Tại cùng N = 800–1 500 kN (đoạn chân C14, hướng mô men 79,6°): khả năng chịu mô men theo DCE là 249–313 kNm, tự tính là 194–234 kNm.
- Theo FS (kéo tia OA): DCE cao hơn **4–14 %** (cột cuối bảng mục 12).
- Ba đoạn đổi kết luận: C14 Base–Tret (1,009 → 0,966), C14 Tang Lung–Lau 1 (1,023 → 0,938), C5 Tret–Tang Lung (1,062 → 0,985).
- Kiểm thêm đoạn C14 Base–Tret bằng mô hình biến dạng với biểu đồ bê tông hai đoạn thẳng (8.1.2.7): FS = 0,953, cùng phía.

Giới hạn của kết luận: tính tự viết (`tools/c01/kiem_dce_cot.py`), **chưa được kỹ sư kiểm**; chỉ một tiết diện dẹt, nơi ảnh hưởng uốn xiên lớn; số DCE là số đã lưu trong file, chưa chạy lại.

**Bài thử đề nghị trên DCE:** một cột vuông và một cột 700×200, giữ nguyên N và độ lớn M, đổi góc mô men 90°, 75°, 60°, 45°; so FS với bảng tính độc lập.

## 9. Lực cắt

Kiểm riêng hai phương: V2 (cao tiết diện = cạnh Y), V3 (cao tiết diện = cạnh X). Mỗi phương có số nhánh đai, N đi kèm và khoảng cách a đến gối. Logic dưới đây đọc từ sheet `TinhCat` **[Ô]** và khớp [Q] đã lưu ở các hàng đã thử **[Khớp số]**.

| Thành phần | Cách DCE | TCVN 5574:2018 |
|---|---|---|
| h0 | h − c_bv − d_đai/2 (khác phần nén lệch tâm) | |
| Bê tông | Qb = 0,5·Rbt·b·h0 khi a ≥ 2,5h0; nhân 2,5/(a/h0) khi a < 2,5h0; kẹp trong [0,5; 2,5]·Rbt·b·h0 | (94), 8.1.3.3.1 |
| Đai | Qsw = qsw·h0; bỏ qua đai khi qsw < 0,25·Rbt·b | (95), (96) |
| a < h0 | Qsw nhân a/h0, **không có chặn dưới**: a = 0 thì đai bằng 0. (Dầm D01 đang chặn 0,75) | 8.1.3.3.1 |
| Lực dọc φn | σ = N / (A − As + αs·As): 1 + σ/Rb; 1,25; 5·(1 − σ/Rb) theo ba khoảng | 8.1.3.3.2 |
| Lực kéo | Lấy trị tuyệt đối của N, **không có nhánh kéo** 1 − σt/(2Rbt) | 8.1.3.3.2 |
| Chặn sau φn | Qb·φn lại bị kẹp về tối thiểu 0,5·Rbt·b·h0, nên φn < 1 không làm giảm xuống dưới mức này | |
| Dải bê tông | Không thấy kiểm Q ≤ 0,3·Rb·b·h0 | (88) |
| Kết luận | [Q] = Qb + Qsw; đạt khi cả hai phương đạt | (93) |

Tham số: có lựa chọn "khoảng cách a tính tới H cột/2" và bước nhảy a = 200 mm; cách chọn a cho từng tổ hợp nằm trong add-in, **chưa rõ**.

## 10. Kiểm khác

- **Tỷ số nén:** ν = N / (Cx·Cy·fck·αcc/γc), fck lấy theo bảng EC cho B22.5 = 20,11 MPa, αcc = 1, γc = 1,2; không đạt khi ν > 0,65. **[Ô]** Ô lực N của phần này trống trong file đã lưu. Giới hạn cần đối chiếu TCVN 9386-1:2025.
- **Cấu tạo:** chưa thấy kiểm hàm lượng tối thiểu (10.3.3.1), khoảng cách thanh (10.3.3.3) hay bước đai (10.3.4.4) trong công thức ô.

## 11. Bố cục `ColumnDesign` (học được)

| Cột | Nội dung |
|---|---|
| A–F | Tên cột, từ tầng, đến tầng, cạnh X, cạnh Y, chiều cao |
| G–M | ψ, lớp bảo vệ, đường kính, số thanh X, Y, tổng số, hàm lượng |
| N–T | Bê tông (Rb, Eb), thép (Rsn, γs, Es) |
| U–Z | Tỷ số nén |
| AA–AC | Rbt, đai ngoài, đai trong (ví dụ `T8-100/200`) |
| AD–AH, AI–AM | Cắt V2 và V3: số nhánh, V, N đi kèm, a, [Q] |
| AN, AO | Kết luận đai; tên nhóm |
| AP–BB | Tổ hợp nguy hiểm: N, Mx, My, e0x, e0y, Ncr_x, Ncr_y, góc, Mx tính, My tính, M, **FS** |
| BC–BH | Tùy chọn, file GenCol, FS Prokon (nhỏ nhất, đỉnh, giữa, chân) |

Trong file đã lưu, các cột AP–BH của `ColumnDesign` trống; kết quả nằm ở `TM Column`.

## 12. Số liệu đối chiếu (14 đoạn cột trong file)

Chung: 700×200, B22.5, CB500, lớp bảo vệ 30, 14 thanh (7×2), ψ = 0,8, φL = 2,0, γb = 0,85. Mx = M3, My = M2 (mô men từ ETABS, chưa nhân uốn dọc). "FS mô phỏng DCE" và "FS uốn xiên tự tính" do `tools/c01/kiem_dce_cot.py` tính; số in đậm ở cột cuối là FS < 1.

### 12.1 Nén lệch tâm

| Cột | Đoạn | H (mm) | φ | N (kN) | Mx (kNm) | My (kNm) | e0x (mm) | e0y (mm) | Ncr_x (kN) | Ncr_y (kN) | M tính (kNm) | **FS DCE** | FS mô phỏng DCE | FS uốn xiên tự tính |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C14 | Base–Tret | 500 | 16 | 2229,8 | -6,32 | 121,30 | 54,40 | 10,00 | 2756482 | 232966 | 123,33 | **1,009** | 1,007 | **0,966** |
| C14 | Tret–Tang Lung | 3000 | 20 | 2022,7 | -13,27 | 211,72 | 104,67 | 10,00 | 92434 | 7689 | 213,49 | **1,154** | 1,144 | 1,075 |
| C14 | Tang Lung–Lau 1 | 3000 | 16 | 1652,8 | -21,31 | 221,25 | 133,87 | 12,89 | 72595 | 6471 | 223,10 | **1,023** | 1,015 | **0,938** |
| C14 | Lau 1–Lau 2 | 3600 | 16 | 1277,4 | -14,93 | 196,33 | 153,69 | 11,69 | 48771 | 4494 | 202,69 | **1,218** | 1,202 | 1,125 |
| C14 | Lau 2–Lau 3 | 3600 | 16 | 911,6 | -14,21 | 180,56 | 198,07 | 15,58 | 45674 | 4494 | 185,10 | **1,472** | 1,449 | 1,337 |
| C14 | Lau 3–San Thuong | 3600 | 16 | 560,4 | -13,37 | 153,36 | 273,66 | 23,87 | 41708 | 4494 | 156,20 | **1,924** | 1,888 | 1,692 |
| C14 | San Thuong–Mai | 3600 | 16 | 206,0 | 9,92 | -161,66 | 784,85 | 48,15 | 30705 | 4044 | 163,09 | **1,943** | 1,916 | 1,786 |
| C5 | Base–Tret | 500 | 20 | 2458,3 | -2,00 | -115,27 | 46,89 | 10,00 | 3327624 | 276821 | 117,86 | **1,161** | 1,159 | 1,105 |
| C5 | Tret–Tang Lung | 3000 | 20 | 2226,6 | -9,04 | -224,97 | 101,04 | 10,00 | 92434 | 7689 | 227,14 | **1,062** | 1,055 | **0,985** |
| C5 | Tang Lung–Lau 1 | 3000 | 20 | 1819,3 | -15,98 | -240,85 | 132,38 | 10,00 | 88648 | 7689 | 242,02 | **1,163** | 1,148 | 1,087 |
| C5 | Lau 1–Lau 2 | 3600 | 16 | 1410,3 | -8,77 | -215,56 | 152,85 | 10,00 | 48837 | 4494 | 222,92 | **1,106** | 1,092 | 1,033 |
| C5 | Lau 2–Lau 3 | 3600 | 16 | 1008,3 | -7,16 | -202,51 | 200,83 | 10,00 | 45504 | 4494 | 207,50 | **1,323** | 1,298 | 1,243 |
| C5 | Lau 3–San Thuong | 3600 | 16 | 617,9 | -5,75 | -177,01 | 286,46 | 10,00 | 41156 | 4494 | 179,85 | **1,699** | 1,658 | 1,603 |
| C5 | San Thuong–Mai | 3600 | 16 | 216,4 | 5,77 | 180,45 | 833,83 | 26,68 | 30217 | 4494 | 181,85 | **1,743** | 1,713 | 1,684 |

### 12.2 Lực cắt (kết quả DCE)

N âm là nén (quy ước ETABS). Đai trong: `T8-100/200`, 2 nhánh mỗi phương.

| Cột | Đoạn | Đai ngoài | V2 (kN) | N đi kèm | a (mm) | [Q2] | V3 (kN) | N đi kèm | a (mm) | [Q3] | Kết luận |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C14 | Base–Tret | T10-100/100 | -42,84 | -2065,3 | 0 | 57,75 | 105,11 | -2229,8 | 0 | 66,50 | FAIL |
| C14 | Tret–Tang Lung | T8-100/200 | -12,28 | -1861,8 | 1300 | 58,10 | 139,71 | -2022,7 | 0 | 103,77 | FAIL |
| C14 | Tang Lung–Lau 1 | T8-100/200 | -18,89 | -1539,4 | 1300 | 70,83 | 148,51 | -1647,8 | 1300 | 138,20 | FAIL |
| C14 | Lau 1–Lau 2 | T8-100/200 | -12,66 | -1203,9 | 1600 | 72,62 | 113,39 | -1271,3 | 1600 | 143,54 | OK |
| C14 | Lau 2–Lau 3 | T8-100/200 | -11,70 | -871,4 | 1600 | 72,62 | 105,57 | -905,4 | 1600 | 143,54 | OK |
| C14 | Lau 3–San Thuong | T8-100/200 | -10,19 | -542,2 | 1600 | 72,62 | 89,04 | -554,2 | 1600 | 143,54 | OK |
| C14 | San Thuong–Mai | T8-100/200 | -9,14 | -204,2 | 3200 | 63,93 | 97,37 | -212,1 | 1600 | 133,44 | OK |
| C5 | Base–Tret | T8-100/200 | 19,90 | -2021,5 | 100 | 75,83 | -127,46 | -2458,3 | 0 | 66,60 | FAIL |
| C5 | Tret–Tang Lung | T8-100/200 | -8,81 | -2093,8 | 0 | 58,10 | -149,52 | -2226,6 | 0 | 66,60 | FAIL |
| C5 | Tang Lung–Lau 1 | T8-100/200 | -14,21 | -1720,4 | 1300 | 58,82 | -161,21 | -1814,3 | 1300 | 124,69 | FAIL |
| C5 | Lau 1–Lau 2 | T8-100/200 | -8,65 | -1343,5 | 1600 | 72,62 | -123,66 | -1404,1 | 1600 | 143,54 | OK |
| C5 | Lau 2–Lau 3 | T8-100/200 | -7,35 | -969,2 | 1600 | 72,62 | -117,16 | -1002,2 | 1600 | 143,54 | OK |
| C5 | Lau 3–San Thuong | T8-100/200 | -5,75 | -597,9 | 1600 | 72,62 | -101,64 | -611,8 | 1600 | 143,54 | OK |
| C5 | San Thuong–Mai | T8-100/200 | -5,76 | -212,7 | 3200 | 64,17 | -111,75 | -222,6 | 1600 | 133,79 | OK |

Số liệu trong `TM Column` không trùng hoàn toàn với trạng thái hiện tại của `ColumnDesign` (đai đoạn chân C14 khác) và φL khác sheet `Design`: hai phần được chạy ở hai thời điểm.

## 13. Điểm cần kỹ sư chốt trước khi viết công thức CC1

| # | Vấn đề | DCE | Đề xuất cho CC1 |
|---|---|---|---|
| 1 | Uốn xiên | Gộp √(Mx² + My²), đường tương tác gần một phương | Mô hình biến dạng phi tuyến 8.1.2.7, tìm đúng góc trục trung hòa; hiện thêm FS kiểu DCE để đối chiếu |
| 2 | φL | Hằng số 2,0 hoặc 1,9 | Tính theo (48) từ tổ hợp dài hạn; cho phép nhập đè |
| 3 | e0 tối thiểu | Cả hai phương cùng lúc | Chốt theo cách hiểu 8.1.2.2.4 |
| 4 | Vật liệu B22.5 | Rbt = 1,0; Eb = 29 000 | Nội suy như D01 (0,975; 28 750) |
| 5 | γb, Rsc | γb = 0,85; Rsc = 435 | Cho chọn γb1, γb3; Rsc theo thời hạn tải (Bảng 13) |
| 6 | Chiều dài tính toán | ψ·H cả tầng, một ψ | ψ riêng hai phương, chọn H tính toán |
| 7 | Cắt khi a < h0 | Đai nhân a/h0 không chặn | Chặn 0,75 như D01 |
| 8 | Cắt khi cột chịu kéo, dải bê tông | Không có | Thêm theo 8.1.3.3.2 và (88) |
| 9 | Kéo thuần | As·(Rs − Rb) | Theo TCVN |
| 10 | Cấu tạo, tỷ số nén kháng chấn | Hầu như không kiểm | Thêm 10.3; tỷ số nén theo TCVN 9386-1:2025 |

## 14. Chưa đọc hoặc chưa kiểm

- Phần vách.
- Công thức trong add-in; cột tròn (không có số liệu đã lưu); tiêu chuẩn Eurocode.
- Cách DCE lọc nội lực để chọn tổ hợp cắt và khoảng cách a.
- Nguồn giá trị φL.
- Quy ước trục t2/t3 trên mô hình ETABS.
