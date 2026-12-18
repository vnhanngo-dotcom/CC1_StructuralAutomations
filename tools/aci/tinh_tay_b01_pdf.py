import io
import json
import sys
from math import pi, sqrt
from pathlib import Path

import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
GOC = Path(__file__).resolve().parents[2]
RA = Path(sys.argv[1]) if len(sys.argv) > 1 else GOC / "docs/tinh-toan/ACI/B01_ACI_07_TinhTay_TuKiem.pdf"
CA = {p.stem[:4]: json.loads(p.read_text(encoding="utf-8")) for p in (GOC / "tests/cases/ACI/B01").glob("CK*.json")}


def f(x, n=2):
    s = f"{x:,.{n}f}".replace(",", " ").replace(".", ",")
    return s.replace("-", "−")


def A(n, d):
    return n * pi * d * d / 4


def kq(ma, ten):
    return CA[ma]["ket_qua"][ten]["gia_tri"]


DEM = {"khop": 0, "lech": 0}


class Bang:
    def __init__(self):
        self.hang = []

    def tieu_de(self, t):
        self.hang.append(("td", t))

    def buoc(self, ky_hieu, cong_thuc, thay_so, gia_tri, don_vi, n=2, so_voi=None, trich=""):
        if so_voi is None:
            tt = "—"
        else:
            ok = abs(gia_tri - so_voi) <= 0.002 * abs(so_voi) + 1e-9
            DEM["khop" if ok else "lech"] += 1
            tt = f"{f(so_voi, n)}<br/><b>{'Khớp' if ok else 'LỆCH'}</b>"
        self.hang.append(("b", ky_hieu, cong_thuc, thay_so, f"<b>{f(gia_tri, n)}</b> {don_vi}", tt, trich))

    def html(self):
        out = ['<table class="b"><tr><th style="width:4%">#</th><th style="width:9%">Đại lượng</th>'
               '<th style="width:22%">Công thức</th><th style="width:31%">Thay số</th><th style="width:12%">Kết quả</th>'
               '<th style="width:9%">Ca kiểm</th><th style="width:13%">Điều khoản (trang PDF)</th></tr>']
        i = 0
        for h in self.hang:
            if h[0] == "td":
                out.append(f'<tr><td colspan="7" class="nhom">{h[1]}</td></tr>')
                continue
            i += 1
            out.append(f'<tr><td class="c">{i}</td><td>{h[1]}</td><td>{h[2]}</td><td>{h[3]}</td>'
                       f'<td class="r">{h[4]}</td><td class="c">{h[5]}</td><td>{h[6]}</td></tr>')
        out.append("</table>")
        return "".join(out)


def kqg(ma, ten):
    r = CA[ma]["ket_qua"].get(ten)
    return None if r is None else r["gia_tri"]


def so_nhan(B, ten, tay, ma, khoa):
    mg = kqg(ma, khoa)
    ok = mg == tay
    DEM["khop" if ok else "lech"] += 1
    B.hang.append(("b", ten, "", "", f"<b>{'Đạt' if tay else 'Không đạt'}</b>",
                   f"{'Đạt' if mg else 'Không đạt'}<br/><b>{'Khớp' if ok else 'LỆCH'}</b>", ""))


def b1_tay(fc):
    if fc <= 28:
        return 0.85, f"0,85 khi 17 ≤ f'c = {f(fc,0)} ≤ 28 MPa"
    return 0.85 - 0.05 * (fc - 28) / 7, f"0,85 − 0,05·({f(fc,0)} − 28)/7"


def tay_uon(B, ma, h_, fc, fy, b, h, As, As_ta, y_keo, y1, Asp, Asp_ta, dp, Mu):
    d, dt = h - y_keo, h - y1
    B.buoc("As", As_ta, "", As, "mm²", 1)
    B.buoc("d; dt", "h − ȳ<sub>kéo</sub>; h − y<sub>1</sub>", f"{f(h,0)} − {f(y_keo,2)}; {f(h,0)} − {f(y1,1)}", d, f"; {f(dt,1)} mm", 2,
           trich="Phần 1 bước 7–8")
    b1, b1_ta = b1_tay(fc)
    B.buoc("β1", "Bảng 22.2.2.4.3", b1_ta, b1, "", 4, trich="Bảng 22.2.2.4.3 (401)")
    ety = fy / 200000
    k = 0.85 * fc * b1 * b
    fsp, Asp_t = 0.0, Asp
    if Asp > 0:
        B.buoc("As'; d'", Asp_ta, "", Asp, f"mm²; d' = {f(dp,1)} mm", 1)
        cY = (As * fy - Asp * (fy - 0.85 * fc)) / k
        B.buoc("c<sub>Y</sub>", "[As·fy − As'·(fy − 0,85·f'c)] / (0,85·f'c·β1·b)",
               f"[{f(As,1)}·{f(fy,0)} − {f(Asp,1)}·({f(fy,0)} − {f(0.85*fc,2)})] / ({f(k,1)})", cY, "mm", 2, trich="§22.2 (400–401)")
        eY = 0.003 * (cY - dp) / cY if cY > dp else None
        if eY is not None:
            B.buoc("ε<sub>s</sub>'", "0,003·(c<sub>Y</sub> − d')/c<sub>Y</sub>", f"0,003·({f(cY)} − {f(dp,1)})/{f(cY)}", eY, f"(ε<sub>ty</sub> = {f(ety,5)})", 5,
                   trich="§22.2.2.1 (400)")
        if eY is not None and eY >= ety:
            B.tieu_de("Thép nén chảy: c = c<sub>Y</sub>, fs' = fy (phần 1 bước 12)")
            c, fsp = cY, fy
        else:
            B.tieu_de("c<sub>Y</sub> ≤ d' hoặc ε<sub>s</sub>' < ε<sub>ty</sub>: thép nén chưa chảy, giải bậc hai (phần 1 bước 13)")
            Bq, Cq = Asp * (600 - 0.85 * fc) - As * fy, -600 * Asp * dp
            cE = (-Bq + sqrt(Bq * Bq - 4 * k * Cq)) / (2 * k)
            B.buoc("c<sub>E</sub>", "[−B + √(B² − 4AC)]/(2A); A = 0,85·f'c·β1·b; B = As'·(600 − 0,85·f'c) − As·fy; C = −600·As'·d'",
                   f"A = {f(k,1)}; B = {f(Bq,0)}; C = {f(Cq,0)}", cE, "mm", 2, trich="§22.2, §20.2.2.1 (400, 375)")
            if cE <= dp:
                B.tieu_de(f"c<sub>E</sub> ≤ d' = {f(dp,1)}: thép nén nằm trên trục trung hòa, bỏ thép nén (phần 1 bước 14)")
                c, Asp_t = As * fy / k, 0.0
                B.buoc("c", "As·fy/(0,85·f'c·β1·b)", f"{f(As,1)}·{f(fy,0)}/{f(k,1)}", c, "mm", 2, kqg(ma, f"{h_}_c_mm"))
            else:
                c, fsp = cE, 600 * (cE - dp) / cE
        if Asp_t > 0:
            B.buoc("c", "c đã chọn", "", c, "mm", 2, kqg(ma, f"{h_}_c_mm"))
            B.buoc("fs'", "min(fy; 600·(c − d')/c)", f"min({f(fy,0)}; 600·({f(c)} − {f(dp,1)})/{f(c)})", fsp, "MPa", 2,
                   kqg(ma, f"{h_}_fs_nen_MPa"), "§20.2.2.1 (375)")
    else:
        c = As * fy / k
        B.buoc("c", "As·fy/(0,85·f'c·β1·b) (không thép nén)", f"{f(As,1)}·{f(fy,0)}/{f(k,1)}", c, "mm", 2, kqg(ma, f"{h_}_c_mm"))
    a = b1 * c
    M1 = 0.85 * fc * b * a * (d - a / 2)
    M2 = Asp_t * (fsp - 0.85 * fc) * (d - dp) if Asp_t > 0 else 0.0
    B.buoc("Mn", "0,85·f'c·b·a·(d − a/2) + As'·(fs' − 0,85·f'c)·(d − d'), a = β1·c",
           f"a = {f(a)}; {f(M1/1e6,3)} + {f(M2/1e6,3)}", (M1 + M2) / 1e6, "kN·m", 3, trich="§22.3.1.1 (401)")
    et = 0.003 * (dt - c) / c
    B.buoc("ε<sub>t</sub>", "0,003·(dt − c)/c", f"0,003·({f(dt,1)} − {f(c)})/{f(c)}", et, "", 5, kqg(ma, f"{h_}_eps_t"), "§21.2.2 (395)")
    if et >= ety + 0.003:
        phi, ph_ta = 0.9, f"ε<sub>t</sub> ≥ ε<sub>ty</sub> + 0,003 = {f(ety+0.003,5)}: kéo khống chế"
    elif et > ety:
        phi = 0.65 + 0.25 * (et - ety) / 0.003
        ph_ta = f"0,65 + 0,25·({f(et,5)} − {f(ety,5)})/0,003 (chuyển tiếp)"
    else:
        phi, ph_ta = 0.65, "nén khống chế"
    B.buoc("φ", "Bảng 21.2.2", ph_ta, phi, "", 4, kqg(ma, f"{h_}_phi"), "Bảng 21.2.2 (395)")
    pM = phi * (M1 + M2) / 1e6
    B.buoc("φMn", "φ·Mn", f"{f(phi,4)}·{f((M1+M2)/1e6,3)}", pM, "kN·m", 3, kqg(ma, f"{h_}_phiMn_kNm"), "§9.5.1.1 (135)")
    Mabs = abs(Mu)
    Asr = None
    if Mabs > 0:
        B.buoc("FS<sub>M</sub>", "φMn/|Mu|", f"{f(pM,3)}/{f(Mabs/1e6,0)}", pM / (Mabs / 1e6), "", 4, kqg(ma, f"{h_}_FS_M"))
        Rn = Mabs / (0.9 * b * d * d)
        Asr = 0.85 * fc / fy * (1 - sqrt(1 - 2 * Rn / (0.85 * fc))) * b * d
        B.buoc("As,req", "Rn = |Mu|/(0,9·b·d²); (0,85·f'c/fy)·[1 − √(1 − 2Rn/(0,85·f'c))]·b·d", f"Rn = {f(Rn,4)} MPa", Asr, "mm²", 2,
               kqg(ma, f"{h_}_As_req_mm2"), "Phần 1 bước 23–26")
    else:
        B.tieu_de("Mu = 0: FS<sub>M</sub> hiện \"—\", không yêu cầu As,min (phần 1 bước 22, 29)")
    fym = min(fy, 550)
    Amin = max(0.25 * sqrt(fc), 1.4) * b * d / fym
    B.buoc("As,min", "max(0,25·√f'c; 1,4)·b·d/fy", f"max({f(0.25*sqrt(fc),4)}; 1,4)·{f(b,0)}·{f(d,2)}/{f(fym,0)}", Amin, "mm²", 2,
           kqg(ma, f"{h_}_As_min_mm2"), "§9.6.1.2 (137–138)")
    kt = True if Mabs == 0 else (As >= Amin or (Asr is not None and As >= 4 / 3 * Asr))
    so_nhan(B, f"KT As,min: As = {f(As,1)} ≥ As,min, hoặc ≥ (4/3)·As,req = {f(4/3*Asr,1) if Asr else '—'} (§9.6.1.3)", kt, ma, f"{h_}_KT_Asmin")
    return d


