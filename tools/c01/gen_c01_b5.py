r"""Sinh spec và VBA cho C01 bản 5 (chỉ cột; nhiều tổ hợp; mọi lực dọc theo dấu ETABS: âm là nén).

  python -I tools/c01/gen_c01_b5.py <spec_b5.json> <c01_b5.bas>

Bản 5 dựng bằng cách vá file bản 4 (tools/c01/dung_ban5.ps1); ở đó chỉ dùng mã VBA <c01_b5.bas> sinh ra ở đây,
còn nhãn, điều khoản, công thức của file này được ke_hoach_ban5.py đọc lại. Spec chỉ để tham khảo bố cục.

Sheet:
  TinhCot, TT        bảng tính tay độc lập (một cặp nội lực nhập tay), công thức Excel.
  THDL, 00_ThongTin  bảng vật liệu, thông tin bảng tính.
  NoiLuc             dán nguyên bảng ETABS "Element Forces - Columns" (cả hàng tiêu đề) từ ô A11.
  KetQua             kết quả từng tổ hợp (VBA ghi).
  Report             thông số cột (nhập), kết quả tổng hợp, 8 biểu đồ tương tác (số liệu ở BD_NL).
  TinhCot_NL         kiểm tay một tổ hợp: chọn Tầng, Cột, Vị trí, Tổ hợp; nội lực lấy từ NoiLuc; công thức Excel.
  TT_NL (ẩn)         phần tính của TinhCot_NL.
  TD_NL (ẩn)         thông số, vật liệu (nối Report), lưới thớ bê tông, tọa độ thép. VBA chỉ đọc sheet này.
  BD_NL (ẩn)         số liệu 8 biểu đồ (VBA ghi), danh sách chọn của TinhCot_NL.
Cách tính giữ nguyên bản 1–4: TCVN 5574:2018 Điều 8.1.2.7, lưới 40×40 thớ, uốn dọc theo 8.1.2.4.2.
"""
import ast
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent

TC, TT, TH, TI = "TinhCot", "TT", "THDL", "00_ThongTin"
NL, KQ, RP, TCQ, TTQ, TDQ, BD = "NoiLuc", "KetQua", "Report", "TinhCot_NL", "TT_NL", "TD_NL", "BD_NL"
TCVN = "TCVN 5574:2018 – "
NF = 40          # lưới thớ NF×NF
NB = 200         # số hàng thép tối đa
NIN, NOUT = 18, 12
KS = [0.01, 0.02, 0.035, 0.05, 0.07, 0.09, 0.11, 0.13, 0.15, 0.18, 0.21, 0.24, 0.27, 0.3, 0.34, 0.38, 0.42, 0.46, 0.5,
      0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.06, 1.13, 1.22, 1.35, 1.55, 1.9, 2.6, 4.5, 20]
R0_NL = 11       # NoiLuc: dán bảng ETABS từ hàng này
H_BD = 27        # số hàng cho một cặp biểu đồ vuông

ops = []


def op(**k):
    ops.append(k)


def name(n, ref):
    op(o="name", n=n, ref=ref)


def col(n):
    s = ""
    while n:
        n, m = divmod(n - 1, 26)
        s = chr(65 + m) + s
    return s


def F(s, suf):
    """Thay {Ten} trong công thức bằng tên vùng (thêm hậu tố suf)."""
    return re.sub(r"\{([A-Za-z_0-9]+)\}", lambda m: m.group(1) + suf, s)


# =====================================================================================================
# 00_ThongTin, THDL (như bản 1)
# =====================================================================================================
op(o="header", sh=TI, logo="A1:A3", da="B:C", ngay="D:D", rev="E:E", nguoi="F:G", bar="B3:G3")
info = [("Mã dự án", "DA_Ma", "—"), ("Tên dự án", "DA_Ten", "Tên dự án"), ("Mã bảng tính", "BT_Ma", "C01"),
        ("Tên bảng tính", "BT_Ten", "Nén uốn xiên cột (bản 5)"), ("Ngày lập", "BT_Ngay", "=TODAYDATE"),
        ("Rev", "BT_Rev", 0), ("Người lập", "BT_NguoiLap", "=USERNAME")]
op(o="set", sh=TI, a="B5", v="THÔNG TIN BẢNG TÍNH", s="title")
for i, (lab, nm, v) in enumerate(info):
    r = 6 + i
    op(o="set", sh=TI, a=f"B{r}", v=lab, s="border")
    op(o="set", sh=TI, a=f"C{r}", v=v, s="in", nf=("dd/mm/yyyy" if nm == "BT_Ngay" else ("00" if nm == "BT_Rev" else None)))
    name(nm, f"='{TI}'!$C${r}")
op(o="set", sh=TI, a="B14", v="Ghi chú: header các sheet lấy từ các ô trên (kiến trúc v1.2 mục 4.5).", s="note")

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


# =====================================================================================================
# Phiếu tính (TinhCot, TinhCot_NL) và mục I của Report
# =====================================================================================================
class Phieu:
    def __init__(self, sh):
        self.sh, self.r, self.rows = sh, 5, {}

    def nxt(self, n=1):
        self.r += n

    def title(self, t):
        sh, r = self.sh, self.r
        op(o="set", sh=sh, a=f"B{r}", v=t, s="w_h1")
        op(o="merge", sh=sh, a=f"B{r}:G{r}")
        op(o="style", sh=sh, a=f"B{r}:G{r}", s="w_h1")
        self.nxt()

    def grp(self, t):
        sh, r = self.sh, self.r
        op(o="set", sh=sh, a=f"B{r}", v=t, s="grp")
        op(o="merge", sh=sh, a=f"B{r}:G{r}")
        op(o="style", sh=sh, a=f"B{r}:G{r}", s="grp")
        self.nxt()

    def line(self, key, lab, sym, v, unit="", note="", s="calc", nf=None, v2=None, s2=None, wide=False):
        sh, r = self.sh, self.r
        op(o="set", sh=sh, a=f"B{r}", v=lab, s="b_l")
        op(o="set", sh=sh, a=f"C{r}", v=sym, s="sym")
        op(o="set", sh=sh, a=f"D{r}", v=v, s=s, nf=nf)
        if wide:
            op(o="merge", sh=sh, a=f"D{r}:G{r}")
            op(o="style", sh=sh, a=f"D{r}:G{r}", s=("in_l" if s == "in" else "calc"))
        else:
            op(o="set", sh=sh, a=f"E{r}", v=("" if v2 is None else v2), s=(s2 or s) if v2 is not None else "b_c", nf=nf)
            op(o="set", sh=sh, a=f"F{r}", v=unit, s="b_c")
            op(o="set", sh=sh, a=f"G{r}", v=note, s="note_b")
        if key:
            self.rows[key] = r
        self.nxt()
        return r


