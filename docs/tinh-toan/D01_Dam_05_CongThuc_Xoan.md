# D01 Dầm — Phần 5: công thức tính xoắn theo TCVN 5574:2018

> Trạng thái: **đã chốt** (anh Huy đồng ý X1–X5 ngày 27/11/2026, mục 4).
> Nguồn: ảnh trang PDF `TCVN-5574-2018-v3`, điều 8.1.4 (tr. 75–80). Cột "Trang" là số in trên trang.
> Phạm vi: dầm chữ nhật, cốt đai kín vuông góc trục dầm, cách tính đơn giản (111)–(113) theo tiết diện thẳng góc, không xét tiết diện không gian tổng quát (103)–(110). Mu từ phần 1, khả năng chịu cắt (93) từ phần 2.

## 1. Đầu vào mỗi mặt cắt (Start, Mid, End)

| Mã biến | Ý nghĩa | Nguồn |
|---|---|---|
| `T` | Mô men xoắn lớn nhất trong vùng | Nội lực |
| `M_T`, `Q_T` | Mô men uốn và lực cắt **đồng thời** với T | Nội lực (như cột Mtu, Qtu của DCE) |
| `b`, `h` | Cạnh nhỏ, cạnh lớn tiết diện | Danh sách dầm |
| `dw`, `sw` | Đường kính, bước cốt đai | Phần 2 |
| `As_duoi`, `As_tren` | Thép dọc biên dưới, biên trên | Phần 1 |
| `As_ben` | Thép dọc gần một mặt bên: 1 thanh góc trên + 1 thanh góc dưới + thép giá ở mặt bên đó | Phần 1 (xem X2) |

## 2. Công thức

| Mã biến | Ý nghĩa | Công thức | Điều | Trang |
|---|---|---|---|---|
| `T_bt` | Khả năng của bê tông giữa các tiết diện không gian | `0,1·Rb·b²·h` | (102) | 75 |
| `qsw1` | Lực trong **một nhánh** đai nằm ở biên đang xét, trên 1 mm dài | `Rsw·(π·dw²/4) / sw` | (107) | 77 |
| `delta` | Hệ số tỷ lệ cạnh | `Z1/(2·Z2 + Z1)` | (109) | 77 |
| `r` | Tỷ số cốt thép | `qsw1·Z1 / (Rs·As1)`; nếu `r < 0,5` thì chỉ kể `As1 = qsw1·Z1/(0,5·Rs)`; nếu `r > 1,5` thì chỉ kể `qsw1 = 1,5·Rs·As1/Z1` | 8.1.4.2.2 | 77–78 |
| `Tsw1` | Phần đai chịu | `qsw1·delta·Z1·Z2` | (112) | 77 |
| `Ts1` | Phần thép dọc chịu | `0,5·Rs·As1·Z2` | (113) | 78 |
| `T1` | Biên chịu kéo là cạnh **trên hoặc dưới**: `Z1 = b`, `Z2 = h`, `As1 = As_tren` hoặc `As_duoi` theo dấu M_T | `Tsw1 + Ts1` | (111) | 77 |
| `T2` | Biên chịu kéo là **cạnh bên**: `Z1 = h`, `Z2 = b`, `As1 = As_ben` | `Tsw1 + Ts1` | (111) | 77 |
| `Mu` | Khả năng chịu uốn của tiết diện theo dấu M_T | Phần 1 (34)/(39) | 8.1.2.3.2 | 57 |
| `Tm` | Xoắn + uốn | `T1·√(1 − (M_T/Mu)²)` | (114) | 78 |
| `Q0` | Khả năng chịu cắt tiết diện nghiêng | Vế phải (93) như phần 2 (có điều khoản gần gối và hệ số 0,75), **tính tại tiết diện có T lớn nhất**: a0 lấy ở dòng T của LocNoiLuc (cột 41/47/53, như DCE), không dùng [Q] của phần cắt. Bản 11 trở về trước dùng nhầm [Q]; sửa ở bản 12 (30/11/2026) | (93), 8.1.4.4.2 | 72, 79 |
| `TQ` | Xoắn + cắt (tiết diện không gian) | `T2·(1 − Q_T/Q0)` | (115), 8.1.4.4.2 | 79 |
| `TQ_bt` | Xoắn + cắt (bê tông giữa các tiết diện không gian) | `T_bt·(1 − Q_T/(0,3·Rb·b·h0))` | (115), 8.1.4.4.1 | 79 |
| `KT_xoan` | Kiểm tra | `T ≤ T_bt`, `T ≤ Tm`, `T ≤ TQ`, `T ≤ TQ_bt` | | |

Cấu tạo: cốt đai phải **kín** khi có xoắn (10.3.4.6, tr. 137).

## 3. Cách DCE tính (đọc từ sheet thuyết minh, kiểm khớp)

Thay số dầm B1-1 trong sheet `TM_CT_TCVN` (b×h = 200×500, 2T16 trên và dưới, a = 48, đai Ø10 a100, Rsw = 280, Rs = 350, Rb = 13):

| Đại lượng | DCE | Công thức mục 2 |
|---|---|---|
| (102) | 26 kN·m | 26,000 |
| T1 (sơ đồ b×h) | 25,6563400043 | **25,6563400043** (r = 0,31 < 0,5 → giảm As1) |
| T2 (sơ đồ cạnh bên) | hiện "26" (làm tròn) | 26,2916 |
| Mu (thép trên kéo) | 59,8066309794 | 59,8066309794 |
| [Tm] tại 3 điểm 0,2 / 0,6 / 1,0 m | 24,72912244 / 25,58274386 / 23,67570773 | **trùng 10 chữ số** |
| [TQ] tại 3 điểm | 22,60853657 / 22,21431363 / 22,19223112 | **trùng 10 chữ số** |

Vậy DCE dùng đúng (111)–(115): Z1, Z2 là cạnh tiết diện b, h; một nhánh đai (DCE ghi "Tsw tính với nhánh đai n = 1"); giảm cốt thép khi tỷ số ngoài [0,5; 1,5]; Tm dùng T1 và Mu; TQ dùng T2 và Q0 là khả năng chịu cắt (93) tại cùng điểm.

## 4. Các điểm đã chốt (27/11/2026)

| # | Nội dung | Quyết định |
|---|---|---|
| X1 | Cách tính | Như DCE (mục 3), vì DCE đã đúng (111)–(115) |
| X2 | `As_ben` (thép gần mặt bên) | 1 thanh góc trên + 1 thanh góc dưới + thép giá ở mặt bên đó. Dầm mẫu DCE đối xứng 2T16 nên chưa xác định được DCE lấy thế nào |
| X3 | Kiểm tra 8.1.4.4.1 (bê tông giữa các tiết diện không gian chịu xoắn + cắt) | **Thêm** `T ≤ 0,1·Rb·b²·h·(1 − Q/(0,3·Rb·b·h0))`. Không thấy trong DCE; TCVN yêu cầu |
| X4 | Bật/tắt | Tham số "Tính xoắn" ở sheet tham số (như "TK Đai xoắn" của DCE). Tắt thì ẩn nhóm cột xoắn |
| X5 | Chỉ kiểm, không thiết kế | Như DCE: kiểm với đai và thép đã chọn, không tự tính bước đai yêu cầu cho xoắn |

## 5. Cột trong bảng tính

Cột hiện: T, M_T, Q_T, Tm, TQ, kết luận. Cột ẩn (nhóm "Xoắn"): T_bt, qsw1, delta, r, Tsw1, Ts1 cho hai sơ đồ, T1, T2, Mu, Q0, TQ_bt.
