# CC1 BIMTools — QUY CHUẨN WINDOW & CODE (v4, thay thế v3 và `CC1_WindowTemplate_Format.md`)
Áp dụng bắt buộc 100% cho MỌI Window. Phần 1-9 = giao diện, Phần 10 = code XAML/WPF —
làm đúng cả hai, không tự suy diễn khác các giá trị dưới đây.

`CC1_WindowTemplate_Format.md` đã bị RETIRE hoàn toàn (đã hợp nhất/loại mâu thuẫn vào file
này) — không đọc, không dùng lại số liệu từ file đó nữa. `CC1_WindowStandard_Unified.md` (v1),
`_v2.md`, `_v3.md` cũng đã bị xoá — v4 này là bản DUY NHẤT.

## 1. KHUNG WINDOW
Root Grid: `Auto`(Topbar 48px)/`*`(Content)/`Auto`(Footer 48px, 2 hàng nếu thiếu chỗ).
Bọc toàn bộ trong 1 `Border BorderBrush="{StaticResource BD}" BorderThickness="1"` (viền
ngoài 1px cho cả Window — thiếu viền này là dấu hiệu Window chưa theo chuẩn).
- **Topbar**: dùng `<ctrl:TopbarControl Title="..." Subtitle="..."/>` (namespace
  `BimTools.UI.Controls`) — KHÔNG tự vẽ tay Border/Grid/nút ✕ riêng trừ khi TopbarControl
  thật sự không đáp ứng được (vd. cần badge trạng thái đổi màu theo kết quả — xem mục 9).
  Nền `#106B3C`. Logo `30x30px`, margin-left `12-16px`, `Stretch="Uniform"` (không
  `UniformToFill` — sẽ crop logo). Title 14px SemiBold trắng, Subtitle 11px trắng mờ. Nút
  ✕ 28x28, hover đỏ. Kéo Window qua `MouseLeftButtonDown`+`DragMove()` (TopbarControl đã
  tự xử lý, không cần viết lại).
- **Size**: `WindowStyle="None"`, `ResizeMode="NoResize"`, Width=Min=Max, Height=Min=Max
  (khoá cứng, tính đủ cho nội dung dài nhất +15-20% biên an toàn). Bảng >8 cột →
  ≥1300-1450px. Window đơn giản → 480-620px.
- **Content**: Card danh sách dùng `Height="*"`, Card filter/toolbar dùng `Height="Auto"`.
  `ScrollViewer` CHỈ bọc đúng vùng bảng, không bọc cả Window. Margin ngoài content:
  `14,12,14,0` (Window nhiều Card/Tab) hoặc `14,10,14,10` (Window đơn giản 1 khu nội
  dung) — không tự chọn số khác (12/16/20...) trừ khi có lý do bố cục cụ thể.
- **Footer**: KHÔNG có nút "Đóng" (chỉ ✕ Topbar đóng). Nút hành động chính (Run/Apply/
  Fix...) luôn NGOÀI CÙNG BÊN PHẢI. **[Sửa so với v3]** ĐƯỢC PHÉP có 1 dòng status/kết
  quả ngắn (StatusMessage, đếm số dòng...) đặt bên TRÁI Footer, miễn: (a) không đẩy nút
  hành động chính lệch khỏi vị trí ngoài cùng bên phải, (b) không phải bảng dữ liệu — số
  liệu dạng bảng/nhiều dòng vẫn phải đặt ở Card riêng trong Content, không nhét vào Footer.
  Lý do đổi: Window không có chỗ hiển thị status nào khác thì lỗi/cảnh báo bị "câm" hoàn
  toàn với người dùng (bug thật đã gặp — StatusMessage tồn tại trong ViewModel nhưng
  không Window nào bind hiển thị, khiến thao tác lỗi trông như không phản hồi gì).
- **Đóng Window**: chỉ đóng Window/session, KHÔNG BAO GIỜ tắt Revit/Document. Unsubscribe
  Event/Handler trước khi đóng nếu có, kể cả Window dạng pick loop.

## 2. TYPOGRAPHY
Font Segoe UI, chỉ Normal/SemiBold. **12px là size sàn cho mọi nội dung cần đọc để làm
việc** (cell, dropdown, input) — không nhỏ hơn 10.5px ở bất kỳ đâu (badge/tooltip).