# Các dòng mục I (nhóm 1–4). kind: "in" ô nhập; "f" công thức. Công thức viết với {Ten}; v2 cho cột E.
# (key, nhãn, ký hiệu, giá trị, giá trị 2, đơn vị, điều khoản, kind, nf, valid, tên vùng D, tên vùng E)
NHOM = [
    ("Nhóm 1 – Vật liệu", [
        ("CapBT", "Cấp độ bền chịu nén của bê tông", "B", "B22.5", None, "", TCVN + "Bảng 7, Bảng 10. B22.5 nội suy giữa B20 và B25", "in", None, "=BT_DS", "VL_CapBT", None),
        ("Rb0", "Cường độ chịu nén tính toán (bảng)", "Rb", "=VLOOKUP({VL_CapBT},BT_Bang,3,0)", None, "MPa", TCVN + "Bảng 7", "f", "0.00", None, None, None),
        ("Rbt", "Cường độ chịu kéo tính toán (tham khảo)", "Rbt", "=VLOOKUP({VL_CapBT},BT_Bang,4,0)", None, "MPa", TCVN + "Bảng 7. Không dùng: bỏ qua bê tông chịu kéo (Điều 8.1.2.2.1)", "f", "0.000", None, None, None),
        ("Eb", "Mô đun đàn hồi ban đầu của bê tông", "Eb", "=VLOOKUP({VL_CapBT},BT_Bang,5,0)", None, "MPa", TCVN + "Bảng 10", "f", "0", None, "VL_Eb", None),
        ("gb", "Hệ số điều kiện làm việc của bê tông", "γb1 | γb3", 1.0, 0.85, "", TCVN + "Điều 6.1.2.3: γb1 = 0,9 khi chỉ có tải dài hạn; γb3 = 0,85 khi đổ bê tông theo phương đứng, mỗi lớp dày trên 1,5 m", "in", None, None, "VL_gb1", "VL_gb3"),
        ("Rb", "Cường độ chịu nén dùng tính", "Rb·γb1·γb3", "=VLOOKUP({VL_CapBT},BT_Bang,3,0)*{VL_gb1}*{VL_gb3}", None, "MPa", TCVN + "Điều 6.1.2.3", "f", "0.000", None, "VL_Rb", None),
        ("Thep", "Mác thép dọc", "", "CB500-V", None, "", TCVN + "Bảng 13", "in", None, "=Thep_DS", "VL_Thep", None),
        ("NganHan", "Tổ hợp có tải tạm thời ngắn hạn", "", "Có", None, "", TCVN + "Bảng 13: Có thì Rsc lấy giá trị trong ngoặc (tải ngắn hạn)", "in", None, "Có,Không", "VL_NganHan", None),
        ("Rs", "Cường độ chịu kéo tính toán của cốt thép", "Rs", "=VLOOKUP({VL_Thep},Thep_Bang,2,0)", None, "MPa", TCVN + "Bảng 13", "f", "0", None, "VL_Rs", None),
        ("Rsc", "Cường độ chịu nén tính toán của cốt thép", "Rsc", '=VLOOKUP({VL_Thep},Thep_Bang,IF({VL_NganHan}="Có",4,3),0)', None, "MPa", TCVN + "Bảng 13", "f", "0", None, "VL_Rsc", None),
        ("Es", "Mô đun đàn hồi của cốt thép", "Es", "=VLOOKUP({VL_Thep},Thep_Bang,5,0)", None, "MPa", TCVN + "Điều 6.2.3.3", "f", "0", None, "VL_Es", None),
        ("eps1", "Biến dạng của bê tông: εb0 | εb1,red", "εb0 | εb1,red", "={EPS_b0}", "={EPS_b1}", "", TCVN + "Điều 6.1.3.2; Điều 6.1.4.3", "f", "0.0000", None, None, None),
        ("eps2", "Biến dạng giới hạn: bê tông εb2 | cốt thép εs,u", "εb2 | εs,u", "={EPS_b2}", "={EPS_su}", "", TCVN + "Điều 6.1.4.2; Điều 8.1.2.7.11", "f", "0.0000", None, None, None),
    ]),
    ("Nhóm 2 – Tiết diện và cốt thép", [
        ("Cx", "Cạnh theo phương X = t2 ETABS (đi với M2)", "Cx (t2)", 400, None, "mm", "", "in", None, None, "TD_Cx", None),
        ("Cy", "Cạnh theo phương Y = t3 ETABS (đi với M3)", "Cy (t3)", 600, None, "mm", "", "in", None, None, "TD_Cy", None),
        ("c", "Lớp bê tông bảo vệ (tới mép thép dọc)", "c", 30, None, "mm", "", "in", None, None, "TD_c", None),
        ("nXY", "Số thanh trên một cạnh song song X | song song Y", "nX | nY", 3, 4, "thanh", "Gồm cả thanh góc. Ví dụ cột 200×500 đặt 2 thanh theo cạnh 200, 5 thanh theo cạnh 500: nhập 2 | 5", "in", None, None, "TD_nX", "TD_nY"),
        ("d", "Đường kính thép dọc", "d", 20, None, "mm", "", "in", None, None, "TD_d", None),
        ("A", "Diện tích bê tông", "A", "={TD_Cx}*{TD_Cy}", None, "mm²", "", "f", "#,##0", None, None, None),
        ("n", "Số thanh thép dọc", "n", '=COUNTIF({B_A},">0")', None, "thanh", "", "f", "0", None, None, None),
        ("As", "Diện tích cốt thép dọc", "As,tot", "=SUM({B_A})", None, "mm²", "", "f", "#,##0", None, None, None),
        ("mu", "Hàm lượng cốt thép", "μ", "=SUM({B_A})/({TD_Cx}*{TD_Cy})", None, "", "", "f", "0.00%", None, None, None),
    ]),
    ("Nhóm 3 – Chiều dài tính toán", [
        ("H", "Chiều cao tầng (chiều dài cấu kiện)", "H", 3300, None, "mm", "", "in", None, None, "TD_H", None),
        ("psi", "Hệ số chiều dài tính toán: uốn theo X | theo Y", "ψx | ψy", 0.8, 0.8, "", TCVN + "Điều 8.1.2.4.4", "in", None, None, "TD_PsiX", "TD_PsiY"),
        ("L0", "Chiều dài tính toán: theo X | theo Y", "L0 = ψ·H", "={TD_PsiX}*{TD_H}", "={TD_PsiY}*{TD_H}", "mm", TCVN + "Điều 8.1.2.4.4", "f", "0", None, None, None),
    ]),
    ("Nhóm 4 – Thông số khác", [
        ("PhiL", "Hệ số kể đến thời hạn tác dụng của tải trọng", "φL", 2.0, None, "", TCVN + "CT (48): φL = 1 + ML1/ML, không lớn hơn 2. Nhập trực tiếp", "in", None, None, "TD_PhiL", None),
        ("E0Hai", "Lệch tâm ngẫu nhiên áp cho cả hai phương", "", "Có", None, "", TCVN + "Điều 8.1.2.2.4. Không: phương có M = 0 lấy e0 = 0 (quy ước của bảng tính)", "in", None, "Có,Không", "TD_E0Hai", None),
        ("FSyc", "Hệ số an toàn yêu cầu", "[FS]", 1.0, None, "", "Quy ước của bảng tính", "in", None, None, "KQ_FSyc", None),
    ]),
]


def muc_I(p, mode):
    """mode: TC (nhập tay, tên không hậu tố), RP (Report: ô nhập, tên _Q), TCQ (TinhCot_NL: lấy từ Report)."""
    suf = "" if mode == "TC" else "_Q"
    for gt, lines in NHOM:
        p.grp(gt)
        for key, lab, sym, v, v2, unit, note, kind, nf, valid, nd, ne in lines:
            if mode == "TCQ":
                rr = RPI.rows[key]
                vv = f"='{RP}'!$D${rr}"
                vv2 = None if v2 is None else f"='{RP}'!$E${rr}"
                s = "calc"
            else:
                # Report: biến dạng lấy tên chung ở THDL (TD_NL lấy lại từ Report, ghi _Q thì vòng tròn)
                def g(x):
                    return F(re.sub(r"\{(EPS_[a-z0-9]+)\}", lambda m: m.group(1), x), suf)
                vv = g(v) if isinstance(v, str) and v.startswith("=") else v
                vv2 = g(v2) if isinstance(v2, str) and str(v2).startswith("=") else v2
                s = "in" if kind == "in" else "calc"
            r = p.line(key, lab, sym, vv, unit, note, s=s, nf=nf, v2=vv2, s2=s)
            if mode != "TCQ" and kind == "in" and valid:
                op(o="valid", sh=p.sh, a=f"D{r}", lst=valid)
            if mode == "TC":
                if nd:
                    name(nd, f"='{p.sh}'!$D${r}")
                if ne:
                    name(ne, f"='{p.sh}'!$E${r}")


# ---------------- TinhCot (nhập tay) ----------------
op(o="header", sh=TC, logo="A1:A3", da="B:C", ngay="D:D", rev="E:E", nguoi="F:G", bar="B3:G3")


