# CC1 Structural Automation — Kiến trúc (v2.0)

> Trạng thái: **bản chốt hướng v2.0, ngày 15/12/2026**. Thay cho v1.2 (lưu ở `archive/KienTruc_v1.2.md`).
> Người duyệt: Nhân. Người thực hiện: Huy (bộ TCVN), Đức (bộ ACI, AISC). Chi tiết phân công: [`PhanCong.md`](PhanCong.md).
> Số liệu ghi "đề xuất" chốt sau back-test.

**Thay đổi v2.0 so với v1.2:**

1. **Nhiều bộ tiêu chuẩn chạy song song:** TCVN (Huy), ACI 318-19 và AISC 360-22 (Đức). Thêm **kết cấu thép** vào phạm vi (v1.2 để ngoài).
2. **Không có AI trong khâu tính.** AI chỉ giúp viết công cụ và soạn văn. Mọi con số trong hồ sơ do công thức Excel hoặc code cố định sinh ra (mục 2).
3. **Kiểm ba tầng** T1 / T2 / T3 và **nhập tay ngay trên bảng tính chính** (mục 6).
4. **Cổng phát triển G0–G5** cho từng bảng tính, tách khỏi **Cổng thiết kế 1–4** của từng dự án (mục 7).
5. Ghi nhận **giai đoạn E (Excel thuần)** đang làm. Engine .NET là **giai đoạn N**, làm sau khi phương pháp đã chốt (mục 4).
6. Quy trình nhánh git và **duyệt hằng tuần** vào `main` (quy định [`QD04`](quy-dinh/QD04_Git_DuyetTuan.md)).

---

## 1. Mục tiêu và phạm vi

**Đầu vào:** bản vẽ kiến trúc, công năng, yêu cầu tải trọng, mô hình ETABS/SAFE/SAP2000.
**Đầu ra:** bảng tính cấu kiện, thuyết minh, dữ liệu thép cho bản vẽ và Revit (CC1-Rebar, CC1-AS).

| Phạm vi v2 | Bộ TCVN (Huy) | Bộ ACI 318-19 / AISC 360-22 (Đức) |
|---|---|---|
| Bê tông cốt thép | TCVN 5574:2018: dầm, cột–vách, sàn, móng | ACI 318-19: dầm, cột–vách, sàn, móng |
| Kết cấu thép | TCVN 5575:2024 (sau) | AISC 360-22: cấu kiện chịu kéo, nén, uốn, nén uốn; liên kết bu lông, hàn; bản đế |
| Tải và tổ hợp | TCVN 2737:2023, TCVN 9386:2025 | ASCE 7 (chỉ khi dự án yêu cầu) |

**Ngoài phạm vi v2:** tính phần tử hữu hạn riêng (dùng phần mềm CSI), móng bè phức tạp (làm tay, nhập kết quả vào), thiết kế kháng chấn chi tiết theo ACI chương 18 và AISC 341 (để v3).

---

## 2. Chín nguyên tắc

1. **Một nguồn sự thật.** Hồ sơ dự án là bộ file Excel của dự án. Sản phẩm khác sinh từ đó.
2. **Chia vai rõ.** Công cụ tính (xác định, lặp lại được). Kỹ sư quyết định. Claude chỉ đề xuất và soạn văn.
3. **Claude không tính số cuối và không kết luận đạt hay không đạt.**
4. **Không có AI trong khâu tính.** Không có AI thì bảng tính vẫn chạy, vẫn sửa được, vẫn kiểm được. Tiêu chí kiểm: một kỹ sư không dùng AI đọc tài liệu phương pháp và tự sửa được công thức.
5. **Kiểm tay được.** Mọi kết quả có đường kiểm: nhập tay vào chính bảng tính, thấy từng bước có công thức, điều khoản (mục 6).
6. **Mọi đề xuất và quyết định được ghi lại** (đầu vào, đề xuất, lý do, quyết định, người, thời điểm).
7. **Đổi ngược dòng thì các bước sau thành "cũ"** và phải sinh lại.
8. **Duyệt theo ngoại lệ**, không duyệt toàn bộ.
9. **Chạy không giao diện (headless)** từ giai đoạn N: mọi bước gọi được bằng dòng lệnh.

