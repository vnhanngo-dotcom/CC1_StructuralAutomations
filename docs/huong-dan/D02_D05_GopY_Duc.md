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
| K1 | Cần sửa | `tools/aci/b01_ref.py` (hàm cắt, `phiVn`, `FS_V`); `B01_ACI_02_Cat.md` bước 13, 15 | `φVn = φ(Vc + Vs)` dùng nguyên Vs khi Vs > 0,66√f'c·bw·d. Kết luận đạt/không đạt vẫn đúng vì có `KT_tiet_dien_V` (§22.5.1.2), nhưng **FS_V hiển thị lạc quan**: CK04 Vs = 709 kN > 563 kN, FS_V = 1,281 trong khi giới hạn thật φ(Vc + 0,66√f'c·bw·d) = 531 kN, tức khoảng 1,06. | FS_V tính với `min(Vs; 0,66√f'c·bw·d)`, hoặc đưa thành lựa chọn L mới để Nhân chọn. Sửa tài liệu, code, sinh lại CK04 (thay giá trị mong đợi trong PR riêng có lý do, QD03). | [ ] |
| K2 | Cần sửa | `B01_ACI_00_TongQuan.md` L15, L18; `b01_ref.py` `MAC_DINH`; các ca | Báo cáo đề xuất L15 = B, L18 = B; tài liệu G0, `MAC_DINH`, các ca đang dùng A. | Sau khi Nhân trả lời: đồng bộ một phương án ở cả ba nơi. | [ ] |
| K3 | Cần sửa | `tests/cases/ACI/B01/` | Thiếu ca **cốt kép thật** (QD03 §3: αm > αR). CK02 có thép nén nhưng tiết diện không cần thép nén (`duong_nhan_As` rỗng); CK06 cần thép nén nhưng rơi vào vùng chuyển tiếp. | Thêm ca: Mu vượt sức kháng cốt đơn ở trạng thái kéo khống chế, thép nén đưa εt về ≥ εty + 0,003. Làm sau Q2. | [ ] |
| K4 | Góp ý | Giá trị mong đợi mọi ca | Chỉ lấy từ `b01_ref.py`; "tính tay" (PDF 07) và `kiem_b01_ref.py` là code viết lại cùng công thức, cùng người — chứng minh nhất quán, chưa độc lập. | Thêm ít nhất một ví dụ có lời giải đã công bố (sách ví dụ thiết kế theo ACI 318-19 có lời giải), ghi nguồn, trang. | [ ] |
| K5 | Góp ý | `b01_ref.py` (As,min); `B01_ACI_01_Uon.md` bước 27 | Giới hạn fy ≤ 550 MPa khi tính As,min: chưa thấy trong §9.6.1.2. | Trích trang ACI 318M-19 cụ thể, hoặc bỏ nếu không có. | [ ] |
| K6 | Góp ý | `b01_ref.py` (thép nén, L2 = B) | L2 = B (giả thiết thép nén chảy) không kiểm εs' ≥ εty; tài liệu bước 12 có kiểm. | Ghi rõ B là "không kiểm" hoặc bỏ phương án B. | [ ] |
| K7 | Góp ý | `b01_ref.py` (thép giá); `B01_ACI_05_CauTao.md` bước 13 | Tài liệu: khoảng cách thép giá trong vùng h/2; code: chia đều toàn chiều cao. | Sửa câu chữ tài liệu cho khớp code. | [ ] |
| K8 | Góp ý | `b01_ref.py` (22.7.7.1a) | Vế phải 0,66√f'c không giới hạn √f'c ≤ 8,3 MPa (chỉ ảnh hưởng f'c > 69 MPa). | Dùng cùng biến √f'c đã giới hạn cho nhất quán. | [ ] |
| K9 | Góp ý | Báo cáo tuần, câu L7 | "Chỉ khác A ở CK02, CK06" chỉ đúng khi L8 = A; với L8 = B mặc định, L7 không đổi kết quả ca nào. | Ghi rõ điều kiện. | [ ] |
| — | Đã sửa | `b01_ref.py` Tth khi kéo lớn | Căn âm làm dừng chương trình — đã sửa ở `ea29c15` (k_N = 0, Tth = 0). | | [x] |

## 4. C01 (cột)

Chưa rà công thức. Bộ tự kiểm đạt (35/35, 10/10). Áp cùng Q1–Q4 cho C01: chờ Nhân trả lời nhóm C trong bản tổng hợp, giữ 10 ca ở dạng nháp, ghi `nguoi_lap` là Đức, thêm ít nhất một ví dụ có lời giải công bố (biểu đồ tương tác, cột mảnh). Nhân sẽ rà công thức C01 khi có PR D-05.

## 5. Thứ tự làm

1. `git pull` nhánh này.
2. Chờ Nhân trả lời `2026-W51_duc_TongHop.md` (ưu tiên nhóm A: hệ đơn vị, `BT_TieuChuan`).
3. Mở PR D-01 (commit `e261ea9`) ngay; PR D-02, D-05 sau khi sửa Q4, K1, K2 và đồng bộ theo câu trả lời.
4. K3–K9 làm trong cùng PR D-02 hoặc PR sau, ghi rõ trong mô tả PR.
