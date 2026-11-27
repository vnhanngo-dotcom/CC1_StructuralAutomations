# D01 Dầm — Phần 3: công thức tính nứt theo TCVN 5574:2018

> Trạng thái: **đã chốt** (mục 5). Ngày 27/11/2026.
> Nguồn: ảnh trang PDF `TCVN-5574-2018-v3`. Cột "Trang" là số in trên trang.
> Phạm vi: dầm chữ nhật, không ứng suất trước, không lực dọc, vết nứt thẳng góc với trục dầm. Vật liệu, hình học, quy ước thép kéo/nén theo dấu mô men lấy từ phần 1.

## 1. Đầu vào mỗi mặt cắt

| Mã biến | Ý nghĩa | Nguồn |
|---|---|---|
| `M_dh` | Mô men do tải thường xuyên + tạm thời **dài hạn**, hệ số tin cậy tải γf = 1,0 | Tổ hợp TTGH2 dài hạn (8.2.1.3, 8.2.2.1.2; tr. 97–98) |
| `M_tt` | Mô men do **toàn bộ** tải (thường xuyên + tạm thời dài hạn và ngắn hạn), γf = 1,0 | Tổ hợp TTGH2 toàn phần |
| `As`, `a`, `ds` | Thép chịu kéo theo dấu mô men, trọng tâm, đường kính | Phần 1 |
| `As'`, `a'` | Thép phía đối diện | Phần 1 |
| `Rbser`, `Rbtser`, `Eb`, `Es`, `Rsser` | Vật liệu TTGH2 | Phần 1 (Bảng 6, 10, 12) |

## 2. Mô men hình thành vết nứt Mcrc (tiết diện nguyên)

| Mã biến | Ý nghĩa | Công thức | Điều | Trang |
|---|---|---|---|---|
| `al` | Hệ số quy đổi thép về bê tông | `Es / Eb` | (163) | 101 |
| `Ared` | Diện tích quy đổi | `b·h + al·As + al·As'` | (163) | 101 |
| `St_red` | Mô men tĩnh đối với thớ chịu kéo | `b·h²/2 + al·As·a + al·As'·(h − a')` | (164) | 101 |
| `yt` | Từ thớ kéo đến trọng tâm quy đổi | `St_red / Ared` | (164) | 101 |
| `I` | Mô men quán tính bê tông đối với trọng tâm quy đổi | `b·h³/12 + b·h·(yt − h/2)²` | 8.2.2.2.5 | 101 |
| `Is`, `Is'` | Mô men quán tính thép | `As·(yt − a)²`; `As'·(h − a' − yt)²` | (162) | 101 |
| `Ired` | Mô men quán tính quy đổi | `I + al·Is + al·Is'` | (162) | 101 |
| `Wred` | Mô men kháng uốn đàn hồi theo thớ kéo | `Ired / yt` | (160) | 101 |
| `Wpl` | Mô men kháng uốn đàn dẻo | `1,3·Wred` (γ = 1,3, tiết diện chữ nhật) | (159) | 100 |
| `Mcrc` | Mô men hình thành vết nứt | `Rbtser·Wpl` (không lực dọc) | (158) | 99 |
| `KT_hinh_thanh` | Có nứt hay không | Nứt khi `M > Mcrc`; nếu `M ≤ Mcrc` thì `acrc = 0` | (153) | 97 |

Đây là các cột trong ảnh anh gửi (a, μ, As, a', μ', A's, Ared, St.red, yt, I, Is, I's, Ired, Wred).

## 3. Ứng suất thép tại vết nứt σs (tiết diện có vết nứt)

