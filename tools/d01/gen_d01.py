"""Sinh đặc tả (JSON) cho file Excel B01 dầm. Bộ áp (PowerShell + Excel COM) đọc JSON và dựng file."""
import json, re, sys, datetime

SP = sys.argv[1]
sample = json.load(open(f"{SP}/d01/sample.json", encoding="utf-8"))
ops = []
def op(**k): ops.append(k)

def n2col(n):
    s = ""
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s

# ------------------------------------------------------------------ 00_ThongTin
TT = "00_ThongTin"
op(o="set", sh=TT, a="A5", v="THÔNG TIN BẢNG TÍNH", s="title")
op(o="merge", sh=TT, a="A6:B6"); op(o="merge", sh=TT, a="C6:D6"); op(o="merge", sh=TT, a="E6:H6")
op(o="set", sh=TT, a="A6", v="MỤC", s="th"); op(o="set", sh=TT, a="C6", v="GIÁ TRỊ", s="th"); op(o="set", sh=TT, a="E6", v="NGUỒN / GHI CHÚ", s="th")
op(o="style", sh=TT, a="A6:H6", s="th")
info = [("Mã bảng tính", "B01", "BT_Ma", "Cố định theo mẫu", False, "@"),
        ("Tên bảng tính", "Tính toán dầm bê tông cốt thép", "BT_Ten", "Cố định theo mẫu", False, "@"),
        ("Tiêu chuẩn áp dụng", "TCVN 5574:2018", "BT_TieuChuan", "Cố định theo mẫu", False, "@"),
        ("Rev", 0, "BT_Rev", "Công cụ ghi: 00, tăng 1 mỗi lần mở lại cổng sau khi chốt", False, "00"),
        ("Ngày lập", "=TODAYDATE", "BT_Ngay", "Công cụ ghi khi tạo Rev mới; người lập sửa được trước khi chốt", True, "dd/mm/yyyy"),
        ("Người lập", "=USERNAME", "BT_NguoiLap", "Người nhập; mặc định tên đăng nhập", True, "@"),
        ("Trạng thái", "NHÁP", "BT_TrangThai", "NHÁP / ĐÃ CHỐT / CŨ — công cụ ghi", False, "@"),
        ("Mã dự án", "MAU-001", "DA_Ma", "Đẩy từ 00_HoSoDuAn (bản thử: giá trị mẫu)", False, "@"),
        ("Tên dự án", "DỰ ÁN MẪU (dữ liệu dầm DCE)", "DA_Ten", "Đẩy từ 00_HoSoDuAn (bản thử: giá trị mẫu)", False, "@"),
        ("Phiên bản 00_HoSoDuAn", "", "BT_NguonPhienBan", "Công cụ ghi", False, "@"),
        ("Mã băm đầu vào", "", "BT_NguonMaBam", "Công cụ ghi; lệch thì bảng tính hiện CŨ", False, "@")]
for i, (lab, val, nm, note, inp, nf) in enumerate(info):
    rr = 7 + i
    for a in (f"A{rr}:B{rr}", f"C{rr}:D{rr}", f"E{rr}:H{rr}"): op(o="merge", sh=TT, a=a)
    op(o="set", sh=TT, a=f"A{rr}", v=lab, s="calc"); op(o="set", sh=TT, a=f"C{rr}", v=val, s="in" if inp else "calc", nf=nf)
    op(o="set", sh=TT, a=f"E{rr}", v=note, s="note_b"); op(o="style", sh=TT, a=f"A{rr}:H{rr}", s="border")
    op(o="name", n=nm, ref=f"='{TT}'!$C${rr}")
op(o="merge", sh=TT, a="A19:H20")
op(o="set", sh=TT, a="A19", v="Bản thử: dữ liệu 8 dầm lấy từ file DCE mẫu (09. DCE_Beam_2020.xlsm) để đối chiếu. Ô nền xám nhạt, chữ xanh là ô nhập; ô khác là công thức. Cột biến trung gian ở sheet TinhDam được gom nhóm và thu gọn, bấm dấu + phía trên cột để mở.", s="note_wrap")
for sh, mp in (("00_ThongTin", dict(logo="A1:A3", da="B:D", ngay="E:E", rev="F:F", nguoi="G:H", bar="B3:H3")),
               ("THDL", dict(logo="A1:A3", da="B:D", ngay="E:F", rev="G:G", nguoi="H:J", bar="B3:J3"))):
    op(o="header", sh=sh, **mp)

# ------------------------------------------------------------------ THDL
TH = "THDL"
r = 7
names = {}
MOVED_IN = {"HS_CapBT", "HS_ThepDoc", "HS_ThepDai8", "HS_ThepDai10", "HS_cTren", "HS_cDuoi", "HS_sLop", "HS_NutDH_Tren", "HS_NutNH_Tren",
            "HS_NutDH_Duoi", "HS_NutNH_Duoi", "HS_ToHop_ULS", "HS_ToHop_TT", "HS_ToHop_DH"}
MOVED_VL = {"VL_Rb", "VL_Rbt", "VL_Rbser", "VL_Rbtser", "VL_Eb", "VL_Rs", "VL_Rsc", "VL_Rsw8", "VL_Rsw10", "VL_Es"}
th_rows = {}   # tên → hàng ở THDL (để ghi liên kết ngược sau)
def par(name, label, sym, val, unit, note, inp=True, lst=None, nf=None):
    global r
    op(o="set", sh=TH, a=f"A{r}", v=label, s="calc")
    op(o="set", sh=TH, a=f"B{r}", v=sym, s="calc_c")
    moved = name in MOVED_IN
    if moved:
        th_rows[name] = r
        op(o="style", sh=TH, a=f"C{r}", s="calc_c")
        note = "Nhập ở sheet TinhDam. " + note
    else:
        op(o="set", sh=TH, a=f"C{r}", v=val, s="in" if inp else "calc_c", nf=nf)
    op(o="set", sh=TH, a=f"D{r}", v=unit, s="calc_c")
    op(o="merge", sh=TH, a=f"E{r}:J{r}")
    op(o="set", sh=TH, a=f"E{r}", v=note, s="note_b")
    if lst and not moved: op(o="valid", sh=TH, a=f"C{r}", lst=lst)
    if name and not moved:
        op(o="name", n=name, ref=f"='{TH}'!$C${r}")
        names[name] = r
    r += 1

def section(sh, row, text, last="J"):
    op(o="set", sh=sh, a=f"A{row}", v=text, s="title")

def tablehead(sh, row, heads):
    for i, h in enumerate(heads):
        op(o="set", sh=sh, a=f"{n2col(i+1)}{row}", v=h, s="th")

section(TH, 5, "THAM SỐ CHUNG")
tablehead(TH, 6, ["THAM SỐ", "KÝ HIỆU", "GIÁ TRỊ", "ĐƠN VỊ", "GHI CHÚ / ĐIỀU KHOẢN"])
op(o="merge", sh=TH, a="E6:J6")
par("HS_CapBT", "Cấp bê tông", "B", "B22.5", "—", "Chọn trong bảng tra bê tông. B22.5 là giá trị nội suy (nền vàng nhạt)", lst="=VL_DS_CapBT")
par("HS_ThepDoc", "Thép dọc", "—", "CB400-V", "—", "Bảng 12, 13", lst="=VL_DS_Thep")
par("HS_ThepDai8", "Thép đai đường kính ≤ 8", "—", "CB240-T", "—", "Bảng 14 (như DCE: chọn theo đường kính đai)", lst="=VL_DS_Thep")
par("HS_ThepDai10", "Thép đai đường kính > 8", "—", "CB400-V", "—", "Bảng 14", lst="=VL_DS_Thep")
par("HS_gb1", "Hệ số γb1 (thời hạn tải)", "γb1", 1, "—", "6.1.2.3a: 1,0 có tải ngắn hạn; 0,9 chỉ tải dài hạn", lst="1,0.9")
par("HS_gb3", "Hệ số γb3 (đổ đứng > 1,5 m)", "γb3", 1, "—", "6.1.2.3c: 0,85 khi đổ đứng lớp > 1,5 m", lst="1,0.85")
par("HS_eb2", "Biến dạng giới hạn bê tông nén", "εb2", 0.0035, "—", "6.1.4.2 (bê tông nặng ≤ B60)", nf="0.0000")
par("HS_DoAm", "Độ ẩm môi trường", "—", "> 75%", "—", "Bảng 9, Bảng 11", lst="> 75%,40-75%,< 40%")
par("HS_cTren", "Lớp bê tông bảo vệ thép trên (đến mép đai)", "c", 30, "mm", "10.3.1, Bảng 19")
par("HS_cDuoi", "Lớp bê tông bảo vệ thép dưới (đến mép đai)", "c", 30, "mm", "10.3.1, Bảng 19")
par("HS_sLop", "Khoảng hở giữa hai lớp thép", "s", 30, "mm", "10.3.2")
par("HS_muMin", "Hàm lượng thép kéo tối thiểu", "μmin", 0.1, "%", "10.3.3.1")
par("HS_FS", "Hệ số dư tối thiểu", "FS", 1.05, "—", "Quy ước nội bộ (như DCE)")
par("HS_CachTinhFS", "Cách tính FS", "—", "As", "—", "As: FS = As chọn / As cần. Mu: FS = Mu / M. Cột của cách kia nằm trong nhóm, thu gọn được", lst="As,Mu")
par("HS_kGoi", "Tỷ lệ vùng gối (M âm, Q, T)", "—", 0.25, "L", "Dùng khi lọc nội lực (như DCE)")
par("HS_kNhip", "Tỷ lệ vùng gối (M dương)", "—", 0.125, "L", "Dùng khi lọc nội lực (như DCE)")
par("HS_NutDH_Tren", "Giới hạn nứt dài hạn, thép trên", "acrc,u", 0.3, "mm", "Bảng 17 (0,2 khi hạn chế thấm)")
par("HS_NutNH_Tren", "Giới hạn nứt ngắn hạn, thép trên", "acrc,u", 0.4, "mm", "Bảng 17 (0,3 khi hạn chế thấm)")
par("HS_NutDH_Duoi", "Giới hạn nứt dài hạn, thép dưới", "acrc,u", "", "mm", "Để trống thì lấy như thép trên")
par("HS_NutNH_Duoi", "Giới hạn nứt ngắn hạn, thép dưới", "acrc,u", "", "mm", "Để trống thì lấy như thép trên")
par("HS_VongChia", "Giới hạn võng L/…", "—", 250, "—", "Như DCE (kiểm sơ bộ; võng chính thức lấy từ SAFE/ETABS)")
par("HS_TinhXoan", "Tính xoắn", "—", "Có", "—", "Không thì cột kết luận xoắn ghi —", lst="Có,Không")
par("HS_ToHop_ULS", "Tổ hợp bao tính bền", "—", "EULS", "—", "Sheet BEAM FORCES")
par("HS_ToHop_TT", "Tổ hợp bao TTGH toàn phần", "—", "", "—", "Sheet BEAM FORCES TT")
par("HS_ToHop_DH", "Tổ hợp bao TTGH dài hạn", "—", "", "—", "Sheet BEAM FORCES DH")
par_end = r

