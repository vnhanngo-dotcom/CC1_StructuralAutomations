# B01 Dầm BTCT — Phần 0: tổng quan, đơn vị, lựa chọn phương pháp (ACI 318-19)

> Trạng thái: **Chờ duyệt G0**. Người lập: Đức, ngày 16/12/2026. Người duyệt: Nhân.
> Bảng tính: `templates/ACI/B01_ACI_RCBeam.xlsx` (số 1201), bản b1. Bảng tính chưa có: làm ở việc D-03, sau khi tài liệu này qua G0.
> Nguồn: ảnh trang PDF `ACI-318M-19-Metric.pdf`: ACI 318-19 bản **hệ SI** (ACI 318M-19), thư viện tiêu chuẩn Mỹ CC1 `2114_TieuChuanMy/ACI318/`, bản sao cục bộ `docs/tieu-chuan/ACI/` (không đưa lên git). Cột "Trang" trong mọi phần là **số trang của file PDF**. Số in trên trang nhỏ hơn 2 (ví dụ trang PDF 406 in số 404). Phần điều khoản của bản SI và bản Inch-Pound đánh số trang trùng nhau.
> Tài liệu chỉ ghi số điều khoản và công thức để dựng bảng tính. Không chép lời văn tiêu chuẩn. Khi cần đối chiếu, mở đúng trang PDF.

## Các phần

| Phần | File | Nội dung |
|---|---|---|
| 0 | `B01_ACI_00_TongQuan.md` | Phạm vi, đơn vị, quy ước dấu, nhập nội lực, lựa chọn phương pháp, kiểm tra, giới hạn |
| 1 | `B01_ACI_01_Uon.md` | Vật liệu, hình học, sức kháng uốn φMn, hệ số φ, cốt thép tối thiểu |
| 2 | `B01_ACI_02_Cat.md` | Sức kháng cắt φVn, Vc có hệ số kích thước, Av,min, bước đai tối đa |
| 3 | `B01_ACI_03_Xoan.md` | Xoắn ngưỡng, cốt đai và cốt dọc chịu xoắn, giới hạn tiết diện |
| 4 | `B01_ACI_04_Vong.md` | Độ võng tức thời và dài hạn, Ie, giới hạn Bảng 24.2.2 |
| 5 | `B01_ACI_05_CauTao.md` | Phân bố cốt thép chống nứt, khoảng hở, lớp bảo vệ, thép giá, thép nén |
| 6 | `B01_ACI_06_SoLieuLuaChon.md` | Phụ lục G0: kết quả 10 ca kiểm nháp theo từng phương án L, sinh bằng `tools/aci/bang_lua_chon_b01.py` |

## 1. Phạm vi

- Dầm bê tông cốt thép **không ứng suất trước**, đổ tại chỗ, **bê tông nặng thường** (λ = 1,0), tiết diện **chữ nhật đặc**.
- Uốn một phương (M3), cắt một phương (V2), xoắn (T). Mỗi dầm ba mặt cắt Start, Mid, End; mỗi mặt cắt hai hàng: mô men âm (thép trên kéo) và mô men dương (thép dưới kéo). Giống bộ TCVN.
- Lực dọc nhỏ: áp dụng khi `Pu < 0,10·f'c·Ag` (§9.5.2.1). Bảng tính tính tỉ số này và gắn nhãn **VƯỢT PHẠM VI** khi không thỏa; khi đó dầm phải tính như cấu kiện chịu nén uốn (§22.4), làm bằng C01.
- Tiêu chuẩn: ACI 318-19, chương 9 (dầm), 19, 20, 21, 22, 24, 25. Tổ hợp tải theo ASCE 7-22 §2.3, §2.4 làm trong ETABS; bảng tính chỉ nhận nội lực bao.

**Không áp dụng cho:**

| Trường hợp | Điều khoản | Xử lý |
|---|---|---|
| Dầm chữ T, chữ L (cánh tham gia chịu nén, xoắn) | §6.3.2, §9.2.4 | Làm sau (mục 7). Bảng tính lấy b = bw, bỏ qua cánh: thiên an toàn cho uốn dương |
| Dầm cao, `ℓn ≤ 4h` | §9.9 | Mã B02. Bảng tính gắn nhãn khi `L/h ≤ 4` |
| Dầm hệ khung chịu động đất (khung đặc biệt, trung gian) | Chương 18 | Để bản sau, theo danh mục bảng tính |
| Ứng suất trước, bê tông nhẹ, tiết diện rỗng | §22.5.6, §19.2.4, §22.7.4.1(b) | Không làm |
| Neo, nối, cắt thép | §25.4, §25.5, §9.7.3 | Không làm trong B01 |

