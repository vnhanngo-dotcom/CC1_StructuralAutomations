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
    phan = [ck01(), ck04(), ck05(), ck07()]
    dau = f"""
<h1>B01 Dầm BTCT ACI 318M-19 — Tính tay tự kiểm 4 ca kiểm nháp</h1>
<p>Repo CC1_StructuralAutomations · D-02 · sinh bằng <i>tools/aci/tinh_tay_b01_pdf.py</i> · 17/12/2026 · Người lập: Đức</p>
<p><b>Mục đích.</b> Trình bày lại phép tính tay độc lập (viết lại công thức, không gọi chương trình <i>tools/aci/b01_ref.py</i>)
để đối chiếu giá trị mong đợi trong các ca kiểm nháp <i>tests/cases/ACI/B01/CK01, CK04, CK05, CK07</i>.</p>
<p><b>Đơn vị.</b> N, mm, MPa theo ACI 318M-19 bản hệ SI; kết quả lực đổi ra kN, mô men ra kN·m. Số trang trong cột "Điều khoản" là trang file PDF
<i>ACI-318M-19-Metric.pdf</i>. Số bước tính theo tài liệu <i>docs/tinh-toan/ACI/B01_ACI_01…05</i>. Phương án lựa chọn: mặc định cột "Chọn" (L7-C, L8-B, L9-C, L14-A, L15-A, L21-A, L22-A).</p>
<p><b>Cột "Ca kiểm".</b> Giá trị mong đợi ghi trong file JSON; "Khớp" khi lệch không quá 0,2 %. Tổng: {DEM['khop']} phép so khớp, {DEM['lech']} lệch.</p>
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
        tw.append((32, p.rect.height - 16), f"B01 ACI — Tính tay tự kiểm CK01, CK04, CK05, CK07 · ACI 318M-19 · Trang {i + 1}/{len(doc)}",
                  font=font, fontsize=7.5)
        tw.write_text(p, color=(0.35, 0.35, 0.35))
    doc.set_metadata({"title": "B01 ACI — Tính tay tự kiểm ca kiểm nháp", "author": "Đức"})
    doc.subset_fonts()
    doc.save(str(RA), garbage=4, deflate=True)
    doc.close()

    print(f"{RA} · {DEM['khop']} khớp, {DEM['lech']} lệch")


main()