| Vai trò | Size | Weight | Màu |
|---|---|---|---|
| Topbar Title | 14px | SemiBold | Trắng |
| Topbar Subtitle | 11px | Normal | Trắng mờ ~0.75 (`#BFFFFFFF`) |
| Card label / DataGrid header | 12px | SemiBold | MU, UPPERCASE |
| Nội dung chính (cell, dropdown, input) | 12px | Normal | BK |
| Label phụ trên field | 11px | SemiBold | MU, UPPERCASE |
| Text phụ/tooltip | 11px | Normal | MU |
| Badge Status | 10.5px | SemiBold | theo mục 4 |
| Tab bar label | 11.5px | SemiBold (Bold khi active) | MU (G khi active) |

## 3. DATAGRID
- Cột width cố định (không `Width="*"` tự do, trừ đúng 1 cột nội dung dài nhất được phép
  `*`). Checkbox "Chọn" luôn đầu, có "chọn tất cả" ở header. Số/Status căn giữa; text căn
  trái, padding 8-10px. Text dài dùng `TextTrimming="CharacterEllipsis"` + `ToolTip`.
- Header: nền `NEUTLT` (`#F0F0EE`), chữ `MU` **12px UPPERCASE SemiBold**, height **34px**,
  `BorderThickness="0,0,0,1"` (chỉ viền dưới), `BorderBrush="BD"`.
  **[Chốt mâu thuẫn với `CC1_WindowTemplate_Format.md` bản cũ]** Bản cũ ghi 10px Bold —
  SAI/đã lỗi thời, không dùng nữa. 12px SemiBold ở trên là số liệu đúng duy nhất.
- Row: height 34-36px, `VerticalContentAlignment="Center"`, padding ngang cell 10-12px.
  2 dòng chữ chồng nhau: margin-top ≥3px, dòng phụ ≥11px. Zebra: lẻ trắng/chẵn `#FAFAF8`.
  Gridline ngang dùng `{StaticResource BD}` (không hardcode `#F0F0EC`/`#F0F0EE` bằng tay —
  cùng giá trị nhưng phải qua token, không viết hex sống). Selected = GLT. Lỗi/Failed =
  `ERRLT` toàn dòng. Đã khoá (FIXED...) = `#FBFBFA` + checkbox Opacity 0.35 disable.
- Cell readonly: chữ nghiêng, màu MU, không viền. Cell editable: nền `#F8F8F6`/trắng,
  viền BD, radius 3-5px, padding 6-8px. Cell tự động tính: nền `#F5F5F2`, chữ nghiêng mờ
  + Tooltip "Tự động — không gõ tay".
- Cột không áp dụng cho 1 dòng: hiện `—` màu MU (không để trống trơn).
- **[Mới]** Style `GridHeader` (và `DataGridCell`/`DataGrid` nếu cần) PHẢI khai báo qua
  đúng 1 `Style x:Key="GridHeader"` — không lặp tay property list trên từng
  `DataGrid.ColumnHeaderStyle` inline nhiều lần trong cùng 1 Window.

**Badge Status** (padding 2-3px 8-9px, radius 3px, font 10.5px SemiBold):
| Status | Nền | Chữ |
|---|---|---|
| SAFE/READY/OK | GLT `#E8F5EE` | G `#106B3C` |
| REVIEW/WARNING/SKIPPED | AMBLT `#FFF6E5` | AMB `#B8860B` |
| FIXED/CREATED/CONVERTED | G đặc | Trắng |
| FAILED/ERROR | ERRLT `#FDEAE6` | R `#FF3100` |
| IN_USE/PROTECTED/NEUTRAL | NEUTLT `#F0F0EE` | MU `#888884` |
| WILL_CREATE/NEW (dự kiến tạo, chưa chạy) | BLLT `#EAF1F8` | BL `#1A5F9E` |

## 4. BUTTON
| Loại | Dùng khi | Style |
|---|---|---|
| PrimaryBtn | Hành động chính duy nhất | Nền G, chữ trắng, hover GD, radius 4-5px, height 32-34px |
| Btn (secondary) | Hành động phụ | Nền trắng, viền BD, hover viền G+nền GLT, height 28-32px |
| DangerBtn | Xoá/nguy hiểm | Viền R, chữ R, hover nền R đặc+chữ trắng |
| IconBtn | Icon nhỏ trong bảng/toolbar | 26-30px vuông, nền trong suốt, hover nền GLT |
| TopbarCloseBtn | Nút ✕ | Nền trong suốt, hover nền R đặc |
| Badge button (Import/Export) | Chip nhỏ trong toolbar | Height 26-28px, nền/border nhạt theo tông, radius 3px |
| Segmented (chọn 1/N loại trừ nhau, KHÔNG đổi nội dung bên dưới) | Active: nền G/chữ trắng. Inactive: trắng/viền BD, hover GLT |
| **Tab (chuyển hẳn 1 khu nội dung khác — xem mục 9)** | Active: nền GLT + viền dưới 3-4px G + chữ G Bold. Inactive: nền BG/BD, hover GLT |

