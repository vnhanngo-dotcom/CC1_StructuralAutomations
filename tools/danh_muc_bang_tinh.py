import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.drawing.image import Image
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

OUT, LOGO = sys.argv[1], sys.argv[2]
G, BK, MU, BD, NEU, GLT, AMB, RLT = "106B3C", "3B3838", "888884", "E0E0DC", "F0F0EE", "E8F5EE", "FFF6E5", "FDEAE6"
side = Side(style="thin", color=BD); box = Border(left=side, right=side, top=side, bottom=side)
fA = lambda **k: Font(name="Arial", size=10, color=BK, **k)
fill = lambda c: PatternFill("solid", fgColor=c)
wrap = Alignment(wrap_text=True, vertical="top")
TEN_FILE = "XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh"
MOTA = {"0001":"MauBangTinh","0002":"MauDoiChieu","0101":"TaiTrongToHop","0201":"LoadCombination","1101":"DamBTCT","1201":"RCBeam",
 "2101":"CotVachBTCT","2201":"RCColumnWall","3101":"SanBTCT","3201":"RCSlab","4101":"MongNong","4201":"Footing","4102":"DaiCoc","4202":"PileCap",
 "4103":"SucChiuTaiCoc","5301":"SteelTensionCompression","5302":"SteelBeam","5303":"SteelBeamColumn","5304":"BoltedConnection","5305":"WeldedConnection",
 "5306":"BasePlate","5102":"DamThep"}


def header(ws, ten, ncol):
    last = ws.cell(1, ncol).column_letter
    ws.merge_cells("A1:A3")
    for c, (lab, val) in zip("BCDE", [("DỰ ÁN", "XXX — Thư viện bảng tính kết cấu"), ("NGÀY LẬP", "15/12/2026"), ("REV", "P01"), ("NGƯỜI LẬP", "Nhân")]):
        ws[f"{c}1"] = lab; ws[f"{c}1"].font = Font(name="Segoe UI", size=8, bold=True, color=MU)
        ws[f"{c}2"] = val; ws[f"{c}2"].font = Font(name="Segoe UI", size=10, color=BK)
    ws.merge_cells(f"B3:{last}3")
    ws["B3"] = f"DANH MỤC   {TEN_FILE} — {ten}"
    ws["B3"].font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    for col in range(2, ncol + 1): ws.cell(3, col).fill = fill(G)
    for r in (1, 2, 3):
        for col in range(1, ncol + 1): ws.cell(r, col).border = box
    for r, h in ((1, 14), (2, 22), (3, 24), (4, 6)): ws.row_dimensions[r].height = h
    img = Image(LOGO); s = 52 / img.height; img.height, img.width = 52, img.width * s
    ws.add_image(img, "A1")
    ws.print_title_rows = "1:5"; ws.freeze_panes = "A6"
    ws.oddFooter.left.text = f"{TEN_FILE} · Rev P01"; ws.oddFooter.right.text = "Trang &P/&N"
    ws.page_setup.orientation = "landscape"; ws.page_setup.paperSize = 9
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True

def table(ws, cols, rows, widths):
    for i, c in enumerate(cols, 1):
        x = ws.cell(5, i, c); x.font = Font(name="Segoe UI", size=10, bold=True, color=BK); x.fill = fill(NEU); x.border = box; x.alignment = wrap
    for r, row in enumerate(rows, 6):
        for i, v in enumerate(row, 1):
            x = ws.cell(r, i, v); x.font = fA(); x.border = box; x.alignment = wrap
    for i, w in enumerate(widths, 1): ws.column_dimensions[ws.cell(5, i).column_letter].width = w
    ws.auto_filter.ref = f"A5:{ws.cell(5, len(cols)).column_letter}{5 + len(rows)}"
    return 5 + len(rows)

wb = Workbook()

