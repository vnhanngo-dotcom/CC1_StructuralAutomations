# QD04 — Quy trình git và duyệt hằng tuần

> Bản v2.1, 15/12/2026. Repo: `vnhanngo-dotcom/CC1_StructuralAutomations`.

## 1. Nhánh

| Nhánh | Ai ghi | Quy tắc |
|---|---|---|
| `main` | **Chỉ Nhân** (merge PR) | Luôn chạy được. Không push thẳng |
| `huy/<mã>-<việc>` | Huy | Ví dụ `huy/C01-nhap-tay`, `huy/H01-sap-xep-templates` |
| `duc/<mã>-<việc>` | Đức | Ví dụ `duc/ACI-B01-beam`, `duc/AISC-M02-flexure` |
| `nhan/<việc>` | Nhân | Quy định, kiến trúc |

- Mỗi nhánh một việc trong `PhanCong.md`. Tạo nhánh từ `main` mới nhất.
- Không sửa file thuộc bộ tiêu chuẩn của người khác. Sửa chung (quy định, mẫu) thì báo trong PR.
- Nhánh đã merge thì xóa.

## 2. Commit

- Mẫu thông điệp: `<loai>(<Mã>/<TC>): <nội dung>`, `<loai>` ∈ `feat`, `fix`, `docs`, `test`, `chore`. Ví dụ `feat(C01/TCVN): thêm cột nhập tay cho P, M2, M3`.
- Không commit: file `~$*`, `.claude/settings.local.json`, `.env`, PDF và bản `.md` của tiêu chuẩn, dữ liệu dự án của chủ đầu tư khi chưa được phép.
- Script PowerShell lưu **UTF-8 có BOM** (PowerShell 5.1 đọc sai tiếng Việt nếu thiếu BOM). File Markdown, Python, JSON lưu UTF-8.

## 3. Pull request và duyệt tuần

| Khi nào | Việc |
|---|---|
| Trong tuần | Làm trên nhánh riêng, đẩy lên GitHub thường xuyên |
| **Hạn nộp: 24:00 thứ Bảy** (Nhân chốt 15/12/2026) | Mở hoặc cập nhật PR vào `main`, điền đủ mẫu PR; nộp báo cáo tuần theo `docs/mau/MAU_BaoCaoTuan.md` (đặt ở `docs/bao-cao-tuan/<yyyy-Www>_<ten>.md`; một người nộp nhiều PR trong tuần thì tách theo việc: `<yyyy-Www>_<ten>_<ID việc>.md`, ví dụ `2026-W51_duc_D-09.md`, mỗi PR mang báo cáo của mình — chốt 16/12/2026) |
| **Duyệt: đầu tuần sau** | Nhân duyệt từng PR: *Approve* → merge; *Request changes* → sửa trong tuần đó |

**Nhân kiểm khi duyệt:**
1. Đúng phạm vi việc, không sửa lan.
2. Bảng tính: danh sách tự kiểm QD01 mục 7.
3. Log ca kiểm có trong PR, mọi ca khớp (QD03).
4. Tài liệu phương pháp cập nhật cùng thay đổi công thức.
5. Tiến độ ghi đúng mức bằng chứng (QD03 mục 5).
6. Code không có ghi chú (AGENTS.md quy tắc 11); file sửa trong PR đã xóa hết ghi chú cũ.

**Cách merge:** *Squash and merge*, tiêu đề PR theo mẫu commit. Mỗi PR thành một commit trên `main`.

## 4. Phiên bản bảng tính

- Khi một bảng tính qua G5, Nhân gắn tag `<Số>-<Lần sửa>` (ví dụ `1101-C01`), trùng `BT_Rev` trong file. Trong quá trình phát triển, `BT_Rev` là `P01`, `P02`…; tag cũ `D01-TCVN-b15`, `C01-TCVN-b5` giữ làm lịch sử.
- Trong `templates/<TC>/` chỉ giữ **một** file mỗi số. Bản cũ lấy từ tag (`git show <tag>:<đường dẫn>`).
- File Excel là nhị phân, git không so khác được: PR thay bảng tính phải kèm **danh sách thay đổi** (sheet, ô, công thức) trong mô tả PR và kết quả so từng ô với bản trước (công cụ `tools/b01/xl_dump.py`).

## 5. Cài đặt GitHub (Nhân làm một lần)

- Đặt nhánh mặc định là `main`.
- Branch protection cho `main`: bắt buộc PR, bắt buộc 1 duyệt, cấm force push, cấm xóa.
- Mời Huy (`PTHoanghuy`) và Đức làm collaborator quyền *Write*.
- `CODEOWNERS` đã đặt Nhân là người duyệt mọi file.