def tay_cat(B, ma, fc, fyt, b, h, d, As_min_bt, n, dw, s, Vu, Nu=0.0):
    rho = As_min_bt / (b * d)
    B.buoc("d; ρw", "min(d trên; d dưới); min(As)/(bw·d) (L8-B)", f"{f(As_min_bt,1)}/({f(b,0)}·{f(d,2)})", rho, f"(d = {f(d,2)} mm)", 6,
           kqg(ma, "rho_w"), "Bảng 22.5.5.1 (406)")
    Av = n * pi * dw * dw / 4
    Avm = max(0.062 * sqrt(fc), 0.35) * b / fyt
    du = Av / s >= Avm
    B.buoc("Av/s", f"{n}·π·{f(dw,0)}²/4/s", f"{f(Av,1)}/{f(s,0)} (Av,min/s = {f(Avm,4)})", Av / s, "mm²/mm", 4,
           trich=("≥ Av,min → Đạt" if du else "< Av,min") + "; Bảng 9.6.3.4 (140)")
    sq = sqrt(fc) if du else min(sqrt(fc), 8.3)
    ls = min(1.0, sqrt(2 / (1 + 0.004 * d)))
    B.buoc("λs", "√(2/(1 + 0,004·d)) ≤ 1", f"√(2/(1 + 0,004·{f(d,2)}))", ls, "", 6, kqg(ma, "lambda_s"), "(22.5.5.1.3) (407)")
    Vca = 0.17 * sq * b * d
    Vcb = 0.66 * rho ** (1 / 3) * sq * b * d
    if du:
        Vc = min(max(Vca, Vcb), 0.42 * sq * b * d)
        B.buoc("Vc", "max(0,17·√f'c; 0,66·ρw^(1/3)·√f'c)·bw·d (L7-C)", f"max({f(Vca/1e3,3)}; {f(Vcb/1e3,3)})", Vc / 1e3, "kN", 3,
               kqg(ma, "Vc_kN"), "Bảng 22.5.5.1(a)(b) (406)")
    else:
        Vc = 0.66 * ls * rho ** (1 / 3) * sq * b * d
        B.buoc("Vc", "0,66·λs·ρw^(1/3)·√f'c·bw·d", "", Vc / 1e3, "kN", 3, kqg(ma, "Vc_kN"), "Bảng 22.5.5.1(c) (406)")
    fy_ = min(fyt, 420)
    Vs = Av * fy_ * d / s
    B.buoc("Vs", "Av·fyt·d/s", f"{f(Av,1)}·{f(fy_,0)}·{f(d,2)}/{f(s,0)}", Vs / 1e3, "kN", 3, kqg(ma, "Vs_kN"), "(22.5.8.5.3) (412)")
    pV = 0.75 * (Vc + Vs)
    B.buoc("φVn", "0,75·(Vc + Vs)", f"0,75·({f(Vc/1e3,3)} + {f(Vs/1e3,3)})", pV / 1e3, "kN", 3, kqg(ma, "phiVn_kN"), "§22.5.1.1 (403)")
    B.buoc("FS<sub>V</sub>", "φVn/Vu", f"{f(pV/1e3,3)}/{f(Vu/1e3,0)}", pV / Vu, "", 4, kqg(ma, "FS_V"))
    Vsr = max(0.0, Vu / 0.75 - Vc)
    can = Vu > 0.083 * 0.75 * sqrt(fc) * b * d
    Avr = max(Vsr / (fy_ * d), Avm if can else 0.0)
    B.buoc("Av/s cần", "max(Vs,req/(fyt·d); Av,min/s nếu Vu > 0,083·φ·√f'c·bw·d)",
           f"Vs,req = {f(Vsr/1e3,3)} kN; ngưỡng Av,min {f(0.083*0.75*sqrt(fc)*b*d/1e3,2)} kN → {'cần' if can else 'không cần'}",
           Avr, "mm²/mm", 5, kqg(ma, "Av_s_req_mm2_mm"), "§9.6.3.1 (138), (22.5.8.1) (411)")
    lon = Vsr > 0.33 * sqrt(fc) * b * d
    sm = min(d / 4, 300) if lon else min(d / 2, 600)
    B.buoc("s<sub>max</sub> dọc", "min(d/4; 300) nếu Vs,req > 0,33·√f'c·bw·d, ngược lại min(d/2; 600)", f"d = {f(d,2)}", sm, "mm", 2,
           kqg(ma, "s_max_doc_mm"), "Bảng 9.7.6.2.2 (149)")
    Acp, pcp = b * h, 2 * (b + h)
    kN = sqrt(max(1 + min(Nu, 0) / (0.33 * b * h * min(sqrt(fc), 8.3)), 0)) if Nu else 1.0
    pT = 0.75 * 0.083 * min(sqrt(fc), 8.3) * Acp ** 2 / pcp * kN
    B.buoc("φTth", "0,75·0,083·√f'c·(Acp²/pcp)·k<sub>N</sub>", f"0,75·0,083·{f(sqrt(fc),4)}·{f(Acp,0)}²/{f(pcp,0)}", pT / 1e6, "kN·m", 3,
           kqg(ma, "phiTth_kNm"), "Bảng 22.7.4.1(a) (426)")
    return Vc, Vsr


def ck02():
    B = Bang()
    fc, fy, b, h = 28, 420, 300, 600
    y1 = 40 + 10 + 12.5
    y2 = y1 + 12.5 + 30 + 12.5
    As = A(7, 25)
    yk = (A(4, 25) * y1 + A(3, 25) * y2) / As
    B.tieu_de(f"A. Uốn M dương = 420 kN·m: thép dưới 4Ø25 + 3Ø25 (hai lớp, y<sub>1</sub> = {f(y1,1)}, y<sub>2</sub> = {f(y2,1)} mm, ȳ = {f(yk,2)} mm), thép trên 3Ø22 nén")
    d = tay_uon(B, "CK02", "duong", fc, fy, b, h, As, "4Ø25 + 3Ø25", yk, y1, A(3, 22), "3Ø22, d' = 40 + 10 + 11", 61, 420e6)
    B.tieu_de("B. Uốn M âm = 100 kN·m: thép trên 3Ø22 kéo, thép dưới 7Ø25 nén")
    d2 = tay_uon(B, "CK02", "am", fc, fy, b, h, A(3, 22), "3Ø22", 61, 61, As, "7Ø25", yk, -100e6)
    B.tieu_de("C. Cắt: Vu = 250 kN, đai 2 nhánh Ø10 a150")
    tay_cat(B, "CK02", fc, 420, b, h, min(d, d2), A(3, 22), 2, 10, 150, 250e3)
    dv = dau_vao("CK02", [("Tiết diện", "300 × 600 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép dưới", "4Ø25 + 3Ø25, khoảng hở lớp 30 mm"),
                          ("Thép trên", "3Ø22"), ("Đai", "2 nhánh Ø10 a150"), ("Nội lực", "M+ 420, M− −100 kN·m; V 250 kN")])
    return "CK02 — Cốt kép, thép nén chưa chảy", dv, B.html()


