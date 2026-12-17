# tools/aci

Chương trình tính độc lập cho bộ ACI. Python chuẩn, không cần thư viện ngoài (trừ `tinh_tay_b01_pdf.py`). Tính trực tiếp bằng N, mm, MPa theo ACI 318M-19 (bản hệ SI). Chạy từ thư mục gốc repo.

| File | Việc |
|---|---|
| `b01_ref.py` | Tính dầm B01 theo `docs/tinh-toan/ACI/B01_ACI_00…05` (uốn, cắt, xoắn, võng, cấu tạo). Nguồn `doc_lap` cho ca kiểm `tests/cases/ACI/B01/` |
| `kiem_b01_ref.py` | Tự kiểm `b01_ref.py` với tính tay, lời giải giải tích và hệ số bản Inch-Pound quy đổi (46 phép so) |
| `bang_lua_chon_b01.py` | Sinh `docs/tinh-toan/ACI/B01_ACI_06_SoLieuLuaChon.md`: kết quả các ca theo từng phương án L1–L22 |
| `dien_giai_b01.py` | Phần "Công thức" của phụ lục: công thức, điều khoản, trang PDF, thay số một ca cho mỗi lựa chọn |
| `sinh_ca_b01.py` | Sinh 7 ca kiểm nháp `tests/cases/ACI/B01/CK01…CK07` (đầu vào cố định, giá trị mong đợi từ `b01_ref.py`) |
| `tinh_tay_b01_pdf.py` | Sinh `docs/tinh-toan/ACI/B01_ACI_07_TinhTay_TuKiem.pdf`: tính tay độc lập CK01, CK04, CK05, CK07 (viết lại công thức, không gọi `b01_ref.py`), so với giá trị trong ca kiểm. Cần thư viện `pymupdf` và font Arial của Windows |

```powershell
python -I tools/aci/kiem_b01_ref.py
python -I tools/aci/b01_ref.py (Get-ChildItem tests/cases/ACI/B01/*.json)
python -I tools/aci/b01_ref.py --tinh tests/cases/ACI/B01/CK01_CotDon.json
python -I tools/aci/bang_lua_chon_b01.py > docs/tinh-toan/ACI/B01_ACI_06_SoLieuLuaChon.md
python -I tools/aci/sinh_ca_b01.py
python -I tools/aci/tinh_tay_b01_pdf.py
```

Mã thoát khi so ca kiểm: `0` khớp, `1` lệch, `2` lỗi chạy (QD03 mục 4).

Ca kiểm chọn phương án L qua khóa `tham_so_lua_chon` (mặc định là cột "Chọn" của `B01_ACI_00_TongQuan.md` mục 4). Khi Nhân chốt khác đề xuất: sửa `MAC_DINH` trong `b01_ref.py`, chạy lại `sinh_ca_b01.py`, `bang_lua_chon_b01.py`, `tinh_tay_b01_pdf.py` trong PR riêng có lý do (QD03 mục 2). Cột "Ca kiểm" của PDF tính tay báo LỆCH ở chỗ cần xem lại.
