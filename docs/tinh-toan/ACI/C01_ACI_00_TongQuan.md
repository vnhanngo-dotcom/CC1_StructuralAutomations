# C01 Cột, vách BTCT — Phần 0: tổng quan, đơn vị, lựa chọn phương pháp (ACI 318-19)

> Trạng thái: **Nháp, chờ duyệt G0**. Người lập: Đức, ngày 17/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/C01_ACI_RCColumnWall.xlsx` (số 2201), bản b1. Bảng tính chưa có: làm sau khi tài liệu này qua G0 (kiến trúc mục 9, đợt 2: 2201 → G0, G1).
> Nguồn: ảnh trang PDF `ACI-318M-19-Metric.pdf` (ACI 318-19 bản hệ SI), như bộ B01 (`B01_ACI_00_TongQuan.md`). Cột "Trang" là **số trang của file PDF** (số in trên trang nhỏ hơn 2). Tài liệu chỉ ghi số điều khoản và công thức để dựng bảng tính, không chép lời văn tiêu chuẩn.
> Việc D-05 làm trước khi D-02 qua G0. Phần dùng chung với B01 (L1 đơn vị, cách đọc trang, Vc) theo trạng thái hiện tại của B01; khi Nhân chốt B01 khác đề xuất thì sửa phần tương ứng ở đây.

## Các phần

| Phần | File | Nội dung |
|---|---|---|
| 0 | `C01_ACI_00_TongQuan.md` | Phạm vi, đơn vị, quy ước dấu và trục, nhập nội lực, lựa chọn phương pháp, kiểm tra, giới hạn |
| 1 | `C01_ACI_01_NenUon.md` | Vật liệu, tiết diện, mặt khả năng chịu lực (P, M3, M2), hệ số φ, φPn,max, cách tính nén uốn hai phương, FS |
| 2 | `C01_ACI_02_DoManh.md` | Độ mảnh: bỏ qua hay phóng đại mô men (§6.2.5, §6.6.4), M2,min |
| 3 | `C01_ACI_03_Cat.md` | Cắt hai phương V2, V3, có lực dọc; tương tác cắt hai phương; ngưỡng xoắn |
| 4 | `C01_ACI_04_CauTao.md` | Hàm lượng thép, số thanh, khoảng hở, cốt đai cột; thép tối thiểu vách |
| 5 | `C01_ACI_05_SoSanhHaiPhuong.md` | Phụ lục G0: FS của 8 bộ số theo từng cách tính hai phương, sai số lưới Excel, ảnh hưởng L5, L6, L13, L14. Sinh bằng `tools/aci/bang_hai_phuong_c01.py` |

## 1. Phạm vi

- Cột bê tông cốt thép **không ứng suất trước**, đổ tại chỗ, **bê tông nặng thường** (λ = 1,0), **cốt đai thường** (ties). Tiết diện **chữ nhật** hoặc **tròn đặc**.
- Thép dọc **một đường kính**, **đối xứng qua hai trục** của tiết diện: chữ nhật xếp đều theo chu vi (n thanh theo cạnh t3, n thanh theo cạnh t2, kể cả thanh góc); tròn xếp đều trên một vòng. Nhờ đối xứng, khả năng chịu lực chỉ phụ thuộc trị tuyệt đối của M2, M3.
- Nén (kéo) uốn **hai phương** M2, M3 kèm lực dọc P; độ mảnh; cắt hai phương V2, V3; ngưỡng xoắn; cấu tạo.
- **Vách (pier) chữ nhật** (lựa chọn L22): nén uốn trong và ngoài mặt phẳng tính như cột chữ nhật theo §11.5.2.1 (dẫn về §22.4), độ mảnh theo §11.4.1.3 (dẫn về §6.6.4). Cắt trong mặt phẳng vách, thép phân bố, vùng biên: làm ở C02 (`C02_ACI_StructuralWall`, danh mục 2202). C01 chỉ kiểm thép dọc tối thiểu vách (phần 4).
- Tiêu chuẩn: ACI 318-19 chương 6 (độ mảnh), 10 (cột), 11 (vách, phần nén uốn), 19, 20, 21, 22, 25. Tổ hợp tải theo ASCE 7-22 §2.3 làm trong ETABS; bảng tính nhận nội lực từng tổ hợp.

**Không áp dụng cho:**

| Trường hợp | Điều khoản | Xử lý |
|---|---|---|
| Cột hệ khung chịu động đất (khung đặc biệt, trung gian), vùng biên vách đặc biệt | Chương 18 | Để bản sau (QD02: "Ch.18 kháng chấn để v3") |
| Cốt đai xoắn ốc (spiral) | Bảng 21.2.2(a), (c); §22.4.2.5; §25.7.3 | Không làm: bảng tính dùng φ, Pn,max của cốt đai thường (thiên an toàn cho cột có xoắn ốc) |
| Tiết diện chữ L, T, C, lõi; thép không đối xứng; nhiều đường kính | §22.4 | Không làm ở b1. Phương pháp ở phần 1 dùng được cho mọi đa giác lồi, mở rộng sau |
| Ứng suất trước, bê tông nhẹ, cột liên hợp thép–bê tông | §22.4.2.3, §19.2.4, §10.1 | Không làm |
| Khung lệch (sway) khi ETABS **không** chạy P-Δ | §6.6.4.6 | Gắn nhãn VƯỢT PHẠM VI (L8) |
| Phương pháp đơn giản cho vách §11.5.3, phương pháp vách mảnh §11.8 | §11.5.3.1, §11.8 | Không làm: vách tính theo §22.4 như cột (cho kết quả gần nhau theo R11.5.3.1) |
| Nối, neo thép dọc (§10.7.5), chân cột, bản đế | §10.7.5, §25.4, §25.5 | Không làm |

## 2. Đơn vị

Như B01 (`B01_ACI_00_TongQuan.md` mục 2, lựa chọn L1 = B): nhập, hiển thị SI; công thức viết theo bản SI (N, mm, MPa). Lực kN × `DV_kN_N` = 1000; mô men kN·m × `DV_kNm_Nmm` = 10⁶. `√f'c` là căn của f'c tính bằng MPa.