def phieu_tinh(sh, mode):
    """TinhCot (mode TC) hoặc TinhCot_NL (mode TCQ). Trả Phieu và hàng đầu biểu đồ, hàng cuối."""
    suf = "" if mode == "TC" else "_Q"
    tt = TT if mode == "TC" else TTQ
    p = Phieu(sh)
    if mode == "TC":
        op(o="set", sh=sh, a="B5", v="NÉN UỐN XIÊN CỘT — MÔ HÌNH BIẾN DẠNG PHI TUYẾN (TCVN 5574:2018, Điều 8.1.2.7)", s="w_title")
    else:
        op(o="set", sh=sh, a="B5", v="KIỂM TAY MỘT TỔ HỢP — NÉN UỐN XIÊN CỘT (TCVN 5574:2018, Điều 8.1.2.7)", s="w_title")
    op(o="merge", sh=sh, a="B5:G5")
    p.nxt()
    if mode == "TCQ":
        op(o="set", sh=sh, a="B6", s="note",
           v=f'=IF(NL_Dong_Q=0,"Không thấy hàng nào trong NoiLuc khớp Tầng, Cột, Vị trí, Tổ hợp đã chọn.",'
             f'"Nội lực lấy từ NoiLuc hàng "&NL_Dong_Q&". Thông số cột, vật liệu lấy từ sheet Report.")')
        op(o="merge", sh=sh, a="B6:G6")
    p.nxt()
    p.title("I. THÔNG SỐ ĐẦU VÀO")
    if mode == "TC":
        p.line("ten", "Cấu kiện, vị trí", "", "C1 — Tầng 1, chân cột", s="in", wide=True)
    else:
        for key, lab, nm, ds in [("Tang", "Tầng (Story)", "SEL_Tang", "DS_Tang"), ("Cot", "Cột (Column)", "SEL_Cot", "DS_Cot"),
                                 ("ViTri", "Vị trí (Station, m)", "SEL_ViTri", "DS_ViTri"), ("ToHop", "Tổ hợp (Output Case)", "SEL_ToHop", "DS_ToHop")]:
            r = p.line(key, lab, "", "", s="in", wide=True)
            name(nm + "_Q", f"='{sh}'!$D${r}")
            op(o="valid", sh=sh, a=f"D{r}", lst=f"={ds}")
    muc_I(p, mode)
    p.nxt()
    # ---------------- II. NỘI LỰC ----------------
    p.title("II. NỘI LỰC (theo ETABS: P âm là nén, dương là kéo)")
    if mode == "TC":
        p.line("tohop", "Tổ hợp, tiết diện", "", "ULS01 — chân cột", s="in", wide=True)
        r = p.line("P", "Lực dọc", "P", -2000.0, "kN", "ETABS: P", s="in", nf="0.00")
        name("NL_P", f"='{sh}'!$D${r}")
        r = p.line("M2", "Mô men M2 (= M22, uốn theo cạnh X)", "M2", 120.0, "kN·m", "ETABS: M2", s="in", nf="0.00")
        name("NL_M22", f"='{sh}'!$D${r}")
        r = p.line("M3", "Mô men M3 (= M33, uốn theo cạnh Y)", "M3", -80.0, "kN·m", "ETABS: M3", s="in", nf="0.00")
        name("NL_M33", f"='{sh}'!$D${r}")
        name("NL_N", f"=-'{sh}'!$D${p.rows['P']}")      # ẩn: lực nén dương cho công thức TCVN
    else:
        r = p.line("P", "Lực dọc", "P", '=IF(NL_Dong_Q=0,"—",NL_Pv_Q)', "kN", "ETABS: P, lấy từ NoiLuc", nf="0.00")
        name("NL_P_Q", f"='{sh}'!$D${r}")
        r = p.line("M2", "Mô men M2 (= M22, uốn theo cạnh X)", "M2", '=IF(NL_Dong_Q=0,"—",NL_M2v_Q)', "kN·m", "ETABS: M2, lấy từ NoiLuc", nf="0.00")
        name("NL_M22_Q", f"='{sh}'!$D${r}")
        r = p.line("M3", "Mô men M3 (= M33, uốn theo cạnh Y)", "M3", '=IF(NL_Dong_Q=0,"—",NL_M3v_Q)', "kN·m", "ETABS: M3, lấy từ NoiLuc", nf="0.00")
        name("NL_M33_Q", f"='{sh}'!$D${r}")
        name("NL_N_Q", f"=-'{sh}'!$D${p.rows['P']}")
    p.nxt()
    # ---------------- III. UỐN DỌC ----------------
    p.title("III. ẢNH HƯỞNG CỦA UỐN DỌC (TCVN 5574:2018, Điều 8.1.2.4.2)")
    r = p.r
    for c, t in zip("BCDEFG", ["Đại lượng", "Ký hiệu", "Phương X (M2)", "Phương Y (M3)", "Đơn vị", "Điều khoản"]):
        op(o="set", sh=sh, a=f"{c}{r}", v=t, s="th")
    p.nxt()
    ud = [
        ("C", "Cạnh theo phương uốn", "C", "={TD_Cx}", "={TD_Cy}", "mm", "", "0"),
        ("B", "Cạnh còn lại", "B", "={TD_Cy}", "={TD_Cx}", "mm", "", "0"),
        ("M", "Mô men đầu vào (trị tuyệt đối)", "|M|", "=ABS({NL_M22})", "=ABS({NL_M33})", "kN·m", "", "0.00"),
        ("L0", "Chiều dài tính toán", "L0", "={TD_PsiX}*{TD_H}", "={TD_PsiY}*{TD_H}", "mm", TCVN + "Điều 8.1.2.4.4", "0"),
        ("i", "Bán kính quán tính", "i = C/√12", "=D{C}/SQRT(12)", "=E{C}/SQRT(12)", "mm", "", "0.0"),
        ("lam", "Độ mảnh", "L0/i", "=D{L0}/D{i}", "=E{L0}/E{i}", "", TCVN + "Điều 8.1.2.1.2: xét uốn dọc khi L0/i > 14", "0.00"),
        ("ea", "Độ lệch tâm ngẫu nhiên", "ea", "=MAX({TD_H}/600,D{C}/30,10)", "=MAX({TD_H}/600,E{C}/30,10)", "mm", TCVN + "Điều 8.1.2.2.4: max(H/600; C/30; 10 mm)", "0.00"),
        ("e1", "Độ lệch tâm tĩnh học (khi P nén)", "|M|/|P|", "=IF({NL_N}>0,D{M}/{NL_N}*1000,0)", "=IF({NL_N}>0,E{M}/{NL_N}*1000,0)", "mm", "", "0.00"),
        ("e0", "Độ lệch tâm ban đầu", "e0", '=IF(OR({TD_E0Hai}="Có",D{e1}>0),MAX(D{e1},D{ea}),0)', '=IF(OR({TD_E0Hai}="Có",E{e1}>0),MAX(E{e1},E{ea}),0)', "mm", TCVN + "Điều 8.1.2.2.4: kết cấu siêu tĩnh, e0 = max(e1; ea)", "0.00"),
        ("de", "Độ lệch tâm tương đối", "δe = e0/C", "=MIN(MAX(D{e0}/D{C},0.15),1.5)", "=MIN(MAX(E{e0}/E{C},0.15),1.5)", "", TCVN + "CT (47): 0,15 ≤ δe ≤ 1,5", "0.000"),
        ("kb", "Hệ số", "kb", "=0.15/({TD_PhiL}*(0.3+D{de}))", "=0.15/({TD_PhiL}*(0.3+E{de}))", "", TCVN + "CT (47)", "0.0000"),
        ("I", "Mô men quán tính của bê tông", "I = B·C³/12", "=D{B}*D{C}^3/12", "=E{B}*E{C}^3/12", "mm⁴", "", "0.000E+00"),
        ("Is", "Mô men quán tính của cốt thép", "Is", "=SUMPRODUCT({B_A},{B_X}^2)", "=SUMPRODUCT({B_A},{B_Y}^2)", "mm⁴", "", "0.000E+00"),
        ("D", "Độ cứng", "D", "=D{kb}*{VL_Eb}*D{I}+0.7*{VL_Es}*D{Is}", "=E{kb}*{VL_Eb}*E{I}+0.7*{VL_Es}*E{Is}", "N·mm²", TCVN + "CT (46), ks = 0,7", "0.000E+00"),
        ("Ncr", "Lực tới hạn quy ước", "Ncr", "=PI()^2*D{D}/D{L0}^2/1000", "=PI()^2*E{D}/E{L0}^2/1000", "kN", TCVN + "CT (45)", "#,##0"),
        ("eta", "Hệ số uốn dọc", "η", '=IF({NL_N}<=0,1,IF(D{lam}<=14,1,IF({NL_N}<D{Ncr},1/(1-{NL_N}/D{Ncr}),"N≥Ncr")))',
         '=IF({NL_N}<=0,1,IF(E{lam}<=14,1,IF({NL_N}<E{Ncr},1/(1-{NL_N}/E{Ncr}),"N≥Ncr")))', "", TCVN + "CT (44): η = 1/(1 − |P|/Ncr) khi P nén", "0.0000"),
        ("Ms", "Mô men tính toán", "M*", '=IF({NL_N}<=0,D{M},IFERROR({NL_N}*D{eta}*D{e0}/1000,"—"))',
         '=IF({NL_N}<=0,E{M},IFERROR({NL_N}*E{eta}*E{e0}/1000,"—"))', "kN·m", TCVN + "CT (41): e0·η; M* = |P|·η·e0 khi P nén, |M| khi P kéo", "0.00"),
    ]
    r0 = p.r
    keys = {k: r0 + i for i, (k, *_r) in enumerate(ud)}
    for k, lab, sym, fx, fy, unit, note, nf in ud:
        fx2, fy2 = fx, fy
        for kk, rr in keys.items():  # số hàng trước, tên vùng sau
            fx2 = fx2.replace("{" + kk + "}", str(rr)); fy2 = fy2.replace("{" + kk + "}", str(rr))
        fx2, fy2 = F(fx2, suf), F(fy2, suf)
        p.line("ud_" + k, lab, sym, fx2, unit, note, nf=nf, v2=fy2)
    name("ETA_X" + suf, f"='{sh}'!$D${keys['eta']}")
    name("ETA_Y" + suf, f"='{sh}'!$E${keys['eta']}")
    name("NL_M22t" + suf, f"='{sh}'!$D${keys['Ms']}")
    name("NL_M33t" + suf, f"='{sh}'!$E${keys['Ms']}")
    p.nxt()
    op(o="pbreak", sh=sh, row=p.r)
    # ---------------- IV. KẾT QUẢ ----------------
    p.title("IV. KẾT QUẢ (TCVN 5574:2018, Điều 8.1.2.7)")
    r = p.line("Md", "Mô men tính toán gộp: √(M3*² + M2*²)", "M", F('=IFERROR(SQRT({NL_M33t}^2+{NL_M22t}^2),"—")', suf), "kN·m", "", nf="0.00")
    name("NL_Md" + suf, f"='{sh}'!$D${r}")
    p.line("beta", "Góc của mô men (từ trục M3 về trục M2)", "β", F('=IFERROR(DEGREES(ATAN2({NL_M33t},{NL_M22t})),"—")', suf), "độ", "", nf="0.00")
    p.line("theta", "Góc trục trung hòa (pháp tuyến vùng nén)", "θ", F("={TT_Theta}", suf), "độ", "Giải để mô men chịu được cùng hướng β", nf="0.00")
    p.line("x", "Chiều cao vùng nén", "x", F("={TT_x}", suf), "mm", "Đo theo pháp tuyến trục trung hòa", nf="0.0")
    p.line("eps", "Biến dạng: thớ bê tông nén nhất | thanh thép kéo nhất", "εb,max | εs,max", F("={TT_eb}", suf), "",
           TCVN + "CT (70): εb,max ≤ εb,u, εb,u theo CT (86); CT (71): εs,max ≤ εs,u", nf="0.00000", v2=F("={TT_es}", suf))
    p.line("NuMu", "Nội lực giới hạn trên tia OA: P | M", "Pu | Mu", F('=IFERROR(-{TT_NB},"—")', suf), "kN | kN·m",
           "Điểm B: giao tia OA với biểu đồ tương tác. Pu theo dấu ETABS (âm là nén)", nf="0.0", v2=F("={TT_MB}", suf))
    r = p.line("FS", "Hệ số an toàn", "FS = OB/OA", F("={TT_FS}", suf), "", "", s="fs", nf="0.000")
    name("KQ_FS" + suf, f"='{sh}'!$D${r}")
    p.line("KL", "Kết luận", "FS ≥ [FS]", F('=IF(ISNUMBER({KQ_FS}),IF({KQ_FS}>={KQ_FSyc},"OK","Not OK"),"KIỂM LẠI")', suf), "", "", s="kt")
    op(o="cf_ok", sh=sh, a=f"D{p.r - 1}")
    p.nxt()
    r_ch = p.r
    op(o="set", sh=sh, a=f"B{r_ch}", v="Biểu đồ tương tác theo hướng mô men β (trái) và mặt cắt cột (phải)", s="b_title")
    r1 = r_ch + 1
    anchor = f"B{r1}:G{r1 + H_BD - 1}"
    lab_n = "N (kN): nén (+) ở trên, kéo (−) ở dưới"
    op(o="chart", sh=sh, anchor=anchor, part="L", square=True, name="BD_TT", title="BĐTT – theo hướng β",
       xlab="M (kN·m)", ylab=lab_n, series=[
           {"name": "Khả năng chịu lực", "x": f"='{tt}'!$AF$3:$AF$41", "y": f"='{tt}'!$AC$3:$AC$41", "kind": "cap"},
           {"name": "Tia OB", "x": f"='{tt}'!$AU$9:$AU$10", "y": f"='{tt}'!$AV$9:$AV$10", "kind": "dash"},
           {"name": "Nội lực A", "x": f"='{tt}'!$AU$13:$AU$13", "y": f"='{tt}'!$AV$13:$AV$13", "kind": "point"}])
    td = TT if mode == "TC" else TDQ
    op(o="chart", sh=sh, anchor=anchor, part="R", square=True, name="MAT_CAT", title="Mặt cắt cột",
       xlab="X (mm)", ylab="Y (mm)", series=mat_cat_series(td))
    last = r1 + H_BD + 1
    op(o="foot", sh=sh, a=f"B{last}:G{last}",
       v="Biểu đồ bê tông, cốt thép hai đoạn thẳng (TCVN 5574:2018 Điều 6.1.4.3, 6.2.4); tiết diện phẳng; bỏ qua bê tông chịu kéo; "
         "trừ diện tích bê tông tại thanh thép. Thép đặt đều theo chu vi, đối xứng hai trục. Lưới 40×40 thớ. "
         "Mặt cắt vẽ cùng tỉ lệ hai trục.")
    return p, last


