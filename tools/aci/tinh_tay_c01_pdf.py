import io
import json
import sys
from math import pi, sqrt, sin, cos, tan, atan, atan2, degrees, radians, log, exp, hypot, acos
from pathlib import Path

import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
GOC = Path(__file__).resolve().parents[2]
RA = Path(sys.argv[1]) if len(sys.argv) > 1 else GOC / "docs/tinh-toan/ACI/C01_ACI_06_TinhTay_TuKiem.pdf"
CA = {p.stem[:4]: json.loads(p.read_text(encoding="utf-8")) for p in (GOC / "tests/cases/ACI/C01").glob("CK*.json")}
ES = 200000.0


def f(x, n=2):
    s = f"{x:,.{n}f}".replace(",", " ").replace(".", ",")
    return s.replace("-", "−")


def kq(ma, ten):
    return CA[ma]["ket_qua"][ten]["gia_tri"]


DEM = {"khop": 0, "lech": 0, "ds_lech": []}


class Bang:
    def __init__(self, ma):
        self.ma = ma
        self.hang = []
        self.fs = []

    def tieu_de(self, t):
        self.hang.append(("td", t))

    def chen(self, html):
        self.hang.append(("raw", html))

    def _so(self, gia_tri, so_voi, n):
        if so_voi is None:
            return "—"
        if isinstance(so_voi, bool):
            ok = gia_tri == so_voi
            hien = "Có" if so_voi else "Không"
        else:
            ok = abs(gia_tri - so_voi) <= 0.002 * abs(so_voi) + 1e-6
            hien = f(so_voi, n)
        DEM["khop" if ok else "lech"] += 1
        if not ok:
            DEM["ds_lech"].append(self.ma)
        return f"{hien}<br/><b>{'Khớp' if ok else 'LỆCH'}</b>"

    def buoc(self, ky_hieu, cong_thuc, thay_so, gia_tri, don_vi, n=2, so_voi=None, trich=""):
        if ky_hieu.startswith("FS U") and " " not in ky_hieu[3:]:
            self.fs.append(gia_tri)
        tt = self._so(gia_tri, so_voi, n)
        self.hang.append(("b", ky_hieu, cong_thuc, thay_so, f"<b>{f(gia_tri, n)}</b> {don_vi}", tt, trich))

    def nhan(self, ky_hieu, dieu_kien, thay_so, gia_tri, so_voi=None, trich=""):
        tt = self._so(gia_tri, so_voi, 0)
        self.hang.append(("b", ky_hieu, dieu_kien, thay_so, f"<b>{'Có' if gia_tri else 'Không'}</b>", tt, trich))

    def html(self):
        if self.fs:
            self.tieu_de("F. Tổng hợp")
            self.buoc("FS nhỏ nhất", "min FS các tổ hợp", "; ".join(f(x, 4) for x in self.fs), min(self.fs), "", 4, kq(self.ma, "FS_nho_nhat"))
            self.fs = []
        out = ['<table class="b"><tr><th style="width:4%">#</th><th style="width:9%">Đại lượng</th>'
               '<th style="width:22%">Công thức</th><th style="width:31%">Thay số</th><th style="width:12%">Kết quả</th>'
               '<th style="width:9%">Ca kiểm</th><th style="width:13%">Điều khoản (trang PDF)</th></tr>']
        i = 0
        for h in self.hang:
            if h[0] == "td":
                out.append(f'<tr><td colspan="7" class="nhom">{h[1]}</td></tr>')
                continue
            if h[0] == "raw":
                out.append(f'<tr><td colspan="7">{h[1]}</td></tr>')
                continue
            i += 1
            out.append(f'<tr><td class="c">{i}</td><td>{h[1]}</td><td>{h[2]}</td><td>{h[3]}</td>'
                       f'<td class="r">{h[4]}</td><td class="c">{h[5]}</td><td>{h[6]}</td></tr>')
        out.append("</table>")
        return "".join(out)


def dau_vao(dong):
    return ('<table class="dv"><tr>' + "".join(f"<th>{a}</th>" for a, _ in dong) + "</tr><tr>"
            + "".join(f"<td>{b}</td>" for _, b in dong) + "</tr></table>")


class Cot:
    def __init__(self, fc, fy, fyt, c, db, dw, s, t3=None, t2=None, n3=0, n2=0, D=None, n=0, nh2=2, nh3=2, vach=False):
        self.fc, self.fy, self.fyt, self.cbv, self.db, self.dw, self.s = fc, min(fy, 690), fyt, c, db, dw, s
        self.fy_goc, self.vach = fy, vach
        self.b1 = 0.85 if fc <= 28 else (0.65 if fc >= 55 else 0.85 - 0.05 * (fc - 28) / 7)
        self.Ab = pi * db * db / 4
        self.tron = D is not None
        if self.tron:
            self.D = D
            self.R = D / 2
            self.Ag = pi * D * D / 4
            self.rt = self.R - c - dw - db / 2
            self.thanh = [(self.rt * cos(2 * pi * i / n), self.rt * sin(2 * pi * i / n)) for i in range(n)]
            self.t3 = self.t2 = D
            self.nh2 = self.nh3 = 2
            self.n = n
        else:
            self.t3, self.t2 = t3, t2
            self.ax, self.ay = t3 / 2, t2 / 2
            self.Ag = t3 * t2
            self.lui = c + dw + db / 2
            self.n3, self.n2 = n3, n2
            self.b3 = (t3 - 2 * self.lui) / (n3 - 1)
            self.b2 = (t2 - 2 * self.lui) / (n2 - 1)
            xs = [-self.ax + self.lui + i * self.b3 for i in range(n3)]
            ys = [-self.ay + self.lui + j * self.b2 for j in range(n2)]
            self.thanh = [(x, self.ay - self.lui) for x in xs] + [(x, -self.ay + self.lui) for x in xs]
            self.thanh += [(self.ax - self.lui, y) for y in ys[1:-1]] + [(-self.ax + self.lui, y) for y in ys[1:-1]]
            self.nh2, self.nh3 = nh2, nh3
        self.Ast = len(self.thanh) * self.Ab

    def can_dai(self):
        return not self.vach or self.Ast / self.Ag > 0.01

    def kt_s_dai(self):
        return not self.can_dai() or self.s <= min(16 * self.db, 48 * self.dw, min(self.t3, self.t2)) + 1e-6

    def s_max(self, th):
        return self.R if self.tron else self.ax * cos(th) + self.ay * sin(th)

    def vung_nen(self, th, a):
        if self.tron:
            R = self.R
            if a >= 2 * R:
                return self.Ag, 0.0, 0.0, "toàn bộ hình tròn"
            al = acos((R - a) / R)
            Ac = R * R * (al - sin(al) * cos(al))
            e = 2 * R * sin(al) ** 3 / (3 * (al - sin(al) * cos(al)))
            return Ac, e * cos(th), e * sin(th), f"hình viên phân, nửa góc α = acos((R − a)/R) = {f(degrees(al), 3)}°, tâm cách tâm cột e = 2R·sin³α/(3(α − sinα·cosα)) = {f(e, 2)} mm"
        ax, ay = self.ax, self.ay
        B, H = 2 * ax, 2 * ay
        c, s = cos(th), sin(th)
        p = a / c if c > 1e-12 else float("inf")
        q = a / s if s > 1e-12 else float("inf")
        if p <= B and q <= H:
            return p * q / 2, ax - p / 3, ay - q / 3, f"tam giác ở góc (+t3/2; +t2/2), hai cạnh p = a/cosθ = {f(p)} mm, q = a/sinθ = {f(q)} mm"
        if p <= B or q <= H:
            if q > H:
                p2 = (a - H * s) / c
                A1, x1, y1 = p2 * H, ax - p2 / 2, 0.0
                A2 = (p - p2) * H / 2
                x2, y2 = ax - p2 - (p - p2) / 3, ay - H / 3
                mt = f"hình thang: chữ nhật {f(p2)} × {f(H, 0)} mm cộng tam giác cạnh {f(p - p2)} × {f(H, 0)} mm (p = {f(p)}, p' = (a − t2·sinθ)/cosθ = {f(p2)})"
            else:
                q2 = (a - B * c) / s
                A1, x1, y1 = q2 * B, 0.0, ay - q2 / 2
                A2 = (q - q2) * B / 2
                x2, y2 = ax - B / 3, ay - q2 - (q - q2) / 3
                mt = f"hình thang: chữ nhật {f(B, 0)} × {f(q2)} mm cộng tam giác cạnh {f(B, 0)} × {f(q - q2)} mm (q = {f(q)}, q' = (a − t3·cosθ)/sinθ = {f(q2)})"
            if A2 < 1e-9 * A1:
                mt = f"dải chữ nhật {f(p2 if q > H else B, 2)} × {f(H if q > H else q2, 2)} mm (trục trung hòa song song cạnh)"
            A = A1 + A2
            return A, (A1 * x1 + A2 * x2) / A, (A1 * y1 + A2 * y2) / A, mt
        dp = 2 * self.s_max(th) - a
        if dp <= 0:
            return B * H, 0.0, 0.0, "toàn bộ tiết diện"
        p3 = dp / c if c > 1e-12 else float("inf")
        q3 = dp / s if s > 1e-12 else float("inf")
        if p3 > B or q3 > H:
            raise ValueError("vung nen ngoai pham vi")
        At = p3 * q3 / 2
        xt, yt = -ax + p3 / 3, -ay + q3 / 3
        A = B * H - At
        return A, -At * xt / A, -At * yt / A, f"ngũ giác = chữ nhật trừ tam giác góc (−t3/2; −t2/2), cạnh {f(p3)} × {f(q3)} mm"

    def kha_nang(self, th, c):
        sm = self.s_max(th)
        a = self.b1 * c
        Ac, xc, yc, mt = self.vung_nen(th, a)
        Cc = 0.85 * self.fc * Ac
        P, Mx, My = Cc, Cc * xc, Cc * yc
        ds = []
        for x, y in self.thanh:
            si = x * cos(th) + y * sin(th)
            e = 0.003 * (si - (sm - c)) / c
            fs = max(-self.fy, min(self.fy, ES * e))
            tru = si >= sm - a
            if tru:
                fs -= 0.85 * self.fc
            F = fs * self.Ab
            P += F
            Mx += F * x
            My += F * y
            ds.append((x, y, si, e, fs, F, tru))
        et = -min(d[3] for d in ds)
        return {"P": P, "Mx": Mx, "My": My, "et": et, "a": a, "Ac": Ac, "xc": xc, "yc": yc, "Cc": Cc, "mt": mt,
                "sm": sm, "ds": ds}

    def phi(self, et):
        ety = self.fy / ES
        if et <= ety:
            return 0.65
        if et >= ety + 0.003:
            return 0.90
        return 0.65 + 0.25 * (et - ety) / 0.003