## 3. Quy ước dấu, trục và nhập nội lực

**Lực dọc:** nhập theo dấu ETABS (`P < 0` là nén). Trong công thức dùng `Pu = −P` (nén dương), đúng dấu ACI (§22.7.4.1 ghi Nu dương khi nén).

**Trục tiết diện (cột ETABS):** cạnh `t3` (Depth) đo theo trục địa phương 2; cạnh `t2` (Width) đo theo trục 3. `M3` làm ứng suất biến đổi theo cạnh t3; `M2` theo cạnh t2. `V2` tác dụng theo trục 2 (chịu bởi bề rộng t2, chiều cao t3); `V3` ngược lại. Bảng tính hiện sơ đồ tiết diện có ghi t3, t2, trục 2, 3 để kỹ sư so với mô hình; đặc tả DCE (`docs/doi-chieu/DCE_Column_DacTa.md` mục 3) cho thấy ghép nhầm cạnh với mô men là lỗi hay gặp.

**Vách (Pier ETABS):** `M3` là mô men trong mặt phẳng vách, `M2` ngoài mặt phẳng. Bảng tính lấy `t3 = Lw` (chiều dài vách), `t2 = tw` (chiều dày). Kiểm trên mô hình khi làm G1.

**Luồng nhập:** sheet thô `COLUMN FORCES` (bảng ETABS *Element Forces - Columns*: Story, Column, Unique Name, Output Case, Station, P, V2, V3, T, M2, M3) và `PIER FORCES` (Story, Pier, Output Case, Location Top/Bottom, P, V2, V3, T, M2, M3). Mỗi đoạn cột (một Story, một Column), mỗi tổ hợp lấy **hai đầu**: chân là Station nhỏ nhất, đầu là Station lớn nhất (giống DCE). **Mọi tổ hợp** cường độ đều được kiểm (§10.4.2.1: Pu và Mu đồng thời của từng tổ hợp; hình R10.4.2.1 trang 159 cho thấy chỉ xét Pmax, Mmax là không đủ). Không dùng nội lực bao.