def ck03():
    B = Bang()
    fc, fy, b, h = 28, 420, 300, 500
    B.tieu_de("A. Uốn M dương = 80 kN·m: thép dưới 3Ø18 kéo, thép trên 2Ø18 nén")
    d = tay_uon(B, "CK03", "duong", fc, fy, b, h, A(3, 18), "3Ø18", 59, 59, A(2, 18), "2Ø18, d' = 40 + 10 + 9", 59, 80e6)
    B.tieu_de("B. Uốn M âm = 0: thép trên 2Ø18 kéo")
    tay_uon(B, "CK03", "am", fc, fy, b, h, A(2, 18), "2Ø18", 59, 59, A(3, 18), "3Ø18", 59, 0.0)
    B.tieu_de("C. Cắt: Vu = 60 kN, đai 2 nhánh Ø10 a200")
    tay_cat(B, "CK03", fc, 420, b, h, d, A(2, 18), 2, 10, 200, 60e3)
    dv = dau_vao("CK03", [("Tiết diện", "300 × 500 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép", "dưới 3Ø18, trên 2Ø18"),
                          ("Đai", "2 nhánh Ø10 a200"), ("Nội lực", "M+ 80, M− 0 kN·m; V 60 kN")])
    return "CK03 — Mô men âm bằng 0", dv, B.html()


def ck06():
    B = Bang()
    fc, fy, b, h = 25, 420, 250, 500
    y1 = 40 + 10 + 12.5
    y2 = y1 + 12.5 + 30 + 12.5
    As = A(5, 25)
    yk = (A(3, 25) * y1 + A(2, 25) * y2) / As
    B.tieu_de(f"A. Uốn M dương = 250 kN·m: thép dưới 3Ø25 + 2Ø25 (ȳ = {f(yk,2)} mm), thép trên 2Ø14 nén")
    d = tay_uon(B, "CK06", "duong", fc, fy, b, h, As, "3Ø25 + 2Ø25", yk, y1, A(2, 14), "2Ø14, d' = 40 + 10 + 7", 57, 250e6)
    B.tieu_de("ε<sub>t</sub> < ε<sub>ty</sub> + 0,003: vùng chuyển tiếp, không đạt §9.3.3.1 (trang 132)")
    so_nhan(B, "KT kéo khống chế (§9.3.3.1)", False, "CK06", "duong_KT_tc")
    B.tieu_de("B. Uốn M âm = 30 kN·m: thép trên 2Ø14 kéo")
    d2 = tay_uon(B, "CK06", "am", fc, fy, b, h, A(2, 14), "2Ø14", 57, 57, As, "5Ø25", yk, -30e6)
    B.tieu_de("C. Cắt: Vu = 120 kN, đai 2 nhánh Ø10 a150")
    tay_cat(B, "CK06", fc, 420, b, h, min(d, d2), A(2, 14), 2, 10, 150, 120e3)
    dv = dau_vao("CK06", [("Tiết diện", "250 × 500 mm"), ("Vật liệu", "f'c 25, fy = fyt = 420 MPa"), ("Thép dưới", "3Ø25 + 2Ø25"),
                          ("Thép trên", "2Ø14"), ("Đai", "2 nhánh Ø10 a150"), ("Nội lực", "M+ 250, M− −30 kN·m; V 120 kN")])
    return "CK06 — Vùng chuyển tiếp φ", dv, B.html()


def ck08():
    B = Bang()
    fc, fy, b, h = 28, 420, 400, 700
    y = 40 + 12 + 11
    B.tieu_de("A. Uốn: thép trên 4Ø22, dưới 4Ø22 (đối xứng), đai Ø12")
    B.tieu_de("A1. M âm = 150 kN·m")
    d = tay_uon(B, "CK08", "am", fc, fy, b, h, A(4, 22), "4Ø22", y, y, A(4, 22), "4Ø22, d' = 40 + 12 + 11", y, -150e6)
    B.tieu_de("A2. M dương = 120 kN·m")
    tay_uon(B, "CK08", "duong", fc, fy, b, h, A(4, 22), "4Ø22", y, y, A(4, 22), "4Ø22", y, 120e6)
    B.tieu_de("B. Cắt: Vu = 350 kN, đai kín 4 nhánh Ø12 a100")
    Vc, Vsr = tay_cat(B, "CK08", fc, 420, b, h, d, A(4, 22), 4, 12, 100, 350e3)
    B.tieu_de("C. Xoắn: Tu = 45 kN·m > φTth → phải tính xoắn; θ = 45°")
    x1, y1 = b - 80 - 12, h - 80 - 12
    Aoh, ph = x1 * y1, 2 * (x1 + y1)
    Ao = 0.85 * Aoh
    B.buoc("Aoh; ph", "x1·y1; 2·(x1 + y1)", f"{x1}·{y1}; 2·({x1} + {y1})", Aoh, f"mm²; ph = {ph} mm", 0, trich="§22.7.6.1 (427)")
    vt = sqrt((350e3 / (b * d)) ** 2 + (45e6 * ph / (1.7 * Aoh ** 2)) ** 2)
    vp = 0.75 * (Vc / (b * d) + 0.66 * sqrt(fc))
    B.buoc("Vế trái", "√[(Vu/(bw·d))² + (Tu·ph/(1,7·Aoh²))²]", f"√[{f(350e3/(b*d),4)}² + {f(45e6*ph/(1.7*Aoh**2),4)}²]", vt, "MPa", 4,
           kqg("CK08", "v_trai_MPa"), "(22.7.7.1a) (429)")
    B.buoc("Vế phải", "φ·(Vc/(bw·d) + 0,66·√f'c)", f"0,75·({f(Vc/(b*d),4)} + {f(0.66*sqrt(fc),4)})", vp, "MPa", 4, kqg("CK08", "v_phai_MPa"),
           "(22.7.7.1a) (429)")
    At = 45e6 / (0.75 * 2 * Ao * 420)
    B.buoc("At/s", "Tu/(φ·2·Ao·fyt)", f"45·10⁶/(0,75·2·{f(Ao,1)}·420)", At, "mm²/mm", 5, kqg("CK08", "At_s_req_mm2_mm"), "(22.7.6.1a) (427)")
    Avs = Vsr / (420 * d)
    mot = At + Avs / 4
    B.buoc("Cần 1 nhánh ngoài", "At/s + (Av/s cắt)/n, n = 4", f"{f(At,5)} + {f(Avs,5)}/4", mot, "mm²/mm", 5, trich="§9.5.4.3, R9.5.4.3 (136)")
    B.buoc("FS đai", "(π·12²/4/s)/cần 1 nhánh", f"{f(A(1,12)/100,4)}/{f(mot,5)}", A(1, 12) / 100 / mot, "", 4, kqg("CK08", "FS_dai_TV"),
           "Phần 3 bước 19")
    B.tieu_de(f"So sánh: nếu chia phần cắt cho 2 nhánh thì cần {f(At + Avs/2,4)} mm²/mm, FS = {f(A(1,12)/100/(At+Avs/2),3)}; ca này kiểm đúng phép chia cho 4")
    Al = At * ph
    B.buoc("Al,req", "(At/s)·ph·fyt/fy", f"{f(At,5)}·{ph}", Al, "mm²", 2, kqg("CK08", "Al_req_mm2"), "(22.7.6.1b) (427)")
    Acp = b * h
    ga = 0.42 * sqrt(fc) * Acp / 420 - At * ph
    gb = 0.42 * sqrt(fc) * Acp / 420 - 0.175 * b / 420 * ph
    Alc = max(Al, min(ga, gb))
    B.buoc("Al cần", "max(Al,req; min(Al,min a; Al,min b))", f"max({f(Al,1)}; min({f(ga,1)}; {f(gb,1)}))", Alc, "mm²", 2, kqg("CK08", "Al_can_mm2"),
           "§9.6.4.3 (140)")

    def Ar(M):
        Rn = M / (0.9 * b * d * d)
        return 0.85 * fc / 420 * (1 - sqrt(1 - 2 * Rn / (0.85 * fc))) * b * d
    prov = 2 * A(4, 22) + 2 * A(2, 14) - Ar(150e6) - Ar(120e6)
    B.buoc("FS<sub>Al</sub>", "(As trên + As dưới + As giá − As,req trên − As,req dưới)/Al cần (L14-A)",
           f"({f(2*A(4,22),1)} + {f(2*A(2,14),1)} − {f(Ar(150e6),1)} − {f(Ar(120e6),1)})/{f(Alc,1)}", prov / Alc, "", 4, kqg("CK08", "FS_Al"))
    so_nhan(B, f"KT đai tối thiểu: 4·{f(A(1,12),1)}/100 ≥ max(0,062·√f'c; 0,35)·bw/fyt = {f(max(0.062*sqrt(fc),0.35)*b/420,4)} (§9.6.4.2)",
            4 * A(1, 12) / 100 >= max(0.062 * sqrt(fc), 0.35) * b / 420, "CK08", "KT_dai_min_T")
    so_nhan(B, f"KT bước đai xoắn: 100 ≤ min(ph/8; 300) = {f(min(ph/8,300),0)} (§9.7.6.3.3)", 100 <= min(ph / 8, 300), "CK08", "KT_s_T")
    sng = (b - 80 - 12) / 3
    so_nhan(B, f"KT bước đai: s = 100 ≤ {f(d/2,1)}; s ngang = (400 − 80 − 12)/3 = {f(sng,1)} ≤ min(d; 600) (Bảng 9.7.6.2.2)", 100 <= d / 2 and sng <= min(d, 600),
            "CK08", "KT_s")
    dv = dau_vao("CK08", [("Tiết diện", "400 × 700 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép", "trên 4Ø22, dưới 4Ø22, giá 2Ø14 mỗi bên"),
                          ("Đai", "kín 4 nhánh Ø12 a100"), ("Nội lực", "M− −150, M+ 120, T 45 kN·m; V 350 kN; P 0")])
    return "CK08 — Xoắn với đai 4 nhánh", dv, B.html()


