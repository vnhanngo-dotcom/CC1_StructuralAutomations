"""Kế hoạch vá bản 4 thành bản 5 (C01 cột). Không dựng lại sheet: giữ nguyên định dạng anh đã chỉnh trên bản 4.

Dùng: python -I ke_hoach_ban5.py <ke_hoach.json>
Ghi JSON cho apply_c01_ban5.ps1: thứ tự hàng mới của mục I (cắt, dán hàng cũ; hàng mới chép định dạng hàng mẫu),
chữ, công thức đổi, tên vùng, khối tra NoiLuc (TT_NL), khối nối Report (TD_NL), tiêu đề KetQua, NoiLuc.
Nhãn, điều khoản, công thức lấy từ gen_c01_b5.py (NHOM, ud, tim, summ) để khỏi chép hai nơi.
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
SRC = (HERE / "gen_c01_b5.py").read_text(encoding="utf-8")


def doan(a, b, dedent=0):
    s = SRC[SRC.index(a):SRC.index(b)]
    if dedent:
        s = "\n".join(l[dedent:] if l.startswith(" " * dedent) else l for l in s.splitlines())
    return s


NS = {"TCVN": "TCVN 5574:2018 – ", "NL": "NoiLuc", "R0_NL": 11, "KQ": "KetQua"}
exec(doan("NHOM = [", "\ndef muc_I"), NS)
exec(doan("    ud = [", "    r0 = p.r", 4), NS)
exec(doan("NLR = f", 'op(o="set", sh=TTQ, a="BA1"'), NS)
exec("def kq(c):\n    return f\"{KQ}!${c}$8:${c}$1048576\"\n" + doan("MI = f", "for lab, sym, v, v2, unit, note, nf in summ"), NS)
TCVN, NHOM, UD, TIM, SUMM = NS["TCVN"], NS["NHOM"], NS["ud"], NS["tim"], NS["summ"]
RP, TC, TCQ = "Report", "TinhCot", "TinhCot_NL"


def F(s, suf):
    """{Ten} -> Ten + hậu tố."""
    return re.sub(r"\{([A-Za-z0-9_]+)\}", lambda m: m.group(1) + suf, s) if isinstance(s, str) else s


# Hàng của bản 4 (giống nhau ở TinhCot, TinhCot_NL, Report hàng 8..26)
OLD = {"ten": 8, "Loai": 9, "Cx": 10, "Cy": 11, "c": 12, "H": 13, "psi": 14, "nXY": 15, "d": 16, "Lb": 17, "nBG": 18, "dBG": 19,
       "CapBT": 20, "Thep": 21, "gb": 22, "NganHan": 23, "PhiL": 24, "E0Hai": 25, "FSyc": 26,
       # chỉ TinhCot, TinhCot_NL
       "Rb0": 35, "Rb": 36, "Eb": 37, "Rs": 38, "Rsc": 39, "Es": 40, "eps1": 41, "eps2": 42, "A": 45, "n": 46, "As": 47, "mu": 48}
TH_ROW = 51   # hàng tiêu đề bảng (mẫu định dạng cho hàng nhóm)
CALC_ROW = 35  # hàng công thức (mẫu cho hàng mới)
VACH = [9, 17, 18, 19]   # hàng vách: chuyển sang TD_NL (tên vùng vẫn dùng ở TT), không hiện nữa


def nhom_items(mode, rp_rows=None):
    """Các hàng nhóm 1-4. mode: RP, TC, TCQ."""
    sh = {"RP": RP, "TC": TC, "TCQ": TCQ}[mode]
    suf = "" if mode == "TC" else "_Q"
    out = []
    for gt, lines in NHOM:
        tpl = [TC, TH_ROW] if mode == "RP" else [sh, TH_ROW]
        out.append({"key": "grp", "tpl": tpl, "B": gt, "C": "", "D": "", "E": "", "F": "", "G": "", "merge": "B:G", "grp": True})
        for key, lab, sym, v, v2, unit, note, kind, nf, valid, nd, ne in lines:
            if key == "L0":
                continue   # L0 đã có ở mục III
            it = {"key": key, "B": lab, "C": sym, "F": unit, "G": note}
            o = OLD.get(key)
            if mode == "RP":
                if o is not None and o <= 26:
                    it["src"] = o                       # ô nhập của anh: giữ giá trị
                else:
                    it["tpl"] = [TC, o if o else CALC_ROW]
                    g = lambda x: F(re.sub(r"\{(EPS_[a-z0-9]+)\}", lambda m: m.group(1), x), suf)
                    it["D"] = g(v)
                    it["E"] = g(v2) if v2 is not None else ""
                    it["nf"] = nf
            elif mode == "TC":
                if o is not None:
                    it["src"] = o
                else:
                    it["tpl"] = [sh, CALC_ROW]
                    it["D"] = F(v, suf)
                    it["E"] = ""
                    it["nf"] = nf
            else:   # TCQ: hiện lại số của Report
                if o is not None:
                    it["src"] = o
                else:
                    it["tpl"] = [sh, CALC_ROW]
                r = rp_rows[key]
                it["D"] = f"='{RP}'!$D${r}"
                it["E"] = f"='{RP}'!$E${r}" if v2 is not None else ""
                it["nf"] = nf
                it["style_calc"] = True
            out.append(it)
    return out


def hang_cuoi(items, first):
    return {it["key"]: first + i for i, it in enumerate(items) if it.get("key") and it["key"] != "grp"}


# ---------------- Report: hàng 7..37 ----------------
rp = [{"key": "title", "src": 7, "B": "I. THÔNG SỐ CỘT (dùng chung cho mọi tổ hợp)"},
      {"key": "TenCot", "src": 8, "B": "Tên cột", "C": "", "D": "C12"},
      {"key": "TenTang", "tpl": [RP, 8], "B": "Tầng", "C": "", "D": "Story1", "merge": "D:G"}]
rp += nhom_items("RP")
rp += [{"key": "blank1", "src": 27}, {"key": "II", "src": 28, "B": "II. KẾT QUẢ TỔNG HỢP"}]
for i, (lab, sym, v, v2, unit, note, nf) in enumerate(SUMM):
    rp.append({"key": f"s{i}", "src": 29 + i, "B": lab, "C": sym, "D": v, "E": v2 or "", "F": unit, "G": note, "nf": nf})
rp += [{"key": "KL", "src": 36}, {"key": "blank2", "src": 37}]
RP_ROWS = hang_cuoi(rp, 7)

# ---------------- TinhCot: hàng 7..49 ----------------
def phieu(mode):
    sh = TC if mode == "TC" else TCQ
    suf = "" if mode == "TC" else "_Q"
    it = [{"key": "title", "src": 7, "B": "I. THÔNG SỐ ĐẦU VÀO"}]
    if mode == "TC":
        it.append({"key": "ten", "src": 8, "B": "Cấu kiện, vị trí"})
    else:
        for j, (key, lab, nm, ds) in enumerate([("Tang", "Tầng (Story)", "SEL_Tang", "DS_Tang"), ("Cot", "Cột (Column)", "SEL_Cot", "DS_Cot"),
                                                 ("ViTri", "Vị trí (Station, m)", "SEL_ViTri", "DS_ViTri"),
                                                 ("ToHop", "Tổ hợp (Output Case)", "SEL_ToHop", "DS_ToHop")]):
            d = {"key": key, "B": lab, "C": "", "D": "", "merge": "D:G", "valid": "=" + ds, "nameD": nm + "_Q", "input": True}
            if j == 0:
                d["src"] = 8
            else:
                d["tpl"] = [sh, 8]
            it.append(d)
    it += nhom_items(mode, RP_ROWS)
    it += [{"key": "blank1", "src": 27}, {"key": "II", "src": 28, "B": "II. NỘI LỰC (theo ETABS: P âm là nén, dương là kéo)"}]
    if mode == "TC":
        it.append({"key": "tohop", "src": 29, "B": "Tổ hợp, tiết diện"})
        it.append({"key": "P", "src": 30, "B": "Lực dọc", "C": "P", "F": "kN", "G": "ETABS: P (âm là nén)", "neg": True, "nameD": "NL_P"})
        it.append({"key": "M2", "src": 32, "B": "Mô men M2 (= M22, uốn theo cạnh X)", "C": "M2", "F": "kN·m", "G": "ETABS: M2"})
        it.append({"key": "M3", "src": 31, "B": "Mô men M3 (= M33, uốn theo cạnh Y)", "C": "M3", "F": "kN·m", "G": "ETABS: M3"})
    else:
        it.append({"key": "P", "src": 30, "B": "Lực dọc", "C": "P", "D": '=IF(NL_Dong_Q=0,"—",NL_Pv_Q)', "F": "kN",
                   "G": "ETABS: P (âm là nén), lấy từ NoiLuc", "nameD": "NL_P_Q", "nf": "0.00"})
        it.append({"key": "M2", "src": 32, "B": "Mô men M2 (= M22, uốn theo cạnh X)", "C": "M2", "D": '=IF(NL_Dong_Q=0,"—",NL_M2v_Q)',
                   "F": "kN·m", "G": "ETABS: M2, lấy từ NoiLuc", "nf": "0.00"})
        it.append({"key": "M3", "src": 31, "B": "Mô men M3 (= M33, uốn theo cạnh Y)", "C": "M3", "D": '=IF(NL_Dong_Q=0,"—",NL_M3v_Q)',
                   "F": "kN·m", "G": "ETABS: M3, lấy từ NoiLuc", "nf": "0.00"})
    it.append({"key": "blank2", "src": 49})
    # các hàng sau khối (theo số hàng cũ; bộ vá cộng độ lệch)
    sau = [{"old": 50, "B": "III. ẢNH HƯỞNG CỦA UỐN DỌC (TCVN 5574:2018, Điều 8.1.2.4.2)"},
           {"old": 51, "D": "Phương X (M2)", "E": "Phương Y (M3)"}]
    for j, (k, lab, sym, fx, fy, unit, note, nf) in enumerate(UD):
        sau.append({"old": 52 + j, "B": lab, "C": sym, "F": unit, "G": note})
    sau.append({"old": 70, "B": "IV. KẾT QUẢ (TCVN 5574:2018, Điều 8.1.2.7)"})
    kqd = [("Mô men tính toán gộp: √(M3*² + M2*²)", "M", "kN·m", ""),
           ("Góc của mô men (từ trục M3 về trục M2)", "β", "độ", ""),
           ("Góc trục trung hòa (pháp tuyến vùng nén)", "θ", "độ", "Giải để mô men chịu được cùng hướng β"),
           ("Chiều cao vùng nén", "x", "mm", "Đo theo pháp tuyến trục trung hòa"),
           ("Biến dạng: thớ bê tông nén nhất | thanh thép kéo nhất", "εb,max | εs,max", "",
            TCVN + "CT (70): εb,max ≤ εb,u, εb,u theo CT (86); CT (71): εs,max ≤ εs,u"),
           ("Nội lực giới hạn trên tia OA: P | M", "Pu | Mu", "kN | kN·m",
            "Điểm B: giao tia OA với biểu đồ tương tác. Pu theo dấu ETABS (âm là nén)"),
           ("Hệ số an toàn", "FS = OB/OA", "", ""),
           ("Kết luận", "FS ≥ [FS]", "", "")]
    for j, (lab, sym, unit, note) in enumerate(kqd):
        d = {"old": 71 + j, "B": lab, "C": sym, "F": unit, "G": note}
        if j == 5:
            d["D"] = F('=IFERROR(-{TT_NB},"—")', suf)
        sau.append(d)
    if mode == "TC":
        sau.append({"old": 118, "B": "Biểu đồ bê tông, cốt thép hai đoạn thẳng (TCVN 5574:2018 Điều 6.1.4.3, 6.2.4); tiết diện phẳng; "
                                      "bỏ qua bê tông chịu kéo; trừ diện tích bê tông tại thanh thép. Thép đặt đều theo chu vi, đối xứng "
                                      "hai trục. Lưới 40×40 thớ. Mặt cắt vẽ cùng tỉ lệ hai trục."})
    return it, sau


tc, tc_sau = phieu("TC")
tcq, tcq_sau = phieu("TCQ")
TC_ROWS, TCQ_ROWS = hang_cuoi(tc, 7), hang_cuoi(tcq, 7)

rp_sau = [{"old": 38, "B": "III. BIỂU ĐỒ TƯƠNG TÁC (BĐTT) N–M"},
          {"old": 39, "B": "Đường và điểm đậm: khả năng chịu lực. Chấm xanh: tổ hợp có góc β gần góc của biểu đồ nhất (lệch tối đa 7,5°), "
                           "vẽ (M*, |P|) với trục đứng nén ở trên mang dấu dương, kéo ở dưới mang dấu âm. Tám biểu đồ cùng thang trục. "
                           "Chấm chỉ để quan sát; FS kết luận lấy ở sheet KetQua, tính đúng tại β của từng tổ hợp. Góc β đo từ trục M3 "
                           "về trục M2, dùng |M3|, |M2| (tiết diện đối xứng)."},
          {"old": 113, "B": "Cách tính như sheet TinhCot: TCVN 5574:2018 Điều 8.1.2.7, biểu đồ bê tông, cốt thép hai đoạn thẳng (Điều 6.1.4.3, "
                            "6.2.4); tiết diện phẳng; bỏ qua bê tông chịu kéo; lưới 40×40 thớ; uốn dọc theo Điều 8.1.2.4.2 với φL ở mục I. "
                            "Mỗi tổ hợp và tám biểu đồ tính bằng VBA chép đúng từng công thức của TinhCot, TT; tổ hợp nguy hiểm nhất được "
                            "tính lại bằng công thức Excel ở sheet TinhCot_NL để đối chiếu."}]

# ---------------- TD_NL: ô nối Report (VBA và TT_NL đọc ở đây) ----------------
TDP = [("TD_Cx", "Cx", "D"), ("TD_Cy", "Cy", "D"), ("TD_c", "c", "D"), ("TD_nX", "nXY", "D"), ("TD_nY", "nXY", "E"), ("TD_d", "d", "D"),
       ("TD_H", "H", "D"), ("TD_PsiX", "psi", "D"), ("TD_PsiY", "psi", "E"), ("TD_PhiL", "PhiL", "D"), ("TD_E0Hai", "E0Hai", "D"),
       ("KQ_FSyc", "FSyc", "D"), ("VL_CapBT", "CapBT", "D"), ("VL_Thep", "Thep", "D"), ("VL_gb1", "gb", "D"), ("VL_gb3", "gb", "E"),
       ("VL_NganHan", "NganHan", "D"), ("VL_Rb", "Rb", "D"), ("VL_Eb", "Eb", "D"), ("VL_Rs", "Rs", "D"), ("VL_Rsc", "Rsc", "D"),
       ("VL_Es", "Es", "D"), ("EPS_b0", "eps1", "D"), ("EPS_b1", "eps1", "E"), ("EPS_b2", "eps2", "D"), ("EPS_su", "eps2", "E")]
td = [{"r": 2 + i, "lab": nm, "f": f"='{RP}'!${c}${RP_ROWS[key]}", "name": nm + "_Q"} for i, (nm, key, c) in enumerate(TDP)]
td.append({"r": 2 + len(TDP), "lab": "TD_As", "f": "=SUM(B_A_Q)", "name": "TD_As_Q"})

tim = [{"r": 2 + i, "lab": lab, "f": f, "name": nm + "_Q"} for i, (nm, lab, f) in enumerate(TIM)]

# dấu đầu vào cho BD_NL!B1 (đổi ô nhập hoặc NoiLuc thì Report báo tính lại)
vao = [f"'{RP}'!$D${RP_ROWS[k]}" for k in ("TenCot", "TenTang")]
for gt, lines in NHOM:
    for key, lab, sym, v, v2, unit, note, kind, nf, valid, nd, ne in lines:
        if kind == "in":
            vao.append(f"'{RP}'!$D${RP_ROWS[key]}")
            if v2 is not None:
                vao.append(f"'{RP}'!$E${RP_ROWS[key]}")
stamp = ("=" + '&"|"&'.join(vao) + '&"|"&SUM(NoiLuc!$A$11:$BA$1048576)&"|"&SUMSQ(NoiLuc!$A$11:$BA$1048576)'
         '&"|"&COUNTA(NoiLuc!$A$11:$BA$1048576)')

plan = {
    "blocks": [{"sh": RP, "first": 7, "last": 37, "items": rp, "sau": rp_sau},
               {"sh": TC, "first": 7, "last": 49, "items": tc, "sau": tc_sau},
               {"sh": TCQ, "first": 7, "last": 49, "items": tcq, "sau": tcq_sau}],
    "vach": VACH,
    "names": {"TC_N": f"=-'{TC}'!$D${TC_ROWS['P']}", "TCQ_N": f"=-'{TCQ}'!$D${TCQ_ROWS['P']}"},
    "td": td, "tim": tim, "stamp": stamp,
    "tcq_note": '=IF(NL_Dong_Q=0,"Không thấy hàng nào trong NoiLuc khớp Tầng, Cột, Vị trí, Tổ hợp đã chọn.",'
                '"Nội lực lấy từ NoiLuc hàng "&NL_Dong_Q&". Thông số cột, vật liệu lấy từ sheet Report.")',
    "sel": f"D{TCQ_ROWS['Tang']}:D{TCQ_ROWS['ToHop']}",
    "top": [{"sh": RP, "a": "B5", "v": "NÉN UỐN XIÊN CỘT — NHIỀU TỔ HỢP NỘI LỰC (TCVN 5574:2018, Điều 8.1.2.7)"},
            {"sh": TC, "a": "B5", "v": "NÉN UỐN XIÊN CỘT — MÔ HÌNH BIẾN DẠNG PHI TUYẾN (TCVN 5574:2018, Điều 8.1.2.7)"},
            {"sh": TCQ, "a": "B5", "v": "KIỂM TAY MỘT TỔ HỢP — NÉN UỐN XIÊN CỘT (TCVN 5574:2018, Điều 8.1.2.7)"},
            {"sh": "00_ThongTin", "a": "C9", "v": "Nén uốn xiên cột (bản cơ bản)"}],
    "rp_rows": RP_ROWS, "tc_rows": TC_ROWS, "tcq_rows": TCQ_ROWS,
}
json.dump(plan, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Report", len(rp), "hàng (cũ 31) | TinhCot", len(tc), "(cũ 43) | TinhCot_NL", len(tcq), "(cũ 43)")
print("Report:", {k: RP_ROWS[k] for k in ("TenCot", "TenTang", "CapBT", "Cx", "nXY", "FSyc")})
print("TinhCot P", TC_ROWS["P"], "| TinhCot_NL P", TCQ_ROWS["P"], "chọn", plan["sel"])