**Tổ hợp kiểm:** mỗi tổ hợp một hàng (lựa chọn L15): `Pu` lấy ở đầu có |P| lớn hơn; mô men thiết kế mỗi phương `Mc = δ·M2` (phần 2), M2 là mô men đầu có trị tuyệt đối lớn hơn. Khi δ = 1, kiểm như vậy là bao cả hai đầu (mô men hai phương có thể lớn nhất ở hai đầu khác nhau, nên thiên an toàn).

## 4. Lựa chọn phương pháp

Mỗi chỗ tiêu chuẩn cho phép nhiều cách hoặc không nói rõ. Cột "Chọn" là đề xuất của người lập; Nhân chốt ở G0. Số liệu so sánh ở phần 5 (phụ lục). Mã khóa trong `tools/aci/c01_ref.py` (`MAC_DINH`) trùng số L ở bảng này.

| # | Vấn đề | Phương án | Chọn | Lý do | Người chốt, ngày |
|---|---|---|---|---|---|
| L1 | Hệ đơn vị khi tính | Như B01/L1: (A) Inch-Pound; (B) SI theo ACI 318M-19 | B | Theo B01/L1 (đang chờ Nhân xác nhận). Đổi B01/L1 thì đổi ở đây | |
| **L2** | **Nén uốn hai phương** (việc chính của D-05) | (A) tương thích biến dạng, **trục trung hòa xiên** tự tìm, khối ứng suất §22.2.2.4; (B) Bresler nghịch đảo `1/Pn = 1/Pnx + 1/Pny − 1/Po`; (C) đường đồng mức tải `(Mux/Mnx)^α + (Muy/Mny)^α ≤ 1`; (D) trục trung hòa cố định vuông góc hướng mô men (như DCE AO27 = 0); (E) gộp `√(Mx² + My²)` tra một đường một phương | **A** | Chỉ (A) theo đúng chữ §22.4.1.1 và §22.2: cân bằng, tương thích biến dạng ở **mọi** hướng; §22.2.2.4.1 nói rõ khối ứng suất giới hạn bởi đường **song song trục trung hòa**, §22.2.2.4.2 đo c vuông góc trục trung hòa, tức là trục xiên được dùng trực tiếp. ACI 318-19 **không** còn ghi (B), (C) (R6.2.5 chỉ dẫn tổng quan Furlong 2004, trang 72). Phụ lục mục 2: (D) cho FS cao hơn (A) **23–39 %** ở cột dẹt K3, K4 (kém an toàn, cùng kết luận với C01 TCVN); (C) α = 1 thấp hơn (A′) 2–28 %, α = 1,5 cao hơn (A′) tới 2,8 % (K1, K2, K5); (B) thấp hơn (A) 3–11 % và không dùng được khi kéo. Giữ (B) làm T1 (mục 5) | |
| L3 | Định nghĩa hệ số an toàn FS | (A) theo **tia**: tăng (Pu, Mu3, Mu2) cùng tỉ lệ tới mặt φ(Pn, Mn3, Mn2), `FS = OB/OA`; (B) giữ Pu, tăng mô men | A | Cùng định nghĩa với C01 TCVN (`C01_TCVN_01` mục 2.3). Cách ETABS định nghĩa D/C xác nhận trên máy khi đối chiếu G3, không suy đoán trước. (B) không xác định khi `Pu > φPn,max`. Bảng tính hiện thêm φMn ở P = Pu để tham khảo | |
| L4 | Quan hệ ứng suất–biến dạng bê tông | (A) khối chữ nhật 0,85·f'c, `a = β1·c` (§22.2.2.4); (B) parabol–chữ nhật hay dạng khác thỏa §22.2.2.3 | A | §22.2.2.4 khẳng định khối chữ nhật thỏa §22.2.2.3; ETABS, spColumn dùng khối này; tính được bằng hình học đa giác, không cần tích phân | |
| L5 | Bê tông bị thép chiếm chỗ trong vùng nén | (A) trừ: ứng suất thép trong khối nén lấy `fs − 0,85·f'c`; (B) không trừ | A | Nhất quán với Po (22.4.2.2) dùng `Ag − Ast`. (B) cho FS cao hơn 0,2–3,2 % (phụ lục mục 4) Mặt khả năng có bước nhảy khi mép khối nén đi qua hàng thép, xem mục 5 | |
| L6 | φ trong vùng chuyển tiếp | (A) nội suy theo εt, Bảng 21.2.2(b), (d), (f); (B) lấy 0,65 (chú thích [1] Bảng 21.2.2) | A | Như B01/L3. (B) giảm FS tới 27,5 % ở cột lực dọc nhỏ (K6) | |
| L7 | Biến dạng chảy εty | (A) `fy/Es`; (B) 0,002 cho Grade 420 | A | Như B01/L4 | |
| L8 | Ảnh hưởng lệch tầng (sway) | (A) ETABS chạy phân tích bậc hai P-Δ (§6.7) với độ cứng §6.6.3.1.1 (bảng tính coi `δs = 1`); bảng tính chỉ tính ảnh hưởng dọc thân cột theo §6.6.4.5 (khung không lệch) cho **mọi** cột, đúng §6.6.4.6.4; (B) tính δs theo (6.6.4.6.2b) trong bảng tính; (C) bỏ qua | A | (B) cần ΣPu, ΣPc của cả tầng, bảng tính một cột không có. P-Δ trong ETABS là cách làm thường ngày ở CC1. Tham số `PDelta_ETABS = Có/Không`; Không mà kỹ sư khai khung lệch thì gắn nhãn VƯỢT PHẠM VI | |
| L9 | (EI)eff | (A) (6.6.4.4.4a) `0,4·Ec·Ig/(1 + βdns)`; (B) (6.6.4.4.4b) có `Es·Ise`; (C) (6.6.4.4.4c) với I theo Bảng 6.6.3.1.1(b) | A | Đơn giản, không phụ thuộc bố trí thép. R6.6.4.4.4 ghi (a) kém chính xác hơn (b), (c), thường thiên an toàn ở cột nhiều thép | |
| L10 | βdns | (A) tính theo từng tổ hợp: tải dài hạn có hệ số / tải có hệ số; (B) tham số chung, mặc định 0,6 (R6.6.4.4.4) | B | ETABS không xuất riêng phần tải dài hạn của từng tổ hợp. Kỹ sư sửa được tham số | |
| L11 | Hệ số chiều dài tính toán k | (A) k = 1,0 (§6.6.4.4.3 cho phép với cấu kiện không lệch); (B) nhập theo biểu đồ Jackson–Moreland | A | Theo L8 mọi cột tính như không lệch; R6.6.4.4.3 khuyên k = 1,0. Tham số mở cho kỹ sư | |
| L12 | Bán kính quán tính r | (A) `√(Ig/Ag)` (6.2.5.2), bằng 0,289h chữ nhật, 0,25D tròn; (B) 0,30h chữ nhật (§6.2.5.2(b)) | A | (A) đúng hình học, klu/r lớn hơn 4 % so với (B), thiên an toàn | |
| L13 | Cm | (A) (6.6.4.5.3a) từ mô men hai đầu cùng tổ hợp; (B) Cm = 1,0 | A | Đúng điều khoản; cột cong hai chiều có Cm nhỏ. Phụ lục mục 5: (B) giảm FS tới 20 % | |
| L14 | M2,min khi uốn hai phương | (A) áp từng phương riêng (hai lần kiểm: M2,min phương 3 với mô men thật phương 2, và ngược lại), lấy FS nhỏ hơn; (B) áp đồng thời hai phương | A | R6.6.4.5.4 (trang 83): không có ý áp độ lệch tâm tối thiểu đồng thời hai phương. (B) giảm FS tới 11 % (phụ lục mục 5) | |
| L15 | Hàng kiểm của một tổ hợp | (A) một hàng: Pu ở đầu có \|P\| lớn hơn, Mc mỗi phương; (B) ba hàng: chân, đầu (mô men bậc một), giữa (Mc) | A | Mc ≥ M2 ≥ mô men đầu nên (A) bao (B), ít cột hơn; chênh Pu hai đầu (trọng lượng một đoạn cột) nhỏ | |
| L16 | Lực dọc Nu khi tính Vc | (A) lấy Pu cùng tổ hợp, cả nén lẫn kéo; (B) chỉ kéo (như B01/L9) | A | Cột kiểm từng tổ hợp nên Nu và Vu đồng thời (khác dầm dùng bao, B01/L8, L9). Nén làm tăng Vc đúng Bảng 22.5.5.1; giới hạn `Nu/(6·Ag) ≤ 0,05·f'c` (§22.5.5.1.2) | |
| L17 | d khi tính cắt | (A) `d = 0,8·h` theo phương cắt; (B) tới tâm hàng thép ngoài cùng | A | Cột thép phân bố nhiều hàng, khó định nghĩa "thép chịu kéo". §22.5.2.2(a) cho phép 0,8D với tiết diện tròn; với chữ nhật dùng cùng tỉ lệ. Ở ca nháp CK01–CK10, (B) phần lớn cho φVn lớn hơn 1,5–14,6 % nhưng nhỏ hơn tới 11 % ở cạnh mỏng h = 200 mm (CK08 phương 3), nên không thiên an toàn đều một phía | |
| L18 | ρw trong Vc (Bảng 22.5.5.1(b), (c)) | (A) `0,5·Ast/(bw·d)`; (B) thép một mặt kéo | A | Thép đối xứng: nửa tiết diện phía kéo chứa khoảng nửa Ast | |
| L19 | Vc khi `Av ≥ Av,min` | Như B01/L7: (A) Bảng 22.5.5.1(a); (B) (b); (C) lớn hơn của (a), (b) | C | Giữ cùng lựa chọn với B01 | |
| L20 | Cắt hai phương | (A) §22.5.1.10, §22.5.1.11: bỏ tương tác khi một phương `vu/φvn ≤ 0,5`, nếu không thì tổng ≤ 1,5; (B) kiểm từng phương độc lập | A | Đúng điều khoản; R22.5.1.11 nói (B) có thể không an toàn | |
| L21 | Xoắn | (A) chỉ gắn nhãn khi `Tu ≥ φTth` (§10.5.4.1); (B) tính xoắn theo chương 9 | A | R10.5.4 (trang 159): xoắn trong cột nhà thường không đáng kể | |
| L22 | Vách trong C01 | (A) C01 chỉ nhận cột, vách để C02; (B) C01 nhận vách chữ nhật cho phần nén uốn (§11.5.2.1), C02 làm cắt trong mặt phẳng, vùng biên | B | Danh mục ghi C01 nhận cả *Pier Forces*; cùng phương pháp phần 1, không phải viết lại. C01 TCVN cũng gộp cột, vách | |
| L23 | Cách dựng (A) của L2 trong Excel không VBA (QD01 mục 6) | (E1) hàm `LET`/`LAMBDA` lặp chia đôi cố định số bước, chính xác, cần Excel 365 / 2024; (E2) **lưới**: tính sẵn mặt khả năng cho 19 kinh tuyến × 40 giá trị c mỗi tiết diện, mỗi tổ hợp nội suy hai lần (phụ lục mục 3); (E3) hàm VBA | E2 | Chạy được trên mọi Excel; công thức hàng chỉ dùng `INDEX`, `MATCH`. Lưới `u` 5° × 40 c lệch (A) **−1,0 % đến −0,1 %** ở 8 ca, luôn thiên an toàn; lưới chia đều θ kém an toàn tới +7,8 % ở vách dẹt (K5) nên phải dùng ánh xạ `θ = atan(tan u · (t3/t2)²)`. (E1) để Nhân chọn nếu công ty dùng thống nhất Excel 365. (E3) trái QD01 mục 6 (VBA không được là nơi duy nhất chứa công thức) | |
| L24 | Cỡ thép No. khi dùng thép VN (đai No. 10 / No. 13, lớp bảo vệ) | Như B01/L18 | Theo B01/L18 | Ảnh hưởng §25.7.2.2 (đai Ø10 đủ cho thanh ≤ No. 32 = 32,3 mm) | |
| L25 | Diện tích hiệu dụng giảm (§10.3.1.2) | (A) không dùng; (B) cho phép khai Ag hiệu dụng ≥ Ag/2 | A | Ít dùng; dễ nhầm với hàm lượng tối thiểu. Ghi ở giới hạn | |