---

## 3. Kiến trúc tổng thể

```
┌──────────────────────────────────────────────────────────────┐
│ L5  Giao diện: Excel (ribbon ở giai đoạn N) · Gói duyệt · CLI │
├──────────────────────────────────────────────────────────────┤
│ L4  Lớp Claude: đề xuất, giải thích, soạn thuyết minh        │
│     (ngoài khâu tính; đầu ra luôn chờ kỹ sư quyết)           │
├──────────────────────────────────────────────────────────────┤
│ L3  Điều phối: giai đoạn, Cổng thiết kế 1–4, nhật ký         │
├───────────────┬──────────────────────────┬───────────────────┤
│ L2  Bộ nối    │ CSI · Excel · CAD        │ Revit · Word      │
├───────────────┴──────────────────────────┴───────────────────┤
│ L1  Core: tính toán thuần theo GÓI TIÊU CHUẨN                │
│     TCVN │ ACI │ AISC  (không biết Excel/CSI/CAD)            │
├──────────────────────────────────────────────────────────────┤
│ L0  Hồ sơ dự án = bộ Excel theo dự án (nguồn duy nhất)       │
└──────────────────────────────────────────────────────────────┘
```

### 3.1 Gói tiêu chuẩn

Mỗi bộ tiêu chuẩn là **một gói độc lập** gồm 4 phần, nằm ở các thư mục cùng tên:

| Phần | Thư mục | Ví dụ TCVN | Ví dụ ACI |
|---|---|---|---|
| Tài liệu phương pháp | `docs/tinh-toan/<TC>/` | `D01_Dam_01_CongThuc_Uon.md` | `D01_Beam_01_Flexure.md` |
| Bảng tính | `templates/<TC>/` | `D01_TCVN_Dam.xlsx` | `D01_ACI_Beam.xlsx` |
| Ca kiểm chuẩn | `tests/cases/<TC>/<Mã>/` | `C14_Tret_TangLung.json` | |
| Công cụ sinh, vá, kiểm | `tools/<tc>/` | `tools/c01/`, `tools/d01/` | `tools/aci/` |

`<TC>` ∈ `TCVN`, `ACI`, `AISC`. Hai gói **không dùng chung công thức**. Chỉ dùng chung: header Excel, quy ước đơn vị và dấu, định dạng ca kiểm, quy trình cổng. Mã bảng tính theo [`QD02`](quy-dinh/QD02_MaBangTinh_TieuChuan.md).

**Đơn vị:** gói TCVN và ACI, AISC đều nhập, hiển thị theo SI (kN, kN·m, mm, MPa). Khi tiêu chuẩn Mỹ cho công thức theo đơn vị Anh (psi, in), bảng tính đổi đơn vị **trong cột trung gian có ghi rõ**, không bắt người dùng nhập đơn vị Anh. Ngoại lệ phải ghi trong tài liệu phương pháp.

---

## 4. Hai giai đoạn công nghệ

| | Giai đoạn E (đang làm) | Giai đoạn N (sau) |
|---|---|---|
| Phần tính | Công thức Excel thuần trong file `.xlsx` | Engine C# `netstandard2.0` (L1) |
| Nhiều tổ hợp | Công thức kéo theo hàng. VBA chỉ khi được duyệt (QD01 mục 6) | Engine tính, ghi kết quả vào Excel |
| Kiểm | Ca kiểm chuẩn chạy bằng script COM | `dotnet test` trên cùng ca kiểm |
| Giao diện | Excel | Excel-DNA (ribbon, hàm UDF) |

**Quy tắc chuyển giai đoạn:**
- Bảng tính chỉ chuyển sang N khi đã qua **G3** (mục 7.1): phương pháp đã chốt và đã khớp đối chiếu.
- Engine phải cho kết quả **trùng** bảng tính giai đoạn E trên toàn bộ ca kiểm (dung sai số học 1e-6 tương đối).
- Sau khi chuyển, bảng tính vẫn giữ **sheet `TT_*` bằng công thức** cho tổ hợp nguy hiểm nhất. Đây là tầng kiểm T2, không bỏ.
- Ngôn ngữ: Core VB.NET có sẵn của KCTool giữ nguyên. Phần mới viết C#.