def ck09():
    B = Bang()
    fc, fy, b, h = 28, 420, 250, 400
    B.tieu_de("A. Uốn M dương = 30 kN·m: một thanh Ø22 ở mép kéo; thép trên 2Ø12 (c<sub>E</sub> ≤ d' thì bỏ)")
    d = tay_uon(B, "CK09", "duong", fc, fy, b, h, A(1, 22), "1Ø22", 61, 61, A(2, 12), "2Ø12, d' = 40 + 10 + 6", 56, 30e6)
    B.tieu_de("B. Uốn M âm = 15 kN·m: thép trên 2Ø12 kéo, As < As,min nhưng ≥ (4/3)·As,req")
    d2 = tay_uon(B, "CK09", "am", fc, fy, b, h, A(2, 12), "2Ø12", 56, 56, A(1, 22), "1Ø22", 61, -15e6)
    B.tieu_de("C. Phân bố thép chống nứt (L17-A: fs = (2/3)·fy = 280 MPa; cc = c + dw = 50 mm)")
    sm = min(380 * 280 / 280 - 2.5 * 50, 300 * 280 / 280)
    B.buoc("s<sub>max</sub>", "min(380·(280/fs) − 2,5·cc; 300·(280/fs))", "min(380 − 125; 300)", sm, "mm", 1, trich="Bảng 24.3.2 (462)")
    s_tren = 250 - 80 - 20 - 12
    B.tieu_de(f"M dương, một thanh ở mép kéo: bề rộng mặt kéo b = 250 ≤ {f(sm,0)} (§24.3.3, trang 463). M âm, 2Ø12: s = 250 − 80 − 20 − 12 = {s_tren} ≤ {f(sm,0)}")
    so_nhan(B, "KT phân bố thép chống nứt (cả hai hàng)", 250 <= sm and s_tren <= sm, "CK09", "KT_nut")
    B.tieu_de("D. Cắt: Vu = 40 kN, đai 2 nhánh Ø10 a150")
    tay_cat(B, "CK09", fc, 420, b, h, min(d, d2), A(2, 12), 2, 10, 150, 40e3)
    dv = dau_vao("CK09", [("Tiết diện", "250 × 400 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép", "dưới 1Ø22, trên 2Ø12"),
                          ("Đai", "2 nhánh Ø10 a150"), ("Nội lực", "M+ 30, M− −15 kN·m; V 40 kN")])
    return "CK09 — Một thanh ở mép kéo", dv, B.html()


def ck10():
    B = Bang()
    fc, fy, b, h, L = 28, 420, 300, 600, 6000
    B.tieu_de("A. Uốn")
    d = tay_uon(B, "CK10", "duong", fc, fy, b, h, A(3, 18), "3Ø18", 59, 59, A(2, 16), "2Ø16, d' = 40 + 10 + 8", 58, 35e6)
    d2 = tay_uon(B, "CK10", "am", fc, fy, b, h, A(2, 16), "2Ø16", 58, 58, A(3, 18), "3Ø18", 59, -30e6)
    B.tieu_de("B. Cắt: Vu = 50 kN, đai 2 nhánh Ø10 a200")
    tay_cat(B, "CK10", fc, 420, b, h, min(d, d2), A(2, 16), 2, 10, 200, 50e3)
    B.tieu_de("C. Võng: L = 6 m, TT [−30; 35; −30], DH [−20; 25; −20] kN·m")
    Ec = 4700 * sqrt(fc)
    n = 200000 / Ec
    fr = 0.62 * sqrt(fc)
    Ig = b * h ** 3 / 12
    Mcr = fr * Ig / (h / 2)
    B.buoc("Mcr", "fr·Ig/(h/2), fr = 0,62·√f'c, Ig = b·h³/12", f"{f(fr,4)}·{f(Ig/1e9,1)}·10⁹/300", Mcr / 1e6, "kN·m", 3, kqg("CK10", "Mcr_kNm"),
           "(19.2.3.1), (24.2.3.5) (358, 459)")
    As, Asp, dp = A(3, 18), A(2, 16), 58
    Bb, Cc = (n - 1) * Asp + n * As, -((n - 1) * Asp * dp + n * As * d)
    kd = (-Bb + sqrt(Bb * Bb + 2 * b * (-Cc))) / b
    if kd <= dp:
        kd = (-n * As + sqrt((n * As) ** 2 + 2 * b * n * As * d)) / b
        Icr = b * kd ** 3 / 3 + n * As * (d - kd) ** 2
        B.tieu_de(f"kd ≤ d' = {dp}: bỏ thép nén khi tính Icr (phần 4 bước 6)")
    else:
        Icr = b * kd ** 3 / 3 + n * As * (d - kd) ** 2 + (n - 1) * Asp * (kd - dp) ** 2
    B.buoc("Icr", "b·kd³/3 + n·As·(d − kd)² [+ (n − 1)·As'·(kd − d')²]", f"n = {f(n,4)}; kd = {f(kd,2)}", Icr / 1e9, "·10⁹ mm⁴", 4,
           kqg("CK10", "Icr_mm4") / 1e9, "§24.2.3.1 (458)")
    B.buoc("(2/3)·Mcr", "so với Ma = MC<sub>TT</sub> = 35 kN·m", f"(2/3)·{f(Mcr/1e6,3)} ≥ 35 → Ie = Ig", 2 / 3 * Mcr / 1e6, "kN·m", 3,
           trich="Bảng 24.2.3.5(a) (459)")
    B.buoc("Ie", "Ig", "300·600³/12", Ig / 1e9, "·10⁹ mm⁴", 4, kqg("CK10", "Ie_mm4") / 1e9)
    k5 = 5 * L * L / (48 * Ec * Ig)
    DTT = k5 * (35e6 - 6e6)
    DDH = k5 * (25e6 - 4e6)
    B.buoc("Δ<sub>TT</sub>", "5·L²/(48·Ec·Ie)·[MC + 0,1·(MA + MB)]", f"5·6000²/(48·{f(Ec,0)}·5,4·10⁹)·[35 − 6]·10⁶", DTT, "mm", 4,
           kqg("CK10", "Delta_TT_mm"), "§24.2.3.1 (458)")
    B.buoc("Δ<sub>L</sub>", "Δ<sub>TT</sub> − Δ<sub>DH</sub>", f"{f(DTT,4)} − {f(DDH,4)} (Δ<sub>DH</sub> với [25 − 4])", DTT - DDH, "mm", 4,
           kqg("CK10", "Delta_L_mm"), "Bảng 24.2.2 (458)")
    lam = 2 / (1 + 50 * Asp / (b * d))
    B.buoc("Δ<sub>sau</sub>", "ξ/(1 + 50·ρ')·Δ<sub>DH</sub> + Δ<sub>L</sub>", f"{f(lam,4)}·{f(DDH,4)} + {f(DTT-DDH,4)}", lam * DDH + DTT - DDH, "mm", 4,
           kqg("CK10", "Delta_sau_mm"), "(24.2.4.1.1) (460)")
    so_nhan(B, f"KT Δ<sub>L</sub> ≤ L/360 = 16,7 mm", DTT - DDH <= L / 360, "CK10", "KT_L")
    so_nhan(B, f"KT Δ<sub>sau</sub> ≤ L/480 = 12,5 mm", lam * DDH + DTT - DDH <= L / 480, "CK10", "KT_sau")
    dv = dau_vao("CK10", [("Tiết diện", "300 × 600 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép", "dưới 3Ø18, trên 2Ø16"),
                          ("Đai", "2 nhánh Ø10 a200"), ("Nội lực", "M+ 35, M− −30 kN·m; V 50 kN; võng TT, DH như mục C")])
    return "CK10 — Võng khi Ma ≤ (2/3)·Mcr", dv, B.html()


def dau_vao(ma, dong):
    return ('<table class="dv"><tr>' + "".join(f"<th>{a}</th>" for a, _ in dong) + "</tr><tr>"
            + "".join(f"<td>{b}</td>" for _, b in dong) + "</tr></table>")