# Vật liệu dẫn xuất
r += 1
section(TH, r, "VẬT LIỆU DÙNG TÍNH"); r += 1
tablehead(TH, r, ["ĐẠI LƯỢNG", "KÝ HIỆU", "GIÁ TRỊ", "ĐƠN VỊ", "CÔNG THỨC / ĐIỀU KHOẢN"]); op(o="merge", sh=TH, a=f"E{r}:J{r}"); r += 1
BT0 = 75; TP0 = 99; NB = 16  # bảng tra bê tông A{BT0}.., thép A{TP0}..
bt = lambda c: f"INDEX(${c}${BT0}:${c}${BT0+NB-1},MATCH(HS_CapBT,$A${BT0}:$A${BT0+NB-1},0))"
tp = lambda c, key="HS_ThepDoc": f"INDEX(${c}${TP0}:${c}${TP0+5},MATCH({key},$A${TP0}:$A${TP0+5},0))"
doam = "MATCH(HS_DoAm,{\"> 75%\",\"40-75%\",\"< 40%\"},0)"
mats = [
    ("VL_Rb", "Cường độ chịu nén tính toán", "Rb", f"={bt('B')}*HS_gb1*HS_gb3", "MPa", "Bảng 7 × γb1 × γb3", "0.00"),
    ("VL_Rbt", "Cường độ chịu kéo tính toán", "Rbt", f"={bt('C')}*HS_gb1", "MPa", "Bảng 7 × γb1", "0.000"),
    ("VL_Rbser", "Cường độ chịu nén TTGH2", "Rb,ser", f"={bt('D')}", "MPa", "Bảng 6", "0.00"),
    ("VL_Rbtser", "Cường độ chịu kéo TTGH2", "Rbt,ser", f"={bt('E')}", "MPa", "Bảng 6", "0.000"),
    ("VL_Eb", "Mô đun đàn hồi bê tông", "Eb", f"={bt('F')}*1000", "MPa", "Bảng 10", "0"),
    ("VL_phibcr", "Hệ số từ biến", "φb,cr", f"=INDEX($G${BT0}:$I${BT0+NB-1},MATCH(HS_CapBT,$A${BT0}:$A${BT0+NB-1},0),{doam})", "—", "Bảng 11", "0.00"),
    ("VL_eb1dh", "εb1,red dài hạn (cho võng)", "εb1,red", f"=CHOOSE({doam},0.0024,0.0028,0.0034)", "—", "Bảng 9", "0.0000"),
    ("VL_Rs", "Cường độ chịu kéo thép dọc", "Rs", f"={tp('C')}", "MPa", "Bảng 13", "0"),
    ("VL_Rsc", "Cường độ chịu nén thép dọc", "Rsc", f"=IF(HS_gb1=1,{tp('E')},{tp('D')})", "MPa", "Bảng 13 (γb1 = 1: giá trị trong ngoặc)", "0"),
    ("VL_Rsser", "Cường độ thép dọc TTGH2", "Rs,ser", f"={tp('B')}", "MPa", "Bảng 12", "0"),
    ("VL_Rsw8", "Cường độ thép đai d ≤ 8", "Rsw", f"={tp('F','HS_ThepDai8')}", "MPa", "Bảng 14", "0"),
    ("VL_Rsw10", "Cường độ thép đai d > 8", "Rsw", f"={tp('F','HS_ThepDai10')}", "MPa", "Bảng 14", "0"),
    ("VL_Es", "Mô đun đàn hồi cốt thép", "Es", 200000, "MPa", "6.2.3.3", "0"),
    ("VL_phi2", "Hệ số bề mặt thép (nứt)", "φ2", f"={tp('G')}", "—", "8.2.2.3.1: 0,5 có gân; 0,8 trơn", "0.0"),
    ("VL_esel", "Biến dạng thép khi đạt Rs", "εs,el", "=VL_Rs/VL_Es", "—", "(32)", "0.00000"),
    ("VL_xiR", "Chiều cao tương đối giới hạn vùng nén", "ξR", "=0.8/(1+VL_esel/HS_eb2)", "—", "(31)", "0.0000"),
    ("VL_aR", "Hệ số mô men giới hạn", "αR", "=VL_xiR*(1-0.5*VL_xiR)", "—", "Từ (34) với x = ξR·h0", "0.0000"),
]
for name, label, sym, f, unit, note, nf in mats:
    op(o="set", sh=TH, a=f"A{r}", v=label, s="calc"); op(o="set", sh=TH, a=f"B{r}", v=sym, s="calc_c")
    if name in MOVED_VL:
        th_rows[name] = r; op(o="set", sh=TH, a=f"C{r}", v=f"={name}", s="calc_c", nf=nf); note = "Tính ở sheet TinhDam (VLOOKUP bảng tra bên dưới). " + note
    else:
        op(o="set", sh=TH, a=f"C{r}", v=f, s="calc_c", nf=nf)
        op(o="name", n=name, ref=f"='{TH}'!$C${r}")
    op(o="set", sh=TH, a=f"D{r}", v=unit, s="calc_c")
    op(o="merge", sh=TH, a=f"E{r}:J{r}"); op(o="set", sh=TH, a=f"E{r}", v=note, s="note_b"); r += 1
assert r < BT0 - 2, r

section(TH, BT0 - 2, "BẢNG TRA BÊ TÔNG NẶNG (TCVN 5574:2018)")
tablehead(TH, BT0 - 1, ["CẤP", "Rb (B7)", "Rbt (B7)", "Rb,ser (B6)", "Rbt,ser (B6)", "Eb×10⁻³ (B10)", "φb,cr >75% (B11)", "φb,cr 40-75%", "φb,cr <40%", "GHI CHÚ"])
conc = [("B3.5",2.1,0.26,2.7,0.39,9.5), ("B5",2.8,0.37,3.5,0.55,13.0), ("B7.5",4.5,0.48,5.5,0.70,16.0), ("B10",6.0,0.56,7.5,0.85,19.0),
        ("B12.5",7.5,0.66,9.5,1.00,21.5), ("B15",8.5,0.75,11.0,1.10,24.0), ("B20",11.5,0.90,15.0,1.35,27.5), ("B22.5",None,None,None,None,None),
        ("B25",14.5,1.05,18.5,1.55,30.0), ("B30",17.0,1.15,22.0,1.75,32.5), ("B35",19.5,1.30,25.5,1.95,34.5), ("B40",22.0,1.40,29.0,2.10,36.0),
        ("B45",25.0,1.50,32.0,2.25,37.0), ("B50",27.5,1.60,36.0,2.45,38.0), ("B55",30.0,1.70,39.5,2.60,39.0), ("B60",33.0,1.80,43.0,2.75,39.5)]
phi = {"B10":(2.8,3.9,5.6), "B15":(2.4,3.4,4.8), "B20":(2.0,2.8,4.0), "B25":(1.8,2.5,3.6), "B30":(1.6,2.3,3.2), "B35":(1.5,2.1,3.0),
       "B40":(1.4,1.9,2.8), "B45":(1.3,1.8,2.6), "B50":(1.2,1.6,2.4), "B55":(1.1,1.5,2.2), "B60":(1.0,1.4,2.0)}
for i, c in enumerate(conc):
    rr = BT0 + i
    op(o="set", sh=TH, a=f"A{rr}", v=c[0], s="calc_c")
    if c[1] is None:
        for col in "BCDEFGHI":
            op(o="set", sh=TH, a=f"{col}{rr}", v=f"=AVERAGE({col}{rr-1},{col}{rr+1})", s="interp")
        op(o="set", sh=TH, a=f"A{rr}", v=c[0], s="interp")
        op(o="set", sh=TH, a=f"J{rr}", v="NỘI SUY B20–B25 (không có trong bảng TCVN)", s="interp_note")
    else:
        for j, col in enumerate("BCDEF"):
            op(o="set", sh=TH, a=f"{col}{rr}", v=c[j + 1], s="calc_c")
        p = phi.get(c[0])
        if p is None and c[0] in ("B3.5", "B5", "B7.5"):
            p = phi["B10"]; op(o="set", sh=TH, a=f"J{rr}", v="φb,cr lấy như B10", s="note_b")
        if c[0] == "B12.5":
            for col in "GHI": op(o="set", sh=TH, a=f"{col}{rr}", v=f"=AVERAGE({col}{rr-1},{col}{rr+1})", s="interp")
            op(o="set", sh=TH, a=f"J{rr}", v="φb,cr nội suy B10–B15", s="interp_note")
        else:
            for j, col in enumerate("GHI"): op(o="set", sh=TH, a=f"{col}{rr}", v=p[j], s="calc_c")
op(o="nf", sh=TH, a=f"B{BT0}:E{BT0+NB-1}", nf="0.00"); op(o="nf", sh=TH, a=f"F{BT0}:I{BT0+NB-1}", nf="0.0")
op(o="name", n="VL_DS_CapBT", ref=f"='{TH}'!$A${BT0}:$A${BT0+NB-1}")

section(TH, TP0 - 2, "BẢNG TRA CỐT THÉP THANH")
tablehead(TH, TP0 - 1, ["LOẠI", "Rs,ser (B12)", "Rs (B13)", "Rsc dài hạn", "Rsc ngắn hạn", "Rsw (B14)", "φ2", "TIÊU CHUẨN"])
steel = [("CB240-T",240,210,210,210,170,0.8,"TCVN 1651-1:2008"), ("CB300-T",300,260,260,260,210,0.8,"TCVN 1651-1:2008"),
         ("CB300-V",300,260,260,260,210,0.5,"TCVN 1651-2:2018"), ("CB400-V",400,350,350,350,280,0.5,"TCVN 1651-2:2018"),
         ("CB500-V",500,435,435,400,300,0.5,"TCVN 1651-2:2018"), ("CB600-V",600,520,470,400,"—",0.5,"TCVN 1651-2:2018")]
for i, s in enumerate(steel):
    for j, col in enumerate("ABCDEFGH"):
        op(o="set", sh=TH, a=f"{col}{TP0+i}", v=s[j], s="calc_c")
op(o="name", n="VL_DS_Thep", ref=f"='{TH}'!$A${TP0}:$A${TP0+5}")
ops_th_widths = {"A": 44, "B": 10, "C": 12, "D": 11, "E": 11, "F": 11, "G": 11, "H": 11, "I": 11, "J": 30}

# ------------------------------------------------------------------ BEAM FORCES (3 sheets)
BFH = ["Story", "Beam", "CaseCombo", "Station", "P", "V2", "V3", "T", "M2", "M3"]
for sh in ("BEAM FORCES", "BEAM FORCES TT", "BEAM FORCES DH"):
    op(o="block", sh=sh, a="A1", rows=[BFH], s="th")
op(o="block", sh="BEAM FORCES", a="A2", rows=sample["bf"])
op(o="block", sh="FRAME SECTION PROPERTIES", a="A1", rows=sample["fsp"][:1], s="th")
op(o="block", sh="FRAME SECTION PROPERTIES", a="A2", rows=sample["fsp"][1:])
op(o="block", sh="FRAME ASSIGNMENTS SUMMARY", a="A1", rows=sample["fas"][:1], s="th")
op(o="block", sh="FRAME ASSIGNMENTS SUMMARY", a="A2", rows=sample["fas"][1:])
for sh in ("BEAM FORCES TT", "BEAM FORCES DH"):
    op(o="set", sh=sh, a="L1", v="File mẫu DCE không có nội lực thô của tổ hợp này (add-in DCE đọc thẳng từ ETABS). Sheet LocNoiLuc đang dùng số đã lọc của DCE.", s="note_b")

# ------------------------------------------------------------------ LocNoiLuc (y chang NoiLuc của DCE)
LN = "LocNoiLuc"
nl = sample["noiluc"]; maxc = 115; NLR = 11
rows = []
for rr in range(1, NLR + 1):
    d = nl.get(str(rr), {})
    rows.append([d.get(n2col(c), "") for c in range(1, maxc + 1)])
op(o="block", sh=LN, a="A1", rows=rows)
# công thức như DCE (cột tiết diện, b, h; tỷ lệ vùng ở hàng 2)
FAS = "'FRAME ASSIGNMENTS SUMMARY'!$B:$E"; FSP = "'FRAME SECTION PROPERTIES'!$A:$E"
for lab, sec, cb, ch in (("A", "B", "C", "D"), ("BG", "BH", "BI", "BJ"), ("CO", "CP", "CQ", "CR")):
    op(o="fill", sh=LN, a=f"{sec}4:{sec}{NLR}", f=f"=VLOOKUP({lab}4,{FAS},4,0)")
    op(o="fill", sh=LN, a=f"{cb}4:{cb}{NLR}", f=f"=VLOOKUP({sec}4,{FSP},5,0)*1000")
    op(o="fill", sh=LN, a=f"{ch}4:{ch}{NLR}", f=f"=VLOOKUP({sec}4,{FSP},4,0)*1000")
for a, f in (("G2", "=HS_kGoi"), ("J2", "=1-G2"), ("P2", "=HS_kNhip"), ("S2", "=1-P2"), ("Y2", "=G2"), ("AC2", "=1-Y2"),
             ("AM2", "=G2"), ("AS2", "=1-AM2"), ("BM2", "=G2"), ("BP2", "=1-BM2"), ("BV2", "=P2"), ("BY2", "=1-BV2"),
             ("CU2", "=HS_kGoi"), ("CX2", "=1-CU2"), ("DD2", "=HS_kNhip"), ("DG2", "=1-DD2")):
    op(o="set", sh=LN, a=a, v=f, s="z_blue", nf="0.000")