def chia_doi(g, a, b, n=200):
    ga = g(a)
    for _ in range(n):
        m = (a + b) / 2
        gm = g(m)
        if (gm > 0) == (ga > 0):
            a, ga = m, gm
        else:
            b = m
    return (a + b) / 2


def giai_tia(S, Pu, Mu3, Mu2):
    Mu = hypot(Mu3, Mu2)
    om = atan2(Pu, Mu)
    be = atan2(Mu2, Mu3)

    def c_tai(th):
        return exp(chia_doi(lambda lc: (lambda r: atan2(r["P"], hypot(r["Mx"], r["My"])))(S.kha_nang(th, exp(lc))) - om,
                            log(0.5), log(1e6)))

    if Mu2 == 0:
        th = 0.0
    else:
        th = chia_doi(lambda t: (lambda r: atan2(r["My"], r["Mx"]))(S.kha_nang(t, c_tai(t))) - be, 1e-9, pi / 2 - 1e-9)
    c = c_tai(th)
    return th, c, S.kha_nang(th, c), om, be


def bang_thanh(S, r):
    dong = ['<table class="nho"><tr><th>Thanh</th><th>x (mm)</th><th>y (mm)</th><th>s = x·cosθ + y·sinθ</th>'
            '<th>ε = 0,003·(s − s<sub>max</sub> + c)/c</th><th>fs = Es·ε, |fs| ≤ fy, đã trừ 0,85f\'c nếu có (MPa)</th><th>Trừ 0,85f\'c</th>'
            '<th>F = fs·Ab (kN)</th><th>F·x (kN·m)</th><th>F·y (kN·m)</th></tr>']
    for i, (x, y, si, e, fs, F, tru) in enumerate(r["ds"], 1):
        dong.append(f'<tr><td>{i}</td><td>{f(x, 1)}</td><td>{f(y, 1)}</td><td>{f(si, 1)}</td><td>{f(e, 6)}</td>'
                    f'<td>{f(fs, 2)}</td><td>{"có" if tru else ""}</td><td>{f(F / 1e3, 2)}</td><td>{f(F * x / 1e6, 2)}</td>'
                    f'<td>{f(F * y / 1e6, 2)}</td></tr>')
    sF = sum(d[5] for d in r["ds"])
    sx = sum(d[5] * d[0] for d in r["ds"])
    sy = sum(d[5] * d[1] for d in r["ds"])
    dong.append(f'<tr><td colspan="7"><b>Tổng thép</b></td><td><b>{f(sF / 1e3, 2)}</b></td><td><b>{f(sx / 1e6, 2)}</b></td>'
                f'<td><b>{f(sy / 1e6, 2)}</b></td></tr></table>')
    return "".join(dong), sF, sx, sy


def phan_vat_lieu(B, S, ma):
    B.tieu_de("A. Vật liệu, tiết diện, khả năng nén đúng tâm")
    B.buoc("β1", "0,85 − 0,05·(f'c − 28)/7 khi 28 < f'c < 55; 0,85 khi f'c ≤ 28" if S.fc > 28 else "0,85 khi f'c ≤ 28",
           f"f'c = {f(S.fc, 0)}", S.b1, "", 4, trich="Bảng 22.2.2.4.3 (401)")
    B.buoc("Ag", "π·D²/4" if S.tron else "t3·t2", f"π·{f(S.D, 0)}²/4" if S.tron else f"{f(S.t3, 0)}·{f(S.t2, 0)}", S.Ag, "mm²", 0)
    B.buoc("Ast", "n·π·db²/4", f"{len(S.thanh)}·π·{f(S.db, 0)}²/4", S.Ast, "mm²", 1, kq(ma, "Ast_mm2"))
    B.buoc("ρ", "Ast/Ag; 0,01 ≤ ρ ≤ 0,08", f"{f(S.Ast, 1)}/{f(S.Ag, 0)}", S.Ast / S.Ag, "", 5, kq(ma, "rho"), "§10.6.1.1 (160)")
    if S.fy_goc > 690:
        B.buoc("fy tính", "min(fy; 690) khi tính ứng suất thép", f"min({f(S.fy_goc, 0)}; 690)", S.fy, "MPa", 0, trich="Bảng 20.2.2.4(a) (378)")
    Po = 0.85 * S.fc * (S.Ag - S.Ast) + min(S.fy, 550) * S.Ast
    B.buoc("Po", "0,85·f'c·(Ag − Ast) + fy·Ast, fy ≤ 550", f"0,85·{f(S.fc, 0)}·({f(S.Ag, 0)} − {f(S.Ast, 1)}) + {f(min(S.fy, 550), 0)}·{f(S.Ast, 1)}",
           Po / 1e3, "kN", 2, kq(ma, "Po_kN"), "(22.4.2.2), §22.4.2.1 (402)")
    B.buoc("φPn,max", "0,65·0,80·Po", f"0,52·{f(Po / 1e3, 2)}", 0.52 * Po / 1e3, "kN", 2, kq(ma, "phiPn_max_kN"),
           "Bảng 22.4.2.1(a), Bảng 21.2.2 (402, 395)")
    B.buoc("ε<sub>ty</sub>", "fy/Es", f"{f(S.fy, 0)}/200 000", S.fy / ES, "", 5, trich="§21.2.2.1 (394)")
    if S.tron:
        B.tieu_de(f"Thanh: {len(S.thanh)} thanh chia đều trên vòng bán kính r<sub>t</sub> = D/2 − c − dw − db/2 = {f(S.R, 0)} − {f(S.cbv, 0)} − {f(S.dw, 0)} − {f(S.db / 2, 1)} = {f(S.rt, 1)} mm, thanh 1 ở góc 0°. "
                  "Vùng nén tính theo hình tròn đúng (viên phân); chương trình dùng đa giác 72 cạnh cùng diện tích (C01_ACI_01 bước 6)")
    else:
        B.tieu_de(f"Thanh: lùi vào lui = c + dw + db/2 = {f(S.cbv, 0)} + {f(S.dw, 0)} + {f(S.db / 2, 1)} = {f(S.lui, 1)} mm; {S.n3} thanh mỗi cạnh song song trục 2 (cạnh t3, bước {f(S.b3, 2)} mm), "
                  f"{S.n2 - 2} thanh giữa mỗi cạnh song song trục 3 (cạnh t2, bước {f(S.b2, 2)} mm). Gốc tọa độ ở tâm, x theo t3 (đi với M3), y theo t2 (đi với M2)")
    return Po


