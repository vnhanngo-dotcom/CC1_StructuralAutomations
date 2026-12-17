# tools/aci

Chương trình tính độc lập cho bộ ACI. Python chuẩn, không cần thư viện ngoài. Chạy từ thư mục gốc repo.

| File | Việc |
|---|---|
| `b01_ref.py` | Tính dầm B01 theo `docs/tinh-toan/ACI/B01_ACI_00…05` (uốn, cắt, xoắn, võng, cấu tạo). Nguồn `doc_lap` cho ca kiểm `tests/cases/ACI/B01/` |
| `kiem_b01_ref.py` | Tự kiểm `b01_ref.py` với tính tay và lời giải giải tích (22 phép so) |
| `bang_lua_chon_b01.py` | Sinh `docs/tinh-toan/ACI/B01_ACI_06_SoLieuLuaChon.md`: kết quả các ca theo từng phương án L1–L22 |
| `dien_giai_b01.py` | Phần "Công thức" của phụ lục: công thức, điều khoản, trang PDF, thay số một ca cho mỗi lựa chọn |

```powershell
python -I tools/aci/kiem_b01_ref.py
python -I tools/aci/b01_ref.py (Get-ChildItem tests/cases/ACI/B01/*.json)
python -I tools/aci/b01_ref.py --tinh tests/cases/ACI/B01/CK01_CotDon.json
python -I tools/aci/bang_lua_chon_b01.py > docs/tinh-toan/ACI/B01_ACI_06_SoLieuLuaChon.md
```

Mã thoát khi so ca kiểm: `0` khớp, `1` lệch, `2` lỗi chạy (QD03 mục 4).

Ca kiểm chọn phương án L qua khóa `tham_so_lua_chon` (mặc định là cột "Chọn" của `B01_ACI_00_TongQuan.md` mục 4). Khi Nhân chốt khác đề xuất: sửa `MAC_DINH` trong `b01_ref.py`, sinh lại giá trị mong đợi trong PR riêng có lý do (QD03 mục 2).
