# QD03 — Cổng phát triển và kiểm tra bảng tính

> Bản v2.1, 15/12/2026. Áp dụng cho từng cặp (mã, bộ tiêu chuẩn), ví dụ `C01 / TCVN`, `B01 / ACI`.
> Trạng thái cổng hiện tại của mọi bảng tính ghi ở `PhanCong.md` mục 3 và trên trang theo dõi tiến độ.

## 1. Cổng G0–G5

| Cổng | Tiêu chí bắt buộc | Bằng chứng nộp trong PR | Ai xác nhận |
|---|---|---|---|
| **G0 Đặc tả** | Tài liệu phương pháp theo `docs/mau/MAU_PhuongPhap.md`: phạm vi, điều khoản, ký hiệu, đơn vị, các bước, tầng kiểm T1, giới hạn. Mọi lựa chọn phương pháp có phương án và lý do | File `docs/tinh-toan/<TC>/<Mã>_*.md` | Nhân duyệt lựa chọn phương pháp |
| **G1 Chạy được** | Đúng QD01 (header, sheet, vùng tên, ô nhập, nhập tay); không ô lỗi; có T1 và T2 (`TM_*`) | Ảnh chụp header, `TM_*`; danh sách tự kiểm QD01 mục 7 | Nhân |
| **G2 Ca kiểm chuẩn** | ≥ 3 ca trong `tests/cases/<TC>/<Mã>/`, nguồn `tinh_tay` hoặc `doc_lap` (người khác hoặc chương trình khác tính); ≥ 1 ca biên (mục 3); tất cả khớp dung sai | Log chạy ca kiểm (mục 4) | Nhân |
| **G3 Đối chiếu ngoài** | Khớp một công cụ ngoài trên ≥ 1 bộ số dự án thật; mọi chênh lệch vượt dung sai có giải thích bằng điều khoản hoặc khác biệt phương pháp | Ca kiểm nguồn `doi_chieu` + bảng chênh lệch | Nhân |
| **G4 Back-test** | Chạy trên một dự án đã hoàn thành; thép chênh trong ngưỡng ±3% (tạm, chốt lại sau back-test); kỹ sư dự án xác nhận | Báo cáo back-test `docs/tinh-toan/<TC>/<Mã>_BackTest.md` | Nhân + kỹ sư dự án |
| **G5 Phát hành** | Đã merge `main`, gắn tag `<Mã>-<TC>-b<N>`, cập nhật `PhanCong.md` và tracker | Tag trên GitHub | Nhân |

**Dùng cho dự án:** chưa qua G3 thì chỉ chạy thử song song, không nộp hồ sơ. Qua G3 nhưng chưa G4 thì nộp được khi kỹ sư chủ trì đồng ý và có kiểm tay theo mẫu 100% cấu kiện tới hạn.

**Sửa sau khi đã qua cổng:** đổi công thức thì phải chạy lại toàn bộ ca kiểm. Đổi phương pháp thì quay về G0 cho phần đổi.

## 2. Ca kiểm chuẩn

Mỗi ca là một file JSON trong `tests/cases/<TC>/<Mã>/`, theo mẫu `docs/mau/MAU_CaKiem.json`. Ví dụ đầy đủ: `tests/cases/TCVN/C01/C14_Tret_TangLung.json`.

| Trường | Nội dung |
|---|---|
| `ma`, `tieu_chuan` | Mã bảng tính, bộ và bản tiêu chuẩn |
| `nguon` | `tinh_tay` · `doc_lap` (chương trình độc lập, ví dụ `tools/c01/ndm_ref.py`) · `doi_chieu` (công cụ ngoài) · `du_an` (back-test) |
| `dau_vao` | Đủ để nhập vào bảng tính, đơn vị SI, dấu ETABS |
| `ket_qua` | Mỗi đại lượng: `gia_tri`, `dung_sai` (`tuong_doi` hoặc `tuyet_doi`), `ghi_chu` |
| `nguoi_lap`, `ngay`, `nguoi_kiem` | Người kiểm phải khác người lập với nguồn `tinh_tay` |

**Không** sửa giá trị mong đợi của ca kiểm để bảng tính "khớp". Ca kiểm sai thì sửa trong PR riêng, có lý do.

## 3. Ca biên tối thiểu

| Loại cấu kiện | Ca biên phải có |
|---|---|
| Dầm | M = 0; cốt kép (αm > αR); Q lớn, đai dày; có xoắn (nếu bảng tính hỗ trợ) |
| Cột, vách | N = 0 (uốn thuần); kéo lệch tâm; nén đúng tâm; một phương mô men bằng 0; độ mảnh lớn |
| Thép (AISC) | Tiết diện không đặc chắc (noncompact/slender); Lb lớn (mất ổn định ngang); kéo đứt tiết diện thực |

## 4. Chạy ca kiểm

- Giai đoạn E: script PowerShell + Excel COM, làm trên **bản sao** trong thư mục tạm, ghi đầu vào của ca vào bảng tính, cho Excel tính, so với `ket_qua`. Mã thoát `0` khớp, `1` lệch, `2` lỗi chạy. Mẫu: `.claude/skills/tinhdam/scripts/doi_chieu_dce.ps1`.
- Script chỉ đọc dữ liệu trong repo. **Không** phụ thuộc file nằm ngoài repo (thư mục tạm, máy cá nhân).
- Giai đoạn N: `dotnet test` đọc cùng thư mục `tests/cases/`.

## 5. Mức bằng chứng khi báo tiến độ

| Mức | Nghĩa |
|---|---|
| Planned | Đã lên kế hoạch |
| Implemented | Đã làm, chưa tự kiểm |
| SelfChecked | Bảng tính: đã tự kiểm theo QD01 mục 7, có log ca kiểm. Công cụ (`tools/`): có kiểm thử đơn vị, dán log chạy thật, mọi kiểm thử đạt (chốt 16/12/2026) |
| Reviewed | Nhân đã duyệt PR |
| Gx | Đã qua cổng x |

Báo cáo tuần (`docs/mau/MAU_BaoCaoTuan.md`) ghi mức của từng việc. Không dùng "xong", "hoàn thành" khi chưa tới Reviewed.
