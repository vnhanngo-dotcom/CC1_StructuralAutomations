# C01 Cột, vách — bước 1: công thức tính giống DCE và các điểm khác TCVN

> Trạng thái: **nháp, chờ kỹ sư đọc và trả lời mục 7**. Ngày 01/12/2026.
> Anh Huy chốt (01/12/2026): làm giống DCE trước, ghi lại sai khác; kết quả giống rồi mới cải tiến.
> **Bản giống DCE chỉ để đối chiếu, chưa dùng thiết kế:** có chỗ cho khả năng chịu lực cao hơn TCVN 5574:2018 (nhãn 🔴 ở mục 6).
> Công thức viết lại theo kết quả quan sát được của DCE, không chép mã hay mẫu của DCE (kiến trúc D5). Mã bảng `C01` là tên tạm.
> Số điều, số công thức theo TCVN 5574:2018, bản quét PDF trên máy (trang ghi là trang in). Đã đọc lại ngày 01/12/2026: 6.1.2.3, Bảng 7, 10, 13, 8.1.2.1, 8.1.2.2.4, 8.1.2.4, Bảng 16, 8.1.3.2–8.1.3.3.2, 10.3.3, 10.3.4.

## Cách đọc

Mỗi bước có bảng công thức (cách DCE làm) và cột **Đánh giá**:

| Nhãn | Nghĩa |
|---|---|
| ✅ | Đúng TCVN 5574:2018 |
| 🟡 | Khác TCVN hoặc chưa hợp lý, nhưng **thiên an toàn** hoặc ảnh hưởng nhỏ |
| 🔴 | Khác TCVN và cho khả năng chịu lực **cao hơn** (không thiên an toàn) |
| ❓ | Cách hiểu tiêu chuẩn chưa rõ, cần anh chốt |

Mã S1, S2… dẫn tới mục 6. Câu hỏi cho anh ở mục 7.

Đơn vị: kN, kN·m, mm, MPa. Lực dọc nén lấy dương. Theo quy ước DCE: **M33** uốn theo cạnh Y của cột (chiều dài của vách), **M22** uốn theo cạnh X (bề dày của vách).

---

## 1. Mức khớp với DCE

Kiểm bằng `tools/c01/tham_chieu_dce.py` (chạy lại ngày 01/12/2026), so với số đã lưu trong hai file:

| Đại lượng | File gốc `08. DCE_ColumnWall_2020` | File dự án Khách sạn Duy Anh | Kết quả |
|---|---|---|---|
| e0, Ncr, mô men tính | 130 giá trị | 481 giá trị | **Trùng** (lệch < 1·10⁻⁹) |
| Lực cắt [Q] | 52 giá trị | 22 giá trị | **Trùng** (lệch ≤ 0,01 %) |
| FS nén uốn | 26 đoạn | 153 hàng | **Gần**: lệch lớn nhất 2,0 % và 2,7 % |

- Đã kiểm: cột chữ nhật 700×200 và 12 kích thước từ 200×1300 đến 600×27000 (riêng nén uốn); vách 200×800 và 200×5000; B22.5, B30; CB500; φ16–φ32.
- Chưa kiểm: cột tròn, đai trong nhiều nhánh, đai vách có bước dày và thưa khác nhau.
- FS còn lệch đến 2,7 % vì DCE nội suy thẳng giữa **33 điểm** biểu đồ tương tác, em chưa tìm ra cách DCE chọn các điểm này.

**Hai bản DCE khác nhau ở hai chỗ:**

| Chỗ | Bản trong `C:\Dce Pro` | Bản dùng cho dự án |
|---|---|---|
| Rsc của CB500 khi nén uốn | 435 | 400 |
| Vách, cắt phương chính, khi a < h0 | Đai nhân a/h0 (không chặn) | Chặn tối thiểu 0,75 |

---

## 2. Vật liệu và bố trí thép

