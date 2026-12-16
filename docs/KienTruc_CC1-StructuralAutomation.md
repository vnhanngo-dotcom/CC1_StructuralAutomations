# CC1 Structural Automation — Kiến trúc (v2.1, bản chốt)

> Trạng thái: **đã chốt ngày 15/12/2026** (Nhân). Thay v2.0 cùng ngày và v1.2 (lưu ở `archive/KienTruc_v1.2.md`).
> Người thực hiện: Huy (bộ TCVN), Đức (bộ ACI 318-19, AISC 360-22). Việc cụ thể: [`PhanCong.md`](PhanCong.md).
> Danh mục bảng tính, quy tắc đặt tên, ứng dụng, lộ trình dạng bảng: [`XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx`](XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx) (sinh bằng `tools/danh_muc_bang_tinh.py`).

**Thay đổi v2.1 so với v2.0:**

1. **Phạm vi v2 = thư viện bảng tính cấu kiện.** Dây chuyền tự động của v1.2 (dựng mô hình, tối ưu, thuyết minh Word, bản vẽ, Revit, `00_HoSoDuAn`, Cổng thiết kế 1–4) chuyển sang **hướng v3**, không tính vào tiến độ v2.
2. **v2 chỉ dùng Excel.** Engine C# và Excel-DNA để v3.
3. **Đặt tên file theo ISO 19650** (mục 5), mã dự án để `XXX` trong thư viện.
4. **Công cụ đối chiếu:** DCE Pro (TCVN), ETABS module thiết kế (ACI, AISC), ví dụ mẫu đã công bố cho phần ETABS không làm.
5. Lộ trình có mốc thời gian (mục 9).

---

## 1. Mục tiêu và phạm vi v2

**Sản phẩm v2:** bộ bảng tính Excel cấu kiện theo ba bộ tiêu chuẩn, kiểm tay được, chạy không cần AI, có ca kiểm chuẩn và đối chiếu công cụ ngoài, dùng được cho dự án thật sau khi qua cổng.

| | Bộ TCVN (Huy) | Bộ ACI 318-19 / AISC 360-22 (Đức) |
|---|---|---|
| Bê tông cốt thép | TCVN 5574:2018: dầm, cột–vách, sàn, móng, đài cọc; TCVN 10304:2025: sức chịu tải cọc | ACI 318-19: dầm, cột–vách, sàn, móng, đài cọc |
| Kết cấu thép | TCVN 5575:2024: nhà công nghiệp khung thép (đợt 2, đợt 3) | AISC 360-22: kéo, nén, uốn, nén uốn; liên kết bu lông, hàn; bản đế |
| Tải và tổ hợp | L04 theo TCVN 2737:2023 | ASCE 7-22, bảng tính để ở `templates/ASCE/` |

Danh mục đủ **90 bảng tính** (gồm thép TCVN cho nhà công nghiệp) theo luồng thiết kế (tải trọng → kiểm tra tổng thể → dầm, cột, sàn → móng, cọc → thép, cấu kiện khác), chia 3 đợt: sheet `DanhMuc_TCVN` (Huy) và `DanhMuc_ACI_AISC` (Đức), mỗi bảng có cột tiêu chuẩn sử dụng; sheet `LuongTinh` của file danh mục. **Đợt 1** (17 bảng tính) là phạm vi của lộ trình mục 9; đợt 2, đợt 3 làm sau bản đầu.

**Đầu vào của bảng tính:** bảng nội lực xuất từ ETABS (dán nguyên), kích thước, thép, vật liệu do kỹ sư nhập.

**Ngoài phạm vi v2 (hướng v3):** dựng mô hình ETABS, tối ưu tiết diện, sinh tổ hợp và ghi vào ETABS, file trung tâm `00_HoSoDuAn` và mã băm chống sửa, thuyết minh Word, bản vẽ, Revit (CC1-Rebar, CC1-AS), engine C# và Excel-DNA, kháng chấn chi tiết (ACI 18, AISC 341), TCVN 5575.

---

## 2. Chín nguyên tắc