for c, w in sample["nl_widths"].items(): op(o="width", sh=LN, col=n2col(int(c)), w=max(w, 4.5))
for c in ("B", "BH", "CP"): op(o="width", sh=LN, col=c, w=10)
for m in sample["nl_merges"]: op(o="merge", sh=LN, a=m)
# màu vùng (DCE: vàng Start, xanh lá Mid, xám End) đổi sang màu CC1: AMBLT / GLT / NEUTLT
zones = [("A", "E", "z_e"), ("F", "H", "z_s"), ("I", "K", "z_m"), ("L", "N", "z_e"), ("O", "Q", "z_s"), ("R", "T", "z_m"), ("U", "W", "z_e"),
         ("X", "AA", "z_s"), ("AB", "AE", "z_m"), ("AF", "AI", "z_e"), ("AJ", "AO", "z_s"), ("AP", "AU", "z_m"), ("AV", "BA", "z_e"),
         ("BG", "CC", "z_e"), ("CO", "DK", "z_e")]
for a, b, st in zones: op(o="style", sh=LN, a=f"{a}1:{b}3", s=st)
op(o="style", sh=LN, a=f"A4:BA{NLR}", s="calc_c"); op(o="style", sh=LN, a=f"BG4:CC{NLR}", s="calc_c"); op(o="style", sh=LN, a=f"CO4:DK{NLR}", s="calc_c")
for a, b in (("F", "BA"), ("BL", "CC"), ("CT", "DK")): op(o="nf", sh=LN, a=f"{a}4:{b}{NLR}", nf="0.0")
loc_cols = ["H", "K", "N", "Q", "T", "W", "Z", "AA", "AD", "AE", "AH", "AI", "AN", "AO", "AT", "AU", "AZ", "BA",
            "BN", "BQ", "BT", "BW", "BZ", "CC", "CV", "CY", "DB", "DE", "DH", "DK"]
for c in loc_cols: op(o="nf", sh=LN, a=f"{c}4:{c}{NLR}", nf="0.00")
for c in ("C", "D", "BI", "BJ", "CQ", "CR"): op(o="nf", sh=LN, a=f"{c}4:{c}{NLR}", nf="0")
for c in ("E", "BK", "CS"): op(o="nf", sh=LN, a=f"{c}4:{c}{NLR}", nf="0.00")
op(o="rowh", sh=LN, row=3, h=16.5)
op(o="set", sh=LN, a=f"A{NLR+2}", v="Số đã lọc lấy từ sheet NoiLuc của file DCE mẫu (8 dầm). Cột tiết diện, b, h và tỷ lệ vùng ở hàng 2 là công thức như DCE. Sau này công cụ C# lọc từ ba sheet BEAM FORCES ghi vào đây, cùng bố cục.", s="note")

# ------------------------------------------------------------------ TinhDam
TD = "TinhDam"; R0 = 18; NR = len(sample["rows"]); R1 = R0 + NR - 1
cols = []   # dict(key, head, unit, f|in, nf, grp, hide, w)
def C(key, head, unit="", f=None, nf="0.00", hide=False, w=8, inp=None, s=None):
    cols.append(dict(key=key, head=head, unit=unit, f=f, nf=nf, hide=hide, w=w, inp=inp, s=s, grp=cur_grp[0]))
cur_grp = [None]
groups = []
def G(title):
    cur_grp[0] = title; groups.append(title)

NL = lambda c: f"VLOOKUP([[lbl]],LocNoiLuc!$A:$DK,{c},0)"
NLT = lambda c: f"VLOOKUP([[lbl]],LocNoiLuc!$BG:$CC,{c},0)"
NLD = lambda c: f"VLOOKUP([[lbl]],LocNoiLuc!$CO:$DK,{c},0)"
POS = 'MATCH([[pos]],{"Start","Mid","End"},0)'
pick = lambda fn, a, b, c: f"CHOOSE({POS},{fn(a)},{fn(b)},{fn(c)})"

# ---- Bố cục cột TinhDam theo DCE: chung → thép trên → thép dưới → đai → xoắn → nứt → võng
G("THÔNG TIN CHUNG")
C("ten", "Tên dầm-nhịp", "", inp="name", nf="@", w=9)
C("lbl", "Nhãn ETABS", "", inp="lbl", nf="@", w=7)
C("pos", "Vị trí", "", inp="pos", nf="@", w=6)
C("b", "b", "mm", f=f"={NL(3)}", nf="0", w=6)
C("h", "h", "mm", f=f"={NL(4)}", nf="0", w=6)
C("L", "L", "m", inp="L", nf="0.00", w=6)
C("key", "Khóa", "", f='=[[ten]]&" | "&[[pos]]', nf="@", hide=True)

def nd(S):
    n = lambda i: f"N([[{S}n{i}]])"; d = lambda i: f"N([[{S}d{i}]])"
    s2 = "+".join(f"{n(i)}*{d(i)}^2" for i in range(1, 6)); s1 = "+".join(f"{n(i)}*{d(i)}" for i in range(1, 6))
    return n, d, s2, s1
for S, head, cov in (("T", "a'", "HS_cTren"), ("B", "a", "HS_cDuoi")):
    n, d, s2, s1 = nd(S)
    num = "+".join(f"{n(i)}*{d(i)}^2*[[{S}_y{i}]]" for i in range(1, 6))
    C(f"{S}_a", head, "mm", f=f"=IF(({s2})=0,{cov}+[[dw]],({num})/({s2}))", nf="0.0", w=6)

def bars(S):
    for i in range(1, 6):
        C(f"{S}n{i}", f"n{i}", "", inp=f"{S}n{i}", nf="0", w=4, hide=i > 3)
        C(f"{S}d{i}", f"d{i}", "mm", inp=f"{S}d{i}", nf="0", w=4, hide=i > 3)

def side_calc(S, cov):
    n, d, s2, s1 = nd(S)
    C(f"{S}_y1", "y1", "mm", f=f"={cov}+[[dw]]+{d(1)}/2", nf="0.0", hide=True)
    for i in range(2, 6):
        C(f"{S}_y{i}", f"y{i}", "mm", f=f"=[[{S}_y{i-1}]]+({d(i-1)}+{d(i)})/2+HS_sLop", nf="0.0", hide=True)
    C(f"{S}_A", "As", "mm²", f=f"=[[{S}_As]]*100", nf="0.0", hide=True)
    C(f"{S}_ds", "ds tđ", "mm", f=f"=IF(({s1})=0,0,({s2})/({s1}))", nf="0.00", hide=True)
    C(f"{S}_dmax", "d max", "mm", f=f"=MAX({','.join(d(i) for i in range(1,6))})", nf="0", hide=True)
    lim = "30" if S == "T" else "25"
    C(f"{S}_hk1", "Hở lớp 1", "mm", f=f"=IF({n(1)}>1,([[b]]-2*{cov}-2*[[dw]]-{n(1)}*{d(1)})/({n(1)}-1),\"\")", nf="0", hide=True)
    C(f"{S}_hk2", "Hở lớp 2", "mm", f=f"=IF({n(2)}>1,([[b]]-2*{cov}-2*[[dw]]-{n(2)}*{d(2)})/({n(2)}-1),\"\")", nf="0", hide=True)
    C(f"{S}_ct", "Cấu tạo", "", f=(f"=IF(AND(OR([[{S}_hk1]]=\"\",[[{S}_hk1]]>=MAX({lim},{d(1)})),OR([[{S}_hk2]]=\"\",[[{S}_hk2]]>=MAX({lim},{d(2)})),"
                                    f"OR([[b]]<=150,{n(1)}>=2),{cov}>=MAX(10,[[{S}_dmax]])),\"OK\",\"Not OK\")"), nf="@", s="kt", hide=True)

def layer(P, title, Mraw, Mf, t, c, cov):
    G(title)
    C(Mraw, "M (có dấu)", "kN·m", f=Mf, hide=True)
    C(f"{P}_M", "M", "kN·m", f=f"=ABS([[{Mraw}]])", w=6)
    x1c = f"MIN([[{P}_x1]],VL_xiR*[[{P}_h0]])"; x0c = f"MIN([[{P}_x0]],VL_xiR*[[{P}_h0]])"
    # TCVN 5574:2018: x > 0 → (34), (35) với x ≤ ξR·h0 (8.1.2.3.5); x ≤ 0 (thép nén đủ/thừa) → (39), a' thay bằng x0/2 khi x0 < 2a' (8.1.2.3.6)
    C(f"{P}_Mu", "Mu", "kN·m", f=(f"=IF([[{P}_x1]]>0,VL_Rb*[[b]]*{x1c}*([[{P}_h0]]-0.5*{x1c})+VL_Rsc*[[{c}_A]]*([[{P}_h0]]-[[{c}_a]]),"
                                     f"IF([[{P}_x0]]<2*[[{c}_a]],VL_Rs*[[{t}_A]]*([[{P}_h0]]-[[{P}_x0]]/2),VL_Rs*[[{t}_A]]*([[{P}_h0]]-[[{c}_a]])))/1E6"), w=6)
    C(f"{P}_h0", "h0", "mm", f=f"=[[h]]-[[{t}_a]]", nf="0.0", hide=True)
    C(f"{P}_am", "αm", "", f=f"=[[{P}_M]]*1E6/(VL_Rb*[[b]]*[[{P}_h0]]^2)", nf="0.0000", hide=True)
    C(f"{P}_TH", "TH", "", f=f"=IF([[{P}_am]]<=VL_aR,\"ĐƠN\",\"KÉP\")", nf="@", hide=True)
    C(f"{P}_xi", "ξ", "", f=f"=IF([[{P}_TH]]=\"ĐƠN\",1-SQRT(1-2*[[{P}_am]]),VL_xiR)", nf="0.0000", hide=True)
    C(f"{P}_Aspyc_", "A's yc", "mm²", f=f"=IF([[{P}_TH]]=\"ĐƠN\",0,([[{P}_M]]*1E6-VL_aR*VL_Rb*[[b]]*[[{P}_h0]]^2)/(VL_Rsc*([[{P}_h0]]-[[{c}_a]])))", nf="0.0", hide=True)
    C(f"{P}_Asyc_", "As yc", "mm²", f=f"=IF([[{P}_TH]]=\"ĐƠN\",[[{P}_xi]]*VL_Rb*[[b]]*[[{P}_h0]]/VL_Rs,(VL_xiR*VL_Rb*[[b]]*[[{P}_h0]]+VL_Rsc*[[{P}_Aspyc_]])/VL_Rs)", nf="0.0", hide=True)
    C(f"{P}_Asmin", "As min", "mm²", f=f"=HS_muMin/100*[[b]]*[[{P}_h0]]", nf="0.0", hide=True)
    C(f"{P}_x1", "x (kể A's)", "mm", f=f"=(VL_Rs*[[{t}_A]]-VL_Rsc*[[{c}_A]])/(VL_Rb*[[b]])", nf="0.0", hide=True)
    C(f"{P}_x0", "x (bỏ A's)", "mm", f=f"=VL_Rs*[[{t}_A]]/(VL_Rb*[[b]])", nf="0.0", hide=True)
    C(f"{P}_Aspyc", "A's yc", "cm²", f=f"=[[{P}_Aspyc_]]/100", w=6)
    C(f"{P}_Asyc", "As yc", "cm²", f=f"=MAX([[{P}_Asyc_]],[[{P}_Asmin]])/100", w=6)
    bars(t)
    n, d, s2, s1 = nd(t)
    C(f"{t}_As", "As chọn", "cm²", f=f"=PI()/4*({s2})/100", w=6)
    side_calc(t, cov)
    C(f"{P}_FSAs", "FS (As)", "", f=f"=IF([[{P}_Asyc]]=0,\"\",[[{t}_As]]/[[{P}_Asyc]])", hide=True)
    C(f"{P}_FSMu", "FS (Mu)", "", f=f"=IF([[{P}_M]]=0,\"\",[[{P}_Mu]]/[[{P}_M]])", hide=True)
    C(f"{P}_mu", "μ", "%", f=f"=[[{t}_A]]/([[b]]*[[{P}_h0]])*100", w=5)
    C(f"{P}_FS", "FS", "", f=f"=IF(HS_CachTinhFS=\"As\",[[{P}_FSAs]],[[{P}_FSMu]])", w=5, s="fs")
    C(f"{P}_KT", "Kết luận", "", f=(f"=IF(AND([[{P}_M]]<=[[{P}_Mu]],[[{P}_mu]]>=HS_muMin,[[{t}_ct]]=\"OK\"),"
                                       f"IF(N([[{P}_FS]])>=HS_FS,\"OK\",\"OK, FS thấp\"),\"Not OK\")"), nf="@", w=9, s="kt")

layer("UA", "THÉP LỚP TRÊN (M âm)", "Mam", f"={pick(NL,6,9,12)}", "T", "B", "HS_cTren")
layer("UD", "THÉP LỚP DƯỚI (M dương)", "Mdu", f"={pick(NL,15,18,21)}", "B", "T", "HS_cDuoi")

