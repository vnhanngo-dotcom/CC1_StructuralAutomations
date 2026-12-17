# B01 Dầm BTCT ACI — Số liệu cho các lựa chọn phương pháp (phụ lục G0)

> Sinh tự động bởi `python -I tools/aci/bang_lua_chon_b01.py` từ đầu vào các ca kiểm nháp `tests/cases/ACI/B01/CK*.json`.
> Mục đích: giúp Nhân chốt L1–L22 (`B01_ACI_00_TongQuan.md` mục 4) bằng con số. Không phải kết luận thiết kế.
> Cột "Đề xuất" là phương án trong cột "Chọn" của tài liệu. Chênh lệch tính so với phương án đề xuất.
> Mỗi lựa chọn có mục "Công thức": công thức Inch-Pound, điều khoản, trang file PDF ACI 318-19 (bản Inch-Pound, trang PDF = trang in + 2) và thay số cho một ca, đủ để kiểm tay. Diễn giải sinh bằng `tools/aci/dien_giai_b01.py` từ cùng kết quả của chương trình.
> Chương trình tính: `tools/aci/b01_ref.py`, tự kiểm bằng `tools/aci/kiem_b01_ref.py` (22 phép so với tính tay và lời giải giải tích).

## Các ca dùng để so

| Ca | Mô tả |
|---|---|
| CK01 | Dầm 300x600 cốt đơn, uốn và cắt thường, có võng; P nén 100 kN bị bỏ khi tính Vc (L9) |
| CK02 | Dầm 300x600 cốt kép 7Ø25 / 3Ø22, M dương: thép nén chưa chảy (fs' < fy) |
| CK03 | Dầm 300x500, hàng M âm bằng 0: FS_M không tính, không yêu cầu As,min |
| CK04 | Dầm 300x600, V = 500 kN, đai 4 nhánh Ø10 a100: Vs,req > 4√f'c·bw·d, bước đai tối đa giảm một nửa |
| CK05 | Dầm 400x700, T = 60 kN·m > φTth, đai kín Ø12 a100, thép giá 2Ø14 mỗi bên; P kéo 80 kN giảm Vc, Tth |
| CK06 | Dầm 250x500 5Ø25 hai lớp, f'c 25: εt trong vùng chuyển tiếp, φ nội suy, không đạt §9.3.3.1 |
| CK07 | Dầm 300x1000, đai Ø6 a250 fyt 240 MPa: Av < Av,min, Vc theo Bảng 22.5.5.1(c) có λs < 1; h > 36 in cần thép giá |

## L2 — Thép nén khi tính Mn (hàng M dương)

A: tương thích biến dạng; B: giả thiết thép nén chảy; C: bỏ thép nén.

| Ca | Phương án | c (mm) | fs' (MPa) | φMn (kN·m) | Lệch | Loại |
|---|---|---|---|---|---|---|
| CK01 | A (đề xuất) | 63,6 | 52,4 | 182,5 | 0,0 % | keo |
| CK01 | B | 65,5 | 0,0 | 182,5 | 0,0 % | keo |
| CK01 | C | 65,5 | 0,0 | 182,5 | 0,0 % | keo |
| CK02 | A (đề xuất) | 170,5 | 385,2 | 577,9 | 0,0 % | keo |
| CK02 | B | 163,9 | 420,0 | 580,8 | 0,5 % | keo |
| CK02 | C | 238,7 | 0,0 | 469,5 | -18,8 % | chuyen_tiep |
| CK06 | A (đề xuất) | 201,1 | 420,0 | 264,3 | 0,0 % | chuyen_tiep |
| CK06 | B | 201,1 | 420,0 | 264,3 | 0,0 % | chuyen_tiep |
| CK06 | C | 228,3 | 0,0 | 231,1 | -12,5 % | chuyen_tiep |

Nhận xét: CK02 (thép nén chưa chảy) là ca phân biệt A với B. Phương án C chỉ khác A khi thép nén thực sự làm việc.

### Công thức L2 — thay số CK02, hàng M dương

Công thức và trích dẫn:

| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |
|---|---|---|---|
| β1 | `0,85 khi 2500 ≤ f'c ≤ 4000; 0,85 − 0,05·(f'c − 4000)/1000 khi 4000 < f'c < 8000; 0,65 khi f'c ≥ 8000` | Bảng 22.2.2.4.3 | 401 |
| εcu, khối ứng suất | `εcu = 0,003; ứng suất 0,85·f'c trên chiều cao a = β1·c` | §22.2.2.1, §22.2.2.4.1 | 400 |
| εty | `fy/Es (L4-A); Es = 29 000 000 psi` | §21.2.2.1, §20.2.2.2 | 394, 376 |
| c_Y (thép nén chảy) | `[As·fy − As'·(fy − 0,85·f'c)] / (0,85·f'c·β1·b)` | Cân bằng lực, §22.2 | 400–401 |
| c_E (thép nén chưa chảy) | `A·c² + B·c + C = 0; A = 0,85·f'c·β1·b; B = As'·(87 000 − 0,85·f'c) − As·fy; C = −87 000·As'·d'` | §22.2, §20.2.2.1 (fs' = Es·εs') | 400, 375 |
| fs' | `min(fy; 87 000·(c − d')/c)` | §20.2.2.1 | 375 |
| Mn | `0,85·f'c·b·a·(d − a/2) + As'·(fs' − 0,85·f'c)·(d − d')` | §22.3.1.1, §22.2 | 401 |
| εt, φ | `εt = 0,003·(dt − c)/c; φ theo Bảng 21.2.2` | §21.2.2, Bảng 21.2.2 | 395 |

Thay số:

- Đầu vào: b = 11,811 in (300,0 mm); h = 23,622 in (600,0 mm); f'c = 4 061 psi (28,00 MPa); fy = 60 916 psi (420,00 MPa); As (dưới, kéo) = 5,326 in² (3 436 mm²); d = 20,233 in (513,9 mm); dt = 21,161 in (537,5 mm); As' (trên, nén) = 1,768 in² (1 140 mm²); d' = 2,402 in (61,0 mm); Es = 29 000 000 psi
- β1 = 0,847; εty = 60 916/29 000 000 = 0,00210
- **A, bước 11:** c_Y = [5,326·60 916 − 1,768·(60 916 − 0,85·4 061)] / (0,85·4 061·0,847·11,811) = 6,454 in (163,9 mm)
- **A, bước 12:** εs' = 0,003·(6,454 − 2,402)/6,454 = 0,00188 < εty = 0,00210 → thép nén chưa chảy, giải bước 13
- **A, bước 13:** A = 34 530,4; B = -176 756,0; C = -369 321,4 → c = [−B + √(B² − 4·A·C)]/(2·A) = 6,712 in (170,5 mm). Chương trình (chia đôi): 6,712 in (170,5 mm)
- **A, bước 16:** fs' = 87 000·(6,712 − 2,402)/6,712 = 55 872 psi (385,23 MPa)
- **A, bước 15, 17:** a = 0,847·6,712 = 5,685 in (144,4 mm); Mn = 0,85·4 061·11,811·5,685·(20,233 − 5,685/2) + 1,768·(55 872 − 0,85·4 061)·(20,233 − 2,402) = 4 030 832 + 1 652 290 = 5 683 122 lb·in (642,11 kN·m)
- **A, bước 18–21:** εt = 0,003·(21,161 − 6,712)/6,712 = 0,00646; φ = 0,9000; φMn = 5 114 810 lb·in (577,90 kN·m)
- **B:** c = c_Y = 6,454 in (163,9 mm), fs' = fy → Mn = 5 711 419 lb·in (645,30 kN·m), φMn = 5 140 277 lb·in (580,77 kN·m)
- **C:** As' = 0 → c = As·fy/(0,85·f'c·β1·b) = 9,396 in (238,7 mm); εt = 0,00376 → chuyen_tiep, φ = 0,7880; φMn = 4 155 674 lb·in (469,53 kN·m)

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

| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |
|---|---|---|---|
| εt | `0,003·(dt − c)/c` | §21.2.2, Hình R21.2.2a | 395 |
| φ (cột Other) | `εt ≤ εty: 0,65; εty < εt < εty + 0,003: 0,65 + 0,25·(εt − εty)/0,003; εt ≥ εty + 0,003: 0,90` | Bảng 21.2.2 | 395 |
| εty | `A: fy/Es; B: 0,002 (cho phép với Grade 60)` | §21.2.2.1 | 394 |
| Kéo khống chế | `εt ≥ εty + 0,003` | §9.3.3.1 | 132 |

Thay số:

- Đầu vào: b = 9,843 in (250,0 mm); h = 19,685 in (500,0 mm); f'c = 3 626 psi (25,00 MPa); fy = 60 916 psi (420,00 MPa); As (dưới, 2 lớp) = 3,804 in² (2 454 mm²); d = 16,358 in (415,5 mm); dt = 17,224 in (437,5 mm); As' (trên) = 0,477 in² (308 mm²); d' = 2,244 in (57,0 mm); Es = 29 000 000 psi
- c = 7,917 in (201,1 mm); εt = 0,003·(17,224 − 7,917)/7,917 = 0,00353
- **L4-A:** εty = 0,00210; εty + 0,003 = 0,00510 > εt → chuyển tiếp, không đạt §9.3.3.1
- **L3-A:** φ = 0,65 + 0,25·(0,00353 − 0,00210)/0,003 = 0,7689; φMn = 0,7689·3 042 053 = 2 338 888 lb·in (264,26 kN·m)
- **L3-B:** φ = 0,65 → φMn = 1 977 335 lb·in (223,41 kN·m)
- **L4-B:** εty = 0,002 → φ = 0,65 + 0,25·(0,00353 − 0,002)/0,003 = 0,7772

