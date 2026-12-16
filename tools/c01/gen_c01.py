r"""Sinh spec.json cho bảng tính C01 bản cơ bản (một cặp nội lực, hàm Excel thuần).

  python -I tools/c01/gen_c01.py <spec.json>
  powershell -File tools/c01/apply_c01.ps1 -SpecPath <spec.json> -Out <file.xlsx> -Logo docs/assets/cc1_logo_header.png

Phương pháp: TCVN 5574:2018, 8.1.2.7 (mô hình biến dạng phi tuyến), xem docs/tinh-toan/TCVN/C01_TCVN_02_BanCoBan.md.
"""
import json
import sys
sys.stdout.reconfigure(encoding="utf-8")

ops, names = [], []


def op(**k):
    ops.append(k)


def name(n, ref):
    names.append(n)
    op(o="name", n=n, ref=ref)


TC, TT, TH, TI = "TinhCot", "TT", "THDL", "00_ThongTin"

# ---------------- 00_ThongTin ----------------
op(o="header", sh=TI, logo="A1:A3", da="B:C", ngay="D:D", rev="E:E", nguoi="F:G", bar="B3:G3")
info = [("Mã dự án", "DA_Ma", "—"), ("Tên dự án", "DA_Ten", "Tên dự án"), ("Mã bảng tính", "BT_Ma", "C01"),
        ("Tên bảng tính", "BT_Ten", "Nén uốn cột, vách (bản cơ bản)"), ("Ngày lập", "BT_Ngay", "=TODAYDATE"),
        ("Rev", "BT_Rev", 0), ("Người lập", "BT_NguoiLap", "=USERNAME")]
op(o="set", sh=TI, a="B5", v="THÔNG TIN BẢNG TÍNH", s="title")
for i, (lab, nm, v) in enumerate(info):
    r = 6 + i
    op(o="set", sh=TI, a=f"B{r}", v=lab, s="border")
    op(o="set", sh=TI, a=f"C{r}", v=v, s="in", nf=("dd/mm/yyyy" if nm == "BT_Ngay" else ("00" if nm == "BT_Rev" else None)))
    name(nm, f"='{TI}'!$C${r}")
op(o="set", sh=TI, a="B14", v="Ghi chú: header các sheet lấy từ các ô trên (kiến trúc v1.2 mục 4.5). Tên dự án sẽ được đẩy từ 00_HoSoDuAn khi có.", s="note")

# ---------------- THDL ----------------
op(o="header", sh=TH, logo="A1:A3", da="B:D", ngay="E:E", rev="F:F", nguoi="G:L", bar="B3:L3")
op(o="set", sh=TH, a="B5", v="BÊ TÔNG NẶNG — TCVN 5574:2018 Bảng 7, Bảng 10 (MPa)", s="title")
op(o="block", sh=TH, a="B6", rows=[["Cấp", "B", "Rb", "Rbt", "Eb", "Ghi chú"]], s="th")
bt = [("B15", 15, 8.5, 0.75, 24000, ""), ("B20", 20, 11.5, 0.9, 27500, ""),
      ("B22.5", 22.5, 13.0, 0.975, 28750, "Nội suy B20–B25, không có trong TCVN"),
      ("B25", 25, 14.5, 1.05, 30000, ""), ("B30", 30, 17.0, 1.15, 32500, ""), ("B35", 35, 19.5, 1.3, 34500, ""),
      ("B40", 40, 22.0, 1.4, 36000, ""), ("B45", 45, 25.0, 1.5, 37000, ""), ("B50", 50, 27.5, 1.6, 38000, ""),
      ("B55", 55, 30.0, 1.7, 39000, ""), ("B60", 60, 33.0, 1.8, 39500, "")]
op(o="block", sh=TH, a="B7", rows=[list(r) for r in bt], s="calc_c")
op(o="style", sh=TH, a="B9:G9", s="interp")
name("BT_Bang", f"='{TH}'!$B$7:$F$17")
name("BT_DS", f"='{TH}'!$B$7:$B$17")
op(o="set", sh=TH, a="I5", v="CỐT THÉP — TCVN 5574:2018 Bảng 13 (MPa)", s="title")
op(o="block", sh=TH, a="I6", rows=[["Mác", "Rs", "Rsc (dài hạn)", "Rsc (ngắn hạn)", "Es"]], s="th")
st = [("CB240-T", 210, 210, 210, 200000), ("CB300-T", 260, 260, 260, 200000), ("CB300-V", 260, 260, 260, 200000),
      ("CB400-V", 350, 350, 350, 200000), ("CB500-V", 435, 435, 400, 200000), ("CB600-V", 520, 470, 400, 200000)]
op(o="block", sh=TH, a="I7", rows=[list(r) for r in st], s="calc_c")
name("Thep_Bang", f"='{TH}'!$I$7:$M$12")
name("Thep_DS", f"='{TH}'!$I$7:$I$12")
op(o="set", sh=TH, a="I14", v="Rsc ngắn hạn: giá trị trong ngoặc của Bảng 13, chỉ dùng khi tính với tác dụng ngắn hạn của tải trọng (chú thích 1).", s="note")
op(o="set", sh=TH, a="B19", v="BIẾN DẠNG GIỚI HẠN (bê tông nặng ≤ B60, tải ngắn hạn)", s="title")
dl = [("εb0", 0.002, "6.1.3.2", "EPS_b0"), ("εb1,red", 0.0015, "6.1.4.3 (biểu đồ hai đoạn thẳng)", "EPS_b1"),
      ("εb2", 0.0035, "6.1.4.2", "EPS_b2"), ("εs,u", 0.025, "8.1.2.7.11 (thép có giới hạn chảy thực tế)", "EPS_su")]