G("THÉP ĐAI")
C("Q", "Q", "kN", f=f"=ABS({pick(NL,24,28,32)})", w=7)
C("nw", "n", "", inp="nw", nf="0", w=4)
C("dw", "Đk", "mm", inp="dw", nf="0", w=4)
C("sw", "Sw", "mm", inp="sw", nf="0", w=5)
C("Rsw", "Rsw", "MPa", f="=IF([[dw]]<=8,VL_Rsw8,VL_Rsw10)", nf="0", w=5)
C("Esw", "Es", "MPa", f="=VL_Es", nf="0", w=7)
C("aQ", "a0", "mm", f=f"={pick(NL,27,31,35)}*1000", nf="0", w=5)
C("h0Q", "h0", "mm", f="=[[h]]-HS_cTren-[[dw]]/2", nf="0.0", hide=True)   # quan điểm DCE (anh Huy chốt 30/11/2026): h0 = h − c − dđai/2
C("Asw", "Asw", "mm²", f="=[[nw]]*PI()*[[dw]]^2/4", nf="0.0", hide=True)
C("qsw", "qsw", "N/mm", f="=[[Rsw]]*[[Asw]]/[[sw]]", nf="0.0", hide=True)
C("qswmin", "qsw min", "N/mm", f="=0.25*VL_Rbt*[[b]]", nf="0.0", hide=True)
C("kb", "kb", "", f="=IF([[aQ]]<2.5*[[h0Q]],IF([[aQ]]<=0,1E9,2.5/([[aQ]]/[[h0Q]])),1)", nf="0.000", hide=True)
C("ksw", "ksw", "", f="=IF([[aQ]]<[[h0Q]],MAX([[aQ]]/[[h0Q]],0.75),1)", nf="0.000", hide=True)
C("Qsw1", "Qsw1", "kN", f="=IF([[qsw]]>=[[qswmin]],[[ksw]]*[[qsw]]*[[h0Q]],0)/1000", nf="0.0", hide=True)
C("qswyc", "qsw yc", "N/mm", f="=IF([[Q]]<=[[Qb1]],0,MAX(([[Q]]-[[Qb1]])*1000/([[ksw]]*[[h0Q]]),[[qswmin]]))", nf="0.0", hide=True)
C("swyc", "s tính", "mm", f="=IF([[qswyc]]=0,\"\",[[Rsw]]*[[Asw]]/[[qswyc]])", nf="0", hide=True)
C("swct", "s cấu tạo", "mm", f="=IF([[Q]]>[[Qb1]],MIN(0.5*[[h0Q]],300),MIN(0.75*[[h0Q]],500))", nf="0", hide=True)
C("swnen", "s giữ A's", "mm", f="=IF(MAX([[UA_Aspyc]],[[UD_Aspyc]])>0,MIN(15*MIN([[T_dmax]],[[B_dmax]]),500),\"\")", nf="0", hide=True)
C("FSQ", "FS", "", f="=IF([[Q]]=0,\"\",[[Qu]]/[[Q]])", hide=True)
C("Qbtmax", "[Qmax]", "kN", f="=0.3*VL_Rb*[[b]]*[[h0Q]]/1000", nf="0.0", w=6)
C("swmax", "[Sw.max]", "mm", f="=IF([[Q]]=0,\"\",VL_Rbt*[[b]]*[[h0Q]]^2/([[Q]]*1000))", nf="0", w=6)
C("Qb1", "[Qbt]", "kN", f="=MIN([[kb]]*0.5*VL_Rbt*[[b]]*[[h0Q]],2.5*VL_Rbt*[[b]]*[[h0Q]])/1000", nf="0.0", w=6)
C("swcp", "[Sw]", "mm", f="=MIN([[swmax]],[[swyc]],[[swct]],[[swnen]])", nf="0", w=5)
C("Qu", "[Q]", "kN", f="=[[Qb1]]+[[Qsw1]]", nf="0.0", w=6)
C("KTQ", "Check", "", f="=IF(AND([[Q]]<=[[Qbtmax]],[[Q]]<=[[Qu]],[[sw]]<=[[swcp]],[[dw]]>=6),\"OK\",\"Not OK\")", nf="@", w=9, s="kt")

G("XOẮN")
C("T", "T", "kN·m", f=f"=ABS({pick(NL,36,42,48)})", w=6)
C("MT", "M cùng T", "kN·m", f=f"={pick(NL,37,43,49)}", w=6)
C("QT", "Q cùng T", "kN", f=f"=ABS({pick(NL,38,44,50)})", w=6)
C("Tbt", "0,1Rb·b²h", "kN·m", f="=0.1*VL_Rb*MIN([[b]],[[h]])^2*MAX([[b]],[[h]])/1E6", nf="0.00", hide=True)
C("qsw1", "qsw1", "N/mm", f="=[[Rsw]]*PI()*[[dw]]^2/4/[[sw]]", nf="0.0", hide=True)
C("As1a", "As1 sơ đồ 1", "mm²", f="=IF([[MT]]<0,[[T_A]],[[B_A]])", nf="0.0", hide=True)
C("As1b", "As1 sơ đồ 2", "mm²", f="=PI()/4*(N([[Td1]])^2+N([[Bd1]])^2)", nf="0.0", hide=True)
C("MuT", "Mu", "kN·m", f="=IF([[MT]]<0,[[UA_Mu]],[[UD_Mu]])", nf="0.00", hide=True)
C("TQbt", "T bê tông + Q", "kN·m", f="=[[Tbt]]*MAX(0,1-[[QT]]/[[Qbtmax]])", nf="0.00", hide=True)
C("aT", "a0 (T)", "mm", f=f"={pick(NL,41,47,53)}*1000", nf="0", hide=True)
C("kbT", "kb (T)", "", f="=IF([[aT]]<2.5*[[h0Q]],IF([[aT]]<=0,1E9,2.5/([[aT]]/[[h0Q]])),1)", nf="0.000", hide=True)
C("kswT", "ksw (T)", "", f="=IF([[aT]]<[[h0Q]],MAX([[aT]]/[[h0Q]],0.75),1)", nf="0.000", hide=True)
C("Q0T", "Q0 tại T", "kN", f=("=(MIN([[kbT]]*0.5*VL_Rbt*[[b]]*[[h0Q]],2.5*VL_Rbt*[[b]]*[[h0Q]])"
                             "+IF([[qsw]]>=[[qswmin]],[[kswT]]*[[qsw]]*[[h0Q]],0))/1000"), nf="0.0", hide=True)
def tors(k, head, Z1, Z2, As1):
    d = f"{Z1}/(2*{Z2}+{Z1})"; rr_ = f"[[qsw1]]*{Z1}/(VL_Rs*[[{As1}]])"
    q = f"IF({rr_}>1.5,1.5*VL_Rs*[[{As1}]]/{Z1},[[qsw1]])"; A = f"IF({rr_}<0.5,[[qsw1]]*{Z1}/(0.5*VL_Rs),[[{As1}]])"
    C(k, head, "kN·m", f=f"=({q}*{d}*{Z1}*{Z2}+0.5*VL_Rs*{A}*{Z2})/1E6", nf="0.00", w=6)
tors("T1", "[T1]", "[[b]]", "[[h]]", "As1a"); tors("T2", "[T2]", "[[h]]", "[[b]]", "As1b")
C("Tm", "[Tm]", "kN·m", f="=[[T1]]*SQRT(MAX(0,1-(ABS([[MT]])/[[MuT]])^2))", nf="0.00", w=6)
# Q0 cho (115) tính tại điểm có T lớn nhất (a0 của dòng T trong LocNoiLuc), như DCE
C("TQ", "[TQ]", "kN·m", f="=[[T2]]*MAX(0,1-[[QT]]/[[Q0T]])", nf="0.00", w=6)
C("KTT", "Check", "", f="=IF(HS_TinhXoan<>\"Có\",\"—\",IF(AND([[T]]<=[[Tbt]],[[T]]<=[[Tm]],[[T]]<=[[TQ]],[[T]]<=[[TQbt]]),\"OK\",\"Not OK\"))", nf="@", w=9, s="kt")

def crack(P, title, Mdh, Mtp, Mdhf, Mtpf, t, c, limdh, limnh):
    G(title)
    C(Mtp, "M TP (có dấu)", "kN·m", f=Mtpf, hide=True)
    C(Mdh, "M DH (có dấu)", "kN·m", f=Mdhf, hide=True)
    C(f"{P}_Mdh", "Mdh", "kN·m", f=f"=ABS([[{Mdh}]])", w=6)
    C(f"{P}_Mtp", "Mtp", "kN·m", f=f"=ABS([[{Mtp}]])", w=6)
    C(f"{P}_al", "α", "", f="=VL_Es/VL_Eb", nf="0.000", hide=True)
    C(f"{P}_Ared", "Ared", "mm²", f=f"=[[b]]*[[h]]+[[{P}_al]]*([[{t}_A]]+[[{c}_A]])", nf="0", hide=True)
    C(f"{P}_Sred", "St,red", "mm³", f=f"=[[b]]*[[h]]^2/2+[[{P}_al]]*[[{t}_A]]*[[{t}_a]]+[[{P}_al]]*[[{c}_A]]*([[h]]-[[{c}_a]])", nf="0", hide=True)
    C(f"{P}_yt", "yt", "mm", f=f"=[[{P}_Sred]]/[[{P}_Ared]]", nf="0.0", hide=True)
    C(f"{P}_I", "I", "mm⁴", f=f"=[[b]]*[[h]]^3/12+[[b]]*[[h]]*([[{P}_yt]]-[[h]]/2)^2", nf="0", hide=True)
    C(f"{P}_Ired", "Ired", "mm⁴", f=f"=[[{P}_I]]+[[{P}_al]]*[[{t}_A]]*([[{P}_yt]]-[[{t}_a]])^2+[[{P}_al]]*[[{c}_A]]*([[h]]-[[{c}_a]]-[[{P}_yt]])^2", nf="0", hide=True)
    C(f"{P}_Wpl", "Wpl", "mm³", f=f"=1.3*[[{P}_Ired]]/[[{P}_yt]]", nf="0", hide=True)
    C(f"{P}_Mcrc", "Mcrc", "kN·m", f=f"=VL_Rbtser*[[{P}_Wpl]]/1E6", hide=True)
    C(f"{P}_h0", "h0", "mm", f=f"=[[h]]-[[{t}_a]]", nf="0.0", hide=True)
    C(f"{P}_als", "αs1", "", f="=VL_Es/(VL_Rbser/0.0015)", nf="0.000", hide=True)
    C(f"{P}_mu", "μs", "", f=f"=[[{t}_A]]/([[b]]*[[{P}_h0]])", nf="0.00000", hide=True)
    C(f"{P}_mup", "μ's", "", f=f"=[[{c}_A]]/([[b]]*[[{P}_h0]])", nf="0.00000", hide=True)
    s_ = f"(([[{P}_mu]]+[[{P}_mup]])*[[{P}_als]])"
    C(f"{P}_xm", "xm", "mm", f=f"=[[{P}_h0]]*(SQRT({s_}^2+2*[[{P}_als]]*([[{P}_mu]]+[[{P}_mup]]*[[{c}_a]]/[[{P}_h0]]))-{s_})", nf="0.0", hide=True)
    C(f"{P}_Icr", "Icr", "mm⁴", f=f"=[[b]]*[[{P}_xm]]^3/3+[[{P}_als]]*[[{t}_A]]*([[{P}_h0]]-[[{P}_xm]])^2+[[{P}_als]]*[[{c}_A]]*([[{P}_xm]]-[[{c}_a]])^2", nf="0", hide=True)
    for k, M in (("dh", "Mdh"), ("tp", "Mtp")):
        C(f"{P}_s{k}", f"σs {k.upper()}", "MPa", f=f"=MIN([[{P}_{M}]]*1E6*([[{P}_h0]]-[[{P}_xm]])/[[{P}_Icr]]*[[{P}_als]],VL_Rsser)", nf="0.0", hide=True)
        C(f"{P}_psi{k}", f"ψs {k.upper()}", "", f=f"=IF([[{P}_{M}]]=0,0,1-0.8*[[{P}_Mcrc]]/[[{P}_{M}]])", nf="0.000", hide=True)
    C(f"{P}_xt", "xt", "mm", f=f"=MIN(MAX([[{P}_yt]],2*[[{t}_a]]),0.5*[[h]])", nf="0.0", hide=True)
    C(f"{P}_Ls", "Ls", "mm", f=f"=MIN(MAX(0.5*[[b]]*[[{P}_xt]]/[[{t}_A]]*[[{t}_ds]],10*[[{t}_ds]],100),40*[[{t}_ds]],400)", nf="0.0", hide=True)
    a = lambda phi1, k, M: f"IF([[{P}_{M}]]<=[[{P}_Mcrc]],0,{phi1}*VL_phi2*[[{P}_psi{k}]]*[[{P}_s{k}]]/VL_Es*[[{P}_Ls]])"
    C(f"{P}_a1", "acrc,1", "mm", f=f"={a(1.4,'dh','Mdh')}", nf="0.000", hide=True)
    C(f"{P}_a2", "acrc,2", "mm", f=f"={a(1,'tp','Mtp')}", nf="0.000", hide=True)
    C(f"{P}_a3", "acrc,3", "mm", f=f"={a(1,'dh','Mdh')}", nf="0.000", hide=True)
    C(f"{P}_udh", "[DH]", "mm", f=f"={limdh}", nf="0.00", hide=True)
    C(f"{P}_unh", "[NH]", "mm", f=f"={limnh}", nf="0.00", hide=True)
    C(f"{P}_adh", "acrc1 (DH)", "mm", f=f"=IFERROR([[{P}_a1]],\"\")", nf="0.000", w=6)
    C(f"{P}_anh", "acrc2 (NH)", "mm", f=f"=IFERROR([[{P}_a1]]+[[{P}_a2]]-[[{P}_a3]],\"\")", nf="0.000", w=6)
    C(f"{P}_KT", "Check", "", f=f"=IFERROR(IF(AND([[{P}_adh]]<=[[{P}_udh]],[[{P}_anh]]<=[[{P}_unh]]),\"OK\",\"Not OK\"),\"KIỂM LẠI\")", nf="@", w=9, s="kt")