## L7 — Vc khi Av ≥ Av,min

A: Bảng 22.5.5.1(a); B: (b); C: lớn hơn của (a), (b) (đề xuất). Khi Av < Av,min (CK07) cả ba dùng (c).

| Ca | ρw | Av ≥ Av,min | Vc A (kN) | Vc B (kN) | Vc C (kN) | FS_V C | FS_V A |
|---|---|---|---|---|---|---|---|
| CK01 | 0,25 % | Đạt | 142,4 | 77,1 | 142,4 | 1,881 | 1,881 |
| CK02 | 0,74 % | Đạt | 135,5 | 105,6 | 135,5 | 1,074 | 1,074 |
| CK03 | 0,38 % | Đạt | 116,3 | 72,9 | 116,3 | 3,244 | 3,244 |
| CK04 | 0,91 % | Đạt | 141,7 | 118,5 | 141,7 | 1,260 | 1,260 |
| CK05 | 0,60 % | Đạt | 211,8 | 150,3 | 211,8 | 3,029 | 3,029 |
| CK06 | 0,30 % | Đạt | 86,3 | 49,6 | 86,3 | 1,664 | 1,664 |
| CK07 | 0,33 % | Không đạt | 96,7 | 96,7 | 96,7 | 0,924 | 0,924 |

Nhận xét: (b) chỉ lớn hơn (a) khi `8·ρw^(1/3) > 2`, tức **ρw > 1/64 = 1,5625 %**. Dầm thường có ρw dưới mức này nên C cho kết quả bằng A; C chỉ khác A ở dầm rất nhiều thép. Nếu Nhân chọn A thì bảng tính bớt một cột và không đổi kết quả ở các ca trên.

### Công thức L7 — thay số CK04 (và CK07 cho Bảng 22.5.5.1(c))

Công thức và trích dẫn:

| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |
|---|---|---|---|
| Av,min/s | `max(0,75·√f'c·bw/fyt; 50·bw/fyt)` | Bảng 9.6.3.4(a), (b) | 140 |
| √f'c | `Không giới hạn khi Av ≥ Av,min; ngược lại ≤ 100 psi` | §22.5.3.1, §22.5.3.2 | 405 |
| Vc (a) | `[2·λ·√f'c + Nu/(6·Ag)]·bw·d, dùng khi Av ≥ Av,min` | Bảng 22.5.5.1(a) | 406 |
| Vc (b) | `[8·λ·ρw^(1/3)·√f'c + Nu/(6·Ag)]·bw·d, dùng khi Av ≥ Av,min` | Bảng 22.5.5.1(b) | 406 |
| Vc (c) | `[8·λs·λ·ρw^(1/3)·√f'c + Nu/(6·Ag)]·bw·d, dùng khi Av < Av,min` | Bảng 22.5.5.1(c) | 406 |
| λs | `√(2/(1 + d/10)) ≤ 1, d tính bằng in` | (22.5.5.1.3) | 407 |
| Giới hạn Vc | `0 ≤ Vc ≤ 5·λ·√f'c·bw·d` | §22.5.5.1.1 | 407 |

Thay số:

- CK04: bw = 11,811 in (300,0 mm); d = 21,161 in (537,5 mm); f'c = 4 061 psi (28,00 MPa), √f'c = 63,726; fyt = 60 000 psi (413,69 MPa); ρw = 0,913 %
- Av,min/s = max(0,75·63,726·11,811/60 000; 50·11,811/60 000) = 0,00984 in²/in (0,2500 mm²/mm); Av/s = 0,12368 in²/in (3,1416 mm²/mm) → Av ≥ Av,min
- (a): 2·63,726·11,811·21,161 = 31 855 lb (141,7 kN)
- (b): 8·0,00913^(1/3)·63,726·11,811·21,161 = 8·0,2090·… = 26 634 lb (118,5 kN)
- Giới hạn 5·√f'c·bw·d = 79 638 lb (354,2 kN); C = max(a, b) = 31 855 lb (141,7 kN)
- Ngưỡng (b) > (a): 8·ρw^(1/3) > 2 ⇔ ρw^(1/3) > 0,25 ⇔ ρw > 0,25³ = 1/64 = 1,5625 % (không phụ thuộc f'c, bw, d vì hai công thức cùng nhân √f'c·bw·d)
- CK07 (Av < Av,min): Av/s = 0,00891 in²/in (0,2262 mm²/mm) < 0,01697 in²/in (0,4309 mm²/mm); √f'c = min(63,726; 100) = 63,726; λs = √(2/(1 + 37,067/10)) = 0,6519; Vc(c) = 8·0,6519·0,1494·63,726·11,811·37,067 = 21 741 lb (96,7 kN)

## L8 — d và ρw khi tính cắt

B (đề xuất): d = min(d_trên, d_dưới), ρw theo thép ít hơn. A_am: theo thép trên kéo. A_duong: theo thép dưới kéo.

| Ca | d B (mm) | Vc B (kN) | d A_am | Vc A_am | d A_duong | Vc A_duong |
|---|---|---|---|---|---|---|
| CK01 | 540,0 | 142,4 | 542,0 | 142,9 | 540,0 | 142,4 |
| CK02 | 513,9 | 135,5 | 539,0 | 142,1 | 513,9 | 152,5 |
| CK03 | 441,0 | 116,3 | 441,0 | 116,3 | 441,0 | 116,3 |
| CK04 | 537,5 | 141,7 | 537,5 | 141,7 | 537,5 | 141,7 |
| CK05 | 637,0 | 211,8 | 637,0 | 211,8 | 637,0 | 211,8 |
| CK06 | 415,5 | 86,3 | 443,0 | 92,0 | 415,5 | 99,0 |
| CK07 | 941,5 | 96,7 | 944,0 | 96,8 | 941,5 | 123,5 |

Nhận xét: B luôn cho Vc nhỏ nhất. L8 và L7 liên quan nhau: theo A, ρw lấy theo thép kéo nhiều hơn nên có thể vượt 1,5625 % (CK02, CK06, CK07 hàng dương), khi đó Bảng 22.5.5.1(b), (c) cho Vc lớn hơn rõ rệt. Theo B, ρw lấy thép ít hơn nên L7 gần như không đổi kết quả.

### Công thức L8 — thay số CK02

Công thức và trích dẫn:

| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |
|---|---|---|---|
| d | `Từ mép nén tới trọng tâm thép kéo` | §2.2 (ký hiệu d) | — |
| ρw | `As/(bw·d)` | Bảng 22.5.5.1 (ký hiệu) | 406 |
| L8-B | `d = min(d_trên, d_dưới); ρw = min(As_trên, As_dưới)/(bw·d)` | Lựa chọn của bảng tính | — |

Thay số:

- CK02: thép trên kéo (hàng M âm) As = 1,768 in² (1 140 mm²), d_trên = 21,220 in (539,0 mm); thép dưới kéo (hàng M dương) As = 5,326 in² (3 436 mm²), d_dưới = 20,233 in (513,9 mm)
- **B:** d = min = 20,233 in (513,9 mm); ρw = 1,768/(11,811·20,233) = 0,740 %
- **A_am:** ρw = 1,768/(11,811·21,220) = 0,705 %
- **A_duong:** ρw = 5,326/(11,811·20,233) = 2,229 % > 1,5625 % → (b) lớn hơn (a) khi L7 = C

## L9 — Lực dọc trong Vc, Tth

A: bỏ qua; B: lấy P của hàng; C: chỉ lấy khi kéo (đề xuất). P theo dấu ETABS, âm là nén.

