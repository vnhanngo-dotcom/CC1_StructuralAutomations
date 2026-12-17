# B01 Dầm BTCT — Phần 4: độ võng (ACI 318-19)

> Trạng thái: **Chờ duyệt G0**. Người lập: Đức, ngày 16/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/B01_ACI_RCBeam.xlsx` (số 1201), bản b1.
> Phạm vi, đơn vị, lựa chọn phương pháp: `B01_ACI_00_TongQuan.md`. Vật liệu, hình học: phần 1. Cột "Trang" là số trang file PDF.

## 1. Phạm vi

- **Kiểm sơ bộ** (L16): độ võng chính lấy từ ETABS, SAFE (có kể sàn, tải thật). Giống quyết định của bộ TCVN (`B01_TCVN_04` mục 0).
- Nhịp dầm lăng trụ hai đầu liên tục hoặc đơn giản, tải chủ yếu phân bố đều. Không tính công xôn.
- Mỗi dầm một hàng võng, dùng mô men sử dụng tại Start (MA), Mid (MC), End (MB).
- Bảng tính luôn tính võng, kể cả khi h thỏa Bảng 9.3.1.1 (§9.3.1.1 cho phép không tính; T1 ở phần 0 mục 5 báo việc này).

## 2. Ký hiệu và đơn vị

| Ký hiệu | Ý nghĩa | Đơn vị nhập | Đơn vị trong công thức |
|---|---|---|---|
| `L` | Nhịp tính võng, lấy Length của phần tử ETABS (`FRAME ASSIGNMENTS SUMMARY`) | m | mm |
| `MA_TT`, `MC_TT`, `MB_TT` | M3 do tải sử dụng toàn phần (D + L) tại Start, Mid, End, dấu ETABS | kN·m | N·mm |
| `MA_DH`, `MC_DH`, `MB_DH` | Như trên do tải sử dụng dài hạn | kN·m | N·mm |
| `As`, `d` | Thép dưới và chiều cao làm việc của mặt cắt Mid (thép dưới kéo) | mm², mm | mm², mm |
| `As'`, `d'` | Thép trên của mặt cắt Mid | mm², mm | mm², mm |
| `xi` | Hệ số thời gian của tải dài hạn | — | tham số, mặc định 2,0 |
| `k_gioi_han` | Mẫu số giới hạn võng sau khi lắp phần tử không kết cấu | — | tham số 480 hoặc 240 |

MC là mô men dương lớn nhất ở vùng Mid; MA, MB là M3 tại station đầu, cuối (thường âm). Tổ hợp `TT`, `DH` cho tính võng nên là **một tổ hợp**, không phải bao nhiều cách chất tải; nếu là bao thì MA, MB âm nhất và MC dương nhất không đồng thời và độ võng tính ra lệch.

## 3. Các bước tính

### 3.1. Đặc trưng tiết diện

| Bước | Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang |
|---|---|---|---|---|
| 1 | `Ec` | `4700·√f'c` | (19.2.2.1.b), §24.2.3.4 | 358, 459 |
| 2 | `n` | `Es/Ec` | | |
| 3 | `fr` | `0,62·lambda·√f'c` | (19.2.3.1) | 358 |
| 4 | `Ig`, `yt` | `b·h³/12` (tiết diện bê tông nguyên, bỏ qua thép); `h/2` | §24.2.3.5 | 459 |
| 5 | `Mcr` | `fr·Ig/yt` | (24.2.3.5) | 459 |
| 6 | `kd` | Trục trung hòa tiết diện nứt quy đổi, nghiệm dương của `(b/2)·kd² + [(n − 1)·As' + n·As]·kd − [(n − 1)·As'·d' + n·As·d] = 0`. Nếu `kd ≤ d'` thì bỏ As', giải lại với `As' = 0` | Cơ học tiết diện đàn hồi, §24.2.3.1 | 458 |
| 7 | `Icr` | `b·kd³/3 + n·As·(d − kd)² + (n − 1)·As'·(kd − d')²` | §24.2.3.1 | 458 |

### 3.2. Mô men quán tính hiệu quả

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 8 | `Ma` | `MC_TT` (giữa nhịp, L15) | §24.2.3.7 | 459 |
| 9 | `Ie` | `Ma ≤ (2/3)·Mcr`: `Ie = Ig`. Lớn hơn: `Ie = Icr / [1 − ((2/3)·Mcr/Ma)²·(1 − Icr/Ig)]` | Bảng 24.2.3.5(a), (b) | 459 |

Ie tính một lần với tải toàn phần và dùng cho cả tải dài hạn (L21): tiết diện đã nứt dưới tải lớn nhất thì độ cứng không phục hồi khi tải giảm.

### 3.3. Độ võng tức thời

Nhịp chịu tải phân bố đều, mô men hai đầu MA, MB, mô men giữa nhịp MC (dấu ETABS, dương là căng thớ dưới). Từ cơ học đàn hồi (§24.2.3.1 cho dùng công thức đàn hồi):

`Δ = 5·L²/(48·Ec·Ie) · [MC + 0,1·(MA + MB)]`

Khi MA, MB âm, biểu thức trong ngoặc là `MC − 0,1·(|MA| + |MB|)`. Công thức đúng cho biểu đồ mô men parabol (tải đều); với tải tập trung lớn thì kết quả chỉ gần đúng.

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 10 | `Delta_TT` | Công thức trên với `MA_TT`, `MB_TT`, `MC_TT`, Ie bước 9 | §24.2.3.1 | 458 |
| 11 | `Delta_DH` | Công thức trên với `MA_DH`, `MB_DH`, `MC_DH`, cùng Ie bước 9 (L21) | §24.2.3.1 | 458 |
| 12 | `Delta_L` | `Delta_TT − Delta_DH`: độ võng tức thời do phần hoạt tải không thuộc tải dài hạn (L22) | Bảng 24.2.2 | 458 |

### 3.4. Độ võng dài hạn

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 13 | `rho_p` | `As'/(b·d)` tại giữa nhịp | §24.2.4.1.2 | 460 |
| 14 | `xi` | Tham số theo thời gian tải dài hạn: 3 tháng 1,0; 6 tháng 1,2; 12 tháng 1,4; ≥ 60 tháng 2,0 (mặc định) | Bảng 24.2.4.1.3 | 460 |
| 15 | `lambda_Delta` | `xi/(1 + 50·rho_p)` | (24.2.4.1.1) | 460 |
| 16 | `Delta_sau` | `lambda_Delta·Delta_DH + Delta_L`: phần võng xảy ra sau khi lắp phần tử không kết cấu (từ biến, co ngót do tải dài hạn cộng võng tức thời do hoạt tải thêm). Không trừ phần võng trước khi lắp (chú thích [2] Bảng 24.2.2 cho phép trừ) | Bảng 24.2.2, §24.2.4.1.1 | 458, 460 |