for i, (k, v, ref, nm) in enumerate(dl):
    r = 20 + i
    op(o="set", sh=TH, a=f"B{r}", v=k, s="calc_c")
    op(o="set", sh=TH, a=f"C{r}", v=v, s="calc_c", nf="0.0000")
    op(o="set", sh=TH, a=f"D{r}", v=ref, s="note_b")
    name(nm, f"='{TH}'!$C${r}")

# ---------------- TinhCot ----------------
op(o="header", sh=TC, logo="A1:A3", da="B:C", ngay="D:D", rev="E:E", nguoi="F:G", bar="B3:G3")
row = [5]


def R():
    return row[0]


def nxt(n=1):
    row[0] += n


def title(t):
    op(o="set", sh=TC, a=f"B{R()}", v=t, s="w_h1")
    op(o="merge", sh=TC, a=f"B{R()}:G{R()}")
    op(o="style", sh=TC, a=f"B{R()}:G{R()}", s="w_h1")
    nxt()


def line(lab, sym, v, unit="", note="", nm=None, s="calc", nf=None, v2=None, s2=None):
    r = R()
    op(o="set", sh=TC, a=f"B{r}", v=lab, s="b_l")
    op(o="set", sh=TC, a=f"C{r}", v=sym, s="sym")
    op(o="set", sh=TC, a=f"D{r}", v=v, s=s, nf=nf)
    op(o="set", sh=TC, a=f"E{r}", v=("" if v2 is None else v2), s=(s2 or s) if v2 is not None else "b_c", nf=nf)
    op(o="set", sh=TC, a=f"F{r}", v=unit, s="b_c")
    op(o="set", sh=TC, a=f"G{r}", v=note, s="note_b")
    if nm:
        name(nm, f"='{TC}'!$D${r}")
    nxt()
    return r


