# B01 Dầm BTCT — Phần 5: cấu tạo và phân bố cốt thép (ACI 318-19)

> Trạng thái: **Chờ duyệt G0**. Người lập: Đức, ngày 16/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/B01_ACI_RCBeam.xlsx` (số 1201), bản b1.
> Phạm vi, đơn vị, lựa chọn phương pháp: `B01_ACI_00_TongQuan.md`. Hình học lớp thép: phần 1. Cột "Trang" là số trang file PDF.

## 1. Phạm vi

Kiểm bố trí thép trên mặt cắt đã nhập: lớp bảo vệ, khoảng hở, phân bố thép chống nứt, thép giá, đai giữ thép nén, khoảng cách giằng ngang. Không kiểm neo, nối, cắt thép.

## 2. Ký hiệu và đơn vị

| Ký hiệu | Ý nghĩa | Đơn vị nhập | Đơn vị trong công thức |
|---|---|---|---|
| `Moi_truong` | Điều kiện tiếp xúc: "Không tiếp xúc thời tiết, đất" / "Tiếp xúc thời tiết, đất" / "Đổ trực tiếp lên đất" | — | — |
| `d_agg` | Cỡ cốt liệu lớn nhất | mm | in |
| `n1`, `d1` | Số thanh, đường kính lớp thép ngoài cùng phía kéo | —, mm | —, in |
| `n_gia`, `d_gia` | Số thanh thép giá mỗi bên, đường kính | —, mm | —, in |
| `L_giang` | Khoảng cách giằng ngang mép nén; mặc định bằng L | m | in |

Cỡ thép No. X so theo đường kính danh nghĩa (L18): No. 3 = 9,5 mm; No. 4 = 12,7 mm; No. 5 = 15,9 mm; No. 6 = 19,1 mm; No. 10 = 32,3 mm; No. 11 = 35,8 mm. Thanh hệ mét có đường kính ≤ đường kính No. X thì xếp vào nhóm "No. X trở xuống".

## 3. Các bước tính

### 3.1. Lớp bê tông bảo vệ

| Bước | Kiểm | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 1 | `cover_dai` | Lớp bảo vệ yêu cầu tới đai: không tiếp xúc 1,5 in; tiếp xúc thời tiết, đất 1,5 in khi đai ≤ No. 5, 2 in khi đai ≥ No. 6; đổ lên đất 3 in | Bảng 20.5.1.3.1 | 384 |
| 2 | `cover_doc` | Lớp bảo vệ yêu cầu tới thép dọc: như bước 1 theo cỡ thép dọc | Bảng 20.5.1.3.1 | 384 |
| 3 | `KT_cover` | Mỗi mặt (trên, dưới, bên): `c ≥ cover_dai` và `c + dw ≥ cover_doc` | §9.7.1.1, §20.5.1.3.1 | 141, 384 |

### 3.2. Khoảng hở thép dọc

| Bước | Kiểm | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 4 | `s_ho_lop` | Khoảng hở giữa hai thanh trong lớp i: `(b − 2·c_ben − 2·dw − ni·di)/(ni − 1)` | | |
| 5 | `KT_s_ho` | `s_ho_lop ≥ max(1 in; di; (4/3)·d_agg)` | §25.2.1, §9.7.2.1 | 469, 141 |
| 6 | `KT_s_lop` | `s_lop ≥ 1 in`. Thanh lớp trên đặt thẳng trên thanh lớp dưới (yêu cầu bản vẽ, không kiểm) | §25.2.2 | 469 |

### 3.3. Phân bố thép chống nứt

Kiểm cho phía kéo của mỗi hàng uốn có `|Mu| > 0` (thép trên ở hàng M âm, thép dưới ở hàng M dương).

| Bước | Kiểm | Công thức (psi, in) | Điều khoản | Trang |
|---|---|---|---|---|
| 7 | `fs` | `(2/3)·fy` (L17) | §24.3.2.1 | 463 |
| 8 | `cc` | Khoảng cách từ mép kéo tới mặt thép dọc lớp 1: `c + dw` | §24.3.2 | 462 |
| 9 | `s_max_nut` | `min(15·(40 000/fs) − 2,5·cc; 12·(40 000/fs))` | Bảng 24.3.2, thép thanh | 462 |
| 10 | `s_lop1` | Khoảng cách tim hai thanh lớp 1: `(b − 2·c_ben − 2·dw − d1)/(n1 − 1)` | | |
| 11 | `KT_nut` | `n1 ≥ 2`: `s_lop1 ≤ s_max_nut`. `n1 = 1`: bề rộng mặt kéo `b ≤ s_max_nut` | §24.3.2, §24.3.3, §9.7.2.2 | 462–463, 141 |

### 3.4. Thép giá (skin reinforcement)

| Bước | Kiểm | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 12 | `Can_gia` | Có khi `h > 36 in` (914,4 mm) | §9.7.2.3 | 141 |
| 13 | `s_gia` | Khoảng cách tim thép giá theo chiều cao trong vùng `h/2` từ mép kéo | | |
| 14 | `KT_gia` | Khi `Can_gia`: có thép giá hai bên, `s_gia ≤ s_max_nut` tính lại ở bước 9 với `cc` = khoảng cách từ mặt bên tới mặt thép giá (`c_ben + dw`) | §9.7.2.3, Bảng 24.3.2 | 141, 462 |

Thép giá chưa tính vào φMn (phần 1 mục 6). Khi có xoắn, thép giá được tính vào `As_ben` của phần 3 bước 25.

### 3.5. Đai giữ thép nén

Áp dụng ở hàng uốn có thép nén được tính vào Mn (phần 1: `As' > 0` và không rơi vào bước 14).