### 3.5. So giới hạn

| Bước | Kiểm | Giới hạn | Điều khoản | Trang |
|---|---|---|---|---|
| 17 | `Delta_L` | `≤ L/360` (sàn, không đỡ phần tử dễ hư) | Bảng 24.2.2 | 458 |
| 18 | `Delta_sau` | `≤ L/k_gioi_han`: 480 khi đỡ phần tử dễ hư do võng lớn, 240 khi không | Bảng 24.2.2 | 458 |

Mái bằng (`L/180`, tải Lr, S, R) không làm: dầm mái dùng tham số `k` của bước 17 nếu cần, kỹ sư tự chọn tổ hợp.

Kết luận: máy ghi nhãn ĐẠT khi bước 17, 18 đạt. Đây là kiểm sơ bộ; kỹ sư dùng độ võng ETABS, SAFE làm kết quả chính.

## 4. Lựa chọn phương pháp

Dùng L15, L16, L21, L22 ở `B01_ACI_00_TongQuan.md` mục 4.

## 5. Kiểm tra

- **T1:** chiều cao tối thiểu Bảng 9.3.1.1 (phần 0 mục 5).
- **T2:** `TM_Vong` hiện bước 1–18 cho dầm được chọn.
- **Ca kiểm:** một nhịp hai đầu liên tục, `Ma > (2/3)·Mcr`; một nhịp `Ma ≤ (2/3)·Mcr` (Ie = Ig). Nguồn `tinh_tay`.
- **Đối chiếu ngoài:** độ võng ETABS với stiffness modifier tương ứng Ie/Ig; chỉ để tham khảo vì ETABS kể sàn.

## 6. Giới hạn và việc chưa làm

- Công xôn; dầm có tiết diện thay đổi (§24.2.3.2).
- Ie trung bình gối và giữa nhịp (§24.2.3.6) — phương án B của L15.
- Trừ phần võng xảy ra trước khi lắp phần tử không kết cấu.

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 16/12/2026 | Đức | Bản đầu, chờ duyệt G0 |
| b2 | 17/12/2026 | Đức | Chuyển công thức sang bản hệ SI ACI 318M-19 (L1 = B) |