| # | Đại lượng | Cách DCE làm | Điều TCVN | Đánh giá |
|---|---|---|---|---|
| 2.1 | Rb, Rbt | Tra bảng của DCE. B30: 17; 1,15 (khớp TCVN). **B22.5: 13; 1,0** | Bảng 7 | ✅ B30. 🟡 B22.5 không có trong TCVN; B01 nội suy Rbt = 0,975 (S7) |
| 2.2 | Eb | B30: 32 500. **B22.5: 29 000** | Bảng 10 | 🟡 Nội suy B22.5 là 28 750 (S7) |
| 2.3 | Rb khi nén uốn | 0,85·Rb (gọi là γb) | 6.1.2.3c: γb3 = 0,85 khi đổ bê tông theo phương đứng, lớp đổ > 1,5 m | ✅ hợp lý cho cột, vách. 🟡 Không áp γb3 khi tính cắt, không có γb1 (S6) |
| 2.4 | Rs | 435 (CB500) | Bảng 13 | ✅ |
| 2.5 | Rsc | 435 (bản gốc) hoặc 400 (bản dự án) | Bảng 13, chú thích 1: **400 khi tính với tải ngắn hạn** | ❓ Tổ hợp có tải tạm thời ngắn hạn thì 400; B01 đã chốt 400 khi γb1 = 1 (S5) |
| 2.6 | Es | 200 000 | 6.2.3.3 | ✅ |
| 2.7 | Thép cột | Đều chu vi; nx thanh cạnh X, ny thanh cạnh Y; tâm thanh cách mép **a = c + d/2** (c tính tới mép thép chủ) | | ✅ |
| 2.8 | Thép vách | Hai lớp theo bề dày. Mỗi mặt: nb thanh trong vùng biên dài Lb, từ (c + d/2) đến (Lb − d/2) kể từ đầu vách; thanh giữa chia đều giữa hai vùng biên | | ✅ |
| 2.9 | Số thanh đề xuất | Bước khoảng 150 mm; cạnh ≤ 200 lấy 2 thanh. Vùng biên vách đề xuất max(0,15·Lw; 1,5·t) làm tròn lên bội số 50 | | 🟡 Chỉ là gợi ý. Lb = max(0,15Lw; 1,5t) giống quy định kháng chấn, cần đối chiếu TCVN 9386-1 (S15) |

---

## 3. Độ lệch tâm và uốn dọc

Tính riêng hai phương. C là cạnh theo phương đang xét (cạnh song song với mặt phẳng uốn), B là cạnh còn lại.

| # | Bước | Công thức DCE | Điều TCVN | Đánh giá |
|---|---|---|---|---|
| 3.1 | Chiều dài tính toán | L0 = ψ·H; H là **chiều cao tầng** (không trừ dầm); ψ nhập một số, hoặc `ψ1/ψ2` cho hai phương | 8.1.2.4.4 | ❓ ψ do kỹ sư chọn. H cả tầng là thiên an toàn (S11) |
| 3.2 | Lệch tâm ngẫu nhiên | ea = max(H/600; C/30; 10) | 8.1.2.2.4 | ✅ |
| 3.3 | Lệch tâm ban đầu | e0 = max(\|M\|/N; ea) | 8.1.2.2.4 (kết cấu siêu tĩnh) | ✅ |
| 3.4 | Áp e0 tối thiểu | **Cả hai phương cùng lúc**, kể cả khi mô men một phương bằng 0 | 8.1.2.2.4 không nói rõ cho nén lệch tâm xiên | ❓ Thiên an toàn. Với vách, C/30 lấy theo chiều dài vách (5000/30 = 167 mm) làm mô men trong mặt phẳng tăng mạnh (S3) |
| 3.5 | Xét uốn dọc | η = 1 khi L0/i < 14, i = 0,288·C | 8.1.2.1.2: xét khi L0/i > 14 | ✅ |
| 3.6 | Độ lệch tâm tương đối | δe = e0/C, kẹp trong [0,15; 1,5] | (47) | ✅ |
| 3.7 | Hệ số tải dài hạn | **φL = 2,0 cố định** | (48): φL = 1 + ML1/ML ≤ 2 | 🟡 Lấy giá trị lớn nhất nên thiên an toàn (S2) |
| 3.8 | kb | kb = 0,15 / [φL·(0,3 + δe)] | (47) | ✅ |
| 3.9 | Độ cứng | D = kb·Eb·I + 0,7·Es·Is; I = B·C³/12; Is = Σ As,i·yi² + Σ π·d⁴/64 (có cả quán tính riêng của thanh) | (46) | ✅ (quán tính riêng không đáng kể) |
| 3.10 | Lực tới hạn | Ncr = π²·D / L0² | (45) | ✅ |
| 3.11 | Hệ số uốn dọc | η = 1/(1 − N/Ncr); N ≥ Ncr thì báo "cần tăng tiết diện" | (44) | ✅ ❓ (44) dùng khi nội lực tính theo **sơ đồ không biến dạng**. Nếu mô hình ETABS đã chạy P-Delta thì nhân η là tính hai lần (S16) |
| 3.12 | Mô men tính | M*33 = N·η·e0 (phương Y); M*22 = N·η·e0 (phương X) | (41) | ✅ |
| 3.13 | Tiết diện kiểm | Chỉ hai tiết diện đầu và chân đoạn | | 🟡 Mô men lớn nhất ở hai đầu với cột khung; đủ dùng (S12) |

