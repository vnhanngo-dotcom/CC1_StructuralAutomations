# CC1 Structural Automation — Kiến trúc chốt (v1.2)

> Trạng thái: **đã thống nhất hướng**, dùng để bắt tay làm. Số liệu ngưỡng ghi "đề xuất" sẽ chốt sau khi chạy thử trên một dự án đã hoàn thành.
> Tiêu chuẩn (TCVN / ACI / EC) chỉ là **bộ tham số chọn một lần cho mỗi dự án**, không nằm trong kiến trúc.
>
> **Thay đổi v1.1:** (1) sản phẩm rời và nơi lưu của mỗi dự án là **bộ file Excel tính toán**, bỏ CSDL SQLite riêng; (2) DCE Pro **chỉ dùng để đối chiếu**, không nằm trong dây chuyền, không điều khiển tự động.
>
> **Thay đổi v1.2:** thêm quy chuẩn giao diện theo CC1BIMTools (mục 18) và **header chuẩn của file Excel, đã chốt (mục 4.5)**.

---

## 1. Mục tiêu và phạm vi

**Đầu vào:** bản vẽ kiến trúc, công năng, yêu cầu tải trọng.
**Đầu ra:** phương án kết cấu đã duyệt, mô hình tính trong ETABS/SAFE/SAP2000, nội lực và bố trí thép, kiểm tra tổng thể và cục bộ, thuyết minh tính toán, bản vẽ CAD và mô hình Revit kèm viewport, sheet.

**Nguyên tắc vận hành:** máy làm phần lặp lại, Claude đề xuất và soạn nháp, **kỹ sư chỉ duyệt tại các cổng**. Sản phẩm chỉ kiểm tay theo mẫu (xem mục 9).

**Ngoài phạm vi v1:** kết cấu thép, tính toán phần tử hữu hạn riêng (dùng phần mềm CSI), thiết kế móng bè phức tạp (làm tay ngoài hệ thống, nhập kết quả vào).

---

## 2. Bảy nguyên tắc

1. **Một nguồn sự thật.** Hồ sơ dự án là **bộ file Excel của dự án**, vừa là nơi lưu vừa là sản phẩm giao. ETABS, CAD, Revit, thuyết minh là sản phẩm sinh ra từ bộ Excel; kết quả phần mềm được đọc về bộ Excel.
2. **Chia vai rõ.** Claude đề xuất và diễn giải. Công cụ tính và sinh dữ liệu (xác định, lặp lại được). Kỹ sư quyết định.
3. **Claude không tính số cuối và không kết luận đạt hay không đạt.**
4. **Mọi đề xuất và quyết định được ghi lại** (đầu vào, đề xuất, lý do, quyết định, người, thời điểm).
5. **Đổi ngược dòng thì các bước sau thành "cũ"** và phải sinh lại.
6. **Duyệt theo ngoại lệ**, không duyệt toàn bộ.
7. **Chạy không giao diện (headless).** Mọi bước gọi được bằng dòng lệnh, giao diện chỉ là lớp ngoài.

---

## 3. Kiến trúc tổng thể

```
┌──────────────────────────────────────────────────────────────┐
│ L5  Giao diện: Excel ribbon · Gói duyệt cổng (1 trang) · CLI │
├──────────────────────────────────────────────────────────────┤
│ L4  Lớp Claude: đề xuất, giải thích, soạn thuyết minh        │
│     (gọi qua hàm có schema, kết quả luôn được lưu)           │
├──────────────────────────────────────────────────────────────┤
│ L3  Điều phối (Orchestrator): giai đoạn A–D, 4 cổng, nhật ký │
├───────────────┬──────────────────────────┬───────────────────┤
│ L2  Bộ nối    │ CSI · Excel · CAD        │ Revit · Word      │
├───────────────┴──────────────────────────┴───────────────────┤
│ L1  Core: tính toán thuần, tham số tiêu chuẩn, sinh tổ hợp,  │
│     tối ưu tiết diện, kiểm tra (không biết Excel/CSI/CAD)    │
├──────────────────────────────────────────────────────────────┤
│ L0  Hồ sơ dự án = bộ Excel theo dự án (nguồn duy nhất)       │
└──────────────────────────────────────────────────────────────┘
```

| Lớp | Công nghệ | Ghi chú |
|---|---|---|
| L0 | Thư mục dự án gồm các file `.xlsx` (xem 4.1), đọc ghi bằng Open XML | Không cần mở Excel; mã băm và nhật ký chốt nằm trong file |
| L1 | .NET `netstandard2.0` | Dùng được trong .NET Framework 4.8 (Excel-DNA) và .NET 8 (Revit 2025+) |
| L2 | CSiAPIv1, Excel (Open XML; COM khi cần tính lại), AutoCAD COM, Revit API, Word (content controls) | Mỗi bộ nối độc lập, thay được |
| L3 | CLI: `cc1-sa run --project X --phase B` | Chạy được trên máy không mở Excel |
| L4 | Claude API gọi hàm | Xem mục 10 |
| L5 | Excel-DNA, trang HTML/PDF cho cổng duyệt | |

