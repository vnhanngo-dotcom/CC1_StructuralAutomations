# Góp ý D-02, D-05 (ACI B01 dầm, C01 cột) — gửi Đức

> Ngày 18/12/2026. Người góp ý: Nhân (rà soát có Claude hỗ trợ). Nhánh rà: `duc/D-02-aci-b01-phuong-phap` đến `bdd2076`, `duc/D-05-aci-c01` đến `6eeff5c`, `duc/D-02-04-aci318m`, `duc/D-01-muc-luc-tieu-chuan`.
> File này nằm trên nhánh D-02 của Đức. Trước khi làm tiếp: `git pull` nhánh này.
> Sửa xong mục nào thì đánh dấu `[x]` và ghi commit ở cột cuối.

## 1. Nhận xét chung

Làm nhanh, có hệ thống, kỹ thuật tốt. Công thức ACI 318M-19 đúng ở hầu hết các mục (uốn: β1, φ theo εty + 0,003, As,min; cắt: Bảng 22.5.5.1 có λs, Av,min, bước đai; xoắn: Tth, Tcr, 22.7.7.1, At/s, Al; võng: fr, Ec, Ie, λΔ; nứt 24.3.2). Không còn hằng số Inch-Pound trong công thức SI. Đúng AGENTS quy tắc 9 và 11. Báo cáo trắc nghiệm rõ ràng, có phương án và số liệu.

Đã chạy lại trên máy Nhân (18/12):

| Lệnh | Kết quả |
|---|---|
| `python -I tools/aci/kiem_b01_ref.py` | 46 phép so, 0 sai |
| `python -I tools/aci/b01_ref.py tests/cases/ACI/B01/*.json` | 10/10 KHOP, mã thoát 0 |
| `python -I tools/aci/sinh_ca_b01.py <thư mục tạm>` (bản 17/12, 7 ca) | Sinh lại trùng file đã commit |
| `python -I tools/aci/kiem_c01_ref.py` | 35 phép so, 0 sai |
| `python -I tools/aci/c01_ref.py tests/cases/ACI/C01/*.json` | 10/10 KHOP, mã thoát 0 |

Chưa kiểm: PDF tính tay (máy thiếu `pymupdf`), số trang trích dẫn, phần kỹ thuật C01 (nén uốn hai phương, độ mảnh) mới chạy bộ tự kiểm, chưa rà công thức.

## 2. Cách làm việc (quan trọng nhất)