---

## 5. Hồ sơ dự án = bộ Excel (L0)

Giữ nguyên v1.2 mục 4: bộ file theo dự án (`00_HoSoDuAn`, `P04_TaiTrong_ToHop`, bảng tính theo mã, `DoiChieu_*`), chủ dữ liệu, mã băm chống sửa sau khi chốt, lan truyền "cũ".

Quy định chi tiết cho **mọi file Excel** nằm ở [`QD01_BangTinh_Excel.md`](quy-dinh/QD01_BangTinh_Excel.md): tên sheet, header 6 mục (đã chốt từ v1.2), ô nhập, nhập tay, vùng tên, đơn vị, dấu, định dạng, in.

---

## 6. Kiểm ba tầng và nhập tay

| Tầng | Công cụ | Dùng để | Ai kiểm |
|---|---|---|---|
| **T1 – Kiểm nhanh** | Phương pháp đơn giản ngay trong bảng tính (ví dụ nội lực giới hạn 8.1.2.4 từng phương; ACI: khối Whitney một phương) | Bắt sai lệch lớn: sai số liệu, sai đơn vị | Kỹ sư |
| **T2 – Excel trong suốt** | Sheet `TT_*` / `TM_*` hiện từng bước cho một cấu kiện, một tổ hợp: ký hiệu, công thức, giá trị, điều khoản | Kiểm chi tiết, làm thuyết minh | Kỹ sư |
| **T3 – Tính hàng loạt** | Công thức theo hàng (giai đoạn E) hoặc engine (giai đoạn N) | Mọi tổ hợp, mọi cấu kiện | Ca kiểm tự động |

**Khớp giữa các tầng:** T3 = T2 trên cùng ca (gần như tuyệt đối). T3 so T1 nằm trong khoảng lệch đã ghi trong tài liệu phương pháp. T3 so công cụ ngoài nằm trong dung sai đã ghi.

**Nhập tay trên chính bảng tính** (QD01 mục 5): mỗi ô lấy số tự động (kích thước, thép, nội lực) có ô **Nhập tay** đi kèm. Để trống thì dùng số tự động, gõ số thì dùng số tay. Ô tay có số tự đổi màu và hiện chữ **TAY**. Có công tắc chung *Dùng số nhập tay: Có/Không*. Header báo số ô tay đang dùng. Không tách file kiểm riêng.

---

## 7. Cổng

### 7.1 Cổng phát triển G0–G5 (cho mỗi bảng tính, mỗi bộ tiêu chuẩn)

Chi tiết tiêu chí và bằng chứng: [`QD03_Cong_KiemTra.md`](quy-dinh/QD03_Cong_KiemTra.md).

| Cổng | Tên | Qua cổng khi |
|---|---|---|
| **G0** | Đặc tả phương pháp | Tài liệu phương pháp theo mẫu, đủ điều khoản, ký hiệu, đơn vị; Nhân duyệt các lựa chọn phương pháp |
| **G1** | Bảng tính chạy | Đúng QD01 (header, sheet, ô nhập, nhập tay); không ô lỗi; có T1, T2 |
| **G2** | Ca kiểm chuẩn | Ít nhất 3 ca tính tay hoặc tính độc lập trong `tests/cases/`, khớp dung sai; có ca biên |
| **G3** | Đối chiếu ngoài | Khớp một công cụ ngoài (DCE, ETABS design, spColumn, RAM, IDEA StatiCa…) trên ít nhất 1 bộ số dự án; mọi chênh lệch có giải thích |
| **G4** | Back-test | Chạy trên một dự án đã hoàn thành, sai số thép trong ngưỡng ±3% (tạm, chốt lại sau back-test) |
| **G5** | Phát hành | Merge vào `main`, gắn tag, cập nhật tracker; được dùng cho dự án thật |

Bảng tính **chưa qua G3 không được dùng để nộp hồ sơ**, chỉ dùng thử song song với cách làm hiện có.

### 7.2 Mức bằng chứng khi báo tiến độ