**Ví dụ** (cột C14, Tầng Lửng–Lầu 1, file gốc): 700×200, 14φ16, H = 3000, ψ = 0,8 → L0 = 2400. N = 1652,8; M33 = −21,31; M22 = 221,25.

| | Phương X (cạnh 700, đi với M22) | Phương Y (cạnh 200, đi với M33) |
|---|---|---|
| ea | max(5; 23,33; 10) = 23,33 | max(5; 6,67; 10) = 10 |
| \|M\|/N | 133,87 | 12,89 |
| e0 | 133,87 | 12,89 |
| δe | 0,191 | 0,064 → 0,15 |
| kb | 0,1527 | 0,1667 |
| D (N·mm²) | 4,237·10¹³ | 3,777·10¹² |
| Ncr | 72 595 | 6 471 |
| L0/i | 11,9 → η = 1 | 41,7 → η = 1,343 |
| M* | 221,25 | 28,62 |

M gộp = 223,10; DCE ghi FS = 1,023; mô hình tham chiếu 1,011.

---

## 4. Khả năng chịu nén uốn, hệ số FS

### 4.1 Cách DCE làm (khi tùy chọn "Allow angled neutral axis" = 0, như cả hai file)

| # | Bước | Cách làm | Đánh giá |
|---|---|---|---|
| 4.1 | Gộp mô men | M = √(M*33² + M*22²); góc β = arctan(M*22 / M*33) | 🔴 Xem 4.2 |
| 4.2 | Trục trung hòa | **Vuông góc với hướng mô men gộp, cố định theo β** | 🔴 S1 |
| 4.3 | Biến dạng | Tiết diện phẳng; εb,max = 0,0035 ở thớ nén ngoài cùng | ✅ giả thiết 8.1.2.7.1. 🟡 Khi toàn tiết diện nén, TCVN giảm biến dạng giới hạn theo (86), DCE vẫn giữ 0,0035 |
| 4.4 | Bê tông | Ứng suất đều Rb trên chiều cao 0,8·x (x tới trục trung hòa) | 🟡 Đây là khối ứng suất kiểu Eurocode, **không phải** biểu đồ của TCVN (S17) |
| 4.5 | Cốt thép | σs = εs·Es, kẹp trong [−Rs; Rsc]; thanh nằm trong khối nén bị trừ Rb (không tính trùng bê tông) | ✅ |
| 4.6 | Mô men chịu được | Hình chiếu mô men nội lực lên hướng β | 🔴 S1 |
| 4.7 | Đường tương tác | 33 điểm (N; M) từ nén thuần đến kéo thuần. Nén thuần = Rb·(A − As) + Rsc·As | ✅ nén thuần. 🟡 Kéo thuần = −As·(Rs − Rb), lẽ ra −Rs·As theo (52) (S9) |
| 4.8 | FS | Kéo tia từ gốc O qua A(N; M) cắt đường tương tác tại B: **FS = OB/OA**, nội suy thẳng giữa hai điểm | 🟡 FS ≥ 1 tương đương điều kiện bền. Không phải đại lượng của TCVN nhưng hợp lý khi tải tăng tỉ lệ |
| 4.9 | Tổ hợp | Lấy FS nhỏ nhất trên mọi tổ hợp, hai đầu đoạn | ✅ |

