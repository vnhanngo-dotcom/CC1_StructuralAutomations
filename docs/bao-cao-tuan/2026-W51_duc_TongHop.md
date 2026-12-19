# Báo cáo tuần 2026-W51 — Đức — tổng hợp câu hỏi cần Nhân quyết (bộ ACI, AISC)

> Mức theo QD03 mục 5: Planned · Implemented · SelfChecked · Reviewed · Gx.
>
> File này gom mọi câu cần Nhân quyết của tuần từ báo cáo `2026-W51_duc_D-01.md`, `2026-W51_duc_D-02.md`, `2026-W51_duc_D-05.md`, `2026-W51_duc_D-09.md` và các vấn đề phát sinh trong tuần; câu trùng giữa B01 (dầm) và C01 (cột) gộp một chỗ, xếp theo thứ tự phụ thuộc. Mục 3 của từng báo cáo việc giữ nguyên làm chi tiết. Số liệu trích nguyên từ báo cáo tuần và phụ lục do `tools/aci/b01_ref.py`, `c01_ref.py` sinh.

## Cách trả lời

- Mỗi câu Nhân đánh dấu một ô ☐ → ☒, hoặc ghi phương án khác ở dòng "Khác".
- Phương án **in đậm** là đề xuất của Đức.
- Câu được xếp theo thứ tự phụ thuộc: **phần A quyết trước** vì B01 và C01 cùng dùng; phần B, C chỉ cần xem khi đã chốt A.
- Có thể chỉ điền **bảng trả lời nhanh**; chi tiết từng câu ở dưới.
- Cột "Nguồn" chỉ câu gốc trong báo cáo tuần: `B01 c.x` = `2026-W51_duc_D-02.md` câu x; `C01 c.x` = `2026-W51_duc_D-05.md` câu x.

## Tình trạng các việc tuần này (để Nhân nắm trước khi trả lời)

