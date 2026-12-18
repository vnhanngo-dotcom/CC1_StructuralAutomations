# C01 Cột, vách BTCT — Phần 3: cắt hai phương, ngưỡng xoắn (ACI 318-19)

> Trạng thái: **Nháp, chờ duyệt G0**. Người lập: Đức, ngày 17/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/C01_ACI_RCColumnWall.xlsx` (số 2201), bản b1.
> Lựa chọn L16–L21: `C01_ACI_00_TongQuan.md` mục 4. Công thức Vc, Vs giống B01 (`B01_ACI_02_Cat.md`), khác ở d, ρw, Nu và tương tác hai phương. Cột "Trang" là số trang file PDF.

## 1. Phạm vi

- Cắt V2, V3 của từng tổ hợp, Vu lấy trị tuyệt đối lớn hơn ở hai đầu đoạn cột; cốt đai thường vuông góc trục cột.
- Vách: chỉ cắt **ngoài mặt phẳng** (V2 hoặc V3 theo phương t2, §11.5.5.1 dẫn về §22.5). Cắt trong mặt phẳng vách theo §11.5.4 làm ở C02.

## 2. Ký hiệu và đơn vị

| Ký hiệu | Phương 2 (V2) | Phương 3 (V3) | Đơn vị |
|---|---|---|---|
| `h` (chiều cao theo phương cắt) | t3 | t2 | mm |
| `bw` | t2 | t3 | mm |
| `n_nhanh` | Số nhánh đai song song trục 2 | Số nhánh đai song song trục 3 | — |
| Tròn | `bw = D`, `h = D`, 2 nhánh | như phương 2 | |

`Av = n_nhanh·π·dw²/4`; `s` bước đai; `Nu = Pu` cùng tổ hợp (nén dương, kéo âm).

## 3. Các bước tính (mỗi tổ hợp, mỗi phương)

| Bước | Đại lượng | Công thức (N, mm, MPa) | Điều khoản | Trang |
|---|---|---|---|---|
| 1 | `fyt_tinh` | `min(fyt; 420)` | §22.5.3.3, Bảng 20.2.2.4(a) | 405, 378 |
| 2 | `d` | `0,8·h` (L17) | §22.5.2.2(a) | 405 |
| 3 | `Av_min_s` | `max(0,062·√f'c·bw/fyt_tinh; 0,35·bw/fyt_tinh)` | §10.6.2.2(a), (b) | 160 |
| 4 | `du_Avmin` | `Av/s ≥ Av_min_s` | | |
| 5 | `sqrt_fc` | `min(√f'c; 8,3)` cho mọi trường hợp: ngoại lệ §22.5.3.2 chỉ dành cho dầm, sàn sườn có cốt đai tối thiểu, không áp cho cột. Chỉ có tác dụng khi f'c > 69 MPa | §22.5.3.1, §22.5.3.2 | 405 |
| 6 | `rho_w` | `0,5·Ast/(bw·d)` (L18) | Bảng 22.5.5.1 | 406 |
| 7 | `N_hang` | `min(Nu/(6·Ag); 0,05·f'c)`, Nu có dấu (L16) | Bảng 22.5.5.1, §22.5.5.1.2 | 406–407 |
| 8 | `lambda_s` | `min(1; √(2/(1 + 0,004·d)))` | (22.5.5.1.3) | 407 |
| 9 | `Vc` | Bước 4 đạt: lớn hơn của `(0,17·sqrt_fc + N_hang)·bw·d` và `(0,66·rho_w^(1/3)·sqrt_fc + N_hang)·bw·d` (L19). Không đạt: `(0,66·lambda_s·rho_w^(1/3)·sqrt_fc + N_hang)·bw·d`. Sau đó `Vc = min(max(Vc; 0); 0,42·sqrt_fc·bw·d)` | Bảng 22.5.5.1(a)–(c), §22.5.5.1.1 | 406–407 |
| 10 | `Vs` | `Av·fyt_tinh·d/s` | (22.5.8.5.3) | 412 |
| 11 | `phiVn` | `0,75·(Vc + Vs)` | §22.5.1.1, Bảng 21.2.1(b) | 403, 393 |
| 12 | `ti_so_V` | `Vu/phiVn` (tương đương `vu/φvn` của §22.5.1.10 vì cùng `bw·d`) | §10.5.1.1(c) | 159 |
| 13 | `KT_tiet_dien` | `Vu ≤ 0,75·(Vc + 0,66·√f'c·bw·d)` | (22.5.1.2) | 404 |
| 14 | `KT_Avmin` | Cần Av,min khi `Vu > 0,5·0,75·Vc`; khi cần thì bước 4 phải đạt | §10.6.2.1 | 160 |
| 15 | `s_max_cat` | `Vs_req = max(0; Vu/0,75 − Vc)`. `Vs_req ≤ 0,33·√f'c·bw·d`: `min(d/2; 600)`; lớn hơn: `min(d/4; 300)` | Bảng 10.7.6.5.2 | 165 |

**Tương tác hai phương (L20 = A):**

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 16 | `KT_Cat2P` | Nếu `ti_so_V2 ≤ 0,5` hoặc `ti_so_V3 ≤ 0,5`: bỏ tương tác, mỗi phương `≤ 1`. Ngược lại: `ti_so_V2 + ti_so_V3 ≤ 1,5` và mỗi phương `≤ 1` | (22.5.1.10a, b), (22.5.1.11) | 404–405 |

**Ngưỡng xoắn (L21 = A):**

| Bước | Đại lượng | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 17 | `Tth` | `0,083·√f'c·(Acp²/pcp)·√(1 + Nu/(0,33·Acp·√f'c))`; `Acp = Ag`, `pcp` chu vi ngoài | Bảng 22.7.4.1(a) | 426 |
| 18 | `KT_Xoan` | `Tu > 0` và `Tu ≥ 0,75·Tth` (lực kéo lớn làm căn bậc hai âm thì Tth = 0): nhãn **CẦN XÉT XOẮN** (ngoài phạm vi C01) | §10.5.4.1 | 159 |

Kết luận cắt của tổ hợp (`KT_Cat`): nhãn ĐẠT khi bước 13, 14, 16 đạt, `s ≤ s_max_cat` mỗi phương và `s ≤ s_dai_max` (phần 4 bước 6; vách không cần đai thì bỏ điều kiện này). Vách: không tính phương 2 (V2 trong mặt phẳng), bước 16 chỉ còn `ti_so_V3 ≤ 1`. Kỹ sư duyệt.

## 4. Lựa chọn phương pháp

Dùng L16–L21. Khác B01: dùng Nu cả nén (L16) vì Vu và Nu cùng tổ hợp; d = 0,8h (L17).

## 5. Kiểm tra

- **T1:** `φVn1 = 0,75·(0,17·√f'c·bw·d + Av·fyt·d/s)` từng phương, khoảng T3/T1 0,80–1,30 (tạm).
- **T2:** `TM_Cat` hiện bước 1–18 cho một tổ hợp.
- **Ca kiểm G2:** cắt hai phương có `ti_so > 0,5` cả hai phương; cột chịu kéo (N_hang âm, Vc giảm, có thể về 0).
- **Ca kiểm nháp và tính tay** (18/12/2026): CK02 (tương tác hai phương, tỉ số 0,572 và 0,568), CK04 và CK06 U3 (lực kéo làm giảm Vc; CK06 U3 Tth = 0 nhưng Tu = 0 nên không gắn nhãn xoắn), CK06 U2 (lực nén bị chặn ở 0,05f'c), CK04 (nhãn CẦN XÉT XOẮN), CK09 U2 (kéo 1 100 kN làm Vc = 0 cả hai phương; phương 3 vượt giới hạn tiết diện bước 13, thiếu Av,min, s > s_max_cat; tỉ số V3 = 16,6), CK10 (vách: bỏ V2). Tính tay trong `C01_ACI_06_TinhTay_TuKiem.pdf`.

## 6. Giới hạn và việc chưa làm

- Cắt trong mặt phẳng vách (§11.5.4), cốt đai xoắn ốc, tiết diện rỗng.
- Thiết kế xoắn theo chương 9.

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 17/12/2026 | Đức | Bản đầu (D-05), chờ duyệt G0 |
| b1 | 18/12/2026 | Đức | Rà soát lần 2: bước 5 chặn √f'c ≤ 8,3 cho mọi trường hợp (bản trước chỉ chặn khi thiếu Av,min, sai với §22.5.3.2 vì cột không thuộc ngoại lệ) |
| b1 | 18/12/2026 | Đức | Bước 18 thêm điều kiện `Tu > 0` (lỗi tìm ra khi làm ca CK06); kết luận cắt ghi đủ điều kiện, vách bỏ V2; mục 5 thêm ca kiểm nháp CK09, CK10 |