| Ca | P (kN) | Phương án | Vc (kN) | FS_V | φTth (kN·m) |
|---|---|---|---|---|---|
| CK01 | -100 | A | 142,4 | 1,881 | 5,93 |
| CK01 | -100 | B | 157,4 | 1,956 | 6,80 |
| CK01 | -100 | C (đề xuất) | 142,4 | 1,881 | 5,93 |
| CK05 | 80 | A | 223,9 | 3,075 | 11,74 |
| CK05 | 80 | B | 211,8 | 3,029 | 10,75 |
| CK05 | 80 | C (đề xuất) | 211,8 | 3,029 | 10,75 |

Nhận xét: CK01 nén 100 kN: B cho Vc lớn hơn, C bỏ phần có lợi. CK05 kéo 80 kN: A bỏ phần bất lợi, C giữ lại.

### Công thức L9 — thay số CK01 (nén) và CK05 (kéo)

Công thức và trích dẫn:

| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |
|---|---|---|---|
| Nu | `−P (ETABS âm là nén; ACI Nu dương là nén)` | Bảng 22.5.5.1, chú thích [1] | 406 |
| Số hạng lực dọc | `Nu/(6·Ag) ≤ 0,05·f'c` | Bảng 22.5.5.1, §22.5.5.1.2 | 406–407 |
| k_N trong Tth, Tcr | `√(1 + Nu/(4·Ag·λ·√f'c))` | Bảng 22.7.4.1(a)(c), Bảng 22.7.5.1(c) | 426 |
| Tth | `λ·√f'c·(Acp²/pcp)·k_N` | Bảng 22.7.4.1(a) | 426 |

Thay số:

- CK01 phương án B: Nu = +22 481 lb (100,0 kN) (nén); Nu/(6·Ag) = 22 481/(6·279,00) = 13,43 psi (0,09 MPa) ≤ 0,05·f'c = 203,1 psi (1,40 MPa); Vc(a) = (2·63,726 + 13,43)·11,811·21,260 = 35 376 lb (157,4 kN)
- CK05 phương án C: Nu = -17 985 lb (-80,0 kN) (kéo); Nu/(6·Ag) = -6,91 psi (-0,05 MPa); Vc(a) = (2·63,726 + (-6,91))·15,748·25,079 = 47 609 lb (211,8 kN)
- CK05: k_N = √(1 + (-17 985)/(4·434,0·63,726)) = 0,9151; Tth = 126 820 lb·in (14,33 kN·m); φTth = 0,75·Tth = 95 115 lb·in (10,75 kN·m)

## L12, L14 — Xoắn (CK05)

L12 A: thiết kế cho Tu; B: giảm về φTcr. L14 A: Al đã có = tổng thép dọc trừ thép uốn yêu cầu; B: chỉ thép giá.

| L12 | L14 | Tu tính (kN·m) | FS đai | Al cần (mm²) | Al có (mm²) | FS_Al |
|---|---|---|---|---|---|---|
| A | A | 60,00 | 1,589 | 1 113 | 2 598 | 2,335 |
| A | B | 60,00 | 1,589 | 1 113 | 616 | 0,553 |
| B | A | 42,99 | 2,097 | 797 | 2 598 | 3,259 |
| B | B | 42,99 | 2,097 | 797 | 616 | 0,772 |

Nhận xét: L14 quyết định FS_Al. B rất an toàn: chỉ tính thép giá, bỏ phần dư của thép trên, dưới mà §9.5.4.3 cho cộng.

### Công thức L12, L14 — thay số CK05

Công thức và trích dẫn:

| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |
|---|---|---|---|
| Acp, pcp | `b·h; 2·(b + h)` | §22.7.4.1 (ký hiệu) | 425 |
| Tth | `λ·√f'c·(Acp²/pcp)·k_N, √f'c ≤ 100` | Bảng 22.7.4.1(a), §22.7.2.1 | 426, 423 |
| Bỏ qua xoắn | `Tu < φ·Tth, φ = 0,75` | §22.7.1.1, Bảng 21.2.1(c) | 423, 393 |
| Tcr (L12-B) | `4·λ·√f'c·(Acp²/pcp)·k_N; Tu tính = min(Tu; φ·Tcr)` | Bảng 22.7.5.1(a), §22.7.3.2 | 426, 424 |
| Aoh, ph, Ao | `x1·y1; 2·(x1 + y1); Ao = 0,85·Aoh` | §22.7.6.1, §22.7.6.1.1 | 427–428 |
| At/s | `Tu/(φ·2·Ao·fyt·cot θ), θ = 45°` | (22.7.6.1a), §22.7.6.1.2(a) | 427, 429 |
| Al,req | `Tu·ph/(φ·2·Ao·fy·tan θ)` | (22.7.6.1b) | 427 |
| Al,min | `nhỏ hơn của (a) 5·√f'c·Acp/fy − (At/s)·ph·fyt/fy và (b) 5·√f'c·Acp/fy − (25·bw/fyt)·ph·fyt/fy` | §9.6.4.3(a), (b) | 140 |
| Al,prov (L14-A) | `As_trên + As_dưới + As_giá − As,req_trên − As,req_dưới` | §9.5.4.3 (cộng thép xoắn vào thép uốn) | 136 |
| fy, fyt khi tính xoắn | `≤ 60 000 psi` | §22.7.2.2, Bảng 20.2.2.4(a) | 423, 378 |

Thay số:

- CK05: b = 15,748 in (400,0 mm), h = 27,559 in (700,0 mm); Tu = 531 045 lb·in (60,00 kN·m); f'c = 4 061 psi (28,00 MPa), √f'c = 63,726; fy = fyt = 60 000 psi (413,69 MPa)
- Acp = 434,00 in²; pcp = 86,614 in; k_N = 0,9151 (P kéo, L9)
- Tth = 63,726·434,00²/86,614·0,9151 = 126 820 lb·in (14,33 kN·m); φTth = 95 115 lb·in (10,75 kN·m) < Tu → phải tính xoắn
- x1 = 12,126 in (308,0 mm); y1 = 23,937 in (608,0 mm); Aoh = 290,26 in²; ph = 72,126 in; Ao = 0,85·Aoh = 246,72 in²
- **L12-A:** At/s = 531 045/(0,75·2·246,72·60 000) = 0,02392 in²/in (0,6075 mm²/mm)
- **L12-A:** Al,req = 531 045·72,126/(0,75·2·246,72·60 000) = 1,725 in² (1 113 mm²)
- Al,min: (a) = 0,580 in² (374 mm²); (b) = 1,832 in² (1 182 mm²); nhỏ hơn = 0,580 in² (374 mm²); Al cần = max(Al,req; Al,min) = 1,725 in² (1 113 mm²)
- **L14-A:** Al,prov = 2,357 + 2,357 + 0,954 − 0,987 − 0,653 = 4,027 in² (2 598 mm²); FS_Al = 2,335
- **L14-B:** Al,prov = As_giá = 0,954 in² (616 mm²); FS_Al = 0,553
- **L12-B:** Tcr = 4·Tth = 507 279 lb·in (57,31 kN·m); Tu tính = min(531 045; 0,75·507 279) = 380 459 lb·in (42,99 kN·m)

## L15, L21, L22 — Độ võng (CK01, L = 6 m)

L15 A: Ie giữa nhịp; B: trung bình (Ie_giữa + (Ie_A + Ie_B)/2)/2. L21 A: Ie tải toàn phần cho cả tải dài hạn; B: Ie riêng. L22 A: Δ_TT − Δ_DH; B: Δ_(D+L) − Δ_D (cần thêm sheet D).

| L15 | L21 | L22 | Ie (10⁹ mm⁴) | Δ_TT (mm) | Δ_DH (mm) | Δ_L (mm) | Δ_sau (mm) |
|---|---|---|---|---|---|---|---|
| A | A | A | 1,739 | 6,37 | 4,22 | 2,15 | 9,66 |
| A | A | B | 1,739 | 6,37 | 4,22 | 2,84 | 10,35 |
| A | B | A | 1,739 | 6,37 | 3,36 | 3,01 | 8,99 |
| A | B | B | 1,739 | 6,37 | 3,36 | 2,84 | 8,82 |
| B | A | A | 1,335 | 8,30 | 5,49 | 2,80 | 12,58 |
| B | A | B | 1,335 | 8,30 | 5,49 | 3,70 | 13,48 |
| B | B | A | 1,335 | 8,30 | 3,36 | 4,93 | 10,92 |
| B | B | B | 1,335 | 8,30 | 3,36 | 3,70 | 9,68 |

Giới hạn CK01: L/360 = 16,7 mm, L/480 = 12,5 mm. Nhận xét:

- **L15:** Ie giữa nhịp (A, đề xuất) cho độ võng **nhỏ hơn** cách lấy trung bình (B) khoảng 30 % ở ca này, vì mặt cắt gối nứt nhiều. Tiêu chuẩn cho phép A với dầm lăng trụ (§24.2.3.7), nhưng A không thiên an toàn. B ở đây dùng cùng bố trí thép cho hai gối.
- **L21:** Ie riêng cho tải dài hạn (B) làm Δ_DH, Δ_sau nhỏ hơn (kém an toàn như tài liệu ghi), nhưng làm Δ_L theo L22 A lớn hơn. A nhất quán hơn.
- **L22:** A cho Δ_L nhỏ hơn B vì phần L dài hạn nằm trong DH; mức chênh phụ thuộc tỉ lệ L dài hạn trong tổ hợp DH (CK01 giả định D chiếm khoảng 83 % DH).

### Công thức L15, L21, L22 — thay số CK01

Công thức và trích dẫn:

| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |
|---|---|---|---|
| Ec | `57 000·√f'c` | (19.2.2.1.b), §24.2.3.4 | 358, 459 |
| fr | `7,5·λ·√f'c` | (19.2.3.1) | 358 |
| Mcr | `fr·Ig/yt, Ig = b·h³/12, yt = h/2` | (24.2.3.5) | 459 |
| kd, Icr | `(b/2)·kd² + [(n − 1)·As' + n·As]·kd − [(n − 1)·As'·d' + n·As·d] = 0; Icr = b·kd³/3 + n·As·(d − kd)² + (n − 1)·As'·(kd − d')²` | Cơ học đàn hồi, §24.2.3.1 | 458 |
| Ie | `Ma ≤ (2/3)·Mcr: Ig; ngược lại Icr/[1 − ((2/3)·Mcr/Ma)²·(1 − Icr/Ig)]` | Bảng 24.2.3.5 | 459 |
| Ie dùng cho nhịp | `A: Ie giữa nhịp; B: trung bình mặt cắt mô men dương và âm` | §24.2.3.7, §24.2.3.6 | 459 |
| Δ | `5·L²/(48·Ec·Ie)·[MC + 0,1·(MA + MB)]` | Đàn hồi, §24.2.3.1 (B01_ACI_04 mục 3.3) | 458 |
| λΔ | `ξ/(1 + 50·ρ'), ξ = 2,0 (≥ 5 năm)` | (24.2.4.1.1), Bảng 24.2.4.1.3 | 460 |
| Giới hạn | `Δ_L ≤ L/360; Δ_sau ≤ L/480` | Bảng 24.2.2 | 458 |

Thay số:

- CK01: b = 11,811 in (300,0 mm), h = 23,622 in (600,0 mm), L = 236,2 in (6 000,0 mm); As (dưới) = 1,461 in² (942 mm²), d = 21,260 in (540,0 mm); As' (trên) = 0,623 in² (402 mm²), d' = 2,283 in (58,0 mm)
- Ec = 57 000·√4 061 = 3 632 406 psi (25 044,56 MPa); n = 29 000 000/Ec = 7,984; fr = 7,5·√f'c = 477,9 psi (3,30 MPa)
- Ig = 12 974 in⁴ (5,4000·10⁹ mm⁴); Mcr = 477,9·12 974/11,811 = 524 991 lb·in (59,32 kN·m); (2/3)·Mcr = 349 994 lb·in (39,54 kN·m)
- kd = 5,390 in (136,9 mm); Icr = 3 596 in⁴ (1,4967·10⁹ mm⁴)
- M_TT (Start, Mid, End) = -708 060 lb·in (-80,00 kN·m); 796 567 lb·in (90,00 kN·m); -708 060 lb·in (-80,00 kN·m)
- **L15-A:** Ma = MC = 796 567 > (2/3)·Mcr → Ie = 3 596/[1 − (349 994/796 567)²·(1 − 3 596/12 974)] = 4 179 in⁴ (1,7394·10⁹ mm⁴)
- Δ_TT = 5·236,2²/(48·3 632 406·4 179)·[796 567 + 0,1·(-708 060 + -708 060)] = 0,0000003829·654 955 = 0,2508 in (6,4 mm)
- Δ_DH: cùng Ie (L21-A), M_DH = -486 791; 531 045; -486 791 lb·in → 0,1661 in (4,2 mm); **L22-A:** Δ_L = Δ_TT − Δ_DH = 0,0847 in (2,2 mm)
- ρ' = 0,623/(11,811·21,260) = 0,00248; λΔ = 2,0/(1 + 50·0,00248) = 1,7792; Δ_sau = 1,7792·0,1661 + 0,0847 = 0,3802 in (9,7 mm)
- Giới hạn: L/360 = 0,656 in (16,7 mm); L/480 = 0,492 in (12,5 mm)
- **L15-B:** Ie_A = Ie_B = 2 237 in⁴ (0,9313·10⁹ mm⁴) (mặt cắt gối, thép trên kéo, Ma = |MA|); Ie = (4 179 + 2 237)/2 = 3 208 in⁴ (1,3353·10⁹ mm⁴)
- **L21-B:** Ie_DH tính với Ma = MC_DH = 531 045 → 5 242 in⁴ (2,1817·10⁹ mm⁴)
- **L22-B:** Δ_L = Δ_TT − Δ_D, M_D = -398 284; 442 537; -398 284 lb·in → Δ_L = 0,1118 in (2,8 mm)

