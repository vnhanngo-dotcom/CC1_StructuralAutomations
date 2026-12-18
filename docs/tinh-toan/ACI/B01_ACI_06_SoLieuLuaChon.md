# B01 Dầm BTCT ACI — Số liệu cho các lựa chọn phương pháp (phụ lục G0)

> Sinh tự động bởi `python -I tools/aci/bang_lua_chon_b01.py` từ đầu vào các ca kiểm nháp `tests/cases/ACI/B01/CK*.json`.
> Mục đích: giúp Nhân chốt L1–L22 (`B01_ACI_00_TongQuan.md` mục 4) bằng con số. Không phải kết luận thiết kế.
> Cột "Đề xuất" là phương án trong cột "Chọn" của tài liệu. Chênh lệch tính so với phương án đề xuất.
> Mỗi lựa chọn có mục "Công thức": công thức theo N, mm, MPa, điều khoản, trang file PDF ACI 318-19 bản hệ SI (`ACI-318M-19-Metric.pdf`, trang PDF = trang in + 2) và thay số cho một ca, đủ để kiểm tay. Diễn giải sinh bằng `tools/aci/dien_giai_b01.py` từ cùng kết quả của chương trình.
> Chương trình tính: `tools/aci/b01_ref.py`, tự kiểm bằng `tools/aci/kiem_b01_ref.py` (46 phép so với tính tay hệ SI, lời giải giải tích và hệ số bản Inch-Pound quy đổi).

## Các ca dùng để so

