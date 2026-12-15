r"""Sinh spec cho phần NHIỀU TỔ HỢP (bản 2) từ spec của bản 1.

  python -I tools/c01/gen_c01.py <spec1.json>
  python -I tools/c01/gen_c01_nl.py <spec1.json> <spec_nl.json> <c01_nl.bas> [ban4]
  powershell -File tools/c01/apply_c01_nl.ps1 -Base templates/CC1-TKB-CAL-S-Column-Rev00.xlsx -SpecPath <spec_nl.json> -Vba <c01_nl.bas> -Out templates/CC1-TKB-CAL-S-Column-Rev01.xlsm -Logo docs/assets/cc1_logo_header.png

Giữ nguyên TinhCot, TT, THDL, 00_ThongTin của bản 1 (chỉ thêm tên ETABS vào nhãn TinhCot).
Thêm: NoiLuc, KetQua, Report (hiện); TinhCot_NL, TT_NL (bản sao y hệt TinhCot, TT, đổi tên vùng thêm _Q), BD_NL (ẩn).
VBA ghi từng tổ hợp vào TinhCot_NL, cho Excel tính, đọc FS. Cách tính không đổi so với bản 1.
"""
import copy
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
spec1 = json.load(open(sys.argv[1], encoding="utf-8"))
OPS1 = spec1["ops"]
TC, TT = "TinhCot", "TT"
TCQ, TTQ, RP, NL, KQ, BD = "TinhCot_NL", "TT_NL", "Report", "NoiLuc", "KetQua", "BD_NL"
SUF = "_Q"
BAN4 = len(sys.argv) > 4 and sys.argv[4] == "ban4"  # bản 4: mỗi tổ hợp tính bằng VBA (vba_ban4.py)

# nhãn TinhCot: thêm tên ETABS (ý A, anh Huy chốt 03/12/2026)
LABELS = {
    "Cạnh theo phương X (đi với M22)": "Cạnh theo phương X = t2 ETABS (đi với M22 = M2)",
    "Cạnh theo phương Y (đi với M33)": "Cạnh theo phương Y = t3 ETABS (đi với M33 = M3)",
    "Cx": "Cx (t2)", "Cy": "Cy (t3)",
    "Lực dọc (nén dương)": "Lực dọc (nén dương; N = −P của ETABS)",
    "Mô men M33 (uốn theo cạnh Y)": "Mô men M33 = M3 ETABS (uốn theo cạnh Y)",
    "Mô men M22 (uốn theo cạnh X)": "Mô men M22 = M2 ETABS (uốn theo cạnh X)",
    "M33": "M33 (M3)", "M22": "M22 (M2)",
    "Phương X (M22)": "Phương X (M22 = M2)", "Phương Y (M33)": "Phương Y (M33 = M3)",
    "Góc của mô men (từ trục M33 về M22)": "Góc của mô men (từ trục M33 = M3 về M22 = M2)",
}

ops = []


def op(**k):
    ops.append(k)


def row_of(a):
    return int(re.sub(r"[^0-9]", "", a.split(":")[0]))


def find_row(text):
    for o in OPS1:
        if o.get("sh") == TC and o["o"] == "set" and o["a"].startswith("B") and o.get("v") == text:
            return row_of(o["a"])
    raise KeyError(text)


R_I, R_II = find_row("I. THÔNG SỐ ĐẦU VÀO"), find_row("II. NỘI LỰC (một cặp, tại tiết diện tính toán)")
R_ETA, R_TH = find_row("Hệ số uốn dọc"), find_row("Tổ hợp, tiết diện")

# ---------------- tên vùng ----------------
names1 = [(o["n"], o["ref"]) for o in OPS1 if o["o"] == "name"]
local = {n: r for n, r in names1 if f"'{TC}'!" in r or f"'{TT}'!" in r}
pat = re.compile(r"(?<![A-Za-z0-9_$.'])(" + "|".join(sorted(local, key=len, reverse=True)) + r")(?![A-Za-z0-9_(!])")


def ren(s):
    out, i = [], 0
    for m in re.finditer(r'"[^"]*"', s):
        out.append(pat.sub(lambda g: g.group(1) + SUF, s[i:m.start()])); out.append(m.group(0)); i = m.end()
    out.append(pat.sub(lambda g: g.group(1) + SUF, s[i:]))
    return "".join(out).replace(f"'{TC}'!", f"'{TCQ}'!").replace(f"'{TT}'!", f"'{TTQ}'!")


def is_input_ref(ref):  # ô nhập mục I của TinhCot
    m = re.match(rf"='{TC}'!\$([DE])\$(\d+)$", ref)
    return bool(m) and R_I < int(m.group(2)) < R_II


for n, r in local.items():
    if is_input_ref(r):
        op(o="name", n=n + SUF, ref=r.replace(f"'{TC}'!", f"'{RP}'!"))
    else:
        op(o="name", n=n + SUF, ref=ren(r))
op(o="name", n="ETA_X" + SUF, ref=f"='{TCQ}'!$D${R_ETA}")
op(o="name", n="ETA_Y" + SUF, ref=f"='{TCQ}'!$E${R_ETA}")
op(o="name", n="TOHOP" + SUF, ref=f"='{TCQ}'!$D${R_TH}")

# ---------------- bản sao ẩn TinhCot_NL, TT_NL ----------------
SKIP = {"header", "chart", "pbreak", "foot", "valid", "name"}
for o in OPS1:
    if o.get("sh") not in (TC, TT) or o["o"] in SKIP:
        continue
    c = copy.deepcopy(o)
    c["sh"] = TCQ if o["sh"] == TC else TTQ
    if c["sh"] == TCQ and c["o"] == "set" and c.get("s") in ("in", "in_l") and R_I < row_of(c["a"]) < R_II:
        c["v"] = f"='{RP}'!{c['a']}"
    for k in ("v", "f"):
        if isinstance(c.get(k), str):
            c[k] = ren(c[k]) if c[k].startswith("=") else LABELS.get(c[k], c[k])
    ops.append(c)

# ---------------- Report ----------------
op(o="header", sh=RP, logo="A1:A3", da="B:C", ngay="D:D", rev="E:E", nguoi="F:G", bar="B3:G3")
op(o="set", sh=RP, a="B5", v="NÉN UỐN CỘT, VÁCH — NHIỀU TỔ HỢP NỘI LỰC (TCVN 5574:2018, 8.1.2.7)", s="w_title")
op(o="merge", sh=RP, a="B5:G5")
op(o="set", sh=RP, a="B6", s="note",
   v=f'=IF({BD}!$B$2="","Chưa tính: bấm nút Tính ở sheet NoiLuc.",IF({BD}!$B$1<>{BD}!$B$2,'
     f'"Thông số cột hoặc nội lực đã đổi sau lần tính cuối: bấm Tính lại ở sheet NoiLuc.",'
     f'"Tính lúc "&TEXT({BD}!$D$2,"dd/mm/yyyy hh:mm")&" — "&COUNT({KQ}!$A$8:$A$1048576)&" tổ hợp."))')
op(o="merge", sh=RP, a="B6:G6")
for o in OPS1:  # mục I chép nguyên từ TinhCot (cùng địa chỉ)
    if o.get("sh") == TC and o["o"] in ("set", "merge", "style", "valid") and R_I <= row_of(o["a"]) < R_II:
        c = copy.deepcopy(o); c["sh"] = RP
        if isinstance(c.get("v"), str) and not c["v"].startswith("="):
            c["v"] = LABELS.get(c["v"], c["v"])
        if c.get("v") == "I. THÔNG SỐ ĐẦU VÀO":
            c["v"] = "I. THÔNG SỐ CỘT, VÁCH (dùng chung cho mọi tổ hợp)"
        ops.append(c)

KR = "$8:$"  # vùng dữ liệu KetQua từ hàng 8


def kq(col):
    return f"{KQ}!${col}$8:${col}$1048576"