**Ngôn ngữ:** phần Core VB.NET đã có của KCTool giữ nguyên, không viết lại. Orchestrator và các bộ nối mới viết bằng C# (hệ sinh thái Revit, API Claude và kiểm thử tốt hơn). Hai ngôn ngữ cùng nằm trong một solution .NET, không cản trở nhau.

---

## 4. Hồ sơ dự án = bộ Excel (L0)

### 4.1 Bộ file của một dự án

Mỗi dự án là một thư mục. Mỗi file một việc, mở và kiểm tay được độc lập. Đây vừa là nơi lưu, vừa là **sản phẩm rời giao cho dự án**.

| File | Nội dung |
|---|---|
| `00_HoSoDuAn.xlsx` | Trung tâm: thông tin dự án, **Cơ sở thiết kế** (Load Register, tham số tiêu chuẩn), phương án đã chọn, lưới–tầng–vật liệu–tiết diện, sheet `DeXuat_QuyetDinh` (đề xuất của Claude và quyết định của kỹ sư), `GhiDe_ToHop`, `TrangThaiCong`, `NhatKyChot` |
| `P04_TaiTrong_ToHop.xlsx` | Tải, tổ hợp, kiểm tay tải (tiền thân là bản nháp hiện có) |
| Bảng tính theo danh mục (`<Mã>_<TênNgắn>.xlsx`) | Dầm, cột–vách, sàn, móng, cọc… Mỗi file có sheet `IN_*` (kết quả đọc từ phần mềm), `TT_*` (tính), `KQ_*` (kết quả), `TM_*` (đoạn thuyết minh) |
| `MAP_CauKien` (sheet trong `00_HoSoDuAn.xlsx`) | Ánh xạ ETABS ↔ CAD ↔ Revit |
| `DoiChieu_*.xlsx` | Kết quả của công cụ ngoài (như DCE) và bảng chênh lệch (mục 13) |
| Sản phẩm sinh ra | Thuyết minh `.docx`, bản vẽ `.dwg`, mô hình Revit |

### 4.2 Quy tắc chung cho mọi file

- **Ô nhập:** chữ xanh trên nền vàng nhạt. **Ô công thức hoặc máy ghi:** khóa sheet. **Ô cần đối chiếu:** nền cam.
- **Sheet `00_ThongTin` trong mọi file:** mã dự án, mã bảng, phiên bản, ngày, người, **mã băm đầu vào** và phiên bản của file thượng nguồn.
- **Hệ số lấy từ `00_HoSoDuAn`, không gõ lại.** Công cụ **đẩy giá trị** (kèm mã băm nguồn) vào vùng tên `HS_*`, `VL_*`, `DA_*` của từng file. Không dùng liên kết ngoài giữa các workbook vì dễ gãy.
- **Công thức Excel thuần ở nơi có thể** để kiểm tay. Hàm tự viết (UDF) chỉ cho phép tính phức tạp. File luôn lưu kèm giá trị đã tính nên mở xem được khi máy không cài add-in.
- **Đơn vị:** nhập và hiển thị kN, kN·m, mm, MPa, cm². Core đổi sang N–mm–MPa. Số lưu dạng số, không lưu dạng chuỗi.
- **Khóa cấu kiện:** tầng + tên ETABS (đặt theo quy ước, ví dụ `B1-1` cho nhịp con).

### 4.3 Chủ dữ liệu và chống sửa sau khi chốt

| Loại dữ liệu | Ví dụ | Ai ghi | Trong Excel |
|---|---|---|---|
| **Người quyết định** | Cấu tạo sàn, hoạt tải, γ, ψ, thông số gió và động đất, quy tắc tổ hợp | Người nhập | Ô nhập. Chốt ở Cổng 1 thì công cụ đóng dấu phiên bản và mã băm |
| **Máy sinh ra** | Danh sách load pattern, ma trận tổ hợp, bảng ghi vào ETABS | Công cụ | Sheet khóa. Muốn khác thì sửa nguồn rồi sinh lại |
| **Kết quả phần mềm** | Nội lực, phản lực, drift, chu kỳ | Công cụ đọc vào | Sheet `IN_*`, không nhập tay |
| **Bản ghi kiểm tay** | Cấu kiện, tổ hợp, sai số, người kiểm | Người nhập | Sheet kiểm tay trong từng file, tổng hợp về `00_HoSoDuAn` |

**Chống sửa sau khi chốt:** mỗi cổng, công cụ ghi mã băm của vùng đã chốt vào `NhatKyChot`. Mở lại mà mã băm lệch thì báo "đã bị sửa sau khi chốt" và hiện khác biệt. Muốn sửa phải mở lại cổng và ghi lý do. Khóa sheet chỉ ngăn nhầm tay, **không phải bảo mật**. Việc phát hiện dựa vào mã băm.

