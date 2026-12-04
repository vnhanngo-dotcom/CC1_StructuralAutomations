# C01 Cột, vách — bản 2, 3, 4: nhiều tổ hợp nội lực

> Trạng thái: **chờ kỹ sư kiểm**. File:
> - `templates/C01_CotVach_ban2.xlsm`: bản 2 (03/12/2026), chạy một Excel;
> - `templates/C01_CotVach_ban3.xlsm`: bản 2 thêm chạy song song (04/12/2026). Cách tính, sheet, kết quả như bản 2;
> - `templates/C01_CotVach_ban4.xlsm`: bản 3, mỗi tổ hợp tính bằng VBA chép đúng từng công thức (04/12/2026, mục 4b). Sheet, kết quả như bản 3, nhanh hơn khoảng 14 lần.
> Anh Huy yêu cầu và chốt (03/12/2026):
> - report nhiều tổ hợp;
> - 7 biểu đồ 0°–90° có chấm tổ hợp theo góc gần nhất, thêm biểu đồ góc nguy hiểm nhất;
> - nhập P, M2, M3 theo ETABS, Excel tự đổi dấu;
> - VBA có % tiến độ, cảnh báo trên 1 000 tổ hợp;
> - φL = 2;
> - chạy song song nhiều Excel cho nhanh, cách tính không đổi (04/12/2026);
> - bản 4: VBA tính chính xác từng tổ hợp, không nội suy (04/12/2026);
> - `TinhCot`, `TT` bất di bất dịch (chỉ thêm tên ETABS vào nhãn);
> - cách tính giữ nguyên như bản 1.
>
> "OK/Not OK" là so sánh tự động FS với [FS]; kỹ sư kiểm và quyết định.

## 1. Cách dùng

1. Sao chép file sang thư mục dự án. Mở file, bấm *Enable Content* để cho chạy macro.
2. Sheet `Report`, mục I: nhập thông số cột, vách. Bố cục giống mục I của `TinhCot`, nhưng hai nơi nhập độc lập.
3. Sheet `NoiLuc`: dán từ hàng 9 trở xuống các cột: tên cột, vị trí (Station), tổ hợp, P, M2, M3. Đơn vị kN, kN·m, dấu theo ETABS (P nén âm). Không giới hạn số hàng.
4. Bấm nút **Tính** (sheet `NoiLuc`):
   - ô B6 và thanh trạng thái hiện % đã chạy và thời gian còn lại;
   - **Esc** để dừng giữa chừng, các tổ hợp đã tính vẫn được ghi;
   - trên 1 000 tổ hợp thì hỏi Tiếp tục / Hủy, kèm thời gian dự kiến;
   - từ 80 tổ hợp (bản 3) hoặc 300 tổ hợp (bản 4) trở lên, Excel tự mở thêm vài Excel ngầm để tính song song (mục 4a). Ô **I8** của `NoiLuc`: số Excel cùng tính, kể cả Excel đang mở; 0 = tự chọn theo CPU, 1 = chỉ Excel này;
   - bản 4: hỏi Tiếp tục / Hủy khi trên 5 000 tổ hợp (thay cho 1 000).
5. Xem kết quả:
   - `KetQua`: góc và FS từng tổ hợp. Hàng có FS nhỏ nhất tô đỏ nhạt.
   - `Report`: tổng hợp, 7 biểu đồ theo góc, biểu đồ góc nguy hiểm nhất. In A4 đứng, 3 trang.
6. Đổi thông số cột hoặc nội lực sau khi tính: dòng trạng thái ở `Report` (ô B6) báo "bấm Tính lại". Kết quả ở `KetQua` là giá trị tĩnh, chỉ cập nhật khi bấm Tính.

Thời gian (máy i5-14600KF, 20 luồng):
- dưới 80 tổ hợp, chạy một Excel: khoảng **0,6 giây mỗi tổ hợp**, thêm khoảng 5 giây dựng 7 đường cong;
- từ 80 tổ hợp, chạy song song 5 Excel: khoảng **0,38 giây mỗi tổ hợp**, thêm 15–20 giây mở Excel ngầm. 1 201 tổ hợp: 7,5 phút (một Excel: 11,2 phút).