Text trong Button luôn Center/Center. Disabled = Opacity 0.4 (không Collapsed).
PrimaryBtn dùng `MinWidth` đủ cho text dài nhất (kể cả text đổi động), không `Width` cứng.

**[Mới — quan trọng nhất mục này]** MỌI `Style TargetType="Button"` (và CheckBox/
RadioButton) PHẢI có `<Setter Property="Template">` với `ControlTemplate` tường minh
(`Border`+`ContentPresenter`, `IsMouseOver`/`IsEnabled` Trigger). Chỉ set
`Background`/`BorderBrush`/`Foreground` KHÔNG ĐỦ — thiếu Template, WPF tự vẽ control theo
theme hệ điều hành (vuông cạnh, hover xám) bất kể màu gì đã set trong Style. Đây là lỗi
lặp lại nhiều nhất trong toàn bộ codebase, phải tự kiểm tra lại mỗi khi thêm Style Button
mới trước khi coi là xong.

## 5. DROPDOWN/COMBOBOX
Height 30-32px, nền `#F8F8F6`, viền BD, radius 5px, `BorderThickness=0` bên trong (border
thuộc FieldBox ngoài). Giá trị 12px Normal, padding trái 10-12px. Chevron MU 12px, cách
mép phải ≥10px. Label trên: 11px SemiBold UPPERCASE MU, margin-bottom ≥5px. Item dropdown
12px, height 30-32px, hover GLT. 2 ComboBox cạnh nhau: gap ≥10-12px.

## 6. CHECKBOX
Custom 14-16px vuông, viền BD, radius 3px. Checked = nền G đặc + tick trắng (`&#10003;`,
10px Bold). Unchecked = viền only. Disabled = Opacity 0.35-0.4. "Chọn tất cả" header
DataGrid dùng cùng style. PHẢI có `ControlTemplate` tường minh — xem cảnh báo ở mục 4.

## 7. RADIOBUTTON `[Mới — trước đây không có mục riêng]`
Custom circle 15x15px, viền BD 1.5px, dot bên trong 7x7px màu G. Checked = viền circle
đổi màu G + dot hiện ra (`Visibility="Visible"`). Unchecked = viền BD, dot ẩn. Disabled =
Opacity 0.4. Gap circle↔label 7px. PHẢI có `ControlTemplate` tường minh (cùng lý do mục
4) — đây là control bị thiếu Template nhiều thứ nhì sau Button trong toàn bộ codebase.
Dùng cho lựa chọn loại trừ nhau CHỈ ảnh hưởng tham số (không chuyển hẳn nội dung — nếu
chuyển nội dung thì dùng Tab bar ở mục 9, không dùng RadioButton).

## 8. CĂN CHỈNH & KHOẢNG CÁCH
| Control | Ngang | Dọc | Padding/Gap |
|---|---|---|---|
| Button | Center | Center | Ngang 12-20px, icon↔chữ ≥6-8px |
| Dropdown | Trái | Center | Trái 10-12px, chevron ≥10px từ mép |
| TextBox | Trái | Center | 8-10px mọi phía |
| Label trên field | Trái | — | Margin-bottom ≥5px |
| DataGrid cell text | Trái | Center | Ngang 10-12px, dọc 6-8px |
| DataGrid cell số/status | Center | Center | Như trên |
| DataGrid header | Theo cột dưới | Center | 8-10px |
| Card label | Trái | — | Margin-bottom ≥8px |
| Checkbox+label | — | Center hàng | Gap ≥7px |

Quy tắc chống dính chữ: control cạnh nhau ≥8-10px; Card cạnh nhau ≥9-10px; 2 dòng chữ
chồng ≥3px hoặc LineHeight ≥1.4x; icon↔chữ ≥6px cùng baseline; không `Margin="0"` toàn
phía cho control đứng cạnh loại tương tự.

**[Mới]** Card (Border nền trắng, viền BD 1px, `CornerRadius="6"`, `Padding="14,12"`)
PHẢI khai báo qua đúng 1 `Style x:Key="Card"` dùng lại nhiều lần trong cùng Window —
không copy tay property list vào từng `Border` (đã gặp 1 Window lặp tay cùng 1 đoạn style
này ~11 lần thay vì gọi `{StaticResource Card}`).