op(o="set", sh=TC, a="B5", v="NÉN UỐN CỘT, VÁCH — MÔ HÌNH BIẾN DẠNG PHI TUYẾN (TCVN 5574:2018, 8.1.2.7)", s="w_title")
op(o="merge", sh=TC, a="B5:G5")
nxt(2)
title("I. THÔNG SỐ ĐẦU VÀO")
line("Cấu kiện, vị trí", "", "Vách C14 — Trệt–Tầng Lửng, chân", s="in")
op(o="merge", sh=TC, a=f"D{R()-1}:G{R()-1}")
op(o="style", sh=TC, a=f"D{R()-1}:G{R()-1}", s="in_l")
line("Loại tiết diện", "", "Vách", note="Cột: thép đều chu vi. Vách: hai lớp, có vùng biên", nm="LoaiTD", s="in")
op(o="valid", sh=TC, a=f"D{R()-1}", lst="Cột,Vách")
line("Cạnh theo phương X (đi với M22)", "Cx", 200, "mm", "Vách: bề dày", nm="Cx", s="in")
line("Cạnh theo phương Y (đi với M33)", "Cy", 800, "mm", "Vách: chiều dài", nm="Cy", s="in")
line("Lớp bê tông bảo vệ (tới mép thép dọc)", "c", 30, "mm", "", nm="Cbv", s="in")
line("Chiều cao tầng", "H", 3000, "mm", "Chiều dài cấu kiện", nm="Htang", s="in")
line("Hệ số chiều dài tính toán: uốn theo X | theo Y", "ψx | ψy", 0.8, "", "8.1.2.4.4. L0 = ψ·H", nm="PsiX", s="in", v2=0.8, s2="in")
name("PsiY", f"='{TC}'!$E${R()-1}")
r_cot = line("Cột: số thanh mỗi cạnh song song X | Y", "nX | nY", 7, "thanh", "Gồm cả thanh góc", nm="nX", s="in", v2=2, s2="in")
name("nY", f"='{TC}'!$E${r_cot}")
line("Cột: đường kính thép dọc", "d", 16, "mm", "", nm="dCot", s="in")
line("Vách: chiều dài vùng biên (mỗi đầu)", "Lb", 350, "mm", "", nm="Lb", s="in")
r_v = line("Vách: số thanh mỗi mặt: một vùng biên | phần giữa", "nB | nG", 3, "thanh", "", nm="nB", s="in", v2=2, s2="in")
name("nG", f"='{TC}'!$E${r_v}")
r_v = line("Vách: đường kính: vùng biên | phần giữa", "dB | dG", 32, "mm", "", nm="dB", s="in", v2=32, s2="in")
name("dG", f"='{TC}'!$E${r_v}")
line("Cấp độ bền bê tông", "", "B22.5", "", "Bảng 7, 10. B22.5 là nội suy", nm="CapBT", s="in")
op(o="valid", sh=TC, a=f"D{R()-1}", lst="=BT_DS")
line("Mác thép dọc", "", "CB500-V", "", "Bảng 13", nm="MacThep", s="in")
op(o="valid", sh=TC, a=f"D{R()-1}", lst="=Thep_DS")
line("Hệ số điều kiện làm việc bê tông", "γb1 | γb3", 1.0, "", "6.1.2.3: γb1 = 0,9 khi chỉ tải dài hạn; γb3 = 0,85 đổ đứng > 1,5 m", nm="gb1", s="in", v2=0.85, s2="in")
name("gb3", f"='{TC}'!$E${R()-1}")
line("Tổ hợp có tải tạm thời ngắn hạn", "", "Có", "", "Có: Rsc theo giá trị trong ngoặc Bảng 13", nm="NganHan", s="in")
op(o="valid", sh=TC, a=f"D{R()-1}", lst="Có,Không")
line("Hệ số kể đến tải dài hạn", "φL", 2.0, "", "(48): 1 ≤ φL = 1 + ML1/ML ≤ 2. Nhập trực tiếp", nm="PhiL", s="in")
line("Lệch tâm ngẫu nhiên áp cho cả hai phương", "", "Có", "", "8.1.2.2.4. Không: phương có M = 0 lấy e0 = 0", nm="E0Hai", s="in")
op(o="valid", sh=TC, a=f"D{R()-1}", lst="Có,Không")
line("Hệ số an toàn yêu cầu", "[FS]", 1.0, "", "", nm="FSyc", s="in")
nxt()
title("II. NỘI LỰC (một cặp, tại tiết diện tính toán)")
line("Tổ hợp, tiết diện", "", "ULS05 — chân", s="in")
op(o="merge", sh=TC, a=f"D{R()-1}:G{R()-1}")
op(o="style", sh=TC, a=f"D{R()-1}:G{R()-1}", s="in_l")
line("Lực dọc (nén dương)", "N", 2022.7, "kN", "Nội lực từ phần mềm, chưa kể uốn dọc", nm="N_in", s="in", nf="0.0")
line("Mô men M33 (uốn theo cạnh Y)", "M33", -13.27, "kN·m", "ETABS: M3", nm="M33_in", s="in", nf="0.00")
line("Mô men M22 (uốn theo cạnh X)", "M22", 211.72, "kN·m", "ETABS: M2", nm="M22_in", s="in", nf="0.00")
nxt()
title("III. VẬT LIỆU")
line("Cường độ chịu nén tính toán (bảng)", "Rb", "=VLOOKUP(CapBT,BT_Bang,3,0)", "MPa", "Bảng 7", nf="0.00")
line("Cường độ chịu nén dùng tính", "Rb·γb1·γb3", "=VLOOKUP(CapBT,BT_Bang,3,0)*gb1*gb3", "MPa", "6.1.2.3", nm="RbT", nf="0.000")
line("Mô đun đàn hồi bê tông", "Eb", "=VLOOKUP(CapBT,BT_Bang,5,0)", "MPa", "Bảng 10", nm="Eb", nf="0")
line("Cường độ chịu kéo cốt thép", "Rs", "=VLOOKUP(MacThep,Thep_Bang,2,0)", "MPa", "Bảng 13", nm="Rs", nf="0")
line("Cường độ chịu nén cốt thép", "Rsc", '=VLOOKUP(MacThep,Thep_Bang,IF(NganHan="Có",4,3),0)', "MPa", "Bảng 13", nm="Rsc", nf="0")
line("Mô đun đàn hồi cốt thép", "Es", "=VLOOKUP(MacThep,Thep_Bang,5,0)", "MPa", "6.2.3.3", nm="Es", nf="0")
line("Biến dạng bê tông: εb0 | εb1,red", "", "=EPS_b0", "", "6.1.3.2; 6.1.4.3", nf="0.0000", v2="=EPS_b1")
line("Biến dạng giới hạn: εb2 | εs,u", "", "=EPS_b2", "", "6.1.4.2; 8.1.2.7.11", nf="0.0000", v2="=EPS_su")
nxt()
title("IV. TIẾT DIỆN")
line("Diện tích bê tông", "A", "=Cx*Cy", "mm²", "", nf="#,##0")
line("Số thanh thép dọc", "n", "=COUNTIF(BA,\">0\")", "thanh", "Tọa độ từng thanh ở sheet TT", nf="0")
line("Diện tích cốt thép", "As,tot", "=SUM(BA)", "mm²", "", nm="AsTot", nf="#,##0")
line("Hàm lượng", "μ", "=SUM(BA)/(Cx*Cy)", "", "", nf="0.00%")
nxt()
title("V. ẢNH HƯỞNG UỐN DỌC (8.1.2.4.2)")
r = R()
for c, t in zip("BCDEFG", ["Đại lượng", "Ký hiệu", "Phương X (M22)", "Phương Y (M33)", "Đơn vị", "Điều khoản"]):
    op(o="set", sh=TC, a=f"{c}{r}", v=t, s="th")
nxt()
UX, UY = "Cx", "Cy"
rows_ud = {}


def ud(key, lab, sym, fx, fy, unit, note, nf):
    rr = line(lab, sym, fx, unit, note, nf=nf, v2=fy)
    rows_ud[key] = rr
    return rr


