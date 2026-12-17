# tools/kiem — công cụ kiểm dùng chung

Công cụ kiểm dùng chung các bộ tiêu chuẩn (kiến trúc mục 3). Mỗi công cụ một mục dưới đây.

## kiem_ten_file.py (việc D-09)

Kiểm tên file bảng tính theo kiến trúc mục 5 và các vùng tên trong sheet `00_ThongTin`. Chỉ đọc, không sửa file, không tính toán.

### Chạy

Cần Python 3.10 trở lên và `openpyxl`.

```
python -I tools/kiem/kiem_ten_file.py                       # kiểm mọi .xlsx, .xlsm trong templates/ (bỏ qua _nhap/)
python -I tools/kiem/kiem_ten_file.py templates/ACI         # một thư mục
python -I tools/kiem/kiem_ten_file.py D:/DuAn/DHIA-CC1-T1-ZZ-CA-S-1201_RCBeam.xlsx
python -I tools/kiem/kiem_ten_file.py --chi-ten templates   # chỉ kiểm tên, không mở file
python -I tools/kiem/kiem_ten_file.py --json templates      # kết quả JSON
```

Tham số `--danh-muc <file>` để dùng file danh mục khác (mặc định `docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx`).

**Mã thoát:** `0` không có lỗi (có thể có cảnh báo) · `1` có ít nhất một lỗi · `2` không chạy được (thiếu danh mục, đường dẫn không có, không có file nào).

### Kiểm gì

| Dạng tên | Ví dụ | Kiểm |
|---|---|---|
| File mẫu `<Mã>_<Bộ>_<MoTa>` | `B01_ACI_RCBeam.xlsx` | Mã (chữ L A B C S F M X + 2 số), bộ (TCVN, ACI, ASCE, AISC), mô tả (chữ không dấu, viết hoa chữ đầu, ≤ 30 ký tự); tên có trong danh mục; file bộ TCVN, ACI, ASCE, AISC nằm đúng `templates/<Bộ>/` |
| Bảng chung `<Số>_<MoTa>` | `0001_CalcTemplate.xlsx` | Số và mô tả khớp danh mục |
| Tên ISO 19650 | `DHIA-CC1-T1-ZZ-CA-S-1201_RCBeam.xlsx` | Mã dự án 2–6 ký tự in hoa, đơn vị `CC1`, khối và tầng 2 ký tự, loại `CA`/`SH`, bộ môn `S`, số 4 chữ số; với `CA`: số có trong danh mục và mô tả trùng mô tả của số đó |
| Mọi dạng | `B01_ACI_RCBeam_P01.xlsx` | Không có trạng thái, lần sửa, `_nhap`… trong tên; đuôi `.xlsx` (`.xlsm` thì cảnh báo); không phải file tạm `~$` |
| File mẫu, bảng chung | `B01_ACI_RCBeam.xlsx` và `B01_ACI_RCBeam.xlsm` cùng thư mục | Mỗi số chỉ một file trong một thư mục (QD04 mục 4) |

Khi mở file (bỏ qua nếu có `--chi-ten`):

- Có sheet `00_ThongTin` và các vùng tên trỏ một ô, đặt cấp workbook hoặc cấp sheet `00_ThongTin`: `BT_Ma`, `BT_Ten`, `BT_TieuChuan`, `BT_TrangThai`, `BT_Rev`, `DA_Ma` (định danh bảng tính) và `BT_Ngay`, `BT_NguoiLap`, `DA_Ten` (header, QD01 mục 3). Thiếu vùng tên là lỗi. Ô trống: nhóm định danh là lỗi; nhóm header là cảnh báo, vì người lập nhập khi dùng.
- `BT_Ma` trùng mã trong tên; `BT_TieuChuan` chứa tiêu chuẩn gốc của danh mục (ví dụ `ACI 318-19`, `ASCE 7-22`; `ASCE/SEI 7-22` coi như `ASCE 7-22`; bản SI `ACI 318M-19` coi như `ACI 318-19`, cùng số điều khoản); `BT_TrangThai` là `S0`, `S1`–`S4`, `A1`…, `B1`…, `CR`; `BT_Rev` dạng `P01.01`, `P01`, `C01`.
- `DA_Ma`: file dự án phải trùng mã dự án trong tên (lỗi); file mẫu thư viện để `XXX` (cảnh báo).
- Trường ISO `BT_DonVi`, `BT_Khoi`, `BT_Tang`, `BT_Loai`, `BT_BoMon`, `BT_So`: có thì phải trùng tên file (lỗi); chưa có thì cảnh báo. **Tên các vùng này là đề xuất, chờ H-10 chốt trong `0001_CalcTemplate`**; đổi tên thì sửa `VUNG_ISO_CHO_H10` trong script.

Danh sách mã, số, mô tả, tiêu chuẩn đọc từ sheet `DanhMuc_TCVN`, `DanhMuc_ACI_AISC` của file danh mục, không chép vào script. Sửa danh mục thì sửa `tools/danh_muc_bang_tinh.py` rồi sinh lại (QD02 mục 2).

### Kiểm thử

```
python -I -m unittest discover -s tools/kiem/tests -v
```

Kiểm thử tự tạo danh mục và bảng tính giả trong thư mục tạm, không đụng file trong repo.