def mat_cat_series(td):
    return [{"name": "Bê tông", "x": f"='{td}'!$AU$2:$AU$6", "y": f"='{td}'!$AV$2:$AV$6", "kind": "line"},
            {"name": "Cốt thép", "x": f"='{td}'!$J$2:$J${NB + 1}", "y": f"='{td}'!$K$2:$K${NB + 1}", "kind": "bar"},
            {"name": "khung", "x": f"='{td}'!$AU$15:$AU$16", "y": f"='{td}'!$AV$15:$AV$16", "kind": "ghost"}]


# ---------------- Report mục I (cần trước TinhCot_NL vì TinhCot_NL lấy từ đây) ----------------
op(o="header", sh=RP, logo="A1:A3", da="B:C", ngay="D:D", rev="E:E", nguoi="F:G", bar="B3:G3")
RPI = Phieu(RP)
op(o="set", sh=RP, a="B5", v="NÉN UỐN XIÊN CỘT — NHIỀU TỔ HỢP NỘI LỰC (TCVN 5574:2018, Điều 8.1.2.7)", s="w_title")
op(o="merge", sh=RP, a="B5:G5")
op(o="set", sh=RP, a="B6", s="note",
   v=f'=IF({BD}!$B$2="","Chưa tính: bấm nút Tính ở sheet NoiLuc.",IF({BD}!$B$1<>{BD}!$B$2,'
     f'"Thông số cột hoặc nội lực đã đổi sau lần tính cuối: bấm Tính lại ở sheet NoiLuc.",'
     f'"Tính lúc "&TEXT({BD}!$D$2,"dd/mm/yyyy hh:mm")&" — "&COUNT({KQ}!$A$8:$A$1048576)&" tổ hợp."))')
op(o="merge", sh=RP, a="B6:G6")
RPI.nxt(2)
RPI.title("I. THÔNG SỐ CỘT (dùng chung cho mọi tổ hợp)")
RPI.line("TenCot", "Tên cột", "", "C1", s="in", wide=True)
RPI.line("TenTang", "Tầng", "", "Tầng 1 – Tầng 5", s="in", wide=True)
muc_I(RPI, "RP")
RP_IN = {}   # tên gốc -> ô Report (để chép số liệu cũ, dấu thay đổi)
for gt, lines in NHOM:
    for key, lab, sym, v, v2, unit, note, kind, nf, valid, nd, ne in lines:
        if kind == "in":
            if nd:
                RP_IN[nd] = f"D{RPI.rows[key]}"
            if ne:
                RP_IN[ne] = f"E{RPI.rows[key]}"
RP_IN["TenCot"] = f"D{RPI.rows['TenCot']}"
RP_IN["TenTang"] = f"D{RPI.rows['TenTang']}"

# ---------------- TinhCot, TinhCot_NL ----------------
PTC, last_tc = phieu_tinh(TC, "TC")
op(o="header", sh=TCQ, logo="A1:A3", da="B:C", ngay="D:D", rev="E:E", nguoi="F:G", bar="B3:G3")
PTQ, last_tcq = phieu_tinh(TCQ, "TCQ")