## 9. TAB BAR `[Mới — trước đây hoàn toàn không có mục này]`
Dùng khi 1 Window có ≥2 khu nội dung KHÁC NHAU HẲN cần chuyển qua lại (vd. Dashboard/
Import/Kết quả), không phải chọn tham số (đó là Segmented/RadioButton ở mục 4/7).

- **Cấu trúc**: 1 hàng `Button` ngang (KHÔNG dùng `TabControl` mặc định WPF — chrome xấu,
  khó theme), mỗi Button 1 khu nội dung, đặt trong `Border Background="{StaticResource
  BG}" BorderBrush="{StaticResource BD}" BorderThickness="0,0,0,1"` ngay dưới Topbar.
  Nội dung từng tab: `Grid`/`StackPanel` riêng với `Visibility` bind theo 1 bool
  `IsXxxActive` tương ứng trên ViewModel (KHÔNG dùng `IValueConverter` — theo mục 10).
- **Active state — DÙNG `Button` + `DataTrigger`, KHÔNG DÙNG `ToggleButton`.**
  `ToggleButton.IsChecked` tự đảo trạng thái ngay khi Click (trước cả khi Command chạy
  xong) — bấm lại đúng tab đang active sẽ tự uncheck rồi property-changed không bắn lại
  (giá trị cũ = giá trị mới) khiến tab "mất active" trên giao diện dù ViewModel vẫn đúng.
  Dùng `Button` thường + `Style.Triggers/DataTrigger` theo `IsXxxActive` là an toàn.
- **Style Template**: `Border` PHẢI dùng `{TemplateBinding Background}` /
  `{TemplateBinding BorderThickness}` (không hardcode `StaticResource` cứng ngay trong
  `ControlTemplate`) — nếu không, `DataTrigger` đổi `Setter Property="Background"` ở
  Style ngoài sẽ KHÔNG có tác dụng gì lên giao diện (bug thật đã gặp: tab active và nút
  Segmented "chọn" nhưng nhìn vẫn y hệt trạng thái inactive).
- **Giao diện**: Height 34-40px. Active = nền `GLT` + viền dưới 3-4px `G` + chữ `G`
  FontWeight `Bold`. Inactive = nền `BG`, chữ `MU` SemiBold. Hover (chỉ khi đang
  inactive) = nền `GLT` nhạt hơn active. Gap giữa các tab: 0 (liền nhau) hoặc 6px (tách
  rời) — chọn 1 kiểu và giữ nguyên trong cùng Window, không trộn.
- Badge số đếm cạnh tên tab (vd. "Revit Warnings [12]") được phép, dùng
  `Border CornerRadius="8" Background="{StaticResource NEUTLT}"` bao quanh số.

## 10. QUY CHUẨN TOKEN MÀU/STYLE DÙNG CHUNG `[Mới]`
- Toàn bộ token màu (`G`/`GD`/`GLT`/`R`/`BK`/`MU`/`BD`/`BD2`/`WH`/`BG`/`AMB`/`AMBLT`/
  `ERRLT`/`NEUTLT`/`BL`/`BLLT`) định nghĩa DUY NHẤT trong
  `BimTools.UI/Resources/Styles/CC1BimToolsTheme.xaml`. MỌI Window/UserControl merge
  đúng 1 dictionary này — không tạo dictionary riêng cho từng module (đã gặp 1 module có
  hẳn 1 file style riêng `CC1_FamilyLibrary_Styles.xaml` nhưng KHÔNG Window nào merge nó
  — toàn bộ nội dung phải copy lại vào `CC1BimToolsTheme.xaml` mới chạy được, file gốc
  thành rác chết không ai biết).
- KHÔNG tạo alias/prefix mới trỏ cùng giá trị (đã gặp: `CC1.Green`/`CC1.Border`... trùng
  `G`/`BD`; `Brush.G`/`Brush.BD`... trùng `G`/`BD`; `TXT` trùng `BK`). Cùng 1 ý nghĩa màu
  → dùng đúng 1 tên token, xuyên suốt toàn bộ codebase.