def ck01():
    fc, fy, b, h, L = 28, 420, 300, 600, 6000
    As, d = A(3, 20), 600 - 40 - 10 - 10
    Asp, dp = A(2, 16), 40 + 10 + 8
    B = Bang()
    B.tieu_de("A. Uốn, hàng M dương: thép dưới 3Ø20 kéo, thép trên 2Ø16 nén")
    B.buoc("As", "3·π·20²/4", "3·π·400/4", As, "mm²", 1)
    B.buoc("d", "h − c − dw − Ø/2", "600 − 40 − 10 − 10", d, "mm", 1)
    B.buoc("As'", "2·π·16²/4", "2·π·256/4", Asp, "mm²", 1)
    B.buoc("d'", "c + dw + Ø/2", "40 + 10 + 8", dp, "mm", 1)
    B.buoc("β1", "0,85 khi 17 ≤ f'c ≤ 28 MPa", "f'c = 28", 0.85, "", 3, trich="Bảng 22.2.2.4.3 (401)")
    k = 0.85 * fc * 0.85 * b
    cY = (As * fy - Asp * (fy - 0.85 * fc)) / k
    B.buoc("c<sub>Y</sub>", "[As·fy − As'·(fy − 0,85·f'c)] / (0,85·f'c·β1·b)",
           f"[{f(As,1)}·420 − {f(Asp,1)}·(420 − 23,8)] / (0,85·28·0,85·300)", cY, "mm", 2, trich="§22.2 (400–401)")
    eY = 0.003 * (cY - dp) / cY
    B.buoc("ε<sub>s</sub>'", "0,003·(c<sub>Y</sub> − d')/c<sub>Y</sub>", f"0,003·({f(cY)} − {f(dp,0)})/{f(cY)}", eY, "", 5,
           trich="§22.2.2.1 (400)")
    B.buoc("ε<sub>ty</sub>", "fy/Es", "420/200 000", 0.0021, "", 5, trich="§21.2.2.1, §20.2.2.2 (394, 376)")
    B.tieu_de(f"ε<sub>s</sub>' = {f(eY,5)} < ε<sub>ty</sub>: thép nén chưa chảy, giải phương trình bậc hai (tài liệu phần 1 bước 13)")
    Aq, Bq, Cq = k, Asp * (600 - 0.85 * fc) - As * fy, -600 * Asp * dp
    B.buoc("A", "0,85·f'c·β1·b", "0,85·28·0,85·300", Aq, "", 1)
    B.buoc("B", "As'·(600 − 0,85·f'c) − As·fy", f"{f(Asp,1)}·(600 − 23,8) − {f(As,1)}·420", Bq, "", 0)
    B.buoc("C", "−600·As'·d'", f"−600·{f(Asp,1)}·{f(dp,0)}", Cq, "", 0)
    c = (-Bq + sqrt(Bq * Bq - 4 * Aq * Cq)) / (2 * Aq)
    B.buoc("c", "[−B + √(B² − 4AC)] / (2A)", f"[{f(-Bq,0)} + √({f(Bq,0)}² + 4·{f(Aq,1)}·{f(-Cq,0)})] / (2·{f(Aq,1)})",
           c, "mm", 2, kq("CK01", "duong_c_mm"), "§22.2, §20.2.2.1 (400, 375)")
    fsp = 600 * (c - dp) / c
    B.buoc("fs'", "600·(c − d')/c", f"600·({f(c)} − {f(dp,0)})/{f(c)}", fsp, "MPa", 2, kq("CK01", "duong_fs_nen_MPa"), "§20.2.2.1 (375)")
    a = 0.85 * c
    B.buoc("a", "β1·c", f"0,85·{f(c)}", a, "mm", 2, trich="(22.2.2.4.1) (400)")
    M1 = 0.85 * fc * b * a * (d - a / 2)
    M2 = Asp * (fsp - 0.85 * fc) * (d - dp)
    B.buoc("Mn", "0,85·f'c·b·a·(d − a/2) + As'·(fs' − 0,85·f'c)·(d − d')",
           f"0,85·28·300·{f(a)}·({f(d,1)} − {f(a/2)}) + {f(Asp,1)}·({f(fsp)} − 23,8)·({f(d,1)} − {f(dp,0)})"
           f" = {f(M1/1e6)} + {f(M2/1e6)} kN·m", (M1 + M2) / 1e6, "kN·m", 2, trich="§22.3.1.1 (401)")
    et = 0.003 * (d - c) / c
    B.buoc("ε<sub>t</sub>", "0,003·(dt − c)/c", f"0,003·({f(d,1)} − {f(c)})/{f(c)}", et, "", 5, kq("CK01", "duong_eps_t"), "§21.2.2 (395)")
    B.buoc("φ", "ε<sub>t</sub> ≥ ε<sub>ty</sub> + 0,003 = 0,0051 → kéo khống chế", f"{f(et,5)} ≥ 0,00510", 0.9, "", 2, kq("CK01", "duong_phi"),
           "Bảng 21.2.2 (395)")
    B.buoc("φMn", "φ·Mn", f"0,9·{f((M1+M2)/1e6)}", 0.9 * (M1 + M2) / 1e6, "kN·m", 2, kq("CK01", "duong_phiMn_kNm"), "§9.5.1.1 (135)")
    B.buoc("FS<sub>M</sub>", "φMn/Mu", f"{f(0.9*(M1+M2)/1e6)}/120", 0.9 * (M1 + M2) / 1e6 / 120, "", 4, kq("CK01", "duong_FS_M"))
    Rn = 120e6 / (0.9 * b * d * d)
    B.buoc("Rn", "|Mu|/(0,9·b·d²)", f"120·10⁶/(0,9·300·{f(d,1)}²)", Rn, "MPa", 4, trich="§9.5.1.1 (135)")
    Asr = 0.85 * fc / fy * (1 - sqrt(1 - 2 * Rn / (0.85 * fc))) * b * d
    B.buoc("As,req", "(0,85·f'c/fy)·[1 − √(1 − 2Rn/(0,85·f'c))]·b·d", f"(23,8/420)·[1 − √(1 − 2·{f(Rn,4)}/23,8)]·300·{f(d,1)}",
           Asr, "mm²", 2, kq("CK01", "duong_As_req_mm2"))
    B.buoc("As,min", "max(0,25·√f'c; 1,4)·b·d/fy", f"max(0,25·5,2915; 1,4)·300·{f(d,1)}/420 = 1,4·300·{f(d,1)}/420",
           1.4 * b * d / fy, "mm²", 2, kq("CK01", "duong_As_min_mm2"), "§9.6.1.2 (137–138)")
    B.tieu_de("B. Cắt: đai 2 nhánh Ø10 a150, Vu = 150 kN; P = −100 kN (nén) bị bỏ khi tính Vc (L9-C)")
    rho = Asp / (b * d)
    B.buoc("ρw", "min(As trên; As dưới)/(bw·d) (L8-B)", f"{f(Asp,1)}/(300·{f(d,1)})", rho, "", 6, kq("CK01", "rho_w"), "Bảng 22.5.5.1 (406)")
    Av = A(2, 10)
    B.buoc("Av,min/s", "max(0,062·√f'c; 0,35)·bw/fyt", "max(0,062·5,2915; 0,35)·300/420", 0.25, "mm²/mm", 4, trich="Bảng 9.6.3.4 (140)")
    B.buoc("Av/s", "2·π·10²/4/s", f"{f(Av,1)}/150", Av / 150, "mm²/mm", 4, trich="Av ≥ Av,min")
    Vca = 0.17 * sqrt(fc) * b * d
    Vcb = 0.66 * rho ** (1 / 3) * sqrt(fc) * b * d
    B.buoc("Vc (a)", "0,17·√f'c·bw·d", f"0,17·5,2915·300·{f(d,1)}", Vca / 1e3, "kN", 3, trich="Bảng 22.5.5.1(a) (406)")
    B.buoc("Vc (b)", "0,66·ρw^(1/3)·√f'c·bw·d", f"0,66·{f(rho**(1/3),4)}·5,2915·300·{f(d,1)}", Vcb / 1e3, "kN", 3,
           trich="Bảng 22.5.5.1(b) (406)")
    B.buoc("Vc", "max(a; b) (L7-C)", f"max({f(Vca/1e3,3)}; {f(Vcb/1e3,3)})", max(Vca, Vcb) / 1e3, "kN", 3, kq("CK01", "Vc_kN"))
    Vs = Av * 420 * d / 150
    B.buoc("Vs", "Av·fyt·d/s", f"{f(Av,1)}·420·{f(d,1)}/150", Vs / 1e3, "kN", 3, kq("CK01", "Vs_kN"), "(22.5.8.5.3) (412)")
    B.buoc("φVn", "0,75·(Vc + Vs)", f"0,75·({f(Vca/1e3,3)} + {f(Vs/1e3,3)})", 0.75 * (Vca + Vs) / 1e3, "kN", 3, kq("CK01", "phiVn_kN"),
           "Bảng 21.2.1(b) (393)")
    B.buoc("FS<sub>V</sub>", "φVn/Vu", f"{f(0.75*(Vca+Vs)/1e3,3)}/150", 0.75 * (Vca + Vs) / 150e3, "", 4, kq("CK01", "FS_V"))
    B.buoc("s<sub>max</sub>", "Vs,req ≤ 0,33·√f'c·bw·d → min(d/2; 600)", f"min({f(d,1)}/2; 600)", d / 2, "mm", 2, kq("CK01", "s_max_doc_mm"),
           "Bảng 9.7.6.2.2 (149)")
    B.tieu_de("C. Võng: L = 6 m, M tải sử dụng [Start; Mid; End]: TT [−80; 90; −80], DH [−55; 60; −55] kN·m")
    Ec = 4700 * sqrt(fc)
    n = 200000 / Ec
    fr = 0.62 * sqrt(fc)
    Ig = b * h ** 3 / 12
    Mcr = fr * Ig / (h / 2)
    B.buoc("Ec", "4700·√f'c", "4700·5,2915", Ec, "MPa", 0, trich="(19.2.2.1.b) (358)")
    B.buoc("n", "Es/Ec", f"200 000/{f(Ec,0)}", n, "", 4)
    B.buoc("fr", "0,62·λ·√f'c", "0,62·5,2915", fr, "MPa", 4, trich="(19.2.3.1) (358)")
    B.buoc("Ig", "b·h³/12", "300·600³/12", Ig / 1e9, "·10⁹ mm⁴", 4, trich="§24.2.3.5 (459)")
    B.buoc("Mcr", "fr·Ig/(h/2)", f"{f(fr,4)}·5,4·10⁹/300", Mcr / 1e6, "kN·m", 3, kq("CK01", "Mcr_kNm"), "(24.2.3.5) (459)")
    Aa, Bb, Cc = b / 2, (n - 1) * Asp + n * As, -((n - 1) * Asp * dp + n * As * d)
    kd = (-Bb + sqrt(Bb * Bb - 4 * Aa * Cc)) / (2 * Aa)
    B.buoc("kd", "(b/2)·kd² + [(n−1)As' + n·As]·kd − [(n−1)As'·d' + n·As·d] = 0",
           f"150·kd² + {f(Bb,1)}·kd − {f(-Cc,0)} = 0", kd, "mm", 2, trich="§24.2.3.1 (458)")
    Icr = b * kd ** 3 / 3 + n * As * (d - kd) ** 2 + (n - 1) * Asp * (kd - dp) ** 2
    B.buoc("Icr", "b·kd³/3 + n·As·(d − kd)² + (n − 1)·As'·(kd − d')²",
           f"300·{f(kd)}³/3 + {f(n,4)}·{f(As,1)}·({f(d,1)} − {f(kd)})² + {f(n-1,4)}·{f(Asp,1)}·({f(kd)} − {f(dp,0)})²",
           Icr / 1e9, "·10⁹ mm⁴", 4, kq("CK01", "Icr_mm4") / 1e9)
    Ma = 90e6
    Ie = Icr / (1 - (2 / 3 * Mcr / Ma) ** 2 * (1 - Icr / Ig))
    B.buoc("Ie", "Icr / [1 − ((2/3)·Mcr/Ma)²·(1 − Icr/Ig)], Ma = MC<sub>TT</sub> (L15-A)",
           f"{f(Icr/1e9,4)} / [1 − ({f(2/3*Mcr/1e6,3)}/90)²·(1 − {f(Icr/1e9,4)}/5,4)]", Ie / 1e9, "·10⁹ mm⁴", 4,
           kq("CK01", "Ie_mm4") / 1e9, "Bảng 24.2.3.5 (459)")
    k5 = 5 * L * L / (48 * Ec * Ie)
    DTT = k5 * (90e6 + 0.1 * (-160e6))
    DDH = k5 * (60e6 + 0.1 * (-110e6))
    B.buoc("Δ<sub>TT</sub>", "5·L²/(48·Ec·Ie)·[MC + 0,1·(MA + MB)]", f"5·6000²/(48·{f(Ec,0)}·{f(Ie/1e9,4)}·10⁹)·[90 − 16]·10⁶",
           DTT, "mm", 3, kq("CK01", "Delta_TT_mm"), "§24.2.3.1 (458); B01_ACI_04 mục 3.3")
    B.buoc("Δ<sub>DH</sub>", "như trên, M<sub>DH</sub>, cùng Ie (L21-A)", f"… ·[60 − 11]·10⁶", DDH, "mm", 3)
    B.buoc("Δ<sub>L</sub>", "Δ<sub>TT</sub> − Δ<sub>DH</sub> (L22-A)", f"{f(DTT,3)} − {f(DDH,3)}", DTT - DDH, "mm", 3, kq("CK01", "Delta_L_mm"),
           "Bảng 24.2.2 (458)")
    rp = Asp / (b * d)
    lam = 2 / (1 + 50 * rp)
    B.buoc("λΔ", "ξ/(1 + 50·ρ'), ξ = 2,0", f"2/(1 + 50·{f(rp,5)})", lam, "", 4, trich="(24.2.4.1.1) (460)")
    B.buoc("Δ<sub>sau</sub>", "λΔ·Δ<sub>DH</sub> + Δ<sub>L</sub>", f"{f(lam,4)}·{f(DDH,3)} + {f(DTT-DDH,3)}", lam * DDH + DTT - DDH, "mm", 3,
           kq("CK01", "Delta_sau_mm"), "Bảng 24.2.2 (458)")
    B.tieu_de("Giới hạn: Δ<sub>L</sub> ≤ L/360 = 16,7 mm; Δ<sub>sau</sub> ≤ L/480 = 12,5 mm (Bảng 24.2.2, trang 458)")
    dv = dau_vao("CK01", [("Tiết diện", "300 × 600 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép dưới", "3Ø20"),
                          ("Thép trên", "2Ø16"), ("Đai", "2 nhánh Ø10 a150"), ("Lớp bảo vệ", "40 mm tới đai"),
                          ("Nội lực", "M+ 120, M− −60 kN·m; V 150 kN; P −100 kN")])
    return "CK01 — Dầm cốt đơn (uốn, cắt, võng)", dv, B.html()