| Ca | Mô tả |
|---|---|
| CK01 | Dầm 300x600 cốt đơn, uốn và cắt thường, có võng; P nén 100 kN bị bỏ khi tính Vc (L9) |
| CK02 | Dầm 300x600 cốt kép 7Ø25 / 3Ø22, M dương: thép nén chưa chảy (fs' < fy) |
| CK03 | Dầm 300x500, hàng M âm bằng 0: FS_M không tính, không yêu cầu As,min |
| CK04 | Dầm 300x600, V = 500 kN, đai 4 nhánh Ø10 a100: Vs,req > 0,33·√f'c·bw·d, bước đai tối đa giảm một nửa |
| CK05 | Dầm 400x700, T = 60 kN·m > φTth, đai kín Ø12 a100, thép giá 2Ø14 mỗi bên; P kéo 80 kN giảm Vc, Tth |
| CK06 | Dầm 250x500 5Ø25 hai lớp, f'c 25: εt trong vùng chuyển tiếp, φ nội suy, không đạt §9.3.3.1 |
| CK07 | Dầm 300x1000, đai Ø6 a250 fyt 240 MPa: Av < Av,min, Vc theo Bảng 22.5.5.1(c) có λs < 1; h > 900 mm cần thép giá |
| CK08 | Dầm 400x700, T = 45 kN·m > φTth, V = 350 kN, đai kín 4 nhánh Ø12 a100: chỉ hai nhánh ngoài chịu xoắn, mỗi nhánh nhận 1/4 phần cắt (phần 3 bước 18) |
| CK09 | Dầm 250x400, M dương: một thanh Ø22 ở mép kéo, kiểm phân bố thép theo bề rộng mặt kéo (§24.3.3); M âm: As < As,min nhưng ≥ (4/3)·As,req (§9.6.1.3) |
| CK10 | Dầm 300x600, Ma = 35 kN·m ≤ (2/3)·Mcr: Ie = Ig (Bảng 24.2.3.5(a)), tải nhỏ |

## L2 — Thép nén khi tính Mn (hàng M dương)

A: tương thích biến dạng; B: giả thiết thép nén chảy; C: bỏ thép nén.

| Ca | Phương án | c (mm) | fs' (MPa) | φMn (kN·m) | Lệch | Loại |
|---|---|---|---|---|---|---|
| CK01 | A (đề xuất) | 63,4 | 51,2 | 182,5 | 0,0 % | keo |
| CK01 | B | 65,2 | 0,0 | 182,5 | 0,0 % | keo |
| CK01 | C | 65,2 | 0,0 | 182,5 | 0,0 % | keo |
| CK02 | A (đề xuất) | 170,0 | 384,7 | 577,8 | 0,0 % | keo |
| CK02 | B | 163,3 | 420,0 | 580,8 | 0,5 % | keo |
| CK02 | C | 237,8 | 0,0 | 470,8 | -18,5 % | chuyen_tiep |
| CK06 | A (đề xuất) | 201,1 | 420,0 | 264,3 | 0,0 % | chuyen_tiep |
| CK06 | B | 201,1 | 420,0 | 264,3 | 0,0 % | chuyen_tiep |
| CK06 | C | 228,3 | 0,0 | 231,2 | -12,5 % | chuyen_tiep |

Nhận xét: CK02 (thép nén chưa chảy) là ca phân biệt A với B. Phương án C chỉ khác A khi thép nén thực sự làm việc.

### Công thức L2 — thay số CK02, hàng M dương

Công thức và trích dẫn:

| Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang PDF |
|---|---|---|---|
| β1 | `0,85 khi 17 ≤ f'c ≤ 28; 0,85 − 0,05·(f'c − 28)/7 khi 28 < f'c < 55; 0,65 khi f'c ≥ 55` | Bảng 22.2.2.4.3 | 401 |
| εcu, khối ứng suất | `εcu = 0,003; ứng suất 0,85·f'c trên chiều cao a = β1·c` | §22.2.2.1, §22.2.2.4.1 | 400 |
| εty | `fy/Es (L4-A); Es = 200 000 MPa` | §21.2.2.1, §20.2.2.2 | 394, 376 |
| c_Y (thép nén chảy) | `[As·fy − As'·(fy − 0,85·f'c)] / (0,85·f'c·β1·b)` | Cân bằng lực, §22.2 | 400–401 |
| c_E (thép nén chưa chảy) | `A·c² + B·c + C = 0; A = 0,85·f'c·β1·b; B = As'·(600 − 0,85·f'c) − As·fy; C = −600·As'·d'` | §22.2, §20.2.2.1 (fs' = Es·εs') | 400, 375 |
| fs' | `min(fy; 600·(c − d')/c)` | §20.2.2.1 | 375 |
| Mn | `0,85·f'c·b·a·(d − a/2) + As'·(fs' − 0,85·f'c)·(d − d')` | §22.3.1.1, §22.2 | 401 |
| εt, φ | `εt = 0,003·(dt − c)/c; φ theo Bảng 21.2.2` | §21.2.2, Bảng 21.2.2 | 395 |

Thay số:

- Đầu vào: b = 300 mm; h = 600 mm; f'c = 28 MPa; fy = 420 MPa; As (dưới, kéo) = 3 436,1 mm²; d = 513,9 mm; dt = 537,5 mm; As' (trên, nén) = 1 140,4 mm²; d' = 61,0 mm; Es = 200 000 MPa
- β1 = 0,850; εty = 420/200 000 = 0,00210
- **A, bước 11:** c_Y = [3 436,1·420 − 1 140,4·(420 − 0,85·28)] / (0,85·28·0,850·300) = 163,35 mm
- **A, bước 12:** εs' = 0,003·(163,35 − 61,00)/163,35 = 0,00188 < εty = 0,00210 → thép nén chưa chảy, giải bước 13
- **A, bước 13:** A = 6 069,0; B = -786 072; C = -41 738 572 → c = [−B + √(B² − 4·A·C)]/(2·A) = 169,98 mm. Chương trình (chia đôi): 169,98 mm
- **A, bước 16:** fs' = 600·(169,98 − 61,00)/169,98 = 384,68 MPa
- **A, bước 15, 17:** a = 0,850·169,98 = 144,48 mm; Mn = 0,85·28·300·144,48·(513,93 − 144,48/2) + 1 140,4·(384,68 − 0,85·28)·(513,93 − 61,00) = 455 652 069 + 186 402 756 = 642 054 825 N·mm (642,05 kN·m)
- **A, bước 18–21:** εt = 0,003·(537,50 − 169,98)/169,98 = 0,00649; φ = 0,9000; φMn = 577 849 343 N·mm (577,85 kN·m)
- **B:** c = c_Y = 163,35 mm, fs' = fy → Mn = 645 303 629 N·mm (645,30 kN·m), φMn = 580 773 266 N·mm (580,77 kN·m)
- **C:** As' = 0 → c = As·fy/(0,85·f'c·β1·b) = 237,79 mm; εt = 0,00378 → chuyen_tiep, φ = 0,7901; φMn = 470 764 585 N·mm (470,76 kN·m)

## L3, L4 — Hệ số φ vùng chuyển tiếp và εty (CK06, hàng M dương)

L3 A: nội suy theo εt; B: lấy 0,65. L4 A: εty = fy/Es; B: 0,002.

| L3 | L4 | εty | εt | Loại | φ | φMn (kN·m) | §9.3.3.1 |
|---|---|---|---|---|---|---|---|
| A | A | 0,00210 | 0,00353 | chuyen_tiep | 0,7689 | 264,3 | Không đạt |
| A | B | 0,00200 | 0,00353 | chuyen_tiep | 0,7772 | 267,1 | Không đạt |
| B | A | 0,00210 | 0,00353 | chuyen_tiep | 0,6500 | 223,4 | Không đạt |
| B | B | 0,00200 | 0,00353 | chuyen_tiep | 0,6500 | 223,4 | Không đạt |

Nhận xét: hàng này đã không đạt §9.3.3.1 nên L3 chỉ đổi con số báo cáo. L4 chỉ đổi εty khoảng 5 % với thép 420 MPa.