ud("C", "Cạnh theo phương uốn", "C", "=Cx", "=Cy", "mm", "", "0")
ud("B", "Cạnh còn lại", "B", "=Cy", "=Cx", "mm", "", "0")
ud("M", "Mô men đầu vào (trị tuyệt đối)", "|M|", "=ABS(M22_in)", "=ABS(M33_in)", "kN·m", "", "0.00")
ud("L0", "Chiều dài tính toán", "L0", "=PsiX*Htang", "=PsiY*Htang", "mm", "8.1.2.4.4", "0")
ud("i", "Bán kính quán tính", "i", "=D{C}/SQRT(12)", "=E{C}/SQRT(12)", "mm", "", "0.0")
ud("lam", "Độ mảnh", "L0/i", "=D{L0}/D{i}", "=E{L0}/E{i}", "", "8.1.2.1.2: xét uốn dọc khi > 14", "0.00")
ud("ea", "Lệch tâm ngẫu nhiên", "ea", "=MAX(Htang/600,D{C}/30,10)", "=MAX(Htang/600,E{C}/30,10)", "mm", "8.1.2.2.4", "0.00")
ud("e1", "Lệch tâm tĩnh học", "|M|/N", "=IF(N_in>0,D{M}/N_in*1000,0)", "=IF(N_in>0,E{M}/N_in*1000,0)", "mm", "", "0.00")
ud("e0", "Lệch tâm ban đầu", "e0", '=IF(OR(E0Hai="Có",D{e1}>0),MAX(D{e1},D{ea}),0)', '=IF(OR(E0Hai="Có",E{e1}>0),MAX(E{e1},E{ea}),0)', "mm", "8.1.2.2.4", "0.00")
ud("de", "Lệch tâm tương đối", "δe", "=MIN(MAX(D{e0}/D{C},0.15),1.5)", "=MIN(MAX(E{e0}/E{C},0.15),1.5)", "", "(47): 0,15 ≤ δe ≤ 1,5", "0.000")
ud("kb", "Hệ số", "kb", "=0.15/(PhiL*(0.3+D{de}))", "=0.15/(PhiL*(0.3+E{de}))", "", "(47)", "0.0000")
ud("I", "Mô men quán tính bê tông", "I", "=D{B}*D{C}^3/12", "=E{B}*E{C}^3/12", "mm⁴", "", "0.000E+00")
ud("Is", "Mô men quán tính cốt thép", "Is", "=SUMPRODUCT(BA,BX^2)", "=SUMPRODUCT(BA,BY^2)", "mm⁴", "", "0.000E+00")
ud("D", "Độ cứng", "D", "=D{kb}*Eb*D{I}+0.7*Es*D{Is}", "=E{kb}*Eb*E{I}+0.7*Es*E{Is}", "N·mm²", "(46), ks = 0,7", "0.000E+00")
ud("Ncr", "Lực tới hạn quy ước", "Ncr", "=PI()^2*D{D}/D{L0}^2/1000", "=PI()^2*E{D}/E{L0}^2/1000", "kN", "(45)", "#,##0")
ud("eta", "Hệ số uốn dọc", "η", '=IF(N_in<=0,1,IF(D{lam}<=14,1,IF(N_in<D{Ncr},1/(1-N_in/D{Ncr}),"N≥Ncr")))',
   '=IF(N_in<=0,1,IF(E{lam}<=14,1,IF(N_in<E{Ncr},1/(1-N_in/E{Ncr}),"N≥Ncr")))', "", "(44)", "0.0000")
ud("Ms", "Mô men tính toán", "M*", '=IF(N_in<=0,D{M},IFERROR(N_in*D{eta}*D{e0}/1000,"—"))',
   '=IF(N_in<=0,E{M},IFERROR(N_in*E{eta}*E{e0}/1000,"—"))', "kN·m", "(41): M* = N·η·e0", "0.00")
# thay {key} bằng số hàng
for o in ops:
    if o.get("sh") == TC and isinstance(o.get("v"), str) and "{" in o["v"]:
        for k2, rr in rows_ud.items():
            o["v"] = o["v"].replace("{" + k2 + "}", str(rr))
