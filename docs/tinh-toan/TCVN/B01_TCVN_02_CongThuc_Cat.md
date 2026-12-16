# B01 Dầm — Phần 2: công thức tính cắt theo TCVN 5574:2018

> Trạng thái: **đã chốt hướng** (mục 0). Ngày 27/11/2026.
> Nguồn: ảnh trang PDF `TCVN-5574-2018-v3`. Cột "Trang" là số in trên trang.
> Phạm vi: dầm chữ nhật, không ứng suất trước, không lực dọc (φn = 1), cốt đai vuông góc trục dầm. Vật liệu, hình học lấy từ phần 1 ([B01_TCVN_01_CongThuc_Uon.md](B01_TCVN_01_CongThuc_Uon.md)).

## 0. Đã chốt với kỹ sư (27/11/2026)

Nguyên tắc chung: **làm đúng chữ TCVN 5574:2018**, kể cả khi khác DCE.

| # | Nội dung | Quyết định |
|---|---|---|
| Q1 | Cách tính tiết diện nghiêng | Công thức (93)–(95), **có điều khoản gần gối 8.1.3.3.1** |
| Q2 | Khi `a < h0` | **Ghi đè của kỹ sư (khác chữ 8.1.3.3.1):** `Qsw1` nhân `max(a/h0; 0,75)`, như DCE. Lý do: nhân `a/h0` thì sát gối cốt đai gần như không được tính, không hợp lý. Cơ sở của 0,75: theo (91), `Qsw = 0,75·qsw·C` với `C ≥ h0`, nên `0,75·qsw·h0` là giá trị nhỏ nhất của phần đai theo cách tổng quát. Bảng tính gắn nhãn **CÓ GHI ĐÈ** ở mặt cắt có `a < 0,75h0` |
| Q3 | `a` | Đo **từ mép gối** đến tiết diện lấy Q (ý của điều khoản). Bề rộng gối lấy ở bước nhập nội lực |
| Q4 | Bước đai cấu tạo | Theo 10.3.4.3, 10.3.4.4 của TCVN 5574:2018 |
| Q5 | Bê tông B22.5 | Nội suy B20–B25 (giống phần uốn) |
| Q6 | Cách (89) tổng quát | Chỉ tính để tham khảo, cột ẩn |

## 1. Đầu vào mỗi mặt cắt

| Mã biến | Ý nghĩa | Nguồn |
|---|---|---|
| `Q` | Lực cắt lớn nhất trong vùng (Start, Mid, End), lấy trị tuyệt đối | Nội lực (bước nhập nội lực) |
| `b`, `h0` | Bề rộng, chiều cao làm việc | **Quan điểm DCE (anh Huy chốt 30/11/2026):** `h0 = h − c_trên − d_đai/2`, không phụ thuộc thép dọc. Phần tính uốn vẫn lấy a tới trọng tâm thép chịu kéo |
| `nw` | Số nhánh đai | Người nhập (mặc định theo bề rộng dầm, như bảng đai của DCE) |
| `dw` | Đường kính đai | Người nhập |
| `sw` | Bước đai | Người nhập |
| `Rsw` | Cường độ thép đai | `VL_Rsw` (Bảng 14) |
| `Rb`, `Rbt` | Cường độ bê tông | `VL_Rb`, `VL_Rbt` (đã nhân γb1, γb3) |

## 2. Công thức

