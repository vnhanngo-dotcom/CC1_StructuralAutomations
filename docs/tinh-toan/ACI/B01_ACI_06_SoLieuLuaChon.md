# B01 Dầm BTCT ACI — Số liệu cho các lựa chọn phương pháp (phụ lục G0)

> Sinh tự động bởi `python -I tools/aci/bang_lua_chon_b01.py` từ đầu vào các ca kiểm nháp `tests/cases/ACI/B01/CK*.json`.
> Mục đích: giúp Nhân chốt L1–L22 (`B01_ACI_00_TongQuan.md` mục 4) bằng con số. Không phải kết luận thiết kế.
> Cột "Đề xuất" là phương án trong cột "Chọn" của tài liệu. Chênh lệch tính so với phương án đề xuất.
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

## L3, L4 — Hệ số φ vùng chuyển tiếp và εty (CK06, hàng M dương)

L3 A: nội suy theo εt; B: lấy 0,65. L4 A: εty = fy/Es; B: 0,002.

| L3 | L4 | εty | εt | Loại | φ | φMn (kN·m) | §9.3.3.1 |
|---|---|---|---|---|---|---|---|
| A | A | 0,00210 | 0,00353 | chuyen_tiep | 0,7689 | 264,3 | Không đạt |
| A | B | 0,00200 | 0,00353 | chuyen_tiep | 0,7772 | 267,1 | Không đạt |
| B | A | 0,00210 | 0,00353 | chuyen_tiep | 0,6500 | 223,4 | Không đạt |
| B | B | 0,00200 | 0,00353 | chuyen_tiep | 0,6500 | 223,4 | Không đạt |

Nhận xét: hàng này đã không đạt §9.3.3.1 nên L3 chỉ đổi con số báo cáo. L4 chỉ đổi εty khoảng 5 % với thép 420 MPa.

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

## L12, L14 — Xoắn (CK05)

L12 A: thiết kế cho Tu; B: giảm về φTcr. L14 A: Al đã có = tổng thép dọc trừ thép uốn yêu cầu; B: chỉ thép giá.

| L12 | L14 | Tu tính (kN·m) | FS đai | Al cần (mm²) | Al có (mm²) | FS_Al |
|---|---|---|---|---|---|---|
| A | A | 60,00 | 1,589 | 1 113 | 2 598 | 2,335 |
| A | B | 60,00 | 1,589 | 1 113 | 616 | 0,553 |
| B | A | 42,99 | 2,097 | 797 | 2 598 | 3,259 |
| B | B | 42,99 | 2,097 | 797 | 616 | 0,772 |

Nhận xét: L14 quyết định FS_Al. B rất an toàn: chỉ tính thép giá, bỏ phần dư của thép trên, dưới mà §9.5.4.3 cho cộng.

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

## L17 — fs khi kiểm phân bố thép (CK01, thép dưới)

| Phương án | fs (MPa) | s_max (mm) |
|---|---|---|
| A (2/3)·fy (đề xuất) | 280,0 | 250 |
| B từ M_TT giữa nhịp, tiết diện nứt | 193,5 | 418 |

Nhận xét: A thường cho fs lớn hơn ứng suất sử dụng thực nên s_max nhỏ hơn, thiên an toàn.

## L20 — §9.6.1.3 (As ≥ 4/3·As,req thay cho As,min)

Chỉ liệt kê hàng có As < As,min.

| Ca | Hàng | As (mm²) | As,min (mm²) | As,req (mm²) | A (đề xuất) | B |
|---|---|---|---|---|---|---|
| CK01 | am | 402 | 534 | 298 | Đạt | Không đạt |
| CK06 | am | 308 | 364 | 182 | Đạt | Không đạt |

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