**Đồng bộ:** công cụ đọc ghi thẳng file Excel, không có CSDL riêng. Nếu cần tra nhanh thì dựng chỉ mục tạm từ các file, và chỉ mục đó không phải nguồn.

### 4.4 Lan truyền "cũ" (stale)

```
Cơ sở thiết kế → Tải/Tổ hợp → Mô hình → Nội lực → Thép → Thuyết minh
                                                    └──→ Bản vẽ / Revit
```

Mỗi file lưu mã băm của file thượng nguồn trong `00_ThongTin`. Khi mở hoặc chạy, công cụ so mã băm: lệch thì file hạ nguồn hiện nhãn **CŨ** đỏ ở sheet tổng hợp và Cổng không qua được. Đổi một nút thì mọi nút phía sau thành "cũ" cho tới khi sinh lại.

### 4.5 Header chuẩn của mọi file Excel (đã chốt)

Mọi sheet (trừ sheet ẩn và sheet dữ liệu thô) có chung một header ở **dòng 1–3**. Dòng 4 để trống (cao 6pt), nội dung bắt đầu từ dòng 5. Header dựng bằng ô, không dùng header của trang in, nên hiện cả trên màn hình lẫn khi in.

```
┌────────────┬─────────────────────────────┬────────────┬───────┬──────────────┐
│            │ DỰ ÁN                       │ NGÀY LẬP   │ REV   │ NGƯỜI LẬP    │
│ [logo CC1] │ <Tên dự án>                 │ dd/mm/yyyy │ 00    │ <Họ và tên>  │
│            ├─────────────────────────────┴────────────┴───────┴──────────────┤
│            │ BẢNG TÍNH   <Mã> — <Tên bảng tính>                               │
└────────────┴──────────────────────────────────────────────────────────────────┘
```

**Sáu mục và nguồn của chúng:**

| Mục | Vùng tên | Nguồn | Ai ghi |
|---|---|---|---|
| Logo CC1 | — | `logo.png` trong `CC1BIMTools\BimTools.UI\Resources\Images\` (cùng file Topbar của Window dùng). Bản đã cắt viền sẵn cho header: `assets/cc1_logo_header.png` | Cố định trong mẫu |
| Tên dự án | `DA_Ten` | `00_HoSoDuAn`, công cụ đẩy xuống từng file | Người nhập ở `00_HoSoDuAn` |
| Bảng tính | `BT_Ma`, `BT_Ten` | Mẫu theo danh mục mã, ví dụ `P04 — Tải trọng và tổ hợp` | Cố định theo mẫu |
| Ngày lập | `BT_Ngay` | `00_ThongTin` của chính file | Công cụ ghi ngày hệ thống khi tạo Rev mới; người lập sửa được trước khi chốt cổng |
| Rev | `BT_Rev` | `00_ThongTin` của chính file | Công cụ: bắt đầu `00`, tăng 1 mỗi lần mở lại cổng sau khi chốt, ghi lý do vào `NhatKyChot` |
| Người lập | `BT_NguoiLap` | `00_ThongTin` của chính file | Người nhập, mặc định là tên người dùng đang đăng nhập |

Các ô header chỉ là công thức trỏ tới vùng tên, **khóa, không gõ tay**. Nơi nhập thật là `00_ThongTin` (mỗi file) và `00_HoSoDuAn`. Rev, ngày lập và người lập tính **theo từng file**, không dùng chung toàn dự án. Khi Rev của một file đổi thì mã băm đổi theo, các file hạ nguồn thấy lệch và hiện nhãn CŨ (mục 4.4).

**Định dạng (theo quy chuẩn giao diện CC1BIMTools, mục 18):**

| Thành phần | Quy định |
|---|---|
| Phông | Segoe UI |
| Nhãn nhỏ (DỰ ÁN, NGÀY LẬP, REV, NGƯỜI LẬP) | 8pt SemiBold, VIẾT HOA, màu `MU` `#888884` |
| Giá trị | 10pt Normal, màu `BK` `#3B3838` |
| Thanh tên bảng tính (dòng 3) | Nền `G` `#106B3C`, chữ trắng 11pt SemiBold |
| Viền ô | 1px `BD` `#E0E0DC` |
| Nền ô còn lại | Trắng |
| Cao dòng | Dòng 1: 14pt · dòng 2: 22pt · dòng 3: 24pt |
| Logo | Ô `A1:A3` gộp, nền trắng, canh giữa, cách mép 4px, **giữ tỉ lệ, không méo**. Cắt bỏ viền trắng thừa của ảnh trước khi chèn |
| Chia chiều rộng theo vùng in | Logo 14% · Dự án 46% · Ngày lập 12% · Rev 8% · Người lập 20% |

