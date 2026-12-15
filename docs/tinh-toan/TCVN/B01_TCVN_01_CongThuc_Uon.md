# B01 Dầm — Bước 1: công thức tính uốn theo TCVN 5574:2018

> Trạng thái: **nháp, đã chốt một phần** (mục 0). Ngày 27/11/2026.
> Nguồn: đọc trực tiếp ảnh trang PDF `TCVN-5574-2018-v3` (bản quét). Cột "Trang" là **số in trên trang**; số trang PDF nhỏ hơn 1–2.
> Phạm vi: dầm tiết diện chữ nhật, bê tông nặng ≤ B60, cốt thép thanh không ứng suất trước, chịu uốn một phương (M3). Tiết diện chữ T ghi ở mục 7 để làm sau.

## 0. Đã chốt với kỹ sư (27/11/2026)

| # | Nội dung | Quyết định |
|---|---|---|
| C1 | Nguồn công thức | Tự viết theo TCVN 5574:2018. DCE chỉ làm mẫu bố cục và đối chiếu kết quả |
| C2 | Cấp B22.5 | **Giữ**, giá trị nội suy tuyến tính giữa B20 và B25, ô đánh dấu nền `AMBLT` và ghi "nội suy, không có trong bảng TCVN 5574:2018" |
| C3 | Hai cách tính | Tham số `HS_CachTinhFS`: **As** (tính cốt đơn, ra As yêu cầu, FS = As chọn / As cần đặt) hoặc **Mu** (tính cốt kép, ra Mu, FS = Mu / \|M\|). Bảng tính cả As yêu cầu và Mu; cột FS lấy theo cách đã chọn; cột của cách kia bị ẩn. Giống DCE |
| C4 | Mu khi có thép nén | **Sửa 30/11/2026** sau khi đối chiếu dầm 2 lớp thép: theo đúng chữ TCVN 5574:2018, `x > 0` → (34), (35) với `x ≤ ξR·h0` (bản 2018 không có điều kiện `x ≥ 2a'`); `x ≤ 0` → (39), a' thay bằng x0/2 khi x0 < 2a' (8.1.2.3.6). Khớp DCE ở file mẫu, file test 2 và file TL |

## 1. Đơn vị

Nhập và hiển thị: kN·m, mm, MPa, cm² (kiến trúc D9). Cột trung gian tính theo **N, mm, MPa**: M [N·mm] = M [kN·m] × 10⁶; As [mm²] = As [cm²] × 100.

## 2. Vật liệu

| Mã biến | Ý nghĩa | Công thức / giá trị | Điều | Trang |
|---|---|---|---|---|
| `B` | Cấp bê tông | Người nhập ở `00_HoSoDuAn` | 6.1.1 | |
| `Rb_bang`, `Rbt_bang` | Cường độ tính toán TTGH1 | Bảng 7 | 6.1.2.2 | 35 |
| `Rbser`, `Rbtser` | Cường độ TTGH2 | Bảng 6 | 6.1.2.2 | 34 |
| `gb1` | Hệ số thời hạn tải | 1,0 khi có cả tải tạm thời ngắn hạn; 0,9 khi chỉ có tải thường xuyên và tạm thời dài hạn | 6.1.2.3a | 33 |
| `gb3` | Đổ bê tông đứng, lớp đổ > 1,5 m | 0,85; dầm thường lấy 1,0 | 6.1.2.3c | 33 |
| `Rb` | Cường độ chịu nén dùng tính | `Rb_bang × gb1 × gb3` | 6.1.2.3 | 33 |
| `Eb` | Mô đun đàn hồi | Bảng 10 | 6.1.3.3 | 38 |
| `eb2` | Biến dạng giới hạn khi nén, ngắn hạn | 0,0035 (≤ B60) | 6.1.4.2 | 41 |
| `Rs`, `Rsc` | Thép dọc, TTGH1 | Bảng 13 (CB240-T 210/210; CB300-V 260/260; CB400-V 350/350; CB500-V 435/400*) | 6.2.2 | 47 |
| `Rsser` | Thép dọc, TTGH2 | Bảng 12 | 6.2.2 | 46 |
| `Rsw` | Thép đai (bước 4 dùng) | Bảng 14 | 6.2.2 | 48 |
| `Es` | Mô đun thép thanh | 2,0×10⁵ MPa | 6.2.3.3 | 48 |

