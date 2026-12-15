# H-01 — Hướng dẫn cho Huy: chạy kiểm sau khi đổi tên

> Ngày 15/12/2026. Người lập: Nhân. Nhánh: `huy/H01-chay-kiem` (tách từ nhánh PR #1 `nhan/go-skill-khong-co`, đã có đủ file mới).
> Phần sắp xếp, đổi tên của H-01 Nhân đã làm. Huy **chỉ chạy kiểm, xem file, commit kết quả** theo các bước dưới.

## 1. Đã thay đổi gì

| Trước | Sau |
|---|---|
| Mã `P`, `T`, `D`, `M`, `K` | `L` tải trọng, `A` tổng thể, `B` dầm, `F` móng cọc, `M` thép (`C`, `S`, `X` giữ nguyên) — QD02 |
| `templates/CC1-TKB-CAL-S-Beam-Rev12.xlsx` (bản 15) | `templates/TCVN/B01_TCVN_RCBeam.xlsx` |
| `templates/CC1-TKB-CAL-S-Column-Rev06.xlsm` | `templates/TCVN/C01_TCVN_RCColumnWall.xlsm` (chép nguyên file) |
| Các bản cũ `D01_Dam_banN`, `C01_CotVach_banN`, `…-RevNN` | Bỏ khỏi `templates/`; lấy lại từ tag `D01-TCVN-b15`, `C01-TCVN-b5`, `B01-TCVN-rev12`, `C01-TCVN-rev06` |
| `docs/tinh-toan/D01_Dam_NN_*.md`, `C01_CotVach_NN_*.md` | `docs/tinh-toan/TCVN/B01_TCVN_NN_*.md`, `C01_TCVN_NN_*.md` |
| `tools/d01/` (`gen_d01.py`, `apply_d01.ps1`) | `tools/b01/` (`gen_b01.py`, `apply_b01.ps1`) |
| Ô `00_ThongTin!C7` (`BT_Ma`) của file dầm = `D01` | `B01` (tiêu đề theo công thức tự đổi) |

Quy tắc tên file mẫu: `<Mã>_<Bộ>_<MoTa>` (kiến trúc mục 5.1). Tên ISO 19650 `XXX-CC1-XX-XX-CA-S-<Số>` để công cụ tự động ghép sau (mục 5.2), **không** đặt tay trong `templates/`.

Phần tools/c01, Column-Rev06, tài liệu `C01_TCVN_02–04` lấy nguyên từ nhánh `claude/bang-tinh-toan-cot-dce-3d67a1` trong repo riêng của Huy; nhánh đó không cần dùng nữa.

## 2. Chuẩn bị (làm một lần)

1. Chấp nhận lời mời cộng tác: email GitHub, hoặc https://github.com/vnhanngo-dotcom/CC1_StructuralAutomations/invitations
2. Trong thư mục repo trên máy (đang trỏ `origin` về repo riêng), thêm repo chung và lấy nhánh:

   ```powershell
   git remote add cc1 https://github.com/vnhanngo-dotcom/CC1_StructuralAutomations.git
   git fetch cc1
   git switch -c huy/H01-chay-kiem cc1/huy/H01-chay-kiem
   ```

   Máy mới thì clone thẳng: `git clone -b huy/H01-chay-kiem https://github.com/vnhanngo-dotcom/CC1_StructuralAutomations.git`
3. Cần có: Excel (Windows), PowerShell 5.1, Python 3.12 có `openpyxl` (`pip install openpyxl`).

## 3. Việc cần chạy

### 3.1. Sinh lại file danh mục Excel

Script `tools/danh_muc_bang_tinh.py` đã sửa (mã mới, mô tả tiếng Anh, hàm `ten_file`, sheet `QuyTacDatTen`) nhưng **chưa chạy lần nào** vì máy Nhân không có Python.

```powershell
python -P tools/danh_muc_bang_tinh.py docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx docs/assets/cc1_logo_header.png
```

Kiểm:
- Không lỗi `assert` (mô tả ≤ 30 ký tự, không trùng số).
- Mở file: cột "Tên file mẫu" ra dạng `B01_TCVN_RCBeam`; sheet `QuyTacDatTen` có các dòng "Mẫu" ở đầu.
- `git diff docs/tien-do/index.html` **không đổi** (khối `DM` Nhân đã sinh bằng Node theo đúng logic script). Có đổi thì ghi lại trong PR.

### 3.2. Ca kiểm C01 Rev06 (`templates/TCVN/C01_TCVN_RCColumnWall.xlsm`)

File chép nguyên Column-Rev06, không sửa nội dung; chạy lại để có log trên đường dẫn mới:
- Bản cơ bản: `tools/c01/kiem/chay_excel.ps1` rồi `so_python.py` (cách chạy: `docs/tinh-toan/TCVN/C01_TCVN_02_BanCoBan.md`, mục kiểm).
- Nhiều tổ hợp: `nl_cases.py` → `chay_nl.ps1` → `so_nl.py` (`C01_TCVN_03_NhieuToHop.md`).
- Chịu cắt: xuất `dump2.json` rồi `python -I tools/c01/kiem/so_cat.py <dump2.json>` (`C01_TCVN_04_ChiuCat.md`, mục 6).
- Trong Excel: `ChayNL` báo "FS khớp", "Cắt: … tỉ số khớp".

Kết quả phải như lúc dựng Rev06 (1452 tổ hợp KSDA, `so_cat.py` lệch ~10⁻¹⁶, OK/Not OK trùng).

### 3.3. Đối chiếu DCE dầm B01 (Nhân đã chạy: khớp 3 bộ, mã thoát 0)

Chạy lại để xác nhận trên máy Huy:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .claude\skills\tinhdam\scripts\doi_chieu_dce.ps1 -File templates\TCVN\B01_TCVN_RCBeam.xlsx
```

Mã thoát `0` = khớp.

### 3.4. Xem bằng mắt

Mở `B01_TCVN_RCBeam.xlsx` và `C01_TCVN_RCColumnWall.xlsm`: header (logo, mã `B01`/`C01`, REV), bản in (Print Preview) các sheet thuyết minh, không ô `#REF!`/`#NAME?`. Mở xong **đóng không lưu**; nếu Excel bắt lưu thì không commit thay đổi đó (file nhị phân, lưu lại làm khác mã băm mà không đổi nội dung).

## 4. Đưa kết quả lên

1. Commit file danh mục đã sinh lại (và sửa nhỏ nếu có), theo mẫu QD04:

   ```powershell
   git add docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx
   git commit -m "chore(danh-muc): sinh lại danh mục theo mã mới"
   git push -u cc1 huy/H01-chay-kiem
   ```

2. Mở PR `huy/H01-chay-kiem` → `main`, điền mẫu PR, dán log 3.1–3.3 vào mục "Ca kiểm". PR này đã gồm toàn bộ PR #1 nên **thay cho PR #1**; Nhân duyệt và gộp, rồi đóng PR #1.
3. Báo lỗi hoặc chỗ không khớp ở mục "Cần Nhân quyết", không tự sửa công thức hay giá trị mong đợi của ca kiểm (AGENTS.md quy tắc 5).

## 5. Việc sau (không làm trong nhánh này)

- **H-02:** `tools/b01/run_tests.ps1` vẫn đọc `cols2.csv`, `test_noiluc.json` từ thư mục tạm `$SP\d01\`; đưa ca kiểm vào `tests/cases/TCVN/B01/`.
- Từ nay mỗi việc một nhánh `huy/<mã>-<việc>` trên repo chung, tạo từ `main` mới nhất (QD04). Không dùng repo riêng nữa.