### 4.2 Vì sao 4.2 và 4.6 chưa hợp lý (S1)

TCVN 5574:2018 điều 8.1.2.1.1: phương pháp nội lực giới hạn (khối ứng suất) chỉ dùng khi **cốt thép đặt ở hai biên vuông góc mặt phẳng uốn và nội lực nằm trong mặt phẳng đối xứng**. Cột thép đều chu vi chịu nén lệch tâm xiên thuộc trường hợp **phải tính theo mô hình biến dạng phi tuyến 8.1.2.7**.

Trong mô hình đúng, góc trục trung hòa là **ẩn số**: tìm sao cho cặp (Mx, My) chịu được có cùng tỉ lệ với cặp mô men tác dụng. DCE cố định trục trung hòa vuông góc với hướng mô men rồi lấy hình chiếu. Với tiết diện vuông thì gần đúng; tiết diện càng dẹt, sai càng lớn, theo hướng **cao hơn thực**.

So sánh trên số liệu đã có (em tự tính, **chưa được kiểm**):

| Trường hợp | FS DCE | FS uốn xiên đúng hướng, khối 0,8x | FS mô hình biến dạng 8.1.2.7 |
|---|---|---|---|
| Cột C14 Base–Trệt (700×200, file gốc) | 1,009 | 0,966 | 0,953 |
| Vách W1 Mezzanine–Story2 (200×5000) | 2,891 | 1,770 | 1,734 |
| Cột P5 Base–B1 (200×2400, sheet ẩn file dự án) | 1,013 | 0,297 | chưa tính |

Kiểm tay nhanh P5: N = 5 876 kN, riêng phương dày 200 mm tiết diện chịu được khoảng 250 kN·m, trong khi M*22 = 1 036 kN·m.

---

## 5. Lực cắt

### 5.1 Công thức

| # | Đại lượng | Cách DCE làm | Điều TCVN | Đánh giá |
|---|---|---|---|---|
| 5.1 | h0 | h − c − d_đai ngoài/2 | | 🟡 Không theo trọng tâm thép dọc; B01 đã chốt cách này (S10) |
| 5.2 | qsw | Σ Rsw·n·Asw/s. Rsw = 170 khi d ≤ 8 (CB240-T), 280 khi d > 8 (CB400-V) | (92), Bảng 14 | ✅ |
| 5.3 | Điều kiện kể đai | Bỏ toàn bộ đai khi qsw < 0,25·Rbt·b | (96) | ✅ ❓ TCVN cho phép vẫn kể đai theo (97); DCE không dùng (97) |
| 5.4 | Bước đai lớn nhất | **Không kiểm** | (98): sw ≤ Rbt·b·h0²/Q | 🔴 S18 |
| 5.5 | Qb,1 | 0,5·Rbt·b·h0 | (94) | ✅ |
| 5.6 | Gần gối, a < 2,5h0 | Qb,1 × 2,5/(a/h0), không quá 2,5·Rbt·b·h0; a = 0 lấy thẳng 2,5·Rbt·b·h0 | 8.1.3.3.1 | ✅ |
| 5.7 | Gần gối, a < h0 | Qsw,1 × a/h0 (bản gốc); × max(a/h0; 0,75) (bản dự án, vách phương chính) | 8.1.3.3.1: × a/h0 | ✅ bản gốc. 🟡 bản dự án (S4) |
| 5.8 | ứng suất do lực dọc | σ = \|N\| / (A − As + (Es/Eb)·As) | 8.1.3.3.2 (cho phép bỏ thép khi μ ≤ 3 %) | ✅ |
| 5.9 | φn khi nén | 1 + σ/Rb (σ ≤ 0,25Rb); 1,25 (≤ 0,75Rb); 5·(1 − σ/Rb) (≤ Rb) | 8.1.3.3.2 | ✅ (Rb không nhân 0,85 ở đây) |
| 5.10 | φn khi kéo | **Không có**: lấy trị tuyệt đối, cột chịu kéo cũng được tăng như chịu nén | 8.1.3.3.2: 1 − σt/(2Rbt) | 🔴 S8 |
| 5.11 | Áp φn | Qb × φn rồi **kẹp lại trong [0,5; 2,5]·Rbt·b·h0** | 8.1.3.3.2: nhân vào vế phải (94) | 🔴 Chặn dưới 0,5 làm φn < 1 (σ > 0,8Rb) mất tác dụng (S8) |
| 5.12 | Khả năng | [Q] = Qb + Qsw | (93) | ✅ |
| 5.13 | Dải bê tông | **Không kiểm** | (88): Q ≤ φb1·Rb·b·h0 (φb1 = 0,3) × φn | 🔴 S13 |
| 5.14 | Cấu tạo đai | Không kiểm | 10.3.4.2, 10.3.4.4, 10.3.4.5 | 🟡 S14 |

