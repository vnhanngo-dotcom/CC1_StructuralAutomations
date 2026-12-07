# C01 Cột, vách — so sánh các phương án tính nén uốn (vách)

> Trạng thái: **nháp, để kỹ sư chọn phương án**. Ngày 03/12/2026.
> Dữ liệu: bản sao `08. DCE_ColumnWall_2020_thu AO27.xlsm` do anh Huy chạy lại DCE với tùy chọn **"Allow angled neutral axis" (`DATA_CONCRETE&REBAR!AO27`) = 1**, so với bản gốc (AO27 = 0). Chỉ xét **vách** (sheet `WallDesign`, 12 đoạn C14, C5, 200×800).
> Các cột (A)–(D) do Claude tự tính bằng script trong thư mục tạm, **chưa được kỹ sư kiểm**. Kết luận đạt hay không là của kỹ sư.

## 1. DCE tính theo phương pháp nào

| Chế độ | Góc trục trung hòa | Bê tông | Cốt thép | Kết quả |
|---|---|---|---|---|
| AO27 = 0 | **Cố định**: vuông góc với hướng mô men gộp | Khối chữ nhật Rb, cao 0,8x | Tương thích biến dạng, εb = 0,0035 | Mô phỏng được, lệch ≤ 2,7 % |
| AO27 = 1 | **DCE tự tìm** (89,2–89,9°, trùng góc Claude giải, lệch ≤ 0,2°) | Chưa rõ | Chưa rõ | FS cao hơn mọi mô hình Claude thử 1–13 % |

**Không chế độ nào là phương pháp nội lực giới hạn của TCVN** (8.1.2.4, công thức (40)–(43)): phương pháp đó dùng cho uốn một phương, thép ở hai biên, ứng suất thép theo ξ, không theo biến dạng từng thanh. DCE dùng tương thích biến dạng với khối ứng suất chữ nhật, giống Eurocode và Prokon.

Khi AO27 = 1, Claude đã thử nhưng **không giải thích được** phần chênh: Rb có hoặc không nhân 0,85; Rsc 400, 435, 500; Rs 500; khối 0,8x, 0,9x, 1,0x; có hoặc không trừ bê tông tại thanh thép; biểu đồ hai đoạn thẳng và parabol; vị trí thép theo bản vẽ; FS tính ở N không đổi. Chênh tương đương DCE đặt thép gần mép thêm 4–5 mm, nhưng không theo quy luật hình học rõ ràng. Muốn tìm tiếp cần **33 điểm biểu đồ tương tác** của DCE ở chế độ AO27 = 1 (sheet `Design` cho một đoạn, ví dụ C14 Trệt–Tầng Lửng).

Trong file, chỉ `WallDesign` được tính lại; `TM Wall`, `Design`, `ColumnDesign` vẫn là số cũ.

## 2. Ví dụ từng bước: vách C14 Trệt–Tầng Lửng

### 2.1 Số liệu

| Đại lượng | Giá trị |
|---|---|
| Tiết diện | t = 200, Lw = 800, H = 3000; vùng biên Lb = 350 |
| Thép | 16φ32 (mỗi mặt 3 + 2 + 3), As = 12 868 mm², μ = 8,04 %; tâm thanh cách mặt vách c + d/2 = 46 |
| Vật liệu (bảng DCE) | B22.5: Rb = 13 × 0,85 = 11,05; Eb = 29 000. CB500: Rs = Rsc = 435; Es = 200 000 |
| Nội lực (C14-ULS05, tiết diện 0) | N = 2 022,7 kN; M33 = −13,27 kN·m (trong mặt phẳng); M22 = 211,72 kN·m (ngoài mặt phẳng) |

### 2.2 Uốn dọc (chung cho mọi phương án, đã trùng số DCE)

L0 = 0,8 × 3000 = 2400.

| Bước | Ngoài mặt phẳng (cạnh 200, M22) | Trong mặt phẳng (cạnh 800, M33) | Điều TCVN |
|---|---|---|---|
| ea = max(H/600; C/30; 10) | max(5; 6,67; 10) = 10 | max(5; 26,67; 10) = 26,67 | 8.1.2.2.4 |
| \|M\|/N | 104,67 | 6,56 | |
| e0 | 104,67 | 26,67 | 8.1.2.2.4 |
| δe = e0/C (kẹp 0,15–1,5) | 0,523 | 0,150 | (47) |
| kb = 0,15/(2,0 × (0,3 + δe)) | 0,0911 | 0,1667 | (47), φL = 2 |
| I; Is | 5,333·10⁸; 3,835·10⁷ | 8,533·10⁹; 5,614·10⁸ | (46) |
| D = kb·Eb·I + 0,7·Es·Is (N·mm²) | 6,777·10¹² | 1,198·10¹⁴ | (46) |
| Ncr = π²D/L0² | 11 613 kN | 205 344 kN | (45) |
| L0/i = L0/(0,288C) | 41,7 → xét uốn dọc | 10,4 → η = 1 | 8.1.2.1.2 |
| η = 1/(1 − N/Ncr) | 1,211 | 1 | (44) |
| M* = N·η·e0 | **256,38** | **53,94** | (41) |