## 5. Kiểm tra

**T1 kiểm nhanh** (kiến trúc mục 4):

| Đại lượng | Cách T1 | Khoảng lệch chấp nhận T3 / T1 |
|---|---|---|
| Nén uốn hai phương | Đồng mức tải tuyến tính (L2(C), α = 1): `FS1 = 1/(Mu3/φMn3 + Mu2/φMn2)` với φMn3, φMn2 đọc trên hai kinh tuyến θ = 0° và 90° của lưới tại P = Pu (một phương, không nội suy góc) | 0,95 – 1,40 (tạm; phụ lục: (A)/(C α = 1) = 0,95 ở ca kéo K7 do khác định nghĩa FS, 1,08–1,33 ở các ca nén). Ngoài khoảng: nhãn **XEM LẠI** |
| Nén đúng tâm | `φPn,max = 0,65·0,80·[0,85·f'c·(Ag − Ast) + fy·Ast]` so với Pu | Bằng nhau tuyệt đối với T3 khi Mu = 0 |
| Cắt | Như B01 T1: `φVn1 = 0,75·(0,17·√f'c·bw·d + Av·fyt·d/s)` từng phương | 0,80 – 1,30 (tạm; cột có lực nén làm Vc tăng) |

**T2:** `TM_NenUon` (một đoạn cột, một tổ hợp do người dùng chọn: các bước phần 1, 2, kèm ảnh mặt cắt có trục trung hòa và vùng nén tại điểm chạm), `TM_Cat`, `TM_CauTao`.

