# C01 Cột, vách BTCT — Phần 1: nén uốn hai phương (ACI 318-19)

> Trạng thái: **Nháp, chờ duyệt G0**. Người lập: Đức, ngày 17/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/C01_ACI_RCColumnWall.xlsx` (số 2201), bản b1.
> Phạm vi, đơn vị, trục, lựa chọn L1–L25: `C01_ACI_00_TongQuan.md`. Cột "Trang" là số trang file PDF `ACI-318M-19-Metric.pdf`.

## 1. Phạm vi

- Một đoạn cột (một Story), một tiết diện chữ nhật t3 × t2 hoặc tròn D, thép dọc một đường kính đối xứng hai trục (phần 0 mục 1).
- Kiểm mọi tổ hợp; mỗi tổ hợp một hàng với `Pu`, `Mc3`, `Mc2` (mô men đã phóng đại theo phần 2).
- Phương pháp: **L2 = A**, tương thích biến dạng với trục trung hòa xiên; FS theo tia (**L3 = A**).

## 2. Ký hiệu và đơn vị

| Ký hiệu | Ý nghĩa | Đơn vị nhập | Trong công thức | Vùng tên dự kiến |
|---|---|---|---|---|
| `fc` (f'c), `fy`, `fyt` | Cường độ bê tông, thép dọc, thép đai | MPa | MPa | `VL_fc`, `VL_fy`, `VL_fyt` |
| `Es` | Mô đun thép, 200 000 MPa (§20.2.2.2) | — | MPa | `VL_Es` |
| `t3`, `t2` / `D` | Cạnh theo trục 2, theo trục 3 / đường kính | mm | mm | |
| `c_bv` | Lớp bê tông bảo vệ tới mặt ngoài cốt đai | mm | mm | |
| `dw`, `db` | Đường kính đai, thép dọc | mm | mm | |
| `n3`, `n2` | Số thanh theo cạnh t3, cạnh t2 (kể cả thanh góc); tròn: `n` thanh | — | — | |
| `P`, `M3`, `M2` | Nội lực ETABS hai đầu đoạn cột | kN, kN·m | N, N·mm | |
| `Pu` | `−P` (nén dương) | kN | N | |
| `Mc3`, `Mc2` | Mô men thiết kế đã xét độ mảnh, trị tuyệt đối (phần 2) | kN·m | N·mm | |
| `θ` | Góc pháp tuyến trục trung hòa (hướng về thớ nén) so với trục 2 | độ | rad | |
| `c` | Chiều cao vùng nén, đo vuông góc trục trung hòa (§22.2.2.4.2) | mm | mm | |

**Hệ tọa độ tính:** gốc tại trọng tâm tiết diện; `x` theo trục 2 (dọc cạnh t3), `y` theo trục 3 (dọc cạnh t2). Mô men nội lực của tiết diện: `Mn3 = Σ F·x`, `Mn2 = Σ F·y` (ứng suất biến đổi theo x sinh M3, theo y sinh M2). Do thép đối xứng hai trục, chỉ cần xét góc phần tư thứ nhất: `Mu3 = |Mc3|`, `Mu2 = |Mc2|`, `θ ∈ [0°; 90°]`.

## 3. Các bước tính

### 3.1. Vật liệu, tiết diện

| Bước | Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang |
|---|---|---|---|---|
| 1 | `fy_tinh` | `min(fy; 690)` khi tính ứng suất thép; vượt thì gắn nhãn (như B01/L19) | Bảng 20.2.2.4(a) | 378 |
| 2 | `beta1` | `f'c ≤ 28`: 0,85; `28 < f'c < 55`: `0,85 − 0,05·(f'c − 28)/7`; `f'c ≥ 55`: 0,65 | Bảng 22.2.2.4.3 | 401 |
| 3 | `eps_ty` | `fy_tinh/Es` (L7) | §21.2.2.1 | 394 |
| 4 | `Ag`, `Ab`, `Ast` | Chữ nhật `t3·t2`; tròn `π·D²/4`. `Ab = π·db²/4`, `Ast = n_thanh·Ab` | | |
| 5 | Tọa độ thanh | Chữ nhật: tâm thanh cách mặt `lui = c_bv + dw + db/2`; `n3` thanh chia đều trên mỗi cạnh song song trục 2 (`y = ±(t2/2 − lui)`), `n2 − 2` thanh còn lại chia đều trên mỗi cạnh song song trục 3 (`x = ±(t3/2 − lui)`). Tròn: n thanh chia đều trên vòng bán kính `D/2 − lui`, thanh đầu ở góc 0° | | |
| 6 | Đa giác tiết diện | Chữ nhật: 4 đỉnh `(±t3/2; ±t2/2)`. Tròn: đa giác đều 72 cạnh có **cùng diện tích** với hình tròn | | |

### 3.2. Một điểm trên mặt khả năng: cho θ và c

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 7 | `n` | Pháp tuyến trục trung hòa `(cos θ; sin θ)`; khoảng cách theo pháp tuyến `s = x·cos θ + y·sin θ` | §22.2.2.4.2 | 400 |
| 8 | `s_max` | `max(s)` trên các đỉnh đa giác (thớ nén ngoài cùng); trục trung hòa ở `s = s_max − c` | §22.2.1.2 | 399 |
| 9 | `a` | `beta1·c` (không vượt tiết diện: vùng nén là phần đa giác thỏa `s ≥ s_max − a`) | (22.2.2.4.1) | 400 |
| 10 | `Ac`, `(xc; yc)` | Diện tích, trọng tâm phần đa giác bị cắt bởi nửa mặt phẳng `s ≥ s_max − a` (cắt đa giác lồi rồi tính theo công thức shoelace) | §22.2.2.4.1 | 400 |
| 11 | `Cc` | `0,85·f'c·Ac`; bỏ qua bê tông chịu kéo | §22.2.2.4.1, §22.2.2.2 | 400 |
| 12 | `eps_i` | Biến dạng thanh i (nén dương): `0,003·(s_i − (s_max − c))/c` | §22.2.1.2, §22.2.2.1 | 399–400 |
| 13 | `fs_i` | `max(−fy_tinh; min(fy_tinh; Es·eps_i))`; thanh nằm trong khối nén (`s_i ≥ s_max − a`) trừ thêm `0,85·f'c` (L5) | §20.2.2.1, §22.2.3.2 | 376, 401 |
| 14 | `Pn` | `Cc + Σ fs_i·Ab` | §22.2.1.1, §22.4.1.1 | 399, 402 |
| 15 | `Mn3`, `Mn2` | `Cc·xc + Σ fs_i·Ab·x_i`; `Cc·yc + Σ fs_i·Ab·y_i` | §22.2.1.1 | 399 |
| 16 | `eps_t` | `−min(eps_i)`: biến dạng kéo của thanh xa thớ nén nhất (âm khi mọi thanh nén) | §21.2.2, hình R21.2.2a | 394–395 |
| 17 | `phi` | Cốt đai thường: `eps_t ≤ eps_ty`: 0,65; `eps_t ≥ eps_ty + 0,003`: 0,90; giữa hai mức: `0,65 + 0,25·(eps_t − eps_ty)/0,003` (L6) | Bảng 21.2.2(b), (d), (f) | 395 |

Một φ cho cả Pn và Mn của cùng điểm (R21.2.2, trang 394).

### 3.3. Giới hạn nén, kéo

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 18 | `Po` | `0,85·f'c·(Ag − Ast) + min(fy; 550)·Ast` | (22.4.2.2), §22.4.2.1 | 402 |
| 19 | `phiPn_max` | `0,65 · 0,80·Po` (cốt đai thường; φ của tiết diện nén khống chế) | Bảng 22.4.2.1(a), Bảng 21.2.2(b), §11.4.2.1 | 402, 395, 169 |
| 20 | `phiPnt_max` | `0,90·fy_tinh·Ast` (kéo đúng tâm, tension-controlled) | (22.4.3.1), Bảng 21.2.2(f) | 403, 395 |

### 3.4. Hệ số an toàn theo tia (L2 = A, L3 = A)

Tải của tổ hợp là điểm `A = (Pu; Mu3; Mu2)`. Tìm điểm `B = φ·(Pn; Mn3; Mn2)` trên mặt khả năng **cùng phương** với OA. `FS = OB/OA`.

| Bước | Đại lượng | Cách tính | Ghi chú |
|---|---|---|---|
| 21 | `beta` | `atan2(Mu2; Mu3)`: hướng mô men tải | |
| 22 | `omega` | `atan2(Pu; √(Mu3² + Mu2²))`: góc tải trong mặt phẳng P–M | So sánh góc nên đơn vị N và N·mm dùng nhất quán cho tải và khả năng |
| 23 | `c(θ)` | Với mỗi θ, tìm c sao cho `atan2(Pn; √(Mn3² + Mn2²)) = omega`. Góc này tăng đơn điệu từ −90° (c → 0, kéo thuần) tới +90° (c → ∞, nén thuần): chia đôi theo `ln c` | Không phụ thuộc φ vì φ nhân đều P và M |
| 24 | `θ*` | Tìm θ ∈ [0°; 90°] sao cho hướng mô men khả năng `atan2(Mn2; Mn3)` tại `c(θ)` bằng `beta`. Chia đôi. `Mu2 = 0`: θ = 0°; `Mu3 = 0`: θ = 90° | Trục trung hòa thường **không** vuông góc hướng mô men tải (phụ lục, K3: β = 14,9°, θ* = 75,1°) |
| 25 | `FS_mat` | `phi · Pn/Pu` nếu `|Pu|·h_max > |Mu|`, ngược lại `phi · |Mn|/|Mu|` (`h_max`: cạnh lớn nhất t3, t2; tròn: D) | Hai cách bằng nhau tại B; chọn mẫu số lớn để tránh chia số nhỏ |
| 26 | `FS` | `Pu > 0`: `min(FS_mat; phiPn_max/Pu)`. `Mu = 0`: `Pu > 0` → `phiPn_max/Pu`; `Pu < 0` → `phiPnt_max/|Pu|`; `Pu = 0` → không kiểm (ô FS để trống) | Chặn trần mặt khả năng ở φPn,max (Bảng 22.4.2.1) |
| 27 | `KT_NenUon` | Nhãn ĐẠT khi `FS ≥ 1` (so sánh tự động; kỹ sư kết luận) | §10.5.1.1(a), (b) |

Bảng tính hiện thêm: θ*, c, εt, φ, `phiPn`, `phiMn3`, `phiMn2` tại B, cờ "chặn φPn,max", và `phiMn` ở P = Pu (cách A′, tham khảo).

### 3.5. Dựng trong Excel bằng lưới (L23 = E2)

Bước 23–24 cần lặp. Không dùng VBA (QD01 mục 6), bảng tính tách làm hai phần:

1. **Sheet lưới, mỗi tiết diện một khối** (cùng tiết diện nhiều tổ hợp dùng chung): 19 kinh tuyến `u_k = 0°, 5°, …, 90°`, `θ_k = atan(tan u_k · (t3/t2)²)` (tròn: `θ_k = u_k`; `u = 90°` → θ = 90°); 40 giá trị `c_j = D·0,05·40^(j/39)` (0,05D tới 2D, chia đều theo log). Mỗi ô (k, j) tính bước 7–17 bằng công thức thường (thanh thép theo cột, đa giác chữ nhật cắt bằng công thức đóng), ra `φPn`, `φMn3`, `φMn2` và góc `ω_kj`.
2. **Sheet theo hàng `TT_NenUon`**, mỗi tổ hợp: với mỗi kinh tuyến k, `MATCH` vị trí ω của tải trong dãy `ω_kj`, nội suy tuyến tính ra hệ số `FS_k` và hướng mô men `α_k`; rồi `MATCH` β trong dãy `α_k`, nội suy `FS`; chặn φPn,max (bước 26).

Phụ lục mục 3: lưới này lệch (A) chính xác −1,0 % đến −0,1 % (thiên an toàn) ở 8 bộ số; chia đều θ thay vì u thì kém an toàn tới +7,8 % ở vách dẹt. Ca kiểm G2 đặt dung sai 1,5 % cho FS khi dùng lưới (phần 0 mục 5). Khi Nhân chọn E1 (Excel 365), bước 23–24 viết bằng `LET`/`LAMBDA` lặp 60 bước, không cần lưới.

## 4. Lựa chọn phương pháp

Dùng L2–L7, L23, L25 ở `C01_ACI_00_TongQuan.md` mục 4. Lý do chọn L2 = A và các phương án khác ở phụ lục `C01_ACI_05_SoSanhHaiPhuong.md` mục 2.

## 5. Kiểm tra

- **T1:** đồng mức tải tuyến tính `FS1 = 1/(Mu3/φMn3 + Mu2/φMn2)` tại P = Pu, đọc φMn3, φMn2 trên kinh tuyến θ = 0°, 90° (phần 0 mục 5).
- **T2:** `TM_NenUon` hiện bước 1–27 cho một tổ hợp, kèm hình tiết diện có trục trung hòa tại θ*, c.
- **Tự kiểm chương trình độc lập** (`python -I tools/aci/kiem_c01_ref.py`, 35 phép so, 17/12/2026: 0 sai): nén thuần, kéo thuần, Pn,max và giới hạn 550 MPa; uốn thuần cốt kép so lời giải dạng kín của B01 (c, Mn, εt); diện tích và mô men tĩnh vùng nén cắt đa giác so tích phân lưới 600 × 600 (lệch ≤ 1,5·10⁻⁴); đối xứng của cột vuông (θ* = 45° khi β = 45°); điểm B cùng phương với tải; cột tròn; các cách (C), (D) trùng (A) khi uốn một phương; lưới so (A).
- **Ca kiểm nháp và tính tay** (18/12/2026): CK01–CK10 (`tests/cases/ACI/C01/`) phủ một phương, hai phương, chặn trần φPn,max, kéo lệch tâm, uốn thuần N = 0, nén và kéo đúng tâm, cột vuông 45°, cột dẹt 700 × 200, cột tròn, vách có fy > 690 (CK10). Tính tay độc lập `C01_ACI_06_TinhTay_TuKiem.pdf`: vùng nén tính theo hình học (tam giác, hình thang, ngũ giác, viên phân tròn đúng) thay cho cắt đa giác của bước 10, nghiệm θ*, c tìm riêng, kiểm lại hướng mô men và tia tải; 840 phép so cả 10 ca, 0 lệch (dung sai 0,2 %). Chưa có người kiểm khác (QD03).

## 6. Giới hạn và việc chưa làm

- Cốt đai xoắn ốc (φ = 0,75, Pn,max = 0,85Po); tiết diện, bố trí thép không đối xứng: mặt khả năng không còn đối xứng, phải xét bốn góc phần tư (thuật toán bước 7–26 vẫn dùng được, chỉ mở rộng miền θ).
- Ứng suất từng thanh tại điểm B có sẵn nhưng chưa dùng cho loại mối nối (§10.7.5.2.2).

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 17/12/2026 | Đức | Bản đầu (D-05), chờ duyệt G0 |
| b1 | 18/12/2026 | Đức | Rà soát: bước 25 đổi ký hiệu D thành h_max, bước 26 thêm trường hợp Pu = Mu = 0; mục 5 thêm ca kiểm nháp và tính tay |