crack("NT", "NỨT LỚP TRÊN", "Mdh_am", "Mtp_am", f"={pick(NLD,6,9,12)}", f"={pick(NLT,6,9,12)}", "T", "B", "HS_NutDH_Tren", "HS_NutNH_Tren")
crack("ND", "NỨT LỚP DƯỚI", "Mdh_du", "Mtp_du", f"={pick(NLD,15,18,21)}", f"={pick(NLT,15,18,21)}", "B", "T",
      "IF(HS_NutDH_Duoi=\"\",HS_NutDH_Tren,HS_NutDH_Duoi)", "IF(HS_NutNH_Duoi=\"\",HS_NutNH_Tren,HS_NutNH_Duoi)")

G("VÕNG (như DCE, kiểm sơ bộ)")
C("MA", "MA (TP)", "kN·m", f=f"=ABS({NLT(6)})", hide=True)
C("MB", "MB (TP)", "kN·m", f=f"=ABS({NLT(12)})", hide=True)
C("MC", "MC (TP)", "kN·m", f=f"=ABS({NLT(18)})", hide=True)
def curv(k, M, eb1):
    C(f"V_Ebr{k}", f"Eb,red {k}", "MPa", f=f"=VL_Rbser/{eb1}", nf="0", hide=True)
    C(f"V_psi{k}", f"ψs {k}", "", f=f"=IF([[{M}]]=0,1,1-0.8*[[ND_Mcrc]]/[[{M}]])", nf="0.000", hide=True)
    a1 = f"(VL_Es/[[V_Ebr{k}]])"; a2 = f"({a1}/[[V_psi{k}]])"
    s_ = f"([[ND_mu]]*{a2}+[[ND_mup]]*{a1})"
    C(f"V_xm{k}", f"xm {k}", "mm", f=f"=[[ND_h0]]*(SQRT({s_}^2+2*([[ND_mu]]*{a2}+[[ND_mup]]*{a1}*[[T_a]]/[[ND_h0]]))-{s_})", nf="0.0", hide=True)
    C(f"V_k{k}", f"(1/r) {k}", "1/mm", f=(f"=[[{M}]]*1E6/([[V_Ebr{k}]]*([[b]]*[[V_xm{k}]]^3/3+{a2}*[[B_A]]*([[ND_h0]]-[[V_xm{k}]])^2"
                                          f"+{a1}*[[T_A]]*([[V_xm{k}]]-[[T_a]])^2))"), nf="0.000E+00", hide=True)
C("V_Mtp", "M TP", "kN·m", f="=ABS([[Mtp_du]])", hide=True)
C("V_Mdh", "M DH", "kN·m", f="=ABS([[Mdh_du]])", hide=True)
curv("1", "V_Mtp", "0.0015"); curv("2", "V_Mdh", "0.0015"); curv("3", "V_Mdh", "VL_eb1dh")
C("V_k0", "(1/r) không nứt", "1/mm", f="=([[V_Mtp]]-[[V_Mdh]])*1E6/(0.85*VL_Eb*[[ND_Ired]])+[[V_Mdh]]*1E6/(VL_Eb/(1+VL_phibcr)*[[ND_Ired]])", nf="0.000E+00", hide=True)
C("V_k", "(1/r)", "1/mm", f="=IF([[V_Mtp]]<=[[ND_Mcrc]],[[V_k0]],[[V_k1]]-[[V_k2]]+[[V_k3]])", nf="0.000E+00", hide=True)
C("V_beta", "β", "", f="=IF([[MC]]=0,0,([[MA]]+[[MB]])/[[MC]])", nf="0.000", hide=True)
C("V_S", "S", "", f="=0.104*(1-[[V_beta]]/10)", nf="0.0000", hide=True)
C("V_f", "f", "mm", f="=IFERROR([[V_S]]*([[L]]*1000)^2*[[V_k]],\"\")", nf="0.00", w=6)
C("V_fu", "[f]", "mm", f="=[[L]]*1000/HS_VongChia", nf="0.0", w=6)
C("V_KT", "Check", "", f="=IFERROR(IF([[V_f]]<=[[V_fu]],\"OK\",\"Not OK\"),\"KIỂM LẠI\")", nf="@", w=9, s="kt")


# Gán cột
keycol = {}
for i, c in enumerate(cols, 1): c["col"] = n2col(i); keycol[c["key"]] = c["col"]
def sub(f):
    def rep(m):
        k = m.group(1)
        if k not in keycol: raise KeyError(k)
        return f"{keycol[k]}{R0}"
    return re.sub(r"\[\[([A-Za-z0-9_]+)\]\]", rep, f)

# Hàng nhóm (5), tiêu đề (6), đơn vị (7)
spans = []
for c in cols:
    g = c["grp"].strip()
    if spans and spans[-1][0] == g: spans[-1][2] = c["col"]
    else: spans.append([g, c["col"], c["col"]])
for g, a, b in spans:
    op(o="merge", sh=TD, a=f"{a}{R0-3}:{b}{R0-3}"); op(o="set", sh=TD, a=f"{a}{R0-3}", v=g, s="grp")
for c in cols:
    op(o="set", sh=TD, a=f"{c['col']}{R0-2}", v=c["head"], s="th")
    op(o="set", sh=TD, a=f"{c['col']}{R0-1}", v=c["unit"], s="unit")
    op(o="width", sh=TD, col=c["col"], w=c["w"])
    rng = f"{c['col']}{R0}:{c['col']}{R1}"
    if c["inp"]:
        vals = [[row.get(c["inp"], "")] for row in sample["rows"]]
        op(o="block", sh=TD, a=f"{c['col']}{R0}", rows=vals)
        op(o="style", sh=TD, a=rng, s="in")
    else:
        op(o="fill", sh=TD, a=rng, f=sub(c["f"]))
        op(o="style", sh=TD, a=rng, s=c["s"] or "calc_c")
    if c["nf"]: op(o="nf", sh=TD, a=rng, nf=c["nf"])
# ---- khối khai báo vật liệu ở đầu sheet (lấy từ THDL, sửa ở THDL)
vis = [c["col"] for c in cols if not c["hide"]]
op(o="header", sh=TD, logo=f"{vis[0]}1:{vis[1]}3", da=f"{vis[2]}:{vis[5]}", ngay=f"{vis[6]}:{vis[7]}", rev=f"{vis[8]}:{vis[8]}",
   nguoi=f"{vis[9]}:{vis[21]}", bar=f"{vis[2]}3:{vis[21]}3")
CT = f"'{TH}'!$A${BT0}:$I${BT0+NB-1}"; ST = f"'{TH}'!$A${TP0}:$H${TP0+5}"
IN = lambda name, v, lst=None: ("in", v, name, lst)
FX = lambda name, f: ("f", f, name, None)
SH = lambda f: ("f", f, None, None)
blocks = [
    (0, 3, 5, "BÊ TÔNG", [("Cấp độ bền", IN("HS_CapBT", "B22.5", "=VL_DS_CapBT"), "@"),
                          ("Rb (MPa)", FX("VL_Rb", f"=VLOOKUP(HS_CapBT,{CT},2,0)*HS_gb1*HS_gb3"), "0.00"),
                          ("Rbt (MPa)", FX("VL_Rbt", f"=VLOOKUP(HS_CapBT,{CT},3,0)*HS_gb1"), "0.000"),
                          ("Rb,ser (MPa)", FX("VL_Rbser", f"=VLOOKUP(HS_CapBT,{CT},4,0)"), "0.00"),
                          ("Rbt,ser (MPa)", FX("VL_Rbtser", f"=VLOOKUP(HS_CapBT,{CT},5,0)"), "0.000"),
                          ("Eb (MPa)", FX("VL_Eb", f"=VLOOKUP(HS_CapBT,{CT},6,0)*1000"), "0")]),
    (6, 9, 11, "CỐT THÉP", [("Thép dọc", IN("HS_ThepDoc", "CB400-V", "=VL_DS_Thep"), "@"),
                           ("Rs (MPa)", FX("VL_Rs", f"=VLOOKUP(HS_ThepDoc,{ST},3,0)"), "0"),
                           ("Rsc (MPa)", FX("VL_Rsc", f"=IF(HS_gb1=1,VLOOKUP(HS_ThepDoc,{ST},5,0),VLOOKUP(HS_ThepDoc,{ST},4,0))"), "0"),
                           ("Es (MPa)", FX("VL_Es", "=200000"), "0"),
                           ("Thép đai d ≤ 8", IN("HS_ThepDai8", "CB240-T", "=VL_DS_Thep"), "@"),
                           ("Rsw d ≤ 8 (MPa)", FX("VL_Rsw8", f"=VLOOKUP(HS_ThepDai8,{ST},6,0)"), "0"),
                           ("Thép đai d > 8", IN("HS_ThepDai10", "CB400-V", "=VL_DS_Thep"), "@"),
                           ("Rsw d > 8 (MPa)", FX("VL_Rsw10", f"=VLOOKUP(HS_ThepDai10,{ST},6,0)"), "0")]),
    (13, 18, 20, "CẤU TẠO", [("Lớp BTBV thép trên (mm)", IN("HS_cTren", 30), "0"), ("Lớp BTBV thép dưới (mm)", IN("HS_cDuoi", 30), "0"),
                            ("Khoảng hở giữa 2 lớp thép (mm)", IN("HS_sLop", 30), "0"), ("Hệ số γb1 (THDL)", SH("=HS_gb1"), "0.00"),
                            ("Cách tính FS (THDL)", SH('=""&HS_CachTinhFS'), "@"), ("FS tối thiểu (THDL)", SH("=HS_FS"), "0.00")]),
    (22, 27, 29, "NỨT, TỔ HỢP", [("Nứt dài hạn thép trên (mm)", IN("HS_NutDH_Tren", 0.3), "0.00"), ("Nứt ngắn hạn thép trên (mm)", IN("HS_NutNH_Tren", 0.4), "0.00"),
                                ("Nứt dài hạn thép dưới (mm)", IN("HS_NutDH_Duoi", 0.3), "0.00"), ("Nứt ngắn hạn thép dưới (mm)", IN("HS_NutNH_Duoi", 0.4), "0.00"),
                                ("Giới hạn võng L/… (THDL)", SH("=HS_VongChia"), "0"), ("Tổ hợp TTGH I", IN("HS_ToHop_ULS", "EULS"), "@"),
                                ("Tổ hợp TTGH II toàn phần", IN("HS_ToHop_TT", "ESLS"), "@"), ("Tổ hợp TTGH II dài hạn", IN("HS_ToHop_DH", "ESLS_DH"), "@")]),
]
for l0, v0, v1, title, items in blocks:
    op(o="merge", sh=TD, a=f"{vis[l0]}6:{vis[v1]}6"); op(o="set", sh=TD, a=f"{vis[l0]}6", v=title, s="grp")
    for i, (lab, (kind, payload, name, lst), nf) in enumerate(items):
        rr = 7 + i; cell = f"{vis[v0]}{rr}"
        op(o="merge", sh=TD, a=f"{vis[l0]}{rr}:{vis[v0-1]}{rr}"); op(o="set", sh=TD, a=f"{vis[l0]}{rr}", v=lab, s="calc")
        op(o="merge", sh=TD, a=f"{cell}:{vis[v1]}{rr}")
        op(o="set", sh=TD, a=cell, v=payload, s="in" if kind == "in" else "mat", nf=nf)
        op(o="style", sh=TD, a=f"{vis[l0]}{rr}:{vis[v1]}{rr}", s="border")
        if kind == "in": op(o="style", sh=TD, a=f"{cell}:{vis[v1]}{rr}", s="in")
        if lst: op(o="valid", sh=TD, a=cell, lst=lst)
        if name:
            col = re.match(r"[A-Z]+", cell).group(0)
            op(o="name", n=name, ref=f"='{TD}'!${col}${rr}")
            if name in th_rows and name in MOVED_IN:
                op(o="set", sh=TH, a=f"C{th_rows[name]}", v=f"=\"\"&'{TD}'!${col}${rr}" if nf == "@" else f"='{TD}'!${col}${rr}", s="calc_c", nf=None if nf == "@" else nf)