name("M22s", f"='{TC}'!$D${rows_ud['Ms']}")
name("M33s", f"='{TC}'!$E${rows_ud['Ms']}")
nxt()
op(o="pbreak", sh=TC, row=R())
title("VI. KẾT QUẢ (8.1.2.7)")
line("Mô men tính toán gộp: √(M*33² + M*22²)", "M", "=IFERROR(SQRT(M33s^2+M22s^2),\"—\")", "kN·m", "", nm="Md", nf="0.00")
line("Góc của mô men (từ trục M33 về M22)", "β", "=IFERROR(DEGREES(ATAN2(M33s,M22s)),\"—\")", "độ", "", nf="0.00")
r_res = R()
line("Góc trục trung hòa (pháp tuyến vùng nén)", "θ", "=TT_Theta", "độ", "Giải để mô men chịu được cùng hướng β", nf="0.00")
line("Chiều cao vùng nén", "x", "=TT_x", "mm", "Đo theo pháp tuyến trục trung hòa", nf="0.0")
line("Biến dạng: thớ bê tông nén nhất | thanh thép kéo nhất", "εb,max | εs,max", "=TT_eb", "", "(70): ≤ εb,u; (71): ≤ εs,u", nf="0.00000", v2="=TT_es")
line("Nội lực giới hạn trên tia OA: N | M", "Nu | Mu", "=TT_NB", "kN | kN·m", "Điểm B: giao tia với biểu đồ", nf="0.0", v2="=TT_MB")
r_fs = line("Hệ số an toàn", "FS = OB/OA", "=TT_FS", "", "", nm="FS", s="fs", nf="0.000")
line("Kết luận", "FS ≥ [FS]", '=IF(ISNUMBER(FS),IF(FS>=FSyc,"OK","Not OK"),"KIỂM LẠI")', "", "", s="kt")
op(o="cf_ok", sh=TC, a=f"D{R()-1}")
nxt()
r_chart = R()
op(o="set", sh=TC, a=f"B{r_chart}", v="Biểu đồ tương tác theo hướng mô men β (đường), nội lực (điểm A), tia OA đến B", s="b_title")
op(o="set", sh=TC, a=f"B{r_chart + 19}", v="Mặt cắt và bố trí thép (trục X ngang, trục Y đứng)", s="b_title")
last_tc = r_chart + 38
op(o="foot", sh=TC, a=f"B{last_tc}:G{last_tc}", v="Biểu đồ bê tông, cốt thép hai đoạn thẳng (6.1.4.3, 6.2.4); tiết diện phẳng; bỏ qua bê tông chịu kéo; trừ diện tích bê tông tại thanh thép. Giả thiết tiết diện và thép đối xứng hai trục. Tính bằng công thức Excel (sheet TT), lưới 40×40 thớ.")

# ---------------- TT (tính) ----------------
op(o="set", sh=TT, a="A1", v="X thớ"); op(o="set", sh=TT, a="B1", v="Y thớ"); op(o="set", sh=TT, a="C1", v="A thớ")
NF = 40
op(o="fill", sh=TT, a=f"A2:A{NF*NF+1}", f=f"=-Cx/2+(MOD(ROW()-2,{NF})+0.5)*Cx/{NF}")
op(o="fill", sh=TT, a=f"B2:B{NF*NF+1}", f=f"=-Cy/2+(INT((ROW()-2)/{NF})+0.5)*Cy/{NF}")
op(o="fill", sh=TT, a=f"C2:C{NF*NF+1}", f=f"=Cx*Cy/{NF*NF}")
name("FX", f"='{TT}'!$A$2:$A${NF*NF+1}")
name("FY", f"='{TT}'!$B$2:$B${NF*NF+1}")
name("FA", f"='{TT}'!$C$2:$C${NF*NF+1}")
# tham số phụ cho thép
aux = [("nbCot", "=2*nX+2*nY-4"), ("aXc", "=Cx/2-Cbv-dCot/2"), ("aYc", "=Cy/2-Cbv-dCot/2"),
       ("nfV", "=2*nB+nG"), ("yNgoai", "=Cy/2-Cbv-dB/2"), ("yTrong", "=Cy/2-Lb+dB/2"),
       ("sB", "=IF(nB>1,(yNgoai-yTrong)/(nB-1),0)")]
for i, (nm, f) in enumerate(aux):
    op(o="set", sh=TT, a=f"AX{2+i}", v=nm); op(o="set", sh=TT, a=f"AY{2+i}", v=f)
    name(nm, f"='{TT}'!$AY${2+i}")
NB = 200
op(o="set", sh=TT, a="E1", v="i"); op(o="set", sh=TT, a="F1", v="X thép"); op(o="set", sh=TT, a="G1", v="Y thép")
op(o="set", sh=TT, a="H1", v="d"); op(o="set", sh=TT, a="I1", v="As thanh")
op(o="fill", sh=TT, a=f"E2:E{NB+1}", f="=ROW()-1")
jV = "IF(E2<=nfV,E2,E2-nfV)"
xCot = "IF(E2<=nX,-aXc+(E2-1)*2*aXc/(nX-1),IF(E2<=2*nX,-aXc+(E2-nX-1)*2*aXc/(nX-1),IF(E2<=2*nX+nY-2,-aXc,IF(E2<=nbCot,aXc,0))))"
yCot = "IF(E2<=nX,-aYc,IF(E2<=2*nX,aYc,IF(E2<=2*nX+nY-2,-aYc+(E2-2*nX)*2*aYc/(nY-1),IF(E2<=nbCot,-aYc+(E2-2*nX-nY+2)*2*aYc/(nY-1),0))))"
yV = f"IF({jV}<=nB,-yNgoai+({jV}-1)*sB,IF({jV}<=nB+nG,-yTrong+2*yTrong*({jV}-nB)/(nG+1),yTrong+({jV}-nB-nG-1)*sB))"
dV = f"IF(E2>2*nfV,0,IF(OR({jV}<=nB,{jV}>nB+nG),dB,dG))"
op(o="fill", sh=TT, a=f"H2:H{NB+1}", f=f'=IF(LoaiTD="Cột",IF(E2<=nbCot,dCot,0),{dV})')
op(o="fill", sh=TT, a=f"F2:F{NB+1}", f=f'=IF(H2=0,0,IF(LoaiTD="Cột",{xCot},IF(E2<=nfV,-1,1)*(Cx/2-Cbv-H2/2)))')
op(o="fill", sh=TT, a=f"G2:G{NB+1}", f=f'=IF(H2=0,0,IF(LoaiTD="Cột",{yCot},{yV}))')
op(o="fill", sh=TT, a=f"I2:I{NB+1}", f="=PI()*H2^2/4")
op(o="fill", sh=TT, a=f"J2:J{NB+1}", f="=IF(I2>0,F2,NA())")
op(o="fill", sh=TT, a=f"K2:K{NB+1}", f="=IF(I2>0,G2,NA())")
op(o="set", sh=TT, a="J1", v="X vẽ"); op(o="set", sh=TT, a="K1", v="Y vẽ")
name("BX", f"='{TT}'!$F$2:$F${NB+1}")
name("BY", f"='{TT}'!$G$2:$G${NB+1}")
name("BA", f"='{TT}'!$I$2:$I${NB+1}")
# khung mặt cắt để vẽ
op(o="block", sh=TT, a="AU1", rows=[["X khung", "Y khung"]])
for i, (fx, fy) in enumerate([("=-Cx/2", "=-Cy/2"), ("=Cx/2", "=-Cy/2"), ("=Cx/2", "=Cy/2"), ("=-Cx/2", "=Cy/2"), ("=-Cx/2", "=-Cy/2")]):
    op(o="set", sh=TT, a=f"AU{2+i}", v=fx); op(o="set", sh=TT, a=f"AV{2+i}", v=fy)

