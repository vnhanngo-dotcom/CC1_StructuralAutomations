# C01 Cột, vách BTCT — Phần 4: cấu tạo (ACI 318-19)

> Trạng thái: **Nháp, chờ duyệt G0**. Người lập: Đức, ngày 17/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/C01_ACI_RCColumnWall.xlsx` (số 2201), bản b1.
> Cột "Trang" là số trang file PDF. Cỡ thép No. theo B01/L18 (đường kính danh định ASTM A615M: No. 10 = 9,5 mm, No. 13 = 12,7 mm, No. 16 = 15,9 mm, No. 32 = 32,3 mm).

## 1. Phạm vi

Một tiết diện mỗi đoạn cột (không phụ thuộc tổ hợp). Kiểm theo tham số `Loai_cau_kien = Cột / Vách` (L22).

## 2. Các bước — cột (chương 10)

| Bước | Đại lượng | Công thức, điều kiện | Điều khoản | Trang |
|---|---|---|---|---|
| 1 | `rho` | `Ast/Ag`; `0,01 ≤ rho ≤ 0,08` | §10.6.1.1 | 160 |
| 2 | `n_thanh` | ≥ 4 (đai chữ nhật hoặc tròn) | §10.7.3.1(b) | 161 |
| 3 | `khe_min` | Khoảng hở nhỏ nhất giữa hai thanh dọc `≥ max(40; 1,5·db; 4/3·d_agg)`; `d_agg` tham số, mặc định 20 mm | §25.2.3 | 469 |
| 4 | `c_bv` | `≥ 40` mm (cột không tiếp xúc thời tiết, đất); tiếp xúc thời tiết: 50 mm với No. 19 trở lên, 40 mm với No. 16 trở xuống; đổ áp đất: 75 mm. Tham số môi trường như B01 | Bảng 20.5.1.3.1 | 384 |
| 5 | `dw_min` | Đai ≥ No. 10 khi thép dọc ≤ No. 32; ≥ No. 13 khi thép dọc ≥ No. 36 | §25.7.2.2 | 501 |
| 6 | `s_dai_max` | `min(16·db; 48·dw; cạnh nhỏ nhất)`; kiểm cùng `s_max_cat` (phần 3 bước 15), lấy nhỏ hơn | §25.7.2.1(b), §10.7.6.1.1 | 501, 163 |
| 7 | `khe_dai` | Khoảng hở giữa hai lớp đai liền nhau theo chiều cao cột `s − dw ≥ 4/3·d_agg` | §25.7.2.1(a) | 501 |
| 8 | Giữ thanh | Mọi thanh góc và cách một thanh phải được góc đai (≤ 135°) giữ; thanh không được giữ cách thanh được giữ ≤ 150 mm (khoảng hở dọc theo đai). Bảng tính, mỗi loại cạnh: khoảng hở giữa hai thanh liền nhau `g`; số thanh cần giữ `n_yc = n` khi `g > 150`, ngược lại `⌊(n + 2)/2⌋` (thanh góc và cách một thanh). Cạnh song song trục 3 có n2 thanh, do các nhánh song song trục 2 giữ: `n_nhanh_2 ≥ n_yc`; cạnh song song trục 2 có n3 thanh: `n_nhanh_3 ≥ n_yc`. Tiết diện tròn: đai tròn giữ mọi thanh, không kiểm | §25.7.2.3(a), (b) | 501 |
| 9 | Vị trí đai | Ghi chú cấu tạo (không kiểm số): đai đầu tiên cách sàn, móng ≤ s/2; đai trên cùng ≤ s/2 dưới thép sàn, hoặc ≤ 75 mm dưới thép dầm thấp nhất khi dầm vào cả bốn mặt | §10.7.6.2.1, §10.7.6.2.2 | 164 |

## 3. Các bước — vách (chương 11, phần thép dọc)

| Bước | Đại lượng | Công thức, điều kiện | Điều khoản | Trang |
|---|---|---|---|---|
| 9b | `c_bv` vách | Vách không tiếp xúc thời tiết, đất: `≥ 20` mm với thanh ≤ No. 36, `≥ 40` mm với No. 43, No. 57. Tiếp xúc thời tiết, đổ áp đất: như bước 4 | Bảng 20.5.1.3.1 | 384 |
| 10 | `rho_l_min` | Thanh ≤ No. 16 và fy ≥ 420: 0,0012; còn lại 0,0015 (giả thiết cắt trong mặt phẳng nhỏ, kiểm lại ở C02) | Bảng 11.6.1, §11.6.1 | 172–173 |
| 11 | `s_doc_max` | Bước thép dọc theo chiều dài vách `(t3 − 2·lui)/(n3 − 1) ≤ min(3·h; 450)`, h = t2 | §11.7.2.1 | 173 |
| 12 | `can_dai` | `Ast > 0,01·Ag` và thép dọc cần chịu nén: thép dọc phải có đai giữ, áp bước 5–8. Bảng tính coi thép dọc vách luôn cần chịu nén (thiên an toàn): chỉ xét `rho > 0,01`; không cần thì bỏ bước 5–8 | §11.7.4.1 | 174 |
| 13 | Hai lớp | `h > 250` mm: thép phân bố đặt hai lớp. Thép bố trí theo chu vi (n2 ≥ 2) luôn có hai lớp nên bảng tính chỉ gắn nhãn thông tin "cần hai lớp" | §11.7.2.3 | 174 |

## 4. Lựa chọn phương pháp

L22 (vách trong C01), L24 (cỡ thép No.), L25 (không dùng diện tích hiệu dụng giảm §10.3.1.2).

## 5. Kiểm tra

- **T2:** `TM_CauTao` hiện bước 1–13 của tiết diện đang chọn.
- Ca kiểm G2: mỗi ca kiểm cấu tạo có ít nhất một nhãn không đạt (hàm lượng < 1 %, khoảng hở > 150 mm thiếu nhánh đai).
- **Chương trình tham chiếu `c01_ref.py` (18/12/2026)** tính đủ bước 1–8 và 10–13; bước 6 ghép với `s_max_cat` nằm trong nhãn kết luận cắt `KT_Cat` (phần 3).
- **Ca kiểm nháp** CK09 (cột: ρ < 1 %, đai Ø8 < No. 10, s > 16·db, thiếu nhánh giữ thanh giữa cạnh dài) và CK10 (vách ρ > 1 %: lớp bảo vệ 15 < 20 mm (bước 9b), khoảng hở hai đai 25 < 26,7 mm, thiếu nhánh giữ thanh, bước thép dọc 472,7 > 450 mm) có nhãn không đạt; CK01–CK08 đạt mọi nhãn cấu tạo. Tính tay trong `C01_ACI_06_TinhTay_TuKiem.pdf`.

## 6. Giới hạn và việc chưa làm

- Nối chồng (§10.7.5), thép uốn xiên lệch mặt cột (§10.7.4), bu lông neo ở đầu cột (§10.7.6.1.5).
- Bước 8 kiểm theo số nhánh đai và bố trí đều; không đọc hình dạng đai thật.

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 17/12/2026 | Đức | Bản đầu (D-05), chờ duyệt G0 |
| b1 | 18/12/2026 | Đức | Rà soát lần 2: thêm bước 9b, lớp bảo vệ vách theo dòng "slabs, joists, and walls" của Bảng 20.5.1.3.1 (bản trước dùng 40 mm của cột cho cả vách) |
| b1 | 18/12/2026 | Đức | Rà soát: bước 7 sửa nghĩa (khoảng hở giữa hai lớp đai theo chiều cao, không phải giữa hai nhánh; đọc lại §25.7.2.1(a) trang 501); bước 8, 11, 12, 13 ghi cách tính cụ thể; chương trình tham chiếu tính đủ, thêm ca CK09, CK10 có nhãn không đạt |