# 00_ThongTin
ws = wb.active; ws.title = "00_ThongTin"
info = [("Mã dự án", "XXX", "Thay bằng mã dự án theo BEP khi dùng cho dự án"), ("Đơn vị thực hiện", "CC1", "Tổng công ty CC1 (Phòng Thiết kế BIM lập)"),
        ("Bộ môn", "S", "Kết cấu"), ("Loại tài liệu", "SH", "Bảng danh mục (schedule). Bảng tính dùng CA"),
        ("Tên tài liệu", "Danh mục bảng tính Excel — CC1 Structural Automation", ""), ("Trạng thái (metadata ISO 19650)", "S0", "Đang làm (WIP)"),
        ("Lần sửa (metadata ISO 19650)", "P01", "Bản chia sẻ đầu tiên"), ("Nguồn", "docs/KienTruc_CC1-StructuralAutomation.md, docs/PhanCong.md", ""),
        ("Ghi chú", "Mã loại SH, CA, bộ môn S và mã trạng thái, lần sửa theo quy ước phụ lục Anh của ISO 19650-2; cần đối chiếu bản phụ lục gốc trước khi chốt", "")]
header(ws, "Thông tin", 5)
end = table(ws, ["Mục", "Giá trị", "Ghi chú"], info, [26, 60, 50, 14, 18])

# DanhMuc
rows = [
 ("0001","Chung","—","—","Mẫu khởi tạo bảng tính: header, 00_ThongTin theo ISO 19650, THDL, kiểu ô, nhập tay","Huy","1","0 Nền","Chưa có","Huy dựng một lần, Đức dùng lại"),
 ("0002","Chung","—","—","Mẫu đối chiếu công cụ ngoài: nhập kết quả DCE, spColumn, IDEA…, tính chênh lệch, đánh cờ","Huy","2","2","Chưa có","Dùng cho cổng G3"),
 ("0101","P04","TCVN","TCVN 2737:2023","Tải trọng và tổ hợp","Huy","3","3","Bản nháp (templates/_nhap)",""),
 ("0201","P04","ACI","ASCE 7","Tải trọng và tổ hợp theo ASCE 7","Đức","4","Khi dự án yêu cầu","Chưa có",""),
 ("1101","D01","TCVN","TCVN 5574:2018","Dầm BTCT: uốn, cắt, xoắn, nứt, võng","Huy","1","1","Bản 15 (tag D01-TCVN-b15)","G0 chờ duyệt; G3 sơ bộ (DCE 3 bộ)"),
 ("1201","D01","ACI","ACI 318-19","Beam: flexure, shear, torsion, deflection, crack control","Đức","1","1","Chưa có","Đức làm đầu tiên"),
 ("2101","C01","TCVN","TCVN 5574:2018","Cột, vách: nén uốn xiên (mô hình biến dạng), uốn dọc","Huy","1","1","Bản 5 (tag C01-TCVN-b5)","Huy chốt phương án P1–P3"),
 ("2201","C01","ACI","ACI 318-19","Column, wall: biaxial P-M, slenderness","Đức","2","2","Chưa có",""),
 ("3101","S01","TCVN","TCVN 5574:2018","Sàn: uốn, chọc thủng, võng","Huy","3","3","Chưa có",""),
 ("3201","S01","ACI","ACI 318-19","Slab: flexure, punching shear, deflection","Đức","3","4","Chưa có",""),
 ("4101","M01","TCVN","TCVN 5574:2018, TCVN 9362:2026","Móng đơn, móng băng","Huy","3","4","Chưa có",""),
 ("4201","M01","ACI","ACI 318-19","Isolated, strip footing","Đức","4","4","Chưa có",""),
 ("4102","M02","TCVN","TCVN 5574:2018, TCVN 10304:2025","Đài cọc","Huy","4","4","Chưa có",""),
 ("4202","M02","ACI","ACI 318-19","Pile cap","Đức","4","Sau v2","Chưa có",""),
 ("4103","M03","TCVN","TCVN 10304:2025","Sức chịu tải cọc","Huy","4","4","Chưa có","Mã mới đề xuất"),
 ("5301","K01","AISC","AISC 360-22","Steel member: tension, compression","Đức","3","4","Chưa có",""),
 ("5302","K02","AISC","AISC 360-22","Steel beam: flexure, shear, LTB","Đức","2","3","Chưa có","AISC làm đầu tiên"),
 ("5303","K03","AISC","AISC 360-22","Steel beam-column: combined forces","Đức","3","4","Chưa có",""),
 ("5304","K04","AISC","AISC 360-22","Bolted connection","Đức","4","Sau v2","Chưa có",""),
 ("5305","K05","AISC","AISC 360-22","Welded connection","Đức","4","Sau v2","Chưa có",""),
 ("5306","K06","AISC","AISC 360-22","Base plate, anchor rod","Đức","4","Sau v2","Chưa có",""),
 ("5102","K02","TCVN","TCVN 5575:2024","Dầm thép chịu uốn","—","5","v3","Chưa có","Sau khi bộ AISC ổn định"),
]
ws = wb.create_sheet("DanhMuc")
header(ws, "Danh mục bảng tính", 13)
data = []
for so, ma, tc, tchuan, ten, ng, ut, gd, ban, gc in rows:
    loai = "SH" if so == "0001X" else "CA"
    data.append((len(data)+1, f"XXX-CC1-XX-XX-{loai}-S-{so}_{MOTA[so]}", so, ma, tc, tchuan, ten, ng, ut, gd, "Chưa" if ban == "Chưa có" else "Xem ghi chú", ban, gc))