def ck04():
    fc, b = 28, 300
    d = 600 - 40 - 10 - 12.5
    B = Bang()
    B.buoc("d", "h − c − dw − Ø/2", "600 − 40 − 10 − 12,5", d, "mm", 1, kq("CK04", "d_cat_mm"))
    rho = A(3, 25) / (b * d)
    B.buoc("ρw", "min(As trên; As dưới)/(bw·d) (L8-B)", f"3·π·25²/4 / (300·{f(d,1)}) = {f(A(3,25),1)}/{f(b*d,0)}", rho, "", 6,
           kq("CK04", "rho_w"), "Bảng 22.5.5.1 (406)")
    Av = A(4, 10)
    B.buoc("Av/s", "4·π·10²/4 / s", f"{f(Av,1)}/100", Av / 100, "mm²/mm", 4, trich="≥ Av,min/s = 0,25 → Đạt")
    Vca = 0.17 * sqrt(fc) * b * d
    Vcb = 0.66 * rho ** (1 / 3) * sqrt(fc) * b * d
    B.buoc("Vc (a)", "0,17·√f'c·bw·d", f"0,17·5,2915·300·{f(d,1)}", Vca / 1e3, "kN", 3, trich="Bảng 22.5.5.1(a) (406)")
    B.buoc("Vc (b)", "0,66·ρw^(1/3)·√f'c·bw·d", f"0,66·{f(rho**(1/3),4)}·5,2915·300·{f(d,1)}", Vcb / 1e3, "kN", 3,
           trich="Bảng 22.5.5.1(b) (406)")
    Vc = max(Vca, Vcb)
    B.buoc("Vc", "max(a; b) ≤ 0,42·√f'c·bw·d", f"max(…) = {f(Vc/1e3,3)} ≤ {f(0.42*sqrt(fc)*b*d/1e3,1)}", Vc / 1e3, "kN", 3,
           kq("CK04", "Vc_kN"), "§22.5.5.1.1 (407)")
    Vs = Av * 420 * d / 100
    B.buoc("Vs", "Av·fyt·d/s", f"{f(Av,1)}·420·{f(d,1)}/100", Vs / 1e3, "kN", 3, kq("CK04", "Vs_kN"), "(22.5.8.5.3) (412)")
    B.buoc("φVn", "0,75·(Vc + Vs)", f"0,75·({f(Vc/1e3,3)} + {f(Vs/1e3,3)})", 0.75 * (Vc + Vs) / 1e3, "kN", 3, kq("CK04", "phiVn_kN"),
           "Bảng 21.2.1(b) (393)")
    B.buoc("FS<sub>V</sub>", "φVn/Vu", f"{f(0.75*(Vc+Vs)/1e3,3)}/500", 0.75 * (Vc + Vs) / 500e3, "", 4, kq("CK04", "FS_V"))
    gh = Vc + 0.66 * sqrt(fc) * b * d
    B.buoc("Kiểm tiết diện", "Vu ≤ φ·(Vc + 0,66·√f'c·bw·d)", f"500 ≤ 0,75·({f(Vc/1e3,1)} + {f(0.66*sqrt(fc)*b*d/1e3,1)}) = {f(0.75*gh/1e3,1)} → Đạt",
           0.75 * gh / 1e3, "kN", 1, trich="(22.5.1.2) (404)")
    Vsr = 500e3 / 0.75 - Vc
    B.buoc("Vs,req", "Vu/φ − Vc", f"500/0,75 − {f(Vc/1e3,3)}", Vsr / 1e3, "kN", 3, trich="(22.5.8.1) (411)")
    B.buoc("Av/s cần", "Vs,req/(fyt·d)", f"{f(Vsr,0)}/(420·{f(d,1)})", Vsr / (420 * d), "mm²/mm", 4, kq("CK04", "Av_s_req_mm2_mm"))
    ng = 0.33 * sqrt(fc) * b * d
    B.buoc("Ngưỡng bước đai", "0,33·√f'c·bw·d", f"0,33·5,2915·300·{f(d,1)} → Vs,req = {f(Vsr/1e3,1)} kN lớn hơn", ng / 1e3, "kN", 1,
           trich="Bảng 9.7.6.2.2 (149)")
    B.buoc("s<sub>max</sub> dọc", "min(d/4; 300)", f"min({f(d,1)}/4; 300)", d / 4, "mm", 3, kq("CK04", "s_max_doc_mm"), "Bảng 9.7.6.2.2 (149)")
    sng = (b - 80 - 10) / 3
    B.buoc("s ngang", "(b − 2c − dw)/(n − 1)", "(300 − 80 − 10)/3", sng, "mm", 1, trich=f"≤ min(d/2; 300) = {f(d/2,1)} → Đạt")
    B.buoc("λs (tham khảo)", "√(2/(1 + 0,004·d)) ≤ 1", f"√(2/(1 + 0,004·{f(d,1)}))", sqrt(2 / (1 + 0.004 * d)), "", 6,
           kq("CK04", "lambda_s"), "(22.5.5.1.3) (407)")
    dv = dau_vao("CK04", [("Tiết diện", "300 × 600 mm"), ("Vật liệu", "f'c 28, fyt 420 MPa"), ("Thép", "dưới 4Ø25, trên 3Ø25"),
                          ("Đai", "4 nhánh Ø10 a100"), ("Nội lực", "V 500 kN, T 0, P 0")])
    return "CK04 — Cắt lớn, đai dày", dv, B.html()