# =====================================================================================================
# Thớ, thép, khung (TT hoặc TD_NL) và khối tính (TT hoặc TT_NL)
# =====================================================================================================
def tho_thep(sh, suf):
    op(o="set", sh=sh, a="A1", v="X thớ"); op(o="set", sh=sh, a="B1", v="Y thớ"); op(o="set", sh=sh, a="C1", v="A thớ")
    op(o="fill", sh=sh, a=f"A2:A{NF*NF+1}", f=F(f"=-{{TD_Cx}}/2+(MOD(ROW()-2,{NF})+0.5)*{{TD_Cx}}/{NF}", suf))
    op(o="fill", sh=sh, a=f"B2:B{NF*NF+1}", f=F(f"=-{{TD_Cy}}/2+(INT((ROW()-2)/{NF})+0.5)*{{TD_Cy}}/{NF}", suf))
    op(o="fill", sh=sh, a=f"C2:C{NF*NF+1}", f=F(f"={{TD_Cx}}*{{TD_Cy}}/{NF*NF}", suf))
    name("F_X" + suf, f"='{sh}'!$A$2:$A${NF*NF+1}")
    name("F_Y" + suf, f"='{sh}'!$B$2:$B${NF*NF+1}")
    name("F_A" + suf, f"='{sh}'!$C$2:$C${NF*NF+1}")
    aux = [("P_nbCot", "=2*{TD_nX}+2*{TD_nY}-4"), ("P_aX", "={TD_Cx}/2-{TD_c}-{TD_d}/2"), ("P_aY", "={TD_Cy}/2-{TD_c}-{TD_d}/2")]
    for i, (nm, f) in enumerate(aux):
        op(o="set", sh=sh, a=f"AX{2+i}", v=nm); op(o="set", sh=sh, a=f"AY{2+i}", v=F(f, suf))
        name(nm + suf, f"='{sh}'!$AY${2+i}")
    op(o="set", sh=sh, a="E1", v="i"); op(o="set", sh=sh, a="F1", v="X thép"); op(o="set", sh=sh, a="G1", v="Y thép")
    op(o="set", sh=sh, a="H1", v="d"); op(o="set", sh=sh, a="I1", v="As thanh")
    op(o="fill", sh=sh, a=f"E2:E{NB+1}", f="=ROW()-1")
    # thép đều chu vi: nX thanh trên cạnh dưới, nX trên cạnh trên, nY−2 thanh giữa mỗi cạnh trái, phải
    xCot = F("IF(E2<={TD_nX},-{P_aX}+(E2-1)*2*{P_aX}/({TD_nX}-1),IF(E2<=2*{TD_nX},-{P_aX}+(E2-{TD_nX}-1)*2*{P_aX}/({TD_nX}-1),"
             "IF(E2<=2*{TD_nX}+{TD_nY}-2,-{P_aX},IF(E2<={P_nbCot},{P_aX},0))))", suf)
    yCot = F("IF(E2<={TD_nX},-{P_aY},IF(E2<=2*{TD_nX},{P_aY},IF(E2<=2*{TD_nX}+{TD_nY}-2,-{P_aY}+(E2-2*{TD_nX})*2*{P_aY}/({TD_nY}-1),"
             "IF(E2<={P_nbCot},-{P_aY}+(E2-2*{TD_nX}-{TD_nY}+2)*2*{P_aY}/({TD_nY}-1),0))))", suf)
    op(o="fill", sh=sh, a=f"H2:H{NB+1}", f=F("=IF(E2<={P_nbCot},{TD_d},0)", suf))
    op(o="fill", sh=sh, a=f"F2:F{NB+1}", f=f"=IF(H2=0,0,{xCot})")
    op(o="fill", sh=sh, a=f"G2:G{NB+1}", f=f"=IF(H2=0,0,{yCot})")
    op(o="fill", sh=sh, a=f"I2:I{NB+1}", f="=PI()*H2^2/4")
    op(o="fill", sh=sh, a=f"J2:J{NB+1}", f="=IF(I2>0,F2,NA())")
    op(o="fill", sh=sh, a=f"K2:K{NB+1}", f="=IF(I2>0,G2,NA())")
    op(o="set", sh=sh, a="J1", v="X vẽ"); op(o="set", sh=sh, a="K1", v="Y vẽ")
    name("B_X" + suf, f"='{sh}'!$F$2:$F${NB+1}")
    name("B_Y" + suf, f"='{sh}'!$G$2:$G${NB+1}")
    name("B_A" + suf, f"='{sh}'!$I$2:$I${NB+1}")
    # khung mặt cắt, và hai điểm ẩn (−L, −L), (L, L) để hai trục tự chia cùng thang
    op(o="block", sh=sh, a="AU1", rows=[["X khung", "Y khung"]])
    for i, (fx, fy) in enumerate([("=-{TD_Cx}/2", "=-{TD_Cy}/2"), ("={TD_Cx}/2", "=-{TD_Cy}/2"), ("={TD_Cx}/2", "={TD_Cy}/2"),
                                  ("=-{TD_Cx}/2", "={TD_Cy}/2"), ("=-{TD_Cx}/2", "=-{TD_Cy}/2")]):
        op(o="set", sh=sh, a=f"AU{2+i}", v=F(fx, suf)); op(o="set", sh=sh, a=f"AV{2+i}", v=F(fy, suf))
    op(o="block", sh=sh, a="AU14", rows=[["X khung vuông", "Y khung vuông"]])
    op(o="set", sh=sh, a="AU15", v=F("=-MAX({TD_Cx},{TD_Cy})*0.6", suf)); op(o="set", sh=sh, a="AV15", v=F("=-MAX({TD_Cx},{TD_Cy})*0.6", suf))
    op(o="set", sh=sh, a="AU16", v=F("=MAX({TD_Cx},{TD_Cy})*0.6", suf)); op(o="set", sh=sh, a="AV16", v=F("=MAX({TD_Cx},{TD_Cy})*0.6", suf))


def strain(r, X, Y):
    return f"W{r}*(1-(S{r}-({X}*Q{r}+{Y}*R{r}))/U{r})"


def clipc(t, suf):
    e = "EPS_b1" + suf
    return f"(1+ABS({t}/{e})-ABS({t}/{e}-1))/2"


def sig_s(t, suf):
    return F(f"({{VL_Rsc}}-{{VL_Rs}}+ABS({{VL_Es}}*{t}+{{VL_Rs}})-ABS({{VL_Es}}*{t}-{{VL_Rsc}}))/2", suf)


def sums(r, which, suf):
    eF, eB = strain(r, "F_X" + suf, "F_Y" + suf), strain(r, "B_X" + suf, "B_Y" + suf)
    fa, ba, fy, by, fx, bx = ("F_A" + suf, "B_A" + suf, "F_Y" + suf, "B_Y" + suf, "F_X" + suf, "B_X" + suf)
    w = {"N": (fa, ba), "M33": (f"{fa}*{fy}", f"{ba}*{by}"), "M22": (f"{fa}*{fx}", f"{ba}*{bx}")}[which]
    sc = 1e3 if which == "N" else 1e6
    rb = "VL_Rb" + suf
    return (f"=({rb}*SUMPRODUCT({clipc(eF, suf)}*{w[0]})+SUMPRODUCT(({sig_s(eB, suf)}-{rb}*{clipc(eB, suf)})*{w[1]}))/{int(sc)}")


def khoi_tinh(sh, suf):
    """Khối tính TT (mô hình biến dạng phi tuyến) ở cột M..AV của sheet sh. Trả hàng cuối."""
    bM, Md, N = "NL_beta" + suf, "NL_Md" + suf, "NL_N" + suf
    eb0, eb2, esu = "EPS_b0" + suf, "EPS_b2" + suf, "EPS_su" + suf

    def block_rows(r0, kexpr):
        for s in range(NIN + 1):
            r = r0 + s
            op(o="set", sh=sh, a=f"M{r}", v=kexpr)
            if s == 0:
                op(o="set", sh=sh, a=f"N{r}", v=0); op(o="set", sh=sh, a=f"O{r}", v="=PI()/2")
            else:
                q = r - 1
                op(o="set", sh=sh, a=f"N{r}", v=f"=IF(IFERROR(ATAN2(X{q},Y{q}),0)<{bM},P{q},N{q})")
                op(o="set", sh=sh, a=f"O{r}", v=f"=IF(IFERROR(ATAN2(X{q},Y{q}),0)<{bM},O{q},P{q})")
            op(o="set", sh=sh, a=f"P{r}", v=f"=(N{r}+O{r})/2")
            op(o="set", sh=sh, a=f"Q{r}", v=f"=SIN(P{r})")
            op(o="set", sh=sh, a=f"R{r}", v=f"=COS(P{r})")
            op(o="set", sh=sh, a=f"S{r}", v=F(f"={{TD_Cx}}/2*ABS(Q{r})+{{TD_Cy}}/2*ABS(R{r})", suf))
            op(o="set", sh=sh, a=f"T{r}", v=f"=2*S{r}")
            op(o="set", sh=sh, a=f"U{r}", v=f"=M{r}*T{r}")
            op(o="set", sh=sh, a=f"V{r}", v=F(f"=SUMPRODUCT(MAX(({{B_A}}>0)*(S{r}-({{B_X}}*Q{r}+{{B_Y}}*R{r}))))", suf))
            ebu = f"IF(U{r}>T{r},{eb2}-({eb2}-{eb0})*(1-T{r}/U{r}),{eb2})"
            op(o="set", sh=sh, a=f"W{r}", v=f"=IF(V{r}>U{r},MIN({ebu},{esu}*U{r}/(V{r}-U{r})),{ebu})")
            op(o="set", sh=sh, a=f"X{r}", v=sums(r, "M33", suf))
            op(o="set", sh=sh, a=f"Y{r}", v=sums(r, "M22", suf))
            if s == NIN:
                op(o="set", sh=sh, a=f"Z{r}", v=sums(r, "N", suf))
        return r0 + NIN

    hdr = ["k = x/Hn", "θ dưới", "θ trên", "θ", "sin θ", "cos θ", "u đỉnh", "Hn", "x", "u thép xa nhất", "εb,max", "M33 (kN·m)", "M22 (kN·m)", "N (kN)"]
    op(o="block", sh=sh, a="M1", rows=[hdr])
    op(o="block", sh=sh, a="AB1", rows=[["k", "N (kN)", "M33", "M22", "M (kN·m)", "θ (độ)", "s = N·M − M·N", "hàng"]])
    op(o="set", sh=sh, a="AA2", v="bM"); op(o="set", sh=sh, a="AB2", v=F("=IFERROR(ATAN2({NL_M33t},{NL_M22t}),0)", suf))
    name(bM, f"='{sh}'!$AB$2")
    op(o="set", sh=sh, a="AB3", v=0)
    op(o="set", sh=sh, a="AC3", v=F("=-{VL_Rs}*SUM({B_A})/1000", suf)); op(o="set", sh=sh, a="AD3", v=0); op(o="set", sh=sh, a="AE3", v=0)
    op(o="set", sh=sh, a="AF3", v=0); op(o="set", sh=sh, a="AG3", v="")
    op(o="set", sh=sh, a="AH3", v=f"=AC3*{Md}-AF3*{N}")
    r0 = 2
    for j, k in enumerate(KS):
        rl = block_rows(r0, k)
        rm = 4 + j
        op(o="set", sh=sh, a=f"AB{rm}", v=k)
        op(o="set", sh=sh, a=f"AC{rm}", v=f"=Z{rl}")
        op(o="set", sh=sh, a=f"AD{rm}", v=f"=X{rl}")
        op(o="set", sh=sh, a=f"AE{rm}", v=f"=Y{rl}")
        op(o="set", sh=sh, a=f"AF{rm}", v=f"=SQRT(AD{rm}^2+AE{rm}^2)")
        op(o="set", sh=sh, a=f"AG{rm}", v=f"=DEGREES(P{rl})")
        op(o="set", sh=sh, a=f"AH{rm}", v=f"=AC{rm}*{Md}-AF{rm}*{N}")
        op(o="set", sh=sh, a=f"AI{rm}", v=rl)
        r0 = rl + 1
    mlast = 4 + len(KS) - 1
    op(o="set", sh=sh, a="AK1", v="Chặn"); op(o="set", sh=sh, a="AK2", v=f"=MATCH(TRUE,INDEX(AH4:AH{mlast}>=0,0),0)")
    op(o="set", sh=sh, a="AL1", v="k dưới"); op(o="set", sh=sh, a="AL2", v=f"=IF(AK2=1,AB4/10,INDEX(AB4:AB{mlast},AK2-1))")
    op(o="set", sh=sh, a="AM1", v="k trên"); op(o="set", sh=sh, a="AM2", v=f"=INDEX(AB4:AB{mlast},AK2)")
    op(o="block", sh=sh, a="AN1", rows=[["k dưới", "k trên", "s tại k giữa"]])
    prev = None
    for t in range(NOUT):
        rb = r0
        if t == 0:
            op(o="set", sh=sh, a=f"AN{rb}", v="=AL2"); op(o="set", sh=sh, a=f"AO{rb}", v="=AM2")
        else:
            pb, pl = prev
            op(o="set", sh=sh, a=f"AN{rb}", v=f"=IF(AP{pb}<0,M{pb},AN{pb})")
            op(o="set", sh=sh, a=f"AO{rb}", v=f"=IF(AP{pb}<0,AO{pb},M{pb})")
        rl = block_rows(rb, f"=SQRT($AN${rb}*$AO${rb})")
        op(o="set", sh=sh, a=f"AP{rb}", v=f"=Z{rl}*{Md}-SQRT(X{rl}^2+Y{rl}^2)*{N}")
        prev = (rb, rl)
        r0 = rl + 1
    rb, rl = prev
    res = [("TT_k", f"=M{rl}"), ("TT_Theta", f"=DEGREES(P{rl})"), ("TT_x", f"=U{rl}"), ("TT_eb", f"=W{rl}"),
           ("TT_es", f"=W{rl}*(V{rl}-U{rl})/U{rl}"), ("TT_NB", f"=Z{rl}"), ("TT_MB", f"=SQRT(X{rl}^2+Y{rl}^2)"),
           ("TT_FS", f'=IF(AND(ISNUMBER({Md}),{Md}>0),SQRT(X{rl}^2+Y{rl}^2)/{Md},"—")')]
    op(o="set", sh=sh, a="AR1", v="Kết quả")
    for i, (nm, f) in enumerate(res):
        op(o="set", sh=sh, a=f"AR{2+i}", v=nm + suf); op(o="set", sh=sh, a=f"AS{2+i}", v=f)
        name(nm + suf, f"='{sh}'!$AS${2+i}")
    op(o="block", sh=sh, a="AU8", rows=[["M tia", "N tia"]])
    op(o="set", sh=sh, a="AU9", v=0); op(o="set", sh=sh, a="AV9", v=0)
    op(o="set", sh=sh, a="AU10", v=f"=TT_MB{suf}"); op(o="set", sh=sh, a="AV10", v=f"=TT_NB{suf}")
    op(o="block", sh=sh, a="AU12", rows=[["M (A)", "N (A)"]])
    op(o="set", sh=sh, a="AU13", v=f"={Md}"); op(o="set", sh=sh, a="AV13", v=f"={N}")
    return rl


