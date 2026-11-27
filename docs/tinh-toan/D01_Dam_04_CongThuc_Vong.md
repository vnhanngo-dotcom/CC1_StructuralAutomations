# D01 Dầm — Phần 4: công thức tính võng theo TCVN 5574:2018

> Trạng thái: **đã chốt: làm y như DCE** (mục 0). Ngày 27/11/2026.

## 0. Đã chốt với kỹ sư (27/11/2026)

Kỹ sư quyết định: **phần võng làm y như DCE**. Lý do: độ võng thực tế lấy từ SAFE/ETABS (có kể ảnh hưởng của sàn), phần tính trong bảng chỉ để kiểm sơ bộ, không dùng làm kết quả chính.

Cách làm (đã kiểm khớp DCE 7 chữ số, mục 6):

1. Mỗi mặt cắt Start/Mid/End tính độ cong toàn phần theo mục 2 (TCVN 8.2.3.3, đúng như DCE), dùng **mô men dương** của mặt cắt (thép dưới chịu kéo): `M_dh` và `M_tp` dương tại mặt cắt đó.
2. `β = (|MA_tp| + |MB_tp|)/|MC_tp|`, với MA = M âm toàn phần ở Start, MB = M âm toàn phần ở End, MC = M dương toàn phần ở Mid.
3. `S = 0,104·(1 − β/10)`; `f = S·L²·k_tp` cho từng mặt cắt.
4. `fu = L/250` (số 250 để ở sheet tham số, mặc định 250).
5. Kết luận ĐẠT khi f của cả ba mặt cắt ≤ fu.
6. **Không** cộng võng do cắt, **không** dùng (179), **không** dùng giới hạn theo Bảng M.1.

Mục 3, 4, 5, 8 bên dưới giữ lại để biết TCVN quy định gì; bảng tính không dùng.
> Nguồn: ảnh trang PDF `TCVN-5574-2018-v3`, điều 8.2.3 (tr. 105–114), Phụ lục M (tr. 182–188). Cột "Trang" là số in trên trang.
> Phạm vi: dầm chữ nhật, không ứng suất trước, không lực dọc, tải chủ yếu phân bố đều. Vật liệu, hình học từ phần 1; Mcrc, ψs từ phần 3.

## 1. Đầu vào mỗi nhịp

| Mã biến | Ý nghĩa | Nguồn |
|---|---|---|
| `L` | Nhịp tính toán | Danh sách dầm |
| `MA_dh`, `MB_dh`, `MC_dh` | Mô men gối trái, gối phải, giữa nhịp do tải **dài hạn** (γf = 1) | Tổ hợp TTGH dài hạn |
| `MA_tp`, `MB_tp`, `MC_tp` | Như trên do **toàn bộ** tải (γf = 1) | Tổ hợp TTGH toàn phần |
| Thép tại gối (trên kéo) và giữa nhịp (dưới kéo) | As, a, As', a' từng mặt cắt | Phần 1 |
| `phi_bcr` | Hệ số từ biến | Bảng 11 theo cấp bê tông và độ ẩm (tr. 40) |
| `eb1red_dh` | εb1,red dài hạn | Bảng 9 theo độ ẩm: 0,0024 (> 75 %), 0,0028 (40–75 %), 0,0034 (< 40 %) (tr. 37) |

## 2. Độ cong tại một mặt cắt (gối A, gối B, giữa nhịp C)

Đoạn **không nứt** khi `M_tp ≤ Mcrc` (8.2.3.3.1, tr. 108–109):

| Mã biến | Công thức | Điều | Trang |
|---|---|---|---|
| `D_ngan` | `0,85·Eb·Ired` (Ired tiết diện nguyên, phần 3) | (188), (189), (191) | 109–110 |
| `D_dai` | `Eb/(1 + phi_bcr)·Ired` | (192) | 110 |
| `k_tp` | `(M_tp − M_dh)/D_ngan + M_dh/D_dai` | (185) | 109 |
| `k_dh` | `M_dh/D_dai` | (185) | 109 |

Đoạn **có nứt** khi `M_tp > Mcrc`:

| Mã biến | Công thức | Điều | Trang |
|---|---|---|---|
| `Eb_red` | `Rbser / εb1,red`, εb1,red = 0,0015 (ngắn hạn) hoặc `eb1red_dh` (dài hạn) | (13), 8.2.3.3.8 | 42, 114 |
| `psi_s` | `1 − 0,8·Mcrc/M` | (176) | 105 |
| `als1` | `Es / Eb_red` (thép nén) | (202) | 114 |
| `als2` | `Es/(psi_s·Eb_red)` (thép kéo, Es,red = Es/ψs) | (203), (204) | 114 |
| `xm` | (196) với `als1`, `als2` | (196) | 112 |
| `Ired_n` | `b·xm³/3 + als2·As·(h0 − xm)² + als1·As'·(xm − a')²` | (193) | 111 |
| `D` | `min(Eb_red·Ired_n ; D không nứt tương ứng)` | (188), 8.2.3.3.5 | 109, 111 |
| `k1` | `M_tp / D` (ngắn hạn, toàn bộ tải) | (187) | 109 |
| `k2` | `M_dh / D` (ngắn hạn, tải dài hạn) | (187) | 109 |
| `k3` | `M_dh / D` (dài hạn, tải dài hạn) | (187) | 109 |
| `k_tp` | `k1 − k2 + k3` | (186) | 109 |
| `k_dh` | `k3` | (186) | 109 |

Gối dùng thép trên chịu kéo, giữa nhịp dùng thép dưới chịu kéo. Độ cong ở gối lấy dấu âm.

## 3. Độ võng do uốn

**Cách TCVN (đề xuất):** công thức (179) với `n = 6` (tr. 106–107), độ cong tại các điểm chia lấy tỷ lệ với mô men theo 8.2.3.2.4 (tr. 107):

| Mã biến | Công thức |
|---|---|
| `M0` | `MC + (MA + MB)/2` (mô men dầm đơn giản, tải phân bố đều) |
| `M(ξ)` | `−MA·(1 − ξ) − MB·ξ + 4·M0·ξ·(1 − ξ)`, ξ = x/L, tại ξ = 1/6, 2/6, 4/6, 5/6 |
| `k(ξ)` | `M(ξ)/MC · kC` nếu M(ξ) > 0; `M(ξ)/MA · kA` (nửa trái) hoặc `M(ξ)/MB · kB` (nửa phải) nếu M(ξ) < 0 |
| `f_m` | `L²/432 · [kA + kB + 6·(1·(k1/6 + k5/6) + 2·(k2/6 + k4/6)) + 16·kC]` (dấu theo biểu đồ độ cong) |

Tính hai lần: với độ cong toàn phần `k_tp` → `f_tp`, và với độ cong dài hạn `k_dh` → `f_dh`.

**Cách DCE:** `f = S·L²·kC`, `S = 0,104·(1 − β/10)`, `β = (|MA| + |MB|)/|MC|`, chỉ dùng độ cong giữa nhịp. Đây là công thức cơ học kết cấu (giả thiết độ cong tỷ lệ mô men trên toàn nhịp, có trong BS 8110). TCVN chỉ cho dùng hệ số s kiểu này với dầm đơn giản (5/48) và công xôn (1/4) (8.2.3.2.4, (180)).

## 4. Độ võng do biến dạng trượt (bắt buộc khi L/h < 10)

8.2.3.2.5 (tr. 107–108): khi `L/h < 10` phải cộng `fq = ∫ Q̄x·γx dx`, với `γx = 1,2·Qx·φb·φcrc/(G·b·h0)` (182), `G = 0,4·Eb`. Với tải phân bố đều và lực đơn vị ở giữa nhịp, tích phân cho:

`fq = 0,6·φb·φcrc·(2·MC + MA + MB) / (G·b·h0)`

| Mã biến | Giá trị | Điều |
|---|---|---|
| `φb` | 1,0 ngắn hạn; `1 + phi_bcr` dài hạn | 8.2.3.2.5 |
| `φcrc` | 1,0 không nứt; 4,0 chỉ có nứt xiên; có nứt thẳng góc: `3·Eb·Ired·(1/r)/M` (183), lấy giá trị lớn nhất trên nhịp (đề xuất, an toàn) | (183), (184) |
| Nứt xiên | Khi `Q > 0,5·Rbt,ser·b·h0` | (184) |

`f = f_m + fq`.

## 5. Giới hạn độ võng (Phụ lục M)

| Yêu cầu | Giới hạn fu | Tải dùng tính | Điều |
|---|---|---|---|
| **Thẩm mỹ – tâm lý** (mặc định) | Theo nhịp: L ≤ 1 m: L/120; 3 m: L/150; 6 m: L/200; 24 m (12 m khi chiều cao phòng ≤ 6 m): L/250; ≥ 36 m (24 m): L/300; **nội suy tuyến tính** | Thường xuyên + tạm thời **dài hạn** → `f_dh` | Bảng M.1 mục 2a, chú thích 2, 3 (tr. 187–188) |
| Cấu tạo (có lớp mặt, vách ngăn có thể bị tách) | L/150 | Tải tác dụng sau khi hoàn thiện | Bảng M.1 mục 2c |
| Công xôn | L lấy bằng 2 lần chiều dài vươn | | Bảng M.1 chú thích 1 |