op(o="set", sh=TD, a="A5", v="KHAI BÁO VẬT LIỆU — TCVN 5574:2018   (ô nền xám chữ xanh là ô nhập; Rb, Rbt, Rs… tra từ bảng ở sheet THDL)", s="title")

# nhóm cột ẩn liên tiếp
run = None
for c in cols + [dict(hide=False, col=None)]:
    if c["hide"]:
        run = [run[0], c["col"]] if run else [c["col"], c["col"]]
    elif run:
        op(o="group", sh=TD, cols=f"{run[0]}:{run[1]}"); run = None
# đường phân cách giữa các dầm (sau hàng End)
for i, row in enumerate(sample["rows"]):
    if row["pos"] == "End": op(o="bottomline", sh=TD, a=f"A{R0+i}:{cols[-1]['col']}{R0+i}")
op(o="cf_kt", sh=TD, a=f"A{R0}:{cols[-1]['col']}{R1}")
op(o="cf_fs", sh=TD, a=f"A{R0}:{cols[-1]['col']}{R1}")
op(o="freeze", sh=TD, a=f"{keycol['Mam']}{R0}")

# ------------------------------------------------------------------ TM_Dam (thuyết minh dạng văn bản, như TM_CT_TCVN)
TM = "TM_Dam"
op(o="header", sh=TM, logo="A1:A3", da="B:B", ngay="C:C", rev="D:D", nguoi="E:E", bar="B3:E3")
op(o="name", n="TD_Khoa", ref=f"='{TD}'!${keycol['key']}${R0}:${keycol['key']}${R1}")
op(o="name", n="TD_HangDau", ref=f"='{TD}'!$A${R0}")
op(o="merge", sh=TM, a="A5:E5")
op(o="set", sh=TM, a="A5", v="THUYẾT MINH TÍNH TOÁN DẦM BÊ TÔNG CỐT THÉP — TCVN 5574:2018", s="w_title")
op(o="set", sh=TM, a="A6", v="Chọn dầm-nhịp | vị trí:", s="w_txt")
first_key = f'{sample["rows"][0]["name"]} | {sample["rows"][0]["pos"]}'
op(o="set", sh=TM, a="B6", v=first_key, s="in"); op(o="valid", sh=TM, a="C6", lst="=TD_Khoa")   # áp sau khi chèn cột lề → C6
op(o="name", n="TM_Chon", ref=f"='{TM}'!$B$6")
op(o="set", sh=TM, a="C6", v="=MATCH(TM_Chon,TD_Khoa,0)", s="w_val", nf="0")
op(o="set", sh=TM, a="D6", v="← hàng thứ trong TinhDam", s="w_ref")
op(o="name", n="TM_Idx", ref=f"='{TM}'!$C$6")
V = lambda k: f"INDEX('{TD}'!${keycol[k]}${R0}:${keycol[k]}${R1},TM_Idx)"
Q = '"'
T_ = lambda k, f="0.00": f'TEXT({V(k)},{Q}{f}{Q})'
def bars(S):
    parts = []
    for i in range(1, 6):
        n, d = V(f"{S}n{i}"), V(f"{S}d{i}")
        sep = "" if i == 1 else f'{Q} + {Q}&'
        parts.append(f'IF(N({n})>0,{sep}{n}&{Q}Ø{Q}&{d},{Q}{Q})')
    return "=" + "&".join(parts)
KT = lambda cond: f'=IF({cond},{Q}OK{Q},{Q}Not OK{Q})'
# chỉ số dưới cho ký hiệu trong chữ thuyết minh: "h0" → "h_{0}" (apply_d01.ps1 đặt Subscript)
_SUBS = [("Rbt,ser", 1), ("Rb,ser", 1), ("St,red", 1), ("A's,chọn", 2), ("A's,tt", 2), ("As,chọn", 1), ("As,tt", 1), ("εs,el", 1),
         ("acrc,1", 1), ("acrc,2", 1), ("acrc,3", 1), ("Sw.max", 1), ("Mcrc", 1), ("acrc", 1), ("Ired", 1), ("Ared", 1),
         ("Rbt", 1), ("Rsc", 1), ("Rsw", 1), ("Asw", 1), ("Qmax", 1), ("μmin", 1), ("ksw", 1), ("qsw", 1), ("Qsw", 1), ("Qbt", 1),
         ("Mtp", 1), ("Mdh", 1), ("Wpl", 1), ("εb2", 1), ("γb1", 1), ("γb3", 1), ("A's", 2), ("I's", 2),
         ("Rb", 1), ("Rs", 1), ("Eb", 1), ("Es", 1), ("ξR", 1), ("αR", 1), ("αm", 1), ("As", 1), ("Mu", 1), ("Qu", 1), ("Qb", 1),
         ("a0", 1), ("h0", 1), ("kb", 1), ("Sw", 1), ("T1", 1), ("T2", 1), ("Tm", 1), ("TQ", 1), ("yt", 1), ("Is", 1), ("xm", 1),
         ("σs", 1), ("ψs", 1), ("Ls", 1), ("φ1", 1), ("Ai", 1), ("yi", 1)]
_SUBRE = re.compile(r"(?<![A-Za-z0-9_'À-ɏḀ-ỹ])(" + "|".join(re.escape(t) for t, _ in _SUBS) + r")(?![A-Za-z0-9_À-ɏḀ-ỹ])")
_SUBLEN = dict(_SUBS)
def STD(n):
    """'(34), (35)' → 'TCVN 5574:2018 - CT. 34, 35'; ghi chú không thuộc tiêu chuẩn → ''"""
    if not n or n.startswith("="): return n
    if any(k in n for k in ("Sheet", "Tổ hợp", "≤", "Σ")): return ""
    n = re.sub(r"\s*\(đã[^)]*\)", "", n)
    seg = []
    m = re.match(r"Bảng ([\d, ]+)", n)
    if m: seg.append("Bảng " + m.group(1).strip())
    cts = [x + ("–" + y if y else "") for x, y in re.findall(r"\((\d+)\)(?:–\((\d+)\))?", n)]
    if cts: seg.append("CT. " + ", ".join(cts))
    mucs = re.findall(r"(?<![\d.(])(\d+(?:\.\d+){2,})", n)
    if mucs: seg.append("Mục " + ", ".join(mucs))
    return "TCVN 5574:2018 - " + "; ".join(seg) if seg else ""
def SB(t):
    if not isinstance(t, str) or t.startswith("="): return t
    return _SUBRE.sub(lambda m: m.group(1)[:_SUBLEN[m.group(1)]] + "_{" + m.group(1)[_SUBLEN[m.group(1)]:] + "}", t)
tr = 7
kt_rows = []
def H1(t):
    global tr
    tr += 1; op(o="merge", sh=TM, a=f"A{tr}:E{tr}"); op(o="set", sh=TM, a=f"A{tr}", v=t); op(o="style", sh=TM, a=f"A{tr}:E{tr}", s="w_h1"); tr += 1
def H2(t):
    global tr
    op(o="merge", sh=TM, a=f"A{tr}:E{tr}"); op(o="set", sh=TM, a=f"A{tr}", v=SB(t), s="w_h2"); tr += 1
def H3(t):
    global tr
    op(o="merge", sh=TM, a=f"A{tr}:E{tr}"); op(o="set", sh=TM, a=f"A{tr}", v=SB(t), s="w_h3"); tr += 1
def Tx(f):
    global tr
    op(o="merge", sh=TM, a=f"A{tr}:E{tr}"); op(o="set", sh=TM, a=f"A{tr}", v=f, s="w_note"); tr += 1
def Ln(text, val, unit="", note="", nf="0.00", kt=False):
    """- text = | giá trị | đơn vị | ghi chú (điều khoản hoặc OK/Not OK)"""
    global tr
    op(o="merge", sh=TM, a=f"A{tr}:B{tr}"); op(o="set", sh=TM, a=f"A{tr}", v=SB(f"- {text} ="), s="w_txt")
    op(o="set", sh=TM, a=f"C{tr}", v=val, s="w_kt" if kt else "w_val", nf=nf)
    op(o="set", sh=TM, a=f"D{tr}", v=unit, s="w_unit")
    isf = isinstance(note, str) and note.startswith("=IF(")
    op(o="set", sh=TM, a=f"E{tr}", v=note if isf else STD(note), s="w_kt" if isf else "w_ref")
    if kt or isf: kt_rows.append(tr)
    tr += 1

H1("I. THÔNG SỐ DẦM BÊ TÔNG CỐT THÉP")
H2("a. Vật liệu")
Ln("Bê tông cấp độ bền", '=""&HS_CapBT', "", "Bảng 6, 7", "@")
Ln("Cường độ chịu nén tính toán Rb", "=VL_Rb", "MPa", "Bảng 7 (đã nhân γb1·γb3)")
Ln("Cường độ chịu kéo tính toán Rbt", "=VL_Rbt", "MPa", "Bảng 7 (đã nhân γb1)", "0.000")
Ln("Cường độ chịu nén tiêu chuẩn Rb,ser", "=VL_Rbser", "MPa", "Bảng 6")
Ln("Cường độ chịu kéo tiêu chuẩn Rbt,ser", "=VL_Rbtser", "MPa", "Bảng 6", "0.000")
Ln("Mô đun đàn hồi Eb", "=VL_Eb", "MPa", "Bảng 10", "#,##0")
Ln("Thép dọc", '=""&HS_ThepDoc', "", "Bảng 13", "@")
Ln("Cường độ tính toán Rs / Rsc", f'=VL_Rs&{Q} / {Q}&VL_Rsc', "MPa", "Bảng 13", "@")
Ln("Mô đun đàn hồi Es", "=VL_Es", "MPa", "6.2.3.4", "#,##0")
Ln("Thép đai", f'=IF({V("dw")}<=8,HS_ThepDai8,HS_ThepDai10)', "", "Bảng 13", "@")
Ln("Cường độ tính toán cốt đai Rsw", f"={V('Rsw')}", "MPa", "Bảng 13", "0")
H2("b. Thông số cấu kiện")
Ln("Dầm-nhịp / nhãn ETABS / vị trí", f'={V("ten")}&{Q} / {Q}&{V("lbl")}&{Q} / {Q}&{V("pos")}', "", "", "@")
Ln("Tiết diện b × h", f'={V("b")}&{Q} × {Q}&{V("h")}', "mm", "", "@")
Ln("Nhịp L", f"={V('L')}", "m")
Ln("Lớp bê tông bảo vệ trên / dưới", f'=HS_cTren&{Q} / {Q}&HS_cDuoi', "mm", "", "@")
Ln("Thép lớp trên", bars("T"), "", "", "@")
Ln("Thép lớp dưới", bars("B"), "", "", "@")
Ln("Cốt đai", f'={V("nw")}&{Q} nhánh Ø{Q}&{V("dw")}&{Q} a{Q}&{V("sw")}', "mm", "", "@")
Ln("Trọng tâm thép trên a' / thép dưới a", f'={T_("T_a","0.0")}&{Q} / {Q}&{T_("B_a","0.0")}', "mm", "a = Σ(Ai·yi)/ΣAi", "@")
Ln("Hệ số ξR = 0,8/(1 + εs,el/εb2)", "=VL_xiR", "", "(31), (32)", "0.0000")
Ln("Hệ số αR = ξR·(1 − 0,5ξR)", "=VL_aR", "", "Từ (34)", "0.0000")