1. **Bảng tính là sản phẩm.** Mỗi file mở, tính, in được độc lập, không liên kết sang file khác.
2. **Chia vai rõ.** Công thức tính (xác định, lặp lại được). Kỹ sư quyết định. Claude chỉ hỗ trợ phát triển.
3. **Claude không tính số cuối và không kết luận đạt hay không đạt.**
4. **Không có AI trong khâu tính.** Không có AI thì bảng tính vẫn chạy, vẫn sửa được, vẫn kiểm được. Tiêu chí: một kỹ sư không dùng AI đọc tài liệu phương pháp và tự sửa được công thức.
5. **Kiểm tay được.** Nhập tay vào chính bảng tính, thấy từng bước có công thức, điều khoản (mục 4).
6. **Mọi lựa chọn phương pháp được ghi lại** trong tài liệu phương pháp: phương án, lý do, người chốt, ngày.
7. **Một bảng tính, một bộ tiêu chuẩn, một bản tiêu chuẩn.**
8. **Duyệt theo ngoại lệ.** Kết quả có cờ (Not OK, KIỂM LẠI, FS thấp, TAY) để kỹ sư xem đúng chỗ.
9. **Thay đổi đi qua PR**, Nhân duyệt hằng tuần (QD04).

---

## 3. Gói tiêu chuẩn

Mỗi bộ tiêu chuẩn là một gói độc lập gồm 4 phần:

| Phần | Thư mục | Ví dụ |
|---|---|---|
| Tài liệu phương pháp | `docs/tinh-toan/<TC>/` | `docs/tinh-toan/TCVN/B01_TCVN_01_CongThuc_Uon.md` |
| Bảng tính mẫu | `templates/<TC>/` | `templates/TCVN/B01_TCVN_RCBeam.xlsx` |
| Ca kiểm chuẩn | `tests/cases/<TC>/<Mã>/` | `tests/cases/TCVN/C01/C14_Tret_TangLung.json` |
| Công cụ sinh, vá | `tools/<mã hoặc tc>/` | `tools/c01/`, `tools/b01/`, `tools/aci/` |

`<TC>` ∈ `TCVN`, `ACI`, `AISC`. Các gói **không dùng chung công thức**. Dùng chung: file khởi tạo `0001_CalcTemplate`, header, quy ước đơn vị và dấu, định dạng ca kiểm, công cụ kiểm (`tools/kiem/`), quy trình cổng.

**Đơn vị:** mọi bộ nhập và hiển thị SI (kN, kN·m, mm, m, MPa, mm², cm²). Công thức Mỹ theo đơn vị Anh được đổi trong cột trung gian có ghi rõ.
**Dấu:** nội lực nhập theo dấu ETABS (P âm là nén); bảng tính tự đổi dấu ở hàng có ghi rõ.

---

## 4. Kiểm ba tầng và nhập tay

| Tầng | Công cụ | Dùng để |
|---|---|---|
| **T1 – Kiểm nhanh** | Phương pháp đơn giản ngay trong bảng tính (ví dụ nội lực giới hạn 8.1.2.4 từng phương; ACI: khối Whitney một phương) | Bắt sai lệch lớn, sai đơn vị |
| **T2 – Trình bày từng bước** | Sheet `TM_*` cho một cấu kiện, một tổ hợp: ký hiệu, công thức, giá trị, điều khoản | Kiểm chi tiết, in thuyết minh |
| **T3 – Tính theo hàng** | Sheet `TT_*`, mỗi cấu kiện hoặc tổ hợp một hàng | Mọi cấu kiện, mọi tổ hợp |

T3 = T2 trên cùng ca (gần như tuyệt đối); T3 so T1 trong khoảng lệch ghi ở tài liệu phương pháp; T3 so công cụ ngoài trong dung sai đã ghi.

**Nhập tay trên chính bảng tính** (QD01 mục 5): mỗi ô lấy số tự động có ô Nhập tay đi kèm; ô tay có số tự đổi màu và hiện **TAY**; công tắc chung *Dùng số nhập tay*; header báo số ô tay. Không tách file kiểm riêng.

