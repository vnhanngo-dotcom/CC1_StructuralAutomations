# B01 Dầm BTCT — Phần 3: xoắn (ACI 318-19)

> Trạng thái: **Chờ duyệt G0**. Người lập: Đức, ngày 16/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/B01_ACI_RCBeam.xlsx` (số 1201), bản b1.
> Phạm vi, đơn vị, lựa chọn phương pháp: `B01_ACI_00_TongQuan.md`. Vật liệu, hình học: phần 1. Vc, Av/s cho cắt: phần 2. Cột "Trang" là số trang file PDF.

## 1. Phạm vi

- Tiết diện chữ nhật đặc, không ứng suất trước, bỏ qua cánh (§9.2.4.4 cho phép kể cánh; làm cùng dầm chữ T sau).
- Mỗi mặt cắt Start, Mid, End **một hàng**, cùng hàng với cắt. `Tu` là trị tuyệt đối lớn nhất của T trong vùng; Vu lấy như phần 2. Hai giá trị lấy từ tổ hợp bao nên không đồng thời, kết quả thiên an toàn (giống `B01_TCVN_06` mục 2).
- Cốt đai chịu xoắn phải là **đai kín** (§9.7.6.3.1, §25.7.1.6). Bảng tính có ô "Đai kín: Có/Không"; chọn Không mà cần xoắn thì gắn nhãn KHÔNG ĐẠT.

## 2. Ký hiệu và đơn vị

| Ký hiệu | Ý nghĩa | Đơn vị nhập | Đơn vị trong công thức |
|---|---|---|---|
| `Tu` | Mô men xoắn tính toán, trị tuyệt đối | kN·m | N·mm |
| `Acp`, `pcp` | Diện tích, chu vi bao ngoài tiết diện bê tông | — | mm², mm |
| `x1`, `y1` | Kích thước theo tim đai kín ngoài cùng | — | mm |
| `Aoh`, `ph` | Diện tích, chu vi trong tim đai kín ngoài cùng | — | mm², mm |
| `Ab` | Diện tích một nhánh đai `π·dw²/4` | — | mm² |
| `As_ben` | Tổng thép giá hai bên (dọc theo chiều cao) | mm² | mm² |
| `theta` | Góc thanh chống nén, 45° (L13) | — | độ |

## 3. Các bước tính

### 3.1. Xoắn ngưỡng và xoắn nứt

| Bước | Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang |
|---|---|---|---|---|
| 1 | `Acp`, `pcp` | `b·h`; `2·(b + h)` | §22.7.4.1, ký hiệu | 425 |
| 2 | `sqrt_fc_T` | `min(√f'c; 8,3)` (MPa) | §22.7.2.1 | 423 |
| 3 | `k_N` | `√(1 + Nu_tinh/(0,33·Ag·lambda·sqrt_fc_T))`, `Nu_tinh` như phần 2 bước 7 (chỉ kéo, L9). `Nu_tinh = 0` thì `k_N = 1`. Biểu thức dưới căn ≤ 0 (ứng suất kéo dọc trục vượt `0,33·sqrt_fc`, tiết diện đã nứt do kéo) thì `k_N = 0`, `Tth = Tcr = 0`: luôn xét xoắn | Bảng 22.7.4.1(a)(c), Bảng 22.7.5.1(c) | 426 |
| 4 | `Tth` | `0,083·lambda·sqrt_fc_T·(Acp²/pcp)·k_N` | Bảng 22.7.4.1(a)(a), (c) | 426 |
| 5 | `phi_T` | 0,75 | Bảng 21.2.1(c) | 393 |
| 6 | `Can_xoan` | Có khi `Tu ≥ phi_T·Tth`. Không thì bỏ qua xoắn, bước 7–27 hiện "—" | §22.7.1.1, §9.5.4.1 | 423, 135 |
| 7 | `Tcr` | `0,33·lambda·sqrt_fc_T·(Acp²/pcp)·k_N` | Bảng 22.7.5.1(a), (c) | 426 |
| 8 | `Tu_tk` | Mặc định `Tu` (L12-A). Khi kỹ sư bật tham số xoắn tương thích: `min(Tu; phi_T·Tcr)` và gắn nhãn **ĐÃ GIẢM Tu** | §22.7.3.1, §22.7.3.2 | 424 |

### 3.2. Hình học vùng chịu xoắn

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 9 | `x1`, `y1` | `x1 = b − 2·c_ben − dw`; `y1 = h − c_tren − c_duoi − dw` | §2.2 ký hiệu Aoh, ph | |
| 10 | `Aoh`, `ph` | `x1·y1`; `2·(x1 + y1)` | §22.7.6.1 | 427 |
| 11 | `Ao` | `0,85·Aoh` (L13) | §22.7.6.1.1 | 428 |

### 3.3. Giới hạn tiết diện

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 12 | `v_ve_trai` | `√[(Vu/(bw·d))² + (Tu_tk·ph/(1,7·Aoh²))²]` | (22.7.7.1a) | 429 |
| 13 | `v_ve_phai` | `phi_T·(Vc/(bw·d) + 0,66·√f'c)`, Vc lấy ở phần 2 bước 12 | (22.7.7.1a) | 429 |
| 14 | `KT_tiet_dien_T` | Đạt khi `v_ve_trai ≤ v_ve_phai` | §22.7.7.1 | 429 |

### 3.4. Cốt đai

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 15 | `fyt_T`, `fy_T` | `min(fyt; 420)`; `min(fy; 420)` (MPa) | §22.7.2.2, Bảng 20.2.2.4(a) xoắn | 423, 378 |
| 16 | `At_s_req` | `Tu_tk / (phi_T·2·Ao·fyt_T·cot(theta))` | Suy từ (22.7.6.1a) với `phi_T·Tn ≥ Tu` | 427 |
| 17 | `Av_s_V` | `Vs_req/(fyt_tinh·d)` từ phần 2 bước 19 (chỉ phần cắt, chưa kể Av,min) | (22.5.8.5.3) | 412 |
| 18 | `Can_mot_nhanh` | Diện tích cần cho **một nhánh ngoài**: `At_s_req + Av_s_V/n_nhanh`. Chỉ hai nhánh ngoài chịu xoắn; nhánh trong chỉ chịu cắt | §9.5.4.3; R9.5.4.3 | 136 |
| 19 | `FS_dai_TV` | `(Ab/s) / Can_mot_nhanh` | §9.5.4.3 | 136 |
| 20 | `KT_dai_min_T` | `n_nhanh·Ab/s ≥ max(0,062·√f'c·bw/fyt_T; 0,35·bw/fyt_T)` | §9.6.4.2(a), (b) | 140 |
| 21 | `KT_s_T` | `s ≤ min(ph/8; 300 mm)` | §9.7.6.3.3 | 150 |

Cách viết ở bước 18: R9.5.4.3 cộng diện tích đai cắt (mọi nhánh) với 2 lần diện tích đai xoắn (một nhánh). Với n nhánh, mỗi nhánh nhận `Av_s_V/n` cho cắt; hai nhánh ngoài nhận thêm `At_s_req` cho xoắn. Khi `n_nhanh = 2` điều kiện bước 19 trùng với `Av/s ≥ Av_s_V + 2·At_s_req`.

### 3.5. Cốt dọc chịu xoắn

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 22 | `Al_req` | `Tu_tk·ph / (phi_T·2·Ao·fy_T·tan(theta))` | Suy từ (22.7.6.1b) | 427 |
| 23 | `Al_min` | Nhỏ hơn của (a) `0,42·√f'c·Acp/fy_T − At_s_req·ph·fyt_T/fy_T` và (b) `0,42·√f'c·Acp/fy_T − (0,175·bw/fyt_T)·ph·fyt_T/fy_T` | §9.6.4.3(a), (b) | 140 |
| 24 | `Al_can` | `max(Al_req; Al_min)` | §9.5.4.3, §9.6.4.3 | 136, 140 |
| 25 | `Al_prov` | `As_tren + As_duoi + As_ben − As_req_tren − As_req_duoi` (L14). `As_req_tren` lấy ở hàng M âm, `As_req_duoi` ở hàng M dương của cùng mặt cắt (phần 1 bước 26). Hàng có nhãn CẦN THÉP NÉN thì gắn nhãn **KHÔNG TÍNH ĐƯỢC Al** | §9.5.4.3 | 136 |
| 26 | `FS_Al` | `Al_prov / Al_can` | | |
| 27 | Cấu tạo cốt dọc | Khoảng cách thép dọc quanh chu vi ≤ 300 mm, có thanh ở mỗi góc, nằm trong đai (§9.7.5.1); đường kính thép dọc ≥ `max(0,042·s; 10 mm)` (§9.7.5.2). Bảng tính kiểm khoảng cách theo chiều cao `y1/(n_gia_moi_ben + 1)` và theo bề rộng ở lớp 1, đường kính nhỏ nhất của thép góc và thép giá | §9.7.5.1, §9.7.5.2 | 147 |

Kéo dài thép xoắn `(bt + d)` qua điểm không cần (§9.7.5.3, §9.7.6.3.2) và neo tại mép gối (§9.7.5.4) là yêu cầu bản vẽ, bảng tính không kiểm.

Kết luận hàng xoắn (khi `Can_xoan`): máy ghi nhãn ĐẠT khi `KT_tiet_dien_T`, `FS_dai_TV ≥ 1`, `KT_dai_min_T`, `KT_s_T`, `FS_Al ≥ 1`, bước 27 và ô đai kín đều đạt. Kỹ sư duyệt.

## 4. Lựa chọn phương pháp

Dùng L9, L12, L13, L14, L19 ở `B01_ACI_00_TongQuan.md` mục 4.

## 5. Kiểm tra

- **T1:** chưa có cách đơn giản riêng cho xoắn. Kiểm ngược: với thép đã chọn, `phi_T·Tn = phi_T·min(2·Ao·Ab·fyt_T/s; 2·Ao·Al_prov·fy_T/ph)` (θ = 45°) phải ≥ `Tu_tk` khi bước 19 và 26 đạt và `Av_s_V = 0`.
- **T2:** `TM_Xoan` hiện bước 1–27.
- **Ca kiểm:** một ca có xoắn `Tu > φTth`, đai 2 nhánh; một ca đai 4 nhánh để kiểm bước 18.

## 6. Giới hạn và việc chưa làm

- Tiết diện rỗng, dầm chữ T (cánh chịu xoắn).
- Giảm Al ở vùng nén theo §9.5.4.5.
- Phương án khác cho tiết diện `h/bt ≥ 3` (§9.5.4.6).

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 16/12/2026 | Đức | Bản đầu, chờ duyệt G0 |
| b2 | 17/12/2026 | Đức | Chuyển công thức sang bản hệ SI ACI 318M-19 (L1 = B) |
| b3 | 18/12/2026 | Đức | Bước 3: ghi cách xử lý khi lực kéo làm biểu thức dưới căn của k_N âm |
