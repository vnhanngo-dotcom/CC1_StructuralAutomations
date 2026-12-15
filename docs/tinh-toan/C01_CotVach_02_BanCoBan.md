# C01 Cột, vách — bản cơ bản (một cặp nội lực, hàm Excel thuần)

> **Bản hiện hành: `templates/TCVN/C01_TCVN_RCColumnWall.xlsm` (= Column-Rev06).** Tên `CC1-TKB-CAL-S-Column-RevNN` và `C01_CotVach_banN` nhắc bên dưới là các bản cũ, đã bỏ khỏi `templates/`; lấy lại từ tag `C01-TCVN-rev06` (RevNN) hoặc `C01-TCVN-b5` (banN): `git show <tag>:templates/<tên file>`.
>
> Trạng thái: **bản 1, chờ kỹ sư kiểm**. Ngày 03/12/2026. File: `templates/CC1-TKB-CAL-S-Column-Rev00.xlsx`.
> Anh Huy yêu cầu (02–03/12/2026): bản tính cơ bản, không add-in, ưu tiên hàm Excel thuần; nhập thông số và **một cặp nội lực** như trang report; ra FS, góc mô men, biểu đồ tương tác theo góc đó; dùng mô hình biến dạng phi tuyến.
> Kết quả "OK/Not OK" là so sánh tự động FS với [FS]; kỹ sư kiểm và quyết định.

## 1. Cách dùng

1. Sao chép file sang thư mục dự án; không làm thẳng trong `templates/`.
2. Sheet `00_ThongTin`: tên dự án, người lập (header các sheet lấy từ đây).
3. Sheet `TinhCot`: nhập ô nền xám chữ xanh ở mục I (tiết diện, thép, vật liệu, tham số) và mục II (N, M33, M22).
4. Excel tự tính, khoảng 0,5 giây. Kết quả ở mục VI và hai đồ thị. In A4 đứng, 2 trang.

Không có macro, file `.xlsx`. Sheet `TT` chứa toàn bộ bảng tính trung gian (thớ bê tông, tọa độ thép, các vòng chia đôi), để soát khi cần.

## 2. Đầu vào

| Nhóm | Ô | Ghi chú |
|---|---|---|
| Tiết diện | Loại (Cột, Vách); Cx (đi với M22), Cy (đi với M33); c tới mép thép dọc; H; ψx, ψy | Vách: Cx là bề dày |
| Thép cột | nX, nY (số thanh mỗi cạnh, gồm thanh góc), d | Thép đều chu vi |
| Thép vách | Lb; nB, nG (số thanh mỗi mặt ở một vùng biên, ở phần giữa); dB, dG | Hai lớp theo bề dày |
| Vật liệu | Cấp bê tông (B15–B60, B22.5 nội suy), mác thép (CB240-T…CB600-V), γb1, γb3, có tải ngắn hạn hay không | Rsc lấy giá trị trong ngoặc Bảng 13 khi "Có" |
| Tham số | φL; lệch tâm ngẫu nhiên hai phương (Có/Không); [FS] | |
| Nội lực | N (nén dương), M33, M22 từ phần mềm, chưa kể uốn dọc | |

## 3. Cách tính

### 3.1 Uốn dọc (mục V, mỗi phương một cột)

L0 = ψ·H; i = C/√12; ea = max(H/600; C/30; 10); e0 = max(|M|/N; ea) (8.1.2.2.4); δe = e0/C kẹp [0,15; 1,5]; kb = 0,15/(φL·(0,3 + δe)) (47); D = kb·Eb·I + 0,7·Es·Is (46), Is = Σ As·y²; Ncr = π²D/L0² (45); η = 1 khi L0/i ≤ 14, ngược lại 1/(1 − N/Ncr) (44); M* = N·η·e0 (41). Khi N ≤ 0 (kéo): M* = |M|.

### 3.2 Độ bền tiết diện thẳng góc (mục VI, 8.1.2.7)