H1("II. TÍNH TOÁN CỐT THÉP DỌC")
for P, title, t, c in (("UA", "1. Thép lớp trên — mô men âm (thép trên chịu kéo)", "T", "B"),
                       ("UD", "2. Thép lớp dưới — mô men dương (thép dưới chịu kéo)", "B", "T")):
    H2(title)
    Ln("Mô men tính toán M", f"={V(P+'_M')}", "kN·m", "Sheet LocNoiLuc")
    Ln("Chiều cao làm việc h0 = h − a", f"={V(P+'_h0')}", "mm", "", "0.0")
    Ln("Hệ số αm = M/(Rb·b·h0²)", f"={V(P+'_am')}", "", "(34)", "0.0000")
    Tx(f'=IF({V(P+"_TH")}={Q}ĐƠN{Q},{Q}Nhận xét: αm ≤ αR → tính toán cốt đơn.{Q},{Q}Nhận xét: αm > αR → tính toán cốt kép.{Q})')
    Ln("Hệ số ξ", f"={V(P+'_xi')}", "", "(34), (35)", "0.0000")
    H3("* Cốt thép chịu nén:")
    Ln("Diện tích yêu cầu A's,tt = (M − αR·Rb·b·h0²)/(Rsc·(h0 − a'))", f"={V(P+'_Aspyc')}", "cm²", "(34)")
    Ln("Diện tích đã chọn A's,chọn", f"={V(c+'_As')}", "cm²", KT(f"{V(c+'_As')}>={V(P+'_Aspyc')}"))
    H3("* Cốt thép chịu kéo:")
    Ln("Diện tích yêu cầu As,tt = ξ·Rb·b·h0/Rs ≥ μmin·b·h0", f"={V(P+'_Asyc')}", "cm²", "(35), 10.3.3.1")
    Ln("Diện tích đã chọn As,chọn", f"={V(t+'_As')}", "cm²", KT(f"{V(t+'_As')}>={V(P+'_Asyc')}"))
    Ln("Hàm lượng μ = As/(b·h0)", f"={V(P+'_mu')}", "%", KT(f"{V(P+'_mu')}>=HS_muMin"))
    Ln("Khả năng chịu lực Mu = Rb·b·x·(h0 − 0,5x) + Rsc·A's·(h0 − a')", f"={V(P+'_Mu')}", "kN·m", "(34), (39)")
    Ln("Kiểm tra M ≤ Mu", f"={V(P+'_M')}", "kN·m", KT(f"{V(P+'_Mu')}>={V(P+'_M')}"))
    Ln(f'Hệ số an toàn FS', f"={V(P+'_FS')}", "", "")
    Ln("Kết luận", f"={V(P+'_KT')}", "", "M ≤ Mu; μ ≥ μmin; cấu tạo", "@", kt=True)

H1("III. TÍNH TOÁN CỐT ĐAI CHỊU CẮT")
Ln("Lực cắt tính toán Q", f"={V('Q')}", "kN", "Sheet LocNoiLuc")
Ln("Khoảng cách từ mép gối tới tiết diện a0", f"={V('aQ')}", "mm", "8.1.3.3.1", "0")
Ln("Chiều cao làm việc h0 = h − c − dđai/2", f"={V('h0Q')}", "mm", "", "0.0")
Ln("Dải bê tông chịu nén [Qmax] = 0,3·Rb·b·h0", f"={V('Qbtmax')}", "kN", KT(f"{V('Q')}<={V('Qbtmax')}"), "0.0")
Ln("qsw = Rsw·Asw/sw", f"={V('qsw')}", "N/mm", "(92)", "0.0")
Ln("qsw tối thiểu để kể cốt đai = 0,25·Rbt·b", f"={V('qswmin')}", "N/mm", "8.1.3.3", "0.0")
Ln("Hệ số nhân thêm Qb: kb", f'=IF({V("kb")}>100,{Q}—{Q},{V("kb")})', "", "8.1.3.3.1", "0.000")
Ln("Hệ số nhân thêm Qsw: ksw = max(a0/h0 ; 0,75)", f"={V('ksw')}", "", "8.1.3.3.1", "0.000")
Ln("Bê tông chịu cắt [Qbt] = min(kb·0,5·Rbt·b·h0 ; 2,5·Rbt·b·h0)", f"={V('Qb1')}", "kN", "(94)", "0.0")
Ln("Cốt đai chịu cắt Qsw = ksw·qsw·h0", f"={V('Qsw1')}", "kN", "(95)", "0.0")
Ln("Khả năng chịu cắt [Q] = [Qbt] + Qsw", f"={V('Qu')}", "kN", KT(f"{V('Q')}<={V('Qu')}"), "0.0")
Ln("Bước đai lớn nhất [Sw.max] = Rbt·b·h0²/Q", f"={V('swmax')}", "mm", "(98)", "0")
Ln("Bước đai theo tính toán", f"={V('swyc')}", "mm", "(92)", "0")
Ln("Bước đai theo cấu tạo", f"={V('swct')}", "mm", "10.3.4.3", "0")
Ln("Bước đai cho phép [Sw]", f"={V('swcp')}", "mm", KT(f"{V('sw')}<={V('swcp')}"), "0")
Ln("Kết luận", f"={V('KTQ')}", "", "", "@", kt=True)

H1("IV. TÍNH TOÁN XOẮN")
Ln("Mô men xoắn T", f"={V('T')}", "kN·m", "Sheet LocNoiLuc")
Ln("Mô men uốn / lực cắt cùng dòng với T", f'={T_("MT")}&{Q} / {Q}&{T_("QT")}', "kN·m / kN", "", "@")
Ln("Bê tông giữa các vết nứt 0,1·Rb·b²·h", f"={V('Tbt')}", "kN·m", KT(f"{V('T')}<={V('Tbt')}"))
Ln("[T1] (biên kéo cạnh trên / dưới)", f"={V('T1')}", "kN·m", "(111)–(113)")
Ln("[T2] (biên kéo cạnh bên)", f"={V('T2')}", "kN·m", "(111)–(113)")
Ln("Xoắn cùng uốn [Tm] = T1·√(1 − (M/Mu)²)", f"={V('Tm')}", "kN·m", KT(f"{V('T')}<={V('Tm')}"))
Ln("Khoảng cách từ gối tới tiết diện có T lớn nhất a0", f"={V('aT')}", "mm", "", "0")
Ln("Khả năng chịu cắt tại tiết diện đó Q0", f"={V('Q0T')}", "kN", "(93)", "0.0")
Ln("Xoắn cùng cắt [TQ] = T2·(1 − Q/Q0)", f"={V('TQ')}", "kN·m", KT(f"{V('T')}<={V('TQ')}"))
Ln("Kết luận", f"={V('KTT')}", "", "8.1.4", "@", kt=True)

H1("V. KIỂM TRA BỀ RỘNG VẾT NỨT")
for P, title in (("NT", "1. Thép lớp trên"), ("ND", "2. Thép lớp dưới")):
    H2(title)
    H3("a. Kiểm tra hình thành vết nứt")
    Ln("Mô men do tải toàn phần Mtp", f"={V(P+'_Mtp')}", "kN·m", "Tổ hợp TTGH II toàn phần")
    Ln("Hệ số α = Es/Eb", f"={V(P+'_al')}", "", "", "0.000")
    Ln("Ared = b·h + α·(As + A's)", f"={V(P+'_Ared')}", "mm²", "", "#,##0")
    Ln("St,red = b·h²/2 + α·As·a + α·A's·(h − a')", f"={V(P+'_Sred')}", "mm³", "", "#,##0")
    Ln("yt = St,red/Ared", f"={V(P+'_yt')}", "mm", "", "0.0")
    Ln("Ired = I + α·Is + α·I's", f"={V(P+'_Ired')}", "mm⁴", "", "#,##0")
    Ln("Wpl = 1,3·Ired/yt", f"={V(P+'_Wpl')}", "mm³", "(162)", "#,##0")
    Ln("Mcrc = Rbt,ser·Wpl", f"={V(P+'_Mcrc')}", "kN·m", "(158)")
    Tx(f'=IF({V(P+"_Mtp")}<={V(P+"_Mcrc")},{Q}Kết luận: Mtp ≤ Mcrc → cấu kiện không xuất hiện vết nứt.{Q},{Q}Kết luận: Mtp > Mcrc → cấu kiện xuất hiện vết nứt, tính bề rộng vết nứt.{Q})')
    H3("b. Bề rộng vết nứt")
    Ln("Mô men do tải dài hạn Mdh", f"={V(P+'_Mdh')}", "kN·m", "Tổ hợp TTGH II dài hạn")
    Ln("Chiều cao vùng nén xm", f"={V(P+'_xm')}", "mm", "(169)", "0.0")
    Ln("Ứng suất thép σs dài hạn / toàn phần", f'={T_(P+"_sdh","0.0")}&{Q} / {Q}&{T_(P+"_stp","0.0")}', "MPa", "(167)", "@")
    Ln("Hệ số ψs dài hạn / toàn phần", f'={T_(P+"_psidh","0.000")}&{Q} / {Q}&{T_(P+"_psitp","0.000")}', "", "(176)", "@")
    Ln("Khoảng cách vết nứt Ls", f"={V(P+'_Ls')}", "mm", "(174)", "0.0")
    Ln("acrc,1 (dài hạn, φ1 = 1,4)", f"={V(P+'_a1')}", "mm", "(166)", "0.000")
    Ln("acrc,2 (toàn phần, φ1 = 1,0)", f"={V(P+'_a2')}", "mm", "(166)", "0.000")
    Ln("acrc,3 (dài hạn, φ1 = 1,0)", f"={V(P+'_a3')}", "mm", "(166)", "0.000")
    Ln("Bề rộng vết nứt dài hạn acrc = acrc,1", f"={V(P+'_adh')}", "mm", KT(f"N({V(P+'_adh')})<={V(P+'_udh')}"), "0.000")
    Ln("Bề rộng vết nứt ngắn hạn acrc = acrc,1 + acrc,2 − acrc,3", f"={V(P+'_anh')}", "mm", KT(f"N({V(P+'_anh')})<={V(P+'_unh')}"), "0.000")
    Ln("Giới hạn dài hạn / ngắn hạn", f'={T_(P+"_udh")}&{Q} / {Q}&{T_(P+"_unh")}', "mm", "Bảng 17", "@")
    Ln("Kết luận", f"={V(P+'_KT')}", "", "(155)", "@", kt=True)
tr += 1
op(o="merge", sh=TM, a=f"A{tr}:E{tr+1}")
op(o="set", sh=TM, a=f"A{tr}", v="Mọi giá trị lấy từ sheet TinhDam theo dầm-nhịp chọn ở ô B6. Độ võng kiểm tra trong SAFE/ETABS nên không đưa vào thuyết minh. Add-in C# sau này đổi lần lượt ô TM_Chon theo danh sách TD_Khoa để in thuyết minh cho tất cả dầm hoặc xuất sang Word.", s="note_wrap")
for r_ in kt_rows:
    op(o="cf_kt", sh=TM, a=f"C{r_}"); op(o="cf_kt", sh=TM, a=f"E{r_}")
spec_tm_widths = {"A": 38, "B": 48, "C": 18, "D": 11, "E": 26}
# chỉnh tay của anh Huy trên bản 11: thêm cột lề trái 8,4; cột ghi chú 29,6 (vùng in B:F, lặp hàng 1–7 đặt ở apply)
op(o="insertcol", sh=TM, col="A"); op(o="width", sh=TM, col="A", w=8.4); op(o="width", sh=TM, col="F", w=29.6)

# ------------------------------------------------------------------ TM_Bang (thuyết minh dạng bảng, theo mẫu 09. DCE_Beam_2020-TL1)
TB = "TM_Bang"; BR0 = 18; BR1 = BR0 + NR - 1
W = lambda k: f"'{TD}'!{keycol[k]}{R0}"
ST1 = lambda k: f'=IF({W("pos")}="Start",{W(k)},"")'      # chỉ ghi ở hàng Start như mẫu
def barsr(S):
    parts = []
    for i in range(1, 6):
        n, d = W(f"{S}n{i}"), W(f"{S}d{i}")
        sep = "" if i == 1 else '"+"&'
        parts.append(f'IF(N({n})>0,{sep}{n}&"Ø"&{d},"")')
    return "=" + "&".join(parts)