| Mã biến | Ý nghĩa | Công thức | Điều | Trang |
|---|---|---|---|---|
| `Eb_red` | Mô đun biến dạng quy đổi bê tông nén | `Rbser / 0,0015` (εb1,red = 0,0015) | (169) | 103 |
| `als1` | Hệ số quy đổi | `Es / Eb_red`; lấy `als2 = als1` | (168), 8.2.2.3.2 | 102–103 |
| `mu`, `mu'` | Hàm lượng | `As/(b·h0)`; `As'/(b·h0)` | (196) | 112 |
| `xm` | Chiều cao vùng nén tiết diện nứt | `h0·( √((mu+mu')²·als1² + 2·als1·(mu + mu'·a'/h0)) − (mu+mu')·als1 )` | (196) với als2 = als1 | 112 |
| `Icr` | Mô men quán tính tiết diện nứt | `b·xm³/3 + als1·As·(h0 − xm)² + als1·As'·(xm − a')²` | (193) | 111 |
| `sigma_s` | Ứng suất thép kéo | `min( M·(h0 − xm)/Icr·als1 ; Rsser )` | (167), 8.2.2.3.2 | 102, 104 |

Cách gần đúng `σs = M/(zs·As)`, `zs = 0,8h0` (170)–(171) cũng được phép; chỉ để tham khảo (cột ẩn).

## 4. Bề rộng vết nứt

| Mã biến | Ý nghĩa | Công thức | Điều | Trang |
|---|---|---|---|---|
| `xt` | Chiều cao vùng bê tông chịu kéo | `yt` (mục 2), kẹp trong `[2a; 0,5h]` | 8.2.2.3.3 | 105 |
| `Abt` | Diện tích bê tông chịu kéo | `b·xt` | 8.2.2.3.3 | 105 |
| `ds` | Đường kính thép kéo dùng tính Ls | `Σni·di² / Σni·di` trên các lớp thép kéo (N1) | 8.2.2.3.3 + SP 63.13330 | 105 |
| `Ls` | Khoảng cách cơ sở giữa các vết nứt | `0,5·Abt/As·ds`, kẹp trong `[max(10ds; 100); min(40ds; 400)]` | (174) | 104–105 |
| `psi_s` | Hệ số phân bố biến dạng thép | `1 − 0,8·Mcrc/M` | (176) | 105 |
| `phi1` | Thời hạn tác dụng tải | 1,4 dài hạn; 1,0 ngắn hạn | 8.2.2.3.1 | 102 |
| `phi2` | Bề mặt cốt thép | 0,5 thép có gân (CB300-V trở lên); 0,8 thép trơn (CB240-T, CB300-T) | 8.2.2.3.1 | 102 |
| `phi3` | Đặc điểm chịu lực | 1,0 (cấu kiện chịu uốn) | 8.2.2.3.1 | 102 |
| `acrc_i` | Bề rộng vết nứt thành phần | `phi1·phi2·phi3·psi_s·sigma_s/Es·Ls` | (166) | 102 |
| `acrc1` | Dài hạn: M_dh, phi1 = 1,4 | | (156) | 99 |
| `acrc2` | Ngắn hạn: M_tt, phi1 = 1,0 | | (157) | 99 |
| `acrc3` | Ngắn hạn: M_dh, phi1 = 1,0 | | (157) | 99 |
| `acrc_dh` | **Bề rộng vết nứt dài hạn** | `acrc1` | (156) | 99 |
| `acrc_nh` | **Bề rộng vết nứt ngắn hạn** | `acrc1 + acrc2 − acrc3` | (157) | 99 |
| `acrc_u` | Giới hạn cho phép | Bảng 17: thép thanh CB240-T đến CB600-V **0,3 dài hạn / 0,4 ngắn hạn**; hạn chế thấm **0,2 / 0,3** | (155), Bảng 17 | 98 |
| `KT_nut` | Kiểm tra | `acrc_dh ≤ acrc_u_dh` và `acrc_nh ≤ acrc_u_nh` | (155) | 98 |

Mỗi thành phần `acrc_i` bằng 0 khi mô men tương ứng `≤ Mcrc`.

## 5. Các điểm chốt

