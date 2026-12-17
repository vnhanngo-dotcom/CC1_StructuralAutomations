# CC1 Structural Automation

Bộ bảng tính kết cấu của CC1 theo nhiều bộ tiêu chuẩn, kiểm tay được và chạy không cần AI.

| Bộ tiêu chuẩn | Người phụ trách | Bảng tính |
|---|---|---|
| TCVN (5574:2018, 2737:2023, 10304:2025) | Huy | `templates/` → `templates/TCVN/` |
| ACI 318-19 | Đức | `templates/ACI/` |
| ASCE 7-22 | Đức | `templates/ASCE/` |
| AISC 360-22 | Đức | `templates/AISC/` |

Người duyệt và merge `main`: Nhân, hằng tuần.

## Bắt đầu

1. Đọc [`AGENTS.md`](AGENTS.md) — quy tắc cứng.
2. Đọc [kiến trúc v2.1](docs/KienTruc_CC1-StructuralAutomation.md), [danh mục bảng tính](docs/XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx) và [phân công](docs/PhanCong.md).
3. Quy định: [QD01 Excel](docs/quy-dinh/QD01_BangTinh_Excel.md) · [QD02 Mã bảng tính](docs/quy-dinh/QD02_MaBangTinh_TieuChuan.md) · [QD03 Cổng, ca kiểm](docs/quy-dinh/QD03_Cong_KiemTra.md) · [QD04 Git, duyệt tuần](docs/quy-dinh/QD04_Git_DuyetTuan.md).
4. Mẫu: [tài liệu phương pháp](docs/mau/MAU_PhuongPhap.md) · [ca kiểm](docs/mau/MAU_CaKiem.json) · [báo cáo tuần](docs/mau/MAU_BaoCaoTuan.md).

## Làm việc hằng tuần

```
git checkout main && git pull
git checkout -b huy/C01-nhap-tay        # hoặc duc/ACI-B01-beam
# ... làm, tự kiểm, chạy ca kiểm ...
git push -u origin huy/C01-nhap-tay
# mở PR vào main trước 24:00 thứ Bảy, kèm báo cáo tuần
```

## Dùng bảng tính cho dự án

Chỉ dùng bảng tính đã qua cổng **G3** để nộp hồ sơ (QD03). Sao chép file từ `templates/<TC>/` (ví dụ `templates/TCVN/B01_TCVN_RCBeam.xlsx`) sang thư mục dự án. Không làm thẳng trên file trong repo. Tên ISO 19650 cho dự án sẽ do công cụ tự động ghép (kiến trúc mục 5.2).