end = table(ws, ["STT","Tên file mẫu (thư viện)","Số","Mã","Bộ","Tiêu chuẩn, bản","Nội dung","Phụ trách","Ưu tiên","Giai đoạn","Cổng hiện tại","Bản hiện có","Ghi chú"],
            data, [5, 44, 7, 6, 7, 22, 44, 10, 8, 11, 12, 24, 30])
dv = DataValidation(type="list", formula1='"Chưa,G0,G1,G2,G3,G4,G5,Xem ghi chú"', allow_blank=True); ws.add_data_validation(dv); dv.add(f"K6:K{end}")
ws.conditional_formatting.add(f"A6:M{end}", FormulaRule(formula=['$I6="1"'], fill=fill(GLT)))

# QuyTacDatTen
ws = wb.create_sheet("QuyTacDatTen")
header(ws, "Quy tắc đặt tên (ISO 19650)", 5)
q = [
 (1,"Dự án","XXX","Mã dự án theo BEP; XXX khi là file mẫu thư viện","Trường Project của ISO 19650"),
 (2,"Đơn vị thực hiện","CC1","Tổng công ty CC1","Trường Originator"),
 (3,"Phân chia chức năng","XX / ZZ / T1…","Khối, hạng mục; XX = không áp dụng (file mẫu); ZZ = nhiều khối","Trường Functional breakdown"),
 (4,"Phân chia không gian","XX / ZZ / B1, 01…","Tầng; XX = không áp dụng; ZZ = nhiều tầng","Trường Spatial breakdown"),
 (5,"Loại tài liệu","CA / SH","CA = bản tính; SH = bảng danh mục","Trường Form; cần đối chiếu bản phụ lục gốc"),
 (6,"Bộ môn","S","Kết cấu","Trường Discipline"),
 (7,"Số","4 chữ số","Chữ số 1: nhóm (0 chung, 1 dầm, 2 cột vách, 3 sàn, 4 móng cọc, 5 thép). Chữ số 2: bộ (0 chung, 1 TCVN, 2 ACI/ASCE, 3 AISC). Hai số cuối: số thứ tự mã","Ví dụ D01 TCVN = 1101; K02 AISC = 5302"),
 (8,"Mô tả","_<MoTa>","Sau dấu gạch dưới: mô tả ngắn, không dấu, không khoảng trắng, không gạch ngang, viết hoa chữ đầu mỗi từ, tối đa 30 ký tự. Bộ TCVN viết tiếng Việt, ACI/AISC viết tiếng Anh","Không phải trường ISO; chỉ để người đọc nhận ra file"),
 ("—","Trạng thái","S0, S1, S2, S3, S4, A1…, CR","Metadata trong 00_ThongTin, không đưa vào tên","NHÁP = S0; gửi kiểm = S3; phê duyệt = A1"),
 ("—","Lần sửa","P01.01 / P01 / C01","Metadata trong 00_ThongTin, không đưa vào tên","WIP / chia sẻ / phát hành"),
 ("Ví dụ","File mẫu","XXX-CC1-XX-XX-CA-S-1101_DamBTCT.xlsx","Dầm D01 TCVN trong thư viện",""),
 ("Ví dụ","File dự án","DHIA-CC1-T1-ZZ-CA-S-1101_DamBTCT.xlsx","Dầm D01 TCVN, dự án DHIA, khối T1, nhiều tầng","Nhiều file cùng mã trong một dự án: đổi khối/tầng; nếu vẫn trùng thì tăng hai số cuối trong dải của mã"),
]
table(ws, ["Thứ tự","Trường","Giá trị","Ý nghĩa","Ghi chú"], q, [8, 22, 30, 60, 50])