Mô men gộp M = √(256,38² + 53,94²) = 261,99 kN·m. Hướng mô men: 78,1° kể từ trục M33 (phần lớn là mô men ngoài mặt phẳng).

### 2.3 Khả năng chịu lực theo từng phương án

FS = OB/OA: tăng tỉ lệ (N; M33; M22) đến khi chạm khả năng chịu lực.

| Bước | (A) Giống DCE, AO27 = 0 | (B) Khối 0,8x, góc tự do | (C) TCVN 8.1.2.7 | (D) Nội lực giới hạn 8.1.2.4 |
|---|---|---|---|---|
| Biểu đồ bê tông | Khối đều Rb, cao 0,8x | Khối đều Rb, cao 0,8x | Hai đoạn thẳng, εb1,red = 0,0015, εb2 = 0,0035 (giảm theo (86) khi nén toàn tiết diện) | Khối đều Rb, cao x (công thức (42)/(43)) |
| Cốt thép | σs = εs·Es, giới hạn Rs, Rsc | Như (A) | Biểu đồ hai đoạn, Rs, Rsc | Rs, Rsc theo (42)/(43); chỉ thép hai mặt, **bỏ M*33** |
| Góc trục trung hòa | Cố định theo hướng mô men (78,1°) | Giải: 89,17° | Giải: 89,17° | Song song cạnh 800 |
| Chiều cao vùng nén x | 208,5 | 122,9 | 123,0 | 92,7 (từ (43), ξ = 1,49 > ξR = 0,493) |
| Nội lực chịu được tại điểm chạm | N = 1 858; M33 = 455,1; M22 = 150,2 | N = 2 002; M33 = 53,4; M22 = 253,7 | N = 1 992; M33 = 53,1; M22 = 252,5 | Vế phải (40) = 390,5 kN·m so với Ne = 365,6 kN·m |
| Hướng mô men chịu được | **18,3°** (lệch 60° so với 78,1°) | 78,1° (đúng hướng) | 78,1° | Chỉ một phương |
| Cách lấy | Chiếu (455,1; 150,2) lên hướng 78,1° = 240,7 | Độ lớn | Độ lớn | Tỉ số ở N không đổi |
| **FS** | **0,919** (DCE ghi 0,937) | **0,990** | **0,985** | **1,068** |
| DCE AO27 = 1 ghi | | **1,074** | | |

Nhận xét ví dụ:
- (A) cho trục trung hòa nghiêng 78°, tiết diện sinh ra mô men chủ yếu **trong mặt phẳng** (455 kN·m) trong khi tải là ngoài mặt phẳng; chỉ phần chiếu được tính. Hai phương trình mô men không cân bằng.
- (B) và (C) gần trùng nhau: khi góc tìm đúng, biểu đồ bê tông ảnh hưởng ít.
- (D) bỏ mô men trong mặt phẳng nên cao hơn; TCVN không cho dùng (D) khi có uốn hai phương (8.1.2.1.1).
- DCE AO27 = 1 cho 1,074, cao hơn (B), (C) khoảng 8,5 % mà chưa rõ lý do.

## 3. Kết quả 12 đoạn vách