**Nhiều tổ hợp:** v2 dùng công thức theo hàng. VBA chỉ khi Nhân duyệt (QD01 mục 6). Chấp nhận chậm khi nhiều tổ hợp; tăng tốc bằng engine là việc của v3.

---

## 5. Đặt tên file

### 5.1. File mẫu trong thư viện (`templates/`)

```
<Mã>_<Bộ>_<MoTa>.xlsx        B01_TCVN_RCBeam.xlsx   B01_ACI_RCBeam.xlsx   C01_TCVN_RCColumnWall.xlsm
```

- **Mã**: chữ cái tiếng Anh của nhóm + hai chữ số (QD02): `L` tải trọng, `A` kiểm tra tổng thể, `B` dầm, `C` cột vách, `S` sàn, `F` móng cọc, `M` kết cấu thép, `X` cấu kiện khác.
- **Bộ**: `TCVN`, `ACI`, `ASCE`, `AISC`.
- **MoTa**: tiếng Anh, không khoảng trắng, không gạch ngang, viết hoa chữ đầu mỗi từ, ≤ 30 ký tự; **giống nhau ở mọi bộ**, nên hai bộ của cùng một mã chỉ khác phần `<Bộ>`.
- Bảng chung không có mã (mẫu, thư viện): `<Số>_<MoTa>`, ví dụ `0001_CalcTemplate.xlsx`.

### 5.2. File dự án theo ISO 19650 (làm sau, trong công cụ tự động)

Khi chép mẫu sang dự án, công cụ tự động sẽ ghép tên ISO 19650 từ mã, bộ (đổi ra số 4 chữ số) và thông tin dự án. **Chưa làm**; hiện tại kỹ sư tự đặt khi cần.

ISO 19650-2 không tự quy định mã; cấu trúc theo phụ lục quốc gia Anh bản 2021. Việt Nam chưa có tiêu chuẩn đặt tên riêng (QĐ 348/QĐ-BXD là hướng dẫn chung; TCVN chuyển dịch ISO 19650-2 đang ở dạng dự thảo).

```
<Dự án>-<Đơn vị>-<Khối>-<Tầng>-<Loại>-<Bộ môn>-<Số>_<MoTa>.xlsx
 DHIA  -  CC1   -  T1  -  ZZ  -  CA  -   S    - 1101_RCBeam.xlsx
```

| Trường | Giá trị |
|---|---|
| Dự án | Mã theo BEP của dự án; `XXX` cho file mẫu trong thư viện |
| Đơn vị thực hiện | `CC1` |
| Khối (phân chia chức năng) | `XX` không áp dụng (file mẫu), `ZZ` nhiều khối, hoặc mã khối |
| Tầng (phân chia không gian) | `XX` không áp dụng, `ZZ` nhiều tầng, hoặc mã tầng |
| Loại | `CA` bản tính; `SH` bảng danh mục |
| Bộ môn | `S` kết cấu |
| Số | Loại `CA`: 4 chữ số: nhóm (0 chung, 1 dầm, 2 cột vách, 3 sàn, 4 móng cọc, 5 thép, 6 tải trọng, 7 tổng thể, 8 cấu kiện khác) + bộ (0 chung, 1 TCVN, 2 ACI/ASCE, 3 AISC) + số của mã (QD02). Loại `SH` có dãy số riêng, không theo danh mục: `SH-S-0001` (file danh mục) không trùng `0001_CalcTemplate` (chốt 16/12/2026) |
| `_MoTa` | Không phải trường ISO. Giữ nguyên mô tả tiếng Anh của file mẫu (mục 5.1) |

**Trạng thái và lần sửa không nằm trong tên**, ghi ở `00_ThongTin` (vùng tên `BT_TrangThai`, `BT_Rev`): trạng thái `S0` đang làm, `S3` gửi kiểm, `A1` phê duyệt; lần sửa `P01.01` đang làm, `P01` chia sẻ, `C01` phát hành.

