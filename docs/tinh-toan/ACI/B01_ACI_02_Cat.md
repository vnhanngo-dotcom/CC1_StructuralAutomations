# B01 Dầm BTCT — Phần 2: cắt (ACI 318-19)

> Trạng thái: **Chờ duyệt G0**. Người lập: Đức, ngày 16/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/B01_ACI_RCBeam.xlsx` (số 1201), bản b1.
> Phạm vi, đơn vị, lựa chọn phương pháp: `B01_ACI_00_TongQuan.md`. Vật liệu, hình học: phần 1. Cột "Trang" là số trang file PDF.

## 1. Phạm vi

- Cắt một phương V2, đai đứng (thanh đai, cốt đai kín) vuông góc với trục dầm (§22.5.8.5.1(a)). Không dùng cốt xiên, thép uốn xiên.
- Mỗi mặt cắt Start, Mid, End **một hàng** cắt, Vu là trị tuyệt đối lớn nhất của V2 trong vùng (L6: tại mép gối, không giảm về d).
- Khi dầm có xoắn `Tu ≥ φTth`, cốt đai kiểm chung cắt và xoắn ở phần 3; phần này vẫn tính Vc, Vs, Av/s yêu cầu cho cắt.

## 2. Ký hiệu và đơn vị

| Ký hiệu | Ý nghĩa | Đơn vị nhập | Đơn vị trong công thức |
|---|---|---|---|
| `Vu` | Lực cắt tính toán, trị tuyệt đối | kN | N |
| `Nu` | Lực dọc tính toán theo dấu ACI (dương là nén): `Nu = −P_ETABS` | kN | N |
| `bw` | Bề rộng bụng, lấy bằng b | mm | mm |
| `d` | `min(d_tren, d_duoi)`: nhỏ hơn của hai chiều cao làm việc ứng với thép trên kéo và thép dưới kéo (phần 1 bước 7) | mm | mm |
| `n_nhanh`, `dw`, `s` | Số nhánh đai, đường kính đai, bước đai | —, mm, mm | —, mm, mm |
| `Av` | `n_nhanh·π·dw²/4` (§22.5.8.5.5) | mm² | mm² |

## 3. Các bước tính

| Bước | Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang |
|---|---|---|---|---|
| 1 | `fyt_tinh` | `min(fyt; 420)` (MPa); vượt thì gắn nhãn (L19) | §22.5.3.3, Bảng 20.2.2.4(a) cắt, đai | 405, 378 |
| 2 | `lambda` | 1,0 (bê tông nặng thường) | §22.5.1.5, §19.2.4 | 404 |
| 3 | `Av_min_s` | `max(0,062·√f'c·bw/fyt_tinh; 0,35·bw/fyt_tinh)` | Bảng 9.6.3.4(a), (b) | 140 |
| 4 | `KT_Avmin` | Có đủ Av,min khi `Av/s ≥ Av_min_s` | §9.6.3.4 | 140 |
| 5 | `sqrt_fc` | `√f'c`; nếu bước 4 **không** đạt thì lấy `min(√f'c; 8,3)` (MPa) | §22.5.3.1, §22.5.3.2 | 405 |
| 6 | `rho_w` | `min(As_tren; As_duoi)/(bw·d)` (L8) | Bảng 22.5.5.1 | 406 |
| 7 | `Nu_tinh` | `min(Nu; 0)`: chỉ giữ lực kéo (L9). `Nu_tinh/(6·Ag) ≤ 0,05·f'c` | Bảng 22.5.5.1 chú thích 1; §22.5.5.1.2 | 406–407 |
| 8 | `lambda_s` | `min(1; √(2/(1 + 0,004·d)))`, d tính bằng mm | (22.5.5.1.3) | 407 |
| 9 | `Vc_a` | `[0,17·lambda·sqrt_fc + Nu_tinh/(6·Ag)]·bw·d` | Bảng 22.5.5.1(a) | 406 |
| 10 | `Vc_b` | `[0,66·lambda·rho_w^(1/3)·sqrt_fc + Nu_tinh/(6·Ag)]·bw·d` | Bảng 22.5.5.1(b) | 406 |
| 11 | `Vc_c` | `[0,66·lambda_s·lambda·rho_w^(1/3)·sqrt_fc + Nu_tinh/(6·Ag)]·bw·d` | Bảng 22.5.5.1(c) | 406 |
| 12 | `Vc` | Bước 4 đạt: `max(Vc_a; Vc_b)` (L7). Không đạt: `Vc_c`. Sau đó `Vc = min(max(Vc; 0); 0,42·lambda·sqrt_fc·bw·d)` | Bảng 22.5.5.1, chú thích 2; §22.5.5.1.1 | 406–407 |
| 13 | `Vs` | `Av·fyt_tinh·d/s` | (22.5.8.5.3) | 412 |
| 14 | `phi_V` | 0,75 | Bảng 21.2.1(b) | 393 |
| 15 | `phiVn` | `phi_V·(Vc + Vs)` | §22.5.1.1, §9.5.1.1(b) | 403, 135 |
| 16 | `FS_V` | `phiVn / Vu`. `Vu = 0`: hiện "—" | §9.5.1.1 | 135 |
| 17 | `KT_tiet_dien` | `Vu ≤ phi_V·(Vc + 0,66·√f'c·bw·d)` | (22.5.1.2) | 404 |
| 18 | `Can_Avmin` | Cần Av,min khi `Vu > 0,083·phi_V·lambda·√f'c·bw·d` (không áp dụng ngoại lệ Bảng 9.6.3.1, L10) | §9.6.3.1 | 138 |
| 19 | `Vs_req` | `max(0; Vu/phi_V − Vc)` | (22.5.8.1) | 411 |
| 20 | `Av_s_req` | `max(Vs_req/(fyt_tinh·d); Av_min_s nếu bước 18 cần)` (tham khảo) | (22.5.8.1), (22.5.8.5.3) | 411–412 |
| 21 | `s_max_doc` | `Vs_req ≤ 0,33·√f'c·bw·d`: `min(d/2; 600 mm)`; lớn hơn: `min(d/4; 300 mm)` | Bảng 9.7.6.2.2 | 149 |
| 22 | `s_ngang` | Khoảng cách nhánh đai theo bề rộng: `(b − 2·c_ben − dw)/(n_nhanh − 1)` | | |
| 23 | `s_max_ngang` | `Vs_req ≤ 0,33·√f'c·bw·d`: `min(d; 600 mm)`; lớn hơn: `min(d/2; 300 mm)` | Bảng 9.7.6.2.2 | 149 |
| 24 | `KT_s` | `s ≤ s_max_doc` và `s_ngang ≤ s_max_ngang` | §9.7.6.2.2 | 149 |

Ghi chú bước 12: khi Av ≥ Av,min tiêu chuẩn cho dùng (a) hoặc (b) (Bảng 22.5.5.1 ghi "Either of"); bảng tính lấy lớn hơn theo L7, chờ Nhân chốt. Nếu Nhân chọn (a), bước 10 bỏ, bước 12 lấy `Vc_a`.

Kết luận hàng cắt: máy ghi nhãn ĐẠT khi `FS_V ≥ 1`, `KT_tiet_dien`, `KT_s` đạt, và `KT_Avmin` đạt ở hàng mà bước 18 yêu cầu. Kỹ sư duyệt.

## 4. Lựa chọn phương pháp

Dùng L6, L7, L8, L9, L10, L19 ở `B01_ACI_00_TongQuan.md` mục 4.

## 5. Kiểm tra

- **T1:** `φVn1 = 0,75·(0,17·√f'c·bw·d + Av·fyt·d/s)` (phần 0 mục 5).
- **T2:** `TM_Cat` hiện bước 1–24.
- **Ca kiểm:** lực cắt lớn, đai dày (`Vs_req > 0,33·√f'c·bw·d`, bước 21 lấy d/4); `Av < Av,min` với d lớn để `lambda_s < 1`.

## 6. Giới hạn và việc chưa làm

- Không tính cắt hai phương (V3), cốt xiên, thép uốn xiên.
- Không giảm Vu về mặt cắt cách mép gối d.
- Lực nén làm tăng Vc không được kể (L9).

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 16/12/2026 | Đức | Bản đầu, chờ duyệt G0 |
| b2 | 17/12/2026 | Đức | Chuyển công thức sang bản hệ SI ACI 318M-19 (L1 = B) |
| b3 | 18/12/2026 | Đức | Bước 15: sửa trang §22.5.1.1 thành 403 |
