# B01 Dầm BTCT — Phần 1: uốn (ACI 318-19)

> Trạng thái: **Chờ duyệt G0**. Người lập: Đức, ngày 16/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/B01_ACI_RCBeam.xlsx` (số 1201), bản b1.
> Phạm vi, đơn vị, quy ước dấu, lựa chọn phương pháp (L1…L20): xem `B01_ACI_00_TongQuan.md`. Cột "Trang" là số trang file PDF.

## 1. Phạm vi

- Tiết diện chữ nhật b × h, thép thanh không ứng suất trước, tối đa 5 lớp mỗi phía (giống bộ TCVN).
- Mỗi mặt cắt Start, Mid, End tính hai hàng: `M3 < 0` (thép trên kéo), `M3 > 0` (thép dưới kéo).
- `Pu < 0,10·f'c·Ag` (§9.5.2.1, trang 135). Hàng nào vượt thì gắn nhãn **VƯỢT PHẠM VI**.

## 2. Ký hiệu và đơn vị

| Ký hiệu | Ý nghĩa | Đơn vị nhập | Đơn vị trong công thức | Vùng tên dự kiến |
|---|---|---|---|---|
| `fc` (f'c) | Cường độ nén quy định của bê tông | MPa | MPa | `VL_fc` |
| `fy` | Giới hạn chảy thép dọc | MPa | MPa | `VL_fy` |
| `fyt` | Giới hạn chảy thép đai | MPa | MPa | `VL_fyt` |
| `Es` | Mô đun thép | — | 200 000 MPa (§20.2.2.2, trang 376) | `VL_Es` |
| `b`, `h` | Bề rộng, chiều cao tiết diện | mm | mm | |
| `c_tren`, `c_duoi`, `c_ben` | Lớp bê tông bảo vệ tới mặt ngoài cốt đai | mm | mm | |
| `dw` | Đường kính đai | mm | mm | |
| `ni`, `di` | Số thanh, đường kính lớp i (i = 1…5) | —, mm | —, mm | |
| `s_lop` | Khoảng hở giữa hai lớp | mm | mm | |
| `Mu` | Mô men tính toán (dấu ETABS) | kN·m | N·mm | |
| `Pu` | Lực dọc tính toán (dấu ETABS, âm là nén) | kN | N | |

Hình học lớp thép giống bộ TCVN (`B01_TCVN_01` mục 3): `y1 = c + dw + d1/2`, `yi = y(i−1) + d(i−1)/2 + s_lop + di/2`. Quy ước kéo, nén theo dấu mô men như mục 1.

## 3. Các bước tính

### 3.1. Vật liệu

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 1 | `Mu_Nmm`, `Pu_N` | Cường độ nhập MPa, dùng trực tiếp. Mô men, lực đổi bằng `DV_kNm_Nmm`, `DV_kN_N` | Phần 0 mục 2 | |
| 2 | `fy_tinh` | `min(fy; 690)` (MPa); vượt thì gắn nhãn (L19) | Bảng 20.2.2.4(a), uốn, "Other" | 378 |
| 3 | `beta1` | `0,85` khi `17 ≤ f'c ≤ 28`; `0,85 − 0,05·(f'c − 28)/7` khi `28 < f'c < 55`; `0,65` khi `f'c ≥ 55` (MPa). `f'c < 17` gắn nhãn VƯỢT PHẠM VI | Bảng 22.2.2.4.3 | 401 |
| 4 | `eps_ty` | `fy_tinh / Es` (L4) | §21.2.2.1 | 394 |
| 5 | `eps_cu` | 0,003 | §22.2.2.1 | 400 |

### 3.2. Hình học

| Bước | Đại lượng | Công thức | Điều khoản |
|---|---|---|---|
| 6 | `As`, `ybar` | Thép phía kéo: `As = Σ ni·π·di²/4`; `ybar = Σ Ai·yi / As` (tính từ mép kéo) | |
| 7 | `d` | `h − ybar` (tới trọng tâm thép kéo) | §2.2 ký hiệu d |
| 8 | `dt` | `h − y1` (tới lớp thép kéo ngoài cùng) | §21.2.2, Hình R21.2.2a |
| 9 | `As'`, `d'` | Thép phía nén, `d'` tính từ mép nén tới trọng tâm thép nén | |
| 10 | `Ag` | `b·h` | |

### 3.3. Sức kháng uốn danh nghĩa Mn (tương thích biến dạng, L2)

Giả thiết: biến dạng bê tông mép nén 0,003 (§22.2.2.1); bỏ qua cường độ kéo của bê tông (§22.2.2.2); khối ứng suất chữ nhật 0,85·f'c trên chiều cao `a = beta1·c` (§22.2.2.4.1, trang 400); thép đàn dẻo lý tưởng (§20.2.2.1). Thép kéo giả thiết chảy dẻo; nếu không chảy thì hàng đó không phải tension-controlled và đã bị gắn nhãn ở bước 19.

| Bước | Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang |
|---|---|---|---|---|
| 11 | `c_Y` | Giả thiết thép nén chảy: `c_Y = [As·fy − As'·(fy − 0,85·f'c)] / (0,85·f'c·beta1·b)` | §22.2 | 400–401 |
| 12 | `eps_s'_Y` | Chỉ khi `c_Y > d'`: `0,003·(c_Y − d')/c_Y`. Nếu `c_Y > d'` **và** `eps_s'_Y ≥ eps_ty` thì dùng `c = c_Y`, `fs' = fy`. Ngược lại (kể cả `c_Y ≤ 0` khi thép nén nhiều hơn thép kéo) sang bước 13 | §22.2.2.1 | 400 |
| 13 | `c_E` | Thép nén chưa chảy, `fs' = Es·0,003·(c − d')/c = 600·(c − d')/c`. Giải `A·c² + B·c + C = 0` với `A = 0,85·f'c·beta1·b`; `B = As'·(600 − 0,85·f'c) − As·fy`; `C = −600·As'·d'`; `c_E = [−B + √(B² − 4·A·C)] / (2·A)` | §22.2, §20.2.2.1 | 400, 375 |
| 14 | `c` khi `As' = 0` hoặc `c_E ≤ d'` | Thép nén nằm ở vùng kéo hoặc trên trục trung hòa: bỏ thép nén, `c = As·fy / (0,85·f'c·beta1·b)` | L2 | |
| 15 | `a` | `beta1·c` | (22.2.2.4.1) | 400 |
| 16 | `fs'` | `min(fy; 600·(c − d')/c)` | §20.2.2.1 | |
| 17 | `Mn` | `0,85·f'c·b·a·(d − a/2) + As'·(fs' − 0,85·f'c)·(d − d')` | §22.3.1.1 | 401 |

Ghi chú bước 13, 17: số hạng `− 0,85·f'c` trừ phần bê tông bị thép nén chiếm chỗ. Khi `a < d'` thép nén nằm ngoài khối ứng suất, số hạng này làm Mn nhỏ hơn một chút; giữ lại vì thiên an toàn và để công thức một dạng.

### 3.4. Hệ số φ và điều kiện tension-controlled

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 18 | `eps_t` | `0,003·(dt − c)/c` | §21.2.2, Hình R21.2.2a | 395 |
| 19 | Phân loại, `phi` | `eps_t ≤ eps_ty`: nén khống chế, `phi = 0,65`; `eps_ty < eps_t < eps_ty + 0,003`: chuyển tiếp, `phi = 0,65 + 0,25·(eps_t − eps_ty)/0,003`; `eps_t ≥ eps_ty + 0,003`: kéo khống chế, `phi = 0,90` (cột "Other", L3) | Bảng 21.2.2 | 395 |
| 20 | `KT_tc` | Đạt khi `eps_t ≥ eps_ty + 0,003` | §9.3.3.1 | 132 |
| 21 | `phiMn` | `phi·Mn`, đổi N·mm về kN·m | §9.5.1.1(a) | 135 |
| 22 | `FS_M` | `phiMn / |Mu|` (L5). `Mu = 0`: hiện "—", không chia | §9.5.1.1 | 135 |

### 3.5. Cốt thép yêu cầu (tham khảo, một lớp thép kéo)

| Bước | Đại lượng | Công thức | Điều khoản |
|---|---|---|---|
| 23 | `Rn` | `|Mu| / (0,9·b·d²)` | §9.5.1.1, φ = 0,9 giả thiết kéo khống chế |
| 24 | `rho_req` | `(0,85·f'c/fy)·[1 − √(1 − 2·Rn/(0,85·f'c))]`. Biểu thức dưới căn < 0: gắn nhãn **TIẾT DIỆN NHỎ** | Suy từ bước 17 với `As' = 0` |
| 25 | `rho_tc` | `0,85·beta1·(f'c/fy)·0,003/(0,003 + eps_ty + 0,003)` (lấy dt ≈ d) | Suy từ §9.3.3.1, Bảng 21.2.2 |
| 26 | `As_req` | `rho_req·b·d`. Nếu `rho_req > rho_tc`: gắn nhãn **CẦN THÉP NÉN**, As_req không dùng; kết quả theo φMn ở bước 22 | |

d ở bước 23–26 lấy theo bố trí thép đã nhập. Khi phía kéo chưa có thép, `d = h − c − dw − d_gia_dinh/2`, `d_gia_dinh` là tham số (mặc định 20 mm).

### 3.6. Cốt thép tối thiểu

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 27 | `fy_min` | `min(fy; 550)` (MPa) | §9.6.1.2 | 137 |
| 28 | `As_min` | `max(0,25·√f'c·b·d/fy_min; 1,4·b·d/fy_min)` | §9.6.1.2(a), (b) | 137–138 |
| 29 | `KT_Asmin` | Khi `|Mu| > 0`: đạt nếu `As ≥ As_min` hoặc `As ≥ (4/3)·As_req` (L20). Khi `Mu = 0`: không yêu cầu | §9.6.1.1, §9.6.1.3 | 137–138 |

Kết luận hàng uốn: máy ghi nhãn ĐẠT khi `FS_M ≥ 1`, `KT_tc`, `KT_Asmin` đều đạt. Kỹ sư duyệt.

## 4. Lựa chọn phương pháp

Dùng L2, L3, L4, L5, L19, L20 ở `B01_ACI_00_TongQuan.md` mục 4.

## 5. Kiểm tra

- **T1:** `φMn1` khối Whitney chỉ thép kéo, φ = 0,9 (phần 0 mục 5).
- **T2:** `TM_Uon` hiện bước 1–29 cho hàng được chọn, mỗi bước có công thức, giá trị và điều khoản.
- **Ca kiểm:** cốt đơn, cốt kép thép nén chưa chảy (bước 13), M = 0, vùng chuyển tiếp φ (phần 0 mục 5).

## 6. Giới hạn và việc chưa làm

- Không tính thép giá (skin reinforcement) vào φMn.
- Thép kéo không chảy: Mn ở bước 17 không chính xác, nhưng hàng đó đã không đạt §9.3.3.1.
- Dầm chữ T.

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 16/12/2026 | Đức | Bản đầu, chờ duyệt G0 |
| b2 | 17/12/2026 | Đức | Chuyển công thức sang bản hệ SI ACI 318M-19 (L1 = B) |
| b3 | 18/12/2026 | Đức | Bước 12: ghi rõ trường hợp `c_Y ≤ d'` (kể cả c_Y âm) chuyển sang bước 13; bước 13 thêm trang 375 của §20.2.2.1 |