## L17 — fs khi kiểm phân bố thép (CK01, thép dưới)

| Phương án | fs (MPa) | s_max (mm) |
|---|---|---|
| A (2/3)·fy (đề xuất) | 280,0 | 250 |
| B từ M_TT giữa nhịp, tiết diện nứt | 193,5 | 418 |

Nhận xét: A thường cho fs lớn hơn ứng suất sử dụng thực nên s_max nhỏ hơn, thiên an toàn.

### Công thức L17 — thay số CK01

Công thức và trích dẫn:

| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |
|---|---|---|---|
| fs (A) | `(2/3)·fy` | §24.3.2.1 | 463 |
| fs (B) | `n·Ma·(d − kd)/Icr, tiết diện nứt đàn hồi` | §24.3.2.1 (cho phép tính) | 463 |
| s_max | `min(15·(40 000/fs) − 2,5·cc; 12·(40 000/fs))` | Bảng 24.3.2 | 462 |

Thay số:

- CK01: cc = c_dưới + dw = 1,969 in (50,0 mm)
- **A:** fs = (2/3)·60 916 = 40 611 psi (280,00 MPa); s_max = min(15·40 000/40 611 − 2,5·1,969; 12·40 000/40 611) = 9,853 in (250,3 mm)
- **B:** fs = 7,984·796 567·(21,260 − 5,390)/3 596 = 28 067 psi (193,52 MPa); s_max = 16,456 in (418,0 mm)

## L20 — §9.6.1.3 (As ≥ 4/3·As,req thay cho As,min)

Chỉ liệt kê hàng có As < As,min.

| Ca | Hàng | As (mm²) | As,min (mm²) | As,req (mm²) | A (đề xuất) | B |
|---|---|---|---|---|---|---|
| CK01 | am | 402 | 534 | 298 | Đạt | Không đạt |
| CK06 | am | 308 | 364 | 182 | Đạt | Không đạt |

### Công thức L20 — thay số CK01, hàng M âm

Công thức và trích dẫn:

| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |
|---|---|---|---|
| As,min | `max(3·√f'c·b·d/fy; 200·b·d/fy), fy ≤ 80 000 psi` | §9.6.1.2(a), (b) | 137–138 |
| Miễn As,min | `As ≥ (4/3)·As,req` | §9.6.1.3 | 138 |
| Rn, ρ | `Rn = |Mu|/(0,9·b·d²); ρ = (0,85·f'c/fy)·[1 − √(1 − 2·Rn/(0,85·f'c))]` | §9.5.1.1, §22.2 (khối Whitney) | 135, 400 |

Thay số:

- CK01 hàng M âm: Mu = -531 045 lb·in (-60,00 kN·m); b = 11,811 in (300,0 mm); d = 21,339 in (542,0 mm); As = 0,623 in² (402 mm²)
- As,min = max(3·63,726·11,811·21,339/60 916; 200·11,811·21,339/60 916) = max(0,7910; 0,8275) = 0,827 in² (534 mm²)
- Rn = 531 045/(0,9·11,811·21,339²) = 109,72 psi (0,76 MPa); ρ = 0,001831; As,req = 0,461 in² (298 mm²); (4/3)·As,req = 0,615 in² (397 mm²)
- As = 0,623 < As,min nhưng ≥ (4/3)·As,req → **A:** đạt theo §9.6.1.3; **B:** không đạt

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
