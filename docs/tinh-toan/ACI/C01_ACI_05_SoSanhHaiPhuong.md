# C01 Cột BTCT — Phần 5: số liệu chọn cách tính nén uốn hai phương (ACI 318-19)

> Phụ lục G0, **sinh tự động** bằng `python -I tools/aci/bang_hai_phuong_c01.py > docs/tinh-toan/ACI/C01_ACI_05_SoSanhHaiPhuong.md`. Không sửa tay.
> Số do chương trình độc lập `tools/aci/c01_ref.py` tính (tự kiểm: `python -I tools/aci/kiem_c01_ref.py`). Các ca là bộ số **minh họa** để so phương án, không phải ca kiểm G2, chưa có người kiểm.
> FS là hệ số an toàn theo định nghĩa ghi ở từng cột; FS ≥ 1 là đủ khả năng. Kết luận đạt hay không là của kỹ sư.

## 1. Số liệu

Thép đối xứng hai trục, một đường kính; f'c, fy theo MPa (fy = 420 mọi ca); lớp bảo vệ 40 mm tới mặt ngoài đai Ø10 trừ K5. Mu3 làm ứng suất biến đổi theo cạnh t3, Mu2 theo cạnh t2 (phần 1 mục 2). Nội lực đã gồm độ mảnh (không phóng đại thêm ở mục 2–4).

| Ca | Mô tả | f'c | Thép | ρ % | Pu kN | Mu3 kN·m | Mu2 kN·m | Pu/(f'c·Ag) |
|---|---|---|---|---|---|---|---|---|
| K1 | Cột vuông 500×500, 12Ø25, tải 45° | 30 | 12Ø25 | 2,36 | 2 500 | 250 | 250 | 0,333 |
| K2 | Cột vuông 500×500, 12Ø25, M3 : M2 = 3 : 1 | 30 | 12Ø25 | 2,36 | 2 500 | 300 | 100 | 0,333 |
| K3 | Cột dẹt t3 × t2 = 700×200, 10Ø20, mô men chủ yếu theo cạnh dài | 30 | 10Ø20 | 2,24 | 1 500 | 150 | 40 | 0,357 |
| K4 | Cột dẹt 700×200, 10Ø20, mô men chủ yếu theo cạnh ngắn | 30 | 10Ø20 | 2,24 | 1 500 | 40 | 60 | 0,357 |
| K5 | Vách 800×200 giống C14 Trệt–Tầng Lửng (TCVN), 16Ø32, tâm thanh cách mặt 46 mm | 25 | 16Ø32 | 8,04 | 2 023 | 54 | 256 | 0,506 |
| K6 | Cột 600×400 (t3 × t2), 10Ø22, lực dọc nhỏ `Pu < 0,1·f'c·Ag` | 30 | 10Ø22 | 1,58 | 300 | 300 | 100 | 0,042 |
| K7 | Cột vuông 500×500, 12Ø25, chịu kéo | 30 | 12Ø25 | 2,36 | -500 | 100 | 50 | -0,067 |
| K8 | Cột tròn D600, 12Ø25 | 30 | 12Ø25 | 2,08 | 2 000 | 300 | 200 | 0,236 |

## 2. FS theo từng phương án nén uốn hai phương (lựa chọn L2, L3)

- **(A) tia:** tương thích biến dạng, trục trung hòa xiên tự tìm, khối ứng suất §22.2.2.4; tăng (Pu, Mu3, Mu2) cùng tỉ lệ tới khi chạm mặt φ(Pn, Mn3, Mn2), có chặn φPn,max (phần 1 mục 3.3).
- **(A′) P không đổi:** cùng mặt khả năng với (A), giữ Pu, tăng mô men theo hướng tải.
- **(B) Bresler nghịch đảo:** `1/φPn = 1/φPn3 + 1/φPn2 − 1/φPo`, φPn3, φPn2 là khả năng một phương ở cùng độ lệch tâm; FS = φPn/Pu. Dấu * là ca ngoài phạm vi dùng thường thấy của cách này (`Pu < 0,1·f'c·Ag`). Không áp dụng khi kéo.
- **(C) đồng mức tải:** `(Mu3/φMn3)^α + (Mu2/φMn2)^α ≤ 1` tại P = Pu; FS là hệ số tăng mô men ở P không đổi, so với (A′).
- **(D) trục cố định:** trục trung hòa vuông góc hướng mô men tải (như DCE với AO27 = 0, xem `C01_TCVN_01_SoSanhPhuongAn.md`), lấy phần mô men chịu được chiếu lên hướng tải.