**Ca kiểm (G2, việc sau D-05 chưa có ID trong `PhanCong.md`)** trong `tests/cases/ACI/C01/`, theo ca biên QD03 mục 3:

| Ca | Loại | Nguồn đề xuất |
|---|---|---|
| Cột vuông, uốn hai phương 45°, nén vừa | Ca chuẩn | `doc_lap` (`tools/aci/c01_ref.py`) |
| N = 0, uốn thuần một phương | Ca biên | `tinh_tay` (lời giải dạng kín cốt kép, như `kiem_c01_ref.py`) |
| Kéo lệch tâm | Ca biên | `doc_lap` |
| Nén đúng tâm, chạm φPn,max | Ca biên | `tinh_tay` |
| Một phương mô men bằng 0 | Ca biên | `tinh_tay` |
| Độ mảnh lớn, δ > 1, M2,min khống chế | Ca biên | `tinh_tay` |
| Cột dẹt 700×200, mô men chủ yếu cạnh dài (nơi (D) sai nhiều) | Ca riêng của C01 | `doc_lap` + đối chiếu ETABS |
| Cắt hai phương có tương tác (22.5.1.11) | Ca riêng | `tinh_tay` |

Đã có 10 ca **nháp** `CK01…CK10` (CK09, CK10 ở đoạn dưới); 8 ca đầu (nguồn `doc_lap`, sinh bằng `tools/aci/sinh_ca_c01.py`) phủ đủ các dòng của bảng trên (CK07 ca chuẩn 45°; CK06 uốn thuần N = 0, nén đúng tâm, kéo đúng tâm; CK01 chặn trần φPn,max và một phương mô men bằng 0; CK04 kéo lệch tâm; CK03 độ mảnh M2,min; CK02 cắt hai phương có tương tác; CK08 cột dẹt 700 × 200), thêm cột tròn CK05; tính tay tự kiểm cả 10 ca ở `C01_ACI_06_TinhTay_TuKiem.pdf` (sinh bằng `tools/aci/tinh_tay_c01_pdf.py`). Cột 700 × 200 chưa đối chiếu ETABS. Người kiểm khác tính lại thì đổi nguồn thành `tinh_tay`.

