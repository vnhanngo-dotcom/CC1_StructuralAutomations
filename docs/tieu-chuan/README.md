# Thư viện tiêu chuẩn — bộ TCVN

Tiêu chuẩn cơ sở áp dụng cho bảng tính theo bộ TCVN. Cập nhật ngày 27/11/2026.

> **File PDF và `.md` chỉ nằm trên máy, không đưa lên git** (bản quyền và dung lượng). Máy khác phải chép riêng vào `docs/tieu-chuan/TCVN/`. Chỉ file mục lục này được đưa lên git.

## 1. Danh mục

| Số hiệu | Nội dung | Số trang | Bản `.md` | Tên file trong `TCVN/` (bắt đầu bằng) |
|---|---|---|---|---|
| QCVN 02:2022/BXD | Số liệu điều kiện tự nhiên dùng trong xây dựng | 618 | Có | `QCVN-02-2022_BXD` |
| QCVN 03:2022/BXD | Phân cấp công trình phục vụ thiết kế xây dựng | 11 | **Chưa** (bản quét) | `QCVN-03-2022` |
| TCVN 2737:2023 | Tải trọng và tác động | 87 | Có | `TCVN-2737 2023` |
| TCVN 5574:2018 | Thiết kế kết cấu bê tông và bê tông cốt thép | 194 | **Chưa** (bản quét) | `TCVN-5574-2018` |
| TCVN 5575:2024 | Thiết kế kết cấu thép | 248 | Có | `TCVN-5575-2024` |
| TCVN 9362:2026 | Thiết kế nền cho nhà và công trình | 209 | Có | `TCVN-9362-2026` |
| TCVN 9386-1:2025 | Thiết kế kết cấu chịu động đất, phần 1 | 212 | Có | `TCVN-9386-1-2025` |
| TCVN 9393:2026 | Cọc: các phương pháp thử tải hiện trường | — | Có (**bản web**) | `TCVN-9393-2026` (không có PDF) |
| TCVN 9394:2012 | Đóng và ép cọc: thi công và nghiệm thu | 24 | Có | `TCVN-9394-2012` |
| TCVN 10304:2025 | Thiết kế móng cọc | 124 | **Chưa** (bản quét) | `TCVN-10304-2025` |

## 2. Nguồn

- Chín file PDF do kỹ sư cung cấp, chép nguyên văn từ thư mục `TieuChuanThietKe`.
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

## 4. Chuyển lại hoặc thêm tiêu chuẩn

Dùng skill [`pdf-sang-md`](../../.claude/skills/pdf-sang-md/SKILL.md). Thêm tiêu chuẩn mới thì chép PDF vào `TCVN/`, chuyển đổi, rồi thêm một dòng vào danh mục trên.