def phan_tia(B, S, ma, ten, Pu, Mu3, Mu2, Po, ghi=""):
    Mu = hypot(Mu3, Mu2)
    K = (lambda k: kq(ma, k)) if ghi == "" else (lambda k: None)
    B.tieu_de(f"B{ghi}. Nén uốn {ten}: Pu = {f(Pu / 1e3, 1)} kN (nén dương), |Mu3| = {f(Mu3 / 1e6, 3)} kN·m, |Mu2| = {f(Mu2 / 1e6, 3)} kN·m; FS theo tia (tăng đều P, M3, M2)")
    th, c, r, om, be = giai_tia(S, Pu, Mu3, Mu2)
    B.buoc("β", "atan2(|Mu2|; |Mu3|): hướng mô men tải", f"atan2({f(Mu2 / 1e6, 3)}; {f(Mu3 / 1e6, 3)})", degrees(be), "°", 3,
           trich="C01_ACI_01 bước 21")
    B.buoc("ω", "atan2(Pu; √(Mu3² + Mu2²))", f"atan2({f(Pu / 1e3, 1)}·10³; {f(Mu / 1e6, 3)}·10⁶) (N, N·mm)", degrees(om), "°", 4,
           trich="C01_ACI_01 bước 22")
    B.tieu_de("Thử dần θ, c (bước 23–24): với mỗi θ chọn c để điểm (Pn; Mn) nằm trên tia góc ω; chỉnh θ cho tới khi hướng mô men khả năng bằng β. "
              "Bảng dưới là phép tính tại nghiệm cuối")
    B.buoc("θ", "pháp tuyến trục trung hòa (cosθ; sinθ)" + ("; Mu2 = 0 nên θ = 0" if Mu2 == 0 else ""), "nghiệm thử dần",
           degrees(th), "°", 3, K(f"{ten}.theta_deg"), "§22.2.2.4.2 (400)")
    B.buoc("c", "chiều sâu trục trung hòa đo theo pháp tuyến", "nghiệm thử dần", c, "mm", 2, K(f"{ten}.c_mm"), "§22.2.1.2 (399)")
    if S.tron:
        B.buoc("s<sub>max</sub>", "R (thớ nén ngoài cùng)", f"{f(S.R, 0)}", r["sm"], "mm", 2)
    else:
        B.buoc("s<sub>max</sub>", "(t3/2)·cosθ + (t2/2)·sinθ", f"{f(S.ax, 0)}·{f(cos(th), 5)} + {f(S.ay, 0)}·{f(sin(th), 5)}", r["sm"], "mm", 2,
               trich="§22.2.1.2 (399)")
    B.buoc("a", "β1·c", f"{f(S.b1, 4)}·{f(c)}", r["a"], "mm", 2, trich="(22.2.2.4.1) (400)")
    B.buoc("Ac", "Vùng nén: " + r["mt"], "", r["Ac"], "mm²", 0, trich="§22.2.2.4.1 (400)")
    B.buoc("(xc; yc)", "trọng tâm vùng nén", f"({f(r['xc'], 2)}; {f(r['yc'], 2)}) mm", r["xc"], "mm (xc)", 2)
    B.buoc("Cc", "0,85·f'c·Ac", f"0,85·{f(S.fc, 0)}·{f(r['Ac'], 0)}", r["Cc"] / 1e3, "kN", 2, trich="§22.2.2.4.1 (400)")
    bt, sF, sx, sy = bang_thanh(S, r)
    B.chen(bt)
    B.buoc("Pn", "Cc + ΣF", f"{f(r['Cc'] / 1e3, 2)} + {f(sF / 1e3, 2)}", r["P"] / 1e3, "kN", 2, trich="§22.4.1.1 (402)")
    B.buoc("Mn3", "Cc·xc + ΣF·x", f"{f(r['Cc'] * r['xc'] / 1e6, 2)} + {f(sx / 1e6, 2)}", r["Mx"] / 1e6, "kN·m", 3, trich="§22.2.1.1 (399)")
    B.buoc("Mn2", "Cc·yc + ΣF·y", f"{f(r['Cc'] * r['yc'] / 1e6, 2)} + {f(sy / 1e6, 2)}", r["My"] / 1e6, "kN·m", 3)
    if Mu2 != 0:
        B.buoc("Kiểm hướng", "atan2(Mn2; Mn3) = β", f"atan2({f(r['My'] / 1e6, 3)}; {f(r['Mx'] / 1e6, 3)})", degrees(atan2(r["My"], r["Mx"])), "°", 3,
               degrees(be))
    B.buoc("Kiểm tia", "atan2(Pn; √(Mn3² + Mn2²)) = ω", f"atan2({f(r['P'] / 1e3, 2)}·10³; {f(hypot(r['Mx'], r['My']) / 1e6, 3)}·10⁶)",
           degrees(atan2(r["P"], hypot(r["Mx"], r["My"]))), "°", 4, degrees(om))
    B.buoc("ε<sub>t</sub>", "−min(ε<sub>i</sub>): biến dạng kéo thanh xa nhất", "", r["et"], "", 6, K(f"{ten}.eps_t"), "§21.2.2 (394–395)")
    ph = S.phi(r["et"])
    ety = S.fy / ES
    if r["et"] <= ety:
        lt = f"ε<sub>t</sub> ≤ ε<sub>ty</sub> = {f(ety, 5)}: nén khống chế"
    elif r["et"] >= ety + 0.003:
        lt = f"ε<sub>t</sub> ≥ ε<sub>ty</sub> + 0,003 = {f(ety + 0.003, 5)}: kéo khống chế"
    else:
        lt = f"0,65 + 0,25·({f(r['et'], 6)} − {f(ety, 5)})/0,003"
    B.buoc("φ", "Bảng 21.2.2, đai thường", lt, ph, "", 4, K(f"{ten}.phi"), "Bảng 21.2.2 (395)")
    B.buoc("φPn", "φ·Pn", f"{f(ph, 4)}·{f(r['P'] / 1e3, 2)}", ph * r["P"] / 1e3, "kN", 2, K(f"{ten}.phiPn_kN"))
    B.buoc("φMn3", "φ·Mn3", f"{f(ph, 4)}·{f(r['Mx'] / 1e6, 3)}", ph * r["Mx"] / 1e6, "kN·m", 3, K(f"{ten}.phiMn3_kNm"))
    if Mu2 != 0:
        B.buoc("φMn2", "φ·Mn2", f"{f(ph, 4)}·{f(r['My'] / 1e6, 3)}", ph * r["My"] / 1e6, "kN·m", 3,
               K(f"{ten}.phiMn2_kNm"))
    else:
        B.buoc("φMn2", "θ = 0, thép đối xứng: Mn2 = 0", "", ph * r["My"] / 1e6, "kN·m", 3, K(f"{ten}.phiMn2_kNm"))
    B.buoc("|Mu3| kiểm", "mô men phương 3 của lần kiểm", "", Mu3 / 1e6, "kN·m", 3, K(f"{ten}.Mu3_kNm"))
    B.buoc("|Mu2| kiểm", "mô men phương 2 của lần kiểm", "", Mu2 / 1e6, "kN·m", 3, K(f"{ten}.Mu2_kNm"))
    D = max(S.t3, S.t2)
    if abs(Pu) * D > Mu:
        FSm = ph * r["P"] / Pu
        B.buoc("FS<sub>mặt</sub>", "|Pu|·h<sub>max</sub> > |Mu| → φPn/Pu", f"{f(ph * r['P'] / 1e3, 2)}/{f(Pu / 1e3, 1)}", FSm, "", 4, trich="C01_ACI_01 bước 25")
    else:
        FSm = ph * hypot(r["Mx"], r["My"]) / Mu
        B.buoc("FS<sub>mặt</sub>", "|Pu|·h<sub>max</sub> ≤ |Mu| → φ|Mn|/|Mu|", f"{f(ph * hypot(r['Mx'], r['My']) / 1e6, 3)}/{f(Mu / 1e6, 3)}", FSm, "", 4,
               trich="C01_ACI_01 bước 25")
    FS = FSm
    if Pu > 0:
        tran = 0.52 * Po / Pu
        FS = min(FSm, tran)
        B.buoc("FS", "min(FS<sub>mặt</sub>; φPn,max/Pu)", f"min({f(FSm, 4)}; {f(0.52 * Po / 1e3, 2)}/{f(Pu / 1e3, 1)} = {f(tran, 4)})", FS, "", 4,
               None, "C01_ACI_01 bước 26; Bảng 22.4.2.1 (402)")
    B.nhan(f"Chặn trần {ten}", "Pu > 0 và FS<sub>mặt</sub> > φPn,max/Pu", "", Pu > 0 and FSm > 0.52 * Po / Pu, K(f"{ten}.chan_tran"), "Bảng 22.4.2.1 (402)")
    return FS, FSm


def phan_dung_tam(B, S, ma, ten, Pu, Po):
    B.buoc(f"|Mu3| {ten}", "đúng tâm", "", 0.0, "kN·m", 3, kq(ma, f"{ten}.Mu3_kNm"))
    B.buoc(f"|Mu2| {ten}", "đúng tâm", "", 0.0, "kN·m", 3, kq(ma, f"{ten}.Mu2_kNm"))
    if Pu > 0:
        B.tieu_de(f"B. {ten}: nén đúng tâm Pu = {f(Pu / 1e3, 1)} kN, Mu3 = Mu2 = 0 (C01_ACI_01 bước 26)")
        FS = 0.52 * Po / Pu
        B.buoc(f"FS {ten}", "φPn,max/Pu = 0,65·0,80·Po/Pu", f"{f(0.52 * Po / 1e3, 2)}/{f(Pu / 1e3, 1)}", FS, "", 4, kq(ma, f"{ten}.FS"),
               "Bảng 22.4.2.1(a), Bảng 21.2.2 (402, 395)")
        B.nhan(f"Chặn trần {ten}", "Mu = 0, Pu > 0: FS lấy theo φPn,max", "", True, kq(ma, f"{ten}.chan_tran"))
    else:
        B.tieu_de(f"B. {ten}: kéo đúng tâm Pu = {f(Pu / 1e3, 1)} kN, Mu3 = Mu2 = 0 (C01_ACI_01 bước 20, 26)")
        FS = 0.9 * min(S.fy, 690) * S.Ast / -Pu
        B.buoc(f"FS {ten}", "0,90·fy·Ast/|Pu|", f"0,90·{f(S.fy, 0)}·{f(S.Ast, 1)}/{f(-Pu, 0)}", FS, "", 4, kq(ma, f"{ten}.FS"),
               "(22.4.3.1), Bảng 21.2.2(f) (403, 395)")
        B.nhan(f"Chặn trần {ten}", "Pu < 0: không chặn", "", False, kq(ma, f"{ten}.chan_tran"))
    return FS