### 5.2 Đai được kể theo từng phương

| Cấu kiện, phương | b × h | Đai | Đánh giá |
|---|---|---|---|
| Cột, V2 | X × Y | Đai ngoài 2 nhánh (dày hay thưa đều khớp số liệu hiện có) | ❓ Không kể đai trong |
| Cột, V3 | Y × X | Đai ngoài 2 nhánh, bước **thưa** | ❓ Không kể đai trong |
| Vách, phương chính | t × Lw | Đai vòng 2 nhánh | ✅ |
| Vách, phương phụ | Lw × t | Đai vòng 2 nhánh + đai biên 4 nhánh + đai móc theo số nhánh | ❓ Đai biên chỉ có ở hai đầu vách mà vẫn cộng như rải đều cả chiều dài (S19) |

**Ví dụ** (C14 Tầng Lửng–Lầu 1, đai T8-100/200, a = 1300):

| | V2: b = 700, h = 200 | V3: b = 200, h = 700 |
|---|---|---|
| h0 | 166 | 666 |
| qsw / 0,25·Rbt·b | 170,9 / 175 → **bỏ đai** | 85,5 / 50 → kể đai |
| a so với 2,5h0 | 1300 > 415 → Qb,1 = 0,5·Rbt·b·h0 = 58,1 | 1300 < 1665 → Qb,1 = 41,6 × 2,5/(1300/666) = 85,3 |
| σ/Rb, φn | 0,756 → φn = 5·(1 − 0,756) = 1,22 → Qb = 70,8 | 0,809 → φn = 0,955 → Qb = 81,4 |
| Qsw | 0 | 85,5 × 666 = 56,9 |
| [Q] | 70,83 (DCE 70,83) | 138,20 (DCE 138,20) |

Ví dụ V2 cho thấy chỉ vì qsw thiếu 2 % so với (96) mà toàn bộ đai bị bỏ, [Q] tụt mạnh: nên có cảnh báo (S20).

---

## 6. Danh sách sai khác (tổng hợp)