def ck05():
    fc, b, h = 28, 400, 700
    d = h - 40 - 12 - 11
    Ag = b * h
    Nu = -80e3
    B = Bang()
    B.tieu_de("A. Cắt có lực kéo dọc trục: P = +80 kN (ETABS dương là kéo) → Nu = −80 kN")
    B.buoc("d", "h − c − dw − Ø/2", "700 − 40 − 12 − 11", d, "mm", 1, kq("CK05", "d_cat_mm"))
    t = Nu / (6 * Ag)
    B.buoc("Nu/(6Ag)", "Nu/(6·b·h)", "−80 000/(6·280 000)", t, "MPa", 5, trich="Bảng 22.5.5.1 chú thích [1] (406)")
    Vca = (0.17 * sqrt(fc) + t) * b * d
    rho = A(4, 22) / (b * d)
    Vcb = (0.66 * rho ** (1 / 3) * sqrt(fc) + t) * b * d
    B.buoc("Vc (a)", "[0,17·√f'c + Nu/(6Ag)]·bw·d", f"[0,17·5,2915 − {f(-t,5)}]·400·{f(d,1)}", Vca / 1e3, "kN", 3,
           kq("CK05", "Vc_kN"), "Bảng 22.5.5.1(a) (406)")
    B.buoc("Vc (b)", "[0,66·ρw^(1/3)·√f'c + Nu/(6Ag)]·bw·d", f"ρw = {f(rho,6)} → [0,66·{f(rho**(1/3),4)}·5,2915 − {f(-t,5)}]·400·{f(d,1)}",
           Vcb / 1e3, "kN", 3, trich="nhỏ hơn (a), lấy Vc = (a)")
    Vc = max(Vca, Vcb)
    B.tieu_de("B. Xoắn: Tu = 60 kN·m, đai kín 2 nhánh Ø12 a100, θ = 45°")
    Acp, pcp = b * h, 2 * (b + h)
    B.buoc("Acp", "b·h", "400·700", Acp, "mm²", 0, trich="§22.7.4.1 (425)")
    B.buoc("pcp", "2·(b + h)", "2·(400 + 700)", pcp, "mm", 0)
    kN = sqrt(1 + Nu / (0.33 * Ag * sqrt(fc)))
    B.buoc("k<sub>N</sub>", "√(1 + Nu/(0,33·Ag·λ·√f'c))", "√(1 − 80 000/(0,33·280 000·5,2915))", kN, "", 4, trich="Bảng 22.7.4.1(a)(c) (426)")
    Tth = 0.083 * sqrt(fc) * Acp ** 2 / pcp * kN
    B.buoc("Tth", "0,083·λ·√f'c·(Acp²/pcp)·k<sub>N</sub>", f"0,083·5,2915·280 000²/2 200·{f(kN,4)}", Tth / 1e6, "kN·m", 3,
           trich="Bảng 22.7.4.1(a) (426)")
    B.buoc("φTth", "0,75·Tth", f"0,75·{f(Tth/1e6,3)} < Tu = 60 → phải tính xoắn", 0.75 * Tth / 1e6, "kN·m", 3, kq("CK05", "phiTth_kNm"),
           "§22.7.1.1 (423)")
    x1, y1 = b - 80 - 12, h - 80 - 12
    Aoh, ph = x1 * y1, 2 * (x1 + y1)
    Ao = 0.85 * Aoh
    B.buoc("x1; y1", "b − 2c − dw; h − 2c − dw", "400 − 80 − 12; 700 − 80 − 12", x1, f"; {y1} mm", 0)
    B.buoc("Aoh", "x1·y1", f"{x1}·{y1}", Aoh, "mm²", 0, trich="§22.7.6.1 (427)")
    B.buoc("ph", "2·(x1 + y1)", f"2·({x1} + {y1})", ph, "mm", 0)
    B.buoc("Ao", "0,85·Aoh", f"0,85·{f(Aoh,0)}", Ao, "mm²", 1, trich="§22.7.6.1.1 (428)")
    vt = sqrt((200e3 / (b * d)) ** 2 + (60e6 * ph / (1.7 * Aoh ** 2)) ** 2)
    vp = 0.75 * (Vc / (b * d) + 0.66 * sqrt(fc))
    B.buoc("Vế trái", "√[(Vu/(bw·d))² + (Tu·ph/(1,7·Aoh²))²]", f"√[({f(200e3/(b*d),4)})² + ({f(60e6*ph/(1.7*Aoh**2),4)})²]", vt, "MPa", 4,
           kq("CK05", "v_trai_MPa"), "(22.7.7.1a) (429)")
    B.buoc("Vế phải", "φ·(Vc/(bw·d) + 0,66·√f'c)", f"0,75·({f(Vc/(b*d),4)} + 0,66·5,2915) → vế trái ≤ vế phải, Đạt", vp, "MPa", 4,
           kq("CK05", "v_phai_MPa"), "(22.7.7.1a) (429)")
    At = 60e6 / (0.75 * 2 * Ao * 420)
    B.buoc("At/s", "Tu/(φ·2·Ao·fyt·cot θ)", f"60·10⁶/(0,75·2·{f(Ao,1)}·420)", At, "mm²/mm", 4, kq("CK05", "At_s_req_mm2_mm"),
           "(22.7.6.1a) (427)")
    Vsr = max(0, 200e3 / 0.75 - Vc)
    Avs = Vsr / (420 * d)
    B.buoc("Av/s (cắt)", "max(0; Vu/φ − Vc)/(fyt·d)", f"({f(200/0.75,3)} − {f(Vc/1e3,3)})·10³/(420·{f(d,1)})", Avs, "mm²/mm", 4,
           trich="(22.5.8.1) (411)")
    mot = At + Avs / 2
    B.buoc("Cần 1 nhánh", "At/s + (Av/s)/2", f"{f(At,4)} + {f(Avs,4)}/2", mot, "mm²/mm", 4, trich="§9.5.4.3 (136)")
    B.buoc("FS đai", "(π·12²/4/s)/cần 1 nhánh", f"{f(A(1,12)/100,4)}/{f(mot,4)}", A(1, 12) / 100 / mot, "", 4, kq("CK05", "FS_dai_TV"))
    Al = 60e6 * ph / (0.75 * 2 * Ao * 420)
    B.buoc("Al,req", "Tu·ph/(φ·2·Ao·fy·tan θ)", f"60·10⁶·{f(ph,0)}/(0,75·2·{f(Ao,1)}·420)", Al, "mm²", 2, kq("CK05", "Al_req_mm2"),
           "(22.7.6.1b) (427)")
    ga = 0.42 * sqrt(fc) * Acp / 420 - At * ph
    gb = 0.42 * sqrt(fc) * Acp / 420 - 0.175 * b / 420 * ph
    B.buoc("Al,min (a)", "0,42·√f'c·Acp/fy − (At/s)·ph·fyt/fy", f"0,42·5,2915·280 000/420 − {f(At,4)}·{f(ph,0)}", ga, "mm²", 1,
           trich="§9.6.4.3(a) (140)")
    B.buoc("Al,min (b)", "0,42·√f'c·Acp/fy − (0,175·bw/fyt)·ph·fyt/fy", f"1 481,6 − (0,175·400/420)·{f(ph,0)}", gb, "mm²", 1,
           trich="§9.6.4.3(b) (140)")
    Alc = max(Al, min(ga, gb))
    B.buoc("Al cần", "max(Al,req; min(a; b))", f"max({f(Al,1)}; {f(min(ga,gb),1)})", Alc, "mm²", 2, kq("CK05", "Al_can_mm2"))

    def Ar(M):
        Rn = M / (0.9 * b * d * d)
        return 0.85 * fc / 420 * (1 - sqrt(1 - 2 * Rn / (0.85 * fc))) * b * d
    ra, rd = Ar(150e6), Ar(100e6)
    B.buoc("As,req trên", "từ M− = 150 kN·m (phần 1 bước 23–26)", f"Rn = {f(150e6/(0.9*b*d*d),4)} MPa", ra, "mm²", 2,
           kq("CK05", "am_As_req_mm2"))
    B.buoc("As,req dưới", "từ M+ = 100 kN·m", f"Rn = {f(100e6/(0.9*b*d*d),4)} MPa", rd, "mm²", 2, kq("CK05", "duong_As_req_mm2"))
    prov = 2 * A(4, 22) + 2 * A(2, 14) - ra - rd
    B.buoc("Al có", "As trên + As dưới + As giá − As,req trên − As,req dưới (L14-A)",
           f"2·{f(A(4,22),1)} + {f(2*A(2,14),1)} − {f(ra,1)} − {f(rd,1)}", prov, "mm²", 1, trich="§9.5.4.3 (136)")
    B.buoc("FS<sub>Al</sub>", "Al có/Al cần", f"{f(prov,1)}/{f(Alc,1)}", prov / Alc, "", 4, kq("CK05", "FS_Al"))
    B.buoc("As,min", "max(0,25·√f'c; 1,4)·b·d/fy", f"1,4·400·{f(d,1)}/420", 1.4 * b * d / 420, "mm²", 2, kq("CK05", "am_As_min_mm2"),
           "§9.6.1.2 (137–138)")
    B.tieu_de("Cấu tạo xoắn: s = 100 ≤ min(ph/8; 300) = 229 mm (§9.7.6.3.3, trang 150); Ø thép dọc nhỏ nhất 14 ≥ max(0,042·100; 10) = 10 mm (§9.7.5.2, trang 147)")
    dv = dau_vao("CK05", [("Tiết diện", "400 × 700 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép", "trên 4Ø22, dưới 4Ø22, giá 2Ø14 mỗi bên"),
                          ("Đai", "kín 2 nhánh Ø12 a100"), ("Nội lực", "M− −150, M+ 100, T 60 kN·m; V 200 kN; P +80 kN")])
    return "CK05 — Xoắn, lực dọc kéo", dv, B.html()