def phan_do_manh(B, S, ma, ten, Pu, cap3, cap2, lu, bdns, khung="khong_lech"):
    B.tieu_de(f"C. Độ mảnh {ten} (" + ("khung lệch, ETABS đã tính P-Δ, chỉ xét P-δ dọc thân theo §6.6.4.5" if khung == "lech" else "khung giằng")
              + f", k = 1, lu = {f(lu, 0)} mm, β<sub>dns</sub> = {f(bdns, 2)}; ETABS không tính P-δ dọc thân)")
    Ec = 4700 * sqrt(S.fc)
    kq_ = {}
    for truc, cap, h, Ig in (("3", cap3, S.t3, S.t2 * S.t3 ** 3 / 12 if not S.tron else pi * S.D ** 4 / 64),
                             ("2", cap2, S.t2, S.t3 * S.t2 ** 3 / 12 if not S.tron else pi * S.D ** 4 / 64)):
        a, b = cap
        M2, M1 = (a, b) if abs(a) >= abs(b) else (b, a)
        ts = -M1 / M2 if M2 != 0 else 0.0
        r = sqrt(Ig / S.Ag)
        klr = lu / r
        gh = 22.0 if khung == "lech" else min(34 + 12 * ts, 40)
        bq = klr <= gh
        B.buoc(f"r<sub>{truc}</sub>", "√(Ig/Ag)" + (" = D/4" if S.tron else " = 0,2887·h"), f"0,2887·{f(h, 0)}" if not S.tron else f"{f(S.D, 0)}/4",
               r, "mm", 2, trich="(6.2.5.2) (71)")
        B.buoc(f"klu/r ({truc})", "k·lu/r", f"1·{f(lu, 0)}/{f(r, 2)}", klr, "", 3, kq(ma, f"{ten}.klu_r_{truc}"), "§6.2.5.1 (70)")
        B.buoc(f"M1/M2 ({truc})", "−M1<sub>ETABS</sub>/M2<sub>ETABS</sub> (cùng dấu: cong một chiều, âm)",
               f"M2 = {f(M2 / 1e6, 1)}, M1 = {f(M1 / 1e6, 1)} → −({f(M1 / 1e6, 1)})/({f(M2 / 1e6, 1)})", ts, "", 4, trich="§6.6.4.5.3(a) (82)")
        if khung == "lech":
            B.nhan(f"Bỏ qua ({truc})", "khung lệch: klu/r ≤ 22", f"{f(klr, 2)} ≤ 22", bq, kq(ma, f"{ten}.bo_qua_{truc}"), "(6.2.5.1a) (70)")
        else:
            B.nhan(f"Bỏ qua ({truc})", "klu/r ≤ min(34 + 12·M1/M2; 40)", f"{f(klr, 2)} ≤ min({f(34 + 12 * ts, 2)}; 40) = {f(gh, 2)}", bq,
                   kq(ma, f"{ten}.bo_qua_{truc}"), "(6.2.5.1b, c) (70)")
        if bq:
            d = 1.0
            Mc = abs(M2)
            Mcm = abs(M2)
            B.buoc(f"δ ({truc})", "bỏ qua độ mảnh: 1", "", d, "", 4, kq(ma, f"{ten}.delta_{truc}"))
            B.buoc(f"Mc ({truc})", "|M2| (bỏ qua độ mảnh)", f"{f(abs(M2) / 1e6, 2)}", Mc / 1e6, "kN·m", 3, kq(ma, f"{ten}.Mc_{truc}_kNm"))
            B.nhan(f"Mc > 1,4·M2 ({truc})", "bỏ qua độ mảnh: không", "", False, kq(ma, f"{ten}.vuot_1_4_{truc}"), "§6.2.5.3 (72)")
        else:
            EI = 0.4 * Ec * Ig / (1 + bdns)
            Pc = pi ** 2 * EI / lu ** 2
            Cm = 0.6 - 0.4 * ts if M2 != 0 else 1.0
            M2m = max(Pu, 0.0) * (15 + 0.03 * h)
            B.buoc("Ec", "4700·√f'c", f"4700·√{f(S.fc, 0)}", Ec, "MPa", 0, trich="(19.2.2.1.b) (358)")
            B.buoc(f"EI<sub>eff</sub> ({truc})", "0,4·Ec·Ig/(1 + β<sub>dns</sub>)", f"0,4·{f(Ec, 0)}·{f(Ig / 1e9, 4)}·10⁹/{f(1 + bdns, 2)}",
                   EI / 1e12, "·10¹² N·mm²", 4, trich="(6.6.4.4.4a) (81)")
            B.buoc(f"Pc ({truc})", "π²·EI<sub>eff</sub>/(k·lu)²", f"π²·{f(EI / 1e12, 4)}·10¹²/{f(lu, 0)}²", Pc / 1e3, "kN", 2,
                   kq(ma, f"{ten}.Pc_{truc}_kN"), "(6.6.4.4.2) (81)")
            B.buoc(f"Cm ({truc})", "0,6 − 0,4·M1/M2" if M2 != 0 else "M2 = 0: lấy 1,0", f"0,6 − 0,4·({f(ts, 4)})" if M2 != 0 else "",
                   Cm, "", 4, kq(ma, f"{ten}.Cm_{truc}"), "(6.6.4.5.3a) (82)")
            B.buoc(f"M2,min ({truc})", "max(Pu; 0)·(15 + 0,03·h)", f"{f(max(Pu, 0) / 1e3, 1)}·(15 + 0,03·{f(h, 0)})/10³", M2m / 1e6, "kN·m", 3,
                   kq(ma, f"{ten}.M2min_{truc}_kNm"), "(6.6.4.5.4) (83)")
            if Pu > 0 and Pu >= 0.75 * Pc:
                B.nhan(f"Mất ổn định ({truc})", "Pu ≥ 0,75·Pc: δ không xác định, FS = 0", f"{f(Pu / 1e3, 1)} ≥ 0,75·{f(Pc / 1e3, 2)} = {f(0.75 * Pc / 1e3, 2)}",
                       True, kq(ma, f"{ten}.mat_on_dinh"), "(6.6.4.5.2) (82)")
                B.nhan(f"Mc > 1,4·M2 ({truc})", "Mc vô hạn", "", True, kq(ma, f"{ten}.vuot_1_4_{truc}"), "§6.2.5.3 (72)")
                kq_[truc] = (bq, float("inf"), float("inf"), float("inf"))
                continue
            if Pu <= 0:
                d = 1.0
                B.buoc(f"δ ({truc})", "Pu ≤ 0 (kéo): δ = 1", "", d, "", 4, kq(ma, f"{ten}.delta_{truc}"), "C01_ACI_02 bước 12")
            else:
                d = max(1.0, Cm / (1 - Pu / (0.75 * Pc)))
                B.buoc(f"δ ({truc})", "max(1; Cm/(1 − Pu/(0,75·Pc)))", f"{f(Cm, 4)}/(1 − {f(Pu / 1e3, 1)}/(0,75·{f(Pc / 1e3, 2)}))", d, "", 4,
                       kq(ma, f"{ten}.delta_{truc}"), "(6.6.4.5.2) (82)")
            Mc = d * abs(M2)
            Mcm = d * max(abs(M2), M2m) if Pu > 0 else abs(M2)
            B.buoc(f"Mc ({truc})", "δ·|M2|", f"{f(d, 4)}·{f(abs(M2) / 1e6, 2)}", Mc / 1e6, "kN·m", 3, kq(ma, f"{ten}.Mc_{truc}_kNm"), "(6.6.4.5.1) (82)")
            B.buoc(f"Mc,min ({truc})", "δ·max(|M2|; M2,min)", f"{f(d, 4)}·max({f(abs(M2) / 1e6, 2)}; {f(M2m / 1e6, 2)})", Mcm / 1e6, "kN·m", 3,
                   trich="§6.6.4.5.4 (83)")
            B.nhan(f"Mc > 1,4·M2 ({truc})", "Mc > 1,4·|M2|: nhãn XEM LẠI", f"{f(Mc / 1e6, 2)} > {f(1.4 * abs(M2) / 1e6, 2)}", Mc > 1.4 * abs(M2),
                   kq(ma, f"{ten}.vuot_1_4_{truc}"), "§6.2.5.3 (72)")
        kq_[truc] = (bq, Mc, Mcm, d)
    if all(v[3] != float("inf") for v in kq_.values()):
        B.nhan(f"Mất ổn định {ten}", "Pu ≥ 0,75·Pc ở một phương", "không phương nào", False, kq(ma, f"{ten}.mat_on_dinh"), "(6.6.4.5.2) (82)")
    return kq_


