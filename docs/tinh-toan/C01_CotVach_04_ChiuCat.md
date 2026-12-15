# C01 Cột, vách — kiểm tra chịu cắt

> Trạng thái: **phương pháp đã chốt (C1–C4, 07/12/2026)**; đã đưa vào bảng tính bằng Bước 4 của `tools/c01/dung_rev05.ps1`, phát hành trong **Column-Rev06** (`tools/c01/dung_rev06.ps1`), xem mục 6.
>
> Căn cứ: TCVN 5574:2018 mục 8.1.3, đọc từ ảnh trang PDF (trang in 70–73). Cấu tạo cốt đai lấy theo mục 10.3.4.
> Tài liệu Nga để tham khảo những chỗ TCVN không nói: SP 63.13330.2018 sửa đổi số 2 (2022), điều 8.1.34 (https://meganorm.ru/mega_doc/dop_fire/postanovlenie_sedmogo_arbitrazhnogo_apellyatsionnogo_suda_ot_532/0/sp_63_13330_2018_svod_pravil_betonnye_i_zhelezobetonnye.html); Пособие к СП 52-101-2003, mục 3.31 và 3.71 (https://files.stroyinf.ru/Data2/1/4293851/4293851498.htm).
> Cách DCE làm và các lỗi S4, S8, S13, S18, S20, H6: xem [C01_CotVach_00_GiongDCE.md](C01_CotVach_00_GiongDCE.md), mục 5.
>
> Bảng tính chỉ đưa ra số và tỉ số Q/[Q]; kỹ sư kiểm và quyết định.

## 1. Phương cắt và số nhánh đai

Theo quy ước trục của bảng: Cx = t2 (đi với M2), Cy = t3 (đi với M3). Trong ETABS, V2 đi cùng M3, V3 đi cùng M2.

| Lực cắt | Lực ETABS | b | h | Số nhánh đai kể vào |
|---|---|---|---|---|
| Qx, song song X | V3 | Cy | Cx | nswX: số nhánh đai **song song X** |
| Qy, song song Y | V2 | Cx | Cy | nswY: số nhánh đai **song song Y** |

**Nhánh đai thật:** số đoạn đai song song với phương lực cắt, cắt qua vết nứt nghiêng. Anh đếm trên bản vẽ bố trí rồi nhập vào.

- Đai kín ngoài: 2 nhánh mỗi phương.
- Mỗi đai lồng trong: thêm 2 nhánh theo phương của nó.
- Mỗi đai móc (đai C): thêm 1 nhánh.
- Đai xiên (hình thoi): không kể.

DCE chỉ kể 2 nhánh đai ngoài (H6).

## 2. Công thức (cách đơn giản, điều kiện (93))

| Bước | Công thức | Điều TCVN |
|---|---|---|
| Chiều cao làm việc | h0 = h − c − dsw − d/2 (c đo tới mép ngoài cốt đai) | |
| Ứng suất do lực dọc | σ = \|N\|/A khi μ ≤ 3 %. Khi μ > 3 %: σ = \|N\|/(A + (Es/Eb)·As) | 8.1.3.3.2 |
| φn khi nén (σm) | 1 + σm/Rb khi σm ≤ 0,25Rb; 1,25 khi ≤ 0,75Rb; 5(1 − σm/Rb) khi ≤ Rb | 8.1.3.3.2 |
| φn khi kéo (σt) | 1 − σt/(2Rbt) khi 0 < σt ≤ Rbt | 8.1.3.3.2 |
| Dải bê tông nghiêng | Q ≤ 0,3·**φn**·Rb·b·h0 | (88) |
| Bê tông | Qb,1 = 0,5·**φn**·Rbt·b·h0 | (94) |
| Lực trong đai trên 1 mm | qsw = Rsw·n·Asw/s | (92) |
| Đai | Qsw,1 = qsw·h0 | (95) |
| Khả năng | [Q] = Qb,1 + Qsw,1; tỉ số Q/[Q] | (93) |
| Điều kiện kể đai | qsw ≥ 0,25·Rbt·b | (96) |
| Bước đai lớn nhất | s ≤ Rbt·b·h0²/Q. Không đạt thì Qsw,1 = 0 | (98) và câu sau (98) |
| Cấu tạo khi bê tông không đủ chịu | Khi Q > Qb,1: s ≤ 0,5h0 và s ≤ 300 | 10.3.4.3 |

N lấy theo dấu ETABS: âm là nén, dương là kéo.

### 2.1 φn chỉ nhân vào (88), (90), (94)

Theo câu đầu 8.1.3.3.2, φn nhân vào vế phải của (88), (90) và (94), **không** nhân vào chỗ nào khác:

| Nhân φn | Không nhân φn |
|---|---|
| (88) dải bê tông nghiêng | (92) qsw, (95) Qsw,1 |
| (90) Qb, cách tổng quát (không dùng) | (96) 0,25·Rbt·b |
| (94) Qb,1 | (97) Qb khi không đạt (96) |
| | (98) bước đai lớn nhất |

Sau khi nhân φn **không kẹp lại** Qb,1 trong khoảng [0,5; 2,5]·Rbt·b·h0. DCE có kẹp lại nên φn < 1 không có tác dụng (S8).

### 2.2 Bước đai

Lực cắt cột không đổi theo chiều cao, nên bảng tính tính [Q] với cả bước vùng đầu cột s1 và bước vùng giữa cột s2. Bước s2 thường quyết định.

## 3. Các điểm cần chốt

### C1. Hệ số gần gối a — **đã chốt 07/12/2026: không dùng**

Cột không có lực tập trung gần gối. Không nhân Qb,1 với 2,5/(a/h0), không nhân Qsw,1 với a/h0. DCE có dùng.

### C2. Kéo lớn, σt > Rbt — **đã chốt 07/12/2026: theo SP 63.13330.2018 sửa đổi 2**

Mọi trường hợp chịu kéo dùng φn = 1 − σt/(2Rbt) ≥ 0. φn vẫn nhân vào (88), (94) như TCVN.

Khi σt > Rbt, bảng tính **phải hiện ô cảnh báo** (chữ đỏ): "σt > Rbt: ngoài phạm vi TCVN 5574:2018 8.1.3.3.2, φn tạm lấy theo SP 63.13330.2018 (sửa đổi 2) 8.1.34". Lý do: cận này TCVN không có, đang mượn tạm tiêu chuẩn Nga.

TCVN 5574:2018 (8.1.3.3.2) và bản gốc SP 63.13330.2018 ban đầu chỉ cho công thức φn khi 0 < σt ≤ Rbt.

**SP 63.13330.2018, sửa đổi số 2 (Приказ Минстроя N 965/пр, 20/01/2022)** viết lại điều 8.1.34. Em đọc từ ảnh công thức trên meganorm.ru, ngày 07/12/2026:

| Trường hợp | SP 63, sửa đổi 2 (2022) | TCVN 5574:2018 |
|---|---|---|
| Nén, σ ≤ 0,25Rb | 1 + σ/Rb | 1 + σ/Rb |
| Nén, 0,25Rb < σ ≤ 0,5Rb | 1,25 | 1,25 |
| Nén, 0,5Rb < σ ≤ 0,75Rb | **2,5·(1 − σ/Rb) ≥ 0** | 1,25 |
| Nén, 0,75Rb < σ ≤ Rb | 2,5·(1 − σ/Rb) ≥ 0 | 5·(1 − σ/Rb) |
| **Kéo** | **1 − σt/(2Rbt) ≥ 0, không giới hạn σt** | 1 − σt/(2Rbt), chỉ khi σt ≤ Rbt |
| φn nhân vào | Nén: dải nghiêng (8.55) và Qb (8.57), (8.61). **Kéo: chỉ Qb (8.57), (8.61), không giảm dải nghiêng** | (88), (90), (94), cả nén lẫn kéo |
| σ | N/Ared, Ared = A + (α/νb)·As; được bỏ thép khi μ ≤ 3 % | Được bỏ thép khi μ ≤ 3 % |

Nghĩa là Nga kéo dài đúng đường thẳng của TCVN rồi chặn dưới bằng 0:

| σt | 0,5Rbt | 1,0Rbt | 1,5Rbt | ≥ 2,0Rbt |
|---|---|---|---|---|
| φn = max(0; 1 − σt/(2Rbt)) | 0,75 | 0,50 | 0,25 | **0** (Qb = 0) |

Пособие к СП 52-101-2003 (mục 3.71, công thức (3.143), bộ quy chuẩn cũ) dùng công thức khác: Qb chia cho 1 + N/(1,5·Rbt·A). SP 63 sửa đổi 2 không dùng cách này.

**Đề xuất:**
- σt ≤ Rbt: lấy theo TCVN.
- σt > Rbt: φn = max(0; 1 − σt/(2Rbt)), theo SP 63.13330.2018 sửa đổi 2, điều 8.1.34.
  - Cùng một công thức với TCVN nên không nhảy bậc.
  - Có nguồn in rõ ràng.
  - Kèm dòng ghi chú: "σt > Rbt: ngoài phạm vi TCVN 8.1.3.3.2, φn lấy theo SP 63.13330.2018 (sửa đổi 2) 8.1.34".
- Phần nén và dải nghiêng (88): vẫn theo TCVN. Hai chỗ SP 63 sửa đổi 2 khác TCVN (nén khi σ > 0,5Rb; không giảm (88) khi kéo) chỉ ghi lại để anh biết, không dùng.

### C3. Không đạt điều kiện (96) — **đã chốt 07/12/2026: giống DCE, bỏ hết đai (cách A)**

Khi qsw < 0,25·Rbt·b thì Qsw,1 = 0, [Q] = Qb,1. Không dùng (97). Bảng tính ghi lý do ở hàng Qsw,1: "Không đạt (96): không kể đai".

Phần phân tích dưới đây giữ lại để tham khảo.

- (96) qsw ≥ 0,25·Rbt·b: đai quá thưa hoặc quá nhỏ so với bề rộng b thì TCVN **không cho kể đai**, Qsw,1 = 0, chỉ còn bê tông.
- TCVN cho phép vẫn kể đai nếu **giảm phần bê tông** theo (97). Пособие (mục 3.31) giải thích cách giảm: thay Rbt·b bằng 4·qsw, tức là lấy Rbt·b vừa đúng bằng mức làm (96) thành đẳng thức. Theo cách đơn giản (94), Qb,1 = 0,5·4·qsw·h0 = 2·qsw·h0.

Ví dụ: Qx nén ở mục 4, bước giữa đổi từ 200 thành 205. qsw = 166,7 < 170,6 nên không đạt (96).

| Cách | Qb,1 (kN) | Qsw,1 (kN) | [Q] (kN) |
|---|---|---|---|
| Đạt (96), s = 200 (để so) | 107,5 | 43,1 | 150,6 |
| A. Bỏ đai (như DCE) | 107,5 | 0 | 107,5 |
| B. Kể đai theo (97) | 2·166,7·252 = 84,0 | 42,0 | 126,0 |

Mức giảm từ 150,6 xuống 107,5 là cái "tụt bậc" DCE gặp ở cột C14 (S20). Cách B giảm mượt hơn.

**Đề xuất:** dùng cách B; ngoài ra bảng tính hiện dòng "Không đạt (96): kể đai theo (97)".

**Câu hỏi còn mở:** Qb theo (97) có nhân φn không?
- Không nhân: đúng theo chữ "φn chỉ nhân vào (88), (90), (94)".
- Có nhân: theo lý lẽ (97) là công thức thay cho (90).
- Khác nhau khi cột chịu kéo: không nhân thì Qb lớn hơn, kém an toàn hơn.

### C4. Rb, Rbt dùng khi tính cắt — **đã chốt 07/12/2026: giống phần nén uốn**

Rb = Rb·γb1·γb3 (B22.5: 11,05), dùng cho (88) và σm/Rb. Rbt = Rbt·γb1 (0,975), γb3 không nhân Rbt.

Bê tông B22.5 trong `TinhCot` có:

| | Bảng TCVN | γb1 | γb3 (đổ theo phương đứng) | Đang dùng cho nén uốn |
|---|---|---|---|---|
| Rb | 13,0 | 1,0 | 0,85 | Rb·γb1·γb3 = **11,05** |
| Rbt | 0,975 | 1,0 | không áp (γb3 chỉ cho Rb, 6.1.2.3) | **0,975** |

Phần cắt dùng Rb ở hai chỗ: (88) dải bê tông nghiêng, và σm/Rb khi tính φn. Hai cách:

| | Rb = 11,05 (đề xuất) | Rb = 13,0 (như DCE) |
|---|---|---|
| Lý do | Cùng một bê tông, cùng các hệ số γb như phần nén uốn | DCE chỉ áp 0,85 khi nén uốn (S6) |
| Qy nén: σm/Rb | 3,757/11,05 = 0,34 → φn = 1,25 | 3,757/13,0 = 0,29 → φn = 1,25 |
| Qy nén: (88) (kN) | 0,3·1,25·11,05·300·652 = 810,5 | 0,3·1,25·13,0·300·652 = 953,5 |

Rbt lấy 0,975·γb1, không nhân 0,85.

## 4. Ví dụ

### 4.1 Số liệu

Cột đang nhập trong sheet `TinhCot`. Cốt đai lấy theo giá trị mặc định trong kế hoạch khai báo đai.

| Đại lượng | Giá trị |
|---|---|
| Bê tông | B22.5: Rb = 13,0 × 0,85 = 11,05 MPa; Rbt = 0,975 MPa |
| Tiết diện | Cx × Cy = 300 × 700, A = 210 000 mm² |
| Thép dọc | 16Ø20 (nX = 3, nY = 7), μ = 2,39 % ≤ 3 % → σ tính không kể thép |
| Lớp bảo vệ tới mép đai | c = 30 mm |
| Cốt đai | Ø8 CB240-T, Rsw = 170 MPa, Asw = 50,3 mm² |
| Số nhánh | nswX = 4 (song song X), nswY = 2 (song song Y) |
| Bước đai | s1 = 100 (đầu cột), s2 = 200 (giữa cột) |
| Lực cắt | V3 = 60 kN → Qx; V2 = 120 kN → Qy |
| Lực dọc | Trường hợp nén P = −789 kN; trường hợp kéo P = +150 kN |

### 4.2 Kết quả với bước giữa cột s2 = 200

| Đại lượng | Qx, nén | Qy, nén | Qx, kéo | Qy, kéo |
|---|---|---|---|---|
| b × h (mm) | 700 × 300 | 300 × 700 | 700 × 300 | 300 × 700 |
| h0 = h − 30 − 8 − 10 | 252 | 652 | 252 | 652 |
| σ (MPa) | 789 000/210 000 = 3,757 (nén) | 3,757 (nén) | 150 000/210 000 = 0,714 (kéo) | 0,714 (kéo) |
| φn | σ/Rb = 0,34 → **1,25** | 1,25 | 1 − 0,714/1,95 = **0,634** | 0,634 |
| (88): 0,3·φn·Rb·b·h0 (kN) | 731,0 | 810,5 | 370,6 | 410,9 |
| Q / (88) | 0,082 | 0,148 | 0,162 | 0,292 |
| qsw = 170·n·50,3/200 (N/mm) | n = 4: 170,9 | n = 2: 85,5 | 170,9 | 85,5 |
| (96): 0,25·Rbt·b (N/mm) | 170,6 → kể đai (sát ngưỡng) | 73,1 → kể đai | 170,6 → kể đai | 73,1 → kể đai |
| (98): s,max = Rbt·b·h0²/Q (mm) | 722 ≥ 200 | 1036 ≥ 200 | 722 | 1036 |
| Qb,1 = 0,5·φn·Rbt·b·h0 (kN) | 107,5 | 119,2 | 54,5 | 60,4 |
| Qsw,1 = qsw·h0 (kN) | 43,1 | 55,7 | 43,1 | 55,7 |
| [Q] (kN) | 150,6 | 174,9 | 97,6 | 116,1 |
| **Q / [Q]** | **0,399** | **0,686** | **0,615** | **1,033** |
| Q > Qb,1? → 10.3.4.3 | Không | Có: s ≤ min(326; 300) = 300, s = 200 đạt | Có: s ≤ min(126; 300) = **126**, s = 200 **không đạt** | Có: s ≤ 300, đạt |

Với bước đầu cột s1 = 100, Q/[Q] lần lượt là 0,310; 0,520; 0,427; 0,698.

Nhận xét:
- Cùng cột, chuyển từ nén sang kéo 150 kN làm φn từ 1,25 xuống 0,634: Qb,1 giảm một nửa, Qy kéo vượt khả năng (1,033).
- Qx nén có qsw = 170,9 chỉ hơn ngưỡng (96) 0,2 %. Nếu bước giữa là 205 thì không đạt (96), bảng tính sẽ hiện cảnh báo (mục 3, C3).
- Qx kéo: Q > Qb,1 nên theo 10.3.4.3 bước giữa cột phải ≤ 126 mm, s = 200 không đạt điều kiện cấu tạo.

### 4.3 So với cách DCE, trường hợp Qy kéo, s2 = 200

Giữ cùng h0 = 652 để thấy riêng ảnh hưởng của φn.

| | TCVN (đề xuất) | DCE |
|---|---|---|
| φn | 1 − σt/(2Rbt) = 0,634 | Lấy \|N\| như nén: 1 + 0,714/13,0 = 1,055 |
| Qb,1 (kN) | 60,4 | 100,6 |
| Qsw,1 (kN) | 55,7 | 55,7 |
| [Q] (kN) | 116,1 | 156,3 |
| Q / [Q] | **1,033** | 0,768 |

DCE cho [Q] lớn hơn 35 %, kết luận đạt trong khi TCVN không đạt.

## 5. Đưa vào bảng tính (sau khi duyệt)

- Làm cùng lượt với khai báo cốt đai, lớp bảo vệ tới mép đai, kiểm cấu tạo và cảnh báo cạnh dài hơn 4 lần cạnh ngắn (kế hoạch đã duyệt).
- `TinhCot`: thêm mục kiểm cắt cho tổ hợp đang xét, hai cột Qx, Qy, các hàng như bảng 4.2.
- `NoiLuc`: thêm V2, V3. Nhiều tổ hợp: tính cho mọi tổ hợp, `Report` đưa tổ hợp có Q/[Q] và Q/(88) lớn nhất cho từng phương.
- Kiểm lại: VBA so với công thức Excel, và với Python độc lập.

## 6. Đã làm (Bước 4, 07/12/2026; phát hành trong Column-Rev06)

Bước 4 của `tools/c01/dung_rev05.ps1` (`tools/c01/buoc4_cotdai_cat.ps1`, hàm chung `tools/c01/buoc4_ham.ps1`, VBA `tools/c01/cat_nl.vba`), áp cho TinhCot, TinhCot_NL, Report. Bước 5 (Rev06, 08/12/2026) đổi chỗ và số mục, Bước 6 chỉ đổi trình bày (kẻ ô, chiều cao hàng, ngắt trang, xem C01_CotVach_03 mục 10); tên mục ghi ở đây theo Bước 4, chỗ trong Rev06 ghi trong ngoặc:

- THDL O5:P11: bảng thép đai (Bảng 14: CB240-T 170, CB300-T 210, CB300-V 210, CB400-V 280, CB500-V 300 MPa).
- Nhóm 1b: mác thép đai, Rsw. Nhóm 2: c đổi nghĩa thành lớp bảo vệ **tới mép ngoài cốt đai**; thêm cmin, dsw, nsw,X | nsw,Y, s1 | s2 (Rev06: Nhóm 4 – Tiết diện và cốt thép, chia a) Tiết diện, b) Thép dọc, c) Thép đai; cmin không nhập mà lấy theo điều kiện làm việc, Bảng 19, ở Nhóm 2). Tọa độ thép dọc a = C/2 − c − dsw − d/2 (TT, TT_NL, TD_NL), nên FS đổi so với Rev04 khi dsw > 0.
- Hình mặt cắt: vẽ đai ngoài và các nhánh trong (màu xanh dương), chú giải "Cốt đai".
- Nhóm 5 – Kiểm tra cấu tạo (Rev06: mục II. KIỂM TRA CẤU TẠO) (OK / Not OK tự so): c + dsw ≥ max(cmin; d; 10); c ≥ max(cmin; dsw; 10); dsw ≥ max(0,25d; 6); bước đai ≤ 15d, 500 (10d, 300 khi μ > 1,5 %); khoảng cách trục thanh dọc ≤ 400; khoảng hở ≥ max(d; 50); đai giữ thanh dọc hai cạnh (10.3.4.5); tỉ số cạnh dài/cạnh ngắn, > 4 thì hàng chữ đỏ (TCVN 9386-1:2025, 5.1.2.4). Rev06: tỉ số và cảnh báo (≥ 4) ra cột I, ngoài vùng in.
- II. NỘI LỰC (Rev06: III) thêm V2, V3 (TinhCot nhập tay; TinhCot_NL lấy từ NoiLuc).
- Mục V. KIỂM TRA CHỊU CẮT (Rev06: VI) (TinhCot, TinhCot_NL): các hàng như bảng 4.2 cho cả s1 và s2; hàng chữ đỏ khi σt > Rbt (φn theo SP 63) và khi có vùng không kể cốt đai.
- Nhiều tổ hợp: `TinhCatNL` chạy cuối ChayNL, ghi KetQua U:AA (Qx, Qy, φn, tỉ số X, Y, Cắt, Ghi chú cắt); Report mục II (Rev06: III, phần b) Khả năng chịu cắt) thêm tỉ số cắt lớn nhất từng phương và tổ hợp đó, số tổ hợp cắt Not OK, số tổ hợp σt > Rbt, "Kết luận chịu cắt". KetQua!B6 sửa lại `=NL_TienDo` (trước là #REF!).

Kiểm (file KSDA, 1452 tổ hợp; làm lại trên Rev06 ngày 08/12/2026, kết quả như dưới):
- ChayNL: "FS khớp" và "Cắt: … tỉ số khớp" (tổ hợp đang chọn ở TinhCot_NL, công thức Excel so với VBA).
- Python độc lập `tools/c01/kiem/so_cat.py` (viết từ công thức tài liệu này, không chép VBA): cả 1452 tổ hợp, lệch tương đối lớn nhất 4,7·10⁻¹⁶, kết luận OK/Not OK trùng hết.
- TinhCot (cột ví dụ mục 4.1, P = −789): tỉ số X 0,399, Y 0,686, trùng bảng 4.2.

Lưu ý khi dựng: `Range.ClearComments()` trên Report làm mất biểu đồ BD_0 (đã tránh: xóa ghi chú từng ô); chép định dạng bằng `Range.Copy(Destination)` chỉ trong A:H, không qua clipboard.