| # | Nội dung | Trạng thái |
|---|---|---|
| N1 | `ds` khi thép kéo gồm nhiều lớp có đường kính khác nhau (mỗi lớp một đường kính) | **Đã chốt (27/11/2026): giống DCE**, `ds = Σni·di² / Σni·di` cho các lớp thép chịu kéo (theo SP 63.13330; TCVN 5574:2018 không ghi rõ trường hợp này). Cùng một đường kính thì ds = d |
| N2 | `psi_s` | **Đã chốt:** công thức (176) |
| N3 | `xt` để tính Abt | **Đã xác định:** `yt` của tiết diện nguyên, kẹp `[2a; 0,5h]`. Trùng cách DCE (bài thử 2) và đúng ý 8.2.2.3.3 |
| N4 | Giới hạn nứt | **Đã chốt:** là **số người dùng nhập** ở sheet tham số (tương đương THDL của DCE): dài hạn và ngắn hạn, riêng thép trên và thép dưới; ô thép dưới để trống thì lấy theo thép trên (như DCE). Mặc định 0,3/0,4 mm theo Bảng 17; ghi chú gợi ý 0,2/0,3 khi cần hạn chế thấm |
| N5 | Nguồn M_dh, M_tp | **Đã chốt:** hai tổ hợp TTGH riêng (dài hạn và toàn phần), γf = 1. Làm ở bước nhập nội lực |
| N6 | Cách tính σs | **Đã chốt (27/11/2026): theo TCVN 8.2.2.3.2**: εb1,red = 0,0015 cho cả ngắn hạn và dài hạn (từ biến kể bằng φ1 = 1,4), αs2 = αs1 (ψs chỉ có trong (166)). Không theo DCE (mục 7) |

## 6. Ví dụ kiểm tay

Dầm DCE `B1-1`, mặt cắt Start, thép **trên** chịu kéo: M_dh = 24,03 kN·m, M_tt = 32,95 kN·m; b×h = 200×500; As = As' = 2T16 = 402,1 mm²; a = a' = 46; ds = 16; B22.5 nội suy (Rbser = 16,75; Rbtser = 1,45; Eb = 28 750 MPa); CB400-V (φ2 = 0,5; Rsser = 400).

| Bước | Kết quả |
|---|---|
| al = 200 000/28 750 | 6,96 |
| yt (thép đối xứng) | 250 mm |
| Ired | 2,316×10⁹ mm⁴ |
| Wpl = 1,3·Ired/yt | 1,204×10⁷ mm³ |
| **Mcrc = 1,45·Wpl** | **17,46 kN·m** < M_dh và M_tt → có nứt |
| Eb_red = 16,75/0,0015; als1 | 11 167 MPa; 17,91 |
| xm (196); Icr (193) | 131,0 mm; 9,533×10⁸ mm⁴ |
| σs dài hạn; σs toàn phần | 145,8 MPa; 200,0 MPa (< Rsser) |
| xt = 250 (trong [92; 250]); Ls = 0,5·200·250/402,1·16 = 995 → kẹp | **400 mm** |
| ψs dài hạn; ψs toàn phần | 0,419; 0,576 |
| acrc1 (dài hạn, φ1 1,4) | 0,085 mm |
| acrc2; acrc3 | 0,115; 0,061 mm |
| **acrc dài hạn** | **0,085 mm ≤ 0,3** → đạt |
| **acrc ngắn hạn = 0,085 + 0,115 − 0,061** | **0,140 mm ≤ 0,4** → đạt |
| DCE (cột "Crack Width", Top acr2) | **0,1398 mm**, lệch 0,1 % |

## 7. Cách DCE tính nứt (đọc từ sheet thuyết minh `TM_CT_TCVN`)

