# Thư viện, repo và skill đề xuất

> Trạng thái: **đề xuất, chưa chốt**. Khảo sát ngày 27/11/2026. Chưa cài, chưa chạy thử thư viện nào.
> Tài liệu bổ sung cho [kiến trúc v1.2](KienTruc_CC1-StructuralAutomation.md), không thay thế. Nếu mâu thuẫn thì theo kiến trúc.

## 1. Cách đọc

- **Giấy phép:** lấy từ GitHub, NuGet hoặc nội dung trang của dự án vào ngày khảo sát. Kiểm lại trước khi đưa vào sản phẩm.
- **Phiên bản:** bản ổn định mới nhất trên NuGet vào ngày khảo sát. Ô để `—` là chưa tra.
- **Nền .NET:** Core theo kiến trúc dùng `netstandard2.0`; ribbon Excel chạy .NET Framework 4.8.

## 2. Thư viện cho M0–M1

| Repo | Phiên bản | Giấy phép | `netstandard2.0` | Việc |
|---|---|---|---|---|
| [ClosedXML](https://github.com/ClosedXML/ClosedXML) | 0.105.1 | MIT | Có | Đọc ghi Excel |
| [Open-XML-SDK](https://github.com/dotnet/Open-XML-SDK) | 3.5.1 | MIT | Có | Phần ClosedXML không làm được; Word (content controls) |
| [System.CommandLine](https://github.com/dotnet/command-line-api) | 3.0.0 | MIT | Có | CLI `cc1-sa` |
| [Verify](https://github.com/VerifyTests/Verify) | — | MIT | Chưa kiểm | Kiểm thử: tổ hợp và mã băm không đổi giữa các lần chạy |

**ETABS:** tham chiếu `CSiAPIv1.dll` từ bản ETABS đã cài (ETABS 23), không lấy qua gói NuGet không chính thức.

### Phải kiểm trong M0

- [ ] ClosedXML mở rồi lưu mẫu Excel: vùng tên, khóa sheet, logo, đóng băng dòng, lặp dòng in và chân trang còn nguyên.
- [ ] Giá trị công thức sau khi công cụ ghi file: quy định bước tính lại. ClosedXML không tính được hàm tự viết (UDF).

## 3. Thư viện cho các mốc sau

| Repo | Phiên bản | Giấy phép | Việc | Ghi chú |
|---|---|---|---|---|
| [ExcelDna](https://github.com/Excel-DNA/ExcelDna) | 1.9.0 | Zlib | Ribbon Excel (L5) | |
| [anthropic-sdk-csharp](https://github.com/anthropics/anthropic-sdk-csharp) | 13.14.0 | Apache-2.0 | Lớp Claude (L4) | SDK chính thức; có `netstandard2.0` và `net8.0` |
| [NJsonSchema](https://github.com/RicoSuter/NJsonSchema) | 11.6.2 | MIT | Kiểm schema đầu ra của Claude | Có `netstandard2.0` |
| [RevitTemplates](https://github.com/Nice3point/RevitTemplates) | — | MIT | Khung add-in Revit (M6) | Máy khảo sát có Revit 2024 (.NET Framework 4.8) và 2025 (.NET 8) |
| [RevitToolkit](https://github.com/Nice3point/RevitToolkit) | theo bản Revit: 2025.2.5 | MIT (repo) | Tiện ích add-in Revit | Chọn dòng phiên bản khớp Revit; bản 2027 chỉ chạy `net10` |
| [ACadSharp](https://github.com/DomCR/ACadSharp) | 3.8.35 | MIT | Đọc ghi DWG/DXF không cần AutoCAD | Bổ sung cho AutoCAD COM, hữu ích khi kiểm thử |
| [RectpackSharp](https://github.com/ThomasMiz/RectpackSharp) | 1.2.0 | MIT | Xếp viewport trên sheet (M6) | Repo cập nhật lần cuối 07/2024 |

## 4. Chỉ tham khảo hoặc nên tránh

| Thư viện | Kết luận | Lý do |
|---|---|---|
| [BHoM/ETABS_Toolkit](https://github.com/BHoM/ETABS_Toolkit) | Chỉ tham khảo | LGPL-3.0. Xem cách ánh xạ dữ liệu ETABS, không chép mã |
| [EtabSharp](https://github.com/tadoEng/etabsharp) | Chỉ tham khảo | MIT, ít người dùng, bản beta chỉ hỗ trợ `net8`/`net10` |
| [EPPlus](https://github.com/EPPlusSoftware/EPPlus) | Tránh | Dùng thương mại phải mua giấy phép |
| [JsonSchema.Net](https://github.com/json-everything/json-everything) | Tránh | Mã nguồn MIT, nhưng gói NuGet kèm phí bảo trì cho bên có doanh thu từ 10.000 USD/năm |
| [CSIAPIv1-All](https://www.nuget.org/packages/CSIAPIv1-All) | Tránh | Gói không chính thức, không thấy khai báo giấy phép |

**Tính bê tông cốt thép:** tìm một lượt chưa thấy thư viện C# mở phù hợp. Dự trù tự viết trong Core.

## 5. Skill và công cụ cho Claude

Các công cụ này hỗ trợ lúc phát triển, không nằm trong dây chuyền của sản phẩm.

### Đã có

| Skill / công cụ | Dùng cho |
|---|---|
| `xlsx`, `docx`, `pdf` | Kiểm mẫu Excel, mẫu thuyết minh, đọc hồ sơ đầu vào |
| `so-hoa-ban-ve` | Số hóa bản vẽ đầu vào |
| `safe-ket-cau` | Tham khảo thao tác SAFE |
| `revit-ket-cau`, `ve-revit-tu-file-so-hoa`, `ve-mat-bang-autocad` | Tham khảo cho M6 |
| MCP `etabs`, `safe`, `rvt-mcp`, `autocad` | Thử API |
| `/code-review`, `/security-review`, `/init` | Rà mã, tạo `CLAUDE.md` |

### Nên cài thêm

| Plugin | Nội dung | Ghi chú |
|---|---|---|
| [dotnet/skills](https://github.com/dotnet/skills) (MIT) | `dotnet`, `dotnet-test`, `dotnet-msbuild`, `dotnet-nuget` | Của nhóm .NET; `dotnet` kèm hỗ trợ C# |
| `csharp-lsp` ([kho chính thức](https://github.com/anthropics/claude-plugins-official)) | Máy chủ ngôn ngữ C# | Chỉ cần nếu phần C# của `dotnet` không đủ. Cần thêm `csharp-ls`; chưa kiểm có chạy với SDK 8.0 không |

```powershell
claude plugin marketplace add dotnet/skills
```

```powershell
claude plugin install dotnet@dotnet-agent-skills
```

Các plugin còn lại cài theo cùng cách, thay tên `dotnet`.

Chưa thấy skill nào cho quy ước riêng của CC1 (header Excel, giao diện). Nên đưa các quy ước đó vào `CLAUDE.md`.
