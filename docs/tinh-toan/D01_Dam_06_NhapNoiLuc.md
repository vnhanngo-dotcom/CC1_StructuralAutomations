# D01 Dầm — Phần 6: nhập nội lực từ ETABS, SAP2000, SAFE

> Trạng thái: **đã chốt** (bản 3, ngày 27/11/2026). Tóm tắt: ba sheet `BEAM FORCES` / `BEAM FORCES TT` / `BEAM FORCES DH` cột giống DCE (không StepType) → công cụ lọc y chang DCE vào `LocNoiLuc` (giữ ±1, mép gối là station đầu/cuối, vùng 0,25L / 0,125L) → sheet tính đọc `LocNoiLuc`. Chỉ ETABS ở giai đoạn này.
> Nguyên tắc anh Huy chốt: giữ luồng hai bước của DCE. Sheet `BEAM FORCES` giữ nguyên tên, khớp ETABS. Sheet đã lọc đổi tên `LocNoiLuc`, **lọc y chang DCE**. Sheet tính đọc `LocNoiLuc`.

## 1. Luồng dữ liệu

| Bước | Sheet | Nội dung | Ai ghi |
|---|---|---|---|
| 1 | `BEAM FORCES` | Nội lực thô của **tổ hợp bao tính bền (ULS)** | Công cụ đọc từ ETABS (hoặc kỹ sư dán bảng xuất từ ETABS để thử) |
| 1 | `BEAM FORCES TT` | Nội lực thô của **tổ hợp bao TTGH toàn phần (ngắn hạn)** | Như trên |
| 1 | `BEAM FORCES DH` | Nội lực thô của **tổ hợp bao TTGH dài hạn** | Như trên |

Ba sheet cùng cột (anh Huy chốt 27/11/2026). Tên ba tổ hợp khai ở sheet tham số.
| 2 | `LocNoiLuc` | Đã lọc theo dầm, vùng Start/Mid/End, y chang sheet `NoiLuc` của DCE | Công cụ |
| 3 | Sheet tính | Đọc `LocNoiLuc` | Công thức |

## 2. Sheet `BEAM FORCES`

Cột **giống DCE** (K1): Story, Beam, CaseCombo, Station, P, V2, V3, T, M2, M3 (kN, kN·m, m). Khóa cấu kiện: Story + Beam.

**Dòng Max và Min của tổ hợp bao.** Với tổ hợp bao, ETABS xuất mỗi station hai dòng: Step Type = **Max** và **Min**. DCE giữ cả hai nhưng **bỏ cột Step Type**: kiểm trên file KSDA, dầm B1 có 18 dòng gồm 9 station Max (dòng 1–9, M3 từ 4,95 đến 7,39) rồi lặp lại 9 station Min (dòng 10–18, M3 từ −7,50 đến −62,67). Muốn biết dòng nào Max, dòng nào Min phải dựa vào thứ tự dòng. CC1 **giữ như DCE** (L7): không thêm cột StepType. Bước lọc lấy giá trị nhỏ nhất và lớn nhất trên mọi dòng của vùng nên không cần biết dòng nào là Max hay Min.

Lưu ý: ở dòng Max (hoặc Min) của tổ hợp bao, mỗi thành phần nội lực là giá trị lớn nhất (nhỏ nhất) **riêng của nó**, có thể từ các tổ hợp con khác nhau. Vì vậy khi phần xoắn lấy "M và Q cùng dòng với T", hai giá trị đó không thật sự đồng thời với T mà thường lớn hơn, nên kết quả thiên an toàn. DCE cũng làm như vậy.

Chỉ nhận **ETABS** ở giai đoạn này (K2).

Kèm theo (như DCE): `FRAME SECTION PROPERTIES` (b = t2, h = t3) và `FRAME ASSIGNMENTS SUMMARY` (Story, Label, Length, Section), cũng giữ tên và cột theo ETABS.

## 3. Sheet `LocNoiLuc` — lọc y chang DCE

Bố cục giống sheet `NoiLuc` của DCE: mỗi dầm một dòng, ba bảng.

| Bảng | Tổ hợp | Giá trị mỗi vùng (Start, Mid, End) |
|---|---|---|
| 1. Tính uốn, cắt, xoắn | Tổ hợp bao tính bền (ví dụ `EULS`) | M âm nhỏ nhất (kèm Story, Loc); M dương lớn nhất (kèm Story, Loc); \|Q\| lớn nhất (kèm Story, Loc, a); T lớn nhất kèm M và Q **cùng dòng** (Story, Loc, a) |
| 2. Nứt, võng ngắn hạn (TT) | Tổ hợp TTGH toàn phần | M âm nhỏ nhất, M dương lớn nhất (kèm Story, Loc) |
| 3. Nứt, võng dài hạn (DH) | Tổ hợp TTGH dài hạn | Như bảng 2 |

Cách lọc, y chang DCE:

- Chỉ xét các station từ **station đầu đến station cuối** của dầm trong `BEAM FORCES` (DCE coi đó là mép gối; ở file mẫu là 0,2 và 4,1 với dầm dài 4,3 m).
- Chia vùng theo tỷ lệ chiều dài: M âm, Q, T: Start ≤ 0,25L, Mid, End ≥ 0,75L. M dương: Start ≤ 0,125L, Mid, End ≥ 0,875L. Hai tỷ lệ 0,25 và 0,125 là tham số.
- `a` = khoảng cách từ station có giá trị đến station đầu (vùng Start), đến station cuối (vùng End), đến station gần hơn (vùng Mid).
- Đầu Start là đầu I của dầm ETABS.