| Thành phần | Cách tính | Điều |
|---|---|---|
| Biến dạng | Tiết diện phẳng | 8.1.2.7.1 |
| Bê tông | Hai đoạn thẳng: σ = Rb·ε/εb1,red khi ε ≤ εb1,red = 0,0015; σ = Rb đến εb2. Bỏ qua bê tông chịu kéo | 6.1.4.3, 6.1.4.5 |
| Cốt thép | σ = Es·ε, kẹp trong [−Rs; Rsc]; trừ ứng suất bê tông tại vị trí thanh | 6.2.4 |
| Giới hạn | Thớ bê tông nén nhất εb,max = εb,u; nếu thanh thép kéo nhất vượt εs,u = 0,025 thì lấy εs,max = 0,025 | (70), (71) |
| εb,u khi toàn tiết diện nén | εb2 − (εb2 − εb0)·ε1/ε2 | (86) |
| Tích phân | Bê tông chia 40 × 40 thớ (đã kiểm: trùng lưới 200 × 200 đến 4 chữ số); thép từng thanh | 8.1.2.7.2 |
| Góc trục trung hòa | Với mỗi chiều cao vùng nén, chia đôi 18 lần (độ chính xác 0,0003°) để mô men chịu được cùng hướng với (M*33; M*22) | 8.1.2.7.6 |
| Biểu đồ tương tác theo hướng β | 38 điểm theo chiều cao vùng nén tương đối k = x/Hn (0,01 đến 20) và điểm kéo đúng tâm | |
| FS | Tìm đoạn biểu đồ cắt tia OA rồi chia đôi k thêm 12 lần; FS = OB/OA | |

Các hàm dùng: `SUMPRODUCT`, `ABS`, `SIN`, `COS`, `ATAN2`, `MATCH`, `INDEX`, `VLOOKUP` (Excel 2016 được). Phép kẹp giá trị viết dạng (a + b + |v − a| − |v − b|)/2 để dùng được trong `SUMPRODUCT`.

## 4. Kiểm tra

So với bản đối chứng Python `tools/c01/ndm_ref.py` (cùng phương pháp, viết độc lập, lưới 60 × 60, chia đôi 40 lần). Chạy lại: `tools/c01/kiem/chay_excel.ps1` rồi `tools/c01/kiem/so_python.py`.

| Trường hợp | M*33 Excel / Py | M*22 Excel / Py | θ Excel / Py | FS Excel | FS Python | Lệch | Tính lại (s) |
|---|---|---|---|---|---|---|---|
| Vách C14 Trệt (200×800, 16φ32, Rsc 400) | 53,94 / 53,94 | 257,42 / 257,42 | 88,95 / 88,95 | 0,9565 | 0,9565 | 0,00 % | 0,44 |
| Như trên, Rsc 435 | 53,94 / 53,94 | 257,42 / 257,42 | 89,17 / 89,17 | 0,9815 | 0,9815 | 0,00 % | 0,44 |
| Vách W1 Mezz–Story2 (200×5000, 78φ16, B30) | 1084,36 / 1084,36 | 304,97 / 304,97 | 89,52 / 89,52 | 1,7330 | 1,7333 | −0,02 % | 0,42 |
| Cột C14 Base–Trệt (700×200, 14φ16) | 22,30 / 22,30 | 121,30 / 121,30 | 24,63 / 24,63 | 0,9523 | 0,9524 | −0,01 % | 0,46 |
| Cột C14 Tầng Lửng–Lầu 1 | 28,69 / 28,69 | 221,25 / 221,25 | 30,12 / 30,12 | 0,9151 | 0,9152 | 0,00 % | 0,46 |
| Cột chịu kéo (N = −300) | 20,00 / 20,00 | 60,00 / 60,00 | 13,86 / 13,86 | 2,0041 | 2,0042 | 0,00 % | 0,46 |

Không có ô lỗi ở sheet `TT` trong cả 6 trường hợp. Cả hai bản đều do Claude viết: **chưa được kỹ sư kiểm**, nên đây chưa phải xác nhận độc lập.

So với DCE: FS khác vì phương pháp khác (xem `C01_CotVach_01_SoSanhPhuongAn.md`); ngoài ra Eb của B22.5 nội suy 28 750 (DCE 29 000) làm η lệch nhẹ.

## 5. Giới hạn của bản 1

- Chỉ nén (kéo) uốn; chưa có cắt, cấu tạo, tỷ số nén.
- Tiết diện chữ nhật; thép và tiết diện đối xứng hai trục (dùng |M33|, |M22|). Chưa có cột tròn, vách chữ L, T.
- Tối đa 200 thanh thép.
- φL nhập tay, chưa tính từ tổ hợp dài hạn.
- Một cặp nội lực mỗi lần tính.
- Đồ thị mặt cắt không cùng tỉ lệ hai trục.
- Bảng tính chưa khóa sheet; header lấy từ `00_ThongTin` của chính file (chưa nối `00_HoSoDuAn`).