# biểu thức chung cho một hàng khối (cột P..Y), r = số hàng
NIN = 18  # số bước chia đôi góc (90°/2^18 ≈ 0,0003°)


def strain(r, X, Y):
    return f"W{r}*(1-(S{r}-({X}*Q{r}+{Y}*R{r}))/U{r})"


def clipc(t):  # kẹp t/εb1 trong [0;1]
    return f"(1+ABS({t}/EPS_b1)-ABS({t}/EPS_b1-1))/2"


def sig_s(t):  # kẹp Es·ε trong [-Rs; Rsc]
    return f"(Rsc-Rs+ABS(Es*{t}+Rs)-ABS(Es*{t}-Rsc))/2"


def sums(r, which):
    eF, eB = strain(r, "FX", "FY"), strain(r, "BX", "BY")
    w = {"N": ("FA", "BA"), "M33": ("FA*FY", "BA*BY"), "M22": ("FA*FX", "BA*BX")}[which]
    sc = 1e3 if which == "N" else 1e6
    return (f"=(RbT*SUMPRODUCT({clipc(eF)}*{w[0]})+SUMPRODUCT(({sig_s(eB)}-RbT*{clipc(eB)})*{w[1]}))/{int(sc)}")


def block_rows(r0, kexpr):
    """Khối NIN+1 hàng bắt đầu ở r0: chia đôi góc θ để hướng mô men chịu được = β; hàng cuối tính cả N."""
    for s in range(NIN + 1):
        r = r0 + s
        op(o="set", sh=TT, a=f"M{r}", v=kexpr)
        if s == 0:
            op(o="set", sh=TT, a=f"N{r}", v=0); op(o="set", sh=TT, a=f"O{r}", v="=PI()/2")
        else:
            p = r - 1
            op(o="set", sh=TT, a=f"N{r}", v=f"=IF(IFERROR(ATAN2(X{p},Y{p}),0)<bM,P{p},N{p})")
            op(o="set", sh=TT, a=f"O{r}", v=f"=IF(IFERROR(ATAN2(X{p},Y{p}),0)<bM,O{p},P{p})")
        op(o="set", sh=TT, a=f"P{r}", v=f"=(N{r}+O{r})/2")
        op(o="set", sh=TT, a=f"Q{r}", v=f"=SIN(P{r})")
        op(o="set", sh=TT, a=f"R{r}", v=f"=COS(P{r})")
        op(o="set", sh=TT, a=f"S{r}", v=f"=Cx/2*ABS(Q{r})+Cy/2*ABS(R{r})")
        op(o="set", sh=TT, a=f"T{r}", v=f"=2*S{r}")
        op(o="set", sh=TT, a=f"U{r}", v=f"=M{r}*T{r}")
        op(o="set", sh=TT, a=f"V{r}", v=f"=SUMPRODUCT(MAX((BA>0)*(S{r}-(BX*Q{r}+BY*R{r}))))")
        ebu = f"IF(U{r}>T{r},EPS_b2-(EPS_b2-EPS_b0)*(1-T{r}/U{r}),EPS_b2)"
        op(o="set", sh=TT, a=f"W{r}", v=f"=IF(V{r}>U{r},MIN({ebu},EPS_su*U{r}/(V{r}-U{r})),{ebu})")
        op(o="set", sh=TT, a=f"X{r}", v=sums(r, "M33"))
        op(o="set", sh=TT, a=f"Y{r}", v=sums(r, "M22"))
        if s == NIN:
            op(o="set", sh=TT, a=f"Z{r}", v=sums(r, "N"))
    return r0 + NIN