\* CB500-V: Rsc = 435 khi tính với tải dài hạn, **400 khi tính với tải ngắn hạn** (Bảng 13, chú thích 1). Bảng tính lấy theo tham số `gb1`: `gb1 = 1,0` (có tải ngắn hạn) thì dùng giá trị trong ngoặc.

## 3. Hình học mặt cắt

| Mã biến | Ý nghĩa | Công thức | Điều |
|---|---|---|---|
| `b`, `h` | Kích thước | Từ danh sách dầm | |
| `c_tren`, `c_duoi` | Lớp bê tông bảo vệ | Tham số; kiểm `c ≥ max(Bảng 19, d_max, 10)` | 10.3.1, Bảng 19 (tr. 134) |
| `dw` | Đường kính đai | Người nhập (bước 4) | |
| `ni`, `di` | Số thanh, đường kính lớp i (i = 1..5) | Người nhập | |
| `Ai` | Diện tích lớp i | `ni·π·di²/4` | |
| `yi` | Khoảng cách từ mép đến tâm lớp i | `y1 = c + dw + d1/2`; `yi = y(i−1) + d(i−1)/2 + s_lop + di/2` | 10.3.2 |
| `s_lop` | Khoảng hở giữa hai lớp | Tham số, `≥ max(d_max; 25 mm lớp dưới; 30 mm lớp trên)` | 10.3.2 (tr. 135) |
| `As`, `a` | Tổng diện tích, trọng tâm thép kéo | `As = ΣAi`; `a = ΣAi·yi / As` | |
| `As'`, `a'` | Như trên cho thép nén (phía đối diện) | | |
| `h0` | Chiều cao làm việc | `h − a` | Hình 5 (tr. 57) |

Vùng kéo theo dấu mô men: M < 0 (ETABS M3 âm) thì thép **trên** chịu kéo; M > 0 thì thép **dưới** chịu kéo. Mỗi mặt cắt tính hai hàng: M âm lớn nhất (kéo trên) và M dương lớn nhất (kéo dưới).

## 4. Tính cốt thép yêu cầu (thiết kế)

| Mã biến | Ý nghĩa | Công thức | Điều | Trang |
|---|---|---|---|---|
| `esel` | Biến dạng thép khi ứng suất bằng Rs | `Rs / Es` | (32) 8.1.2.2.3 | 56 |
| `xiR` | Chiều cao tương đối giới hạn vùng nén | `0,8 / (1 + esel/eb2)` | (31) 8.1.2.2.3 | 56 |
| `aR` | Hệ số mô men giới hạn | `xiR·(1 − 0,5·xiR)` | Suy từ (34) với `x = xiR·h0` | 57 |
| `am` | Hệ số mô men | `|M| / (Rb·b·h0²)` | Suy từ (34) | 57 |
| `TH` | Trường hợp | `"ĐƠN"` nếu `am ≤ aR`, ngược lại `"KÉP"` | 8.1.2.3.5 | 58 |
| `xi` | Khi ĐƠN | `1 − √(1 − 2·am)` | Suy từ (34), (35) với `As' = 0` | 57 |
| `As'_yc` | Thép nén yêu cầu | ĐƠN: 0; KÉP: `(|M| − aR·Rb·b·h0²) / (Rsc·(h0 − a'))` | (34) với `x = xiR·h0` | 57 |
| `As_yc` | Thép kéo yêu cầu | ĐƠN: `xi·Rb·b·h0 / Rs`; KÉP: `(xiR·Rb·b·h0 + Rsc·As'_yc) / Rs` | (35) | 57 |
| `As_min` | Thép tối thiểu | `0,1 %·b·h0` | 10.3.3.1 | 135 |
| `As_ct` | Thép kéo cần đặt | `max(As_yc, As_min)` | | |

## 5. Kiểm tra khả năng chịu lực với thép đã chọn