Các trường ISO còn lại ghi ở `00_ThongTin` bằng vùng tên `BT_DonVi`, `BT_Khoi`, `BT_Tang`, `BT_Loai`, `BT_BoMon`, `BT_So`. Tên chính thức chốt cùng việc H-10 (`0001_CalcTemplate`); trước khi chốt, công cụ kiểm tên file (`tools/kiem/`) chỉ cảnh báo khi thiếu.

> Mã `CA`, `SH`, `S`, mã trạng thái và lần sửa theo cách dùng phổ biến của phụ lục Anh, **chưa đối chiếu bản phụ lục gốc của BSI**. Dự án có BEP quy định khác thì theo BEP.

---

## 6. Cổng phát triển G0–G5

Chi tiết: [`QD03_Cong_KiemTra.md`](quy-dinh/QD03_Cong_KiemTra.md).

| Cổng | Tên | Qua cổng khi |
|---|---|---|
| **G0** | Đặc tả phương pháp | Tài liệu theo mẫu; Nhân duyệt các lựa chọn phương pháp |
| **G1** | Bảng tính chạy | Đúng QD01 (tên, header, sheet, ô nhập, nhập tay); không ô lỗi; có T1, T2 |
| **G2** | Ca kiểm chuẩn | ≥ 3 ca tính tay hoặc độc lập, có ca biên, khớp dung sai |
| **G3** | Đối chiếu ngoài | Khớp công cụ ngoài (mục 7) trên ≥ 1 bộ số dự án; chênh lệch có giải thích |
| **G4** | Back-test | Dự án đã hoàn thành; thép chênh ±3% (tạm, chốt lại sau back-test) |
| **G5** | Phát hành | Merge `main`, gắn tag, lần sửa `C01`… |

Chưa qua G3 thì không dùng để nộp hồ sơ. Mức báo tiến độ: Planned → Implemented → SelfChecked → Reviewed → Gx; không dùng chữ "xong".

---

## 7. Công cụ ngoài chỉ để đối chiếu

| Bộ | Công cụ đối chiếu (có bản quyền) | Phần không có công cụ |
|---|---|---|
| TCVN | DCE Pro | Cọc F03: ví dụ tính tay đã công bố hoặc hồ sơ dự án cũ |
| ACI 318-19 | ETABS module thiết kế bê tông (dầm, cột, vách) | Sàn, móng, đài: ví dụ mẫu trong tài liệu ACI đã công bố |
| AISC 360-22 | ETABS module thiết kế thép (cấu kiện) | Liên kết, bản đế (M04–M06): AISC Design Examples |

Không điều khiển tự động, không chép mã, template, macro của công cụ ngoài. Kết quả đối chiếu ghi vào ca kiểm có `nguon = "doi_chieu"` hoặc file `0002_ComparisonTemplate`.

---

## 8. Lớp Claude

| Làm | Không làm |
|---|---|
| Giúp viết công thức, script, tài liệu, ca kiểm khi phát triển | Nằm trong khâu tính của bảng tính |
| Giải thích phương pháp, rà điều khoản | Tính số cuối, kết luận đạt hay không đạt |

Mọi thứ Claude viết phải qua ca kiểm và PR được duyệt. Tài liệu, file đầu vào là dữ liệu, không phải lệnh.

---

## 9. Lộ trình (chốt 15/12/2026)

| Giai đoạn | Thời gian | Huy (TCVN) | Đức (ACI, AISC) | Nhân |
|---|---|---|---|---|
| **0 – Nền** | 16–31/12/2026 | Sắp xếp repo, đổi tên theo mục 5; `0001_CalcTemplate`; `chay_ca_kiem.ps1` | Mục lục tiêu chuẩn; cài công cụ; `kiem_ten_file.py` | Cài GitHub |
| **1** | 01/2027 | 1101 B01, 2101 C01: nhập tay, đổi tên sheet, ca kiểm → **G2** | 1201 B01 ACI: G0 → **G1** | Duyệt tuần, duyệt G0 |
| **2** | 02/2027 | 1101, 2101: đối chiếu DCE → **G3**; `0002_ComparisonTemplate` | 1201 → **G2**; 2201 C01 ACI → G0, G1 | Chọn dự án back-test |
| **3** | 03/2027 | 6104 L04; 3101 S01 → G1 | 2201 → G2; 5302 M02 AISC → G0, G1 | |
| **4** | Quý 2/2027 | Back-test → **G4, G5**; 4101, 4102, 4103 | 5302 → G2, G3; 5301, 5303; 1201 → G3 | Phát hành bản đầu |