| Đoạn | d | N | M*33 | M*22 | DCE AO27 = 0 | DCE AO27 = 1 | (A) | (B) | (C) | (D) |
|---|---|---|---|---|---|---|---|---|---|---|
| C14 Trệt–Tầng Lửng | 32 | 2023 | 54 | 256 | 0,937 | 1,074 | 0,919 | 0,990 | 0,985 | 1,068 |
| C14 Tầng Lửng–Lầu 1 | 32 | 1653 | 44 | 259 | 0,924 | 1,123 | 0,906 | 1,017 | 1,012 | 1,113 |
| C14 Lầu 1–Lầu 2 | 32 | 1277 | 34 | 236 | 1,023 | 1,282 | 1,002 | 1,149 | 1,144 | 1,265 |
| C14 Lầu 2–Lầu 3 | 32 | 912 | 24 | 206 | 1,187 | 1,528 | 1,166 | 1,352 | 1,346 | 1,499 |
| C14 Lầu 3–Sân Thượng | 25 | 560 | 15 | 172 | 1,095 | 1,378 | 1,078 | 1,255 | 1,248 | 1,308 |
| C14 Sân Thượng–Mái | 25 | 206 | 10 | 168 | 1,178 | 1,304 | 1,173 | 1,283 | 1,281 | 1,257 |
| C5 Trệt–Tầng Lửng | 32 | 2227 | 59 | 278 | 0,865 | 0,986 | 0,848 | 0,910 | 0,905 | 0,984 |
| C5 Tầng Lửng–Lầu 1 | 32 | 1819 | 49 | 287 | 0,834 | 1,015 | 0,818 | 0,919 | 0,915 | 1,009 |
| C5 Lầu 1–Lầu 2 | 32 | 1410 | 38 | 264 | 0,913 | 1,148 | 0,895 | 1,027 | 1,023 | 1,135 |
| C5 Lầu 2–Lầu 3 | 32 | 1008 | 27 | 234 | 1,046 | 1,349 | 1,027 | 1,191 | 1,186 | 1,327 |
| C5 Lầu 3–Sân Thượng | 32 | 618 | 16 | 194 | 1,313 | 1,709 | 1,289 | 1,487 | 1,481 | 1,655 |
| C5 Sân Thượng–Mái | 25 | 216 | 6 | 188 | 1,099 | 1,161 | 1,113 | 1,144 | 1,142 | 1,135 |

Số (A)–(D) tính với tổ hợp DCE đã chọn ở mỗi đoạn; chưa quét mọi tổ hợp. (D) là tỉ số ở N không đổi, không cùng định nghĩa FS với các cột khác.

**Chiều sai lệch phụ thuộc tiết diện.** Ở vách này (mô men chủ yếu ngoài mặt phẳng), AO27 = 0 cho FS **thấp nhất**, tức thiên an toàn. Ở cột 700×200 và vách W1 của dự án (mô men chủ yếu theo cạnh dài, thêm mô men theo cạnh ngắn), AO27 = 0 lại cho FS **cao hơn** (B), (C) đến 4–14 % và có trường hợp gấp ba lần. Không thể chọn "AO27 = 0 luôn an toàn" hay ngược lại.

## 4. Các phương án để chọn

| | Phương án | Theo TCVN 5574:2018 | Ưu điểm | Nhược điểm |
|---|---|---|---|---|
| 1 | **(A) Giống DCE, góc cố định** | Không (8.1.2.1.1) | Khớp DCE, đối chiếu dễ | Có thể không an toàn với tiết diện dẹt chịu mô men theo cạnh dài |
| 2 | Giống DCE AO27 = 1 | Không | Gần cách "đúng" hơn (1) | Chưa mô phỏng được; FS cao hơn (B), (C) 1–13 % |
| 3 | **(B) Khối 0,8x, góc tự do** | Không đúng chữ (khối ứng suất không có trong 8.1.2.7), nhưng cân bằng đủ ba phương trình | Đơn giản hơn (C); kết quả sát (C): cao hơn ≤ 0,6 % ở 12 đoạn này, ≤ 2 % ở vách W1 của dự án | Không có điều khoản TCVN để dẫn |
| 4 | **(C) Mô hình biến dạng 8.1.2.7** | **Đúng** | Dẫn được điều khoản; dùng cho mọi tiết diện, kể cả vách có cánh | Tính lặp nhiều nhất; cần hàm C# |
| 5 | (D) Nội lực giới hạn 8.1.2.4 | Chỉ khi uốn một phương, thép hai biên | Tính tay được, kiểm nhanh | Không dùng được khi có M33 và M22 |

**Đề xuất của Claude:** dùng **(C)** làm kết quả chính; giữ **(A)** ở cột ẩn để đối chiếu với DCE; thêm **(D)** làm kiểm tay nhanh cho trường hợp uốn một phương. Quyết định là của kỹ sư.

## 5. Câu hỏi cho anh

| # | Câu hỏi |
|---|---|
| P1 | Chọn phương án nào làm kết quả chính: (A), (B) hay (C)? |
| P2 | Có cần mô phỏng đúng DCE AO27 = 1 không? Nếu cần, anh chạy sheet `Design` của DCE cho C14 Trệt–Tầng Lửng với AO27 = 1 rồi lưu lại, để có 33 điểm biểu đồ tương tác |
| P3 | Bảng tính có quét **mọi tổ hợp** (không chỉ tổ hợp DCE chọn) không? Claude đề xuất có |