def phan_cat(B, S, ma, ten, Pu, V2, V3, T):
    B.tieu_de(f"D. Cắt {ten}: V2 = {f(V2 / 1e3, 0)} kN, V3 = {f(V3 / 1e3, 0)} kN; d = 0,8·h (L17-A); Nu = Pu (nén dương, L16-A); fyt ≤ 420"
              + ("; vách: bỏ cắt trong mặt phẳng V2 (làm ở C02), chỉ kiểm V3" if S.vach else ""))
    fyt = min(S.fyt, 420)
    sf = sqrt(S.fc)
    ts = {}
    dat = True
    for truc, Vu in (("2", V2), ("3", V3)):
        if S.vach and truc == "2":
            continue
        if S.tron:
            h = bw = S.D
            nh = 2
        else:
            h, bw = (S.t3, S.t2) if truc == "2" else (S.t2, S.t3)
            nh = S.nh2 if truc == "2" else S.nh3
        d = 0.8 * h
        Av = nh * pi * S.dw ** 2 / 4
        Avm = max(0.062 * sf, 0.35) * bw / fyt
        du = Av / S.s >= Avm
        rho = 0.5 * S.Ast / (bw * d)
        Nh = min(Pu / (6 * S.Ag), 0.05 * S.fc)
        B.buoc(f"d ({truc})", "0,8·h", f"0,8·{f(h, 0)}; bw = {f(bw, 0)}", d, "mm", 1, trich="§22.5.2.2 (405)")
        B.buoc(f"Av/s ({truc})", f"{nh}·π·dw²/4/s; Av,min/s = max(0,062·√f'c; 0,35)·bw/fyt = {f(Avm, 4)}",
               f"{f(Av, 1)}/{f(S.s, 0)} → {'đủ' if du else 'thiếu'} Av,min", Av / S.s, "mm²/mm", 4, trich="§10.6.2.2 (160)")
        B.buoc(f"ρw ({truc})", "0,5·Ast/(bw·d) (L18)", f"0,5·{f(S.Ast, 1)}/({f(bw, 0)}·{f(d, 1)})", rho, "", 6, trich="Bảng 22.5.5.1 (406)")
        B.buoc(f"Nu/6Ag ({truc})", "min(Nu/(6·Ag); 0,05·f'c)", f"min({f(Pu, 0)}/(6·{f(S.Ag, 0)}); {f(0.05 * S.fc, 2)})", Nh, "MPa", 4,
               trich="Bảng 22.5.5.1 (406)")
        sfc = min(sf, 8.3)
        Va = (0.17 * sfc + Nh) * bw * d
        Vb = (0.66 * rho ** (1 / 3) * sfc + Nh) * bw * d
        if du:
            Vc = max(Va, Vb)
            bt = f"max([0,17·{f(sfc, 4)} + {f(Nh, 4)}]·{f(bw * d, 0)}; [0,66·{f(rho ** (1 / 3), 4)}·{f(sfc, 4)} + {f(Nh, 4)}]·{f(bw * d, 0)}) = max({f(Va / 1e3, 2)}; {f(Vb / 1e3, 2)})"
        else:
            ls = min(1, sqrt(2 / (1 + 0.004 * d)))
            Vc = (0.66 * ls * rho ** (1 / 3) * sfc + Nh) * bw * d
            bt = f"[0,66·{f(ls, 4)}·{f(rho ** (1 / 3), 4)}·{f(sfc, 4)} + {f(Nh, 4)}]·{f(bw * d, 0)}"
        Vc = min(max(Vc, 0), 0.42 * sfc * bw * d)
        B.buoc(f"Vc ({truc})", "Bảng 22.5.5.1 (a), (b) lấy lớn hơn (L19-C); √f'c ≤ 8,3 (§22.5.3.1, cột không thuộc ngoại lệ 22.5.3.2); ≥ 0; ≤ 0,42·√f'c·bw·d", bt, Vc / 1e3, "kN", 2,
               kq(ma, f"{ten}.Vc{truc}_kN"), "Bảng 22.5.5.1, §22.5.5.1.1 (406–407)")
        Vs = Av * fyt * d / S.s
        B.buoc(f"Vs ({truc})", "Av·fyt·d/s", f"{f(Av, 1)}·{f(fyt, 0)}·{f(d, 1)}/{f(S.s, 0)}", Vs / 1e3, "kN", 2, kq(ma, f"{ten}.Vs{truc}_kN"),
               "(22.5.8.5.3) (412)")
        pV = 0.75 * (Vc + Vs)
        B.buoc(f"φVn ({truc})", "0,75·(Vc + Vs)", f"0,75·({f(Vc / 1e3, 2)} + {f(Vs / 1e3, 2)})", pV / 1e3, "kN", 2, kq(ma, f"{ten}.phiVn{truc}_kN"),
               "§22.5.1.1 (403)")
        B.buoc(f"Vu/φVn ({truc})", "Vu/φVn", f"{f(Vu / 1e3, 1)}/{f(pV / 1e3, 2)}", Vu / pV, "", 4, kq(ma, f"{ten}.tiso_V{truc}"))
        can = Vu > 0.375 * Vc
        B.nhan(f"Cần Av,min ({truc})", "Vu > 0,5·φ·Vc", f"{f(Vu / 1e3, 1)} > 0,375·{f(Vc / 1e3, 2)} = {f(0.375 * Vc / 1e3, 2)}", can,
               kq(ma, f"{ten}.can_Avmin_{truc}"), "§10.6.2.1 (160)")
        okA = du or not can
        B.nhan(f"Đạt Av,min ({truc})", "không cần, hoặc Av/s ≥ Av,min/s", f"{f(Av / S.s, 4)} ≥ {f(Avm, 4)}" if can else "không cần", okA,
               kq(ma, f"{ten}.KT_Avmin_{truc}"), "§10.6.2.1 (160)")
        gh = 0.75 * (Vc + 0.66 * sf * bw * d)
        okT = Vu <= gh
        B.nhan(f"Giới hạn tiết diện ({truc})", "Vu ≤ φ·(Vc + 0,66·√f'c·bw·d)", f"{f(Vu / 1e3, 1)} ≤ 0,75·({f(Vc / 1e3, 2)} + {f(0.66 * sf * bw * d / 1e3, 2)}) = {f(gh / 1e3, 2)}",
               okT, kq(ma, f"{ten}.KT_tiet_dien_V{truc}"), "(22.5.1.2) (404)")
        Vsr = max(0.0, Vu / 0.75 - Vc)
        nguong = 0.33 * sf * bw * d
        smc = min(d / 2, 600) if Vsr <= nguong else min(d / 4, 300)
        B.buoc(f"s<sub>max,cắt</sub> ({truc})", "Vs,yc = max(0; Vu/φ − Vc); ≤ 0,33·√f'c·bw·d: min(d/2; 600), lớn hơn: min(d/4; 300)",
               f"Vs,yc = {f(Vsr / 1e3, 2)} {'≤' if Vsr <= nguong else '>'} {f(nguong / 1e3, 2)} kN", smc, "mm", 1, trich="Bảng 10.7.6.5.2 (165)")
        okS = S.s <= smc + 1e-6
        B.nhan(f"s ≤ s<sub>max,cắt</sub> ({truc})", "", f"{f(S.s, 0)} ≤ {f(smc, 1)}", okS, kq(ma, f"{ten}.KT_s_cat_{truc}"), "Bảng 10.7.6.5.2 (165)")
        dat = dat and okA and okT and okS
        ts[truc] = Vu / pV
    if S.vach:
        tt = False
        d2p = ts["3"] <= 1
        B.nhan("Tương tác hai phương", "vách: không xét", "", False, kq(ma, f"{ten}.xet_tuong_tac_V"))
        B.nhan("Đạt cắt hai phương", "vách: chỉ V3, Vu3/φVn3 ≤ 1", f"{f(ts['3'], 4)}", d2p, kq(ma, f"{ten}.KT_Cat2P"), "§22.5.1.1 (403)")
    else:
        tt = ts["2"] > 0.5 and ts["3"] > 0.5
        B.nhan("Tương tác hai phương", "Vu2/φVn2 > 0,5 và Vu3/φVn3 > 0,5", f"{f(ts['2'], 4)}; {f(ts['3'], 4)}", tt, kq(ma, f"{ten}.xet_tuong_tac_V"),
               "(22.5.1.10), (22.5.1.11) (404–405)")
        if tt:
            B.buoc("Tổng tỉ số", "Vu2/φVn2 + Vu3/φVn3 ≤ 1,5", f"{f(ts['2'], 4)} + {f(ts['3'], 4)}", ts["2"] + ts["3"], "", 4, trich="(22.5.1.11) (405)")
            d2p = ts["2"] + ts["3"] <= 1.5 and ts["2"] <= 1 and ts["3"] <= 1
        else:
            d2p = ts["2"] <= 1 and ts["3"] <= 1
        B.nhan("Đạt cắt hai phương", "có tương tác: tổng ≤ 1,5 và mỗi phương ≤ 1; không: mỗi phương ≤ 1", f"{f(ts['2'], 4)}; {f(ts['3'], 4)}", d2p,
               kq(ma, f"{ten}.KT_Cat2P"), "(22.5.1.10), (22.5.1.11) (404–405)")
    B.nhan("Kết luận cắt", "hai phương đạt, mỗi phương đạt Av,min, giới hạn tiết diện, s ≤ s<sub>max,cắt</sub>, và s ≤ s<sub>đai,max</sub> (phần E)",
           "", d2p and dat and S.kt_s_dai(), kq(ma, f"{ten}.KT_Cat"), "C01_ACI_03 mục 3")
    Acp = S.Ag
    pcp = pi * S.D if S.tron else 2 * (S.t3 + S.t2)
    kN = sqrt(max(0.0, 1 + Pu / (0.33 * Acp * sf)))
    Tth = 0.083 * sf * Acp ** 2 / pcp * kN
    B.buoc("φTth", "0,75·0,083·√f'c·(Acp²/pcp)·√(1 + Nu/(0,33·Acp·√f'c))",
           f"0,75·0,083·{f(sf, 4)}·{f(Acp, 0)}²/{f(pcp, 1)}·{f(kN, 4)}", 0.75 * Tth / 1e6, "kN·m", 3, kq(ma, f"{ten}.phiTth_kNm"),
           "Bảng 22.7.4.1(a) (426)")
    B.nhan("Cần xét xoắn", "Tu > 0 và Tu ≥ φTth", f"{f(T / 1e6, 1)} ≥ {f(0.75 * Tth / 1e6, 3)}", T > 0 and T >= 0.75 * Tth, kq(ma, f"{ten}.can_xet_xoan"),
           "§10.5.4.1 (159)")


