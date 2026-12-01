# Thư viện tiêu chuẩn — bộ TCVN

Tiêu chuẩn cơ sở áp dụng cho bảng tính theo bộ TCVN. Cập nhật ngày 01/12/2026.

> **File PDF và `.md` chỉ nằm trên máy, không đưa lên git** (bản quyền và dung lượng). Máy khác phải chép riêng vào `docs/tieu-chuan/TCVN/`. Chỉ file mục lục này được đưa lên git.

## 1. Danh mục

| Số hiệu | Nội dung | Số trang | Bản `.md` | Tên file trong `TCVN/` (bắt đầu bằng) |
|---|---|---|---|---|
| QCVN 02:2022/BXD | Số liệu điều kiện tự nhiên dùng trong xây dựng | 618 | Có | `QCVN-02-2022_BXD` |
| QCVN 03:2022/BXD | Phân cấp công trình phục vụ thiết kế xây dựng | 11 | Có (**chép từ ảnh**) | `QCVN-03-2022` |
| TCVN 2737:2023 | Tải trọng và tác động | 87 | Có | `TCVN-2737 2023` |
| TCVN 5574:2018 | Thiết kế kết cấu bê tông và bê tông cốt thép | 194 | **Chưa** (bản quét) | `TCVN-5574-2018` |
| TCVN 5575:2024 | Thiết kế kết cấu thép | 248 | Có | `TCVN-5575-2024` |
| TCVN 9362:2026 | Thiết kế nền cho nhà và công trình | 209 | Có | `TCVN-9362-2026` |
| TCVN 9386-1:2025 | Thiết kế kết cấu chịu động đất, phần 1 | 212 | Có | `TCVN-9386-1-2025` |
| TCVN 9393:2026 | Cọc: các phương pháp thử tải hiện trường | — | Có (**bản web**) | `TCVN-9393-2026` (không có PDF) |
| TCVN 9394:2012 | Đóng và ép cọc: thi công và nghiệm thu | 24 | Có | `TCVN-9394-2012` |
| TCVN 10304:2025 | Thiết kế móng cọc | 124 | Có (**bản web**, công thức chép từ bản quét) | `TCVN-10304-2025` |

## 2. Nguồn

- Chín file PDF do kỹ sư cung cấp, chép nguyên văn từ thư mục `TieuChuanThietKe`.
- Phần chữ của `TCVN-10304-2025…md` lấy ngày 01/12/2026 từ [bản đăng lại trên kiemdinhxaydungmiennam.com](https://kiemdinhxaydungmiennam.com/tcvn-10304-2025-thiet-ke-mong-coc/), **không phải bản chính thức**.
- TCVN 9393:2026 lấy từ [bản đăng lại trên kiemdinhxaydungmiennam.com](https://kiemdinhxaydungmiennam.com/tcvn-9393-2026-coc-cac-phuong-phap-thu-tai-hien-truong/), **không phải bản chính thức**.

Chưa kiểm hiệu lực pháp lý của các tiêu chuẩn. Riêng file TCVN 5575:2024 có tên kèm "V176 (FINAL)": cần xác nhận đúng là bản đã công bố.

## 3. Cách dùng

**Bản `.md` chỉ để tìm kiếm và định vị. Số liệu, công thức dùng cho tính toán phải đối chiếu với trang PDF.**

1. Tìm từ khóa trong `TCVN/*.md`.
2. Lấy số trang từ dấu `<!-- Trang N -->` gần nhất phía trên (số trang của file PDF, có thể lệch số in trên giấy).
3. Mở đúng trang PDF để đọc.

### Giới hạn của bản chuyển tự động

| Nội dung | Độ tin cậy |
|---|---|
| Chữ thường | Tốt. Kiểm số lượng chữ và số theo trang: gần như không mất so với lớp chữ của PDF |
| Bảng có đường kẻ | Đã soát vài trang mẫu. Ô gộp, tiêu đề nhiều tầng, bảng vắt trang vẫn có thể sai |
| Công thức | **Không dùng được.** Vỡ dòng, mất chỉ số, thiếu ký hiệu |
| Ký hiệu Hy Lạp (font Symbol) | Đã đổi về Unicode phần lớn |
| Hình vẽ, bản đồ | Không có trong `.md` |

Trang có dòng `[CẦN ĐỌC ẢNH]` là trang đã phát hiện lỗi. Trang không có dòng đó **chưa chắc** đã đúng.

Bản TCVN 9393:2026 thiếu hình, mất chỉ số trên và dưới, và có một hàng ở Bảng 1 nghi lệch cột; xem ghi chú ở đầu file.

### TCVN 10304:2025

309 chỗ công thức, ký hiệu và hình (là ảnh trên trang web) đã được chép tay theo bản quét; hình vẽ chỉ ghi chú số trang. Bản web **có lỗi**: công thức (25) mất dấu cộng, thiếu số (61), Bảng D.1 mất ô gộp và gạch trên của ký hiệu (đã sửa các chỗ này). Có thể còn lỗi khác chưa phát hiện. Công thức (G.8) chép đúng như bản in nhưng mẫu số cần kỹ sư đối chiếu.

### TCVN 5574:2018: chưa có bản `.md`

Không dùng file PDF "TCVN5574-2018" có lớp chữ đang lưu hành trên mạng (ví dụ ở thư viện số ĐH Kỹ thuật Công nghiệp Thái Nguyên, 193 trang, tạo bằng Word ngày 01/01/2019): đó là **bản khác bản chính thức**. Đã thấy khác ở định nghĩa γb1 (6.1.2.3), Bảng 13 và Bảng C.2 (thiếu CB600-V, năm của TCVN 1651-2), và thiếu các điều 10.4.13, 10.4.14.

## 4. Chuyển lại hoặc thêm tiêu chuẩn

Dùng skill [`pdf-sang-md`](../../.claude/skills/pdf-sang-md/SKILL.md). Thêm tiêu chuẩn mới thì chép PDF vào `TCVN/`, chuyển đổi, rồi thêm một dòng vào danh mục trên.