| Ca | (A) tia | (A′) P không đổi | (B) Bresler nghịch đảo | (C) đồng mức α = 1 | (C) đồng mức α = 1,5 | (D) trục cố định | (D)/(A) − 1, % |
|---|---|---|---|---|---|---|---|
| K1 | 1,025 | 1,030 | 0,994 | 0,838 | 1,055 | 1,025 | 0,0 |
| K2 | 1,159 | 1,214 | 1,098 | 1,047 | 1,241 | 1,167 | 0,7 |
| K3 | 1,145 | 1,199 | 1,106 | 0,940 | 1,184 | 1,410 | 23,2 |
| K4 | 1,108 | 1,143 | 1,007 | 1,030 | 1,148 | 1,536 | 38,6 |
| K5 | 0,690 | 0,637 | 0,669 | 0,627 | 0,655 | 0,713 | 3,3 |
| K6 | 1,225 | 1,200 | 1,105 * | 0,919 | 1,131 | 1,301 | 6,2 |
| K7 | 2,197 | 3,113 | — | 2,306 | 2,827 | 2,222 | 1,2 |
| K8 | 1,290 | 1,355 | 1,147 | 0,980 | 1,223 | 1,290 | -0,0 |

Chi tiết điểm chạm của (A):

| Ca | θ trục trung hòa, ° | Hướng mô men tải β, ° | c, mm | εt | φ | Chặn φPn,max |
|---|---|---|---|---|---|---|
| K1 | 45,0 | 45,0 | 436 | 0,0013 | 0,650 | không |
| K2 | 22,5 | 18,4 | 435 | 0,0009 | 0,650 | không |
| K3 | 75,1 | 14,9 | 252 | 0,0006 | 0,650 | không |
| K4 | 86,8 | 56,3 | 163 | 0,0002 | 0,650 | không |
| K5 | 89,3 | 78,1 | 116 | 0,0012 | 0,650 | không |
| K6 | 34,2 | 18,4 | 237 | 0,0051 | 0,897 | không |
| K7 | 16,9 | 26,6 | 124 | 0,0102 | 0,900 | không |
| K8 | 33,9 | 33,7 | 355 | 0,0015 | 0,650 | không |

## 3. Sai số khi dựng bằng lưới trong Excel (lựa chọn L23)

Lưới: tính sẵn φ(Pn, Mn3, Mn2) cho từng góc trục trung hòa và từng chiều cao vùng nén c (số điểm ghi ở cột, chia đều theo log từ 0,05D tới 2D; D là cạnh lớn). Góc trục trung hòa: cột "θ đều" chia đều θ = 0…90°; cột "u" chia đều tham số u = 0…90° rồi lấy `θ = atan(tan u · (t3/t2)²)` để dồn kinh tuyến về phía cạnh ngắn, nơi hướng mô men đổi nhanh theo θ ở tiết diện dẹt (cột tròn: θ = u). Mỗi tổ hợp: trên mỗi kinh tuyến nội suy tuyến tính theo góc P–M để được hệ số FS_k và hướng mô men α_k, rồi nội suy FS giữa hai kinh tuyến kẹp hướng mô men tải; chặn φPn,max. Trong ngoặc: lệch so với (A) chính xác; số dương là lưới cho FS lớn hơn (kém an toàn).