r = R_II
op(o="set", sh=RP, a=f"B{r}", v="II. KẾT QUẢ TỔNG HỢP", s="w_h1"); op(o="merge", sh=RP, a=f"B{r}:G{r}"); op(o="style", sh=RP, a=f"B{r}:G{r}", s="w_h1")
MI = f"MATCH(MIN({kq('S')}),{kq('S')},0)"
summ = [
    ("Số tổ hợp đã tính", "n", f"=COUNT({kq('A')})", None, "", "", "0"),
    ("Hệ số an toàn nhỏ nhất", "FS min", f'=IF(COUNT({kq("S")})=0,"—",MIN({kq("S")}))', None, "", "Tính đúng tại β của từng tổ hợp", "0.000"),
    ("Tổ hợp nguy hiểm nhất: tên cột | vị trí | tổ hợp", "", f'=IFERROR(INDEX({kq("C")},{MI})&" | "&INDEX({kq("D")},{MI})&" | "&INDEX({kq("E")},{MI}),"—")', None, "", "", None),
    ("Nội lực tổ hợp đó: N | M*", "N | M*", f'=IFERROR(INDEX({kq("I")},{MI}),"—")', f'=IFERROR(INDEX({kq("N")},{MI}),"—")', "kN | kN·m", "M* đã kể uốn dọc", "0.0"),
    ("Góc mô men β của tổ hợp đó", "β", f'=IFERROR(INDEX({kq("O")},{MI}),"—")', None, "độ", "Từ trục M33 (M3) về M22 (M2)", "0.00"),
    ("Hệ số uốn dọc của tổ hợp đó: phương X | Y", "ηX | ηY", f'=IFERROR(INDEX({kq("J")},{MI}),"—")', f'=IFERROR(INDEX({kq("K")},{MI}),"—")', "", "(44)", "0.000"),
    ("Số tổ hợp Not OK | KIỂM LẠI", "", f'=COUNTIF({kq("T")},"Not OK")', f'=COUNTIF({kq("T")},"KIỂM LẠI")', "tổ hợp", "KIỂM LẠI: N ≥ Ncr hoặc thiếu số liệu", "0"),
]
for lab, sym, v, v2, unit, note, nf in summ:
    r += 1
    op(o="set", sh=RP, a=f"B{r}", v=lab, s="b_l"); op(o="set", sh=RP, a=f"C{r}", v=sym, s="sym")
    op(o="set", sh=RP, a=f"D{r}", v=v, s="calc", nf=nf)
    op(o="set", sh=RP, a=f"E{r}", v=(v2 if v2 else ""), s="calc" if v2 else "b_c", nf=nf)
    op(o="set", sh=RP, a=f"F{r}", v=unit, s="b_c"); op(o="set", sh=RP, a=f"G{r}", v=note, s="note_b")
    if lab.startswith("Tổ hợp nguy hiểm"):
        op(o="merge", sh=RP, a=f"D{r}:G{r}"); op(o="style", sh=RP, a=f"D{r}:G{r}", s="calc")
r += 1
op(o="set", sh=RP, a=f"B{r}", v="Kết luận chung", s="b_l"); op(o="set", sh=RP, a=f"C{r}", v="FS min ≥ [FS]", s="sym")
op(o="set", sh=RP, a=f"D{r}", s="kt",
   v=f'=IF(COUNT({kq("A")})=0,"CHƯA TÍNH",IF(COUNTIF({kq("T")},"KIỂM LẠI")>0,"KIỂM LẠI",IF(MIN({kq("S")})>=KQ_FSyc{SUF},"OK","Not OK")))')
for cc in "EFG":
    op(o="set", sh=RP, a=f"{cc}{r}", v="", s="b_c")
op(o="cf_ok", sh=RP, a=f"D{r}")
r_ket = r
r += 2
op(o="pbreak", sh=RP, row=r)
op(o="set", sh=RP, a=f"B{r}", v="III. BIỂU ĐỒ TƯƠNG TÁC N–M THEO GÓC β VÀ GÓC NGUY HIỂM NHẤT", s="w_h1"); op(o="merge", sh=RP, a=f"B{r}:G{r}"); op(o="style", sh=RP, a=f"B{r}:G{r}", s="w_h1")
r += 1
op(o="foot", sh=RP, a=f"B{r}:G{r}",
   v="Mỗi tổ hợp chấm vào biểu đồ có góc gần β của nó nhất (lệch tối đa 7,5°); điểm chấm là (M*, N), M* đã kể uốn dọc. "
     "Chấm chỉ để quan sát, FS kết luận lấy ở sheet KetQua, tính đúng tại β của từng tổ hợp. "
     "Góc đo từ trục M33 (M3) về M22 (M2), dùng |M3|, |M2| (tiết diện đối xứng). Chấm đỏ: tổ hợp có FS nhỏ nhất.")
r += 1
H = 18
GOC = [0, 15, 30, 45, 60, 75, 90]
# BD_NL: đường cong góc g ở cột 1+2g (M), 2+2g (N), hàng 4..42; chấm ở cột 16+3g (M), 17+3g (N), 18+3g (STT)


def col(n):
    s = ""
    while n:
        n, m = divmod(n - 1, 26); s = chr(65 + m) + s
    return s