| Mã biến | Ý nghĩa | Công thức | Điều | Trang |
|---|---|---|---|---|
| `x1` | Vùng nén có kể thép nén | `(Rs·As − Rsc·As') / (Rb·b)` | (35) | 57 |
| `x0` | Vùng nén không kể thép nén | `Rs·As / (Rb·b)` | 8.1.2.3.6 | 59 |
| `x` | Vùng nén dùng tính | Xem quy tắc dưới | 8.1.2.3.5, 8.1.2.3.6 | 58–59 |
| `Mu` | Mô men giới hạn | Xem quy tắc dưới | (34), (39) | 57, 59 |
| `KT_M` | Kiểm tra bền | `|M| ≤ Mu` → ĐẠT/KHÔNG ĐẠT (máy ghi nhãn, kỹ sư duyệt) | (33) | 57 |
| `HSSD` | Hệ số sử dụng | `|M| / Mu` | | |
| `mu` | Hàm lượng | `As / (b·h0) × 100 %`, kiểm `≥ 0,1 %` | 10.3.3.1 | 135 |
| `FS` | Hệ số dư | `As_chon / As_ct`, so ngưỡng tham số (mặc định 1,05 như DCE) | Không có trong TCVN | |

**Quy tắc chọn x và Mu (đề xuất, cần kỹ sư duyệt):**

1. Nếu `x1 > 0`: `x = min(x1, xiR·h0)`; `Mu = Rb·b·x·(h0 − 0,5x) + Rsc·As'·(h0 − a')` — (34), (35), giới hạn `x ≤ xiR·h0` theo 8.1.2.3.5. TCVN 5574:2018 không đặt điều kiện `x ≥ 2a'` cho (34).
2. Nếu `x1 ≤ 0` (thép nén bằng hoặc lớn hơn thép kéo quy đổi, 8.1.2.3.6):
   - nếu `x0 < 2a'`: `Mu = Rs·As·(h0 − x0/2)` — (39) với a' thay bằng x/2;
   - nếu `x0 ≥ 2a'`: `Mu = Rs·As·(h0 − a')` — (39).

(Bản trước quy tắc 1 dùng điều kiện `x1 ≥ 2a'` và bỏ thép nén khi `x1 < 2a'`; cách đó chặt hơn TCVN 2018, làm Mu thấp hơn DCE tới 14 % với dầm 2 lớp thép. Đã bỏ ngày 30/11/2026.)

**Cách tính FS (C3):** `FS_As = As_chon / As_ct`; `FS_Mu = Mu / |M|`. Cột `FS` hiển thị `FS_As` hay `FS_Mu` theo `HS_CachTinhFS`; kết luận `FS ≥ HS_FS`. Với cách **Mu**, As yêu cầu vẫn tính để tham khảo nhưng cột bị ẩn; với cách **As**, Mu vẫn tính nhưng cột bị ẩn.

## 6. Kiểm tra cấu tạo (tự động gắn nhãn)

| Kiểm tra | Điều kiện | Điều | Trang |
|---|---|---|---|
| Lớp bảo vệ | `c ≥ max(Bảng 19, d_max, 10 mm)` | 10.3.1 | 134 |
| Khoảng hở ngang giữa thanh | `≥ max(d_max; 25 mm thép dưới / 30 mm thép trên)`; `≥ 50 mm` nếu thép dưới từ lớp 3 trở lên | 10.3.2 | 135 |
| Khoảng cách trục tối đa | `≤ 200 mm` khi h ≤ 150; `≤ min(1,5h; 400 mm)` khi h > 150 | 10.3.3.3 | 136 |
| Số thanh thép kéo | `≥ 2` khi b > 150 mm | 10.3.3.4 | 136 |
| Thép kéo vào gối | `≥ 1/2` diện tích thép nhịp và `≥ 2` thanh | 10.3.3.5 | 136 |
| Đai giữ thép nén | Khi có `As'` tính toán: bước đai `≤ min(15d; 500 mm)`; `≤ min(10d; 300 mm)` nếu As' > 1,5 % | 10.3.4.4 | 137 |

Khoảng hở ngang: `(b − 2c − 2dw − Σd_lớp) / (n − 1)`.