## 4. Khác DCE chỗ nào

| # | Chỗ khác | Lý do |
|---|---|---|
| K1 | ~~Cột theo ETABS 23~~ **Đã chốt: cột `BEAM FORCES` giống DCE** (Story, Beam, CaseCombo, Station, P, V2, V3, T, M2, M3). Mở rộng cột tính sau | Anh Huy, 27/11/2026 |
| K2 | ~~Nhận cả SAP2000, SAFE~~ **Đã chốt: làm ETABS trước.** SAP2000 và SAFE phát triển sau, khi phần ETABS chạy ổn | Anh Huy, 27/11/2026: tránh lỗi, làm từ từ |
| K3 | ~~Để trống~~ **Đã chốt: giữ như DCE**, vùng không có mô men âm ghi −1, không có mô men dương ghi 1 | Anh Huy, 27/11/2026 |
| K4 | **Đã chốt:** nội lực thô TT và DH nằm trong hai sheet riêng `BEAM FORCES TT`, `BEAM FORCES DH` (cùng cột với `BEAM FORCES`); tên ba tổ hợp khai ở sheet tham số | Cả file mẫu lẫn file dự án thật của DCE đều không chứa nội lực TT, DH thô (xem mục 4a) |

### 4a. Nguồn nội lực TT và DH của DCE (kiểm trên file dự án KSDA, 27/11/2026)

- `BEAM FORCES` có 1 104 dòng, **tất cả là tổ hợp `ENVEULS-DAM`** (tính bền). Không có dòng nào của tổ hợp TTGH.
- Bảng 2 (TT) và bảng 3 (DH) của `NoiLuc` vẫn có số. Tỷ số giữa chúng thay đổi theo từng dầm (DH/TT từ 0,70 đến 1,24; ULS/TT từ 1,2 đến hơn 10), vị trí station của giá trị đôi khi khác nhau. Vậy đây là nội lực thật của các tổ hợp TTGH riêng trong ETABS, **không suy ra từ tổ hợp tính bền**.
- Không có sheet hay ô nào trong file ghi tên hai tổ hợp này. Ô duy nhất có vẻ liên quan là "Tên file access combie" = "50%." ở THDL.
- Giả thiết "lấy vị trí có nội lực tính bền lớn nhất rồi đọc TT, DH tại đúng vị trí đó" **không đúng**: trong 85 giá trị có đủ ba vị trí, 70 trùng vị trí nhưng 15 khác (ví dụ B35 M dương Mid: ULS ở 1,125 m, TT và DH ở 1,875 m; B61: ULS 3,033 m, TT 3,467 m, DH 3,033 m). Vậy mỗi tổ hợp được lọc riêng theo vùng, lấy giá trị lớn nhất của chính nó. Phần lớn trùng vị trí chỉ vì mô men lớn nhất thường nằm ở mép gối hoặc giữa nhịp.
- Kết luận: add-in DCE đọc thẳng nội lực TT, DH từ ETABS khi lọc, không lưu dữ liệu thô vào file. Tên tổ hợp có lẽ được chọn trong hộp thoại của add-in.

Ngoài bốn điểm trên, cách lọc giống DCE.

## 5. Sáu đề xuất, xét lại theo cách anh nói

| # | Đề xuất cũ | Còn phù hợp? | Đề xuất lại |
|---|---|---|---|
| L1 | Công cụ C# làm bước lọc, Excel chỉ đọc kết quả | **Giữ.** Giống DCE: add-in lọc rồi ghi giá trị tĩnh vào `NoiLuc` | Công cụ C# lọc `BEAM FORCES` → ghi `LocNoiLuc` |
| L2 | Chia vùng 0,25L / 0,125L | **Giữ**, đúng DCE | |
| L3 | Vùng trống để trống, không ±1 | **Không dùng** | Giữ ±1 như DCE (K3, đã chốt) |
| L4 | Mép gối lấy từ đoạn cứng ETABS, không có thì nhập nửa bề rộng gối | **Không phù hợp**, DCE không làm vậy | **Lấy station đầu và station cuối** trong `BEAM FORCES` làm mép gối, y chang DCE |
| L5 | Ba tham số là **danh sách** tổ hợp, máy tự bao | **Sửa cho đơn giản** | Ba tham số, mỗi tham số **một tên tổ hợp bao** (ví dụ `EULS`, `ESLS_TP`, `ESLS_DH`), mỗi tổ hợp vào một sheet BEAM FORCES riêng |
| L6 | Khuyên ≥ 9 điểm xuất nội lực mỗi dầm, cảnh báo khi vùng chỉ có 1 điểm | **Giữ**, chỉ là khuyến nghị và cảnh báo, không đổi cách lọc | |
| L7 | (mới) Cột StepType | **Không thêm** (anh Huy chốt 27/11/2026) | Giữ như DCE: dòng Max và Min nằm chung, không có cột StepType. Bước lọc không cần cột này vì chỉ lấy giá trị nhỏ nhất / lớn nhất trên mọi dòng trong vùng |

## 6. Việc thuộc giai đoạn sau

- Bộ nối CSI đọc ETABS/SAP2000/SAFE qua API rồi ghi `BEAM FORCES`: mốc M2–M4 theo lộ trình kiến trúc.
- Trong lúc chưa có bộ nối: dùng dữ liệu `BEAM FORCES` của file DCE mẫu (dầm B1) để thử bảng tính.
