QUY TẮC CHUNG — CHỐNG "CHE CHỮ / MẤT NÚT" CHO MỌI WINDOW MỚI TỪ NAY VỀ SAU
(Bổ sung vào AGENTS.md / CC1_WindowStandard_Unified_v4.md — áp dụng cho MỌI Window mới,
KHÔNG hồi tố sửa lại Window cũ đã code xong.)

=================================================
LÝ DO
=================================================
Nhiều Window hiện tại bị: chữ đè lên nhau/bị cắt, nút bị đẩy ra ngoài vùng nhìn thấy
hoặc biến mất khi nội dung dài hơn dự kiến hoặc khi Window bị resize/thu nhỏ. Nguyên
nhân gốc luôn là 1 trong số các lỗi cấu trúc Grid/sizing bên dưới — KHÔNG phải lỗi vặt
từng chỗ, mà là thói quen dựng layout sai ngay từ đầu.

=================================================
BẮT BUỘC — CẤU TRÚC GRID GỐC CỦA MỌI WINDOW
=================================================
1. Root Grid của Window LUÔN chia RowDefinition kiểu:
   `Auto` (Topbar) → `*` (Content) → `Auto` (Footer)
   KHÔNG BAO GIỜ dùng `Auto` cho Content hoặc để Content tự phình — Content PHẢI là `*`
   để nó co giãn chiếm phần còn lại, còn Topbar/Footer PHẢI là `Auto` (hoặc số cố định
   đúng theo Window Template: 40-48px) để không bị Content đẩy mất khỏi vùng nhìn thấy.
2. Bên trong Content, nếu có nhiều Card xếp dọc mà 1 Card chứa bảng/danh sách dài (DataGrid,
   ItemsControl, ListView...) → Card đó PHẢI nhận `Height="*"` (hoặc `RowDefinition Height="*"`
   nếu dùng Grid) để chiếm phần còn lại, các Card khác (filter, toolbar, options) giữ
   `Height="Auto"`. KHÔNG để tất cả Card đều `Auto` rồi hy vọng ScrollViewer tổng xử lý —
   phải xác định rõ Card nào co giãn, Card nào cố định.
3. `ScrollViewer` CHỈ bọc đúng vùng cần cuộn (bảng dài, danh sách dài, panel properties dài) —
   KHÔNG bọc toàn bộ Window. Nếu bọc cả Window, phần Footer sẽ bị cuộn mất theo, gây đúng
   triệu chứng "mất nút" khi nội dung dài.

=================================================
BẮT BUỘC — FOOTER/TOPBAR KHÔNG BAO GIỜ BỊ ĐẨY MẤT
=================================================
4. Footer và Topbar PHẢI nằm trong RowDefinition `Auto` cố định của Root Grid (mục 1),
   TUYỆT ĐỐI không đặt Footer/Topbar bên trong vùng có `Height="*"` hoặc bên trong
   ScrollViewer — nếu không, khi Content dài ra, Footer/Topbar sẽ bị đẩy ra ngoài màn
   hình nhìn thấy được (đây là nguyên nhân phổ biến nhất gây "mất nút Apply/Close").
5. Mọi nút hành động chính (PrimaryBtn) trong Footer PHẢI có `MinWidth` đủ rộng cho chữ
   dài nhất có thể xảy ra (ví dụ text đổi từ "Apply Changes" sang "Đang chạy...") —
   dùng `MinWidth`, KHÔNG dùng `Width` cứng nếu nội dung chữ có thể đổi động.

=================================================
BẮT BUỘC — TEXT KHÔNG BAO GIỜ ĐÈ LÊN NHAU / TRÀN RA NGOÀI
=================================================
6. Mọi `TextBlock`/cell hiển thị text có độ dài KHÔNG kiểm soát được (tên Room, tên
   Material, tên Type, path file...) PHẢI có 1 trong 2:
   - `TextTrimming="CharacterEllipsis"` kèm `ToolTip="{Binding ...}"` hiện full text khi
     hover, HOẶC
   - `TextWrapping="Wrap"` nếu muốn hiện đủ nội dung nhưng hàng/Card phải tự cao theo
     (Row `Auto`, không phải `*` cố định).
   KHÔNG để text mặc định `NoWrap` + không trimming trong 1 vùng có `Width` cố định —
   đây là nguyên nhân gây "chữ đè lên control cạnh bên".