Sheet thuyết minh của DCE in ra từng bước cho dầm B1-1 (a = a' = 48, Rbt,ser = 1,5, Eb = 29 000). Thay cùng số liệu đó vào công thức CC1:

| Đại lượng | DCE | CC1 (8.2.2.3.2) | Ghi chú |
|---|---|---|---|
| Ared, yt, Ired, Wpl, **Mcrc** | 18,015 kN·m | **18,015 kN·m** | Khớp hoàn toàn |
| Abt, Ls,tt, Ls | 50 000; 994,7; 400 | 50 000; 994,7; 400 | Khớp. Không suy ra được N1, N3 vì mọi thanh là T16 và yt = 0,5h |
| ψs | 0,400 / 0,563 | 0,399 / 0,562 | Khớp |
| εb1,red dài hạn | **0,0024** | 0,0015 | TCVN (169) ghi 0,0015 cho tính nứt. 0,0024 là giá trị Bảng 9 (độ ẩm > 75 %) dùng cho tính biến dạng |
| αs2 | **αs1/ψs** (71,6; 31,8; 44,8) | αs2 = αs1 | TCVN 8.2.2.3.2 ghi αs2 = αs1. αs1/ψs là cách của phần võng (8.2.3.3.8) |
| xm | 188,4 / 155,5 | 131,0 | Hệ quả của hai dòng trên |
| σs | (170): M/(zs·As), zs = h0 − xm/3 → 153,5 / 204,7 MPa | (167) → 146,7 / 201,2 MPa | (171) chỉ dành cho tiết diện không kể thép nén |
| **acrc dài hạn** | 0,0860 | 0,0822 | DCE lớn hơn 4,6 % |
| **acrc ngắn hạn** | 0,1407 | 0,1367 | DCE lớn hơn 2,9 % |

Vì sao TCVN có hai bộ giá trị: phần **nứt** tính ứng suất thép ngay tại vết nứt và kể từ biến bằng φ1 = 1,4, kể sự làm việc của bê tông giữa các vết nứt bằng ψs trong (166). Phần **võng** tính độ cong trung bình trên cả đoạn dầm, nên đưa từ biến vào εb1,red theo Bảng 9 (6.1.4.3, tr. 42) và đưa ψs vào αs2 = αs1/ψs (8.2.3.3.8, (202)–(204), tr. 114). DCE dùng bộ của phần võng cho phần nứt mà vẫn giữ φ1 = 1,4 và ψs trong (166), nên từ biến và ψs đều bị kể hai lần.

Kết luận: phần hình thành vết nứt (Mcrc) DCE đúng TCVN. Phần bề rộng vết nứt DCE dùng cách lai với phần tính võng, cho kết quả **an toàn hơn 3–5 %** nhưng không đúng chữ 8.2.2.3.2. Theo nguyên tắc "làm đúng TCVN", CC1 dùng 8.2.2.3.2 (N6).

Hai điều phụ: số của sheet `TinhDam` (0,1398) khác sheet thuyết minh (0,1407) vì `TinhDam` dùng a = 46 còn thuyết minh dùng a = 48; cột bề rộng vết nứt dài hạn trong `TinhDam` của DCE để trống, CC1 tính và kiểm cả hai.

**Bài thử 1 (anh Huy chạy DCE, 27/11/2026)** — dầm B1-1, thép trên chịu kéo lớp 1 2T20, lớp 2 2T16 (a = 66,73), thép dưới 2T20. DCE: acrc dài hạn = 0,0316791, ngắn hạn = 0,0551436 mm.

- Mô phỏng lại đúng cách DCE ở mục trên (εb1,red 0,0024 dài hạn, αs2 = αs1/ψs cho cả thép kéo và nén, σs = M/(zs·As), zs = h0 − xm/3) cho **trùng 7 chữ số** cả ở dầm gốc lẫn dầm thử. Vậy phân tích cách DCE tính nứt ở trên là đúng.
- Ls,tt vượt 400 mm nên bị kẹp về 400 với mọi cách lấy ds và xt, trừ cách lấy đường kính **nhỏ nhất** (cho 0,0303 / 0,0527, không khớp). Kết luận: **DCE không lấy đường kính nhỏ nhất**; các cách khác chưa phân biệt được.

**Bài thử 2 (anh Huy chạy DCE, 27/11/2026)** — thép trên chịu kéo lớp 1 3T20, lớp 2 2T18 (a = 65,18), thép dưới 3T20. DCE: acrc dài hạn = 0,0155712001, ngắn hạn = 0,0292934112 mm. Thay từng cách vào mô phỏng:

| xt | ds | acrc dài hạn | acrc ngắn hạn | Sai lệch với DCE |
|---|---|---|---|---|
| **yt (kẹp [2a; 0,5h])** | **tương đương Σn·d²/Σn·d = 19,25** | **0,0155712001** | **0,0292934112** | **1×10⁻¹⁰ (trùng)** |
| yt | √(Σn·d²/Σn) = 19,225 | 0,0155510 | 0,0292553 | 6×10⁻⁵ |
| yt | lớn nhất (20) | 0,0161779 | 0,0304347 | 2×10⁻³ |
| 0,5h | tương đương (19,25) | 0,0158637 | 0,0298436 | 8×10⁻⁴ |

Giải ngược ds từ kết quả DCE (với xt = yt) ra đúng 19,250000. **Kết luận: DCE lấy ds = Σni·di² / Σni·di và xt = yt kẹp trong [2a; 0,5h].** Cách lấy ds này là của SP 63.13330 (tiêu chuẩn gốc mà TCVN 5574:2018 dựa vào); TCVN 5574:2018 không ghi rõ trường hợp nhiều đường kính.

Bảng dự kiến lúc đề xuất bài thử 2 (tính với thép dưới 2T20; anh chạy với 3T20 nên số khác):

| xt | ds | Abt | Ls,tt | acrc dài hạn | acrc ngắn hạn |
|---|---|---|---|---|---|
| yt | lớn nhất (20) | 48 295 | 332,7 | 0,017062 | 0,031246 |
| 0,5h | lớn nhất (20) | 50 000 | 344,5 | 0,017664 | 0,032349 |
| yt | tương đương Σn·d²/Σn·d (19,25) | 48 295 | 320,3 | 0,016422 | 0,030075 |
| 0,5h | tương đương (19,25) | 50 000 | 331,6 | 0,017002 | 0,031136 |
| yt | nhỏ nhất (18) | 48 295 | 299,5 | 0,015356 | 0,028122 |
| 0,5h | nhỏ nhất (18) | 50 000 | 310,0 | 0,015898 | 0,029114 |

**Cách xác định N1, N3 từ DCE (bản cũ, thay bằng bài thử 2):** anh nhập thử vào DCE dầm b×h = 300×400, B25, lớp bảo vệ 30, đai Ø8; thép dưới (chịu kéo, M dương) **lớp 1: 4T22, lớp 2: 2T16**; thép trên 2T14. Đọc ở sheet thuyết minh ba giá trị Abt, Ls,tt, yt gửi em. Với dầm này yt ≈ 189 ≠ 0,5h = 200 và Ls không bị kẹp, nên các cách cho kết quả khác nhau:

| xt | ds | Abt (mm²) | Ls,tt (mm) |
|---|---|---|---|
| yt | lớn nhất (22) | 56 695 | 324 |
| yt | tương đương Σn·d²/Σn·d (20,4) | 56 695 | 301 |
| yt | nhỏ nhất (16) | 56 695 | 236 |
| 0,5h | lớn nhất (22) | 60 000 | 343 |
| 0,5h | tương đương (20,4) | 60 000 | 318 |
| 0,5h | nhỏ nhất (16) | 60 000 | 250 |

(Tính với Eb = 30 000, a = 59,2 mm. Nếu a của DCE khác một chút thì số lệch nhẹ nhưng vẫn phân biệt được.) Em không tự chạy DCE (kiến trúc mục 13).

## 8. Cột trong bảng tính

Cột hiện: M_dh, M_tt, Mcrc, acrc dài hạn, acrc ngắn hạn, giới hạn, kết luận (theo thép trên và thép dưới). Cột ẩn: nhóm "Tiết diện nguyên" (al, Ared, St_red, yt, I, Is, Is', Ired, Wred, Wpl), nhóm "Tiết diện nứt" (Eb_red, als1, mu, mu', xm, Icr, σs), nhóm "Bề rộng vết nứt" (xt, Abt, Ls, ψs, φ1, φ2, acrc1, acrc2, acrc3).