Rà soát 18/12/2026 thấy các mục "Kiểm tra" của phần 2–4 đòi những ca chưa có; đã thêm **CK09** (cột 600 × 300 lu 6 m: Pu ≥ 0,75·Pc nên MẤT ỔN ĐỊNH; kéo lớn làm Vc = 0, vượt giới hạn tiết diện (22.5.1.2), thiếu Av,min, s > s_max_cat; cấu tạo không đạt) và **CK10** (vách 1 500 × 300: fy 700 > 690, VƯỢT PHẠM VI, bỏ V2 trong mặt phẳng, cấu tạo vách không đạt). Chương trình tham chiếu tính đủ các bước phần 1–4 và các nhãn tương ứng. Tính tay 10 ca: 840 phép so, 0 lệch; mọi đại lượng và nhãn ghi trong 10 file ca đều được so.

Lưu ý khi so FS (rà soát 18/12): với L5-A, khi mép khối nén `a = β1·c` đi qua một hàng thép, thép đó bắt đầu bị trừ `0,85·f'c` nên Pn giảm đột ngột một lượng `0,85·f'c·As_hàng` (ví dụ cột 400×600, f'c 28, hàng 3Ø20 giữa tiết diện: Pn giảm 13 kN, 0,43 %). Nếu tia tải rơi đúng chỗ nhảy, tia cắt mặt khả năng hai lần và hai bộ giải khác nhau có thể lấy hai giao điểm khác nhau. Chạy 450 tiết diện ngẫu nhiên: lệch lớn nhất giữa chương trình và bản tính tay do nguyên nhân này là 0,33 %, nằm trong dung sai 0,5 %; với hàng thép lớn ở cột f'c cao có thể vượt. Đề xuất bảng tính và chương trình cùng lấy **giao điểm cho FS nhỏ hơn** (câu hỏi cho Nhân, báo cáo tuần câu 10).

Dung sai đề xuất: tương đối 0,5 % cho kết quả theo (A) chính xác; **1,5 %** cho FS của bảng tính dựng bằng lưới (L23 = E2). Nhân chốt cùng các ca.

**Đối chiếu ngoài (G3):** ETABS Concrete Frame Design ACI 318-19 (cột) trên một bộ số dự án thật. Chênh lệch biết trước: ETABS dựng mặt tương tác bằng số đường và số điểm rời rạc (đặt trong Design Preferences) nên D/C có thể lệch vài phần trăm; cách ETABS lấy (EI)eff, βdns, Cm, M2,min, d khi tính cắt phải xác nhận trên máy rồi ghi vào bảng chênh lệch, không suy đoán trước. spColumn (nếu công ty có) chỉ để đối chiếu, không chép (AGENTS quy tắc 6).

## 6. Giới hạn và việc chưa làm

- Cốt đai xoắn ốc; tiết diện chữ L, T, lõi, thép không đối xứng; chương 18.
- δs trong bảng tính (khung lệch không chạy P-Δ); hệ số k theo biểu đồ Jackson–Moreland.
- Nối chồng thép dọc theo ứng suất thép (§10.7.5.2, Bảng 10.7.5.2.2): bảng tính có εs của từng thanh tại điểm chạm nên làm được ở bản sau.
- §10.3.1.2 diện tích hiệu dụng giảm (L25).
- Vách: cắt trong mặt phẳng, thép ngang tối thiểu, vùng biên (C02).

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 17/12/2026 | Đức | Bản đầu (D-05), chờ duyệt G0 |
| b1 | 18/12/2026 | Đức | Rà soát lần 2: mục 5 và L5 ghi bước nhảy của mặt khả năng khi mép khối nén đi qua hàng thép (ảnh hưởng so FS, đề xuất lấy giao điểm cho FS nhỏ hơn) |
| b1 | 18/12/2026 | Đức | L17 sửa lý do theo số liệu ca nháp. Thêm ca kiểm nháp, tính tay `C01_ACI_06`. Rà soát phần 0–4: đối chiếu từng bước với `c01_ref.py`; số trang của 73 lần dẫn điều khoản ở phần 1–4 đều có số điều khoản trên trang PDF đã ghi; các số dẫn từ phụ lục khớp `C01_ACI_05`. Thêm CK09, CK10 cho các ca biên còn thiếu; chương trình tham chiếu tính đủ phần 4 (sửa nghĩa bước 7) và các nhãn |