- Style dùng lại nhiều lần trong 1 Window (`Card`/`CardLabel`/`FieldLabel`/`MutedText`/
  `Btn`/`PrimaryBtn`/`GhostBtn`/`Cbx`/`GridHeader`...) khai báo cục bộ trong
  `Window.Resources`/`UserControl.Resources` của chính Window đó — KHÔNG thêm Style
  `TargetType="..."` không có `x:Key` (implicit/global) vào `CC1BimToolsTheme.xaml` trừ
  khi đã bàn và xác nhận rõ ràng muốn đổi mặc định của MỌI control cùng loại trong TOÀN
  BỘ app — việc này có phạm vi ảnh hưởng cực rộng (~130 Window), rất dễ gây hậu quả không
  lường trước ở những Window chưa test.

## 11. QUY CHUẨN CODE XAML/WPF
Phần 1-9 quyết định GIAO DIỆN, Phần này quyết định CODE ĐÚNG KỸ THUẬT — làm cả hai. Khi
xung đột với `AGENTS.md`/`CC1_BIMTools_ARCHITECTURE.md`, quyết định CC1 luôn thắng.

**Structure**: Toàn bộ UI khai báo XAML (không dựng cây UI bằng code-behind). `x:Class`
đúng namespace bắt buộc. `x:Name` chỉ đặt khi code-behind thực sự cần truy cập. Dùng
attached property (`Grid.Row/Column`) để định vị, không dùng `Margin` để "kê" vị trí.

**Binding**: ViewModel implement `INotifyPropertyChanged` qua `BaseViewModel`. List hiển
thị dùng `ObservableCollection<T>`. `DataContext` gán 1 lần ở constructor Window.
**[CC1]** Ưu tiên property `bool` trung gian thay vì `IValueConverter` mới (đỡ lỗi add
file thủ công) — chỉ dùng Converter khi không còn cách nào khác. Dùng
`INotifyDataErrorInfo` cho validate input inline.

**Layout**: `Grid` cho vùng phức tạp nhiều khu; `StackPanel` CHỈ cho nhóm đơn giản 1
hàng, KHÔNG dựng cả Form nhiều field bằng StackPanel. Không hardcode size nếu nội dung
có thể dài hơn dự kiến (trừ Window Width/Height đã khoá theo mục 1).

**Commands**: Hành động người dùng đi qua `ICommand`, không gọi logic thẳng trong
code-behind `Click`. Dùng `CanExecute` để tự enable/disable, không set `IsEnabled` tay
rải rác. `RelayCommand` cache 1 lần lúc khởi tạo ViewModel. Việc chờ lâu dùng
`AsyncRelayCommand`.

**Threading**: **[CC1 — quan trọng nhất]** MỌI ghi vào Document Revit đi qua
`ExternalEvent` (Command→Handler→`Raise()`), KHÔNG dùng `Dispatcher.Invoke` gọi thẳng
Revit API (Dispatcher chỉ dùng cho cập nhật UI thuần). Việc nặng CPU không đụng Revit
API dùng `Task.Run` + `IProgress<T>`, không block UI thread. Bắt
`DispatcherUnhandledException` ở `App.xaml.cs`. Pick Element/Point/Reference (không ghi
Document) được gọi trực tiếp trên UI thread quanh `Window.Hide()`/`Window.Show()`, không
cần qua ExternalEvent — chỉ ghi Document mới bắt buộc ExternalEvent.

**Performance**: Bảng/danh sách dài (>vài trăm dòng) bắt buộc ảo hoá
(`VirtualizingStackPanel`/`EnableRowVirtualization`). Freeze `Freezable` dùng lại nhiều
lần (Brush, Geometry tĩnh).

**Accessibility/DPI**: `AutomationProperties.Name` cho control chính, Tab order hợp lý,
DPI awareness `PerMonitorV2` ở App level — làm dần khi sửa Window vì lý do khác, không
bắt buộc hồi tố Window đang chạy ổn định.

**Architecture**: MVVM toàn bộ. **[CC1]** Dùng static `ServiceContainer`
(`BimTools.Infrastructure/DI/ServiceContainer.cs`) làm DI — KHÔNG chuyển sang
Microsoft.Extensions.DI trừ khi có quyết định kiến trúc mới. Code-behind tối thiểu: chỉ
handler kéo Window (nếu không dùng TopbarControl), `CloseBtn_Click`, constructor gán
`DataContext`.

**Testing**: Chưa có test project (`tests/BimTools.Core.Tests`...) — ghi nhận khoảng
trống, không phải lỗi đang có.