def phan_cau_tao(B, S, ma, dagg=20, c_yc=None, khung="khong_lech", pdelta="co"):
    if c_yc is None:
        c_yc = (20 if S.db <= 35.9 else 40) if S.vach else 40
    B.tieu_de("E. Cấu tạo" + (" (vách, C01_ACI_04 bước 10–13; đai áp bước 5–8 khi cần)" if S.vach else " (cột, C01_ACI_04 bước 1–8)"))
    rho = S.Ast / S.Ag
    if S.vach:
        rmin = 0.0012 if (S.db <= 16.0 and S.fy_goc >= 420) else 0.0015
        B.nhan("ρ ≥ ρ<sub>l,min</sub>", "db ≤ No. 16 và fy ≥ 420: 0,0012; còn lại 0,0015", f"{f(rho, 5)} ≥ {f(rmin, 4)}", rho >= rmin, kq(ma, "KT_rho"),
               "Bảng 11.6.1 (172–173)")
    else:
        B.nhan("0,01 ≤ ρ ≤ 0,08", "", f"ρ = {f(rho, 5)}", 0.01 <= rho <= 0.08, kq(ma, "KT_rho"), "§10.6.1.1 (160)")
        B.nhan("Số thanh ≥ 4", "", f"{len(S.thanh)} thanh", len(S.thanh) >= 4, kq(ma, "KT_so_thanh"), "§10.7.3.1 (161)")
    B.nhan("fy ≤ 690", "vượt thì gắn nhãn, tính với 690", f"{f(S.fy_goc, 0)}", S.fy_goc <= 690, kq(ma, "KT_fy"), "Bảng 20.2.2.4(a) (378)")
    B.nhan("Vượt phạm vi", "khung lệch và ETABS không chạy P-Δ (L8)", f"khung: {khung}; P-Δ: {pdelta}", khung == "lech" and pdelta == "khong",
           kq(ma, "vuot_pham_vi"), "§6.6.4.6 (83)")
    B.nhan("Lớp bảo vệ", f"c ≥ {f(c_yc, 0)} mm (không tiếp xúc thời tiết, " + ("vách, thanh ≤ No. 36)" if S.vach else "cột)"), f"{f(S.cbv, 0)}",
           S.cbv >= c_yc, kq(ma, "KT_c"), "Bảng 20.5.1.3.1 (384)")
    if S.tron:
        kc = 2 * S.rt * sin(pi / S.n)
        km = kc - S.db
        B.buoc("Khe hở min", "2·r<sub>t</sub>·sin(π/n) − db", f"2·{f(S.rt, 1)}·sin(180°/{S.n}) − {f(S.db, 0)}", km, "mm", 2, kq(ma, "khe_min_mm"),
               "§25.2.3 (469)")
    else:
        km = min(S.b3, S.b2) - S.db
        B.buoc("Khe hở min", "min(bước cạnh t3; bước cạnh t2) − db", f"min({f(S.b3, 2)}; {f(S.b2, 2)}) − {f(S.db, 0)}", km, "mm", 2,
               kq(ma, "khe_min_mm"), "§25.2.3 (469)")
    yc = max(40, 1.5 * S.db, 4 / 3 * dagg)
    B.nhan("Khe hở ≥ yêu cầu", "max(40; 1,5·db; 4/3·d<sub>agg</sub>)", f"{f(km, 2)} ≥ max(40; {f(1.5 * S.db, 1)}; {f(4 / 3 * dagg, 1)}) = {f(yc, 1)}",
           km >= yc - 1e-6, kq(ma, "KT_khe"), "§25.2.3 (469)")
    if S.vach:
        cd = S.can_dai()
        B.nhan("Cần đai giữ thép dọc", "ρ > 0,01 (coi thép dọc luôn cần chịu nén)", f"ρ = {f(rho, 5)}", cd, kq(ma, "can_dai"), "§11.7.4.1 (174)")
        sd = (S.t3 - 2 * S.lui) / (S.n3 - 1)
        B.buoc("Bước thép dọc", "(t3 − 2·lui)/(n3 − 1)", f"({f(S.t3, 0)} − 2·{f(S.lui, 1)})/{S.n3 - 1}", sd, "mm", 2, kq(ma, "s_doc_mm"), "§11.7.2.1 (173)")
        sdm = min(3 * S.t2, 450)
        B.buoc("Bước thép dọc max", "min(3·h; 450)", f"min(3·{f(S.t2, 0)}; 450)", sdm, "mm", 0, kq(ma, "s_doc_max_mm"), "§11.7.2.1 (173)")
        B.nhan("Bước thép dọc ≤ max", "", f"{f(sd, 2)} ≤ {f(sdm, 0)}", sd <= sdm + 1e-6, kq(ma, "KT_s_doc"), "§11.7.2.1 (173)")
        B.nhan("Cần hai lớp", "h > 250 mm (thép theo chu vi luôn có hai lớp)", f"h = {f(S.t2, 0)}", S.t2 > 250, kq(ma, "can_hai_lop"), "§11.7.2.3 (174)")
        if not cd:
            B.tieu_de("Vách không cần đai: bỏ qua bước 5–8")
            return
    dmin = 12.7 if S.db > 32.3 + 0.05 else 9.5
    B.nhan("Đường kính đai", f"dw ≥ {'No. 13 = 12,7' if dmin > 10 else 'No. 10 = 9,5'} mm (dw ≥ dmin − 0,35 với thép VN)",
           f"{f(S.dw, 0)} ≥ {f(dmin, 1)}", S.dw >= dmin - 0.35, kq(ma, "KT_dw"), "§25.7.2.2 (501)")
    smax = min(16 * S.db, 48 * S.dw, min(S.t3, S.t2))
    B.buoc("s<sub>đai,max</sub>", "min(16·db; 48·dw; cạnh nhỏ)", f"min({f(16 * S.db, 0)}; {f(48 * S.dw, 0)}; {f(min(S.t3, S.t2), 0)})", smax, "mm", 0,
           kq(ma, "s_dai_max_mm"), "§25.7.2.1(b) (501)")
    B.nhan("s ≤ s<sub>đai,max</sub>", "", f"{f(S.s, 0)} ≤ {f(smax, 0)}", S.s <= smax + 1e-6, kq(ma, "KT_s_dai"), "§25.7.2.1(b) (501)")
    kd = S.s - S.dw
    B.buoc("Khe hở giữa hai đai", "s − dw", f"{f(S.s, 0)} − {f(S.dw, 0)}", kd, "mm", 1, kq(ma, "khe_dai_mm"), "§25.7.2.1(a) (501)")
    B.nhan("Khe hở đai ≥ 4/3·d<sub>agg</sub>", "", f"{f(kd, 1)} ≥ {f(4 / 3 * dagg, 2)}", kd >= 4 / 3 * dagg - 1e-6, kq(ma, "KT_khe_dai"), "§25.7.2.1(a) (501)")
    if S.tron:
        B.nhan("Cần đai giữ từng thanh", "đai tròn giữ mọi thanh trên vòng", "", False, kq(ma, "can_dai_moi_thanh"), "§25.7.2.3 (501)")
    else:
        kmax = max(S.b3, S.b2) - S.db
        B.nhan("Cần đai giữ từng thanh", "khe hở giữa hai thanh liền nhau trên một cạnh > 150 mm",
               f"max({f(S.b3, 2)}; {f(S.b2, 2)}) − {f(S.db, 0)} = {f(kmax, 2)}", kmax > 150, kq(ma, "can_dai_moi_thanh"), "§25.7.2.3 (501)")
        for truc, n, b, nh, mt in (("2", S.n2, S.b2, S.nh2, "cạnh song song trục 3 (n2 thanh, nhánh song song trục 2 giữ)"),
                                   ("3", S.n3, S.b3, S.nh3, "cạnh song song trục 2 (n3 thanh, nhánh song song trục 3 giữ)")):
            g = b - S.db
            nyc = n if g > 150 else (n + 2) // 2
            B.buoc(f"Thanh cần giữ ({truc})", "khe hở > 150: mọi thanh; còn lại: thanh góc và cách một thanh = ⌊(n + 2)/2⌋",
                   f"{mt}: n = {n}, khe hở = {f(g, 1)}", nyc, "thanh", 0, kq(ma, f"n_giu_yc_{truc}"), "§25.7.2.3(a), (b) (501)")
            B.nhan(f"Số nhánh đai đủ ({truc})", "số nhánh ≥ số thanh cần giữ", f"{nh} ≥ {nyc}", nh >= nyc, kq(ma, f"KT_giu_thanh_{truc}"),
                   "§25.7.2.3 (501)")


def ck01():
    ma = "CK01"
    S = Cot(30, 420, 420, 40, 25, 10, 300, t3=500, t2=500, n3=4, n2=4, nh2=2, nh3=2)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    FS1, _ = phan_tia(B, S, ma, "U1", 2500e3, 250e6, 0.0, Po)
    B.buoc("FS U1", "FS<sub>mặt</sub> < φPn,max/Pu: không chặn", "", FS1, "", 4, kq(ma, "U1.FS"))
    FS2, FSm2 = phan_tia(B, S, ma, "U2", 5500e3, 20e6, 10e6, Po)
    B.buoc("FS U2", "chặn ở φPn,max/Pu", f"{f(0.52 * Po / 1e3, 2)}/5 500", FS2, "", 4, kq(ma, "U2.FS"))
    B.nhan("Chặn trần U2", "FS<sub>mặt</sub> > φPn,max/Pu", f"{f(FSm2, 4)} > {f(0.52 * Po / 5500e3, 4)}", FSm2 > 0.52 * Po / 5500e3,
           kq(ma, "U2.chan_tran"), "Bảng 22.4.2.1 (402)")
    phan_do_manh(B, S, ma, "U1", 2500e3, (250e6, -150e6), (0.0, 0.0), 3000, 0.6)
    phan_cat(B, S, ma, "U1", 2500e3, 150e3, 0.0, 0.0)
    phan_do_manh(B, S, ma, "U2", 5500e3, (20e6, -20e6), (10e6, -10e6), 3000, 0.6)
    phan_cat(B, S, ma, "U2", 5500e3, 10e3, 10e3, 0.0)
    phan_cau_tao(B, S, ma)
    dv = dau_vao([("Tiết diện", "500 × 500 mm"), ("Vật liệu", "f'c 30, fy = fyt = 420 MPa"), ("Thép", "12Ø25 (4 × 4 thanh)"),
                  ("Đai", "Ø10 a300, 2 nhánh mỗi phương"), ("Lớp bảo vệ", "40 mm tới đai"),
                  ("U1", "P −2 500/−2 480 kN; M3 250/−150; M2 0; V2 150 kN"), ("U2", "P −5 500/−5 480 kN; M3 20/−20; M2 10/−10 kN·m"),
                  ("Độ mảnh", "lu 3 000 mm, β<sub>dns</sub> 0,6")])
    return "CK01 — Cột vuông, nén uốn một phương, chặn trần φPn,max", dv, B.html()