**Khi in và khi xem:** đóng băng dòng 1–4. Lặp dòng 1–4 ở mọi trang in. Chân trang trái ghi `<Mã bảng tính> · Rev <n>`, chân trang phải ghi `Trang &P/&N`, Segoe UI 8pt màu `MU`.

**Mở rộng tùy chọn (ngoài bản chốt, chưa bắt buộc làm):** một ô trạng thái ở cuối thanh dòng 3, hiện `NHÁP`, `ĐÃ CHỐT` hoặc `CŨ` theo kiểu nhãn ở mục 18.2. Nhờ vậy kỹ sư biết ngay file còn hiệu lực hay không mà không phải mở sheet tổng hợp.

**Không đưa vào header:** người kiểm, người duyệt, chủ đầu tư, hạng mục. Người duyệt cổng nằm trong `NhatKyChot`. Thông tin dự án khác nằm ở `00_HoSoDuAn`.

---

## 5. Quy trình và cổng duyệt

| Bước | Ai đề xuất / làm | Lưu lại | Cổng |
|---|---|---|---|
| **0. Đề bài** | Claude đọc kiến trúc, công năng, yêu cầu tải; lập danh sách thiếu và giả định | Đề bài, giả định | Kỹ sư xác nhận giả định |
| **1. Phương án** | Claude đề xuất 2–3 hệ kết cấu (sàn, lưới cột, lõi, móng) kèm lý do, khối lượng sơ bộ, rủi ro | Các phương án, lý do loại | **Cổng 1:** chọn phương án, chốt *Cơ sở thiết kế* |
| **2. Dựng mô hình** | Công cụ sinh mô hình từ phương án; tự kiểm kết nối, tổng tải, khối lượng | Mô hình, nhật ký dựng, mã băm | Tự dừng nếu lỗi |
| **3. Chạy sơ bộ và tối ưu tiết diện** | Công cụ chạy, đọc, kiểm tổng thể; Claude đề xuất đổi tiết diện; công cụ áp dụng, lặp tối đa N vòng | Mỗi vòng: tiết diện, kết quả, lý do | **Cổng 2:** duyệt bộ tiết diện và ứng xử tổng thể |
| **4. Tính chi tiết** | Công cụ xuất nội lực, tính thép, kiểm cục bộ, kiểm lại tổng thể | Bảng kết quả truy được về tổ hợp | **Cổng 3:** duyệt theo ngoại lệ + bản ghi kiểm tay |
| **5. Thuyết minh** | Công cụ điền mẫu; Claude soạn phần văn xuôi từ dữ liệu đã lưu | Bản thuyết minh, mỗi số có nguồn | Kỹ sư rà |
| **6. Bản vẽ và Revit** | Công cụ sinh bản vẽ từ dữ liệu thép đã duyệt | Bản vẽ, ánh xạ cấu kiện | **Cổng 4:** duyệt xuất hồ sơ |

**Gói duyệt cổng (một trang):** cấu kiện không đạt, cấu kiện sát giới hạn, cấu kiện lệch so với cấu kiện tương tự, kết quả kiểm tay, các mục "cũ" còn lại, các lần ghi đè hệ số.

**Tự dừng (không cần người):** mô hình lỗi kết nối, tổng tải lệch quá ngưỡng so với ước tính, phân tích không hội tụ, tổ hợp thiếu pattern.

---

## 6. Tải và tổ hợp

Tham khảo cách làm của DCE Pro, cải tiến ở chỗ sinh từ quy tắc và có lịch sử.

### 6.1 Bảng nhập tải (*Load Register*), thuộc Cơ sở thiết kế

Mỗi dòng một nhóm tải: nhóm, loại theo ETABS (Dead, Super Dead, Live, Roof Live, Wind, Quake…), ký hiệu, γf, ψ0/ψ1/ψ2, tỷ lệ dài hạn, hệ số khối lượng tham gia (mass source), cờ *khai báo vào phần mềm Y/N*.

Cấp hậu quả công trình và bộ tiêu chuẩn là tham số cấp dự án. Mọi hệ số tra từ đây, **không nhập lại ở nơi khác**.

### 6.2 Tổ hợp

- Lưu **quy tắc** (loại tổ hợp, nhóm tải, công thức hệ số). Ma trận tổ hợp được **sinh** từ quy tắc.
- Tên tổ hợp tự mô tả, ví dụ `1_ULS31 (1.1SW+1.2SDL+2.1Wx+1)`, tiền tố `1_ULS…`, `2_SLS…`.
- Ghi đè một hệ số bắt buộc kèm lý do, lưu trong sheet `GhiDe_ToHop`, hiện trong gói duyệt cổng.
- Mỗi tổ hợp có mã băm. Xuất sang ETABS và đổ vào bảng kiểm tay dùng cùng một bản.

### 6.3 Tải phụ thuộc mô hình (vòng hai lượt)

Gió động, trọng lượng động đất, phân loại hệ kết cấu (từ tỷ lệ lực cắt cột/vách) và hệ số ứng xử đều cần kết quả từ mô hình. Quy trình:

1. Lượt 1: chạy với giả định ban đầu.
2. Kéo bảng từ ETABS → tính tải → đẩy lại → chạy lượt 2.
3. Lưu cả hai lượt. Lượt cuối là bản dùng cho thép.

---

## 7. Vòng tối ưu tiết diện (bước 3)

| Hạng mục | Nội dung |
|---|---|
| Mục tiêu | Tối thiểu khối lượng bê tông và thép sơ bộ |
| Ràng buộc | Chu kỳ và khối lượng tham gia, drift, xoắn, ổn định, hệ số sử dụng cấu kiện, tỷ lệ bê tông, điều kiện thi công (kích thước tối thiểu, đồng bộ tiết diện giữa các tầng) |
| Chỉ số nhanh | Dùng tính thép nội bộ làm tham chiếu (có thể so với thiết kế bê tông của ETABS) |
| Dừng | Mọi ràng buộc thỏa, hoặc tối đa N vòng, hoặc vòng sau không cải thiện |
| Vai trò Claude | Gợi ý thay đổi kèm lý do bằng ngôn ngữ kỹ sư |
| Vai trò công cụ | Áp dụng thay đổi, chạy, đo, ghi kết quả |

Ngưỡng cụ thể (drift, hệ số sử dụng, N vòng) là **tham số dự án**.

---

## 8. Kiểm tra

- **Tổng thể:** chu kỳ, khối lượng tham gia, drift, xoắn, lật, ổn định. Chạy ở bước 3 và chạy lại với tiết diện cuối ở bước 4.
- **Cục bộ:** theo cấu kiện (dầm, cột, vách, sàn, móng), gồm uốn, cắt, độ võng, nứt, chọc thủng và cấu tạo thép.
- **Kiểm chéo độc lập:** đối chiếu với thiết kế bê tông của ETABS và, khi có, với kết quả công cụ ngoài (như DCE Pro) do kỹ sư nhập vào `DoiChieu_*.xlsx`. Lệch quá ngưỡng thì vào gói duyệt.
- **Kiểm ngược (round-trip):** lấy thép tính được, tính lại khả năng chịu lực, phải ≥ nội lực yêu cầu.

---

## 9. Kiểm tay theo mẫu (đề xuất, chốt sau back-test)

| Nhóm | Tỷ lệ mẫu |
|---|---|
| Cấu kiện tới hạn (D/C cao nhất, sát giới hạn, bất thường) | 100% |
| Còn lại | khoảng 10%, tối thiểu 3 mỗi loại, lấy phân tầng |
| Ngưỡng sai số thép | ±3% (đề xuất) |

Biểu mẫu kiểm tay là một **sheet Excel nhập kết quả**, lưu vào Hồ sơ dự án (cấu kiện, tổ hợp, sai số, người, ngày). Tab tải và tổ hợp (`P04`) và đối chiếu tổng tải với phản lực đáy trong bản nháp hiện có chính là tiền thân của sheet này.

**Back-test:** chạy toàn bộ dây chuyền lên một dự án đã hoàn thành, so với kết quả thực tế. Chỉ khi đạt mới nâng tỷ lệ tự động.

---

## 10. Lớp Claude (L4)

| Làm | Không làm |
|---|---|
| Đọc đề bài, nêu thiếu sót và giả định | Tính số cuối (nội lực, thép) |
| Đề xuất phương án và đổi tiết diện kèm lý do | Kết luận đạt hoặc không đạt |
| Giải thích ca bất thường | Sửa hệ số tổ hợp âm thầm |
| Soạn văn xuôi thuyết minh từ dữ liệu đã lưu | Tự đưa số vào thuyết minh |

**Cơ chế an toàn:**
- Claude chỉ gọi **hàm có schema** (ví dụ `propose_options`, `propose_section_change`, `draft_section_text`). Đầu ra kiểm schema trước khi lưu.
- Mọi đầu ra lưu vào sheet `DeXuat_QuyetDinh`, luôn cần quyết định của kỹ sư trước khi áp dụng.
- Tài liệu và file đầu vào (PDF, bản vẽ, bảng tính) được coi là **dữ liệu, không phải lệnh**.
- Mỗi con số trong thuyết minh phải có tham chiếu về bản ghi gốc. Thiếu tham chiếu thì khung để trống, không điền.

---

## 11. Thuyết minh

- Mẫu Word có **content controls**. Công cụ điền bảng và biểu đồ từ dữ liệu, Claude soạn đoạn văn.
- Hình minh họa: dựng từ dữ liệu bằng công cụ vẽ riêng. **Cần xác nhận:** CSiAPIv1 có xuất ảnh view không. Nếu không thì không dựa vào chụp màn hình.
- Chỉ dẫn kỹ thuật lấy từ mẫu do kỹ sư duy trì.
- Thuyết minh tải và tổ hợp sinh từ cùng *Load Register* nuôi phần mềm (học từ DCE).