tho_thep(TT, "")
last_tt = khoi_tinh(TT, "")
last_ttq = khoi_tinh(TTQ, "_Q")

# ---------------- TD_NL: thông số (nối Report), vật liệu, thớ, thép ----------------
op(o="set", sh=TDQ, a="BA1", v="Thông số (lấy từ Report)"); op(o="set", sh=TDQ, a="BB1", v="Giá trị"); op(o="set", sh=TDQ, a="BC1", v="Tên vùng")
TDP = [("TD_Cx", "Cx"), ("TD_Cy", "Cy"), ("TD_c", "c"), ("TD_nX", "nXY"), ("TD_nY", "nXY"), ("TD_d", "d"), ("TD_H", "H"),
       ("TD_PsiX", "psi"), ("TD_PsiY", "psi"), ("TD_PhiL", "PhiL"), ("TD_E0Hai", "E0Hai"), ("KQ_FSyc", "FSyc"),
       ("VL_CapBT", "CapBT"), ("VL_Thep", "Thep"), ("VL_gb1", "gb"), ("VL_gb3", "gb"), ("VL_NganHan", "NganHan"),
       ("VL_Rb", "Rb"), ("VL_Eb", "Eb"), ("VL_Rs", "Rs"), ("VL_Rsc", "Rsc"), ("VL_Es", "Es"),
       ("EPS_b0", "eps1"), ("EPS_b1", "eps1"), ("EPS_b2", "eps2"), ("EPS_su", "eps2")]
E_COL = {"TD_nY", "TD_PsiY", "VL_gb3", "EPS_b1", "EPS_su"}
for i, (nm, key) in enumerate(TDP):
    r = 2 + i
    c = "E" if nm in E_COL else "D"
    op(o="set", sh=TDQ, a=f"BA{r}", v=nm); op(o="set", sh=TDQ, a=f"BB{r}", v=f"='{RP}'!${c}${RPI.rows[key]}")
    op(o="set", sh=TDQ, a=f"BC{r}", v=nm + "_Q")
    name(nm + "_Q", f"='{TDQ}'!$BB${r}")
r = 2 + len(TDP)
op(o="set", sh=TDQ, a=f"BA{r}", v="TD_As"); op(o="set", sh=TDQ, a=f"BB{r}", v="=SUM(B_A_Q)"); name("TD_As_Q", f"='{TDQ}'!$BB${r}")
tho_thep(TDQ, "_Q")

# ---------------- TT_NL: tìm hàng NoiLuc theo lựa chọn của TinhCot_NL ----------------
NLR = f"{NL}!$A$1:$BA$1048576"


def cot_nl(c):  # cả cột c của bảng ETABS, từ hàng dữ liệu đầu đến hàng cuối
    return f"INDEX({NLR},NL_d0_Q,{c}):INDEX({NLR},NL_dN_Q,{c})"


HDR = f"INDEX({NL}!$A${R0_NL}:$BA${R0_NL + 5},NL_hR_Q-{R0_NL - 1},0)"
tim = [
    ("NL_hR", "Hàng tiêu đề", f'=IFERROR(MATCH("Story",{NL}!$A${R0_NL}:$A${R0_NL + 5},0)+{R0_NL - 1},0)'),
    ("NL_cTang", "Cột Story", f'=IF(NL_hR_Q=0,0,IFERROR(MATCH("Story",{HDR},0),0))'),
    ("NL_cCot", "Cột Column", f'=IF(NL_hR_Q=0,0,IFERROR(MATCH("Column",{HDR},0),0))'),
    ("NL_cTH", "Cột Output Case", f'=IF(NL_hR_Q=0,0,IFERROR(MATCH("Output Case",{HDR},0),IFERROR(MATCH("Load Case/Combo",{HDR},0),0)))'),
    ("NL_cStep", "Cột Step Type (53 = trống)", f'=IF(NL_hR_Q=0,53,IFERROR(MATCH("Step Type",{HDR},0),53))'),
    ("NL_cSta", "Cột Station", f'=IF(NL_hR_Q=0,0,IFERROR(MATCH("Station",{HDR},0),0))'),
    ("NL_cP", "Cột P", f'=IF(NL_hR_Q=0,0,IFERROR(MATCH("P",{HDR},0),0))'),
    ("NL_cM2", "Cột M2", f'=IF(NL_hR_Q=0,0,IFERROR(MATCH("M2",{HDR},0),0))'),
    ("NL_cM3", "Cột M3", f'=IF(NL_hR_Q=0,0,IFERROR(MATCH("M3",{HDR},0),0))'),
    ("NL_d0", "Hàng dữ liệu đầu", f'=IF(OR(NL_hR_Q=0,NL_cP_Q=0),0,NL_hR_Q+IF(ISNUMBER(INDEX({NLR},NL_hR_Q+1,NL_cP_Q)),1,2))'),
    ("NL_dN", "Hàng dữ liệu cuối", f'=IF(NL_d0_Q=0,0,NL_d0_Q-1+COUNTA(INDEX({NL}!$A:$A,NL_d0_Q):{NL}!$A$1048576))'),
    ("NL_Dong", "Hàng khớp lựa chọn",
     f'=IFERROR(IF(OR(NL_d0_Q=0,NL_d0_Q>NL_dN_Q,NL_cTang_Q*NL_cCot_Q*NL_cTH_Q*NL_cSta_Q=0),0,NL_d0_Q-1+MATCH(1,INDEX(('
     f'{cot_nl("NL_cTang_Q")}=SEL_Tang_Q)*({cot_nl("NL_cCot_Q")}=SEL_Cot_Q)*({cot_nl("NL_cSta_Q")}=SEL_ViTri_Q)*'
     f'(({cot_nl("NL_cTH_Q")}&REPT(" ",--({cot_nl("NL_cStep_Q")}<>""))&{cot_nl("NL_cStep_Q")})=SEL_ToHop_Q),0),0)),0)'),
    ("NL_Pv", "P", f'=IF(NL_Dong_Q=0,"—",INDEX({NLR},NL_Dong_Q,NL_cP_Q))'),
    ("NL_M2v", "M2", f'=IF(NL_Dong_Q=0,"—",INDEX({NLR},NL_Dong_Q,NL_cM2_Q))'),
    ("NL_M3v", "M3", f'=IF(NL_Dong_Q=0,"—",INDEX({NLR},NL_Dong_Q,NL_cM3_Q))'),
]
op(o="set", sh=TTQ, a="BA1", v="Tìm nội lực trong NoiLuc (bảng ETABS)")
for i, (nm, lab, f) in enumerate(tim):
    r = 2 + i
    op(o="set", sh=TTQ, a=f"BA{r}", v=lab); op(o="set", sh=TTQ, a=f"BB{r}", v=f); op(o="set", sh=TTQ, a=f"BC{r}", v=nm + "_Q")
    name(nm + "_Q", f"='{TTQ}'!$BB${r}")