| Ca | (A) chính xác | θ đều 5° × 40 c | u 5° × 30 c | u 5° × 40 c | u 10° × 40 c | u 15° × 40 c |
|---|---|---|---|---|---|---|
| K1 | 1,025 | 1,020 (-0,5 %) | 1,014 (-1,1 %) | 1,020 (-0,5 %) | 1,024 (-0,1 %) | 1,020 (-0,5 %) |
| K2 | 1,159 | 1,155 (-0,3 %) | 1,148 (-0,9 %) | 1,155 (-0,3 %) | 1,156 (-0,2 %) | 1,155 (-0,3 %) |
| K3 | 1,145 | 1,142 (-0,3 %) | 1,135 (-0,9 %) | 1,138 (-0,6 %) | 1,135 (-0,9 %) | 1,144 (-0,1 %) |
| K4 | 1,108 | 1,158 (4,5 %) | 1,104 (-0,4 %) | 1,104 (-0,4 %) | 1,109 (0,1 %) | 1,111 (0,2 %) |
| K5 | 0,690 | 0,744 (7,8 %) | 0,684 (-0,9 %) | 0,688 (-0,3 %) | 0,689 (-0,2 %) | 0,690 (-0,0 %) |
| K6 | 1,225 | 1,214 (-0,8 %) | 1,209 (-1,3 %) | 1,213 (-1,0 %) | 1,211 (-1,1 %) | 1,213 (-1,0 %) |
| K7 | 2,197 | 2,181 (-0,7 %) | 2,182 (-0,7 %) | 2,181 (-0,7 %) | 2,182 (-0,7 %) | 2,185 (-0,5 %) |
| K8 | 1,290 | 1,289 (-0,1 %) | 1,283 (-0,6 %) | 1,289 (-0,1 %) | 1,288 (-0,2 %) | 1,288 (-0,1 %) |

## 4. Ảnh hưởng của L5, L6 tới FS theo (A)

| Ca | Mặc định | L5 = B: không trừ bê tông chỗ thép | L6 = B: φ = 0,65 ở vùng chuyển tiếp |
|---|---|---|---|
| K1 | 1,025 | 1,044 (1,9 %) | 1,025 (0,0 %) |
| K2 | 1,159 | 1,180 (1,9 %) | 1,159 (0,0 %) |
| K3 | 1,145 | 1,164 (1,6 %) | 1,145 (0,0 %) |
| K4 | 1,108 | 1,125 (1,5 %) | 1,108 (0,0 %) |
| K5 | 0,690 | 0,712 (3,2 %) | 0,690 (0,0 %) |
| K6 | 1,225 | 1,236 (0,9 %) | 0,888 (-27,5 %) |
| K7 | 2,197 | 2,201 (0,2 %) | 2,197 (0,0 %) |
| K8 | 1,290 | 1,311 (1,6 %) | 1,290 (0,0 %) |

## 5. Độ mảnh: ảnh hưởng của L13, L14

Khung không lệch (hoặc ETABS đã tính P-Δ), k = 1, βdns = 0,6, (EI)eff theo (6.6.4.4.4a). Nội lực nhập theo dấu ETABS ở chân/đầu cột (kN, kN·m). L14 = A: áp M2,min lần lượt từng phương (hai lần kiểm), B: áp đồng thời hai phương.

| Cột 400×400, 8Ø20, f'c 30 | klu/r | Giới hạn (6.2.5.1b) | Cm3 | δ3 | Cm2 | δ2 | FS (L14 = A) | FS (L14 = B) | FS (L13 = B, Cm = 1) |
|---|---|---|---|---|---|---|---|---|---|
| lu = 6000, P = 1500, M3 = 60/90, M2 = 10/-12 | 52,0 | 26,0 | 0,867 | 1,849 | 0,267 | 1,000 | 1,016 | 1,016 | 0,817 |
| lu = 4500, P = 2500, M3 = 20/30, M2 = 5/5 | 39,0 | 26,0 | 0,867 | 1,727 | 1,000 | 1,993 | 0,914 | 0,814 | 0,903 |
| lu = 3500, P = 2000, M3 = 80/-60, M2 = 40/-30 | 30,3 | 40,0 | 0,300 | 1,000 | 0,300 | 1,000 | 1,247 | 1,247 | 1,247 |