| Mã | Nội dung | Mức | Đề xuất khi cải tiến |
|---|---|---|---|
| **S1** | Uốn xiên: trục trung hòa cố định theo hướng mô men gộp, lấy hình chiếu | 🔴 | Mô hình biến dạng 8.1.2.7, tìm góc trục trung hòa |
| S2 | φL = 2 cố định | 🟡 | Tính theo (48) khi có tổ hợp dài hạn; mặc định 2 |
| S3 | e0 tối thiểu áp hai phương cùng lúc; vách lấy Lw/30 trong mặt phẳng | ❓ | Anh chốt |
| S4 | Vách phương chính, a < h0: chặn 0,75 (bản dự án) | 🟡 | Giữ như B01 (ghi đè có lý do) hoặc theo chữ TCVN |
| S5 | Rsc = 435 hay 400 | ❓ | 400 khi tổ hợp có tải ngắn hạn, như B01 |
| S6 | γb3 chỉ áp khi nén uốn; không có γb1 | 🟡 | Tham số γb1, γb3, áp nhất quán |
| S7 | B22.5: Rbt 1,0; Eb 29 000 | 🟡 | Nội suy như B01 |
| **S8** | Cắt: không có nhánh kéo; chặn dưới sau φn | 🔴 | Theo 8.1.3.3.2 |
| S9 | Kéo thuần trừ cả bê tông | 🟡 | Theo (52) |
| S10 | h0 khi cắt không theo thép dọc | 🟡 | Giữ như B01 |
| S11 | L0 theo cả chiều cao tầng | 🟡 | Giữ; cho nhập H tính toán riêng |
| S12 | Chỉ kiểm hai đầu đoạn | 🟡 | Giữ |
| **S13** | Không kiểm dải bê tông (88) | 🔴 | Thêm |
| S14 | Không kiểm cấu tạo: hàm lượng tối thiểu (10.3.3.1, gấp đôi khi thép đều chu vi), khoảng cách thanh (10.3.3.3), đường kính và bước đai (10.3.4) | 🟡 | Thêm |
| S15 | Tỷ số nén kiểu Eurocode (giới hạn 0,65 cột, 0,4 vách); vùng biên vách | ❓ | Đối chiếu TCVN 9386-1:2025 |
| S16 | Nhân η khi mô hình có thể đã chạy P-Delta | ❓ | Tham số "nội lực đã kể P-Delta" |
| S17 | Khối ứng suất 0,8x thay biểu đồ TCVN | 🟡 | Theo 8.1.2.7 (đi cùng S1) |
| **S18** | Không kiểm bước đai lớn nhất (98) | 🔴 | Thêm |
| S19 | Đai biên vách cộng như rải cả chiều dài | ❓ | Anh chốt |
| S20 | Bỏ hết đai khi không đạt (96), không dùng (97) | 🟡 | Thêm cảnh báo; tùy chọn (97) |

---

## 7. Câu hỏi cho anh

| # | Câu hỏi | Gợi ý của em |
|---|---|---|
| H1 | Bảng tính bước 1 giống **bản DCE nào**: bản gốc (Rsc 435, không chặn 0,75) hay bản dự án (400, chặn 0,75)? | Bản dự án, có tham số đổi |
| H2 | Có chấp nhận FS bản giống DCE lệch đến **khoảng 3 %** không, hay phải dò ra cách chọn 33 điểm cho trùng hẳn? | Chấp nhận 3 %; phần cải tiến sẽ thay cách tính này |
| H3 | S3: e0 tối thiểu áp **hai phương cùng lúc** như DCE? Với vách có lấy Lw/30 không? | Giữ hai phương; vách cần anh quyết |
| H4 | S5: Rsc 400 khi tổ hợp có tải ngắn hạn, như B01? | Có |
| H5 | S16: mô hình ETABS dự án thường có chạy P-Delta không? | Có thì thêm tham số bỏ η |
| H6 | 5.2 và S19: cách kể đai khi cắt (đai trong của cột, đai biên của vách) | Anh chốt cách bố trí thực tế |
| H7 | Thứ tự cải tiến sau bước giống DCE | 🔴 trước: S1, S8, S13, S18; rồi ❓; rồi 🟡 |
| H8 | Mã bảng `C01`, tên sheet | `C01`; tên sheet kiểu B01 |
| H9 | Cách tính nén uốn trong Excel | Hàm C# (Excel-DNA) vì phải tính lặp. Cần tải gói NuGet, em hỏi riêng trước khi tải |
| H10 | Quy định giao diện "v2.1" | Máy chỉ có v1.2; anh gửi bản v2.1 nếu có |