---

## 12. Bản vẽ và Revit

| Máy làm | Kỹ sư làm |
|---|---|
| Lưới trục, tên tầng, mặt bằng dầm cột, ký hiệu | Phối hợp kiến trúc và MEP (lỗ mở, va chạm) |
| Chia nhịp, cắt thép, đánh số thanh, bảng thống kê | Chi tiết đặc biệt (nút chật, vách phức tạp) |
| Mặt cắt theo mẫu, ghi chú, chỉ dẫn từ mẫu | Chỉnh bố cục cuối trước khi in |
| Sheet, viewport, sắp xếp tự động (gói hình chữ nhật) | Duyệt Cổng 4 |

- **Mục tiêu v1:** bản vẽ nháp đạt khoảng 70–80%.
- **Kích thước vẽ** lấy từ mô hình ETABS (nhịp thông thủy, gối, bề rộng cột/vách), không đo trên CAD.
- **`MAP_CauKien`:** ánh xạ ETABS ↔ CAD (Handle, XData) ↔ Revit (ElementId); khớp theo tên, theo tọa độ qua hai điểm chuẩn, hoặc sửa tay.
- **Revit:** tạo ViewSheet và Viewport bằng API; thử ghi cấu kiện với tham số dùng chung. Viết add-in riêng hoặc trao đổi qua JSON/Excel; phiên bản .NET theo từng bản Revit.

---

## 13. DCE Pro chỉ để đối chiếu

DCE Pro là sản phẩm của bên thứ ba. Mình dùng nó theo hai cách duy nhất:

1. **Làm bản đặc tả:** đã học bố cục bảng nhập tải, cách đặt tên tổ hợp, cách phân loại hệ kết cấu (mục 6).
2. **Làm bản kiểm chéo độc lập:** kỹ sư tự chạy DCE bằng bản quyền của mình, rồi nhập kết quả vào `DoiChieu_*.xlsx`.

**Không làm:** điều khiển DCE tự động, đưa DCE vào dây chuyền, chép DLL, macro hay template của DCE.

| So sánh ở | Cách so |
|---|---|
| Tổ hợp tải (M1) | Bộ tổ hợp do mình sinh và bộ của DCE, so từng hệ số |
| Kiểm tra tổng thể | Chuyển vị, drift, lật |
| Thép dầm, cột–vách, sàn, móng | Diện tích thép từng cấu kiện |

`DoiChieu_*.xlsx` tính chênh lệch từng dòng, đánh cờ vượt ngưỡng, và kết quả vào gói duyệt cổng. DCE không phải điều kiện để chạy dây chuyền. Không có DCE thì bước này bỏ qua, hệ thống vẫn chạy.

---

## 14. Cấu trúc kho mã

```
cc1-sa/
  docs/                      tài liệu (file này, ADR, mẫu thuyết minh)
  src/
    CC1.Core/                L1 — netstandard2.0 (VB.NET hiện có + module mới)
    CC1.Project/             L0 — đọc ghi bộ Excel dự án (Open XML), mã băm, nhật ký chốt, lan truyền "cũ"
    CC1.Adapters.Csi/        ETABS/SAFE/SAP2000
    CC1.Adapters.Excel/      nhập/xuất, sheet kiểm tay
    CC1.Compare/             nhập kết quả công cụ ngoài, tính chênh lệch (đối chiếu)
    CC1.Adapters.Cad/        AutoCAD COM
    CC1.Adapters.Revit/      Revit add-in
    CC1.Adapters.Word/       thuyết minh
    CC1.Claude/              L4 — hàm, schema, nhật ký
    CC1.Orchestrator/        L3 — giai đoạn, cổng
    CC1.Cli/                 cc1-sa
    CC1.Excel/               ribbon (Excel-DNA)
  templates/                 mẫu Excel dự án (sản phẩm), Word, CAD
  tests/                     kiểm thử, dữ liệu mẫu, back-test
```

---

## 15. Lộ trình

| Mốc | Nội dung | Tiêu chí xong |
|---|---|---|
| **M0** | Khung dự án, bộ mẫu Excel dự án (`00_HoSoDuAn`, `00_ThongTin`), đọc ghi bằng Open XML, mã băm, CLI rỗng | Tạo thư mục dự án từ mẫu, đọc ghi được, phát hiện được sửa sau khi chốt |
| **M1 (mẫu thử)** | **Tải và tổ hợp:** *Load Register* → sinh tổ hợp → ghi vào ETABS; kỹ sư chạy DCE ngoài và nhập bộ tổ hợp vào `DoiChieu_*.xlsx`; so hai bộ | Hai bộ khớp 100% hoặc mọi chênh lệch có giải thích; chạy lại ra cùng mã băm |
| **M2** | Dựng mô hình từ phương án, các kiểm tra tự dừng | Dựng lại mô hình một dự án mẫu, khớp tổng tải |
| **M3** | Vòng chạy sơ bộ, tối ưu tiết diện, Cổng 2 | Hội tụ trên dự án mẫu trong N vòng |
| **M4** | Tính chi tiết, kiểm tra, gói duyệt, kiểm tay (Cổng 3) | Back-test đạt ngưỡng sai số |
| **M5** | Thuyết minh tự động | Sinh được thuyết minh đầy đủ, mỗi số truy được |
| **M6** | Bản vẽ, viewport, sheet, Revit (Cổng 4) | Ra bộ bản vẽ nháp, kỹ sư duyệt được |
| **M-Claude** | Lớp Claude cắm vào từ M1 theo từng khâu (đề xuất phương án ở M2, tiết diện ở M3, thuyết minh ở M5) | Mỗi hàm có kiểm thử schema và có nhật ký |