hdr = ["k = x/Hn", "θ dưới", "θ trên", "θ", "sin θ", "cos θ", "u đỉnh", "Hn", "x", "u thép xa nhất", "εb,max", "M33 (kN·m)", "M22 (kN·m)", "N (kN)"]
op(o="block", sh=TT, a="M1", rows=[hdr])
KS = [0.01, 0.02, 0.035, 0.05, 0.07, 0.09, 0.11, 0.13, 0.15, 0.18, 0.21, 0.24, 0.27, 0.3, 0.34, 0.38, 0.42, 0.46, 0.5,
      0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.06, 1.13, 1.22, 1.35, 1.55, 1.9, 2.6, 4.5, 20]
# bảng biểu đồ (meridian) ở cột AB..AI, hàng 3 = điểm kéo đúng tâm, 4.. = các k
op(o="block", sh=TT, a="AB1", rows=[["k", "N (kN)", "M33", "M22", "M (kN·m)", "θ (độ)", "s = N·M − M·N", "hàng"]])
op(o="set", sh=TT, a="AA2", v="bM"); op(o="set", sh=TT, a="AB2", v="=IFERROR(ATAN2(M33s,M22s),0)")
name("bM", f"='{TT}'!$AB$2")
op(o="set", sh=TT, a="AB3", v=0)
op(o="set", sh=TT, a="AC3", v="=-Rs*SUM(BA)/1000"); op(o="set", sh=TT, a="AD3", v=0); op(o="set", sh=TT, a="AE3", v=0)
op(o="set", sh=TT, a="AF3", v=0); op(o="set", sh=TT, a="AG3", v="")
op(o="set", sh=TT, a="AH3", v="=AC3*Md-AF3*N_in")
r0 = 2
for j, k in enumerate(KS):
    rl = block_rows(r0, k)
    rm = 4 + j
    op(o="set", sh=TT, a=f"AB{rm}", v=k)
    op(o="set", sh=TT, a=f"AC{rm}", v=f"=Z{rl}")
    op(o="set", sh=TT, a=f"AD{rm}", v=f"=X{rl}")
    op(o="set", sh=TT, a=f"AE{rm}", v=f"=Y{rl}")
    op(o="set", sh=TT, a=f"AF{rm}", v=f"=SQRT(AD{rm}^2+AE{rm}^2)")
    op(o="set", sh=TT, a=f"AG{rm}", v=f"=DEGREES(P{rl})")
    op(o="set", sh=TT, a=f"AH{rm}", v=f"=AC{rm}*Md-AF{rm}*N_in")
    op(o="set", sh=TT, a=f"AI{rm}", v=rl)
    r0 = rl + 1
mlast = 4 + len(KS) - 1
# chặn: điểm đầu tiên có s >= 0
op(o="set", sh=TT, a="AK1", v="Chặn"); op(o="set", sh=TT, a="AK2", v=f"=MATCH(TRUE,INDEX(AH4:AH{mlast}>=0,0),0)")
op(o="set", sh=TT, a="AL1", v="k dưới"); op(o="set", sh=TT, a="AL2", v="=IF(AK2=1,AB4/10,INDEX(AB4:AB{0},AK2-1))".format(mlast))
op(o="set", sh=TT, a="AM1", v="k trên"); op(o="set", sh=TT, a="AM2", v=f"=INDEX(AB4:AB{mlast},AK2)")
# tinh chỉnh: NOUT bước chia đôi k trong [k dưới; k trên]
NOUT = 12
op(o="block", sh=TT, a="AN1", rows=[["k dưới", "k trên", "s tại k giữa"]])
prev = None
for t in range(NOUT):
    rb = r0
    if t == 0:
        op(o="set", sh=TT, a=f"AN{rb}", v="=AL2"); op(o="set", sh=TT, a=f"AO{rb}", v="=AM2")
    else:
        pb, pl = prev
        op(o="set", sh=TT, a=f"AN{rb}", v=f"=IF(AP{pb}<0,M{pb},AN{pb})")
        op(o="set", sh=TT, a=f"AO{rb}", v=f"=IF(AP{pb}<0,AO{pb},M{pb})")
    rl = block_rows(rb, f"=SQRT($AN${rb}*$AO${rb})")
    op(o="set", sh=TT, a=f"AP{rb}", v=f"=Z{rl}*Md-SQRT(X{rl}^2+Y{rl}^2)*N_in")
    prev = (rb, rl)
    r0 = rl + 1
rb, rl = prev
last_tt = rl
# kết quả
res = [("TT_k", f"=M{rl}"), ("TT_Theta", f"=DEGREES(P{rl})"), ("TT_x", f"=U{rl}"), ("TT_eb", f"=W{rl}"),
       ("TT_es", f"=W{rl}*(V{rl}-U{rl})/U{rl}"), ("TT_NB", f"=Z{rl}"), ("TT_MB", f"=SQRT(X{rl}^2+Y{rl}^2)"),
       ("TT_FS", f'=IF(AND(ISNUMBER(Md),Md>0),SQRT(X{rl}^2+Y{rl}^2)/Md,"—")')]
op(o="set", sh=TT, a="AR1", v="Kết quả")
for i, (nm, f) in enumerate(res):
    op(o="set", sh=TT, a=f"AR{2+i}", v=nm); op(o="set", sh=TT, a=f"AS{2+i}", v=f)
    name(nm, f"='{TT}'!$AS${2+i}")