# =====================================================================================================
# Report: II tổng hợp, III biểu đồ
# =====================================================================================================


def kq(c):
    return f"{KQ}!${c}$8:${c}$1048576"


r = RPI.r + 1
op(o="set", sh=RP, a=f"B{r}", v="II. KẾT QUẢ TỔNG HỢP", s="w_h1"); op(o="merge", sh=RP, a=f"B{r}:G{r}"); op(o="style", sh=RP, a=f"B{r}:G{r}", s="w_h1")
MI = f"MATCH(MIN({kq('S')}),{kq('S')},0)"
summ = [
    ("Số tổ hợp đã tính", "n", f"=COUNT({kq('A')})", None, "", "", "0"),
    ("Hệ số an toàn nhỏ nhất", "FS min", f'=IF(COUNT({kq("S")})=0,"—",MIN({kq("S")}))', None, "", "Tính đúng tại β của từng tổ hợp", "0.000"),
    ("Tổ hợp nguy hiểm nhất: tầng | cột | vị trí | tổ hợp", "", f'=IFERROR(INDEX({kq("C")},{MI})&" | "&INDEX({kq("D")},{MI})&" | "&INDEX({kq("E")},{MI})&" | "&INDEX({kq("F")},{MI}),"—")', None, "", "", None),
    ("Nội lực tổ hợp đó: P | M*", "P | M*", f'=IFERROR(INDEX({kq("G")},{MI}),"—")', f'=IFERROR(INDEX({kq("N")},{MI}),"—")', "kN | kN·m", "P theo ETABS (âm là nén); M* đã kể uốn dọc", "0.0"),
    ("Góc mô men β của tổ hợp đó", "β", f'=IFERROR(INDEX({kq("O")},{MI}),"—")', None, "độ", "Từ trục M3 về trục M2", "0.00"),
    ("Hệ số uốn dọc của tổ hợp đó: phương X | Y", "ηX | ηY", f'=IFERROR(INDEX({kq("J")},{MI}),"—")', f'=IFERROR(INDEX({kq("K")},{MI}),"—")', "", TCVN + "CT (44)", "0.000"),
    ("Số tổ hợp Not OK | KIỂM LẠI", "", f'=COUNTIF({kq("T")},"Not OK")', f'=COUNTIF({kq("T")},"KIỂM LẠI")', "tổ hợp", "KIỂM LẠI: |P| ≥ Ncr hoặc thiếu số liệu", "0"),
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
   v=f'=IF(COUNT({kq("A")})=0,"CHƯA TÍNH",IF(COUNTIF({kq("T")},"KIỂM LẠI")>0,"KIỂM LẠI",IF(MIN({kq("S")})>=KQ_FSyc_Q,"OK","Not OK")))')
for cc in "EFG":
    op(o="set", sh=RP, a=f"{cc}{r}", v="", s="b_c")
op(o="cf_ok", sh=RP, a=f"D{r}")
r += 2
op(o="pbreak", sh=RP, row=r)
op(o="set", sh=RP, a=f"B{r}", v="III. BIỂU ĐỒ TƯƠNG TÁC (BĐTT) N–M", s="w_h1"); op(o="merge", sh=RP, a=f"B{r}:G{r}"); op(o="style", sh=RP, a=f"B{r}:G{r}", s="w_h1")
r += 1
op(o="foot", sh=RP, a=f"B{r}:G{r}",
   v="Đường và điểm đậm: khả năng chịu lực. Chấm xanh: tổ hợp có góc β gần góc của biểu đồ nhất (lệch tối đa 7,5°), vẽ (M*, |P|) với "
     "trục đứng nén ở trên mang dấu dương, kéo ở dưới mang dấu âm. Tám biểu đồ cùng thang trục. Chấm chỉ để quan sát; FS kết luận "
     "lấy ở sheet KetQua, tính đúng tại β của từng tổ hợp. Góc β đo từ trục M3 về trục M2, dùng |M3|, |M2| (tiết diện đối xứng).")
r += 1
GOC = [0, 15, 30, 45, 60, 75, 90]
NPT = 39
LAB_N = "N (kN): nén (+) ở trên, kéo (−) ở dưới"
# BD_NL: đường cong góc g ở cột 1+2g (M), 2+2g (N), hàng 4..42; chấm ở cột 16+3g, 17+3g, 18+3g
# nguy hiểm nhất: đường cong AQ:AR (43, 44), tia OB AT:AU (46, 47) hàng 4..5, điểm A AW:AX (49, 50) hàng 4
op(o="chart", sh=RP, anchor=f"B{r}:G{r + H_BD - 1}", part="L", square=True, name="BD_NH", title="BĐTT – góc nguy hiểm nhất",
   xlab="M (kN·m)", ylab=LAB_N, series=[
       {"name": "Khả năng chịu lực", "x": f"='{BD}'!$AQ$4:$AQ${3 + NPT}", "y": f"='{BD}'!$AR$4:$AR${3 + NPT}", "kind": "cap"},
       {"name": "Tia OB", "x": f"='{BD}'!$AT$4:$AT$5", "y": f"='{BD}'!$AU$4:$AU$5", "kind": "dash"},
       {"name": "Nội lực A", "x": f"='{BD}'!$AW$4:$AW$4", "y": f"='{BD}'!$AX$4:$AX$4", "kind": "point"}])
op(o="chart", sh=RP, anchor=f"B{r}:G{r + H_BD - 1}", part="R", square=True, name="MAT_CAT", title="Mặt cắt cột",
   xlab="X (mm)", ylab="Y (mm)", series=mat_cat_series(TDQ))