Ví dụ: L = 3,9 m → nội suy giữa 3 m và 6 m: L/165 = 23,6 mm. DCE dùng cố định L/250 = 15,6 mm.

## 6. Ví dụ kiểm tay

Dầm thử 2 của anh Huy (B1-1, b×h = 200×500, L = 3 900; giữa nhịp: thép dưới 3T20 + 2T18, a = 65,2; thép trên 3T20, a' = 48; vật liệu như DCE: Rbser 16,75; Rbtser 1,5; Eb 29 000; độ ẩm > 75 %). MA/MB/MC toàn phần = 32,95 / 33,69 / 31,81 kN·m; giữa nhịp M_dh = 28,24 kN·m.

| Đại lượng | Kết quả |
|---|---|
| Mcrc giữa nhịp | 21,36 kN·m → có nứt |
| ψs (toàn phần / dài hạn) | 0,463 / 0,395 |
| kC toàn phần (186) | 8,854×10⁻⁷ 1/mm |
| **DCE: S·L²·kC**, S = 0,0822 | **1,107 mm** (DCE ghi 1,107119 — **trùng 7 chữ số**) |
| **(179), n = 6, toàn phần** | **1,045 mm** |
| (179), n = 6, chỉ dài hạn | 0,929 mm |
| L/h = 7,8 < 10 → fq (ước tính, φcrc ≈ 4,8): ngắn hạn | khoảng 0,37 mm |
| fq dài hạn (φb = 1 + 2 = 3) | khoảng 1,1 mm |
| Giới hạn M.1 2a | 23,6 mm → đạt |

## 7. So với DCE

| | DCE | TCVN 5574:2018 |
|---|---|---|
| Độ cong (8.2.3.3) | **Đúng**: (186), (193), (196), (202)–(204), εb1,red dài hạn theo Bảng 9 | |
| Hệ số võng | S = 0,104(1 − β/10), chỉ dùng độ cong giữa nhịp | (179) với độ cong ở gối và nhịp; ví dụ: DCE lớn hơn 6 % |
| Tải dùng kiểm tra | Toàn phần (gồm tải ngắn hạn) | Thẩm mỹ: chỉ tải dài hạn (M.1 2a) |
| Giới hạn | Cố định L/250 | Theo nhịp, nội suy (L/165 ở nhịp 3,9 m) |
| Võng do cắt khi L/h < 10 | **Không tính** (kết quả trùng khi không cộng fq) | **Bắt buộc** (8.2.3.2.5). Ở ví dụ, fq dài hạn còn lớn hơn võng do uốn |

Phần độ cong DCE làm đúng (đây chính là chỗ dùng εb1,red = 0,0024 và αs2 = αs1/ψs mà DCE đem nhầm sang phần nứt). Hai chỗ tải và giới hạn thì DCE thiên an toàn; chỗ bỏ võng do cắt thì thiên nguy hiểm với dầm ngắn hoặc cao.

## 8. Các đề xuất ban đầu (không dùng, đã thay bằng mục 0)

| # | Nội dung | Đề xuất |
|---|---|---|
| V1 | Công thức độ võng do uốn | (179) với n = 6 (đúng TCVN). DCE: S = 0,104(1 − β/10) — tính để tham khảo, cột ẩn |
| V2 | Giới hạn võng | Là **số nhập** ở sheet tham số (giống giới hạn nứt). Mặc định tự nội suy theo Bảng M.1 mục 2a từ nhịp L; cho phép ghi đè, ví dụ L/250 như DCE |
| V3 | Tải dùng so với giới hạn | Mặc định **dài hạn** (đúng M.1 2a). Tham số chọn "toàn phần" nếu muốn giống DCE. Bảng luôn hiện cả f_dh và f_tp |
| V4 | Võng do cắt khi L/h < 10 | **Tính**, theo công thức mục 4 (tải phân bố đều), φcrc lấy lớn nhất trên nhịp |
| V5 | Cách lấy mô men gối/nhịp | MA, MB lấy ở mặt cắt Start/End, MC lấy ở Mid của bảng nội lực (như DCE). Làm ở bước nhập nội lực |

## 9. Cột trong bảng tính

Cột hiện (mỗi mặt cắt): f, fu = L/250, kết luận của nhịp (như DCE). Cột ẩn: nhóm "Độ cong" (Mcrc, Eb_red, ψs, als1, als2, xm, Ired_n, D, k1, k2, k3, k_tp) và nhóm "Độ võng" (β, S).