### Công thức L3, L4 — thay số CK06, hàng M dương

Công thức và trích dẫn:

| Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang PDF |
|---|---|---|---|
| εt | `0,003·(dt − c)/c` | §21.2.2, Hình R21.2.2a | 395 |
| φ (cột Other) | `εt ≤ εty: 0,65; εty < εt < εty + 0,003: 0,65 + 0,25·(εt − εty)/0,003; εt ≥ εty + 0,003: 0,90` | Bảng 21.2.2 | 395 |
| εty | `A: fy/Es; B: 0,002 (cho phép với Grade 420)` | §21.2.2.1 | 394 |
| Kéo khống chế | `εt ≥ εty + 0,003` | §9.3.3.1 | 132 |

Thay số:

- Đầu vào: b = 250 mm; h = 500 mm; f'c = 25 MPa; fy = 420 MPa; As (dưới, 2 lớp) = 2 454,4 mm²; d = 415,5 mm; dt = 437,5 mm; As' (trên) = 307,9 mm²; d' = 57,0 mm; Es = 200 000 MPa
- c = 201,09 mm; εt = 0,003·(437,50 − 201,09)/201,09 = 0,00353
- **L4-A:** εty = 0,00210; εty + 0,003 = 0,00510 > εt → chuyển tiếp, không đạt §9.3.3.1
- **L3-A:** φ = 0,65 + 0,25·(0,00353 − 0,00210)/0,003 = 0,7689; φMn = 0,7689·343 705 850 = 264 274 475 N·mm (264,27 kN·m)
- **L3-B:** φ = 0,65 → φMn = 223 408 802 N·mm (223,41 kN·m)
- **L4-B:** εty = 0,002 → φ = 0,65 + 0,25·(0,00353 − 0,002)/0,003 = 0,7772

## L7 — Vc khi Av ≥ Av,min

A: Bảng 22.5.5.1(a); B: (b); C: lớn hơn của (a), (b) (đề xuất). Khi Av < Av,min (CK07) cả ba dùng (c).

| Ca | ρw | Av ≥ Av,min | Vc A (kN) | Vc B (kN) | Vc C (kN) | FS_V C | FS_V A |
|---|---|---|---|---|---|---|---|
| CK01 | 0,25 % | Đạt | 145,7 | 76,6 | 145,7 | 1,916 | 1,916 |
| CK02 | 0,74 % | Đạt | 138,7 | 104,9 | 138,7 | 1,094 | 1,094 |
| CK03 | 0,38 % | Đạt | 119,0 | 72,4 | 119,0 | 3,306 | 3,306 |
| CK04 | 0,91 % | Đạt | 145,1 | 117,7 | 145,1 | 1,281 | 1,281 |
| CK05 | 0,60 % | Đạt | 217,1 | 149,3 | 217,1 | 3,083 | 3,083 |
| CK06 | 0,30 % | Đạt | 88,3 | 49,2 | 88,3 | 1,694 | 1,694 |
| CK07 | 0,33 % | Không đạt | 95,5 | 95,5 | 95,5 | 0,916 | 0,916 |
| CK08 | 0,60 % | Đạt | 229,2 | 161,4 | 229,2 | 3,085 | 3,085 |
| CK09 | 0,27 % | Đạt | 76,2 | 41,1 | 76,2 | 4,225 | 4,225 |
| CK10 | 0,25 % | Đạt | 146,0 | 76,7 | 146,0 | 4,867 | 4,867 |

Nhận xét: (b) chỉ lớn hơn (a) khi `0,66·ρw^(1/3) > 0,17`, tức **ρw > (0,17/0,66)³ = 1,709 %** (bản Inch-Pound: 1,5625 %). Dầm thường có ρw dưới mức này nên C cho kết quả bằng A; C chỉ khác A ở dầm rất nhiều thép. Nếu Nhân chọn A thì bảng tính bớt một cột và không đổi kết quả ở các ca trên.

### Công thức L7 — thay số CK04 (và CK07 cho Bảng 22.5.5.1(c))

Công thức và trích dẫn:

| Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang PDF |
|---|---|---|---|
| Av,min/s | `max(0,062·√f'c·bw/fyt; 0,35·bw/fyt)` | Bảng 9.6.3.4(a), (b) | 140 |
| √f'c | `Không giới hạn khi Av ≥ Av,min; ngược lại ≤ 8,3 MPa` | §22.5.3.1, §22.5.3.2 | 405 |
| Vc (a) | `[0,17·λ·√f'c + Nu/(6·Ag)]·bw·d, dùng khi Av ≥ Av,min` | Bảng 22.5.5.1(a) | 406 |
| Vc (b) | `[0,66·λ·ρw^(1/3)·√f'c + Nu/(6·Ag)]·bw·d, dùng khi Av ≥ Av,min` | Bảng 22.5.5.1(b) | 406 |
| Vc (c) | `[0,66·λs·λ·ρw^(1/3)·√f'c + Nu/(6·Ag)]·bw·d, dùng khi Av < Av,min` | Bảng 22.5.5.1(c) | 406 |
| λs | `√(2/(1 + 0,004·d)) ≤ 1, d tính bằng mm` | (22.5.5.1.3) | 407 |
| Giới hạn Vc | `0 ≤ Vc ≤ 0,42·λ·√f'c·bw·d` | §22.5.5.1.1 | 407 |