## 2. Đơn vị

Kiến trúc mục 3: nhập và hiển thị SI. Bản SI của ACI 318-19 viết mọi công thức theo N, mm, MPa, nên bảng tính tính trực tiếp theo công thức in trong bản SI (lựa chọn L1, mục 4), không cần cột trung gian đơn vị Anh.

| Đại lượng | Nhập, hiển thị | Trong công thức | Đổi khi tính |
|---|---|---|---|
| Chiều dài, khoảng cách đai | mm | mm | — |
| Diện tích | mm² | mm² | — |
| Ứng suất, cường độ | MPa | MPa (N/mm²) | — |
| Lực | kN | N | × 1000 |
| Mô men | kN·m | N·mm | × 10⁶ |
| Nhịp | m | mm | × 1000 |

`√f'c` trong mọi công thức là căn của f'c tính bằng MPa, kết quả cũng mang đơn vị MPa (bản SI viết như vậy, ví dụ `0,17·λ·√f'c·bw·d` cho ra N). Hai hệ số đổi lực, mô men đặt ở sheet tham số dưới dạng vùng tên `DV_kN_N = 1000`, `DV_kNm_Nmm = 1000000`. Công thức Excel chỉ nhân, chia với các vùng tên này.

Hệ số trong bản SI là **quy đổi gần đúng** của bản Inch-Pound (ví dụ `0,17·√f'c` [MPa] thay cho `2·√f'c` [psi], chênh 2,4 %). Kết quả hai bản lệch nhau vài phần trăm; bảng tính theo bản SI. Bảng so sánh ở `B01_ACI_06_SoLieuLuaChon.md`.

## 3. Quy ước dấu và nhập nội lực

- Nhập nội lực theo dấu ETABS (kiến trúc mục 3): `M3 < 0` thép **trên** kéo, `M3 > 0` thép **dưới** kéo; `P < 0` là nén. Cắt, xoắn lấy trị tuyệt đối.
- **Luồng nhập (lựa chọn L11):** giữ luồng hai bước của bộ TCVN (`B01_TCVN_06_NhapNoiLuc.md`): ba sheet thô `BEAM FORCES` (tổ hợp bao cường độ), `BEAM FORCES TT` (bao tải sử dụng toàn phần), `BEAM FORCES DH` (bao tải sử dụng dài hạn), lọc vào `LocNoiLuc` theo vùng Start, Mid, End. Trong ACI, `TT` là tải sử dụng D + L, `DH` là tải sử dụng dài hạn (D cộng phần L dài hạn). Chỉ dùng chung bố cục dữ liệu; công thức tính tách riêng (kiến trúc mục 3: các gói không dùng chung công thức).
- Mô men, lực cắt, xoắn tại gối: lấy tại station đầu, cuối của phần tử ETABS sau khi lọc. §9.4.2.1, §9.4.3.1, §9.4.4.2 cho phép lấy tại mép gối; nếu mô hình ETABS có đoạn cứng đầu dầm thì station đầu, cuối là mép gối. Không giảm lực cắt về mặt cắt cách mép gối d (lựa chọn L6).

## 4. Lựa chọn phương pháp

Mỗi chỗ tiêu chuẩn cho phép nhiều cách hoặc không nói rõ. Cột "Chọn" là đề xuất của người lập; Nhân chốt ở G0.

| # | Vấn đề | Phương án | Chọn | Lý do | Người chốt, ngày |
|---|---|---|---|---|---|
| L1 | Hệ đơn vị khi tính | (A) đổi đầu vào sang Inch-Pound, tính theo bản Inch-Pound, đổi kết quả về SI; (B) tính trực tiếp SI theo bản hệ SI ACI 318-19 (ACI 318M-19) | B | Công ty đã có bản SI chính thức (17/12/2026). Công thức trong bảng tính trùng chữ in trong bản SI, nhập và hiển thị SI không cần đổi đơn vị, dễ kiểm tay theo số liệu Việt Nam. Thay quyết định A ngày 16/12 (D-01) | Đức đề nghị 17/12/2026; **chờ Nhân xác nhận** (thay quyết định 16/12) |
| L2 | Sức kháng uốn khi có thép nén | (A) tương thích biến dạng, ứng suất thép nén `fs' = Es·εs' ≤ fy`, giải c dạng kín; (B) giả thiết thép nén chảy dẻo; (C) bỏ qua thép nén | A | §22.2 yêu cầu tương thích biến dạng; (B) sai khi d' lớn so với c; (C) quá an toàn cho dầm cốt kép. Xem phần 1 mục 3.3 | |
| L3 | Hệ số φ trong vùng chuyển tiếp | (A) nội suy theo εt, Bảng 21.2.2(d); (B) lấy 0,65 như vùng nén khống chế (chú thích [1] Bảng 21.2.2) | A | Theo đúng bảng. Dầm phải tension-controlled theo §9.3.3.1 nên vùng chuyển tiếp đã bị gắn nhãn KHÔNG ĐẠT; φ nội suy chỉ để báo số | |
| L4 | Biến dạng chảy εty | (A) `fy/Es`; (B) 0,002 cho Grade 420 (§21.2.2.1) | A | Dùng được cho mọi cấp thép, kể cả 280, 420, 520 MPa | |
| L5 | Hệ số an toàn uốn hiển thị | (A) `FS = φMn/|Mu|` theo thép đã chọn, kèm `As,req` để tham khảo; (B) `FS = As,prov/As,req` | A | ACI viết điều kiện thiết kế dạng `φMn ≥ Mu` (§9.5.1.1). As,req một lớp thép chỉ đúng khi không cần thép nén; dầm cốt kép thì (B) không có nghĩa | |
| L6 | Mặt cắt tính cắt, xoắn gần gối | (A) lấy Vu, Tu tại mép gối; (B) lấy tại d từ mép gối khi thỏa §9.4.3.2 | A | (B) cần biết vị trí tải tập trung và kiểu gối, bảng tính không có dữ liệu này. (A) thiên an toàn | |
| L7 | Vc khi `Av ≥ Av,min` | (A) Bảng 22.5.5.1(a): `0,17·λ·√f'c·bw·d`; (B) Bảng 22.5.5.1(b): `0,66·λ·ρw^(1/3)·√f'c·bw·d`; (C) lớn hơn của (a), (b) | C | Bảng ghi "Either of" nên dùng bên nào cũng được, lấy lớn hơn vẫn đúng tiêu chuẩn. Cần Nhân chốt vì (C) kém an toàn hơn (A) khi ρw lớn | |
| L8 | ρw và d khi tính cắt, xoắn | (A) thép kéo, d theo dấu mô men của hàng tính; (B) mỗi mặt cắt một hàng cắt, `d = min(d_tren, d_duoi)`, `ρw = min(As_tren, As_duoi)/(bw·d)` | B | Lực cắt và mô men bao không xảy ra đồng thời (giống ghi chú ở `B01_TCVN_06` mục 2); lấy nhỏ hơn thì thiên an toàn và không phải ghép V với M | |
| L9 | Lực dọc Nu trong Vc, Tth | (A) bỏ qua (Nu = 0); (B) lấy P cùng hàng ETABS; (C) chỉ lấy khi kéo, bỏ qua khi nén | C | Nén làm tăng Vc, kéo làm giảm. Dầm trong sàn có thể chịu kéo; lấy kéo, bỏ nén là thiên an toàn | |
| L10 | Ngoại lệ Bảng 9.6.3.1 (không cần Av,min) | (A) không áp dụng; (B) áp dụng khi h ≤ 250 mm, hoặc dầm liền sàn thỏa điều kiện | A | Bảng tính không biết dầm có liền sàn hay không; thiên an toàn | |
| L11 | Luồng nhập nội lực | (A) giống TCVN: ba sheet bao ETABS, lọc vào `LocNoiLuc`; (B) nhập tay từng mặt cắt | A | Kỹ sư dùng một quy trình cho cả hai bộ; công cụ lọc đã có | |
| L12 | Giảm Tu theo xoắn tương thích (§22.7.3.2) | (A) không giảm, thiết kế cho Tu; (B) tham số bật giảm về φTcr | A, có tham số để kỹ sư bật B | Giảm Tu đòi phân phối lại mô men cho cấu kiện lân cận (§22.7.3.3), bảng tính không làm được. Kỹ sư bật khi biết dầm chịu xoắn tương thích | |
| L13 | Góc θ, diện tích Ao khi tính xoắn | (A) θ = 45°, Ao = 0,85·Aoh; (B) θ, Ao theo phân tích | A | §22.7.6.1.1 và §22.7.6.1.2(a) cho phép, dùng phổ biến | |
| L14 | Cốt dọc chịu xoắn Al đã có | (A) tổng thép dọc trừ thép uốn yêu cầu: `Al,prov = As,top + As,bot + As,side − As,req,top − As,req,bot`; (B) chỉ thép giá hai bên | A | §9.5.4.3 cộng thép xoắn vào thép uốn tại cùng mặt cắt; thép trên, dưới thường dư so với uốn. Không dùng giảm Al ở vùng nén (§9.5.4.5) | |
| L15 | Ie khi tính võng | (A) Ie tại giữa nhịp (§24.2.3.7); (B) trung bình gối và giữa nhịp (§24.2.3.6) | A | Dầm lăng trụ, tiêu chuẩn cho phép; ít đầu vào | |
| L16 | Võng: nguồn độ võng | (A) tính trong bảng bằng công thức đàn hồi nhịp tải đều có mô men hai đầu, dùng Ie; (B) lấy độ võng từ ETABS, SAFE | A để kiểm sơ bộ; kết quả chính lấy từ ETABS/SAFE | Giống quyết định của bộ TCVN (`B01_TCVN_04` mục 0): phần võng trong bảng chỉ kiểm sơ bộ | |
| L17 | fs khi kiểm phân bố thép (§24.3.2) | (A) `fs = (2/3)·fy`; (B) tính từ mô men sử dụng | A | §24.3.2.1 cho phép; không cần phân tích tiết diện nứt cho mọi mặt cắt | |
| L18 | Cỡ thép theo ACI (No. 10, No. 13…, tên hệ SI) khi dùng thép Việt Nam | (A) so đường kính danh nghĩa mm với cỡ thép ASTM tương ứng (No. 10 = 9,5 mm; No. 13 = 12,7 mm; No. 16 = 15,9 mm; No. 19 = 19,1 mm; No. 32 = 32,3 mm; No. 36 = 35,8 mm); (B) xếp thanh Việt Nam vào cỡ ASTM gần nhất (Ø10 → No. 10, Ø16 → No. 16…) | A | Dự án Việt Nam dùng thép Ø10…Ø32. Đường kính danh nghĩa theo ASTM A615M. Lưu ý: theo A, Ø16 (16 mm > 15,9 mm) rơi vào nhóm No. 19, Ø10 vào nhóm No. 13; B gần thực tế hơn. Chốt khi làm 0003 | |
| L19 | fy, fyt vượt giới hạn Bảng 20.2.2.4(a) | (A) dùng `min(fy, giới hạn)` khi tính và gắn nhãn; (B) báo lỗi, không tính | A | Bảng tính vẫn ra số, kỹ sư thấy nhãn. Giới hạn: uốn 690 MPa; cắt, xoắn 420 MPa; As,min dùng fy ≤ 550 MPa (§9.6.1.2) | |
| L20 | §9.6.1.3 (bỏ qua As,min khi As ≥ 4/3 As cần) | (A) áp dụng; (B) không áp dụng | A | Tiêu chuẩn cho phép, tránh báo không đạt ở mặt cắt mô men nhỏ | |
| L21 | Ie cho tải dài hạn | (A) dùng Ie tính với tải toàn phần cho cả tải dài hạn; (B) tính Ie riêng với mô men dài hạn | A | Tiết diện đã nứt dưới tải lớn nhất thì không phục hồi độ cứng; (B) cho Ie lớn hơn, võng nhỏ hơn, kém an toàn | |
| L22 | Độ võng tức thời do L (Bảng 24.2.2, `ℓ/360`) | (A) `Δ_TT − Δ_DH`, đề nghị tổ hợp DH của ACI chỉ gồm D và phần L dài hạn; (B) thêm sheet `BEAM FORCES D` để tính `Δ_(D+L) − Δ_D` đúng nghĩa | A | Giữ ba sheet nhập như bộ TCVN. Khi DH có phần L dài hạn thì (A) nhỏ hơn võng do toàn bộ L; bảng tính ghi rõ điều này ở nhãn. Nhân chọn (B) nếu muốn đúng chữ | |

## 5. Kiểm tra

**T1 kiểm nhanh** (kiến trúc mục 4: khối Whitney một phương):

| Đại lượng | Cách T1 | Khoảng lệch chấp nhận T3 / T1 |
|---|---|---|
| Uốn | Khối Whitney, chỉ thép kéo, φ = 0,9: `a1 = As·fy/(0,85·f'c·b)`, `φMn1 = 0,9·As·fy·(d − a1/2)` | 0,95 – 1,25 (tạm; thép nén làm T3 lớn hơn; T3 < T1 khi φ < 0,9). Chốt lại khi có ca kiểm G2 |
| Cắt | `φVn1 = 0,75·(0,17·√f'c·bw·d + Av·fyt·d/s)` | 0,80 – 1,20 (tạm; lệch do λs, ρw, L7) |
| Chiều cao dầm | Bảng 9.3.1.1: `L/16` (đơn giản), `L/18,5` (một đầu liên tục), `L/21` (hai đầu liên tục), `L/8` (công xôn), nhân `(0,4 + fy/700)` khi fy ≠ 420 MPa (§9.3.1.1.1), trang 131 | Chỉ báo: h nhỏ hơn thì phải tính võng (§9.3.2.1) |

Bảng tính hiện T3/T1 từng hàng; ngoài khoảng thì gắn nhãn **XEM LẠI**, không kết luận.

**T2:** sheet `TM_Uon`, `TM_Cat`, `TM_Xoan`, `TM_Vong` cho một dầm, một mặt cắt, một hàng do người dùng chọn: hiện ký hiệu, công thức, giá trị (N, mm, MPa; kết quả kN, kN·m), điều khoản theo các bảng "Các bước tính" của từng phần.

**Ca kiểm (G2, việc D-04)** trong `tests/cases/ACI/B01/`:

| Ca | Loại | Nguồn đề xuất |
|---|---|---|
| Dầm cốt đơn, uốn và cắt thường | Ca chuẩn | `tinh_tay` |
| Dầm cốt kép, thép nén chưa chảy | Ca biên: cốt kép (QD03 mục 3) | `doc_lap` (chương trình Python độc lập `tools/aci/b01_ref.py`) |
| M = 0 | Ca biên | `tinh_tay` |
| Lực cắt lớn, đai dày, `Vs > 0,33·√f'c·bw·d` | Ca biên | `tinh_tay` |
| Có xoắn, `Tu > φTth` | Ca biên | `doc_lap` |
| Vùng chuyển tiếp φ, `εt < εty + 0,003` | Ca biên riêng của ACI | `doc_lap` |
| `Av < Av,min`, d lớn (λs < 1) | Ca biên riêng của ACI | `tinh_tay` |
| Xoắn với đai 4 nhánh (phần 3 bước 18) | Ca biên | `tinh_tay` |
| Một thanh ở mép kéo (§24.3.3); As < As,min nhưng ≥ (4/3)·As,req (§9.6.1.3) | Ca biên | `tinh_tay` |
| Võng khi `Ma ≤ (2/3)·Mcr` (Ie = Ig) | Ca biên | `tinh_tay` |

Dung sai đề xuất: tương đối 0,5 % cho kết quả trung gian và cuối. Nhân chốt cùng các ca.

**Đối chiếu ngoài (G3):** ETABS Concrete Frame Design theo ACI 318-19 trên một bộ số dự án thật. Chênh lệch đã biết trước: ETABS có thể dùng Vu tại d từ mép gối, Vc khác L7, và ρw khác L8; sẽ ghi vào bảng chênh lệch khi làm.

## 6. Giới hạn và việc chưa làm

- Dầm chữ T, chữ L; chương 18 (động đất); dầm cao.
- Neo, nối thép, cắt thép theo biểu đồ bao (§9.7.3).
- Giảm cốt dọc chịu xoắn ở vùng nén (§9.5.4.5).
- Võng do co ngót, từ biến tính chi tiết; võng công xôn.
- Thép giá chịu lực khi tính φMn (§9.7.2.3 cho phép nếu phân tích tương thích biến dạng): không tính, chỉ kiểm bố trí.
- Cắt hai phương (§22.5.1.10, §22.5.1.11): dầm chỉ tính V2. Gắn nhãn khi V3 từ ETABS khác 0 đáng kể (ngưỡng chốt ở D-03).

## 7. Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 16/12/2026 | Đức | Bản đầu, chờ duyệt G0 |
| b2 | 17/12/2026 | Đức | Chuyển sang bản hệ SI ACI 318M-19 (L1 = B): mục 2 đơn vị, hệ số trong công thức, giới hạn L18, L19, T1 |
| b3 | 17/12/2026 | Đức | L7: phương án (A), (B) ghi lại công thức bản SI (còn sót công thức Inch-Pound `2λ√f'c`) |
| b4 | 18/12/2026 | Đức | Mục 5: thêm 3 ca biên (xoắn đai 4 nhánh, một thanh ở mép kéo, võng Ie = Ig) |