for g, a in enumerate(GOC):
    cm, cn = col(1 + 2 * g), col(2 + 2 * g)
    pm, pn = col(16 + 3 * g), col(17 + 3 * g)
    k = g + 2
    row_c, part = r + (k // 2) * H_BD, ("L" if k % 2 == 0 else "R")
    op(o="chart", sh=RP, anchor=f"B{row_c}:G{row_c + H_BD - 1}", part=part, square=True, name=f"BD_{a}", title=f"BĐTT – {a}°",
       xlab="M (kN·m)", ylab=LAB_N, series=[
           {"name": "Khả năng chịu lực", "x": f"='{BD}'!${cm}$4:${cm}${3 + NPT}", "y": f"='{BD}'!${cn}$4:${cn}${3 + NPT}", "kind": "cap"},
           {"name": "Tổ hợp", "x": f"='{BD}'!${pm}$4:${pm}$4", "y": f"='{BD}'!${pn}$4:${pn}$4", "kind": "pts"}])
    if k in (4, 8):
        op(o="pbreak", sh=RP, row=row_c)
last_rp = r + 5 * H_BD + 1
op(o="foot", sh=RP, a=f"B{last_rp}:G{last_rp}",
   v="Cách tính như sheet TinhCot: TCVN 5574:2018 Điều 8.1.2.7, biểu đồ bê tông, cốt thép hai đoạn thẳng (Điều 6.1.4.3, 6.2.4); "
     "tiết diện phẳng; bỏ qua bê tông chịu kéo; lưới 40×40 thớ; uốn dọc theo Điều 8.1.2.4.2 với φL ở mục I. Mỗi tổ hợp và tám biểu đồ "
     "tính bằng VBA chép đúng từng công thức của TinhCot, TT; tổ hợp nguy hiểm nhất được tính lại bằng công thức Excel ở sheet "
     "TinhCot_NL để đối chiếu.")

# =====================================================================================================
# NoiLuc, KetQua, BD_NL
# =====================================================================================================
op(o="header", sh=NL, logo="A1:A3", da="B:C", ngay="D:D", rev="E:E", nguoi="F:G", bar="B3:G3")
op(o="set", sh=NL, a="B5", v="NỘI LỰC CÁC TỔ HỢP — dán nguyên bảng ETABS Element Forces - Columns (kN, kN-m)", s="w_title")
op(o="merge", sh=NL, a="B5:G5")
op(o="set", sh=NL, a="B6", v="Chưa tính.", s="b_title"); op(o="merge", sh=NL, a="B6:G6")
op(o="name", n="NL_TienDo", ref=f"='{NL}'!$B$6")
op(o="set", sh=NL, a="B7", s="note",
   v=f"Dán bảng ETABS vào ô A{R0_NL}, gồm cả hàng tiêu đề (Story, Column, Output Case, Station, P, M2, M3...); có hoặc không có "
     "hàng đơn vị đều được. Không để hàng trống giữa bảng. Đơn vị kN, kN-m. Thông số cột lấy ở sheet Report. Bấm nút Tính; Esc để "
     "dừng. Mỗi tổ hợp tính bằng VBA, khoảng 0,07 giây; từ 300 tổ hợp trở lên Excel tự mở thêm vài Excel ngầm để tính song song (ô I8).")
op(o="merge", sh=NL, a="B7:G9")
op(o="set", sh=NL, a="I7", v="Số Excel chạy song song", s="note")
op(o="set", sh=NL, a="I8", v=0, s="in")
op(o="valid", sh=NL, a="I8", lst="0,1,2,3,4,5,6,7,8")
op(o="name", n="NL_SoExcel", ref=f"='{NL}'!$I$8")
op(o="set", sh=NL, a="I9", v="Tính cả Excel này. 0 = tự chọn theo CPU; 1 = chỉ Excel này", s="note")
ETABS_HDR = ["Story", "Column", "Unique Name", "Output Case", "Case Type", "Step Type", "Station", "P", "V2", "V3", "T", "M2", "M3",
             "Element", "Elem Station", "Location"]
ETABS_DV = ["", "", "", "", "", "", "m", "kN", "kN", "kN", "kN-m", "kN-m", "kN-m", "", "m", ""]
op(o="block", sh=NL, a=f"A{R0_NL}", rows=[ETABS_HDR], s="th")
op(o="block", sh=NL, a=f"A{R0_NL + 1}", rows=[ETABS_DV], s="th")
op(o="block", sh=NL, a=f"A{R0_NL + 2}", rows=[["Story1", "C1", "1", "ULS01", "Combination", "", 0, -2000.0, 10.0, 15.0, 0.1, 120.0, -80.0, "1", 0, "Bottom"]], s="in")

op(o="header", sh=KQ, logo="A1:A3", da="B:D", ngay="E:E", rev="F:F", nguoi="G:H", bar="B3:T3")
op(o="set", sh=KQ, a="B5", v="GÓC MÔ MEN VÀ HỆ SỐ AN TOÀN TỪNG TỔ HỢP (P, Pu theo dấu ETABS: âm là nén)", s="title")
op(o="set", sh=KQ, a="B6", v=f"='{RP}'!B6", s="note")
hdr = ["STT", "Hàng NoiLuc", "Tầng", "Cột", "Vị trí (m)", "Tổ hợp", "P (kN)", "M2 (kN·m)", "M3 (kN·m)",
       "η phương X (M2)", "η phương Y (M3)", "M2* (kN·m)", "M3* (kN·m)", "M* (kN·m)", "β (độ)", "Biểu đồ (độ)",
       "Pu (kN)", "Mu (kN·m)", "FS", "Kết luận"]
op(o="block", sh=KQ, a="A7", rows=[hdr], s="th")
op(o="cf_ok", sh=KQ, a="T8:T1048576")

op(o="set", sh=BD, a="A1", v="Dấu hiện tại")
cells = [f"'{RP}'!{a}" for a in RP_IN.values()]
stamp = ("=" + '&"|"&'.join(cells) + f'&"|"&SUM({NL}!$A${R0_NL}:$BA$1048576)&"|"&SUMSQ({NL}!$A${R0_NL}:$BA$1048576)'
         f'&"|"&COUNTA({NL}!$A${R0_NL}:$BA$1048576)')
op(o="set", sh=BD, a="B1", v=stamp)
op(o="set", sh=BD, a="A2", v="Dấu lần tính"); op(o="set", sh=BD, a="C2", v="Lúc")
for g, a in enumerate(GOC):
    op(o="set", sh=BD, a=f"{col(1 + 2 * g)}3", v=f"M {a}°"); op(o="set", sh=BD, a=f"{col(2 + 2 * g)}3", v=f"N {a}°")
    op(o="set", sh=BD, a=f"{col(16 + 3 * g)}3", v=f"M chấm {a}°"); op(o="set", sh=BD, a=f"{col(17 + 3 * g)}3", v=f"N chấm {a}°")
    op(o="set", sh=BD, a=f"{col(18 + 3 * g)}3", v=f"STT {a}°")
    op(o="set", sh=BD, a=f"{col(1 + 2 * g)}4", v="=NA()"); op(o="set", sh=BD, a=f"{col(2 + 2 * g)}4", v="=NA()")
    op(o="set", sh=BD, a=f"{col(16 + 3 * g)}4", v="=NA()"); op(o="set", sh=BD, a=f"{col(17 + 3 * g)}4", v="=NA()")
for c, t in [("AQ", "M nguy hiểm"), ("AR", "N nguy hiểm"), ("AT", "M tia OB"), ("AU", "N tia OB"), ("AW", "M (A)"), ("AX", "N (A)")]:
    op(o="set", sh=BD, a=f"{c}3", v=t); op(o="set", sh=BD, a=f"{c}4", v="=NA()")
# danh sách chọn của TinhCot_NL (VBA ghi), cột BH..BK
for c, t, nm in [("BH", "Tầng", "DS_Tang"), ("BI", "Cột", "DS_Cot"), ("BJ", "Vị trí", "DS_ViTri"), ("BK", "Tổ hợp", "DS_ToHop")]:
    op(o="set", sh=BD, a=f"{c}3", v=t)
    name(nm, f"='{BD}'!${c}$4:${c}$4")

# ---------------- đặt tên vùng: tên phải có trước ô dùng nó ----------------
spec = {"sheets": [TC, TT, TH, TI, NL, KQ, RP, TCQ, TTQ, TDQ, BD], "hide": [TTQ, TDQ, BD], "ops": ops,
        "widths": {TC: {"A": 12, "B": 40, "C": 16, "D": 13, "E": 13, "F": 9, "G": 34},
                   TCQ: {"A": 12, "B": 40, "C": 16, "D": 13, "E": 13, "F": 9, "G": 34},
                   RP: {"A": 12, "B": 40, "C": 16, "D": 13, "E": 13, "F": 9, "G": 34},
                   TI: {"A": 12, "B": 22, "C": 40, "D": 12, "E": 8, "F": 14, "G": 14},
                   TH: {"A": 12, "B": 9, "C": 8, "D": 8, "E": 9, "F": 9, "G": 34, "H": 3, "I": 11, "J": 8, "K": 12, "L": 12, "M": 9},
                   NL: {"A": 12, "B": 12, "C": 12, "D": 14, "E": 13, "F": 10, "G": 10, "H": 10, "I": 16},
                   KQ: {"A": 6, "B": 8, "C": 10, "D": 10, "E": 9, "F": 14, "G": 10, "H": 10, "I": 10, "J": 9, "K": 9,
                        "L": 10, "M": 10, "N": 10, "O": 8, "P": 8, "Q": 10, "R": 10, "S": 8, "T": 10}},
        "numfmt": {KQ: {"G:I": "0.00", "J:K": "0.000", "L:N": "0.00", "O": "0.00", "P": "0", "Q:R": "0.0", "S": "0.000"}},
        "print": {TC: f"$A$1:$G${last_tc}", TCQ: f"$A$1:$G${last_tcq}", RP: f"$A$1:$G${last_rp}", KQ: "$A$1:$T$60"},
        "freeze": {TC: "A5", TCQ: "A5", RP: "A5", KQ: "A8", NL: f"A{R0_NL + 1}"},
        "rp_inputs": RP_IN, "r0_nl": R0_NL,
        "sel": {k: f"D{PTQ.rows[k]}" for k in ("Tang", "Cot", "ViTri", "ToHop")}}
json.dump(spec, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
print("ops", len(ops), "| TinhCot hàng cuối", last_tc, "| TinhCot_NL", last_tcq, "| Report", last_rp, "| TT", last_tt)

# =====================================================================================================
# VBA
# =====================================================================================================
sys.path.insert(0, str(HERE))
import vba_b5  # noqa: E402  (cùng thư mục)
code = vba_b5.tao_vba(R0_NL=R0_NL, R0_KQ=8)
open(sys.argv[2], "w", encoding="ascii", newline="").write(code)
sel = [int(spec["sel"][k][1:]) for k in ("Tang", "Cot", "ViTri", "ToHop")]
spec["vba_tcq"] = vba_b5.tao_sheet_tcq(f"D{min(sel)}:D{max(sel)}")
json.dump(spec, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
print("VBA", len(code.splitlines()), "dòng")