Bản 4 (cùng máy):
- một Excel: khoảng **0,065 giây mỗi tổ hợp**, thêm khoảng 5 giây dựng 7 đường cong. 108 tổ hợp: 11 giây (bản 3: 53 giây);
- từ 300 tổ hợp, chạy song song 5 Excel: 1 201 tổ hợp **32 giây** (một Excel: 82 giây; bản 3: 7,5 phút).

Máy khác có thể nhanh hoặc chậm hơn. Trong lúc tính song song, máy gần như dùng hết CPU.

## 2. Quy ước trục, dấu (như ETABS)

| ETABS | Bảng tính | Ghi chú |
|---|---|---|
| t2 (Width) | Cx, phương X | Đi với M2. Vách: bề dày |
| t3 (Depth) | Cy, phương Y | Đi với M3. Vách: chiều dài (M3 là mô men trong mặt phẳng vách) |
| P (nén âm) | N = −P (nén dương) | Đổi dấu tự động |
| M2 | M22 | Dùng \|M2\| (tiết diện đối xứng) |
| M3 | M33 | Dùng \|M3\| |

Góc mô men β đo từ trục M33 (M3) về M22 (M2): 0° chỉ có M3, 90° chỉ có M2. Tổ hợp (M2; M3) và (−M2; −M3) cùng góc.

## 3. Các sheet

| Sheet | Hiện / ẩn | Nội dung |
|---|---|---|
| `TinhCot`, `TT`, `THDL`, `00_ThongTin` | hiện | Như bản 1, **không đổi**. Riêng `TinhCot` thêm tên ETABS vào 12 ô nhãn (Cx (t2), Cy (t3), M33 (M3), M22 (M2), …). VBA không đọc, không ghi hai sheet này |
| `NoiLuc` | hiện | Nội lực các tổ hợp, nút Tính, dòng tiến độ |
| `KetQua` | hiện | Mỗi tổ hợp một hàng: P, M2, M3, N, η hai phương, M2*, M3*, M*, β, biểu đồ chấm vào, Nu, Mu, FS, kết luận |
| `Report` | hiện | I thông số cột; II kết quả tổng hợp; III 7 biểu đồ 0°, 15°, …, 90° và biểu đồ góc nguy hiểm nhất |
| `TinhCot_NL`, `TT_NL` | ẩn | Bản sao y hệt `TinhCot`, `TT` (cùng công thức, tên vùng thêm đuôi `_Q`). Mục I lấy từ `Report`, mục II do VBA ghi |
| `BD_NL` | ẩn | Số liệu 7 đường cong, các chấm, dấu thông số lần tính |

## 4. Cách tính (không đổi so với bản 1)

Với mỗi tổ hợp, VBA:
1. ghi N = −P, M3, M2 vào `TinhCot_NL`;
2. cho Excel tính lại;
3. đọc η, M*, FS, Nu, Mu.

Toàn bộ phần tính là công thức của bản 1: uốn dọc mục V, thớ 40 × 40, dò góc 18 lần, dò k 12 lần (xem `C01_CotVach_02_BanCoBan.md`).

**7 đường cong:** VBA ghi N = 0, M3 = cos α, M2 = sin α. Với N ≤ 0 bản 1 không kể uốn dọc, nên mô men đúng góc α. Sau đó chép 39 điểm biểu đồ (điểm kéo đúng tâm và 38 điểm k).

**Chấm:**
- mỗi tổ hợp chấm (M*, N) lên biểu đồ có góc gần β nhất, lệch tối đa 7,5°;
- chấm **chỉ để quan sát**, FS kết luận là FS ở `KetQua`, tính đúng tại β của tổ hợp;
- tổ hợp KIỂM LẠI (N ≥ Ncr, thiếu số) không chấm.