NPT = 39  # 1 điểm kéo đúng tâm + 38 điểm k
charts = []
for g, a in enumerate(GOC):
    cm, cn = col(1 + 2 * g), col(2 + 2 * g)
    pm, pn = col(16 + 3 * g), col(17 + 3 * g)
    row_c, part = r + (g // 2) * H, ("L" if g % 2 == 0 else "R")
    t = f"β = {a}°" + (" (chỉ M3)" if a == 0 else " (chỉ M2)" if a == 90 else "")
    op(o="chart2", sh=RP, anchor=f"B{row_c}:G{row_c + H - 1}", part=part, name=f"BD_{a}", title=t,
       xlab="M (kN·m)", ylab="N (kN)", series=[
           {"name": "Khả năng chịu lực", "x": f"='{BD}'!${cm}$4:${cm}${3 + NPT}", "y": f"='{BD}'!${cn}$4:${cn}${3 + NPT}", "kind": "line"},
           {"name": "Tổ hợp", "x": f"='{BD}'!${pm}$4:${pm}$4", "y": f"='{BD}'!${pn}$4:${pn}$4", "kind": "pts"},
           {"name": "FS nhỏ nhất", "x": f"='{BD}'!$AO$4:$AO$4", "y": f"='{BD}'!$AO$4:$AO$4", "kind": "point"}])
row_c = r + 3 * H
mlast = 41
op(o="chart2", sh=RP, anchor=f"B{row_c}:G{row_c + H - 1}", part="R", name="BD_NH", title="Góc nguy hiểm nhất",
   xlab="M (kN·m)", ylab="N (kN)", series=[
       {"name": "Khả năng chịu lực", "x": f"='{TTQ}'!$AF$3:$AF${mlast}", "y": f"='{TTQ}'!$AC$3:$AC${mlast}", "kind": "line"},
       {"name": "Tia OB", "x": f"='{TTQ}'!$AU$9:$AU$10", "y": f"='{TTQ}'!$AV$9:$AV$10", "kind": "dash"},
       {"name": "Nội lực A", "x": f"='{TTQ}'!$AU$13:$AU$13", "y": f"='{TTQ}'!$AV$13:$AV$13", "kind": "point"}])
last_rp = row_c + H + 1
op(o="foot", sh=RP, a=f"B{last_rp}:G{last_rp}",
   v="Cách tính như sheet TinhCot (bản 1): biểu đồ bê tông, cốt thép hai đoạn thẳng (6.1.4.3, 6.2.4); tiết diện phẳng; bỏ qua bê tông chịu kéo; "
     "lưới 40×40 thớ; uốn dọc theo 8.1.2.4.2 với φL nhập ở mục I. Mỗi tổ hợp tính lại toàn bộ bằng công thức Excel (sheet ẩn TinhCot_NL, TT_NL).")
op(o="pbreak", sh=RP, row=row_c - 0)  # trang 3 bắt đầu ở hàng biểu đồ thứ 4

# ---------------- NoiLuc ----------------
op(o="header", sh=NL, logo="A1:A3", da="B:C", ngay="D:D", rev="E:E", nguoi="F:G", bar="B3:G3")
op(o="set", sh=NL, a="B5", v="NỘI LỰC CÁC TỔ HỢP — theo ETABS (kN, kN·m; P nén âm)", s="w_title")
op(o="merge", sh=NL, a="B5:G5")
op(o="set", sh=NL, a="B6", v="Chưa tính.", s="b_title"); op(o="merge", sh=NL, a="B6:G6")
op(o="name", n="NL_TienDo", ref=f"='{NL}'!$B$6")
op(o="set", sh=NL, a="B7", s="note",
   v="Dán từ hàng 9 trở xuống, không giới hạn số hàng. Mỗi hàng là một cặp nội lực. Thông số cột lấy ở sheet Report. Bấm nút Tính; Esc để dừng giữa chừng. Từ 80 tổ hợp trở lên, Excel tự mở thêm vài Excel ngầm để tính song song, nhanh hơn khoảng 1,5 lần (ô I8).")
op(o="merge", sh=NL, a="B7:G7")
op(o="set", sh=NL, a="I7", v="Số Excel chạy song song", s="note")
op(o="set", sh=NL, a="I8", v=0, s="in")
op(o="valid", sh=NL, a="I8", lst="0,1,2,3,4,5,6,7,8")
op(o="name", n="NL_SoExcel", ref=f"='{NL}'!$I$8")
op(o="set", sh=NL, a="I9", v="Tính cả Excel này. 0 = tự chọn theo CPU; 1 = chỉ Excel này", s="note")
op(o="block", sh=NL, a="B8", rows=[["Tên cột", "Vị trí (Station)", "Tổ hợp", "P (kN)", "M2 (kN·m)", "M3 (kN·m)"]], s="th")
op(o="block", sh=NL, a="B9", rows=[["C14", "Chân", "ULS05", -2022.7, 211.72, -13.27]], s="in")
op(o="set", sh=NL, a="E9", v=-2022.7, nf="0.00"); op(o="set", sh=NL, a="F9", v=211.72, nf="0.00"); op(o="set", sh=NL, a="G9", v=-13.27, nf="0.00")

# ---------------- KetQua ----------------
op(o="header", sh=KQ, logo="A1:A3", da="B:D", ngay="E:E", rev="F:F", nguoi="G:H", bar="B3:T3")
op(o="set", sh=KQ, a="B5", v="GÓC MÔ MEN VÀ HỆ SỐ AN TOÀN TỪNG TỔ HỢP", s="title")
op(o="set", sh=KQ, a="B6", v=f"='{RP}'!B6", s="note")
hdr = ["STT", "Dòng NoiLuc", "Tên cột", "Vị trí", "Tổ hợp", "P (kN)", "M2 (kN·m)", "M3 (kN·m)", "N = −P (kN)",
       "η phương X (M2)", "η phương Y (M3)", "M2* (kN·m)", "M3* (kN·m)", "M* (kN·m)", "β (độ)", "Biểu đồ (độ)",
       "Nu (kN)", "Mu (kN·m)", "FS", "Kết luận"]
op(o="block", sh=KQ, a="A7", rows=[hdr], s="th")
op(o="cf_ok", sh=KQ, a="T8:T1048576")

# ---------------- BD_NL ----------------
op(o="set", sh=BD, a="A1", v="Dấu hiện tại")
cells = []
for o in OPS1:
    if o.get("sh") == TC and o["o"] == "set" and o.get("s") in ("in", "in_l") and R_I < row_of(o["a"]) < R_II:
        cells.append(f"'{RP}'!{o['a']}")
stamp = "=" + '&"|"&'.join(cells) + f'&"|"&SUM({NL}!$E:$G)&"|"&SUMSQ({NL}!$E:$G)&"|"&COUNTA({NL}!$B:$G)'
op(o="set", sh=BD, a="B1", v=stamp)
op(o="set", sh=BD, a="A2", v="Dấu lần tính"); op(o="set", sh=BD, a="C2", v="Lúc")
for g, a in enumerate(GOC):
    op(o="set", sh=BD, a=f"{col(1 + 2 * g)}3", v=f"M {a}°"); op(o="set", sh=BD, a=f"{col(2 + 2 * g)}3", v=f"N {a}°")
    op(o="set", sh=BD, a=f"{col(16 + 3 * g)}3", v=f"M chấm {a}°"); op(o="set", sh=BD, a=f"{col(17 + 3 * g)}3", v=f"N chấm {a}°")
    op(o="set", sh=BD, a=f"{col(18 + 3 * g)}3", v=f"STT {a}°")
    op(o="set", sh=BD, a=f"{col(16 + 3 * g)}4", v="=NA()"); op(o="set", sh=BD, a=f"{col(17 + 3 * g)}4", v="=NA()")
op(o="set", sh=BD, a="AL3", v="M nguy hiểm"); op(o="set", sh=BD, a="AM3", v="N nguy hiểm"); op(o="set", sh=BD, a="AO3", v="trống")
op(o="set", sh=BD, a="AO4", v="=NA()")

# bản 4: chữ hướng dẫn theo cách tính mới
# đo 04/12/2026 (i5-14600KF): một Excel 0,065 s mỗi tổ hợp; 1 201 tổ hợp: một Excel 82 s, 5 Excel 31 s (mở 4 Excel ngầm
# mất khoảng 13 s), nên chỉ chạy song song từ 300 tổ hợp
NGUONG_SS4, HS_SS4, NGUONG_HOI4 = 300, 1.2, 5000
B7_BAN4 = ("Dán từ hàng 9 trở xuống, không giới hạn số hàng. Mỗi hàng là một cặp nội lực. Thông số cột lấy ở sheet Report. "
           "Bấm nút Tính; Esc để dừng giữa chừng. Mỗi tổ hợp tính bằng VBA, khoảng 0,07 giây. Từ 300 tổ hợp trở lên, Excel tự mở "
           "thêm vài Excel ngầm để tính song song (ô I8); 1 200 tổ hợp khoảng nửa phút.")
if BAN4:
    cu4, da4 = "Mỗi tổ hợp tính lại toàn bộ bằng công thức Excel (sheet ẩn TinhCot_NL, TT_NL).", 0
    for o in ops:
        if o.get("o") == "foot" and o.get("sh") == RP and cu4 in o["v"]:
            da4 += 1
            o["v"] = o["v"].replace(cu4, "Mỗi tổ hợp tính bằng VBA chép đúng từng công thức của TinhCot, TT; tổ hợp nguy hiểm nhất "
                                         "tính lại bằng công thức Excel (sheet ẩn TinhCot_NL, TT_NL) để đối chiếu.")
        if o.get("sh") == NL and o.get("a") == "B7":
            o["v"] = B7_BAN4
    assert da4 == 1, "bản 4: không thấy chữ chân trang Report"

spec = {"sheets_new": [NL, KQ, RP, TCQ, TTQ, BD], "hide": [TCQ, TTQ, BD], "ops": ops, "labels": LABELS,
        "widths": {RP: {"A": 12, "B": 40, "C": 16, "D": 13, "E": 13, "F": 9, "G": 34},
                   TCQ: {"A": 12, "B": 40, "C": 16, "D": 13, "E": 13, "F": 9, "G": 34},
                   NL: {"A": 12, "B": 16, "C": 16, "D": 24, "E": 13, "F": 13, "G": 13, "H": 3, "I": 16},
                   KQ: {"A": 6, "B": 8, "C": 10, "D": 10, "E": 14, "F": 10, "G": 10, "H": 10, "I": 10, "J": 9, "K": 9,
                        "L": 10, "M": 10, "N": 10, "O": 8, "P": 8, "Q": 10, "R": 10, "S": 8, "T": 10}},
        "numfmt": {KQ: {"F:I": "0.00", "J:K": "0.000", "L:N": "0.00", "O": "0.00", "P": "0", "Q:R": "0.0", "S": "0.000"}},
        "print": {RP: f"$A$1:$G${last_rp}", KQ: "$A$1:$T$60"}, "r_ket": r_ket}
json.dump(spec, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)

# ---------------- VBA ----------------
VBA = r'''' C01 ban 2: tinh nhieu to hop noi luc cot, vach bang dung cac cong thuc cua TinhCot/TT (ban sao an TinhCot_NL, TT_NL).
' Khong ghi vao TinhCot, TT. Moi to hop: ghi N, M3, M2 vao TinhCot_NL, Calculate, doc FS.
' Nhieu to hop: mo them vai Excel ngam (moi cai mo ban tam cua file nay). Bang NoiLuc chia thanh khoi KHOI dong; Excel nao
' ranh thi nhan khoi ke tiep (nhan bang cach tao thu muc k<so khoi>: ai tao duoc truoc thi lam). Cung cong thuc, ket qua ghi
' ra tep nhi phan, Excel chinh gop lai. Dong nao thieu thi Excel chinh tinh bu.
Option Explicit

#If VBA7 Then
Private Declare PtrSafe Function GetWindowThreadProcessId Lib "user32" (ByVal hwnd As LongPtr, lpdwProcessId As Long) As Long
Private Declare PtrSafe Function GetCurrentProcessId Lib "kernel32" () As Long
Private Declare PtrSafe Sub Sleep Lib "kernel32" (ByVal dwMilliseconds As Long)
#Else
Private Declare Function GetWindowThreadProcessId Lib "user32" (ByVal hwnd As Long, lpdwProcessId As Long) As Long
Private Declare Function GetCurrentProcessId Lib "kernel32" () As Long
Private Declare Sub Sleep Lib "kernel32" (ByVal dwMilliseconds As Long)
#End If

Private Const R0_NL As Long = 9
Private Const R0_KQ As Long = 8
Private Const NGUONG As Long = 1000
Private Const NGUONG_SS As Long = 80
Private Const CHO_TOI_DA As Double = 180
Private Const TEN_TAM As String = "C01_NL_tam.xlsm"
Private Const KHOI As Long = 5

' Excel chinh
Private mEsc As Boolean, mDangChay As Boolean
Private mXw() As Object, mPid() As Long, mNgay() As String, mTrang() As Long, mSoW As Long, mThuMucChay As String
' Excel ngam
Private mThuMuc As String, mSo As Long, mPidChinh As Long, mNgayChinh As String

Private Function Nm(ByVal s As String) As Range
    Set Nm = ThisWorkbook.Names(s).RefersToRange
End Function

Private Function LaSo(v As Variant) As Boolean
    LaSo = (VarType(v) = vbDouble Or VarType(v) = vbInteger Or VarType(v) = vbLong Or VarType(v) = vbSingle Or VarType(v) = vbCurrency)
End Function

Private Function GiayNay() As Double
    GiayNay = CDbl(Date) * 86400# + Timer
End Function

Private Sub DinhDangCham(se As Object, ByVal mau As Long, ByVal co As Long)
    se.ChartType = xlXYScatter
    se.MarkerStyle = xlMarkerStyleCircle: se.MarkerSize = co
    se.MarkerBackgroundColor = mau: se.MarkerForegroundColor = mau
    se.Format.Line.Visible = msoFalse
End Sub

Private Function DocNoiLuc(wsN As Worksheet) As Variant
    Dim lastR As Long, i As Long, j As Long
    lastR = R0_NL - 1
    For j = 2 To 7
        i = wsN.Cells(wsN.Rows.Count, j).End(xlUp).Row
        If i > lastR Then lastR = i
    Next j
    If lastR < R0_NL Then
        DocNoiLuc = Empty
    Else
        DocNoiLuc = wsN.Range(wsN.Cells(R0_NL, 2), wsN.Cells(lastR, 7)).Value2
    End If
End Function

' Tinh mot to hop (dong i cua bang NoiLuc) bang cong thuc TinhCot_NL/TT_NL, ghi 20 cot ket qua vao kq(i, .).
Private Function TinhDong(v As Variant, ByVal i As Long, kq() As Variant, ByVal fsyc As Double) As Boolean
    Dim p As Variant, m2 As Variant, m3 As Variant, m2s As Variant, m3s As Variant, md As Variant, fs As Variant, b As Double
    p = v(i, 4): m2 = v(i, 5): m3 = v(i, 6)
    kq(i, 1) = i: kq(i, 2) = R0_NL + i - 1
    kq(i, 3) = v(i, 1): kq(i, 4) = v(i, 2): kq(i, 5) = v(i, 3)
    kq(i, 6) = p: kq(i, 7) = m2: kq(i, 8) = m3
    If IsEmpty(p) And IsEmpty(m2) And IsEmpty(m3) Then
        kq(i, 1) = Empty: kq(i, 20) = ""
    ElseIf Not (LaSo(p) And LaSo(m2) And LaSo(m3)) Then
        kq(i, 20) = "KIỂM LẠI": kq(i, 19) = "Thiếu số"
    Else
        Nm("NL_N_Q").Value2 = -p: Nm("NL_M33_Q").Value2 = m3: Nm("NL_M22_Q").Value2 = m2
        Nm("TOHOP_Q").Value2 = CStr(v(i, 3)) & " — " & CStr(v(i, 1)) & " " & CStr(v(i, 2))
        Application.Calculate
        kq(i, 9) = -p
        kq(i, 10) = Nm("ETA_X_Q").Value2: kq(i, 11) = Nm("ETA_Y_Q").Value2
        m2s = Nm("NL_M22t_Q").Value2: m3s = Nm("NL_M33t_Q").Value2: md = Nm("NL_Md_Q").Value2
        kq(i, 12) = m2s: kq(i, 13) = m3s: kq(i, 14) = md
        If LaSo(m2s) And LaSo(m3s) Then
            If m2s = 0 And m3s = 0 Then b = 0 Else b = WorksheetFunction.Degrees(WorksheetFunction.Atan2(m3s, m2s))
            kq(i, 15) = b: kq(i, 16) = 15 * Int(b / 15 + 0.5)
        End If
        fs = Nm("KQ_FS_Q").Value2
        If LaSo(fs) Then
            kq(i, 17) = Nm("TT_NB_Q").Value2: kq(i, 18) = Nm("TT_MB_Q").Value2: kq(i, 19) = fs
            kq(i, 20) = IIf(fs >= fsyc, "OK", "Not OK")
        Else
            kq(i, 19) = "—": kq(i, 20) = "KIỂM LẠI"
        End If
    End If
    TinhDong = True
End Function

' ---------- tep trao doi giua Excel chinh va Excel ngam ----------
Private Sub GhiTep(ByVal tep As String, ByVal s As String)
    Dim f As Integer
    On Error GoTo Het
    f = FreeFile
    Open tep For Output As #f
    Print #f, s
    Close #f
    Exit Sub
Het:
    If Err.Number = 18 Then mEsc = True
    If f > 0 Then Close #f
End Sub

Private Function DocTep(ByVal tep As String) As String
    Dim f As Integer, s As String
    On Error GoTo Het
    If Len(Dir(tep)) = 0 Then Exit Function
    f = FreeFile
    Open tep For Input Access Read As #f
    If Not EOF(f) Then Line Input #f, s
    Close #f
    DocTep = s
    Exit Function
Het:
    If Err.Number = 18 Then mEsc = True
    If f > 0 Then Close #f
End Function

Private Function MaLoi(x As Variant) As Long
    Dim e As Variant
    For Each e In Array(2000, 2007, 2015, 2023, 2029, 2036, 2042, 2043, 2044, 2045, 2046, 2047, 2048, 2049, 2050)
        If x = CVErr(e) Then MaLoi = e: Exit Function
    Next e
    MaLoi = 2015
End Function

' ghi mot gia tri: so ghi du 8 byte (giu nguyen tung bit), chu ghi theo ma Unicode
Private Sub GhiGT(ByVal f As Integer, x As Variant)
    Dim t As Integer, d As Double, L As Long, k As Long, c As Integer, s As String
    If IsEmpty(x) Then
        t = 0: Put #f, , t
    ElseIf IsError(x) Then
        t = 3: L = MaLoi(x): Put #f, , t: Put #f, , L
    ElseIf LaSo(x) Then
        t = 1: d = CDbl(x): Put #f, , t: Put #f, , d
    ElseIf VarType(x) = vbBoolean Then
        t = 4: c = IIf(x, 1, 0): Put #f, , t: Put #f, , c
    Else
        s = CStr(x): t = 2: L = Len(s): Put #f, , t: Put #f, , L
        For k = 1 To L
            c = AscW(Mid$(s, k, 1)): Put #f, , c
        Next k
    End If
End Sub

Private Sub DocGT(ByVal f As Integer, x As Variant)
    Dim t As Integer, d As Double, L As Long, k As Long, c As Integer, s As String
    Get #f, , t
    Select Case t
    Case 0: x = Empty
    Case 1: Get #f, , d: x = d
    Case 3: Get #f, , L: x = CVErr(L)
    Case 4: Get #f, , c: x = (c <> 0)
    Case Else
        Get #f, , L: s = String$(L, " ")
        For k = 1 To L
            Get #f, , c: Mid$(s, k, 1) = ChrW(c)
        Next k
        x = s
    End Select
End Sub

Private Sub GhiKetQua(ByVal tep As String, kq() As Variant, da() As Boolean, ByVal soDa As Long)
    Dim f As Integer, i As Long, j As Long
    If Len(Dir(tep & ".tmp")) > 0 Then Kill tep & ".tmp"
    f = FreeFile
    Open tep & ".tmp" For Binary Access Write As #f
    Put #f, , soDa
    If soDa > 0 Then
        For i = LBound(da) To UBound(da)
            If da(i) Then
                Put #f, , i
                For j = 1 To 20: GhiGT f, kq(i, j): Next j
            End If
        Next i
    End If
    Close #f
    Name tep & ".tmp" As tep & ".bin"
End Sub

Private Function DocKetQua(ByVal tep As String, kq() As Variant, da() As Boolean) As Long
    Dim f As Integer, soDa As Long, k As Long, i As Long, j As Long, x As Variant
    On Error GoTo Het
    f = FreeFile
    Open tep For Binary Access Read As #f
    Get #f, , soDa
    For k = 1 To soDa
        Get #f, , i
        For j = 1 To 20
            DocGT f, x: kq(i, j) = x
        Next j
        da(i) = True
        DocKetQua = DocKetQua + 1
    Next k
    Close #f
    Exit Function
Het:
    If Err.Number = 18 Then mEsc = True
    If f > 0 Then Close #f
End Function

' Nhan khoi b: tao thu muc k<b>. MkDir loi neu da co nghia la Excel khac nhan roi.
Private Function NhanKhoi(ByVal tm As String, ByVal b As Long) As Boolean
    On Error GoTo Het
    MkDir tm & "k" & b
    NhanKhoi = True
    Exit Function
Het:
    If Err.Number = 18 Then mEsc = True
End Function

' ---------- tien trinh Excel ngam ----------
Private Function NgayTaoPid(ByVal pid As Long) As String
    Dim p As Object
    On Error GoTo Het
    For Each p In GetObject("winmgmts:\\.\root\cimv2").ExecQuery("SELECT CreationDate, Name FROM Win32_Process WHERE ProcessId=" & pid)
        If LCase(p.Name) = "excel.exe" Then NgayTaoPid = p.CreationDate
    Next p
    Exit Function
Het:
    If Err.Number = 18 Then mEsc = True
End Function

Private Sub DietPid(ByVal pid As Long, ByVal ngay As String)
    Dim p As Object
    On Error Resume Next
    If pid = 0 Or Len(ngay) = 0 Then Exit Sub
    For Each p In GetObject("winmgmts:\\.\root\cimv2").ExecQuery("SELECT * FROM Win32_Process WHERE ProcessId=" & pid)
        If p.CreationDate = ngay And LCase(p.Name) = "excel.exe" Then p.Terminate
    Next p
End Sub

Private Function ThuMucGoc() As String
    ThuMucGoc = Environ("TEMP") & "\C01_NL\"
End Function

Private Sub XoaThuMuc(ByVal tm As String)
    Dim ten As String, ds As String, e As Variant
    On Error Resume Next
    ten = Dir(tm & "*", vbDirectory)
    Do While Len(ten) > 0
        If ten <> "." And ten <> ".." Then ds = ds & ten & "|"
        ten = Dir()
    Loop
    For Each e In Split(ds, "|")
        If Len(e) > 0 Then
            If (GetAttr(tm & e) And vbDirectory) = vbDirectory Then RmDir tm & e Else Kill tm & e
        End If
    Next e
    RmDir Left$(tm, Len(tm) - 1)
End Sub

' So Excel ngam ghi vao C01_NL\excel_ngam.txt: pid Excel chinh|ngay tao|pid Excel ngam|ngay tao.
' Lan tinh sau don nhung Excel ngam ma Excel chinh cua no da tat (hoac chinh la Excel nay, lan truoc chua don het).
Private Sub DonExcelSot()
    Dim tep As String, f As Integer, s As String, giu As String, xoa As String, a() As String, toi As Long, ngayToi As String, ten As String, e As Variant
    On Error GoTo Het
    toi = GetCurrentProcessId: ngayToi = NgayTaoPid(toi)
    If Len(Dir(ThuMucGoc(), vbDirectory)) = 0 Then MkDir Left$(ThuMucGoc(), Len(ThuMucGoc()) - 1)
    tep = ThuMucGoc() & "excel_ngam.txt"
    If Len(Dir(tep)) > 0 Then
        f = FreeFile
        Open tep For Input As #f
        Do While Not EOF(f)
            Line Input #f, s
            a = Split(s, "|")
            If UBound(a) = 3 Then
                If (Val(a(0)) = toi And a(1) = ngayToi) Or NgayTaoPid(Val(a(0))) <> a(1) Then
                    DietPid Val(a(2)), a(3)
                Else
                    giu = giu & s & vbCrLf
                End If
            End If
        Loop
        Close #f: f = 0
        If Len(giu) = 0 Then Kill tep Else GhiTep tep, Left$(giu, Len(giu) - 2)
    End If
    ' thu muc tam cua lan truoc (ten: pid Excel chinh_gio)
    ten = Dir(ThuMucGoc() & "*", vbDirectory)
    Do While Len(ten) > 0
        If InStr(ten, "_") > 0 And InStr(ten, ".") = 0 Then xoa = xoa & ten & "|"
        ten = Dir()
    Loop
    For Each e In Split(xoa, "|")
        If Len(e) > 0 Then
            If Val(Split(e, "_")(0)) = toi Or Len(NgayTaoPid(Val(Split(e, "_")(0)))) = 0 Then XoaThuMuc ThuMucGoc() & e & "\"
        End If
    Next e
    Exit Sub
Het:
    If Err.Number = 18 Then mEsc = True
    If f > 0 Then Close #f
End Sub

Private Sub GhiDangKy(ByVal pid As Long, ByVal ngay As String)
    Dim f As Integer
    On Error Resume Next
    f = FreeFile
    Open ThuMucGoc() & "excel_ngam.txt" For Append As #f
    Print #f, GetCurrentProcessId & "|" & NgayTaoPid(GetCurrentProcessId) & "|" & pid & "|" & ngay
    Close #f
End Sub

Private Function MoExcel(ByVal tep As String, pid As Long, ngay As String, ByVal luong As Long) As Object
    Dim x As Object
    On Error GoTo Loi
    pid = 0: ngay = ""
    Set x = CreateObject("Excel.Application")
    GetWindowThreadProcessId x.hwnd, pid
    ngay = NgayTaoPid(pid)
    GhiDangKy pid, ngay
    x.Visible = False: x.DisplayAlerts = False: x.ScreenUpdating = False
    x.AutomationSecurity = 1
    If luong > 0 Then x.MultiThreadedCalculation.ThreadMode = xlThreadModeManual: x.MultiThreadedCalculation.ThreadCount = luong
    x.EnableEvents = False
    x.Workbooks.Open tep, 0, True
    Set MoExcel = x
    Exit Function
Loi:
    If Err.Number = 18 Then mEsc = True
    Resume Bo
Bo:
    On Error Resume Next
    If Not x Is Nothing Then x.DisplayAlerts = False: x.Quit
    Set x = Nothing
    DietPid pid, ngay
End Function

Private Function KhoiChay(x As Object, ByVal tm As String, ByVal so As Long) As Boolean
    On Error GoTo Loi
    x.Run "'" & TEN_TAM & "'!NL_HenChay", tm, so, CLng(GetCurrentProcessId), NgayTaoPid(GetCurrentProcessId)
    KhoiChay = True
    Exit Function
Loi:
    If Err.Number = 18 Then mEsc = True
End Function

' Dong cac Excel ngam. Cai nao chua xong (con dang chay macro) thi tat tien trinh luon, khong goi COM de khoi treo.
Private Sub DongTatCa()
    Dim w As Long, t As Double, con As Boolean
    On Error Resume Next
    For w = 1 To mSoW
        If mTrang(w) = 1 Or mTrang(w) = 3 Then DietPid mPid(w), mNgay(w)
    Next w
    For w = 1 To mSoW
        If Not mXw(w) Is Nothing Then
            If mTrang(w) <> 1 And mTrang(w) <> 3 Then
                mXw(w).DisplayAlerts = False
                mXw(w).MultiThreadedCalculation.ThreadMode = xlThreadModeAutomatic
                mXw(w).Workbooks(1).Close False
                mXw(w).Quit
            End If
            Set mXw(w) = Nothing
        End If
    Next w
    t = GiayNay()
    Do
        con = False
        For w = 1 To mSoW
            If mPid(w) <> 0 Then
                If NgayTaoPid(mPid(w)) = mNgay(w) And Len(mNgay(w)) > 0 Then con = True
            End If
        Next w
        If Not con Then Exit Do
        If GiayNay() - t > 10 Then
            NhatKy "Excel ngam chua tat sau 10 s: buoc tat"
            For w = 1 To mSoW: DietPid mPid(w), mNgay(w): Next w
            Exit Do
        End If
        DoEvents: Sleep 300
    Loop
    mSoW = 0
    DonExcelSot
    If Len(mThuMucChay) > 0 Then XoaThuMuc mThuMucChay
    mThuMucChay = ""
End Sub

' Nhat ky lan tinh gan nhat: tep nhat_ky.txt trong thu muc TEMP/C01_NL (de do tim cho cham, loi).
Private Sub NhatKy(ByVal s As String, Optional ByVal moi As Boolean = False)
    Static t0 As Double
    Dim f As Integer
    On Error GoTo Het
    If moi Then t0 = GiayNay()
    If Len(Dir(ThuMucGoc(), vbDirectory)) = 0 Then MkDir Left$(ThuMucGoc(), Len(ThuMucGoc()) - 1)
    f = FreeFile
    If moi Then Open ThuMucGoc() & "nhat_ky.txt" For Output As #f Else Open ThuMucGoc() & "nhat_ky.txt" For Append As #f
    Print #f, Format(GiayNay() - t0, "0.00") & vbTab & s
    Close #f
    Exit Sub
Het:
    If Err.Number = 18 Then mEsc = True
    If f > 0 Then Close #f
End Sub

Private Sub TraLuong(ByVal cheDo As Long, ByVal so As Long)
    On Error Resume Next
    If cheDo = xlThreadModeManual Then
        Application.MultiThreadedCalculation.ThreadMode = xlThreadModeManual
        Application.MultiThreadedCalculation.ThreadCount = so
    Else
        Application.MultiThreadedCalculation.ThreadMode = xlThreadModeAutomatic
    End If
End Sub

Private Function HoiDung() As Boolean
    HoiDung = (MsgBox("Dừng tính? Các tổ hợp đã tính vẫn được ghi.", vbYesNo + vbQuestion, "C01 nhiều tổ hợp") = vbYes)
End Function

' ---------- phan chay trong Excel ngam ----------
Public Sub NL_HenChay(ByVal tm As String, ByVal so As Long, ByVal pidChinh As Long, ByVal ngayChinh As String)
    mThuMuc = tm: mSo = so: mPidChinh = pidChinh: mNgayChinh = ngayChinh
    Application.OnTime Now, "'" & ThisWorkbook.Name & "'!NL_ChayPhan"
End Sub

Public Sub NL_ChayPhan()
    Dim v As Variant, kq() As Variant, da() As Boolean, i As Long, b As Long, n As Long, nB As Long, soDa As Long, fsyc As Double
    Dim t0 As Double, soKhoi As Long, dung As Boolean
    On Error GoTo Loi
    t0 = GiayNay()
    Application.ScreenUpdating = False: Application.EnableEvents = False
    Application.Calculation = xlCalculationManual
    v = DocNoiLuc(ThisWorkbook.Worksheets("NoiLuc"))
    fsyc = Nm("KQ_FSyc_Q").Value2
    n = UBound(v, 1): nB = (n + KHOI - 1) \ KHOI
    ReDim kq(1 To n, 1 To 20): ReDim da(1 To n)
    For b = 1 To nB
        If NgayTaoPid(mPidChinh) <> mNgayChinh Then Exit For
        If NhanKhoi(mThuMuc, b) Then
            soKhoi = soKhoi + 1
            For i = (b - 1) * KHOI + 1 To Application.Min(b * KHOI, n)
                If Len(Dir(mThuMuc & "dung.txt")) > 0 Then dung = True: Exit For
                If TinhDong(v, i, kq, fsyc) Then da(i) = True: soDa = soDa + 1
                GhiTep mThuMuc & "td" & mSo & ".txt", CStr(soDa)
            Next i
            If dung Then Exit For
        End If
    Next b
Ghi:
    On Error Resume Next
    GhiTep mThuMuc & "nk" & mSo & ".txt", soKhoi & " khoi, " & soDa & " dong trong " & Format(GiayNay() - t0, "0.0") & " s"
    GhiKetQua mThuMuc & "kq" & mSo, kq, da, soDa
    Application.OnTime Now + TimeSerial(0, 0, 30), "'" & ThisWorkbook.Name & "'!NL_CanhGac"
    Exit Sub
Loi:
    GhiTep mThuMuc & "loi" & mSo & ".txt", Err.Number & " " & Err.Description
    Resume Ghi
End Sub

' Excel ngam tu tat neu Excel chinh da tat ma chua kip dong no. Application.Quit khong du (Windows con giu ket noi COM
' toi Excel chinh da chet) nen tu ket thuc tien trinh cua minh; ban tam chi mo de doc, khong mat gi.
Public Sub NL_CanhGac()
    On Error Resume Next
    If NgayTaoPid(mPidChinh) <> mNgayChinh Then
        Application.DisplayAlerts = False
        DietPid GetCurrentProcessId, NgayTaoPid(GetCurrentProcessId)
        Application.Quit
    Else
        Application.OnTime Now + TimeSerial(0, 0, 30), "'" & ThisWorkbook.Name & "'!NL_CanhGac"
    End If
End Sub

' ---------- Excel chinh ----------
Public Sub TinhNhieuToHop()
    ChayNL True
End Sub

' soExcel: -1 lay o NL_SoExcel (0 = tu chon), 1 = mot Excel. thuDung: chi de kiem (gia lap bam Esc sau bay nhieu to hop).
Public Function ChayNL(Optional ByVal hoi As Boolean = True, Optional ByVal soExcel As Long = -1, Optional ByVal thuDung As Long = 0, Optional ByVal luong As Long = 0) As Long
    Dim wsN As Worksheet, wsK As Worksheet, wsB As Worksheet, wsR As Worksheet, wsT As Worksheet
    Dim calcCu As Long, n As Long, i As Long, j As Long, g As Long, k As Long, cnt As Long, w As Long, soW As Long, nTinh As Long
    Dim v As Variant, kq() As Variant, da() As Boolean, ok() As Boolean, map() As Long, pts() As Variant, ptsN(0 To 6) As Long
    Dim t0 As Double, t1 As Double, tg As Double, fsMin As Double, iMin As Long, dung As Boolean, daGuiDung As Boolean
    Dim a As Double, fsyc As Double, s As String, sCu As String, tm As String, x As Object, pid As Long, ngay As String
    Dim nB As Long, bKe As Long, iM As Long, hetM As Long, coViec As Boolean, tdCu() As String, tMoi() As Double, tong As Long, conChay As Long, soCon As Long, soPass As Long
    Dim rN As Range, rM3 As Range, rM2 As Range, rTH As Range, mSoMax As Long, mtCu As Long, mtSo As Long

    If mDangChay Then
        MsgBox "Đang tính, chờ lần tính trước xong.", vbExclamation, "C01 nhiều tổ hợp"
        Exit Function
    End If
    Set wsN = ThisWorkbook.Worksheets("NoiLuc"): Set wsK = ThisWorkbook.Worksheets("KetQua")
    Set wsB = ThisWorkbook.Worksheets("BD_NL"): Set wsR = ThisWorkbook.Worksheets("Report")
    Set wsT = ThisWorkbook.Worksheets("TT_NL")
    Set rN = Nm("NL_N_Q"): Set rM3 = Nm("NL_M33_Q"): Set rM2 = Nm("NL_M22_Q"): Set rTH = Nm("TOHOP_Q")

    v = DocNoiLuc(wsN)
    If IsEmpty(v) Then
        If hoi Then MsgBox "Sheet NoiLuc chưa có nội lực (từ hàng 9).", vbExclamation
        Exit Function
    End If
    n = UBound(v, 1)
    For i = 1 To n
        If LaSo(v(i, 4)) And LaSo(v(i, 5)) And LaSo(v(i, 6)) Then nTinh = nTinh + 1
    Next i

    ' So Excel cung tinh (ca Excel nay). Do tren may 20 luong (03/12/2026): ca may tinh nhanh nhat khoang 5 Excel x 2 luong,
    ' them Excel nua thi cham lai vi gianh bo nho. soW: so Excel ngam.
    If soExcel < 0 Then soExcel = Val(CStr(Nm("NL_SoExcel").Value2))
    If soExcel <= 0 Then soExcel = Val(Environ("NUMBER_OF_PROCESSORS")) \ 4
    If soExcel > 8 Then soExcel = 8
    soW = soExcel - 1
    If soW > nTinh \ 40 Then soW = nTinh \ 40
    If nTinh < NGUONG_SS Then soW = 0
    If soW < 0 Then soW = 0
    If soW > 0 And luong <= 0 Then luong = 2
    If luong < 1 Then luong = 1

    calcCu = Application.Calculation
    Application.Calculation = xlCalculationManual
    Application.EnableCancelKey = xlErrorHandler
    mDangChay = True: mEsc = False: mSoW = 0
    mtCu = Application.MultiThreadedCalculation.ThreadMode: mtSo = Application.MultiThreadedCalculation.ThreadCount
    On Error GoTo Loi
    wsN.Activate
    t0 = GiayNay()
    NhatKy "bat dau: " & n & " dong, " & nTinh & " to hop co so, toi da " & (soW + 1) & " Excel, moi Excel " & luong & " luong", True
    DonExcelSot
    fsyc = Nm("KQ_FSyc_Q").Value2
    ReDim kq(1 To n, 1 To 20): ReDim da(1 To n)

    ' 7 duong cong 0..90 do: N = 0 nen khong co uon doc, mo men dung goc.
    ' Sau duong cong dau: hoi neu qua nhieu to hop, roi mo cac Excel ngam (chung tinh trong luc dung tiep 6 duong cong).
    For g = 0 To 6
        a = g * 15 * WorksheetFunction.Pi() / 180
        rN.Value2 = 0: rM3.Value2 = Cos(a): rM2.Value2 = Sin(a): rTH.Value2 = "Biểu đồ " & (g * 15) & "°"
        t1 = Timer
        Application.Calculate
        If g = 0 Then tg = Timer - t1
        wsB.Range(wsB.Cells(4, 1 + 2 * g), wsB.Cells(42, 1 + 2 * g)).Value2 = wsT.Range("AF3:AF41").Value2
        wsB.Range(wsB.Cells(4, 2 + 2 * g), wsB.Cells(42, 2 + 2 * g)).Value2 = wsT.Range("AC3:AC41").Value2
        wsN.Range("B6").Value2 = "Đang dựng biểu đồ " & (g * 15) & "°" & IIf(mSoW > 0, " (" & mSoW & " Excel ngầm đang tính)...", "...")
        DoEvents
        If g = 0 Then
            If tg < 0.05 Then tg = 0.05
            If hoi And n > NGUONG Then
                If MsgBox("Có " & Format(n, "#,##0") & " tổ hợp (trên " & NGUONG & ")." & vbLf & _
                          "Thời gian dự kiến khoảng " & Format(n * tg * IIf(soW > 0, 2.3 / (soW + 1), 1) / 60 + IIf(soW > 0, 0.1 * soW, 0), "0") & _
                          " phút" & IIf(soW > 0, " (" & (soW + 1) & " Excel chạy song song)", "") & "." & vbLf & vbLf & "Tiếp tục tính?", _
                          vbYesNo + vbExclamation, "C01 nhiều tổ hợp") <> vbYes Then
                    wsN.Range("B6").Value2 = "Đã hủy, chưa tính."
                    GoTo Xong
                End If
            End If
            If soW > 0 Then
                tm = ThuMucGoc() & GetCurrentProcessId & "_" & Format(Now, "hhnnss") & "\"
                If Len(Dir(tm, vbDirectory)) = 0 Then MkDir Left$(tm, Len(tm) - 1)
                mThuMucChay = tm
                NhatKy "duong cong 0 do: " & Format(tg, "0.00") & " s"
                ThisWorkbook.SaveCopyAs tm & TEN_TAM
                Application.MultiThreadedCalculation.ThreadMode = xlThreadModeManual
                Application.MultiThreadedCalculation.ThreadCount = luong
                NhatKy "da luu ban tam"
                ReDim mXw(1 To soW): ReDim mPid(1 To soW): ReDim mNgay(1 To soW): ReDim mTrang(1 To soW)
                ReDim tdCu(1 To soW): ReDim tMoi(1 To soW)
                For w = 1 To soW
                    If mEsc Then
                        mEsc = False
                        If HoiDung() Then dung = True
                    End If
                    If dung Then Exit For
                    s = "Đang mở Excel chạy song song " & w & "/" & soW & "..."
                    wsN.Range("B6").Value2 = s: Application.StatusBar = s
                    DoEvents
                    t1 = GiayNay()
                    Set x = MoExcel(tm & TEN_TAM, pid, ngay, luong)
                    If x Is Nothing Then Exit For
                    mSoW = w: Set mXw(w) = x: mPid(w) = pid: mNgay(w) = ngay: tMoi(w) = GiayNay()
                    If KhoiChay(x, tm, w) Then mTrang(w) = 1 Else mTrang(w) = 0
                    NhatKy "Excel ngam " & w & ": mo " & Format(GiayNay() - t1, "0.0") & " s, chay " & mTrang(w)
                    Set x = Nothing
                Next w
            End If
        End If
    Next g

    ' cho cac Excel ngam
    NhatKy "xong 7 duong cong"
    If mSoW > 0 Then
        t1 = GiayNay(): sCu = "": nB = (n + KHOI - 1) \ KHOI: bKe = 0: iM = 0
        Do
            ' Excel chinh cung nhan khoi nhu cac Excel ngam
            coViec = False
            If Not dung Then
                If iM = 0 Or iM > hetM Then
                    iM = 0
                    Do While bKe <= nB
                        bKe = bKe + 1
                        If bKe <= nB Then
                            If NhanKhoi(tm, bKe) Then
                                iM = (bKe - 1) * KHOI + 1: hetM = Application.Min(bKe * KHOI, n)
                                Exit Do
                            End If
                        End If
                    Loop
                End If
                If iM > 0 And iM <= hetM Then
                    If TinhDong(v, iM, kq, fsyc) Then da(iM) = True: soPass = soPass + 1
                    iM = iM + 1: coViec = True
                End If
            End If
            conChay = 0: tong = soPass
            For w = 1 To mSoW
                If mTrang(w) = 1 Then
                    If Len(Dir(tm & "kq" & w & ".bin")) > 0 Then
                        mTrang(w) = 2: tdCu(w) = DocTep(tm & "td" & w & ".txt")
                    Else
                        s = DocTep(tm & "td" & w & ".txt")
                        If s <> tdCu(w) Then tdCu(w) = s: tMoi(w) = GiayNay()
                        If GiayNay() - tMoi(w) > CHO_TOI_DA Then mTrang(w) = 3 Else conChay = conChay + 1
                    End If
                End If
                tong = tong + Val(tdCu(w))
            Next w
            If mEsc Then
                mEsc = False
                If HoiDung() Then dung = True
            End If
            If thuDung > 0 And tong >= thuDung Then dung = True
            If dung And Not daGuiDung Then GhiTep tm & "dung.txt", "1": daGuiDung = True
            If conChay = 0 And (dung Or Not coViec) Then Exit Do
            s = "Đang tính " & Format(tong, "#,##0") & "/" & Format(n, "#,##0") & " (" & Format(tong / n, "0.0%") & ") bằng " & (mSoW + 1) & " Excel song song"
            If tong > 0 Then s = s & ", còn khoảng " & Format((n - tong) * (GiayNay() - t1) / tong / 60, "0.0") & " phút"
            s = s & IIf(dung, ". Đang dừng...", ". Esc để dừng.")
            If s <> sCu Then wsN.Range("B6").Value2 = s: Application.StatusBar = s: sCu = s
            DoEvents
            If Not coViec Then Sleep 200: DoEvents
        Loop
        NhatKy "het cho; Excel chinh da tinh " & soPass
        For w = 1 To mSoW
            NhatKy "Excel ngam " & w & ": trang thai " & mTrang(w) & ", " & DocTep(tm & "nk" & w & ".txt") & " " & DocTep(tm & "loi" & w & ".txt")
            If mTrang(w) = 2 Then DocKetQua tm & "kq" & w & ".bin", kq, da
        Next w
        wsN.Range("B6").Value2 = "Đang đóng các Excel ngầm...": DoEvents
        mSoMax = mSoW
        DongTatCa
        NhatKy "da dong Excel ngam"
    End If

    TraLuong mtCu, mtSo
    ' tinh trong Excel nay: toan bo (mot Excel) hoac cac dong con thieu
    soCon = 0
    For i = 1 To n
        If Not da(i) Then soCon = soCon + 1
    Next i
    t1 = GiayNay(): soPass = 0
    For i = 1 To n
        If dung Then Exit For
        If Not da(i) Then
            da(i) = TinhDong(v, i, kq, fsyc)
            soPass = soPass + 1
            If thuDung > 0 And soPass >= thuDung Then dung = True
            If soPass Mod 5 = 0 Or soPass = soCon Then
                s = IIf(soCon < n, "Đang tính bù " & Format(soPass, "#,##0") & "/" & Format(soCon, "#,##0") & " tổ hợp còn thiếu", _
                    "Đang tính " & Format(soPass, "#,##0") & "/" & Format(n, "#,##0") & " (" & Format(soPass / n, "0.0%") & ")") & _
                    ", còn khoảng " & Format((soCon - soPass) * (GiayNay() - t1) / soPass / 60, "0.0") & " phút. Esc để dừng."
                wsN.Range("B6").Value2 = s: Application.StatusBar = s
                DoEvents
            End If
        End If
    Next i

    NhatKy "tinh bu " & soPass & " dong"
    ' tong hop
    ReDim ok(1 To n): ReDim map(1 To n)
    iMin = 0: fsMin = 1E+300: cnt = 0
    For i = 1 To n
        If da(i) Then
            cnt = cnt + 1: map(i) = cnt
            If LaSo(kq(i, 19)) Then
                ok(i) = LaSo(kq(i, 14))
                If kq(i, 19) < fsMin Then fsMin = kq(i, 19): iMin = i
            End If
        End If
    Next i

    ' ghi KetQua
    With wsK.Range("A" & R0_KQ & ":T" & Application.Max(R0_KQ, wsK.Cells(wsK.Rows.Count, 1).End(xlUp).Row, wsK.Cells(wsK.Rows.Count, 20).End(xlUp).Row))
        .ClearContents: .Interior.ColorIndex = xlNone: .Font.Bold = False: .Borders.LineStyle = xlNone
    End With
    If cnt > 0 Then
        Dim outA() As Variant
        ReDim outA(1 To cnt, 1 To 20)
        For i = 1 To n
            If da(i) Then
                For j = 1 To 20: outA(map(i), j) = kq(i, j): Next j
            End If
        Next i
        With wsK.Range("A" & R0_KQ).Resize(cnt, 20)
            .Value2 = outA
            .Borders.LineStyle = xlContinuous: .Borders.Color = RGB(224, 224, 220)
            .HorizontalAlignment = xlCenter
        End With
        If iMin > 0 Then
            With wsK.Range("A" & (R0_KQ + map(iMin) - 1) & ":S" & (R0_KQ + map(iMin) - 1))
                .Interior.Color = RGB(253, 234, 230): .Font.Bold = True
            End With
        End If
    End If

    ' cham len 7 bieu do
    wsB.Range("P4:AJ" & Application.Max(4, wsB.Cells(wsB.Rows.Count, 16).End(xlUp).Row + n + 5)).ClearContents
    ReDim pts(1 To Application.Max(cnt, 1), 0 To 20)
    For g = 0 To 6: ptsN(g) = 0: Next g
    For i = 1 To n
        If ok(i) Then
            g = kq(i, 16) / 15
            ptsN(g) = ptsN(g) + 1
            pts(ptsN(g), 3 * g) = kq(i, 14): pts(ptsN(g), 3 * g + 1) = kq(i, 9): pts(ptsN(g), 3 * g + 2) = kq(i, 1)
        End If
    Next i
    j = 1
    For g = 0 To 6
        If ptsN(g) > j Then j = ptsN(g)
    Next g
    Dim outP() As Variant
    ReDim outP(1 To j, 1 To 21)
    For i = 1 To j
        For g = 0 To 20
            If i <= ptsN(g \ 3) Then outP(i, g + 1) = pts(i, g) Else outP(i, g + 1) = Empty
        Next g
    Next i
    wsB.Range("P4").Resize(j, 21).Value2 = outP
    For g = 0 To 6
        If ptsN(g) = 0 Then
            wsB.Cells(4, 16 + 3 * g).Formula = "=NA()": wsB.Cells(4, 17 + 3 * g).Formula = "=NA()"
        End If
        With wsR.ChartObjects("BD_" & (g * 15)).Chart
            .SeriesCollection(2).XValues = wsB.Range(wsB.Cells(4, 16 + 3 * g), wsB.Cells(3 + Application.Max(1, ptsN(g)), 16 + 3 * g))
            .SeriesCollection(2).Values = wsB.Range(wsB.Cells(4, 17 + 3 * g), wsB.Cells(3 + Application.Max(1, ptsN(g)), 17 + 3 * g))
            .SeriesCollection(3).XValues = wsB.Range("AO4"): .SeriesCollection(3).Values = wsB.Range("AO4")
            DinhDangCham .SeriesCollection(2), RGB(26, 95, 158), 4
            DinhDangCham .SeriesCollection(3), RGB(255, 49, 0), 8
            .ChartTitle.Text = "β = " & (g * 15) & "°" & IIf(g = 0, " (chỉ M3)", IIf(g = 6, " (chỉ M2)", "")) & " · " & ptsN(g) & " tổ hợp"
        End With
    Next g

    ' to hop nguy hiem nhat: cham do va dua vao TinhCot_NL cho bieu do thu 8
    If iMin > 0 Then
        g = kq(iMin, 16) / 15
        wsB.Range("AL4").Value2 = kq(iMin, 14): wsB.Range("AM4").Value2 = kq(iMin, 9)
        With wsR.ChartObjects("BD_" & (g * 15)).Chart
            .SeriesCollection(3).XValues = wsB.Range("AL4"): .SeriesCollection(3).Values = wsB.Range("AM4")
            DinhDangCham .SeriesCollection(3), RGB(255, 49, 0), 8
        End With
        rN.Value2 = -kq(iMin, 6): rM3.Value2 = kq(iMin, 8): rM2.Value2 = kq(iMin, 7)
        rTH.Value2 = CStr(kq(iMin, 5)) & " — " & CStr(kq(iMin, 3)) & " " & CStr(kq(iMin, 4))
        Application.Calculate
        wsR.ChartObjects("BD_NH").Chart.ChartTitle.Text = "Góc nguy hiểm nhất β = " & Format(kq(iMin, 15), "0.0") & "° · " & _
            CStr(kq(iMin, 5)) & " " & CStr(kq(iMin, 3)) & " " & CStr(kq(iMin, 4)) & " · FS = " & Format(kq(iMin, 19), "0.000")
    Else
        wsB.Range("AL4:AM4").ClearContents
        wsR.ChartObjects("BD_NH").Chart.ChartTitle.Text = "Không có tổ hợp tính được FS"
    End If

    Application.Calculate
    wsB.Range("B2").Value2 = IIf(dung, "dừng giữa chừng", wsB.Range("B1").Value2)
    wsB.Range("D2").Value2 = Now
    s = IIf(dung, "Đã dừng, có kết quả ", "Xong ") & Format(cnt, "#,##0") & "/" & Format(n, "#,##0") & " tổ hợp trong " & _
        Format((GiayNay() - t0) / 60, "0.0") & " phút" & IIf(mSoMax > 0, " (" & (mSoMax + 1) & " Excel song song)", "") & "."
    wsN.Range("B6").Value2 = s
    NhatKy s
    ChayNL = cnt
Xong:
    TraLuong mtCu, mtSo
    Application.StatusBar = False
    Application.Calculation = calcCu
    Application.EnableCancelKey = xlInterrupt
    mDangChay = False
    If hoi Then MsgBox wsN.Range("B6").Value2, vbInformation, "C01 nhiều tổ hợp"
    Exit Function
Loi:
    If Err.Number = 18 Then
        If HoiDung() Then dung = True
        Resume Next
    End If
    s = "Lỗi " & Err.Number & ": " & Err.Description
    DongTatCa
    TraLuong mtCu, mtSo
    Application.StatusBar = False
    Application.Calculation = calcCu
    Application.EnableCancelKey = xlInterrupt
    mDangChay = False
    MsgBox s, vbCritical, "C01 nhiều tổ hợp"
End Function
'''


def vb_lit(m):
    s = m.group(1)
    if all(ord(ch) < 128 for ch in s):
        return m.group(0)
    parts, buf = [], ""
    for ch in s:
        if ord(ch) < 128:
            buf += ch
        else:
            if buf:
                parts.append('"' + buf + '"'); buf = ""
            parts.append(f"ChrW({ord(ch)})")
    if buf:
        parts.append('"' + buf + '"')
    return "(" + " & ".join(parts) + ")"


if BAN4:
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import vba_ban4
    VBA = vba_ban4.ap_dung(VBA, nguong_ss=NGUONG_SS4, hs_ss=HS_SS4, nguong_hoi=NGUONG_HOI4)

lines = []
for ln in VBA.splitlines():
    if ln.lstrip().startswith("'"):
        lines.append(ln); continue
    lines.append(re.sub(r'"((?:[^"]|"")*)"', vb_lit, ln))
code = "\r\n".join(lines) + "\r\n"
assert all(ord(ch) < 128 for ch in code), "VBA còn ký tự ngoài ASCII"
for _ln in code.splitlines():
    assert not re.match(r"^[a-z_]+\.txt", _ln.strip()), "dòng chú thích VBA bị gãy: " + _ln
assert max(len(x) for x in code.splitlines()) < 1000
open(sys.argv[3], "w", encoding="ascii", newline="").write(code)
print("ops", len(ops), "Report hàng cuối", last_rp, "η hàng", R_ETA, "tổ hợp hàng", R_TH)