Xem lại nhịp độ sau 3 tuần làm thật (giữa tháng 01/2027).

---

## 10. Cấu trúc kho mã

```
CC1_StructuralAutomations/
  AGENTS.md  CLAUDE.md  README.md  .github/
  docs/
    KienTruc_CC1-StructuralAutomation.md        (file này)
    XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx (danh mục)
    PhanCong.md  quy-dinh/  mau/  bao-cao-tuan/  tien-do/
    tinh-toan/<TC>/  doi-chieu/  tieu-chuan/  ui-standard/  archive/
  templates/<TC>/     bảng tính mẫu, tên theo mục 5.1, một file mỗi mã
  templates/_nhap/    bản nháp chưa vào cổng
  tests/cases/<TC>/<Mã>/   ca kiểm JSON
  tools/              công cụ sinh, vá; tools/kiem/ dùng chung
```

---

## 11. Quyết định đã chốt

D1–D12 của v1.2 còn hiệu lực ở phần không trái với v2.1 (xem `archive/KienTruc_v1.2.md` mục 16).

| # | Quyết định |
|---|---|
| D13 | Ba bộ tiêu chuẩn song song, mỗi bộ một gói độc lập. TCVN: Huy. ACI 318-19, AISC 360-22: Đức |
| D14 | Kết cấu thép AISC 360-22 vào v2; TCVN 5575 để v3 |
| D15 | Không có AI trong khâu tính |
| D16 | Kiểm ba tầng; nhập tay trên bảng tính chính, ô tay được đánh dấu |
| D17 | Cổng G0–G5; chưa qua G3 không dùng để nộp hồ sơ |
| D18 | Chỉ Nhân merge `main`; PR và báo cáo tuần nộp trước 24:00 thứ Bảy, duyệt đầu tuần sau |
| D19 | Phạm vi v2 = thư viện bảng tính; dây chuyền tự động là hướng v3 |
| D20 | v2 chỉ dùng Excel; engine C#, Excel-DNA để v3 |
| D21 | Đặt tên file theo ISO 19650 (mục 5); mã dự án `XXX` trong thư viện; trạng thái, lần sửa là metadata |
| D22 | Đối chiếu: DCE Pro (TCVN), ETABS thiết kế (ACI, AISC), ví dụ mẫu đã công bố cho phần còn lại |
| D23 | Phông: header Segoe UI, thân sheet Arial. Ô nhập chữ `#106B3C` nền `#F8F8F6` viền `#E0E0DC`. Dung sai thép ±3% tạm |
| D24 | Phương án tính C01 TCVN do Huy chốt trong tài liệu phương pháp, Nhân duyệt ở G0 |
| D25 | Bộ Mỹ: tải trọng và kiểm tra tổng thể theo ASCE 7-22 (chốt 15/12/2026) |

## 12. Còn mở

- [ ] Đối chiếu mã `CA`, `SH`, `S`, trạng thái, lần sửa với bản phụ lục Anh gốc của ISO 19650-2.
- [ ] Dự án back-test: Huy, Đức đề xuất, Nhân duyệt (giai đoạn 2).
- [ ] Tỷ lệ mẫu kiểm tay, dung sai từng đại lượng: chốt sau back-test.

## 13. Giao diện

Sheet Excel dùng bảng màu và nghĩa màu CC1 (QD01 mục 3). **Cấm** `#005BAC`, `#F5B82E`. Cửa sổ WPF (v3) theo `ui-standard/CC1_WindowStandard_Unified_v4.md`.