def ck07():
    fc, b, h = 28, 300, 1000
    dd, dt = h - 40 - 6 - 12.5, h - 40 - 6 - 10
    d = min(dd, dt)
    B = Bang()
    B.buoc("d", "min(d dưới; d trên) (L8-B)", f"min(1000 − 40 − 6 − 12,5; 1000 − 40 − 6 − 10) = min({f(dd,1)}; {f(dt,1)})", d, "mm", 1,
           kq("CK07", "d_cat_mm"))
    rho = A(3, 20) / (b * d)
    B.buoc("ρw", "min(As)/(bw·d)", f"{f(A(3,20),1)}/(300·{f(d,1)})", rho, "", 6, kq("CK07", "rho_w"))
    Avs = A(2, 6) / 250
    Avm = max(0.062 * sqrt(fc), 0.35) * b / 240
    B.buoc("Av/s", "2·π·6²/4 / s", f"{f(A(2,6),2)}/250", Avs, "mm²/mm", 4)
    B.buoc("Av,min/s", "max(0,062·√f'c; 0,35)·bw/fyt", "max(0,328; 0,35)·300/240", Avm, "mm²/mm", 4, trich="Bảng 9.6.3.4 (140)")
    B.tieu_de(f"Av/s = {f(Avs,4)} < Av,min/s = {f(Avm,4)}: dùng Bảng 22.5.5.1(c), √f'c ≤ 8,3 MPa (§22.5.3.1, trang 405)")
    ls = sqrt(2 / (1 + 0.004 * d))
    B.buoc("λs", "√(2/(1 + 0,004·d)) ≤ 1", f"√(2/(1 + 0,004·{f(d,1)}))", ls, "", 6, kq("CK07", "lambda_s"), "(22.5.5.1.3) (407)")
    Vc = 0.66 * ls * rho ** (1 / 3) * min(sqrt(fc), 8.3) * b * d
    B.buoc("Vc (c)", "0,66·λs·λ·ρw^(1/3)·√f'c·bw·d", f"0,66·{f(ls,4)}·{f(rho**(1/3),4)}·5,2915·300·{f(d,1)}", Vc / 1e3, "kN", 3,
           kq("CK07", "Vc_kN"), "Bảng 22.5.5.1(c) (406)")
    Vs = A(2, 6) * 240 * d / 250
    B.buoc("Vs", "Av·fyt·d/s", f"{f(A(2,6),2)}·240·{f(d,1)}/250", Vs / 1e3, "kN", 3, kq("CK07", "Vs_kN"), "(22.5.8.5.3) (412)")
    B.buoc("φVn", "0,75·(Vc + Vs)", f"0,75·({f(Vc/1e3,3)} + {f(Vs/1e3,3)})", 0.75 * (Vc + Vs) / 1e3, "kN", 3, kq("CK07", "phiVn_kN"))
    B.buoc("FS<sub>V</sub>", "φVn/Vu", f"{f(0.75*(Vc+Vs)/1e3,3)}/120", 0.75 * (Vc + Vs) / 120e3, "", 4, kq("CK07", "FS_V"))
    B.buoc("Cần Av,min", "Vu > 0,083·φ·λ·√f'c·bw·d", f"120 > 0,083·0,75·5,2915·300·{f(d,1)}/10³ → Có", 0.083 * 0.75 * sqrt(fc) * b * d / 1e3, "kN", 2,
           trich="§9.6.3.1 (138)")
    Vsr = 120e3 / 0.75 - Vc
    B.buoc("Av/s cần", "max(Vs,req/(fyt·d); Av,min/s)", f"max({f(Vsr/(240*d),4)}; {f(Avm,4)})", max(Vsr / (240 * d), Avm), "mm²/mm", 4,
           kq("CK07", "Av_s_req_mm2_mm"))
    B.buoc("s<sub>max</sub> dọc", "min(d/2; 600)", f"min({f(d,1)}/2; 600)", d / 2, "mm", 2, kq("CK07", "s_max_doc_mm"), "Bảng 9.7.6.2.2 (149)")
    B.tieu_de("h = 1000 > 900 mm: cần thép giá hai mặt bên (§9.7.2.3, trang 141)")
    dv = dau_vao("CK07", [("Tiết diện", "300 × 1000 mm"), ("Vật liệu", "f'c 28, fy 420, fyt 240 MPa"), ("Thép", "dưới 4Ø25, trên 3Ø20, giá 2Ø12 mỗi bên"),
                          ("Đai", "2 nhánh Ø6 a250"), ("Nội lực", "V 120 kN")])
    return "CK07 — Av nhỏ hơn Av,min, dầm cao", dv, B.html()


CSS = """
@font-face {font-family: AR; src: url(arial.ttf);}
@font-face {font-family: AR; src: url(arialbd.ttf); font-weight: bold;}
@font-face {font-family: AR; src: url(ariali.ttf); font-style: italic;}
* {font-family: AR; font-size: 8.5pt; color: #222;}
h1 {font-size: 15pt; margin: 0 0 4pt 0;}
h2 {font-size: 12pt; margin: 10pt 0 4pt 0; border-bottom: 1px solid #555;}
p, li {margin: 2pt 0;}
table {border-collapse: collapse; width: 100%; margin: 3pt 0;}
th {border: 0.6px solid #777; border-bottom: 1.4px solid #333; padding: 2pt; font-weight: bold;}
td {border: 0.6px solid #999; padding: 2pt; vertical-align: top;}
td.c {text-align: center;} td.r {text-align: right;}
td.nhom {font-weight: bold; border-top: 1.2px solid #333; padding-top: 3pt;}
table.dv th, table.dv td {text-align: center;}
.ghi {font-style: italic; color: #444;}
"""


def main():
    phan = [ck01(), ck02(), ck03(), ck04(), ck05(), ck06(), ck07(), ck08(), ck09(), ck10()]
    dau = f"""
<h1>B01 Dầm BTCT ACI 318M-19 — Tính tay tự kiểm 10 ca kiểm nháp</h1>
<p>Repo CC1_StructuralAutomations · D-02 · sinh bằng <i>tools/aci/tinh_tay_b01_pdf.py</i> · 17/12/2026, bổ sung 18/12/2026 (CK02, CK03, CK06, CK08–CK10) · Người lập: Đức</p>
<p><b>Mục đích.</b> Trình bày lại phép tính tay độc lập (viết lại công thức, không gọi chương trình <i>tools/aci/b01_ref.py</i>)
để đối chiếu giá trị mong đợi trong các ca kiểm nháp <i>tests/cases/ACI/B01/CK01…CK10</i>.</p>
<p><b>Đơn vị.</b> N, mm, MPa theo ACI 318M-19 bản hệ SI; kết quả lực đổi ra kN, mô men ra kN·m. Số trang trong cột "Điều khoản" là trang file PDF
<i>ACI-318M-19-Metric.pdf</i>. Số bước tính theo tài liệu <i>docs/tinh-toan/ACI/B01_ACI_01…05</i>. Phương án lựa chọn: mặc định cột "Chọn" (L7-C, L8-B, L9-C, L14-A, L15-A, L21-A, L22-A).</p>
<p><b>Cột "Ca kiểm".</b> Giá trị mong đợi ghi trong file JSON; "Khớp" khi lệch không quá 0,2 %; nhãn Đạt/Không đạt so đúng. Tổng: {DEM['khop']} phép so khớp, {DEM['lech']} lệch.</p>
<p class="ghi">Lưu ý: tài liệu này do chính người lập ca kiểm tự kiểm, không thay phần tính tay của người kiểm khác theo QD03.
Ca kiểm vẫn là bản nháp cho tới khi Nhân chốt G0. Thép Việt Nam Ø: đường kính danh nghĩa; λ = 1 (bê tông thường); √28 = 5,2915.</p>
"""
    html = dau + "".join(f"<h2>{t}</h2><p><b>Đầu vào</b></p>{dv}<p><b>Các bước tính</b></p>{bg}" for t, dv, bg in phan)
    story = pymupdf.Story(html=html, user_css=CSS, archive=pymupdf.Archive("C:/Windows/Fonts"))
    trang = pymupdf.paper_rect("a4-l")
    vung = trang + (32, 30, -32, -36)
    tam = io.BytesIO()
    w = pymupdf.DocumentWriter(tam)
    con = True
    while con:
        dev = w.begin_page(trang)
        con, _ = story.place(vung)
        story.draw(dev)
        w.end_page()
    w.close()
    doc = pymupdf.open("pdf", tam.getvalue())
    font = pymupdf.Font(fontfile="C:/Windows/Fonts/arial.ttf")
    for i, p in enumerate(doc):
        p.wrap_contents()
        tw = pymupdf.TextWriter(p.rect)
        tw.append((32, p.rect.height - 16), f"B01 ACI — Tính tay tự kiểm CK01…CK10 · ACI 318M-19 · Trang {i + 1}/{len(doc)}",
                  font=font, fontsize=7.5)
        tw.write_text(p, color=(0.35, 0.35, 0.35))
    doc.set_metadata({"title": "B01 ACI — Tính tay tự kiểm ca kiểm nháp", "author": "Đức"})
    doc.subset_fonts()
    doc.save(str(RA), garbage=4, deflate=True)
    doc.close()

    print(f"{RA} · {DEM['khop']} khớp, {DEM['lech']} lệch")


main()