Thay số:

- CK04: bw = 300 mm; d = 537,5 mm; f'c = 28 MPa, √f'c = 5,2915; fyt = 420 MPa; ρw = 0,913 %
- Av,min/s = max(0,062·5,2915·300/420; 0,35·300/420) = 0,2500 mm²/mm; Av/s = 3,1416 mm²/mm → Av ≥ Av,min
- (a): 0,17·5,2915·300·537,5 = 145 053 N (145,1 kN)
- (b): 0,66·0,00913^(1/3)·5,2915·300·537,5 = 0,66·0,2090·… = 117 712 N (117,7 kN)
- Giới hạn 0,42·√f'c·bw·d = 358 367 N (358,4 kN); C = max(a, b) = 145 053 N (145,1 kN)
- Ngưỡng (b) > (a): 0,66·ρw^(1/3) > 0,17 ⇔ ρw > (0,17/0,66)³ = 0,01709 = **1,709 %** (không phụ thuộc f'c, bw, d vì hai công thức cùng nhân √f'c·bw·d). Bản Inch-Pound: (2/8)³ = 1,5625 %
- CK07 (Av < Av,min): Av/s = 0,2262 mm²/mm < 0,4375 mm²/mm; √f'c = min(5,2915; 8,3) = 5,2915; λs = √(2/(1 + 0,004·941,5)) = 0,6478; Vc(c) = 0,66·0,6478·0,1494·5,2915·300·941,5 = 95 487 N (95,5 kN)

## L8 — d và ρw khi tính cắt

B (đề xuất): d = min(d_trên, d_dưới), ρw theo thép ít hơn. A_am: theo thép trên kéo. A_duong: theo thép dưới kéo.

| Ca | d B (mm) | Vc B (kN) | d A_am | Vc A_am | d A_duong | Vc A_duong |
|---|---|---|---|---|---|---|
| CK01 | 540,0 | 145,7 | 542,0 | 146,3 | 540,0 | 145,7 |
| CK02 | 513,9 | 138,7 | 539,0 | 145,5 | 513,9 | 151,5 |
| CK03 | 441,0 | 119,0 | 441,0 | 119,0 | 441,0 | 119,0 |
| CK04 | 537,5 | 145,1 | 537,5 | 145,1 | 537,5 | 145,1 |
| CK05 | 637,0 | 217,1 | 637,0 | 217,1 | 637,0 | 217,1 |
| CK06 | 415,5 | 88,3 | 443,0 | 94,1 | 415,5 | 98,4 |
| CK07 | 941,5 | 95,5 | 944,0 | 95,6 | 941,5 | 122,0 |
| CK08 | 637,0 | 229,2 | 637,0 | 229,2 | 637,0 | 229,2 |
| CK09 | 339,0 | 76,2 | 344,0 | 77,4 | 339,0 | 76,2 |
| CK10 | 541,0 | 146,0 | 542,0 | 146,3 | 541,0 | 146,0 |

Nhận xét: B luôn cho Vc nhỏ nhất. L8 và L7 liên quan nhau: theo A, ρw lấy theo thép kéo nhiều hơn nên có thể vượt 1,709 % (CK02, CK06 hàng dương), khi đó Bảng 22.5.5.1(b) lớn hơn (a) và Vc tăng rõ rệt. CK07 (Av < Av,min) dùng (c) có ρw^(1/3) nên Vc tăng theo ρw dù ρw dưới 1,709 %. Theo B, ρw lấy thép ít hơn nên L7 gần như không đổi kết quả.

### Công thức L8 — thay số CK02

Công thức và trích dẫn:

| Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang PDF |
|---|---|---|---|
| d | `Từ mép nén tới trọng tâm thép kéo` | §2.2 (ký hiệu d) | — |
| ρw | `As/(bw·d)` | Bảng 22.5.5.1 (ký hiệu) | 406 |
| L8-B | `d = min(d_trên, d_dưới); ρw = min(As_trên, As_dưới)/(bw·d)` | Lựa chọn của bảng tính | — |

Thay số:

- CK02: thép trên kéo (hàng M âm) As = 1 140,4 mm², d_trên = 539,0 mm; thép dưới kéo (hàng M dương) As = 3 436,1 mm², d_dưới = 513,9 mm
- **B:** d = min = 513,9 mm; ρw = 1 140,4/(300·513,9) = 0,740 %
- **A_am:** ρw = 1 140,4/(300·539,0) = 0,705 %
- **A_duong:** ρw = 3 436,1/(300·513,9) = 2,229 % > 1,709 % → (b) lớn hơn (a) khi L7 = C

## L9 — Lực dọc trong Vc, Tth

A: bỏ qua; B: lấy P của hàng; C: chỉ lấy khi kéo (đề xuất). P theo dấu ETABS, âm là nén.

| Ca | P (kN) | Phương án | Vc (kN) | FS_V | φTth (kN·m) |
|---|---|---|---|---|---|
| CK01 | -100 | A | 145,7 | 1,916 | 5,93 |
| CK01 | -100 | B | 160,7 | 1,991 | 6,81 |
| CK01 | -100 | C (đề xuất) | 145,7 | 1,916 | 5,93 |
| CK05 | 80 | A | 229,2 | 3,129 | 11,74 |
| CK05 | 80 | B | 217,1 | 3,083 | 10,74 |
| CK05 | 80 | C (đề xuất) | 217,1 | 3,083 | 10,74 |

Nhận xét: CK01 nén 100 kN: B cho Vc lớn hơn, C bỏ phần có lợi. CK05 kéo 80 kN: A bỏ phần bất lợi, C giữ lại.

### Công thức L9 — thay số CK01 (nén) và CK05 (kéo)

Công thức và trích dẫn:

| Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang PDF |
|---|---|---|---|
| Nu | `−P (ETABS âm là nén; ACI Nu dương là nén)` | Bảng 22.5.5.1, chú thích [1] | 406 |
| Số hạng lực dọc | `Nu/(6·Ag) ≤ 0,05·f'c` | Bảng 22.5.5.1, §22.5.5.1.2 | 406–407 |
| k_N trong Tth, Tcr | `√(1 + Nu/(0,33·Ag·λ·√f'c))` | Bảng 22.7.4.1(a)(c), Bảng 22.7.5.1(c) | 426 |
| Tth | `0,083·λ·√f'c·(Acp²/pcp)·k_N` | Bảng 22.7.4.1(a) | 426 |

Thay số:

- CK01 phương án B: Nu = +100 000 N (100,0 kN) (nén); Nu/(6·Ag) = 100 000/(6·180 000) = 0,0926 MPa ≤ 0,05·f'c = 1,40 MPa; Vc(a) = (0,17·5,2915 + 0,0926)·300·540,0 = 160 728 N (160,7 kN)
- CK05 phương án C: Nu = -80 000 N (-80,0 kN) (kéo); Nu/(6·Ag) = -0,0476 MPa; Vc(a) = (0,17·5,2915 + (-0,0476))·400·637,0 = 217 073 N (217,1 kN)
- CK05: k_N = √(1 + (-80 000)/(0,33·280 000·5,2915)) = 0,9145; Tth = 14 313 705 N·mm (14,31 kN·m); φTth = 0,75·Tth = 10 735 279 N·mm (10,74 kN·m)

## L12, L14 — Xoắn (CK05)

L12 A: thiết kế cho Tu; B: giảm về φTcr. L14 A: Al đã có = tổng thép dọc trừ thép uốn yêu cầu; B: chỉ thép giá.

| L12 | L14 | Tu tính (kN·m) | FS đai | Al cần (mm²) | Al có (mm²) | FS_Al |
|---|---|---|---|---|---|---|
| A | A | 60,00 | 1,637 | 1 096 | 2 598 | 2,370 |
| A | B | 60,00 | 1,637 | 1 096 | 616 | 0,562 |
| B | A | 42,68 | 2,182 | 780 | 2 598 | 3,332 |
| B | B | 42,68 | 2,182 | 780 | 616 | 0,790 |

Nhận xét: L14 quyết định FS_Al. B rất an toàn: chỉ tính thép giá, bỏ phần dư của thép trên, dưới mà §9.5.4.3 cho cộng.

### Công thức L12, L14 — thay số CK05

Công thức và trích dẫn:

| Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang PDF |
|---|---|---|---|
| Acp, pcp | `b·h; 2·(b + h)` | §22.7.4.1 (ký hiệu) | 425 |
| Tth | `0,083·λ·√f'c·(Acp²/pcp)·k_N, √f'c ≤ 8,3` | Bảng 22.7.4.1(a), §22.7.2.1 | 426, 423 |
| Bỏ qua xoắn | `Tu < φ·Tth, φ = 0,75` | §22.7.1.1, Bảng 21.2.1(c) | 423, 393 |
| Tcr (L12-B) | `0,33·λ·√f'c·(Acp²/pcp)·k_N; Tu tính = min(Tu; φ·Tcr)` | Bảng 22.7.5.1(a), §22.7.3.2 | 426, 424 |
| Aoh, ph, Ao | `x1·y1; 2·(x1 + y1); Ao = 0,85·Aoh` | §22.7.6.1, §22.7.6.1.1 | 427–428 |
| At/s | `Tu/(φ·2·Ao·fyt·cot θ), θ = 45°` | (22.7.6.1a), §22.7.6.1.2(a) | 427, 429 |
| Al,req | `Tu·ph/(φ·2·Ao·fy·tan θ)` | (22.7.6.1b) | 427 |
| Al,min | `nhỏ hơn của (a) 0,42·√f'c·Acp/fy − (At/s)·ph·fyt/fy và (b) 0,42·√f'c·Acp/fy − (0,175·bw/fyt)·ph·fyt/fy` | §9.6.4.3(a), (b) | 140 |
| Al,prov (L14-A) | `As_trên + As_dưới + As_giá − As,req_trên − As,req_dưới` | §9.5.4.3 (cộng thép xoắn vào thép uốn) | 136 |
| fy, fyt khi tính xoắn | `≤ 420 MPa` | §22.7.2.2, Bảng 20.2.2.4(a) | 423, 378 |

Thay số:

- CK05: b = 400 mm, h = 700 mm; Tu = 60 000 000 N·mm (60,00 kN·m); f'c = 28 MPa, √f'c = 5,2915; fy = fyt = 420 MPa
- Acp = 280 000 mm²; pcp = 2 200 mm; k_N = 0,9145 (P kéo, L9)
- Tth = 0,083·5,2915·280 000²/2 200·0,9145 = 14 313 705 N·mm (14,31 kN·m); φTth = 10 735 279 N·mm (10,74 kN·m) < Tu → phải tính xoắn
- x1 = 308 mm; y1 = 608 mm; Aoh = 187 264 mm²; ph = 1 832 mm; Ao = 0,85·Aoh = 159 174 mm²
- **L12-A:** At/s = 60 000 000/(0,75·2·159 174·420) = 0,5983 mm²/mm
- **L12-A:** Al,req = 60 000 000·1 832/(0,75·2·159 174·420) = 1 096,1 mm²
- Al,min: (a) = 385,5 mm²; (b) = 1 176,3 mm²; nhỏ hơn = 385,5 mm²; Al cần = max(Al,req; Al,min) = 1 096,1 mm²
- **L14-A:** Al,prov = 1 520,5 + 1 520,5 + 615,8 − 637,0 − 421,5 = 2 598,3 mm²; FS_Al = 2,370
- **L14-B:** Al,prov = As_giá = 615,8 mm²; FS_Al = 0,562
- **L12-B:** Tcr = (0,33/0,083)·Tth = 56 909 910 N·mm (56,91 kN·m); Tu tính = min(60 000 000; 0,75·56 909 910) = 42 682 433 N·mm (42,68 kN·m)

## L15, L21, L22 — Độ võng (CK01, L = 6 m)

L15 A: Ie giữa nhịp; B: trung bình (Ie_giữa + (Ie_A + Ie_B)/2)/2. L21 A: Ie tải toàn phần cho cả tải dài hạn; B: Ie riêng. L22 A: Δ_TT − Δ_DH; B: Δ_(D+L) − Δ_D (cần thêm sheet D).

| L15 | L21 | L22 | Ie (10⁹ mm⁴) | Δ_TT (mm) | Δ_DH (mm) | Δ_L (mm) | Δ_sau (mm) |
|---|---|---|---|---|---|---|---|
| A | A | A | 1,747 | 6,39 | 4,23 | 2,16 | 9,68 |
| A | A | B | 1,747 | 6,39 | 4,23 | 2,85 | 10,37 |
| A | B | A | 1,747 | 6,39 | 3,38 | 3,00 | 9,02 |
| A | B | B | 1,747 | 6,39 | 3,38 | 2,85 | 8,87 |
| B | A | A | 1,341 | 8,32 | 5,51 | 2,81 | 12,62 |
| B | A | B | 1,341 | 8,32 | 5,51 | 3,71 | 13,51 |
| B | B | A | 1,341 | 8,32 | 3,38 | 4,94 | 10,96 |
| B | B | B | 1,341 | 8,32 | 3,38 | 3,71 | 9,73 |

Giới hạn CK01: L/360 = 16,7 mm, L/480 = 12,5 mm. Nhận xét:

- **L15:** Ie giữa nhịp (A, đề xuất) cho độ võng **nhỏ hơn** cách lấy trung bình (B): Δ_TT 6,39 so với 8,32 mm, tức A nhỏ hơn B 23 % (B lớn hơn A 30 %) ở ca này, vì mặt cắt gối nứt nhiều. Tiêu chuẩn cho phép A với dầm lăng trụ (§24.2.3.7), nhưng A không thiên an toàn. B ở đây dùng cùng bố trí thép cho hai gối.
- **L21:** Ie riêng cho tải dài hạn (B) làm Δ_DH, Δ_sau nhỏ hơn (kém an toàn như tài liệu ghi), nhưng làm Δ_L theo L22 A lớn hơn. A nhất quán hơn.
- **L22:** A cho Δ_L nhỏ hơn B vì phần L dài hạn nằm trong DH; mức chênh phụ thuộc tỉ lệ L dài hạn trong tổ hợp DH (CK01 giả định D chiếm khoảng 83 % DH).

### Công thức L15, L21, L22 — thay số CK01

Công thức và trích dẫn:

| Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang PDF |
|---|---|---|---|
| Ec | `4700·√f'c` | (19.2.2.1.b), §24.2.3.4 | 358, 459 |
| fr | `0,62·λ·√f'c` | (19.2.3.1) | 358 |
| Mcr | `fr·Ig/yt, Ig = b·h³/12, yt = h/2` | (24.2.3.5) | 459 |
| kd, Icr | `(b/2)·kd² + [(n − 1)·As' + n·As]·kd − [(n − 1)·As'·d' + n·As·d] = 0; Icr = b·kd³/3 + n·As·(d − kd)² + (n − 1)·As'·(kd − d')²` | Cơ học đàn hồi, §24.2.3.1 | 458 |
| Ie | `Ma ≤ (2/3)·Mcr: Ig; ngược lại Icr/[1 − ((2/3)·Mcr/Ma)²·(1 − Icr/Ig)]` | Bảng 24.2.3.5 | 459 |
| Ie dùng cho nhịp | `A: Ie giữa nhịp; B: trung bình mặt cắt mô men dương và âm` | §24.2.3.7, §24.2.3.6 | 459 |
| Δ | `5·L²/(48·Ec·Ie)·[MC + 0,1·(MA + MB)]` | Đàn hồi, §24.2.3.1 (B01_ACI_04 mục 3.3) | 458 |
| λΔ | `ξ/(1 + 50·ρ'), ξ = 2,0 (≥ 5 năm)` | (24.2.4.1.1), Bảng 24.2.4.1.3 | 460 |
| Giới hạn | `Δ_L ≤ L/360; Δ_sau ≤ L/480` | Bảng 24.2.2 | 458 |

Thay số:

- CK01: b = 300 mm, h = 600 mm, L = 6 000 mm; As (dưới) = 942,5 mm², d = 540,0 mm; As' (trên) = 402,1 mm², d' = 58,0 mm
- Ec = 4700·√28 = 24 870 MPa; n = 200 000/Ec = 8,042; fr = 0,62·√f'c = 3,281 MPa
- Ig = 5,4000·10⁹ mm⁴; Mcr = 3,281·5 400 000 000/300 = 59 053 169 N·mm (59,05 kN·m); (2/3)·Mcr = 39 368 780 N·mm (39,37 kN·m)
- kd = 137,30 mm; Icr = 1,5057·10⁹ mm⁴
- M_TT (Start, Mid, End) = -80 000 000 N·mm (-80,00 kN·m); 90 000 000 N·mm (90,00 kN·m); -80 000 000 N·mm (-80,00 kN·m)
- **L15-A:** Ma = MC = 90 000 000 > (2/3)·Mcr → Ie = 1 505 735 990/[1 − (39 368 780/90 000 000)²·(1 − 1 505 735 990/5 400 000 000)] = 1,7468·10⁹ mm⁴
- Δ_TT = 5·6 000²/(48·24 870·1 746 775 095)·[90 000 000 + 0,1·(-80 000 000 + -80 000 000)] = 86,3212·10⁻⁹·74 000 000 = 6,39 mm
- Δ_DH: cùng Ie (L21-A), M_DH = -55 000 000; 60 000 000; -55 000 000 N·mm → 4,23 mm; **L22-A:** Δ_L = Δ_TT − Δ_DH = 2,16 mm
- ρ' = 402,1/(300·540,0) = 0,00248; λΔ = 2,0/(1 + 50·0,00248) = 1,7792; Δ_sau = 1,7792·4,23 + 2,16 = 9,68 mm
- Giới hạn: L/360 = 16,7 mm; L/480 = 12,5 mm
- **L15-B:** Ie_A = Ie_B = 0,9349·10⁹ mm⁴ (mặt cắt gối, thép trên kéo, Ma = |MA|); Ie = (1,7468 + 0,9349)/2 = 1,3408·10⁹ mm⁴
- **L21-B:** Ie_DH tính với Ma = MC_DH = 60 000 000 → 2,1837·10⁹ mm⁴
- **L22-B:** Δ_L = Δ_TT − Δ_D, M_D = -45 000 000; 50 000 000; -45 000 000 N·mm → Δ_L = 2,85 mm