| # | Việc | Làm | Xong |
|---|---|---|---|
| Q1 | **Không làm vượt trước quyết định.** 16/12 đã chốt Inch-Pound, 17/12 chuyển sang SI rồi mới hỏi; `kiem_ten_file.py` (nhánh `duc/D-02-04-aci318m`) đã nhận `ACI 318M-19` trước khi Nhân trả lời câu 1, 14. | Từ nay đổi quyết định đã chốt thì hỏi trước, làm sau. Chờ Nhân trả lời `2026-W51_duc_TongHop.md` rồi mới đồng bộ tài liệu, code, ca kiểm theo câu đã chọn. | [ ] |
| Q2 | **Tạm dừng thêm ca kiểm** (việc D-04, G2) cho tới khi Nhân chốt các lựa chọn L. Chọn khác đề xuất thì 20 ca B01, C01 phải làm lại. | Ca hiện có giữ ở trạng thái nháp. | [ ] |
| Q3 | **PR nhỏ, mỗi việc một PR.** Hiện khoảng 17 000 dòng chưa có PR. | Mở PR riêng: D-02 (`duc/D-02-aci-b01-phuong-phap`), D-05 (`duc/D-05-aci-c01`), D-01 (commit `e261ea9` sau khi PR #3 đã gộp), `duc/D-02-04-aci318m` (sau khi Nhân trả lời câu 14). Điền đủ mẫu PR. | [ ] |
| Q4 | `nguoi_lap` trong mọi ca kiểm ghi "Claude (chạy tools/aci/…)". | Ghi `Đức`; cách sinh số ghi ở `nguon_chi_tiet`. | [ ] |
| Q5 | Cập nhật trạng thái D-02, D-05 trong `docs/PhanCong.md` trên nhánh tương ứng (trên `main` vẫn là Planned). | | [ ] |

## 3. Kỹ thuật B01 (dầm)

| # | Mức | Chỗ | Vấn đề | Đề xuất | Xong |
|---|---|---|---|---|---|
> **Cập nhật 19/12:** Nhân tra lại trong ACI 318-19 (bản Inch-Pound trong thư viện công ty, cùng số điều khoản và số trang với bản SI; "tr." là trang file PDF). K1 hạ mức, K5 và K8 rút lại (Đức làm đúng), K7 đảo chiều. Thêm K10–K11 cho B01 và mục 4 cho C01, mục 6 về thép Việt Nam. Đức xem xét từng mục; chỗ nào thấy tiêu chuẩn ghi khác thì ghi số trang vào cột "Xong" và trao đổi lại.

| K1 | Góp ý (hạ mức) | `tools/aci/b01_ref.py` (`FS_V`); `B01_ACI_02_Cat.md` bước 13, 15 | Tra lại: §22.5.1.2 (tr. 404) là **kiểm kích thước tiết diện** Vu ≤ φ(Vc + 0,66√f'c·bw·d); §22.5.8 (tr. 404–405) không chặn Vs khi tính Vn (câu chặn Vs ≤ 8√f'c·bw·d là của bản 318-14). Code đúng theo bản 2019 vì đã có `KT_tiet_dien_V`. Chỉ là FS_V ở CK04 = 1,281 trong khi tiết diện chỉ cho tối đa φ(Vc + 0,66√f'c·bw·d) = 531 kN (khoảng 1,06). | Không bắt buộc sửa công thức. Bảng tính hiện thêm dòng "FS giới hạn bởi kích thước tiết diện" = φ(Vc + 0,66√f'c·bw·d)/Vu cạnh FS_V. | [ ] |
| K2 | Cần sửa | `B01_ACI_00_TongQuan.md` L15, L18; `b01_ref.py` `MAC_DINH`; các ca | Nhân đã chọn L15 = B, L18 = B (A3, B4); tài liệu G0, `MAC_DINH`, các ca đang dùng A. L15: §24.2.3.6 (trung bình) và §24.2.3.7 (giữa nhịp), tr. 459, **đều là "được phép"** — chọn B vì thận trọng hơn với dầm liên tục, không phải A sai. | Đồng bộ B ở cả ba nơi; sinh lại ca (PR riêng có lý do, QD03). | [ ] |
| K3 | Cần sửa | `tests/cases/ACI/B01/` | Thiếu ca **cốt kép thật** (QD03 §3: αm > αR). CK02 có thép nén nhưng tiết diện không cần thép nén (`duong_nhan_As` rỗng); CK06 cần thép nén nhưng rơi vào vùng chuyển tiếp. | Thêm ca: Mu vượt sức kháng cốt đơn ở trạng thái kéo khống chế, thép nén đưa εt về ≥ εty + 0,003. Làm sau Q2. | [ ] |
| K4 | Góp ý | Giá trị mong đợi mọi ca | Chỉ lấy từ `b01_ref.py`; "tính tay" (PDF 07) và `kiem_b01_ref.py` là code viết lại cùng công thức, cùng người — chứng minh nhất quán, chưa độc lập. | Thêm ít nhất một ví dụ có lời giải đã công bố (sách ví dụ thiết kế theo ACI 318-19 có lời giải), ghi nguồn, trang. | [ ] |
| K5 | Rút lại | `b01_ref.py` (As,min) | §9.6.1.2 (tr. 137) có giới hạn fy ≤ 80 000 psi (550 MPa). **Đức làm đúng.** | Ghi số trang vào bước 27 nếu chưa có. | [x] |
| K6 | Góp ý | `b01_ref.py` (thép nén, L2 = B) | L2 = B (giả thiết thép nén chảy) không kiểm εs' ≥ εty; tài liệu bước 12 có kiểm. | Ghi rõ B là "không kiểm" hoặc bỏ phương án B. | [ ] |
| K7 | Cần sửa (đảo chiều) | `b01_ref.py` (thép giá) | §9.7.2.3 (tr. 141): dầm h > 900 mm đặt thép giá đều hai mặt bên **trong đoạn h/2 tính từ mép chịu kéo**, khoảng cách theo §24.3.2. **Tài liệu bước 13 đúng**; code chia đều toàn chiều cao là chỗ lệch. | Sửa code theo tài liệu: chỉ tính thép giá trong h/2 phía chịu kéo khi kiểm khoảng cách. | [ ] |
| K8 | Rút lại | `b01_ref.py` (22.7.7.1a) | §22.7.2.1 (tr. 423) chỉ giới hạn √f'c khi tính **Tth, Tcr**; §22.7.7.1 (tr. 429) không giới hạn. **Code đúng.** | Không sửa. | [x] |
| K9 | Góp ý | Báo cáo tuần, câu L7 | "Chỉ khác A ở CK02, CK06" chỉ đúng khi L8 = A; với L8 = B mặc định, L7 không đổi kết quả ca nào. | Ghi rõ điều kiện. | [ ] |
| K10 | Cần sửa | `B01_ACI_04_Vong.md` bước 12; `b01_ref.py` (`Delta_L`) | Bảng 24.2.2 (tr. 458): dòng sàn ℓ/360 kiểm **võng tức thời do L** (toàn bộ hoạt tải); dòng ℓ/480, ℓ/240 kiểm phần võng sau khi lắp = võng theo thời gian do tải dài hạn + võng tức thời do **phần hoạt tải thêm**. `Δ_TT − Δ_DH` đúng cho dòng ℓ/480 nhưng **thiếu cho dòng ℓ/360** khi tải dài hạn có ψ·L (B8: ψ mặc định 0,35 → chỉ còn khoảng 65 % L). | Theo câu B6: thêm nội lực tĩnh tải, ℓ/360 dùng Δ(D+L) − Δ(D); ℓ/480, ℓ/240 giữ cách hiện tại. | [ ] |
| K11 | Cần sửa | `b01_ref.py` (fy, fyt); `B01_ACI_00_TongQuan.md` L4 | Code đã chặn fy ≤ 550 MPa (uốn) và fyt ≤ 420 MPa (cắt, xoắn) đúng Bảng 20.2.2.4(a) (tr. 378). Tài liệu L4 còn nói "Grade 420", "280, 420, 520 MPa" (mác ASTM). | Đổi theo mục 6 (thép Việt Nam); giữ nguyên hai giới hạn trên. | [ ] |
| — | Đã sửa | `b01_ref.py` Tth khi kéo lớn | Căn âm làm dừng chương trình — đã sửa ở `ea29c15` (k_N = 0, Tth = 0). | | [x] |

## 4. C01 (cột)

Chưa rà toàn bộ công thức nén uốn hai phương, độ mảnh. Bộ tự kiểm đạt (35/35, 10/10). Áp cùng Q1–Q4. Các mục đã tra trong tiêu chuẩn:

| # | Mức | Chỗ | Vấn đề, căn cứ | Đề xuất | Xong |
|---|---|---|---|---|---|
| C-1 | Cần sửa | `C01_ACI_03_Cat.md` bước 2; `c01_ref.py` (d cắt), L17 | §22.5.2.2(a) (tr. 405) chỉ cho phép d = 0,8 lần **đường kính** với **tiết diện tròn**; (b), (c) cũng chỉ nói tiết diện tròn. Tiết diện chữ nhật không có quy định tương tự → d theo định nghĩa (tới trọng tâm thép chịu kéo). CK08 (h = 200): cách hiện tại cho φVn cao hơn khoảng 11 %. | Theo câu C8: d = min(0,8h; d tới hàng thép ngoài cùng); sinh lại ca (PR riêng). | [ ] |
| C-2 | Cần sửa | `C01_ACI_02_DoManh.md`; `c01_ref.py` (Cm), L13 | §6.6.4.5.3 (tr. 82): (a) Cm = 0,6 − 0,4·M1/M2 chỉ cho cột **không có tải ngang giữa hai gối**; (b) có tải ngang thì Cm = 1,0. | Thêm ô nhập "có tải ngang giữa hai gối" (mặc định Không); Có → Cm = 1,0. | [ ] |
| C-3 | Cần sửa | `C01_ACI_02_DoManh.md` (L8, sway); hướng dẫn dùng | Coi δs = 1 vì ETABS đã chạy bậc hai: §6.6.4.6.2(c) (tr. 83) cho phép, nhưng mô hình phải dùng độ cứng theo §6.6.3.1.1 (tr. 78), có tải ngang dài hạn thì chia thêm cho (1 + βds). | Ghi điều kiện này vào tài liệu và hướng dẫn dùng (bật P-Δ, hệ số độ cứng cột, dầm, vách theo Bảng 6.6.3.1.1); không đạt thì nhãn VƯỢT PHẠM VI. | [ ] |
| C-4 | Cần sửa | `C01_ACI_04_CauTao.md` (vách) | A6: C01 nhận vách chữ nhật. Vách có hàm lượng thép dọc, ngang tối thiểu theo §11.6.1, Bảng 11.6.1 (tr. 172), khác cột (§10.6). | Thêm kiểm ρℓ, ρt tối thiểu của vách và khoảng cách thép vách (chương 11) khi tiết diện là vách. | [ ] |
| C-5 | Cần sửa | `c01_ref.py` (bộ giải FS) | C4 = A: lấy giao điểm cho FS nhỏ hơn khi tia tải cắt mặt khả năng hai lần (chưa làm). Chuyện thuật toán, không phải điều khoản. | Sửa bộ giải; thêm ca có hàng thép lớn ở cột f'c cao. | [ ] |
| C-6 | Góp ý | Giá trị mong đợi | Như K4: thêm ít nhất một ví dụ có lời giải công bố (biểu đồ tương tác, cột mảnh). | | [ ] |

## 5. Thứ tự làm

1. `git pull` nhánh này.
2. Chờ Nhân trả lời `2026-W51_duc_TongHop.md` (ưu tiên nhóm A: hệ đơn vị, `BT_TieuChuan`).
3. Mở PR D-01 (commit `e261ea9`) ngay; PR D-02, D-05 sau khi sửa Q4, K1, K2 và đồng bộ theo câu trả lời.
4. K3–K11, C-1–C-6 làm trong cùng PR D-02/D-05 hoặc PR sau, ghi rõ trong mô tả PR. Đổi giá trị mong đợi của ca kiểm thì PR riêng có lý do (AGENTS quy tắc 5).

## 6. Thép: dùng thép Việt Nam (Nhân quyết 19/12)

Công trình ở Việt Nam dùng thép sản xuất theo TCVN 1651 (CB240-T, CB300-V, CB400-V, CB500-V), đường kính Ø6, 8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32, 36, 40. Bảng tính ACI **nhập mác và đường kính thép Việt Nam**, không nhập mác ASTM (Grade 280/420/520) hay cỡ No.

- fy, fyt lấy theo mác TCVN; Es = 200 000 MPa (§20.2.2.2, tr. 376).
- Giới hạn fy dùng trong tính toán vẫn theo Bảng 20.2.2.4(a) (tr. 378): uốn, nén ≤ 550 MPa; cắt, xoắn ≤ 420 MPa. CB500-V làm đai thì tính với 420 MPa.
- §20.2.1.3 (tr. 373) yêu cầu thép theo ASTM A615/A706… Thép TCVN không thuộc danh sách này: ghi rõ trong tài liệu G0 (phần phạm vi, giới hạn) là **dùng thép TCVN 1651 thay ASTM theo quyết định của CC1**, kỹ sư chịu trách nhiệm khi áp dụng.
- Điều khoản phụ thuộc cỡ thanh (lớp bảo vệ Bảng 20.5.1.3.1 tr. 384, cỡ đai bao thép dọc chịu nén §9.7.6.4 và §25.7.2.2 tr. 501…): đổi đường kính Việt Nam sang cỡ ACI gần nhất (A3 = B: Ø10 → No. 10, Ø16 → No. 16), ghi bảng đổi trong tài liệu.
- E3 (phần vật liệu của `0003_MaterialLibrary` cho bộ ACI): chỉ cần bê tông theo f'c; **thép dùng chung bảng thép Việt Nam** của bộ TCVN, không làm bảng thép ASTM.
- Sửa: `B01_ACI_00_TongQuan.md` (L4, L18, phạm vi), `C01_ACI_00_TongQuan.md` (phần dùng chung), các ca kiểm ghi mác thép TCVN.