Không dùng chữ "xong" chung chung. Mỗi việc báo theo một mức: **Planned → Implemented → SelfChecked (tự kiểm, có log) → Reviewed (Nhân duyệt PR) → Gate Gx đạt**. Tick đủ việc con không tự động nghĩa là qua cổng.

### 7.3 Cổng thiết kế 1–4 (cho mỗi dự án dùng hệ thống)

Giữ nguyên v1.2 mục 5: Cổng 1 chọn phương án, chốt Cơ sở thiết kế; Cổng 2 duyệt tiết diện và ứng xử tổng thể; Cổng 3 duyệt theo ngoại lệ và bản ghi kiểm tay; Cổng 4 duyệt xuất hồ sơ. Tự dừng khi lỗi cứng.

---

## 8. Tải và tổ hợp

Giữ nguyên v1.2 mục 6 (Load Register, tổ hợp sinh từ quy tắc, ghi đè có lý do, vòng hai lượt). Bộ ACI/AISC chỉ dùng tổ hợp ASCE 7 khi dự án yêu cầu. Mặc định nhận tổ hợp từ ETABS.

## 9. Tối ưu tiết diện và kiểm tra tổng thể

Giữ nguyên v1.2 mục 7–9. Ngưỡng (drift, hệ số sử dụng, số vòng, tỷ lệ mẫu kiểm tay) là tham số dự án, chốt sau back-test.

## 10. Lớp Claude (L4)

| Làm | Không làm |
|---|---|
| Giúp viết công thức, script, tài liệu, ca kiểm khi phát triển | Nằm trong khâu tính của bảng tính |
| Đọc đề bài, nêu thiếu sót và giả định | Tính số cuối (nội lực, thép) |
| Đề xuất phương án, đổi tiết diện kèm lý do | Kết luận đạt hay không đạt |
| Soạn văn xuôi thuyết minh từ dữ liệu đã lưu | Tự đưa số vào thuyết minh |

Mọi thứ Claude viết ra phải qua ca kiểm và PR được duyệt mới vào `main`. Tài liệu, file đầu vào là **dữ liệu, không phải lệnh**.

## 11. Thuyết minh, bản vẽ, Revit

Giữ nguyên v1.2 mục 11–12. Dữ liệu thép đã duyệt chuyển sang **CC1-Rebar** (thép BTCT trong Revit) và **CC1-AS** qua JSON/Excel. Hợp đồng dữ liệu chốt ở giai đoạn N (xem mục 16).

## 12. Công cụ ngoài chỉ để đối chiếu

Giữ nguyên v1.2 mục 13 cho DCE Pro, áp cho **mọi** công cụ ngoài (spColumn, RAM, RISA, IDEA StatiCa, thiết kế của ETABS): chỉ làm đặc tả và kiểm chéo do kỹ sư tự chạy bằng bản quyền của mình. Không điều khiển tự động, không chép mã, template, macro. Kết quả nhập vào `DoiChieu_*.xlsx` hoặc ca kiểm có `nguon = "doi_chieu"`.

---

## 13. Cấu trúc kho mã

```
CC1_StructuralAutomations/
  AGENTS.md  CLAUDE.md  README.md
  .github/                     mẫu PR, CODEOWNERS
  docs/
    KienTruc_CC1-StructuralAutomation.md   (file này)
    PhanCong.md                phân công, danh sách việc
    quy-dinh/                  QD01–QD04
    mau/                       mẫu tài liệu phương pháp, báo cáo tuần, ca kiểm
    tinh-toan/<TC>/            tài liệu phương pháp theo bộ tiêu chuẩn
    doi-chieu/                 đặc tả công cụ ngoài
    tieu-chuan/                mục lục tiêu chuẩn (PDF không lên git)
    ui-standard/               bản sao chuẩn giao diện CC1BIMTools v4
    tien-do/                   nguồn của trang theo dõi tiến độ
    archive/                   bản cũ, chỉ để tra
  templates/<TC>/              bảng tính phát hành (một file cho mỗi mã)
  templates/_nhap/             bản nháp chưa vào quy trình cổng
  tests/cases/<TC>/<Mã>/       ca kiểm chuẩn (JSON)
  tools/                       công cụ sinh, vá, kiểm bảng tính
  src/                         (giai đoạn N) CC1.Core, CC1.Project, CC1.Adapters.*, CC1.Cli, CC1.Excel
```