7. Cột DataGrid chứa text dài (tên, path, ghi chú) PHẢI đặt `MaxWidth` hợp lý kèm
   `TextTrimming` — KHÔNG để `Width="*"` không giới hạn làm các cột khác (Status,
   checkbox, số liệu) bị bóp méo hoặc đẩy ra ngoài vùng nhìn thấy.

=================================================
BẮT BUỘC — WINDOW/CONTROL KHÔNG ĐƯỢC "VỠ LAYOUT" KHI RESIZE
=================================================
8. Nếu Window cho phép `CanResizeWithGrip`, PHẢI đặt `MinWidth`/`MinHeight` đủ để mọi
   nút/text vẫn đọc được và không chồng nhau ở kích thước nhỏ nhất — test thực tế bằng
   cách kéo Window về đúng MinWidth/MinHeight trước khi báo xong việc, không chỉ test ở
   kích thước mặc định.
9. Layout dạng nhiều nút ngang hàng (ví dụ Footer 3-4 nút) ở Window có thể bị thu hẹp
   PHẢI tự chuyển hàng (wrap) hoặc dùng bố cục nhiều hàng thay vì để nút bị cắt chữ hoặc
   tràn ra ngoài — tham khảo cách Material Paint Tool xử lý Footer 2 hàng khi Window hẹp
   (PrimaryBtn full-width hàng trên, các nút phụ chia đều `flex`/`Grid.ColumnDefinitions`
   hàng dưới).
10. KHÔNG dùng `StackPanel` cho khu vực có thể chứa nội dung dài không kiểm soát nếu nó
    nằm cạnh Footer/Topbar cố định — `StackPanel` tự phình theo nội dung con và không tôn
    trọng giới hạn `Height="*"` của Grid, dễ đẩy Footer ra ngoài. Ưu tiên `Grid` với
    `RowDefinition`/`ColumnDefinition` rõ ràng cho mọi layout gốc của Window.

=================================================
CHECKLIST TỰ KIỂM TRA TRƯỚC KHI BÁO "XONG UI" (bắt buộc làm, không được bỏ qua)
=================================================
- [ ] Root Grid có đúng 3 Row `Auto/*/Auto` (hoặc tương đương) chưa?
- [ ] ScrollViewer chỉ bọc đúng vùng cần cuộn, không bọc cả Window?
- [ ] Footer/Topbar có nằm ngoài vùng `*`/ScrollViewer không (không bị đẩy mất)?
- [ ] Text dài (tên element, path, ghi chú) đã có TextTrimming+ToolTip hoặc Wrap chưa?
- [ ] Nếu Window resizable: đã test kéo về đúng MinWidth/MinHeight, không có chữ/nút bị
      cắt hoặc chồng nhau?
- [ ] Nút PrimaryBtn có MinWidth đủ cho text dài nhất có thể xuất hiện (kể cả text đổi
      động lúc IsRunning) chưa?
- [ ] Cột DataGrid có MaxWidth + TextTrimming cho cột text dài chưa?

Codex PHẢI tự chạy qua checklist này cho MỌI Window mới trước khi báo "đã xong UI" —
nếu có mục chưa đạt, sửa trước khi báo, không báo xong rồi để user tự phát hiện lỗi che
chữ/mất nút sau.

=================================================
PHẠM VI ÁP DỤNG
=================================================
Quy tắc này áp dụng cho MỌI Window được code MỚI từ thời điểm này trở đi (bao gồm các
task đã giao nhưng CHƯA code, ví dụ Auto Finish by Excel, Room Data Editor, Room 2D Data
Editor, Material Paint Tool, Vietnamese Text Converter, Annotation Align & Distribute,
Model Cleanup, Revit Error Fixer). KHÔNG yêu cầu hồi tố sửa lại Window nào đã code xong
và đang chạy ổn định — chỉ áp dụng khi có sửa/code mới.