## 7. Để làm sau (tiết diện chữ T, cánh trong vùng nén)

Điều kiện biên vùng nén trong cánh: `Rs·As ≤ Rb·bf'·hf' + Rsc·As'` (36), khi đó tính như chữ nhật rộng `bf'`. Ngược lại dùng (37), (38). Bề rộng cánh `bf'` theo 8.1.2.3.4 (tr. 57–58). DCE không tính cánh, nên bước 3 làm chữ nhật trước; thêm chữ T là tùy chọn.

## 8. Ví dụ kiểm tay

Dầm DCE `B1-1`, mặt cắt Start, b×h = 200×500, a = a' = 46 mm, M = −37,528 kN·m (thép trên kéo). Bê tông theo DCE: Rb = 13 MPa (B22.5), thép CB400-V: Rs = Rsc = 350 MPa, `gb1 = 1`.

| Bước | Kết quả | DCE |
|---|---|---|
| h0 = 500 − 46 | 454 mm | |
| xiR = 0,8 / (1 + 0,00175/0,0035) | **0,5333** | 0,5821 (công thức TCVN 5574:2012) |
| aR | 0,3911 | |
| am = 37,528×10⁶ / (13·200·454²) | 0,07003 → ĐƠN | Cốt đơn |
| xi = 1 − √(1 − 2·0,07003) | 0,07267 | |
| As_yc = 0,07267·13·200·454 / 350 | **245,1 mm² = 2,451 cm²** | 2,451 cm² |
| Chọn 2T16 trên, 2T16 dưới: As = As' = 402,1 mm² | | |
| x1 = 0 < 2a' = 92; x0 = 54,13 < 92 → quy tắc 2, (39) | **Mu = 60,09 kN·m** | 60,09 kN·m |
| HSSD = 37,53 / 60,09 | 0,62 | |

Nếu cộng cả thép nén với x = 0 thì Mu = 57,42 kN·m, thấp hơn. Ví dụ cốt kép (M = 250 kN·m, cùng tiết diện): As'_yc = 282,9 mm², As_yc = 2 081,6 mm²; thay ngược vào (35), (34) được x = xiR·h0 = 242,1 mm và Mu = 250,0 kN·m, khớp.

## 9. Khác biệt với DCE cần anh biết

1. **ξR:** DCE dùng công thức của TCVN 5574:2012 (`ω/(1 + σs/σsc,u·(1 − ω/1,1))`), ra 0,582. TCVN 5574:2018 công thức (31) ra **0,533**. Bảng tính CC1 dùng (31). Dầm gần giới hạn có thể chuyển từ cốt đơn sang cốt kép.
2. **μmax:** TCVN 5574:2018 không cho hàm lượng tối đa dạng số; giới hạn là `x ≤ ξR·h0` (8.1.2.3.5). DCE tính `μmax = ξR·Rb/Rsc`, chỉ dùng tham khảo.
3. **Cấp B22.5 không có trong Bảng 6, 7, 10** của TCVN 5574:2018. DCE dùng Rb = 13, Rbt = 1,0 (giá trị cũ). CC1 nội suy (C2): Rb = 13,0; Rbt = 0,975; Rb,ser = 16,75; Rbt,ser = 1,45; Eb = 28 750 MPa. **Rbt lệch DCE** (0,975 so với 1,0), nên phần cắt và nứt sẽ lệch nhẹ khi đối chiếu.
4. **γb1:** DCE có tham số "Loại tải: Dài hạn" nhưng không thấy cách áp dụng (nằm trong add-in). CC1 để `gb1` thành tham số, mặc định 1,0.

## 10. Danh sách cột cho bước 3 (gom nhóm, ẩn)

Mỗi hàng là một mặt cắt × một chiều mô men. Cột hiện: tên dầm, vị trí, b, h, M, thép chọn (n, d từng lớp), As_yc, As_chon, Mu, HSSD, μ, nhãn kết quả. Cột ẩn (nhóm Excel cấp 1): toàn bộ biến ở mục 2–6. Hai nhóm ẩn: "Trọng tâm thép" và "Tính uốn".
