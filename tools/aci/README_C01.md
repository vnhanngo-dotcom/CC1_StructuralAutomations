# tools/aci — C01 cột, vách (D-05)

Chương trình tính độc lập cho C01 theo ACI 318M-19 (bản hệ SI), N, mm, MPa. Python chuẩn, không cần thư viện ngoài (trừ `tinh_tay_c01_pdf.py`). Chạy từ thư mục gốc repo. Phần B01 (dầm) ở `README.md` của nhánh D-02; khi cả hai được gộp, hai file sẽ nhập làm một.

| File | Việc |
|---|---|
| `c01_ref.py` | Tính cột, vách C01 theo `docs/tinh-toan/ACI/C01_ACI_00…04`: mặt khả năng (P, M3, M2) với trục trung hòa xiên, FS theo tia, các cách so sánh (Bresler, đồng mức tải, trục cố định, lưới Excel), độ mảnh, cắt hai phương, ngưỡng xoắn, cấu tạo cột và vách (`C01_ACI_04` bước 1–13), các nhãn kiểm. Nguồn `doc_lap` cho ca kiểm `tests/cases/ACI/C01/`. Chạy một bộ số: `--tinh <file.json>` |
| `kiem_c01_ref.py` | Tự kiểm `c01_ref.py` với lời giải dạng kín, tích phân lưới, đối xứng, tính tay độ mảnh (35 phép so) |
| `sinh_ca_c01.py` | Sinh 10 ca kiểm nháp `tests/cases/ACI/C01/CK01…CK10` (đầu vào cố định, giá trị mong đợi từ `c01_ref.py`) |
| `tinh_tay_c01_pdf.py` | Sinh `docs/tinh-toan/ACI/C01_ACI_06_TinhTay_TuKiem.pdf`: tính tay độc lập CK01…CK10 (viết lại công thức, vùng nén theo hình học, không gọi `c01_ref.py`), so với giá trị trong ca kiểm. Cần thư viện `pymupdf` và font Arial của Windows |
| `bang_hai_phuong_c01.py` | Sinh `docs/tinh-toan/ACI/C01_ACI_05_SoSanhHaiPhuong.md`: FS của 8 bộ số theo từng cách tính hai phương, sai số lưới, ảnh hưởng L5, L6, L13, L14 |

```powershell
python -I tools/aci/kiem_c01_ref.py
python -I tools/aci/c01_ref.py (Get-ChildItem tests/cases/ACI/C01/*.json)
python -I tools/aci/sinh_ca_c01.py
python -I tools/aci/tinh_tay_c01_pdf.py
python -I tools/aci/bang_hai_phuong_c01.py > docs/tinh-toan/ACI/C01_ACI_05_SoSanhHaiPhuong.md
```

Mã thoát khi so ca kiểm: `0` khớp, `1` lệch, `2` lỗi chạy (QD03 mục 4).

Khi Nhân chốt khác đề xuất: đổi `MAC_DINH` trong `c01_ref.py`, chạy lại `sinh_ca_c01.py`, `bang_hai_phuong_c01.py` trong PR riêng có lý do (QD03 mục 2); `tinh_tay_c01_pdf.py` viết cứng các phương án đề xuất (L5-A, L6-A, L12-A, L13-A, L14-A, L16-A, L17-A, L18-A, L19-C) nên phải sửa công thức tương ứng trước khi sinh lại PDF.
