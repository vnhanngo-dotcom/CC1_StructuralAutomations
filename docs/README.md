# CC1 Structural Automation — gói quy định cho nhóm phát triển

Phiên bản gói: **v1.2**

## Đọc theo thứ tự

1. **`KienTruc_CC1-StructuralAutomation.md`** — kiến trúc đã chốt. Đọc hết, chú ý các mục sau:
   - Mục 3: kiến trúc 6 lớp.
   - Mục 4: **bộ Excel theo dự án là hồ sơ và là sản phẩm giao**. Mục 4.5 là **header chuẩn của mọi file Excel (đã chốt)**.
   - Mục 6: tải và tổ hợp (làm mẫu thử đầu tiên, mốc M1).
   - Mục 15: lộ trình M0–M6.
   - Mục 16: các quyết định đã chốt (D1–D12).
   - Mục 18: giao diện theo quy chuẩn CC1BIMTools.
2. **`ui-standard/CC1_WindowStandard_Unified_v4.md`** — quy chuẩn Window và code XAML/WPF của CC1BIMTools. Bắt buộc với mọi cửa sổ WPF.
3. **`ui-standard/AGENTS_UPDATE_WindowLayoutSafety.md`** — quy tắc chống che chữ, mất nút. Có danh sách tự kiểm tra trước khi báo xong giao diện.
4. **`assets/`** — `cc1_logo_header.png` (đã cắt viền, dùng cho header Excel) và `logo.png` (bản gốc).

## Điều cần nhớ nhất

- **Bắt đầu từ M0 và M1** (mục 15). Không làm tất cả cùng lúc.
- Header Excel đúng mục 4.5: sáu mục, dòng 1–3, ô khóa, nguồn từ `00_ThongTin` và `00_HoSoDuAn`. Không gõ tay vào header.
- Màu và phông theo CC1BIMTools: xanh `#106B3C`, đỏ `#FF3100`, chữ `#3B3838`, phụ `#888884`, viền `#E0E0DC`. Chỉ dùng Segoe UI. Không tạo màu hay bí danh màu mới.
- DCE Pro **chỉ để đối chiếu**. Không điều khiển DCE tự động, không chép mã hay template của DCE.
- Claude không tính số cuối và không kết luận đạt hay không đạt. Mọi đề xuất phải được kỹ sư duyệt.

## Còn mở (mục 17 và 18.3 của tài liệu kiến trúc)

Cần thống nhất với người phụ trách dự án trước khi làm phần tương ứng: kiểu ô nhập trong Excel, phông của sheet tính (header đã chốt Segoe UI), biểu tượng ribbon Excel, quy ước bàn giao file có hàm tự viết (UDF), các ngưỡng kiểm tay (chốt sau back-test).

## Nguồn

Hai file trong `ui-standard/` là bản sao nguyên văn từ thư mục `CC1BIMTools` của kho mã. **Bản gốc ở đó mới là bản có hiệu lực.** Khi bản gốc đổi thì chép lại.