def ck02():
    ma = "CK02"
    S = Cot(28, 420, 420, 40, 22, 10, 200, t3=700, t2=300, n3=5, n2=2, nh2=2, nh3=3)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    FS, _ = phan_tia(B, S, ma, "U1", 1500e3, 200e6, 60e6, Po)
    B.buoc("FS U1", "min(FS<sub>mặt</sub>; φPn,max/Pu)", "", FS, "", 4, kq(ma, "U1.FS"))
    phan_do_manh(B, S, ma, "U1", 1500e3, (200e6, -150e6), (60e6, -40e6), 3000, 0.6)
    phan_cat(B, S, ma, "U1", 1500e3, 230e3, 200e3, 0.0)
    phan_cau_tao(B, S, ma)
    dv = dau_vao([("Tiết diện", "t3 × t2 = 700 × 300 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép", "10Ø22 (5 thanh mỗi cạnh dài)"),
                  ("Đai", "Ø10 a200; 2 nhánh chịu V2, 3 nhánh chịu V3"), ("U1", "P −1 500/−1 480 kN; M3 200/−150; M2 60/−40 kN·m; V2 230, V3 200 kN"),
                  ("Độ mảnh", "lu 3 000 mm")])
    return "CK02 — Cột dẹt, nén uốn hai phương, cắt hai phương", dv, B.html()


def ck03():
    ma = "CK03"
    S = Cot(35, 420, 420, 40, 20, 10, 250, t3=400, t2=400, n3=3, n2=3, nh2=2, nh3=2)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    dm = phan_do_manh(B, S, ma, "U1", 1800e3, (60e6, 40e6), (10e6, 5e6), 6000, 0.6)
    B.tieu_de("L14-A: hai lần kiểm, lần 1 (Mc,min phương 3; Mc phương 2), lần 2 (Mc phương 3; Mc,min phương 2); FS lấy nhỏ hơn")
    FS1, _ = phan_tia(B, S, ma, "U1", 1800e3, dm["3"][2], dm["2"][1], Po, " lần 1")
    B.buoc("FS lần 1", "", "", FS1, "", 4, kq(ma, "U1.FS_kiem1"))
    FS2, _ = phan_tia(B, S, ma, "U1", 1800e3, dm["3"][1], dm["2"][2], Po)
    B.buoc("FS lần 2", "", "", FS2, "", 4, kq(ma, "U1.FS_kiem2"))
    B.buoc("FS U1", "min(lần 1; lần 2)", f"min({f(FS1, 4)}; {f(FS2, 4)})", min(FS1, FS2), "", 4, kq(ma, "U1.FS"))
    phan_cat(B, S, ma, "U1", 1800e3, 20e3, 5e3, 0.0)
    phan_cau_tao(B, S, ma)
    dv = dau_vao([("Tiết diện", "400 × 400 mm"), ("Vật liệu", "f'c 35, fy = fyt = 420 MPa"), ("Thép", "8Ø20 (3 × 3 thanh)"),
                  ("Đai", "Ø10 a250, 2 nhánh"), ("U1", "P −1 800/−1 790 kN; M3 60/40; M2 10/5 kN·m (cùng dấu: cong một chiều)"),
                  ("Độ mảnh", "lu 6 000 mm, k = 1, β<sub>dns</sub> 0,6")])
    return "CK03 — Cột mảnh, M2,min, hai lần kiểm L14-A", dv, B.html()


def ck04():
    ma = "CK04"
    S = Cot(28, 420, 420, 40, 20, 10, 200, t3=600, t2=400, n3=4, n2=3, nh2=2, nh3=3)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    FS, _ = phan_tia(B, S, ma, "U1", -400e3, 150e6, 20e6, Po)
    B.buoc("FS U1", "Pu < 0: không chặn trần", "", FS, "", 4, kq(ma, "U1.FS"))
    phan_do_manh(B, S, ma, "U1", -400e3, (150e6, -120e6), (20e6, -10e6), 3600, 0.6)
    phan_cat(B, S, ma, "U1", -400e3, 200e3, 30e3, 5e6)
    phan_cau_tao(B, S, ma)
    dv = dau_vao([("Tiết diện", "t3 × t2 = 600 × 400 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép", "10Ø20 (4 thanh cạnh dài, 3 cạnh ngắn)"),
                  ("Đai", "Ø10 a200; 2 nhánh V2, 3 nhánh V3"), ("U1", "P +400/+390 kN (kéo); M3 150/−120; M2 20/−10 kN·m; V2 200, V3 30 kN; T 5 kN·m"),
                  ("Độ mảnh", "lu 3 600 mm")])
    return "CK04 — Cột chịu kéo lệch tâm hai phương", dv, B.html()


def ck05():
    ma = "CK05"
    S = Cot(30, 420, 420, 40, 22, 10, 250, D=600, n=10)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    FS, _ = phan_tia(B, S, ma, "U1", 2500e3, 250e6, 180e6, Po)
    B.buoc("FS U1", "min(FS<sub>mặt</sub>; φPn,max/Pu)", "", FS, "", 4, kq(ma, "U1.FS"))
    phan_do_manh(B, S, ma, "U1", 2500e3, (250e6, -200e6), (180e6, -150e6), 3500, 0.6)
    phan_cat(B, S, ma, "U1", 2500e3, 150e3, 110e3, 0.0)
    phan_cau_tao(B, S, ma)
    dv = dau_vao([("Tiết diện", "tròn D600"), ("Vật liệu", "f'c 30, fy = fyt = 420 MPa"), ("Thép", "10Ø22 chia đều"),
                  ("Đai", "Ø10 a250, đai tròn"), ("U1", "P −2 500/−2 490 kN; M3 250/−200; M2 180/−150 kN·m; V2 150, V3 110 kN"),
                  ("Độ mảnh", "lu 3 500 mm")])
    return "CK05 — Cột tròn, nén uốn hai phương", dv, B.html()


def ck06():
    ma = "CK06"
    S = Cot(28, 420, 420, 40, 22, 10, 250, t3=600, t2=400, n3=4, n2=3, nh2=2, nh3=3)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    FS1, _ = phan_tia(B, S, ma, "U1", 0.0, 200e6, 0.0, Po)
    B.buoc("FS U1", "Pu = 0: ω = 0, FS = φMn3/Mu3", "", FS1, "", 4, kq(ma, "U1.FS"))
    phan_dung_tam(B, S, ma, "U2", 3000e3, Po)
    phan_dung_tam(B, S, ma, "U3", -500e3, Po)
    phan_do_manh(B, S, ma, "U1", 0.0, (200e6, -150e6), (0.0, 0.0), 3000, 0.6)
    phan_do_manh(B, S, ma, "U2", 3000e3, (0.0, 0.0), (0.0, 0.0), 3000, 0.6)
    phan_do_manh(B, S, ma, "U3", -500e3, (0.0, 0.0), (0.0, 0.0), 3000, 0.6)
    phan_cat(B, S, ma, "U1", 0.0, 100e3, 0.0, 0.0)
    phan_cat(B, S, ma, "U2", 3000e3, 0.0, 0.0, 0.0)
    phan_cat(B, S, ma, "U3", -500e3, 0.0, 0.0, 0.0)
    phan_cau_tao(B, S, ma)
    dv = dau_vao([("Tiết diện", "t3 × t2 = 600 × 400 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép", "10Ø22 (4 thanh cạnh dài, 3 cạnh ngắn)"),
                  ("Đai", "Ø10 a250; 2 nhánh V2, 3 nhánh V3"), ("U1", "P 0; M3 200/−150 kN·m; V2 100 kN"), ("U2", "P −3 000/−2 990 kN, M = 0"),
                  ("U3", "P +500/+490 kN (kéo), M = 0"), ("Độ mảnh", "lu 3 000 mm")])
    return "CK06 — Uốn thuần N = 0, nén đúng tâm, kéo đúng tâm", dv, B.html()


def ck07():
    ma = "CK07"
    S = Cot(32, 420, 420, 40, 22, 10, 250, t3=500, t2=500, n3=3, n2=3, nh2=2, nh3=2)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    FS, _ = phan_tia(B, S, ma, "U1", 2000e3, 150e6, 150e6, Po)
    B.buoc("FS U1", "min(FS<sub>mặt</sub>; φPn,max/Pu)", "", FS, "", 4, kq(ma, "U1.FS"))
    phan_do_manh(B, S, ma, "U1", 2000e3, (150e6, -120e6), (150e6, -120e6), 3200, 0.6)
    phan_cat(B, S, ma, "U1", 2000e3, 90e3, 90e3, 0.0)
    phan_cau_tao(B, S, ma)
    dv = dau_vao([("Tiết diện", "500 × 500 mm"), ("Vật liệu", "f'c 32, fy = fyt = 420 MPa"), ("Thép", "8Ø22 (3 × 3 thanh)"),
                  ("Đai", "Ø10 a250, 2 nhánh"), ("U1", "P −2 000/−1 990 kN; M3 150/−120; M2 150/−120 kN·m; V2 = V3 = 90 kN"),
                  ("Độ mảnh", "lu 3 200 mm")])
    return "CK07 — Ca chuẩn: cột vuông, mô men hai phương 45°", dv, B.html()