Thứ tự này theo kiểu **"walking skeleton"**: mốc nào cũng chạy được từ đầu đến cuối ở quy mô nhỏ, rồi mới mở rộng.

---

## 16. Quyết định đã chốt

| # | Quyết định |
|---|---|
| D1 | Hồ sơ dự án là **bộ file Excel của dự án**, vừa là nơi lưu vừa là sản phẩm giao. Không có CSDL riêng |
| D2 | Core giữ `netstandard2.0`; Orchestrator và bộ nối mới viết C#; Core VB.NET giữ nguyên |
| D3 | Có CLI không giao diện cho mọi giai đoạn |
| D4 | Excel là nguồn. Công cụ đọc ghi trực tiếp, phát hiện sửa sau khi chốt bằng mã băm. Hệ số đẩy giá trị xuống các file, không dùng liên kết ngoài |
| D5 | DCE chỉ để đối chiếu (đặc tả và kiểm chéo do kỹ sư tự chạy). Không điều khiển tự động, không chép mã |
| D6 | Claude chỉ gọi hàm có schema, không tính số cuối, không kết luận đạt hay không đạt |
| D7 | Bốn cổng duyệt, tự dừng khi lỗi cứng |
| D8 | Tổ hợp = quy tắc + ma trận sinh + ghi đè có lý do |
| D9 | Nhập và hiển thị kN, kN·m, mm, MPa, cm²; Core đổi sang N–mm–MPa; số lưu dạng số |
| D10 | Tiêu chuẩn là bộ tham số chọn một lần cho mỗi dự án |
| D11 | Header Excel gồm sáu mục (logo CC1, tên dự án, bảng tính, ngày lập, Rev, người lập) ở dòng 1–3. Ô khóa, trỏ vùng tên. Rev, ngày lập, người lập tính theo từng file (mục 4.5) |
| D12 | Giao diện theo quy chuẩn CC1BIMTools v4. Excel, gói duyệt, Word dùng chung bảng màu và nghĩa màu (mục 18) |

## 17. Cần xác nhận (trước hoặc trong khi làm)

- [ ] **CSiAPIv1:** có xuất ảnh view không; khác biệt giữa các phiên bản (ETABS 23, ETABS 18, SAFE, SAP2000); SAFE chưa từng thử.
- [ ] **Revit:** dùng add-in DBIM sẵn có hay viết add-in riêng; phiên bản .NET theo từng bản Revit.
- [ ] **Ngưỡng:** tỷ lệ mẫu kiểm tay, ±3% thép, drift, N vòng — chốt sau back-test.
- [ ] **Dự án mẫu** dùng cho back-test (đã hoàn thành, có đủ mô hình, thép và bản vẽ).
- [ ] **Bàn giao file có UDF:** kèm file add-in (`.xll`) hay chỉ giao giá trị đã tính; quy ước cho người không cài add-in.
- [ ] **Hiệu năng file Excel lớn:** số dòng, số công thức, thời gian mở; quy ước tách file khi vượt ngưỡng.
- [ ] **Khối lượng và hiệu năng:** số tổ hợp lớn dễ vượt giới hạn dòng Excel; dùng tổ hợp bao (Envelope) và hai lượt khi cần.

---

## 18. Giao diện: theo quy chuẩn CC1BIMTools

**Tài liệu gốc (bản sao nguyên văn, không sửa):**
- [`ui-standard/CC1_WindowStandard_Unified_v4.md`](ui-standard/CC1_WindowStandard_Unified_v4.md): khung Window, phông chữ, DataGrid, nút, ô chọn, thẻ, tab, xem trước 2D, token màu, quy chuẩn XAML/WPF.
- [`ui-standard/AGENTS_UPDATE_WindowLayoutSafety.md`](ui-standard/AGENTS_UPDATE_WindowLayoutSafety.md): chống che chữ và mất nút, kèm danh sách tự kiểm tra trước khi báo xong giao diện.