Bảng tính hiện tại của Huy (`templates/D01_Dam_ban*.xlsx`, `templates/C01_CotVach_ban*.xlsm`) chuyển sang `templates/TCVN/` theo việc **H-01** trong `PhanCong.md`.

---

## 14. Lộ trình

| Mốc | Nội dung | Ai | Tiêu chí xong |
|---|---|---|---|
| **E0** | Khung quy định v2.0 (bản này), cấu trúc repo, mẫu, tracker | Nhân | Đã có trên `main` |
| **E1** | TCVN: D01, C01 qua G2; Huy chốt phương án C01 (P1–P3); nhập tay | Huy | D01, C01 đạt G2 |
| **E2** | ACI D01 trước, rồi ACI C01; sau đó AISC K02, K01, K03 — đều qua G2 | Đức | Các mã đạt G2 |
| **E3** | Đối chiếu ngoài và back-test (G3, G4) cho các mã đã G2 | Huy, Đức | Đạt G4 |
| **M0–M1** | Khung .NET, Open XML, mã băm, CLI; Tải và tổ hợp (P04) | Theo phân công | Như v1.2 mục 15 |
| **N1** | Engine C# cho các mã đã G3; Excel-DNA | Theo phân công | Engine trùng bảng tính E trên mọi ca kiểm |
| **M2–M6** | Dựng mô hình, tối ưu, thuyết minh, bản vẽ, Revit | | Như v1.2 mục 15 |

---

## 15. Quyết định đã chốt

D1–D12 của v1.2 giữ nguyên (xem `archive/KienTruc_v1.2.md` mục 16). Thêm:

| # | Quyết định |
|---|---|
| D13 | Nhiều bộ tiêu chuẩn chạy song song, mỗi bộ là một gói độc lập (mục 3.1). TCVN: Huy. ACI, AISC: Đức |
| D14 | Kết cấu thép (AISC 360, sau đó TCVN 5575) vào phạm vi v2 |
| D15 | Không có AI trong khâu tính. Bảng tính chạy và kiểm được khi không có AI |
| D16 | Kiểm ba tầng T1/T2/T3; nhập tay ngay trên bảng tính chính, ô tay được đánh dấu |
| D17 | Cổng phát triển G0–G5 cho mỗi bảng tính; chưa qua G3 không dùng để nộp hồ sơ |
| D18 | Chỉ Nhân merge vào `main`, duyệt hằng tuần qua PR; phiên bản bảng tính quản lý bằng git tag, không bằng tên file |

## 16. Cần xác nhận

- [x] Phông: header Segoe UI, thân sheet tính Arial (Nhân chốt 15/12/2026).
- [x] Ô nhập: chữ xanh `#106B3C`, nền `#F8F8F6`, viền `#E0E0DC` (Nhân chốt 15/12/2026).
- [ ] Ngưỡng: ±3% thép dùng tạm (Nhân chốt 15/12/2026); tỷ lệ mẫu kiểm tay, dung sai từng đại lượng — chốt sau back-test.
- [ ] Dự án mẫu cho back-test: Huy đề xuất một cho TCVN, Đức một cho ACI/AISC, Nhân duyệt.
- [x] Phiên bản: ACI 318-19, AISC 360-22 (Nhân chốt 15/12/2026).
- [x] Phương án tính C01 TCVN (P1–P3): giao Huy chốt, ghi trong tài liệu phương pháp; Nhân duyệt ở G0.
- [ ] Hợp đồng dữ liệu thép sang CC1-Rebar và CC1-AS.
- [ ] Các mục còn mở của v1.2 mục 17 (CSiAPIv1, UDF, hiệu năng Excel lớn).

## 17. Giao diện

Giữ nguyên v1.2 mục 18: cửa sổ WPF theo `ui-standard/CC1_WindowStandard_Unified_v4.md`; sheet Excel, gói duyệt, Word dùng chung bảng màu và nghĩa màu CC1 (`#106B3C`, `#FF3100`, `#3B3838`, `#888884`, `#E0E0DC`…). **Cấm** `#005BAC`, `#F5B82E`. Chi tiết cho Excel ở QD01.