# UngDung
ws = wb.create_sheet("UngDung")
header(ws, "Ứng dụng cần có", 5)
u = [
 ("Bắt buộc","Microsoft Excel 2016 trở lên (Windows)","Tất cả","Không hỗ trợ LibreOffice, Google Sheets"),
 ("Bắt buộc","Git + GitHub Desktop, tài khoản GitHub","Huy, Đức","Đức cần tạo tài khoản"),
 ("Bắt buộc","Python 3.12 (openpyxl) + PowerShell 5.1","Huy, Đức","Chạy ca kiểm, so khác file"),
 ("Nguồn số liệu","ETABS","Tất cả","Xuất bảng nội lực"),
 ("Đối chiếu G3","DCE Pro","Huy","Có bản quyền; chỉ đối chiếu"),
 ("Đối chiếu G3","ETABS — module thiết kế ACI 318-19, AISC 360-22","Đức","Có bản quyền"),
 ("Đối chiếu G3","Ví dụ mẫu đã công bố (AISC Design Examples, ví dụ trong sách ACI)","Đức","Cho K04–K06 và phần ETABS không thiết kế; không có spColumn, IDEA StatiCa"),
 ("Hỗ trợ","Claude Code","Không bắt buộc","Không cần để chạy bảng tính"),
 ("Cần viết","tools/kiem/chay_ca_kiem.ps1 — chạy mọi ca kiểm JSON qua vùng tên","Huy",""),
 ("Cần viết","tools/kiem/so_khac_excel.py — so từng ô giữa 2 bản khi mở PR","Huy","Từ tools/d01/xl_dump.py"),
 ("Cần viết","tools/kiem/kiem_ten_file.py — kiểm tên file và 00_ThongTin","Đức",""),
 ("v3","NET 8 SDK, Visual Studio, Excel-DNA","—","Engine C# để v3 (chốt 15/12/2026)"),
]
table(ws, ["Loại","Ứng dụng","Ai dùng","Ghi chú"], u, [14, 60, 16, 44])

# LoTrinh
ws = wb.create_sheet("LoTrinh")
header(ws, "Lộ trình (chốt 15/12/2026)", 5)
l = [  # chốt 15/12/2026
 ("0 – Nền","2 tuần cuối 12/2026","H-01 sắp xếp repo; mẫu 0001; chay_ca_kiem.ps1","D-01 mục lục tiêu chuẩn; cài công cụ; kiem_ten_file.py","Cài GitHub; chốt quy định đặt tên"),
 ("1","01/2027","1101, 2101: nhập tay, đổi tên sheet, ca kiểm → G2","1201: tài liệu phương pháp G0 → bảng tính G1","Duyệt tuần; duyệt G0"),
 ("2","02/2027","1101, 2101: đối chiếu DCE → G3; mẫu 0002","1201 → G2; 2201 → G0, G1","Chọn dự án back-test"),
 ("3","03/2027","0101 P04; 3101 → G1","2201 → G2; 5302 → G0, G1",""),
 ("4","Quý 2/2027","Back-test → G4, G5; 4101, 4102, 4103","5302 → G2, G3; 5301, 5303; 1201 → G3","Phát hành bản đầu"),
]
table(ws, ["Giai đoạn","Thời gian","Huy (TCVN)","Đức (ACI, AISC)","Nhân"], l, [12, 18, 50, 50, 30])

for w in wb.worksheets:
    w.sheet_view.showGridLines = False
wb.active = 1
wb.save(OUT)
print("ok", OUT)