## 12. 2D PREVIEW `[Mới]`
Áp dụng cho mọi Window có khu vực xem trước hình học 2D (CAD Layer to Grid/Column/
Framing/CoreWall/Pile...). Trước đây mỗi Window tự chọn 1 kích thước Canvas khác nhau
(500x620, 740x690, 700x650...) và cách Zoom/Pan khác nhau (dãy nút +/-/←→↑↓, hoặc không
có gì) — nhìn không đồng nhất, thao tác vụng.

- **Canvas cố định `640x480` (4:3)** cho MỌI Window — không tự chọn size riêng. ViewModel
  tự tính `scale`/canh giữa nội dung vào đúng khung này mỗi lần rebuild Preview (dùng
  `const double canvasWidth = 640; const double canvasHeight = 480;` ngay trong hàm
  `BuildPreview()`), y hệt cách các Window hiện có đang làm.
- **Zoom/Pan bằng chuột thật, KHÔNG dùng nút bấm rời rạc** (`+`/`-`/`←`/`→`/`↑`/`↓`).
  Bọc `Canvas` nội dung trong 1 `TransformGroup` gồm `ScaleTransform`
  (`x:Name="PreviewScale"`) + `TranslateTransform` (`x:Name="PreviewTranslate"`), đặt
  trong `Border x:Name="PreviewHost" ClipToBounds="True"` với 4 handler code-behind:
  `MouseWheel` (zoom quanh vị trí con trỏ), `MouseLeftButtonDown`/`MouseLeftButtonUp`
  (bắt đầu/kết thúc pan, `CaptureMouse()`/`ReleaseMouseCapture()`), `MouseMove` (pan khi
  đang giữ chuột). Vì ViewModel đã tự fit nội dung vào khung 640x480 mỗi lần rebuild,
  layer Zoom/Pan này là 1 lớp hiển thị THUẦN TUÝ, độc lập hoàn toàn với toạ độ
  ViewModel tính — nút "↗ Fit" chỉ cần đưa `PreviewScale`/`PreviewTranslate` về
  `1`/`0,0`, không cần gọi lại ViewModel.
- **Thanh thu/mở `◀`/`▶`**: 1 `Border` hẹp (~34px) đặt giữa cột form bên trái và cột
  Preview bên phải, `MouseLeftButtonDown` đổi `RightColumn.Width` giữa `0` và `*`, đồng
  thời đổi `Width` cửa sổ giữa `CollapsedWidth`/`ExpandedWidth` (2 hằng số code-behind,
  giữ tâm ngang cửa sổ khi đổi — xem `ResizeWindowWidth()`). Icon `◀` khi đang mở,
  `▶` khi đang đóng.
- **KHÔNG đặt Card "Result"/"Summary" dạng bảng hay dãy ô đếm cạnh Preview** — nếu cần
  báo số liệu kết quả, dùng 1 dòng `TextBlock` ngắn (giống `StatusText`/
  `ResultSummaryText`), không phải bảng/UniformGrid riêng — tránh Window bị cao/rối như
  đã gặp.
- Tham chiếu triển khai đầy đủ: `CadLayerToPileWindow.xaml`/`.xaml.cs` +
  `CadLayerToPileViewModel.cs` (bản mới nhất, có thêm overlay hệ trục Grid tham chiếu).
- Đã áp dụng cho: Grid, Column, Framing, CoreWall, Pile, **Foundation** `[Mới]`
  (hình chữ nhật xoay theo `RotationRadians`, không phải chấm — vì Candidate có sẵn
  Width/Length/Rotation rõ ràng), **DoorWindow** `[Mới]` (chấm tại điểm chèn, giống Pile
  vì Candidate chỉ có 1 điểm, không có kích thước hình khối).
- **CadLayerToFloor CHƯA áp dụng chuẩn này** — Window đã có sẵn 1 bản 2D Preview riêng
  (Canvas `PreviewShapes` dùng `MatrixTransform`, hỗ trợ rubber-band chọn nhiều Candidate,
  click chọn từng vùng, right-click pan) gắn chặt với luồng chọn Candidate để tạo Floor
  (`SelectedCandidateIds`). Đây là tính năng tương tác thật, không phải "chưa có Preview";
  thay bằng khung 640x480 thu/mở chuẩn sẽ phải viết lại toàn bộ cơ chế chọn vùng — vượt
  ngoài phạm vi "chỉ thêm Preview thuần hiển thị". Nếu sau này muốn đồng bộ hoá, cần làm
  riêng 1 tác vụ thiết kế lại có chủ đích, không làm tiện thể.

---
Đọc cùng `AGENTS_UPDATE_WindowLayoutSafety.md` + `AGENTS.md` trước khi code Window nào.