def ck08():
    ma = "CK08"
    S = Cot(28, 420, 420, 40, 16, 10, 200, t3=700, t2=200, n3=6, n2=2, nh2=2, nh3=4)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    dm = phan_do_manh(B, S, ma, "U1", 800e3, (150e6, -100e6), (30e6, -20e6), 3000, 0.6)
    B.tieu_de("L14-A: phương 3 bỏ qua độ mảnh (Mc,min = |M2|); phương 2 có δ = 1 và |M2| > M2,min nên hai lần kiểm trùng nhau")
    FS, _ = phan_tia(B, S, ma, "U1", 800e3, dm["3"][1], max(dm["2"][1], dm["2"][2]), Po)
    B.buoc("FS U1", "min(FS<sub>mặt</sub>; φPn,max/Pu)", "", FS, "", 4, kq(ma, "U1.FS"))
    B.buoc("FS lần 1 = lần 2", "", "", FS, "", 4, kq(ma, "U1.FS_kiem2"))
    B.buoc("FS lần 1", "", "", FS, "", 4, kq(ma, "U1.FS_kiem1"))
    phan_cat(B, S, ma, "U1", 800e3, 120e3, 30e3, 0.0)
    phan_cau_tao(B, S, ma)
    dv = dau_vao([("Tiết diện", "t3 × t2 = 700 × 200 mm"), ("Vật liệu", "f'c 28, fy = fyt = 420 MPa"), ("Thép", "12Ø16 (6 thanh mỗi cạnh dài)"),
                  ("Đai", "Ø10 a200; 2 nhánh V2, 4 nhánh V3"), ("U1", "P −800/−790 kN; M3 150/−100; M2 30/−20 kN·m; V2 120, V3 30 kN"),
                  ("Độ mảnh", "lu 3 000 mm, β<sub>dns</sub> 0,6")])
    return "CK08 — Cột dẹt 700 × 200, mô men chủ yếu cạnh dài", dv, B.html()


def ck09():
    ma = "CK09"
    S = Cot(30, 420, 420, 40, 16, 8, 300, t3=600, t2=300, n3=3, n2=2, nh2=2, nh3=2)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    dm = phan_do_manh(B, S, ma, "U1", 1900e3, (40e6, -30e6), (20e6, -15e6), 6000, 0.6)
    B.buoc("FS U1", "phương 2 mất ổn định: FS = 0 (C01_ACI_02 bước 12)", "", 0.0 if dm["2"][3] == float("inf") else -1.0, "", 4, kq(ma, "U1.FS"))
    B.nhan("Chặn trần U1", "mất ổn định: không xét", "", False, kq(ma, "U1.chan_tran"))
    phan_cat(B, S, ma, "U1", 1900e3, 20e3, 10e3, 0.0)
    dm2 = phan_do_manh(B, S, ma, "U2", -1100e3, (20e6, -15e6), (5e6, -5e6), 6000, 0.6)
    B.tieu_de("U2 chịu kéo: δ = 1, không xét M2,min nên hai lần kiểm L14-A trùng nhau")
    FS, _ = phan_tia(B, S, ma, "U2", -1100e3, dm2["3"][1], dm2["2"][1], Po)
    B.buoc("FS U2", "Pu < 0: không chặn trần", "", FS, "", 4, kq(ma, "U2.FS"))
    B.buoc("FS lần 1 = lần 2", "", "", FS, "", 4, kq(ma, "U2.FS_kiem2"))
    B.buoc("FS lần 1", "", "", FS, "", 4, kq(ma, "U2.FS_kiem1"))
    phan_cat(B, S, ma, "U2", -1100e3, 50e3, 420e3, 0.0)
    phan_cau_tao(B, S, ma)
    dv = dau_vao([("Tiết diện", "t3 × t2 = 600 × 300 mm"), ("Vật liệu", "f'c 30, fy = fyt = 420 MPa"), ("Thép", "6Ø16 (3 thanh mỗi cạnh dài)"),
                  ("Đai", "Ø8 a300; 2 nhánh mỗi phương"), ("U1", "P −1 900/−1 890 kN; M3 40/−30; M2 20/−15 kN·m; V2 20, V3 10 kN"),
                  ("U2", "P +1 100/+1 090 kN (kéo); M3 20/−15; M2 5/−5 kN·m; V2 50, V3 420 kN"), ("Độ mảnh", "lu 6 000 mm, β<sub>dns</sub> 0,6")])
    return "CK09 — Mất ổn định, cắt và cấu tạo không đạt", dv, B.html()


def ck10():
    ma = "CK10"
    S = Cot(30, 700, 700, 15, 32, 10, 35, t3=1500, t2=300, n3=4, n2=2, nh2=2, nh3=2, vach=True)
    B = Bang(ma)
    Po = phan_vat_lieu(B, S, ma)
    dm = phan_do_manh(B, S, ma, "U1", 2000e3, (800e6, -600e6), (20e6, -10e6), 3400, 0.6, khung="lech")
    B.tieu_de("L14-A: lần 1 (Mc,min phương 3 = |M2| vì bỏ qua độ mảnh; Mc phương 2), lần 2 (Mc phương 3; Mc,min phương 2)")
    FS1, _ = phan_tia(B, S, ma, "U1", 2000e3, dm["3"][2], dm["2"][1], Po, " lần 1")
    B.buoc("FS lần 1", "", "", FS1, "", 4, kq(ma, "U1.FS_kiem1"))
    FS2, _ = phan_tia(B, S, ma, "U1", 2000e3, dm["3"][1], dm["2"][2], Po)
    B.buoc("FS lần 2", "", "", FS2, "", 4, kq(ma, "U1.FS_kiem2"))
    B.buoc("FS U1", "min(lần 1; lần 2)", f"min({f(FS1, 4)}; {f(FS2, 4)})", min(FS1, FS2), "", 4, kq(ma, "U1.FS"))
    phan_cat(B, S, ma, "U1", 2000e3, 300e3, 50e3, 0.0)
    phan_cau_tao(B, S, ma, khung="lech", pdelta="khong")
    dv = dau_vao([("Tiết diện", "vách t3 × t2 = 1 500 × 300 mm"), ("Vật liệu", "f'c 30, fy = fyt = 700 MPa"), ("Thép", "8Ø32 (4 thanh mỗi mặt)"),
                  ("Đai", "Ø10 a35; 2 nhánh mỗi phương"), ("Lớp bảo vệ", "15 mm"), ("U1", "P −2 000/−1 980 kN; M3 800/−600; M2 20/−10 kN·m; V2 300, V3 50 kN"),
                  ("Tham số", "khung lệch, ETABS không chạy P-Δ; lu 3 400 mm")])
    return "CK10 — Vách: fy > 690, vượt phạm vi, cấu tạo vách không đạt", dv, B.html()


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
table.nho th, table.nho td {font-size: 7.5pt; text-align: right; padding: 1pt 2pt;}
.ghi {font-style: italic; color: #444;}
"""


def main():
    phan = [ck01(), ck02(), ck03(), ck04(), ck05(), ck06(), ck07(), ck08(), ck09(), ck10()]
    lech = ", ".join(sorted(set(DEM["ds_lech"]))) or "không có"
    dau = f"""
<h1>C01 Cột BTCT ACI 318M-19 — Tính tay tự kiểm 10 ca kiểm nháp</h1>
<p>Repo CC1_StructuralAutomations · D-05 · sinh bằng <i>tools/aci/tinh_tay_c01_pdf.py</i> · 18/12/2026 · Người lập: Đức</p>
<p><b>Mục đích.</b> Trình bày lại phép tính tay độc lập (viết lại công thức, không gọi chương trình <i>tools/aci/c01_ref.py</i>)
để đối chiếu giá trị mong đợi trong các ca kiểm nháp <i>tests/cases/ACI/C01/CK01…CK10</i>.</p>
<p><b>Cách tính tay khác chương trình.</b> Tọa độ thanh dựng lại từ đầu vào. Vùng nén bê tông tính theo hình học: tam giác, hình thang
hoặc ngũ giác (chữ nhật trừ tam giác) với tiết diện chữ nhật, viên phân hình tròn đúng với tiết diện tròn. Chương trình cắt đa giác bằng nửa mặt phẳng
và tính theo công thức shoelace, hình tròn thay bằng đa giác 72 cạnh cùng diện tích. Nghiệm θ, c của tia tải là bài toán lặp: bản tính tay thử dần
bằng chia đôi riêng, rồi trình bày đầy đủ phép tính tại nghiệm và kiểm lại hai điều kiện (hướng mô men bằng β, điểm nằm trên tia góc ω).</p>
<p><b>Đơn vị.</b> N, mm, MPa theo ACI 318M-19 bản hệ SI; lực đổi ra kN, mô men ra kN·m. Nén dương. Số trang trong cột "Điều khoản" là trang file PDF
<i>ACI-318M-19-Metric.pdf</i>. Số bước theo <i>docs/tinh-toan/ACI/C01_ACI_01…04</i>. Phương án lựa chọn: cột "Chọn" của <i>C01_ACI_00_TongQuan.md</i>
(L5-A trừ 0,85f'c ở thanh trong khối nén, L6-A, L12-A, L13-A, L14-A, L16-A, L17-A, L18-A, L19-C).</p>
<p><b>Cột "Ca kiểm".</b> Giá trị mong đợi ghi trong file JSON; "Khớp" khi lệch không quá 0,2 %. Tổng: {DEM['khop']} phép so khớp, {DEM['lech']} lệch (ca có lệch: {lech}).</p>
<p class="ghi">Lưu ý: tài liệu này do chính người lập ca kiểm tự kiểm, không thay phần tính tay của người kiểm khác theo QD03.
Ca kiểm vẫn là bản nháp cho tới khi Nhân chốt G0 cho D-05. Thép Việt Nam Ø: đường kính danh nghĩa; λ = 1 (bê tông thường).</p>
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
        tw.append((32, p.rect.height - 16), f"C01 ACI — Tính tay tự kiểm CK01…CK10 · ACI 318M-19 · Trang {i + 1}/{len(doc)}",
                  font=font, fontsize=7.5)
        tw.write_text(p, color=(0.35, 0.35, 0.35))
    doc.set_metadata({"title": "C01 ACI — Tính tay tự kiểm ca kiểm nháp", "author": "Đức"})
    doc.subset_fonts()
    doc.save(str(RA), garbage=4, deflate=True)
    doc.close()
    print(f"{RA} · {DEM['khop']} khớp, {DEM['lech']} lệch ({lech})")


main()