## L17 — fs khi kiểm phân bố thép (CK01, thép dưới)

| Phương án | fs (MPa) | s_max (mm) |
|---|---|---|
| A (2/3)·fy (đề xuất) | 280,0 | 255 |
| B từ M_TT giữa nhịp, tiết diện nứt | 193,6 | 425 |

Nhận xét: A thường cho fs lớn hơn ứng suất sử dụng thực nên s_max nhỏ hơn, thiên an toàn.

### Công thức L17 — thay số CK01

Công thức và trích dẫn:

| Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang PDF |
|---|---|---|---|
| fs (A) | `(2/3)·fy` | §24.3.2.1 | 463 |
| fs (B) | `n·Ma·(d − kd)/Icr, tiết diện nứt đàn hồi` | §24.3.2.1 (cho phép tính) | 463 |
| s_max | `min(380·(280/fs) − 2,5·cc; 300·(280/fs))` | Bảng 24.3.2 | 462 |

Thay số:

- CK01: cc = c_dưới + dw = 50 mm
- **A:** fs = (2/3)·420 = 280,00 MPa; s_max = min(380·280/280,00 − 2,5·50; 300·280/280,00) = 255,0 mm
- **B:** fs = 8,042·90 000 000·(540,0 − 137,30)/1 505 735 990 = 193,57 MPa; s_max = 424,7 mm

## L20 — §9.6.1.3 (As ≥ 4/3·As,req thay cho As,min)

Chỉ liệt kê hàng có As < As,min.

| Ca | Hàng | As (mm²) | As,min (mm²) | As,req (mm²) | A (đề xuất) | B |
|---|---|---|---|---|---|---|
| CK01 | am | 402 | 542 | 298 | Đạt | Không đạt |
| CK06 | am | 308 | 369 | 182 | Đạt | Không đạt |
| CK07 | am | 942 | 944 | 571 | Đạt | Không đạt |
| CK09 | am | 226 | 287 | 117 | Đạt | Không đạt |
| CK10 | am | 402 | 542 | 148 | Đạt | Không đạt |

### Công thức L20 — thay số CK01, hàng M âm

Công thức và trích dẫn:

| Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang PDF |
|---|---|---|---|
| As,min | `max(0,25·√f'c·b·d/fy; 1,4·b·d/fy), fy ≤ 550 MPa` | §9.6.1.2(a), (b) | 137–138 |
| Miễn As,min | `As ≥ (4/3)·As,req` | §9.6.1.3 | 138 |
| Rn, ρ | `Rn = |Mu|/(0,9·b·d²); ρ = (0,85·f'c/fy)·[1 − √(1 − 2·Rn/(0,85·f'c))]` | §9.5.1.1, §22.2 (khối Whitney) | 135, 400 |

Thay số:

- CK01 hàng M âm: Mu = -60 000 000 N·mm (-60,00 kN·m); b = 300 mm; d = 542,0 mm; As = 402,1 mm²
- As,min = max(0,25·5,2915·300·542,0/420; 1,4·300·542,0/420) = max(512,1; 542,0) = 542,0 mm²
- Rn = 60 000 000/(0,9·300·542,0²) = 0,7565 MPa; ρ = 0,001831; As,req = 297,7 mm²; (4/3)·As,req = 396,9 mm²
- As = 402,1 < As,min nhưng ≥ (4/3)·As,req → **A:** đạt theo §9.6.1.3; **B:** không đạt

## Lựa chọn không có số để so

| # | Lý do |
|---|---|
| L1, L11, L16, L18, L19 | Cách tổ chức bảng tính, nhập liệu, cách gọi tên thép; không đổi kết quả khi đầu vào giống nhau |
| L5 | Cách hiển thị FS; các ca đều in cả φMn và As,req |
| L6 | Cần vị trí tải tập trung và kiểu gối để lấy V tại d; bảng tính không có dữ liệu này |
| L10, L13 | Phương án đề xuất là phương án an toàn hoặc phổ biến; phương án kia cần dữ liệu bảng tính không có |

## Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 16/12/2026 | Đức | Bản đầu, sinh từ 7 ca kiểm nháp |
| b2 | 17/12/2026 | Đức | Thêm mục "Công thức" cho từng lựa chọn: công thức, điều khoản, trang PDF, thay số một ca |
| b3 | 17/12/2026 | Đức | Chuyển sang ACI 318M-19 (hệ SI): chương trình, công thức, thay số tính trực tiếp bằng N, mm, MPa; ngưỡng L7 đổi 1,5625 % → 1,709 % |
| b4 | 18/12/2026 | Đức | Thêm CK08–CK10 vào bảng các ca |