CKN = (f'=IF(OR({W("NT_KT")}="Not OK",{W("ND_KT")}="Not OK"),"Not OK",'
       f'IF(AND({W("NT_KT")}="OK",{W("ND_KT")}="OK"),"OK","KIỂM LẠI"))')
OKF = lambda k: f'=IF({W(k)}="OK","OK",IF({W(k)}="Not OK","Not OK",{W(k)}))'
bcols = [  # (nhóm, tiêu đề, đơn vị, công thức, nf, rộng, kiểu)
    ("Tên dầm", "", "", ST1("ten"), "@", 10, "b_c"),
    ("Dầm Etabs", "", "", ST1("lbl"), "@", 6.5, "b_c"),
    ("Tiết diện", "b", "mm", ST1("b"), "0", 5, "b_c"),
    ("Tiết diện", "h", "mm", ST1("h"), "0", 5, "b_c"),
    ("Vị trí", "", "", f"={W('pos')}", "@", 6, "b_c"),
    ("Ttct", "a'", "mm", f"={W('T_a')}", "0", 4.5, "b_c"),
    ("Ttct", "a", "mm", f"={W('B_a')}", "0", 4.5, "b_c"),
]
for P, t, g, Mk in (("UA", "T", "Thép lớp trên", "Mam"), ("UD", "B", "Thép lớp dưới", "Mdu")):
    bcols += [(g, "M3", "kN·m", f"={W(Mk)}", "0.0", 6.5, "b_c"),
              (g, "Bố trí", "-", barsr(t), "@", 11, "b_l"),
              (g, "Mu", "kN·m", f"={W(P+'_Mu')}", "0.0", 6, "b_c"),
              (g, "Fs", "-", f"={W(P+'_FS')}", "0.00", 6, "b_c")]
bcols += [("Thép đai", "Q", "kN", f"={W('Q')}", "0.0", 6, "b_c"),
          ("Thép đai", "a0", "mm", f"={W('aQ')}", "0", 5.5, "b_c"),
          ("Thép đai", "n", "-", f"={W('nw')}", "0", 3.5, "b_c"),
          ("Thép đai", "d", "mm", f"={W('dw')}", "0", 4, "b_c"),
          ("Thép đai", "S_pro", "mm", f"={W('sw')}", "0", 5.5, "b_c"),
          ("Thép đai", "S_cal", "mm", f"={W('swcp')}", "0", 5.5, "b_c"),
          ("Thép đai", "[Q]", "kN", f"={W('Qu')}", "0.0", 6, "b_c"),
          ("Thép đai", "Check", "-", OKF('KTQ'), "General", 6, "b_c")]
bcols += [("Xoắn", "T", "kN·m", f"={W('T')}", "0.0", 6, "b_c"),
          ("Xoắn", "M & T", "kN·m", f"={W('MT')}", "0.0", 6.5, "b_c"),
          ("Xoắn", "Q & T", "kN", f"={W('QT')}", "0.0", 6.5, "b_c"),
          ("Xoắn", "[Tm]", "kN·m", f"={W('Tm')}", "0.0", 6, "b_c"),
          ("Xoắn", "[TQ]", "kN·m", f"={W('TQ')}", "0.0", 6, "b_c"),
          ("Xoắn", "Check", "-", OKF('KTT'), "General", 6, "b_c")]
for lay, P, Mdh, Mtp in (("Top", "NT", "Mdh_am", "Mtp_am"), ("Bot", "ND", "Mdh_du", "Mtp_du")):
    bcols += [("Crack Width", f"Mdh ({lay})", "kN·m", f"={W(Mdh)}", "0.0", 6.5, "b_c"),
              ("Crack Width", f"Mtt ({lay})", "kN·m", f"={W(Mtp)}", "0.0", 6.5, "b_c"),
              ("Crack Width", f"acrc1 ({lay})", "mm", f"={W(P+'_adh')}", "0.00", 6, "b_c"),
              ("Crack Width", f"acrc2 ({lay})", "mm", f"={W(P+'_anh')}", "0.00", 6, "b_c")]
bcols += [("Crack Width", "Check", "-", CKN, "General", 6, "b_c")]
blast = n2col(len(bcols)); bcol = lambda i: n2col(i)   # 1-based

op(o="header", sh=TB, logo="A1:B3", da="C:J", ngay="K:N", rev="O:P", nguoi=f"Q:{blast}", bar=f"C3:{blast}3")
W8 = [7.1, 5, 4, 4, 5, 3.6, 3.6, 5.2, 9, 5.2, 4.4, 5.2, 9, 5.2, 4.4, 5, 4.4, 2.8, 3.2, 4.2, 4.2, 5, 6, 4.6, 5.2, 5.2, 4.6, 4.6, 6, 5, 5, 5, 5, 5, 5, 5, 5, 6]
assert len(W8) == len(bcols)
for i in range(1, len(bcols) + 1): op(o="width", sh=TB, col=bcol(i), w=W8[i - 1])

# ---- khối khai báo vật liệu (như hình mẫu), hàng 5–13
op(o="merge", sh=TB, a=f"A5:{blast}5"); op(o="set", sh=TB, a="A5", v="Khai báo vật liệu", s="b_title")
def blk(lab_rng, items, val_rng, r0, title=None, title_rng=None):
    if title:
        op(o="merge", sh=TB, a=f"{title_rng[0]}{r0}:{title_rng[1]}{r0}"); op(o="set", sh=TB, a=f"{title_rng[0]}{r0}", v=title, s="b_lab")
    for i, (lab, f, nf, red) in enumerate(items):
        rr = r0 + i
        op(o="merge", sh=TB, a=f"{lab_rng[0]}{rr}:{lab_rng[1]}{rr}"); op(o="set", sh=TB, a=f"{lab_rng[0]}{rr}", v=SB(lab), s="b_item")
        op(o="merge", sh=TB, a=f"{val_rng[0]}{rr}:{val_rng[1]}{rr}"); op(o="set", sh=TB, a=f"{val_rng[0]}{rr}", v=f, s="b_red" if red else "b_blue", nf=nf)
blk(("B", "D"), [("+ Cấp độ bền:", '=""&HS_CapBT', "@", True), ("+ Rb (MPa) =", "=VL_Rb", "0.00", False), ("+ Rbt (MPa) =", "=VL_Rbt", "0.000", False),
                 ("+ Rb,ser (MPa) =", "=VL_Rbser", "0.00", False), ("+ Eb (MPa) =", "=VL_Eb", "0", False), ("+ Rbt,ser (MPa) =", "=VL_Rbtser", "0.000", False)],
    ("E", "F"), 6, "Bê tông:", ("A", "A"))
blk(("I", "J"), [("+ Nhóm thép:", '=""&HS_ThepDoc', "@", True), ("+ Rs (MPa) =", "=VL_Rs", "0", False), ("+ Rsc (MPa) =", "=VL_Rsc", "0", False),
                 ("+ Es (MPa) =", "=VL_Es", "0", False)], ("K", "L"), 6, "Thép dọc:", ("G", "H"))
blk(("I", "J"), [("+ Nhóm thép d ≤ 8:", '=""&HS_ThepDai8', "@", True), ("+ Rsw (MPa) =", "=VL_Rsw8", "0", False),
                 ("+ Nhóm thép d > 8:", '=""&HS_ThepDai10', "@", True), ("+ Rsw (MPa) =", "=VL_Rsw10", "0", False)], ("K", "L"), 10, "Thép đai:", ("G", "H"))
blk(("M", "R"), [("Chiều dày lớp BTBV thép trên (mm):", "=HS_cTren", "0", True), ("Chiều dày lớp BTBV thép dưới (mm):", "=HS_cDuoi", "0", True),
                 ("Khoảng cách giữa 2 lớp thép (mm):", "=HS_sLop", "0", True)], ("S", "T"), 6)
blk(("V", "AA"), [("Nứt cho phép thép trên – ngắn hạn (mm)", "=HS_NutNH_Tren", "0.00", True),
                  ("Nứt cho phép thép trên – dài hạn (mm)", "=HS_NutDH_Tren", "0.00", True),
                  ("Nứt cho phép thép dưới – ngắn hạn (mm)", "=IF(HS_NutNH_Duoi=\"\",HS_NutNH_Tren,HS_NutNH_Duoi)", "0.00", True),
                  ("Nứt cho phép thép dưới – dài hạn (mm)", "=IF(HS_NutDH_Duoi=\"\",HS_NutDH_Tren,HS_NutDH_Duoi)", "0.00", True),
                  ("Tổ hợp tính toán TTGH I", '=""&HS_ToHop_ULS', "@", True), ("Tổ hợp tính toán TTGH II toàn phần", '=""&HS_ToHop_TT', "@", True),
                  ("Tổ hợp tính toán TTGH II dài hạn", '=""&HS_ToHop_DH', "@", True)], ("AB", blast), 6)
op(o="style", sh=TB, a=f"A5:{blast}13", s="box")

# ---- bảng
spans = []
for i, (g, h_, u, f, nf, w, st) in enumerate(bcols, 1):
    col = bcol(i)
    if spans and spans[-1][0] == g: spans[-1][2] = col
    else: spans.append([g, col, col])
    if h_: op(o="set", sh=TB, a=f"{col}{BR0-2}", v={"S_pro": "S_{pro}", "S_cal": "S_{cal}", "M3": "M_{3}"}.get(h_, SB(h_)), s="th")
    op(o="set", sh=TB, a=f"{col}{BR0-1}", v=u, s="th")
    op(o="fill", sh=TB, a=f"{col}{BR0}:{col}{BR1}", f=f); op(o="style", sh=TB, a=f"{col}{BR0}:{col}{BR1}", s=st)
    op(o="nf", sh=TB, a=f"{col}{BR0}:{col}{BR1}", nf=nf)
for g, a, b in spans:
    i0 = next(i for i, c in enumerate(bcols, 1) if bcol(i) == a)
    if bcols[i0 - 1][1] == "":   # cột không có tiêu đề con: gộp 2 hàng
        op(o="merge", sh=TB, a=f"{a}{BR0-3}:{b}{BR0-2}")
    else:
        op(o="merge", sh=TB, a=f"{a}{BR0-3}:{b}{BR0-3}")
    op(o="set", sh=TB, a=f"{a}{BR0-3}", v=g, s="th")
# nền xám xen kẽ theo dầm (như mẫu)
beam_i = -1
for i, row in enumerate(sample["rows"]):
    if row["pos"] == "Start": beam_i += 1
    if beam_i % 2 == 1: op(o="style", sh=TB, a=f"A{BR0+i}:{blast}{BR0+i}", s="band")
op(o="cf_ok", sh=TB, a=f"A{BR0}:{blast}{BR1}")
op(o="freeze", sh=TB, a=f"F{BR0}")
op(o="style", sh=TB, a=f"A5:{blast}{BR1+2}", s="small"); op(o="style", sh=TB, a=f"A{BR0-3}:{blast}{BR0-1}", s="wrap"); op(o="rowh", sh=TB, row=BR0-2, h=22.5); op(o="rowh", sh=TB, row=BR0-1, h=15); op(o="rowh", sh=TB, row=4, h=12.75)
op(o="merge", sh=TB, a=f"A{BR1+2}:{blast}{BR1+2}")
op(o="set", sh=TB, a=f"A{BR1+2}", v="Mỗi hàng lấy thẳng từ hàng tương ứng ở sheet TinhDam. acrc1: bề rộng vết nứt dài hạn; acrc2: bề rộng vết nứt ngắn hạn. Fs theo cách tính chọn ở THDL (As hoặc Mu).", s="note")
spec_tb_widths = {}

lastcol = cols[-1]["col"]
spec = dict(
    sheets=["00_ThongTin", "THDL", "BEAM FORCES", "BEAM FORCES TT", "BEAM FORCES DH", "FRAME SECTION PROPERTIES", "FRAME ASSIGNMENTS SUMMARY", "LocNoiLuc", TD, "TM_Dam", "TM_Bang"],
    widths={"TM_Dam": spec_tm_widths, TH: ops_th_widths, "00_ThongTin": {"A": 16, "B": 22, "C": 18, "D": 14, "E": 13, "F": 9, "G": 12, "H": 12}},
    ops=ops, lastcol=lastcol, today=datetime.date.today().toordinal() - datetime.date(1899, 12, 30).toordinal(),
    r0=R0, r1=R1,
)
json.dump(spec, open(f"{SP}/d01/spec.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump({k: v for k, v in keycol.items()}, open(f"{SP}/d01/keycol.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("cột TinhDam:", len(cols), "→", lastcol, "| ẩn:", sum(c["hide"] for c in cols), "| ops:", len(ops))