| Mã biến | Ý nghĩa | Công thức | Điều | Trang |
|---|---|---|---|---|
| `Asw` | Diện tích tiết diện các nhánh đai | `nw·π·dw²/4` | | |
| `qsw` | Lực trong đai trên 1 mm dài | `Rsw·Asw / sw` | (92) | 72 |
| `Qbt_max` | Khả năng của dải nén giữa các vết nứt xiên | `0,3·Rb·b·h0` (φb1 = 0,3, φn = 1) | (88), 8.1.3.3.2 | 70, 73 |
| `KT_dai_nen` | Kiểm tra dải nén | `Q ≤ Qbt_max` | (88) | 70 |
| `qsw_min` | Điều kiện để kể cốt đai | `0,25·Rbt·b` | (96) | 72 |
| `a` | Khoảng cách từ mép gối đến tiết diện lấy Q | Từ vị trí Q trong nội lực trừ nửa bề rộng gối; `a ≥ 0` | 8.1.3.3.1 | 72 |
| `k_b` | Hệ số tăng Qb1 gần gối | `a < 2,5h0`: `2,5/(a/h0)`; ngược lại 1 | 8.1.3.3.1 | 72 |
| `k_sw` | Hệ số giảm Qsw1 gần gối | `a < h0`: `max(a/h0; 0,75)`; ngược lại 1 | 8.1.3.3.1 + ghi đè Q2 | 72 |
| `Qb1` | Lực cắt bê tông chịu | `min(k_b·0,5·Rbt·b·h0; 2,5·Rbt·b·h0)`. Khi `a = 0` lấy thẳng `2,5·Rbt·b·h0` | (94), 8.1.3.3.1 | 72 |
| `Qsw1` | Lực cắt cốt đai chịu | `k_sw·qsw·h0` nếu `qsw ≥ qsw_min`, ngược lại `0` | (95), (96), 8.1.3.3.1 | 72 |
| `Qu` | Khả năng chịu cắt tiết diện nghiêng | `Qb1 + Qsw1` | (93) | 72 |
| `KT_Q` | Kiểm tra cắt | `Q ≤ Qu` | (93) | 72 |
| `sw_max` | Bước đai lớn nhất được kể vào tính toán | `Rbt·b·h0² / Q` | (98) | 72 |
| `qsw_yc` | Lực đai cần | `max(0; (Q − Qb1)/(k_sw·h0))`; nếu `0 < qsw_yc < qsw_min` thì lấy `qsw_min` | Suy từ (93)–(96) | 72 |
| `sw_yc` | Bước đai theo tính toán | `Rsw·Asw / qsw_yc` (khi `qsw_yc = 0` thì không giới hạn) | Suy từ (92) | 72 |
| `sw_ct` | Bước đai cấu tạo | `Q > Qb1`: `min(0,5·h0; 300 mm)`. `Q ≤ Qb1` và `h ≥ 150`: `min(0,75·h0; 500 mm)`. Qb1 lấy đúng giá trị dùng trong kiểm tra (đã có hệ số gần gối) | 10.3.4.3 | 137 |
| `sw_ct_nen` | Bước đai giữ thép nén (khi có As' tính toán) | `min(15·d_nén; 500)`; `min(10·d_nén; 300)` nếu As' > 1,5 % | 10.3.4.4 | 137 |
| `sw_cho_phep` | Bước đai lớn nhất được đặt | `min(sw_yc; sw_max; sw_ct; sw_ct_nen)` | | |
| `KT_sw` | Kiểm tra bước đai | `sw ≤ sw_cho_phep` | | |
| `KT_dw` | Đường kính đai tối thiểu | `dw ≥ 6 mm` | 10.3.4.2 | 137 |
| `FS_Q` | Hệ số dư | `Qu / Q` | | |

Kết luận của mặt cắt là ĐẠT khi `KT_dai_nen`, `KT_Q`, `KT_sw`, `KT_dw` đều đạt. Máy chỉ ghi nhãn; kỹ sư duyệt.

## 3. Lựa chọn cách tính tiết diện nghiêng (cần anh chốt)

TCVN cho hai cách:

> Đã chốt (Q1, Q6): dùng A có điều khoản gần gối; B chỉ tham khảo.

**A. Cách đơn giản (93)–(95)** — mặc định. Không cần tìm tiết diện nghiêng nguy hiểm, chỉ cần Q tại mặt cắt. Công thức Excel thuần, dễ kiểm tay. Thường an toàn hơn cách B.

**B. Cách tổng quát (89)–(91):** `Q ≤ Qb + Qsw`, với `Qb = 1,5·Rbt·b·h0²/C` (kẹp trong `[0,5; 2,5]·Rbt·b·h0`) và `Qsw = 0,75·qsw·C`, `h0 ≤ C ≤ 2h0`. Khi Q coi như không đổi trên đoạn C, C nguy hiểm nhất là `C* = h0·√(2·Rbt·b / qsw)` kẹp trong `[h0; 2h0]`. Cách này cho khả năng chịu cắt cao hơn nhưng bỏ qua phần tải trọng nằm trong đoạn C. Đề xuất chỉ tính để tham khảo (cột ẩn).

Chưa làm (ghi để sau):

- Tiết diện nghiêng chịu mô men (8.1.3.4, tr. 73–74): liên quan neo thép dọc ở gối, kiểm khi làm phần neo và cắt thép.
- Đai theo yêu cầu kháng chấn: thuộc TCVN 9386-1:2025, không thuộc TCVN 5574:2018. DCE có ô "Cấu tạo động đất"; sẽ đọc tiêu chuẩn này khi làm phần đó.

## 4. Ví dụ kiểm tay

Ví dụ này **chưa kể điều khoản gần gối** (coi a ≥ 2,5h0, `k_b = k_sw = 1`); ví dụ có hệ số gần gối sẽ làm khi có bề rộng gối từ bước nhập nội lực.

Dầm DCE `B1-1`, mặt cắt Start: Q = 67,79 kN, b = 200, h0 = 454 mm, B22.5 nội suy (Rb = 13,0; Rbt = 0,975 MPa), đai 2 nhánh Ø8 bước 100, CB240-T (Rsw = 170 MPa).

| Bước | Kết quả |
|---|---|
| Asw = 2·π·8²/4 | 100,5 mm² |
| qsw = 170·100,5/100 | 170,9 N/mm ≥ qsw_min = 48,8 → kể đai |
| Qbt_max = 0,3·13·200·454 | 354,1 kN ≥ 67,79 → đạt |
| Qb1 = 0,5·0,975·200·454 | 44,27 kN |
| Qsw1 = 170,9·454 | 77,59 kN |
| **Qu = Qb1 + Qsw1 (cách A)** | **121,85 kN** ≥ 67,79 → đạt, FS = 1,80 |
| Cách B (tham khảo): C* = 686 mm, Qb = Qsw = 87,91 kN | 175,81 kN |
| sw_max = 0,975·200·454²/67 794 | 593 mm |
| sw_yc = 170·100,5/((67 794 − 44 265)/454) | 330 mm |
| sw_ct (Q > Qb1) = min(0,5·454; 300) | 227 mm |
| sw cho phép = min(330; 593; 227) | **227 mm** ≥ 100 → đạt |

## 5. Cách DCE tính cắt (suy ra từ 24 mặt cắt) và khác biệt

> **Sửa:** bản trước của mục này kết luận DCE tính cao hơn khoảng 60 %. **Kết luận đó sai**, đã rút lại. Thay số cho cả 24 mặt cắt của file DCE thì thấy DCE dùng cách A (93) **có áp dụng điều khoản gần gối 8.1.3.3.1** (tr. 72).

Điều khoản gần gối (8.1.3.3.1, tr. 72): khi tiết diện lấy Q1 cách gối một đoạn `a`:

- `a < 2,5h0`: nhân `Qb1` với `2,5/(a/h0)`, nhưng `Qb1 ≤ 2,5·Rbt·b·h0`;
- `a < h0`: nhân `Qsw1` với `a/h0`.

DCE lấy `a` = cột "a0" của sheet `TinhDam` (khoảng cách từ gối đến vị trí có Q, đọc từ ETABS). Với Rbt = 1,0; h0 = 466; đai Ø8, Rsw = 170:

| Mặt cắt DCE | a0 (mm) | Qb1 DCE | Kiểm bằng tay | Qsw1 DCE | Kiểm bằng tay | Nhận xét |
|---|---|---|---|---|---|---|
| Mid, a0 ≥ 2,5h0 (hàng 15) | 1 500 | 46,6 | `0,5·Rbt·b·h0` = 46,6 | 39,8 (s200) | `qsw·h0` = 39,8 | Đúng (93) thuần |
| Mid (hàng 9) | 1 038 | 52,3 | 46,6 × 2,5/(1038/466) = 52,3 | 39,8 | a ≥ h0 nên không giảm | Đúng điều khoản |
| Mid (hàng 12) | 500 | 108,6 | 46,6 × 2,5/(500/466) = 108,6 | 79,6 (s100) | a ≥ h0 | Đúng điều khoản |
| Start/End (hàng 8) | 0 | 233,0 | cận trên `2,5·Rbt·b·h0` = 233,0 | 59,7 | Theo điều khoản: `qsw·h0·a/h0` = **0** | **Lệch:** DCE lấy `0,75·qsw·h0` |

Vậy:

1. Ở đa số mặt cắt, DCE **đúng TCVN 5574:2018**. DCE cho khả năng chịu cắt cao hơn cách A của CC1 vì có tận dụng điều khoản gần gối, còn bản nháp CC1 thì không.
2. Chỗ duy nhất lệch chữ tiêu chuẩn là khi `a < h0`. Ví dụ a0 = 0: tiêu chuẩn cho Qsw1 = 0, nên Qu = 233 kN; DCE cộng thêm 59,7, ra 292,7 kN (**cao hơn khoảng 26 %**, chỉ ở mặt cắt sát gối). Hệ số 0,75 không có trong 8.1.3.3.1; có thể DCE giữ `a/h0 ≥ 0,75`, hoặc lấy φsw = 0,75 của công thức (91). Chưa chắc.
3. DCE lấy h0 cho phần cắt là h − 34 (466 mm), khác h0 = 454 của phần uốn. Chênh lệch nhỏ.
4. Bước đai cấu tạo DCE 240 mm khớp quy định cũ `min(150; h/2)` / `min(500; h/3)`. TCVN 5574:2018 10.3.4.3 cho `min(0,5h0; 300)` = 227 mm.

**Đã chốt (Q1–Q3):** CC1 dùng cách A có điều khoản gần gối, khi `a < h0` nhân `Qsw1` với `max(a/h0; 0,75)` như DCE (ghi đè có lý do), `a` đo từ mép gối. Phần cắt CC1 vì vậy sẽ khớp DCE, trừ chênh do h0 (454 so với 466), Rbt nội suy (0,975 so với 1,0) và bước đai cấu tạo (227 so với 240 mm).

## 6. Cột trong bảng tính

Cột hiện: Q, nw, dw, sw, Qu, sw cho phép, FS_Q, kết luận. Cột ẩn (nhóm "Tính cắt"): Asw, qsw, qsw_min, Qbt_max, Qb1, Qsw1, sw_max, qsw_yc, sw_yc, sw_ct, sw_ct_nen, và các cột của cách B.