# tia OA → B và điểm A cho đồ thị
op(o="block", sh=TT, a="AU8", rows=[["M tia", "N tia"]])
op(o="set", sh=TT, a="AU9", v=0); op(o="set", sh=TT, a="AV9", v=0)
op(o="set", sh=TT, a="AU10", v="=TT_MB"); op(o="set", sh=TT, a="AV10", v="=TT_NB")
op(o="block", sh=TT, a="AU12", rows=[["M (A)", "N (A)"]])
op(o="set", sh=TT, a="AU13", v="=Md"); op(o="set", sh=TT, a="AV13", v="=N_in")

op(o="chart", sh=TC, anchor=f"B{r_chart + 1}:G{r_chart + 18}", title="Biểu đồ tương tác N–M theo hướng β",
   xlab="M (kN·m)", ylab="N (kN)", series=[
       {"name": "Khả năng chịu lực", "x": f"='{TT}'!$AF$3:$AF${mlast}", "y": f"='{TT}'!$AC$3:$AC${mlast}", "kind": "line"},
       {"name": "Tia OB", "x": f"='{TT}'!$AU$9:$AU$10", "y": f"='{TT}'!$AV$9:$AV$10", "kind": "dash"},
       {"name": "Nội lực A", "x": f"='{TT}'!$AU$13:$AU$13", "y": f"='{TT}'!$AV$13:$AV$13", "kind": "point"}])
op(o="chart", sh=TC, anchor=f"C{r_chart + 20}:F{r_chart + 37}", title="Mặt cắt", xlab="X (mm)", ylab="Y (mm)", equal=True, series=[
    {"name": "Bê tông", "x": f"='{TT}'!$AU$2:$AU$6", "y": f"='{TT}'!$AV$2:$AV$6", "kind": "line"},
    {"name": "Cốt thép", "x": f"='{TT}'!$J$2:$J${NB+1}", "y": f"='{TT}'!$K$2:$K${NB+1}", "kind": "bar"}])


# ---------------- đổi tên vùng cho khỏi trùng địa chỉ cột Excel ----------------
import re
MAP = {"Cx": "TD_Cx", "Cy": "TD_Cy", "Cbv": "TD_c", "Htang": "TD_H", "PsiX": "TD_PsiX", "PsiY": "TD_PsiY",
       "nX": "TD_nX", "nY": "TD_nY", "dCot": "TD_d", "Lb": "TD_Lb", "nB": "TD_nB", "nG": "TD_nG", "dB": "TD_dB",
       "dG": "TD_dG", "LoaiTD": "TD_Loai", "CapBT": "VL_CapBT", "MacThep": "VL_Thep", "gb1": "VL_gb1",
       "gb3": "VL_gb3", "NganHan": "VL_NganHan", "PhiL": "TD_PhiL", "E0Hai": "TD_E0Hai", "FSyc": "KQ_FSyc",
       "N_in": "NL_N", "M33_in": "NL_M33", "M22_in": "NL_M22", "RbT": "VL_Rb", "Eb": "VL_Eb", "Rs": "VL_Rs",
       "Rsc": "VL_Rsc", "Es": "VL_Es", "AsTot": "TD_As", "M22s": "NL_M22t", "M33s": "NL_M33t", "Md": "NL_Md",
       "FS": "KQ_FS", "FX": "F_X", "FY": "F_Y", "FA": "F_A", "BX": "B_X", "BY": "B_Y", "BA": "B_A",
       "bM": "NL_beta", "nbCot": "P_nbCot", "aXc": "P_aX", "aYc": "P_aY", "nfV": "P_nf", "yNgoai": "P_yNgoai",
       "yTrong": "P_yTrong", "sB": "P_sB"}
pat = re.compile(r"(?<![A-Za-z0-9_$.'])(" + "|".join(sorted(MAP, key=len, reverse=True)) + r")(?![A-Za-z0-9_(!])")


def ren(s):
    out, i = [], 0
    for m in re.finditer(r'"[^"]*"', s):  # không đổi chữ trong dấu nháy
        out.append(pat.sub(lambda g: MAP[g.group(1)], s[i:m.start()])); out.append(m.group(0)); i = m.end()
    out.append(pat.sub(lambda g: MAP[g.group(1)], s[i:]))
    return "".join(out)


for o in ops:
    if "n" in o:
        o["n"] = MAP.get(o["n"], o["n"])
    for key in ("v", "f", "lst", "ref"):
        if isinstance(o.get(key), str) and o[key].startswith("="):
            o[key] = ren(o[key])

spec = {"sheets": [TC, TT, TH, TI], "ops": ops,
        "widths": {TC: {"A": 12, "B": 40, "C": 16, "D": 13, "E": 13, "F": 9, "G": 34},
                   TI: {"A": 12, "B": 22, "C": 40, "D": 12, "E": 8, "F": 14, "G": 14},
                   TH: {"A": 12, "B": 9, "C": 8, "D": 8, "E": 9, "F": 9, "G": 34, "H": 3, "I": 11, "J": 8, "K": 12, "L": 12, "M": 9}},
        "print": {TC: f"$A$1:$G${last_tc}"}, "hide": [], "last_tt": last_tt}
json.dump(spec, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
print("ops", len(ops), "TT hàng cuối", last_tt, "TinhCot hàng cuối", last_tc)