**4a. Chạy song song** (từ 80 tổ hợp):
- VBA chép trạng thái hiện tại của file ra một bản tạm trong `%TEMP%\C01_NL\` (không cần Save, file gốc không bị ghi), rồi mở thêm vài Excel ngầm, không hiện cửa sổ; mỗi Excel ngầm mở bản tạm này;
- bảng `NoiLuc` chia thành khối 5 tổ hợp; Excel nào rảnh (kể cả Excel chính) thì nhận khối kế tiếp. Mỗi tổ hợp vẫn tính bằng đúng `TinhDong` và công thức của `TinhCot_NL`, `TT_NL` như khi chạy một Excel;
- kết quả ghi ra tệp nhị phân, giữ nguyên từng bit, Excel chính gộp lại. Dòng nào thiếu (Excel ngầm hỏng, treo quá 3 phút) thì Excel chính tự tính bù;
- mỗi Excel chỉ dùng 2 luồng tính trong lúc chạy, xong thì trả lại chế độ cũ.

Vì sao chỉ nhanh khoảng 1,5 lần: đo trên máy 20 luồng, cả máy tính được tối đa khoảng 4 tổ hợp/giây, đạt được khi chạy 5–7 Excel, mỗi Excel 1–2 luồng. Một Excel thì được 1,8 tổ hợp/giây. Thêm Excel nữa thì chậm lại, có lẽ vì giành bộ nhớ.

**Dọn Excel ngầm:**
- xong (hoặc Esc, hoặc lỗi) thì đóng hết Excel ngầm; cái nào không tắt sau 10 giây thì buộc tắt; xóa thư mục tạm;
- Excel ngầm được ghi vào `%TEMP%\C01_NL\excel_ngam.txt`. Mỗi lần bấm Tính, VBA tắt những Excel ngầm mà Excel chính của nó đã tắt. Chỉ tắt đúng tiến trình đã ghi (khớp số tiến trình và giờ tạo), không đụng Excel khác;
- Excel ngầm tự kiểm Excel chính sau mỗi khối; Excel chính bị tắt ngang thì nó dừng, khoảng 40 giây sau tự kết thúc;
- không mở được Excel ngầm (máy chặn macro, thiếu bộ nhớ) thì tự chạy một Excel như cũ;
- nhật ký lần tính gần nhất: `%TEMP%\C01_NL\nhat_ky.txt`.

**Góc nguy hiểm nhất:** sau vòng lặp, VBA đưa tổ hợp có FS nhỏ nhất vào `TinhCot_NL`. Biểu đồ thứ 8 vẽ trực tiếp từ `TT_NL`, như biểu đồ của `TinhCot`.

**4b. Bản 4: tính từng tổ hợp bằng VBA**

Bước 1–3 ở trên (ghi vào `TinhCot_NL`, cho Excel tính, đọc kết quả) thay bằng hàm VBA `TinhVBA` (cuối module `C01_NhieuToHop`):
- mỗi lần bấm Tính, VBA đọc một lần lưới thớ, thanh thép, vật liệu, thông số cột từ `TinhCot_NL`, `TT_NL` (`NapTietDien`);
- `TinhVBA` chép **đúng từng công thức, đúng thứ tự phép tính** của `TinhCot` mục V (uốn dọc: e0, δe, kb, D, Ncr, η, M*) và của `TT`: dò góc 18 lần, 38 điểm k cố định, chặn k ở điểm đầu tiên có N·Md − M·N ≥ 0, chia đôi k 12 lần (trung bình nhân), FS = Mu/Md. Không nội suy, không dựng sẵn mặt tương tác;
- chỗ duy nhất khác bảng công thức: dò 38 điểm k dừng ngay ở điểm chặn (các điểm sau chỉ để vẽ, không ảnh hưởng FS);
- các trường hợp chữ giữ như công thức: η = "N≥Ncr", M* = "—", không ra FS thì "—" và KIỂM LẠI.

Vì sao vẫn chép đúng công thức mà nhanh hơn: Excel phải tính lại cả 950 hàng × 1 600 thớ của `TT` qua bảng tính; VBA tính cùng các phép đó trong bộ nhớ, và bỏ được các điểm k sau điểm chặn.

**Tự đối chiếu:** tổ hợp nguy hiểm nhất vẫn được ghi vào `TinhCot_NL` và Excel tính bằng công thức (như bản 3). VBA so FS của công thức với FS của VBA. Lệch quá 1e-9 (tương đối) thì ô B6 của `NoiLuc` và hộp thoại báo **CẢNH BÁO**. Khớp thì ghi "Tổ hợp nguy hiểm nhất tính lại bằng công thức Excel: FS khớp."

7 đường cong vẫn dựng bằng công thức như bản 3. Excel ngầm (mục 4a) cũng tính bằng `TinhVBA`. Bản 4 còn sửa một chỗ của Excel ngầm: chỉ hỏi Windows "Excel chính còn chạy không" tối đa 10 giây một lần (bản 3 hỏi ở mọi khối, việc này làm Excel ngầm chậm gấp 3 khi mỗi tổ hợp chỉ còn 0,07 giây).

## 5. Kiểm tra

Chạy lại: `tools/c01/kiem/nl_cases.py` → `tools/c01/kiem/chay_nl.ps1` → `tools/c01/kiem/so_nl.py`.

| Kiểm | Kết quả |
|---|---|
| 40 tổ hợp vách C14 200×800 (nén, kéo, M2 = 0, M3 = 0, đổi dấu), so với Python `ndm_ref.py` (lưới 60 × 60, dò 40 lần) | Lệch FS lớn nhất **0,013 %** |
| Cùng tổ hợp nhập vào `TinhCot` (cùng thông số cột) | FS **trùng đến 15 chữ số** (3 tổ hợp) |
| `TinhCot`, `TT`, `THDL`, `00_ThongTin` so với bản 1 | `TT`, `THDL`, `00_ThongTin`: 0 ô khác. `TinhCot`: chỉ 12 ô nhãn, không ô giá trị nào khác |
| 1 201 tổ hợp (40 tổ hợp trên lặp 30 lần, thêm 1), trên file chính thức | Chạy hết, không lỗi, 671 giây (0,56 giây mỗi tổ hợp). Lệch FS lớn nhất so với Python **0,013 %**. Tiêu đề 7 biểu đồ đếm đủ 1 201 chấm; chấm đỏ đúng tổ hợp FS nhỏ nhất |
| Ca đặc biệt | Vượt Ncr (P = −16 000): FS "—", KIỂM LẠI. P là chữ: KIỂM LẠI, ghi "Thiếu số". Hàng trống giữa bảng: bỏ qua. Nén, M = 0: lấy lệch tâm ngẫu nhiên, ra FS. Report báo kết luận chung KIỂM LẠI khi có tổ hợp KIỂM LẠI |
| Thời gian (một Excel) | 0,56–0,65 giây mỗi tổ hợp |
| Chạy song song, 04/12/2026: 40 tổ hợp, so với chạy một Excel | FS, M*, kết luận **trùng từng bit** |
| Song song: 108 tổ hợp có ca đặc biệt (vượt Ncr, thiếu số, hàng trống, kéo/nén M = 0) | Trùng từng bit với chạy một Excel |
| Song song: 1 201 tổ hợp, trên file chính thức | 7,5 phút (một Excel 11,2 phút). Lệch FS so với Python **0,013 %**; 3 tổ hợp đưa vào `TinhCot` trùng tuyệt đối; tiêu đề biểu đồ, FS nhỏ nhất như lần chạy một Excel |
| Song song: giả lập Esc sau 60 tổ hợp (300 tổ hợp) | Dừng, ghi 77 tổ hợp đã tính, trùng bản chạy đủ; Report nhắc tính lại; không còn Excel ngầm |
| Bản 4, `TinhVBA` so với công thức `TinhCot_NL`/`TT_NL` từng tổ hợp: 5 tiết diện (vách 200×800 μ 8 %, cột 600×600, vách 200×3000, cột 300×700 mảnh, cột 400×400), 267 tổ hợp, có ca N ≥ Ncr, M = 0, N vượt khả năng nén | FS lệch lớn nhất **1,3e-15** (sai số làm tròn của máy); η, M*, Md lệch dưới 1,2e-15; ca chữ cho cùng kết quả |
| Bản 4, file chính thức, 1 201 tổ hợp, so với bản 3 | Không tổ hợp nào đổi kết luận; FS lệch lớn nhất **1,9e-15** (540 tổ hợp trùng từng bit); tiêu đề 7 biểu đồ, FS nhỏ nhất, tổ hợp nguy hiểm như bản 3; 3 tổ hợp đưa vào `TinhCot` trùng đến 15 chữ số. Song song 32 giây, một Excel 82 giây, hai cách trùng từng bit |
| Bản 4: 108 tổ hợp có ca đặc biệt, so với bản 3 | Không tổ hợp nào đổi kết luận (67 OK, 37 Not OK, 3 KIỂM LẠI, 1 hàng trống); FS lệch lớn nhất 1,9e-15 |
| Bản 4: đối chiếu tổ hợp nguy hiểm nhất | Mọi lần chạy kiểm đều báo "FS khớp". Nhánh CẢNH BÁO chưa thử được (cần VBA và công thức lệch nhau) |
| Bản 4, song song: giả lập Esc | Dừng, ghi 562 tổ hợp đã tính, trùng từng bit bản chạy đủ; không còn Excel ngầm, thư mục tạm đã xóa |
| Song song: tắt ngang Excel chính khi đang tính | Excel ngầm dừng ngay, tự tắt sau khoảng 40 giây. Lần bấm Tính sau xóa thư mục tạm còn sót. Bản trước khi sửa (Excel ngầm không tự tắt được): lần bấm Tính sau đã tắt đủ 4 Excel sót |

Cả bảng tính và bản đối chứng đều do Claude viết: **chưa được kỹ sư kiểm**.

## 6. Giới hạn

- Như bản 1: tiết diện chữ nhật, đối xứng; tối đa 200 thanh; chưa có cắt, cấu tạo.
- Một tiết diện cho cả bảng `NoiLuc`. Cột khác tầng mà khác tiết diện, H hoặc thép thì tách ra chạy riêng.
- φL nhập một giá trị cho mọi tổ hợp (mặc định 2).
- Chưa đọc bảng xuất từ ETABS: dán tay sáu cột. Đơn vị phải là kN, kN·m.
- **Cảnh báo trên 1 000 tổ hợp chưa thử tự động**: hộp thoại cần người bấm. Khi chạy kiểm bằng script, VBA bỏ qua hộp thoại này. Bấm Esc thật (khi chạy song song) cũng chưa thử bằng tay, mới giả lập.
- Bản 3: chạy song song chỉ nhanh khoảng 1,5 lần, tùy máy. Bản 4 nhanh hơn khoảng 14 lần (mục 4b).
- Bản 4: `TinhVBA` là bản chép tay công thức của `TinhCot`, `TT`. **Nếu sửa công thức `TinhCot`/`TT` thì phải sửa `TinhVBA` theo** (`tools/c01/vba_ban4.py`); phần đối chiếu tổ hợp nguy hiểm sẽ báo CẢNH BÁO nếu quên.
- Trong lúc tính song song, máy gần như dùng hết CPU và thêm khoảng 1 GB RAM.
- Kết quả `KetQua` là giá trị tĩnh, phải bấm Tính lại sau khi đổi số liệu (có dòng nhắc ở `Report`).
- Kéo đúng tâm, M2 = M3 = 0: ra KIỂM LẠI, giống bản 1, vì cách tính FS = OB/OA cần mô men khác 0.
- Trong lúc chạy, macro để Excel ở chế độ tính tay. Xong (hoặc dừng bằng Esc) thì trả lại chế độ cũ.

## 7. Dựng lại file

```
python -I tools/c01/gen_c01.py <spec1.json>
python -I tools/c01/gen_c01_nl.py <spec1.json> <spec_nl.json> <c01_nl.bas>
powershell -File tools/c01/apply_c01_nl.ps1 -Base templates/C01_CotVach_ban1.xlsx -SpecPath <spec_nl.json> -Vba <c01_nl.bas> -Out templates/C01_CotVach_ban3.xlsm -Logo docs/assets/cc1_logo_header.png
```

- Bản 2 dựng **trên file bản 1 đang có**, giữ nguyên số liệu anh đã nhập ở `TinhCot`.
- Cần bật *Trust access to the VBA project object model* lúc dựng. Dựng xong có thể tắt.
- VBA viết chữ tiếng Việt bằng `ChrW()` vì trình soạn VBA không giữ Unicode.
- Bản 4: vá lên file bản 3 (giữ mọi chỉnh sửa trên file), không dựng lại từ đầu:

  ```
  python -I tools/c01/gen_c01_nl.py <spec1.json> <spec_nl4.json> <c01_nl4.bas> ban4
  powershell -File tools/c01/apply_c01_ban4.ps1 -Base <đầy đủ>\templates\C01_CotVach_ban3.xlsm -SpecPath <spec_nl4.json> -Vba <c01_nl4.bas> -Out <đầy đủ>\templates\C01_CotVach_ban4.xlsm
  ```

  Script thay module VBA và hai ô chữ (`NoiLuc!B7`, chân trang cách tính ở `Report`). Phần vá VBA nằm ở `tools/c01/vba_ban4.py`; gọi `gen_c01_nl.py` không có `ban4` thì vẫn ra đúng VBA bản 3.
- Kiểm chạy song song: `tools/c01/kiem/chay_nl.ps1 ... -SoExcel 1` (một Excel) và `-SoExcel -1` (tự chọn), rồi so cột `fsx` (FS dạng bit) của hai tệp JSON; `-ThuDung 60` giả lập Esc.

## 8. Bản 5 (`templates/C01_CotVach_ban5.xlsm`): chỉ cột, dấu ETABS

Vá lên file bản 4, giữ định dạng đã chỉnh. Cách tính, VBA `TinhVBA` không đổi: 792 tổ hợp của bản 4 ra FS giống hệt (lệch 0).

- **Chỉ cột.** Bốn hàng vách chuyển sang sheet ẩn `TD_NL` (cột BE:BJ) vì công thức thép ở `TT`, `TD_NL` vẫn dùng tên vùng của chúng; loại tiết diện cố định là Cột.
- **Mục I** ở `TinhCot`, `Report`, `TinhCot_NL` gồm 4 nhóm: vật liệu (cấp bê tông, Rb, Rbt, Eb, γb, mác thép, Rs, Rsc, Es, biến dạng); tiết diện và cốt thép (Cx, Cy, c, nX | nY, d, A, n, As, μ); chiều dài tính toán (H, ψ); thông số khác (φL, lệch tâm ngẫu nhiên, [FS]). Mục II nội lực, III uốn dọc, IV kết quả. Cột điều khoản ghi "TCVN 5574:2018 – Điều …" hoặc "CT (…)".
- **Dấu theo ETABS** ở mọi ô hiện: P âm là nén. `TinhCot` nhập P; tên ẩn `NL_N = −P` cho công thức TCVN. Kết quả ghi Pu theo dấu ETABS. `KetQua` bỏ cột N = −P.
- **NoiLuc**: dán nguyên bảng ETABS *Element Forces - Columns* từ ô A11, kèm hàng tiêu đề, có hoặc không có hàng đơn vị. VBA tìm cột theo tên (Story, Column, Output Case hoặc Load Case/Combo, Step Type, Station, P, M2, M3) và báo khi đơn vị không phải kN, kN-m. Tổ hợp = Output Case + Step Type.
- **TinhCot_NL** là sheet kiểm tay: chọn Tầng, Cột, Vị trí, Tổ hợp (danh sách lọc dần), nội lực tra bằng công thức (khối `TT_NL!BA:BC`), Excel tính bằng công thức. Sau khi Tính, VBA chọn sẵn tổ hợp nguy hiểm nhất và so FS với VBA ("FS khớp").
- **TD_NL** (ẩn): ô nối Report (`*_Q`), thớ và thép (chuyển từ `TT_NL`). VBA đọc thông số ở đây. `TT_NL` chỉ còn phục vụ `TinhCot_NL`.
- **Biểu đồ Report** do VBA ghi vào `BD_NL`: biểu đồ nguy hiểm nhất và mặt cắt đứng đầu, rồi 0°…90°. Khung vuông, tám biểu đồ cùng thang trục. Trục N: nén ở trên mang dấu dương. Điểm khả năng chịu lực to, nối đường. Mặt cắt cùng tỉ lệ hai trục (điểm khung ẩn ±0,6·max(Cx, Cy)).

Dựng lại (khoảng 4 phút, đường dẫn đầy đủ):

```
powershell -ExecutionPolicy Bypass -File tools\c01\dung_ban5.ps1 -Ban4 <...>\templates\C01_CotVach_ban4.xlsm -Out <...>\C01_CotVach_ban5.xlsm -Tam <thư mục tạm>
```

- `ke_hoach_ban5.py`: thứ tự hàng mới, chữ, công thức, tên vùng (lấy nhãn, điều khoản từ `gen_c01_b5.py`).
- `apply_c01_ban5.ps1`: vá theo 3 bước, mỗi bước một tiến trình (`-Buoc 1` hàng, tên, sheet; `2` biểu đồ; `3` VBA, ẩn sheet, kiểm lỗi). Chạy chung một tiến trình thì PowerShell COM có lúc hiểu sai kiểu khi gán mảng hoặc tọa độ.
- `nap_noiluc_ban5.ps1`: đổi nội lực bản 4 sang bảng ETABS. Bản 4 không có cột tầng nên Story đặt `Story1`, `Story2`… theo đoạn Station (chỉ để phân biệt, không phải tên tầng thật).
- `gen_c01_b5.py`, `vba_b5.py`: sinh mã VBA bản 5 (`c01_b5.bas`) và mã sheet `TinhCot_NL`.
