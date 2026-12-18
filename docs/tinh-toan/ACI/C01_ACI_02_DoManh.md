# C01 Cột, vách BTCT — Phần 2: độ mảnh (ACI 318-19)

> Trạng thái: **Nháp, chờ duyệt G0**. Người lập: Đức, ngày 17/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/C01_ACI_RCColumnWall.xlsx` (số 2201), bản b1.
> Lựa chọn L8–L15: `C01_ACI_00_TongQuan.md` mục 4. Cột "Trang" là số trang file PDF.

## 1. Phạm vi

- Phương pháp phóng đại mô men, khung không lệch (§6.6.4.5), tính **riêng từng phương** (phương 3: mô men M3, kích thước t3; phương 2: M2, t2).
- Ảnh hưởng lệch tầng (P-Δ) đã có trong nội lực ETABS (L8 = A, phân tích bậc hai §6.7); bảng tính coi `δs = 1` và tính ảnh hưởng dọc thân cột theo §6.6.4.5 cho mọi cột, đúng §6.6.4.6.4.
- Vách: §11.4.1.3 dẫn về §6.6.4; phương ngoài mặt phẳng thường khống chế.

## 2. Ký hiệu và đơn vị

| Ký hiệu | Ý nghĩa | Đơn vị nhập | Trong công thức |
|---|---|---|---|
| `lu` | Chiều dài không giằng mỗi phương (mặc định: chiều cao tầng trừ chiều cao dầm, kỹ sư sửa) | mm | mm |
| `k` | Hệ số chiều dài tính toán, mặc định 1,0 (L11) | — | — |
| `beta_dns` | Tham số chung, mặc định 0,6 (L10) | — | — |
| `PDelta_ETABS` | Mô hình ETABS có chạy P-Δ: Có / Không | — | — |
| `Khung` | Kỹ sư khai: Không lệch / Lệch (theo §6.6.4.3: Q ≤ 0,05 hoặc tăng mô men đầu ≤ 5 %) | — | — |
| `M_chan`, `M_dau` | Mô men một phương ở chân, đầu cột cùng tổ hợp, dấu ETABS | kN·m | N·mm |

## 3. Các bước tính (mỗi tổ hợp, mỗi phương)

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 1 | Phạm vi | `Khung = Lệch` và `PDelta_ETABS = Không`: nhãn **VƯỢT PHẠM VI** (L8). Vẫn tính các bước sau để kỹ sư tham khảo | §6.6.4.1, §6.6.4.6 | 80, 83 |
| 2 | `M2`, `M1` | `M2` = mô men đầu có trị tuyệt đối lớn hơn, `M1` = đầu còn lại | §6.6.4.5.3(a) | 82 |
| 3 | `ti_so` (M1/M2 theo ACI) | `−M1_ETABS/M2_ETABS`. Mô men nội lực ETABS cùng dấu ở hai đầu là cong một chiều → tỉ số **âm**; trái dấu là cong hai chiều → **dương**. `M2 = 0`: lấy 0 | §6.2.5.1, §6.6.4.5.3(a) | 70, 82 |
| 4 | `r` | `√(Ig/Ag)` (L12): chữ nhật `0,289·h`, tròn `0,25·D`; h là kích thước theo phương đang xét | (6.2.5.2) | 71 |
| 5 | `klu_r` | `k·lu/r` | §6.2.5.1 | 70 |
| 6 | `KT_bo_qua` | Khung giằng: bỏ qua độ mảnh khi `klu_r ≤ min(34 + 12·ti_so; 40)`. Khung lệch (`Khung = Lệch`): bỏ qua khi `klu_r ≤ 22` | (6.2.5.1a), (6.2.5.1b), (6.2.5.1c) | 70 |
| 7 | `Ec` | `4700·√f'c` | (19.2.2.1.b) | 358 |
| 8 | `Ig` | Chữ nhật: phương 3 `t2·t3³/12`, phương 2 `t3·t2³/12`; tròn `π·D⁴/64` | | |
| 9 | `EI_eff` | `0,4·Ec·Ig/(1 + beta_dns)` (L9) | (6.6.4.4.4a) | 81 |
| 10 | `Pc` | `π²·EI_eff/(k·lu)²` | (6.6.4.4.2) | 81 |
| 11 | `Cm` | `0,6 − 0,4·ti_so` (L13); có tải ngang giữa thân cột (tham số kỹ sư khai) hoặc `M2 = 0` (không có mô men đầu để lập tỉ số, M2,min khống chế): 1,0 | (6.6.4.5.3a), (6.6.4.5.3b), §6.6.4.5.4 | 82–83 |
| 12 | `delta` | Bỏ qua (bước 6) hoặc `Pu ≤ 0`: 1,0. `Pu ≥ 0,75·Pc`: **MẤT ỔN ĐỊNH** (FS = 0). Còn lại `max(1; Cm/(1 − Pu/(0,75·Pc)))` | (6.6.4.5.2) | 82 |
| 13 | `M2_min` | `Pu·(15 + 0,03·h)` (N·mm, h tính bằng mm), từng phương | (6.6.4.5.4) | 83 |
| 14 | `Mc` | `delta·|M2|` | (6.6.4.5.1) | 82 |
| 15 | `Mc_min` | Không bỏ qua và `Pu > 0`: `delta·max(|M2|; M2_min)`, Cm giữ theo bước 11 (§6.6.4.5.4 cho phép tính Cm từ tỉ số mô men đầu); bỏ qua: `|M2|` | §6.6.4.5.4 | 83 |
| 16 | `KT_1_4` | Nhãn **XEM LẠI** khi `Mc > 1,4·|M2|` (mô men bậc hai vượt 1,4 lần bậc một) | §6.2.5.3 | 72 |