| Bước | Kiểm | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 15 | `KT_co_dai_nen` | `dw ≥ No. 3` khi thép dọc ≤ No. 10; `dw ≥ No. 4` khi thép dọc ≥ No. 11 (L18) | §9.7.6.4.2 | 150 |
| 16 | `KT_s_dai_nen` | `s ≤ min(16·d_doc_nen; 48·dw; min(b, h))` | §9.7.6.4.3 | 150 |
| 17 | Đai kín | Thép nén cần đai kín hoặc đai vòng (§9.7.6.4.1). Bảng tính dùng chung ô "Đai kín" của phần 3 | §9.7.6.4.1 | 150 |

Yêu cầu mỗi thanh góc và thanh xen kẽ nằm ở góc đai, thanh không được giữ cách thanh được giữ ≤ 6 in (§9.7.6.4.4) là yêu cầu bản vẽ, bảng tính không kiểm.

### 3.6. Giằng ngang

| Bước | Kiểm | Công thức | Điều khoản | Trang |
|---|---|---|---|---|
| 18 | `KT_giang` | `L_giang ≤ 50·b` (b là bề rộng nhỏ nhất của mặt nén) | §9.2.3.1(a) | 129 |

Kết luận hàng cấu tạo: máy ghi nhãn ĐẠT khi mọi bước kiểm áp dụng đều đạt. Kỹ sư duyệt.

## 4. Lựa chọn phương pháp

Dùng L17, L18 ở `B01_ACI_00_TongQuan.md` mục 4.

## 5. Kiểm tra

- **T2:** `TM_Uon` hiện thêm bước 7–11 của hàng được chọn.
- **Ca kiểm:** một ca `h > 36 in` có thép giá; một ca `n1 = 1`.

## 6. Giới hạn và việc chưa làm

- Neo, nối, móc tiêu chuẩn, thép bó (§25.4, §25.5, §25.3, §25.6).
- Yêu cầu §9.7.1.4 (`fy ≥ 80 000 psi`, Ktr ≥ 0,5db) thuộc chiều dài neo, nối.
- Thép toàn vẹn kết cấu (§9.7.7).

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 16/12/2026 | Đức | Bản đầu, chờ duyệt G0 |