Bản gốc nằm ở `CC1BIMTools\` và là bản có hiệu lực. Nếu hai bản khác nhau thì theo bản gốc. `CC1BIM\docs\ui-standard\CC1BIMApps_WindowStandard.md` là quy chuẩn của CC1BIMApps (sản phẩm khác), không dùng ở đây.

### 18.1 Cửa sổ WPF (nếu có): áp dụng đầy đủ

Áp dụng cho mọi cửa sổ của CC1 Structural Automation viết bằng WPF, ví dụ hộp thoại chạy giai đoạn từ ribbon Excel hoặc cửa sổ duyệt cổng. Điểm chính của bản v4 mà Huy cần nhớ:

- Root Grid ba hàng `Auto / * / Auto` (Topbar 48px, nội dung, Footer 48px). Bọc toàn bộ trong một viền ngoài 1px.
- Topbar dùng `TopbarControl`, nền `#106B3C`. Footer không có nút Đóng, nút hành động chính nằm ngoài cùng bên phải.
- Phông Segoe UI, chỉ Normal và SemiBold. Cỡ chữ sàn 12px.
- Mọi `Style` của Button, CheckBox, RadioButton phải có `ControlTemplate` tường minh, nếu không WPF tự vẽ theo giao diện hệ điều hành.
- Token màu khai báo một chỗ duy nhất trong `BimTools.UI/Resources/Styles/CC1BimToolsTheme.xaml`. Không tạo bí danh màu mới.
- Thẻ (Card), tiêu đề bảng (GridHeader) khai báo qua đúng một `Style x:Key`, không chép tay nhiều lần.
- MVVM, thao tác qua `ICommand`. Mọi ghi vào Revit đi qua `ExternalEvent`.

### 18.2 Thành phần không phải WPF: dùng chung bảng màu và ý nghĩa màu

Sheet Excel, gói duyệt cổng (HTML hoặc PDF) và thuyết minh Word không chạy theo XAML, nhưng nên **dùng cùng màu và cùng nghĩa màu** để kỹ sư thấy một ngôn ngữ thị giác. Giá trị lấy từ `CC1BimToolsTheme.xaml`:

| Token | Màu | Dùng cho |
|---|---|---|
| `G` | `#106B3C` | Tiêu đề, nút chính, nhấn |
| `GD` | `#0A4F2C` | Hover của `G` |
| `GLT` | `#E8F5EE` | Nền "đạt", dòng đang chọn |
| `AMB` / `AMBLT` | `#B8860B` / `#FFF6E5` | Cần xem lại |
| `R` / `ERRLT` | `#FF3100` / `#FDEAE6` | Lỗi, không đạt |
| `BL` / `BLLT` | `#1A5F9E` / `#EAF1F8` | Mới, dự kiến |
| `NEUTLT` | `#F0F0EE` | Tiêu đề bảng, trạng thái trung tính |
| `BK` | `#3B3838` | Chữ chính |
| `MU` | `#888884` | Chữ phụ, nhãn |
| `BD` | `#E0E0DC` | Viền |
| `BG` | `#F8F8F6` | Nền ô nhập, thanh tab |

**Trạng thái dùng trong dây chuyền, ghép với nhãn trạng thái của chuẩn v4:**

| Trạng thái của hệ thống | Kiểu nhãn theo chuẩn |
|---|---|
| ĐẠT, SẴN SÀNG | SAFE / OK |
| CẦN XEM, SÁT GIỚI HẠN, CÓ GHI ĐÈ | REVIEW / WARNING |
| KHÔNG ĐẠT, LỖI, **CŨ** (file thượng nguồn đổi) | FAILED / ERROR |
| CHƯA NHẬP, KHÓA, ĐÃ CHỐT | NEUTRAL |
| DỰ KIẾN TẠO, MỚI | WILL_CREATE / NEW |

Hai quy tắc đi kèm: nhãn luôn có chữ, không dùng màu một mình để phân biệt trạng thái. Chuẩn v4 quy định chữ nhãn cỡ 10,5px SemiBold, chữ thường cỡ 12px.

### 18.3 Điểm cần Huy và anh thống nhất

- [ ] **Ô nhập trong Excel:** bản nháp P04 đang dùng chữ xanh trên nền vàng nhạt (quy ước bảng tính). Chuẩn CC1BIMTools cho ô nhập là nền `#F8F8F6`, viền `BD`. Chọn một kiểu cho toàn bộ file Excel của dự án.
- [ ] **Phông chữ sheet Excel:** P04 nháp dùng Arial. Chuẩn giao diện là Segoe UI. Quyết định áp dụng cho sheet nào (tổng hợp và cổng, hay cả sheet tính).
- [ ] **Biểu tượng ribbon Excel:** chưa đọc quy định biểu tượng ở `CC1BIM\docs\ui-standard\` (Ribbon_Icon_Checklist, IconList). Huy kiểm tra trước khi làm ribbon.
- [ ] **P04 nháp chưa áp dụng bảng màu này.** Khi làm bản chính thức thì đổi màu trạng thái theo mục 18.2.