**Ghép hai phương cho phần 1 (L14 = A):** mỗi tổ hợp tính hai bộ mô men và lấy FS nhỏ hơn:

- Kiểm 1: `(Mu3; Mu2) = (Mc_min,3; Mc,2)`
- Kiểm 2: `(Mu3; Mu2) = (Mc,3; Mc_min,2)`

Cả hai phương đều bỏ qua độ mảnh (bước 6): một kiểm với `(|M2,3|; |M2,2|)`, không xét M2,min (§6.6.4.5.4 chỉ thuộc phương pháp phóng đại).

## 4. Lựa chọn phương pháp

Dùng L8–L15. Số so sánh L13, L14 ở phụ lục mục 5: với cột 400 × 400 cao 4,5 m, (L14 = B) cho FS 0,814 so với 0,914; (L13 = B, Cm = 1) cho 0,817 so với 1,016 ở cột 6 m cong một chiều phương 3.

## 5. Kiểm tra

- **T1:** không có T1 riêng; T2 hiện đủ bước 2–15 hai phương.
- **Tự kiểm chương trình độc lập** (`kiem_c01_ref.py`): klu/r, Pc, Cm cong một chiều và hai chiều, δ, Mc, M2,min so tính tay cho cột 400 × 400, lu = 6 m.
- **Ca biên G2:** độ mảnh lớn có `delta > 1` và M2,min khống chế; `Pu ≥ 0,75·Pc`.
- **Ca kiểm nháp và tính tay** (18/12/2026): CK03 (cột 400 × 400, lu = 6 m, δ3 = 2,115, δ2 = 1,953, M2,min khống chế, hai lần kiểm L14 = A), CK08 (phương yếu 200 mm không bỏ qua độ mảnh, Cm = 0,333, δ = 1), CK09 U1 (cột 600 × 300, lu = 6 m: Pu = 1 900 ≥ 0,75·Pc = 1 786 kN phương 2, nhãn MẤT ỔN ĐỊNH, FS = 0), CK09 U2 (kéo, phương 2 không bỏ qua nhưng δ = 1, M2,min = 0), CK10 (khung lệch không chạy P-Δ: nhãn VƯỢT PHẠM VI); các ca còn lại bỏ qua độ mảnh. Tính tay trong `C01_ACI_06_TinhTay_TuKiem.pdf`.

## 6. Giới hạn và việc chưa làm

- δs tính trong bảng tính (khung lệch không chạy P-Δ): VƯỢT PHẠM VI.
- βdns theo từng tổ hợp; (EI)eff theo (6.6.4.4.4b), (c); k theo biểu đồ Jackson–Moreland: chỉ qua tham số tay.
- Mô hình ETABS chia nút giữa thân cột để phân tích bậc hai tự kể ảnh hưởng dọc thân (§6.7.1.2, trang 87): bảng tính không nhận biết, vẫn phóng đại theo §6.6.4.5 (thiên an toàn).
- Không hạn chế dưới của Cm trong ACI 318-19 (6.6.4.5.3a); bảng tính không tự thêm.

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 17/12/2026 | Đức | Bản đầu (D-05), chờ duyệt G0 |
| b1 | 18/12/2026 | Đức | Rà soát lần 2: bước 6 thêm ngưỡng khung lệch `klu_r ≤ 22` (6.2.5.1a); bản trước dùng ngưỡng khung giằng cho mọi khung |
| b1 | 18/12/2026 | Đức | Rà soát: bước 11 ghi Cm = 1,0 khi M2 = 0 (như chương trình tham chiếu); mục 5 thêm ca kiểm nháp CK03, CK08, CK09 (mất ổn định), CK10 (vượt phạm vi); bước 1 ghi vẫn tính tiếp khi vượt phạm vi |