| ID | Việc | Mức (người lập tự đánh giá) | Ở đâu | Cần Nhân |
|---|---|---|---|---|
| D-01 | Mục lục tiêu chuẩn | Implemented (Nhân ghi) | `main` (PR #3); commit `e261ea9` thêm ACI 318M-19 bản SI **chưa vào main** | Câu A1 |
| D-09 | Công cụ kiểm tên file | SelfChecked (Nhân ghi) | `main` (PR #4, #5) | Không còn câu hỏi |
| D-02 | Tài liệu phương pháp dầm ACI B01 (G0) | Implemented, chờ G0 | Nhánh `duc/D-02-aci-b01-phuong-phap` | Phần A, B, D |
| D-04 (làm trước một phần) | Chương trình tham chiếu B01, 10 ca nháp, tính tay | Implemented | Cùng nhánh D-02; sửa `BT_TieuChuan` ở nhánh `duc/D-02-04-aci318m` | Câu A2, D1 |
| D-05 | Tài liệu phương pháp cột ACI C01 (G0), làm trước khi D-02 qua G0 | Implemented, chờ G0 | Nhánh `duc/D-05-aci-c01-phuong-phap`, tách từ nhánh D-02 | Phần A, C, D, E |

Nhánh D-05 tách từ một bản cũ của nhánh D-02, nên gộp D-02 trước thì D-05 chỉ còn phần của mình.

---

## Bảng trả lời nhanh

> **Nhân đã trả lời ngày 19/12/2026.** Chọn khác đề xuất: B6, C8, E4. Câu có điều kiện: A1, A6, C5, C7. Đức đồng bộ tài liệu, chương trình tham chiếu, ca kiểm theo các câu này rồi mở PR (xem `docs/huong-dan/D02_D05_GopY_Duc.md`).

| Câu | Nội dung | Đề xuất | Nhân chọn | Ghi chú của Nhân | Nguồn |
|---|---|---|---|---|---|
| **A. Nguyên tắc chung bộ ACI (B01 và C01 cùng dùng)** | | | | | |
| A1 | Hệ đơn vị khi tính (L1) | B | **B** | Đổi quyết định 16/12. Cập nhật danh mục, `ACI_AISC.md`; gộp `e261ea9` và nhánh `duc/D-02-04-aci318m` | B01 c.1; D-01 |
| A2 | `BT_TieuChuan` của bảng tính ACI | A | **A** | Ghi `ACI 318M-19`; sửa cột tiêu chuẩn trong danh mục cho khớp | B01 c.14 |
| A3 | Xếp thép Việt Nam vào cỡ ASTM (L18) | B | **B** | Dùng thép Việt Nam (TCVN 1651, mác CB, đường kính Ø), chỉ đổi sang cỡ ACI cho điều khoản phụ thuộc cỡ thanh. Xem góp ý mục 6 | B01 c.6 |
| A4 | Lực dọc Nu khi tính Vc: dầm và cột cách khác nhau | A | **A** |  | B01 c.3; C01 c.8 |
| A5 | Dung sai ca kiểm và khoảng T3/T1 | A | **A** |  | B01 c.15; C01 c.11 |
| A6 | Phạm vi bản đầu | A | **A** | Điều kiện: C01 có phần cấu tạo vách theo chương 11 (hàm lượng thép tối thiểu vách) | B01 c.16; C01 c.5 |
| **B. Dầm B01 (D-02)** | | | | | |
| B1 | Vc khi đủ Av,min (L7) | C | **C** |  | B01 c.2 |
| B2 | Cốt dọc chịu xoắn đã có (L14) | A | **A** |  | B01 c.4 |
| B3 | Hiển thị khi không xét xoắn, Al,min âm | A | **A** |  | B01 c.13 |
| B4 | Ie khi tính võng (L15) | B | **B** |  | B01 c.5 |
| B5 | Ie cho tải dài hạn (L21) | A | **A** |  | B01 c.7 |
| B6 | Võng tức thời do hoạt tải (L22) | A | **B** | Khác đề xuất: thêm sheet nội lực tĩnh tải, Δ_L = Δ(D+L) − Δ(D). Cách A chỉ ra võng của khoảng 65 % hoạt tải khi DH có 0,35L (B8), kiểm ℓ/360 thiếu an toàn | B01 c.8 |
| B7 | Lấy mô men võng từ bao ETABS | A | **A** | Không dùng C (thiếu an toàn) | B01 c.9 |
| B8 | Tải dài hạn khi tính võng | C | **C** |  | B01 c.10 |
| B9 | Giới hạn võng sau khi lắp | C | **C** |  | B01 c.11 |
| B10 | Nhịp ℓ khi tính võng | A | **A** |  | B01 c.12 |
| B11 | Các lựa chọn B01 còn lại | A | **A** |  | B01 c.17 |
| **C. Cột C01 (D-05)** | | | | | |
| C1 | Cách tính nén uốn hai phương (L2) | A | **A** |  | C01 c.1 |
| C2 | Định nghĩa FS (L3) | A | **A** |  | C01 c.2 |
| C3 | Dựng C1 trong Excel không VBA (L23) | E2 | **E2** | Bắt buộc: QD01 yêu cầu Excel 2016; E1 cần Excel 365 | C01 c.3 |
| C4 | FS khi tia tải rơi đúng chỗ mặt khả năng nhảy | A | **A** |  | C01 c.13 |
| C5 | Ảnh hưởng lệch tầng, sway (L8) | A | **A** | Điều kiện: hướng dẫn dùng ghi mô hình ETABS bật P-Δ, độ cứng giảm theo §6.6.3.1 | C01 c.4 |
| C6 | M2,min khi uốn hai phương (L14) | A | **A** |  | C01 c.6 |
| C7 | Cm (L13) | A | **A** | Điều kiện: cột có tải ngang giữa hai gối lấy Cm = 1,0 (§6.6.4.5.3) | C01 c.7 |
| C8 | Chiều cao có ích d khi tính cắt (L17) | A | **Khác** | d = min(0,8h; d tới hàng thép ngoài cùng). §22.5.2.2(a) chỉ cho 0,8D với tiết diện tròn; CK08 (h = 200) cách A cao hơn khoảng 11 % | C01 c.9 |
| C9 | Các lựa chọn C01 còn lại | A | **A** | Đã xem L5 (trừ thép trong vùng nén), L6 (nội suy φ theo Bảng 21.2.2) | C01 c.10 |
| **D. Kiểm tra và đối chiếu** | | | | | |
| D1 | Người kiểm ca kiểm B01 và C01 (G2) | — | **C** | Huy kiểm C01, Nhân kiểm B01 | B01 c.18 |
| D2 | Đối chiếu ngoài với ETABS (G3) | B | **B** |  | B01 c.19 |
| **E. Kế hoạch và phân công** | | | | | |
| E1 | Chấp nhận D-05 đã làm trước khi D-02 qua G0 | A | **A** |  | Mới |
| E2 | ID việc cho bảng tính, ca kiểm C01 ACI | A | **A** | Thêm ID G1, G2 cho C01 ACI; chỉ bắt đầu sau khi D-05 qua G0 | C01 c.12 |
| E3 | Phần vật liệu Mỹ của `0003_MaterialLibrary` | A | **A** | Làm trước D-03. Chỉ bê tông theo f'c; thép dùng chung bảng thép Việt Nam của bộ TCVN | Mới |
| E4 | Làm trước D-06 (AISC M02) khi D-03, D-04 bị chặn | A | **B** | Khác đề xuất: làm E3 trước; D-06 sau D-04 để không dồn thêm G0 chờ duyệt | Mới |

---

## A. Nguyên tắc chung bộ ACI

Các câu này ảnh hưởng cả B01 và C01. Quyết khác đề xuất thì Đức sửa cả hai bộ tài liệu, chương trình tham chiếu và ca kiểm trong một PR riêng có ghi lý do (QD03 mục 2).

### A1. Hệ đơn vị khi tính (L1)

PR #3 (17/12) ghi "Đã quyết: ACI dùng bản Inch-Pound". Sau đó công ty có ACI 318M-19 bản SI, B01 và C01 đã chuyển sang tính theo bản SI, chờ Nhân xác nhận.

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | A. Giữ quyết định 16/12: đổi đầu vào sang Inch-Pound, tính theo bản Inch-Pound, đổi kết quả về SI | Bản này còn ở commit `26a75a5`. Phải viết hàm đổi đơn vị dùng chung (hiện chưa có) và vùng tên `DV_*` trong template |
| ☐ | **B. Tính trực tiếp N, mm, MPa theo ACI 318M-19** | Công thức bảng tính trùng chữ in bản SI, không cần đổi đơn vị. Hệ số SI là số làm tròn: so với bản Inch-Pound Vc +2,4 %, As,min +1,5 %, Vs +1,5 %; uốn, võng lệch < 0,5 %. Phải gộp commit `e261ea9` (D-01) và sửa ghi chú D-01 trong `PhanCong.md` |
| ☐ | Khác: … | |

### A2. `BT_TieuChuan` của bảng tính ACI

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Ghi `ACI 318M-19`** (nếu A1 chọn B) | Ghi đúng bản dùng để tính |
| ☐ | B. Ghi `ACI 318-19` như danh mục và `ACI_AISC.md` hiện tại | Không phân biệt bản SI và Inch-Pound |
| ☐ | C. Chấp nhận cả hai | Công cụ kiểm tên file ở nhánh `duc/D-02-04-aci318m` đã chấp nhận cả hai; `ACI 318M-14` vẫn báo lỗi |

### A3. Xếp thép Việt Nam vào cỡ ASTM (L18)

C01 dùng theo B01 nên quyết một lần.

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | A. So đường kính danh nghĩa: Ø16 (16 mm > 15,9 mm) vào nhóm No. 19, Ø10 vào nhóm No. 13 | Lớp bảo vệ ngoài trời của Ø16 tăng 40 → 50 mm |
| ☐ | **B. Xếp vào cỡ gần nhất: Ø10 → No. 10, Ø16 → No. 16** | Gần thực tế dùng thép Việt Nam hơn |

### A4. Lực dọc Nu khi tính Vc: dầm và cột cách khác nhau

Hai bộ đề xuất hai cách khác nhau có chủ ý; Nhân xác nhận sự khác nhau này.

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Dầm chỉ kể khi kéo, bỏ nén (B01 L9-C); cột lấy Pu cùng tổ hợp, cả nén lẫn kéo (C01 L16-A)** | Dầm dùng nội lực bao, Nu và Vu không đồng thời nên bỏ nén cho an toàn; cột kiểm từng tổ hợp nên Nu, Vu đồng thời, đúng Bảng 22.5.5.1 |
| ☐ | B. Cả dầm và cột chỉ kể kéo, bỏ nén | Cột: φVn giảm 25–65 % ở các tổ hợp chịu nén có lực cắt của CK01–CK10 |
| ☐ | C. Dầm bỏ qua Nu hoàn toàn (B01 L9-A); cột như A | Dầm trong sàn chịu kéo sẽ bị bỏ sót |
| ☐ | Khác: … | |

### A5. Dung sai ca kiểm và khoảng T3/T1

| | B01 dầm | C01 cột |
|---|---|---|
| Dung sai ca kiểm | 0,5 % | 0,5 % (FS chính xác); 1,5 % (FS bảng tính lưới, xem C3) |
| T3/T1 uốn hoặc nén uốn | 0,95–1,25 | 0,95–1,40 |
| T3/T1 cắt | 0,80–1,20 | 0,80–1,30 |

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Tạm dùng các số trên, chốt lại khi có log ca kiểm G2** | Lưới C01 lệch tối đa 1,0 % ở K1–K8 nên 1,5 % còn dư |
| ☐ | B. Chốt ngay các số trên | Đổi sau phải sửa lại ca kiểm |
| ☐ | Khác (Nhân cho số): … | |

### A6. Phạm vi bản đầu

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Dầm: chỉ dầm chữ nhật (chữ T, chương 18 để bản sau). Cột: C01 nhận cả vách chữ nhật (nén uốn trong và ngoài mặt phẳng, cắt ngoài mặt phẳng, thép dọc vách); C02 làm cắt trong mặt phẳng và vùng biên** | Vách dùng chung phương pháp nén uốn của cột; chương trình đã bỏ V2 khi là vách (CK10) |
| ☐ | B. Như A, nhưng C01 chỉ nhận cột; vách để hết cho C02 | C02 phải viết lại phần nén uốn; bảng *Pier Forces* không vào C01 |
| ☐ | C. Thêm dầm chữ T ngay bản đầu (cột như A) | D-02 phải bổ sung tài liệu, ca kiểm |
| ☐ | D. Thêm cả dầm chữ T và chương 18 (cột như A) | Bản đầu lâu hơn đáng kể |

---

## B. Dầm B01 (D-02)

### B1. Vc khi `Av ≥ Av,min` (L7, Bảng 22.5.5.1)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | A. Chỉ công thức (a) `0,17·λ·√f'c·bw·d` | An toàn nhất |
| ☐ | B. Chỉ công thức (b) `0,66·λ·ρw^(1/3)·√f'c·bw·d` | Nhỏ hơn (a) khi ρw < 1,709 %, tức hầu hết dầm |
| ☐ | **C. Lớn hơn của (a), (b)** | Bảng ghi "Either of" nên đúng tiêu chuẩn; chỉ khác A khi ρw > 1,709 % (CK02, CK06) |

### B2. Cốt dọc chịu xoắn đã có (L14)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. `Al,có = As_trên + As_dưới + As_giá − As,req_trên − As,req_dưới`** (§9.5.4.3) | CK05: FS_Al = 2,37 |
| ☐ | B. Chỉ thép giá hai bên | CK05: FS_Al = 0,56; dầm chịu xoắn gần như luôn phải thêm thép giá |

### B3. Hiển thị khi không xét xoắn và khi Al,min âm

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Không xét xoắn thì hiện "—" (§9.5.4.1); Al,min âm hiện 0; áp cho cả bảng tính D-03** | Dễ đọc, không hiểu nhầm |
| ☐ | B. Giữ nguyên, ghi chú trong hướng dẫn | Kết quả không sai nhưng dễ hiểu nhầm |

### B4. Ie khi tính võng (L15)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | A. Ie tại giữa nhịp (§24.2.3.7) | CK01: Δ_TT = 6,39 mm, nhỏ hơn B 23 %; không thiên an toàn với dầm liên tục nứt ở gối |
| ☐ | **B. Trung bình Ie gối và giữa nhịp (§24.2.3.6)** | CK01: Δ_TT = 8,32 mm |

### B5. Ie cho tải dài hạn (L21)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Dùng Ie tính với tải toàn phần** | Tiết diện đã nứt dưới tải lớn nhất không phục hồi độ cứng |
| ☐ | B. Tính Ie riêng với mô men dài hạn | Ie lớn hơn, võng nhỏ hơn, kém an toàn |

### B6. Võng tức thời do hoạt tải (L22, giới hạn ℓ/360)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. `Δ_L = Δ_TT − Δ_DH`, giữ ba sheet nhập như bộ TCVN** | Khi tải dài hạn có phần hoạt tải thì nhỏ hơn võng do toàn bộ hoạt tải; nhãn bảng tính ghi rõ |
| ☐ | B. Thêm sheet nội lực tĩnh tải để tính `Δ_(D+L) − Δ_D` đúng nghĩa | Thêm một sheet nhập |

### B7. Lấy mô men võng (MA, MC, MB) từ bao ETABS

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Nhánh Max của bao trọng lực tải sử dụng (D, D+L, D+Lr, D+0,75L+0,75Lr) ở cả hai gối và giữa nhịp** | Thiên an toàn, không ghép tổ hợp gió |
| ☐ | B. Nhánh Max của toàn bao ASD, kể gió | Ghép mô men gối của tổ hợp gió với giữa nhịp D+L, không đồng thời; võng bị phóng đại |
| ☐ | C. Max ở giữa nhịp, Min ở gối | **Không thiên an toàn**; không nên chọn |

### B8. Tải dài hạn khi tính võng

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | A. Chỉ tĩnh tải | Bỏ phần hoạt tải dài hạn |
| ☐ | B. Tĩnh tải + 0,35 hoạt tải cố định | Như tổ hợp dài hạn của bộ TCVN |
| ☐ | **C. Tĩnh tải + ψ·hoạt tải; ψ kỹ sư nhập theo công năng, mặc định 0,35** | ACI để kỹ sư quyết phần hoạt tải dài hạn |

### B9. Giới hạn võng sau khi lắp phần tử không kết cấu (Bảng 24.2.2)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | A. Mặc định ℓ/480 cho mọi dầm | Chặt nhất |
| ☐ | B. Mặc định ℓ/240 | Chỉ đúng khi không đỡ phần tử dễ hư |
| ☐ | **C. Ô chọn theo từng dầm, mặc định ℓ/480** | Kết quả võng rất nhạy với lựa chọn này |

### B10. Nhịp ℓ khi tính võng

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Nhịp tim gối (ETABS cho sẵn)** | Thiên an toàn |
| ☐ | B. Nhịp thông thủy ℓn | Võng nhỏ hơn khoảng (ℓn/ℓ)²; cần nhập bề rộng gối |

### B11. Các lựa chọn B01 còn lại (L2–L6, L8, L10–L13, L16, L17, L19, L20)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Đồng ý theo cột "Chọn" trong `B01_ACI_00_TongQuan.md` mục 4** | |
| ☐ | B. Đồng ý, trừ các mục Nhân ghi ở dòng "Khác" | |
| ☐ | Khác: … | |

---

## C. Cột C01 (D-05)

Số liệu từ phụ lục `C01_ACI_05_SoSanhHaiPhuong.md` (bộ số K1–K8) và ca nháp CK01–CK10. FS ≥ 1 là đủ khả năng.

### C1. Cách tính nén uốn hai phương (L2)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Tương thích biến dạng, trục trung hòa xiên tự tìm (§22.2, §22.4)** | Đúng chữ tiêu chuẩn; Excel phải dựng bằng lưới (C3) |
| ☐ | B. Bresler nghịch đảo | Thấp hơn A 3–11 %; không dùng được khi cột chịu kéo (K7); ACI 318-19 không còn ghi |
| ☐ | C. Đồng mức tải `(Mu3/φMn3)^α + (Mu2/φMn2)^α ≤ 1` | α = 1 thấp hơn tới 28 %; α = 1,5 cao hơn tới 2,8 % (kém an toàn) |
| ☐ | D. Trục trung hòa cố định vuông góc hướng mô men (như DCE) | Cao hơn A 23 % (K3) và 39 % (K4) ở cột dẹt: kém an toàn |

### C2. Định nghĩa FS (L3)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Theo tia: tăng đều Pu, Mu3, Mu2 tới mặt khả năng, chặn φPn,max** | Cùng cách C01 TCVN; xác định cả khi Pu > φPn,max |
| ☐ | B. Giữ Pu, chỉ tăng mô men | Khác A từ −8 % (K5) tới +42 % (K7 chịu kéo); không xác định khi Pu > φPn,max |

### C3. Dựng C1 trong Excel không VBA (L23)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **E2. Lưới 19 góc × 40 giá trị c mỗi tiết diện, nội suy bằng `INDEX`/`MATCH`** | Chạy mọi bản Excel; lệch −1,0 % đến −0,1 % ở K1–K8, luôn thiên an toàn; ca kiểm G2 dùng dung sai FS 1,5 % (A5) |
| ☐ | E1. Hàm `LET`/`LAMBDA` lặp chia đôi | Chính xác như A; cần mọi máy dùng Excel 365 / 2024 |
| ☐ | E3. Hàm VBA | Trái QD01 mục 6 |

### C4. FS khi tia tải rơi đúng chỗ mặt khả năng nhảy

Khi mép khối nén đi qua một hàng thép, Pn giảm đột ngột `0,85·f'c·As_hàng`; tia tải có thể cắt mặt khả năng hai lần.

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Bảng tính và chương trình cùng lấy giao điểm cho FS nhỏ hơn** | Xác định, thiên an toàn; chương trình tham chiếu phải sửa bộ giải (chưa làm) |
| ☐ | B. Giữ như hiện tại, chấp nhận lệch trong dung sai 0,5 % | 450 tiết diện ngẫu nhiên lệch tới 0,33 %; hàng thép lớn ở cột f'c cao có thể vượt 0,5 % |

### C5. Ảnh hưởng lệch tầng, sway (L8)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Coi ETABS đã chạy P-Δ (δs = 1); bảng tính chỉ phóng đại dọc thân cột (§6.6.4.5); khung lệch không chạy P-Δ thì nhãn VƯỢT PHẠM VI** | Hướng dẫn dùng phải ghi: mô hình ETABS bật P-Δ |
| ☐ | B. Bảng tính tự tính δs (6.6.4.6.2b) | Cần ΣPu, ΣPc cả tầng; thêm sheet nhập theo tầng |
| ☐ | C. Bỏ qua sway | Thiếu an toàn với khung lệch |

### C6. M2,min khi uốn hai phương (L14)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Áp từng phương riêng (hai lần kiểm), lấy FS nhỏ hơn** | Theo R6.6.4.5.4. Cột 400 × 400, lu 4,5 m: FS 0,914 |
| ☐ | B. Áp đồng thời hai phương | Cùng cột: FS 0,814 (−11 %) |

### C7. Cm (L13)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Cm = 0,6 − 0,4·M1/M2 từ mô men hai đầu cùng tổ hợp** | Cột 400 × 400, lu 6 m cong một chiều: FS 1,016 |
| ☐ | B. Cm = 1,0 cho mọi cột | Cùng cột: FS 0,817 (−20 %) |

### C8. Chiều cao có ích d khi tính cắt (L17)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. d = 0,8·h cho mọi tiết diện (§22.5.2.2)** | Không phụ thuộc bố trí thép |
| ☐ | B. d tới tâm hàng thép ngoài cùng | Phần lớn φVn tăng 1,5–14,6 %, nhưng giảm ở cạnh mỏng: −11 % (CK08, h = 200) |

### C9. Các lựa chọn C01 còn lại (L1, L4–L7, L9–L12, L15, L18–L21, L24, L25)

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Đồng ý theo cột "Chọn" trong `C01_ACI_00_TongQuan.md` mục 4** | L1, L7, L19, L24 đi theo B01 và phần A |
| ☐ | B. Đồng ý, trừ các mục ghi ở dòng "Khác" | Đáng xem: L5 (không trừ bê tông chỗ thép: FS cao hơn 0,2–3,2 %), L6 (φ = 0,65 vùng chuyển tiếp: FS thấp hơn tới 27,5 % ở K6) |
| ☐ | Khác: … | |

---

## D. Kiểm tra và đối chiếu

### D1. Người kiểm ca kiểm (G2) cho B01 và C01

10 ca B01 và 10 ca C01 hiện là nháp, nguồn `doc_lap`, đã có tính tay tự kiểm của người lập. QD03 yêu cầu người kiểm khác người lập.

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | A. Huy kiểm cả hai | Huy đang có H-10, H-11 ở giai đoạn 0 |
| ☐ | B. Nhân kiểm cả hai | |
| ☐ | C. Huy kiểm B01, Nhân kiểm C01 (hoặc ngược lại) | Chia tải |
| ☐ | Khác: … | |

### D2. Đối chiếu ngoài với ETABS (G3)

Mô hình ETABS dự án có đặt thiết kế ACI 318-19 nhưng chưa chạy thiết kế; chạy thiết kế làm đổi trạng thái file mô hình.

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | A. Chạy thiết kế ETABS trên file dự án; được lưu ca `doi_chieu` vào repo (bỏ tên dự án) | Đổi file mô hình đang dùng |
| ☐ | **B. Chạy trên bản sao file mô hình; chỉ ghi bảng chênh lệch, không lưu số liệu dự án vào repo cho tới khi chủ trì dự án đồng ý** | Không ảnh hưởng mô hình dự án |
| ☐ | C. Chưa làm G3 ở giai đoạn này | |

---

## E. Kế hoạch và phân công

### E1. D-05 đã làm trước khi D-02 qua G0

`PhanCong.md` ghi D-05 phụ thuộc D-02. D-05 đã làm trong lúc chờ duyệt D-02; phần dùng chung (L1, L7, L18, L19, L24) theo trạng thái hiện tại của B01.

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Chấp nhận, duyệt G0 D-05 cùng lúc với D-02** | Quyết phần A một lần cho cả hai |
| ☐ | B. Duyệt D-02 trước, D-05 tuần sau | D-05 sửa theo kết quả D-02 rồi mới duyệt |

### E2. ID việc cho bảng tính, ca kiểm C01 ACI

`PhanCong.md` chỉ có D-05 (G0); kiến trúc mục 9 đặt G1 ở đợt 2 (02/2027).

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Nhân thêm ID việc G1 (bảng tính) và G2 (ca kiểm) cho C01 ACI khi duyệt tuần này** | Làm tiếp ngay sau khi G0 qua; 10 ca nháp đã sẵn |
| ☐ | B. Giữ lịch đợt 2 (02/2027) | Tài liệu, ca nháp chờ tới tháng 2 |

### E3. Phần vật liệu Mỹ của `0003_MaterialLibrary`

Danh mục bảng tính ghi 0003 "Huy phần TCVN, Đức phần Mỹ", đợt 1, GĐ1, nhưng `PhanCong.md` chưa có ID việc. Hiện bảng tính ACI chưa có bảng cấp vật liệu Mỹ (f'c, Grade A615M, cỡ thanh No.); D-03 cần vùng tên vật liệu kiểu `VL_*` như bộ TCVN.

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Thêm ID việc D-xx cho phần Mỹ của 0003, làm trước D-03** | D-03 dùng được ngay; trong lúc chờ H-10 Đức có việc đúng thứ tự |
| ☐ | B. Gộp vào D-03 | D-03 lớn hơn, vẫn phải chờ H-10 |
| ☐ | C. Để sau D-03 | Bảng tính D-03 tự chứa bảng vật liệu, sau này chuyển sang 0003 |

### E4. Làm trước D-06 (AISC M02 dầm thép, G0) khi D-03, D-04 bị chặn

`PhanCong.md` ghi D-06 phụ thuộc D-04 ("ACI trước"). D-03 đang chờ D-02 duyệt và H-10 nên D-04, D-06 chưa bắt đầu được. D-06 (AISC 360-22 chương F) gần như không dùng lại phần ACI.

| Chọn | Phương án | Hệ quả |
|---|---|---|
| ☐ | **A. Cho làm trước D-06 (chỉ G0) khi D-03 còn bị chặn bởi H-10** | Không để trống thời gian; Nhân có thêm một bộ G0 phải duyệt |
| ☐ | B. Giữ thứ tự: D-06 sau D-04 | Đức làm E3 (nếu có ID) trong lúc chờ |
| ☐ | Khác: … | |
