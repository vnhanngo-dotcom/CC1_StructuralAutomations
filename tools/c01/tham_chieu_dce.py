r"""Mô hình tham chiếu "giống DCE" cho cột, vách, và đối chiếu với số đã lưu trong file DCE.

Chạy tại thư mục gốc dự án (chỉ dùng thư viện chuẩn của Python):
  python -I tools/c01/tham_chieu_dce.py <file DCE cột vách .xlsm> --ban goc
  python -I tools/c01/tham_chieu_dce.py <file dự án .xlsm> --ban duan

--ban goc : bản "08. DCE_ColumnWall_2020" (Rsc = 435; cắt phương chính của vách không chặn hệ số đai)
--ban duan: bản đã dùng cho dự án (Rsc = 400; cắt phương chính của vách chặn hệ số đai 0,75)

Chỉ đọc file, không mở Excel, không chạy macro hay add-in.
Đây là mô hình suy từ kết quả của DCE, KHÔNG phải mã của DCE và KHÔNG dùng để thiết kế:
có những chỗ cố ý làm theo DCE dù khác TCVN 5574:2018
(xem docs/tinh-toan/TCVN/C01_TCVN_00_GiongDCE.md).
"""
import argparse
import math
import re
import subprocess
import sys
from pathlib import Path

ES = 2.0e5          # MPa
RS = 435.0          # MPa, CB500
PHI_L = 2.0         # DCE dùng hằng số
GAMMA_B = 0.85      # DCE nhân vào Rb khi tính nén uốn
BETONG = {"B225": (13.0, 1.00, 29000.0), "B30": (17.0, 1.15, 32500.0)}  # Rb, Rbt, Eb theo bảng của DCE


# ---------- đọc file ----------
def doc_sheet(xlsm, sheet):
    tool = Path(__file__).resolve().parents[1] / "d01" / "xl_dump.py"
    r = subprocess.run([sys.executable, "-I", str(tool), xlsm, sheet, "1", "5000"],
                       capture_output=True, text=True, encoding="utf-8")
    rows = {}
    for line in r.stdout.splitlines():
        p = line.split("\t")
        m = re.match(r"([A-Z]+)(\d+)$", p[0])
        if m and len(p) > 1:
            rows.setdefault(int(m.group(2)), {})[m.group(1)] = p[1].strip("'")
    return rows


# ---------- bố trí thép ----------
def chia_deu(a, b, n):
    return [a] if n == 1 else [a + (b - a) * i / (n - 1) for i in range(n)]


def thep_cot(cx, cy, nx, ny, d, cbv):
    """Thép đều chu vi; trục x theo cạnh cx, trục y theo cạnh cy."""
    a = cbv + d / 2
    xs, ys = chia_deu(-(cx / 2 - a), cx / 2 - a, nx), chia_deu(-(cy / 2 - a), cy / 2 - a, ny)
    return [(x, y) for x in xs for y in (ys[0], ys[-1])] + [(x, y) for y in ys[1:-1] for x in (xs[0], xs[-1])]


def thep_vach(t, lw, lb, n_bien, n_giua, d, cbv):
    """Hai lớp theo bề dày; n_bien thanh mỗi mặt trong vùng biên dài lb, n_giua thanh mỗi mặt ở giữa."""
    x = t / 2 - cbv - d / 2
    ngoai, trong = lw / 2 - cbv - d / 2, lw / 2 - lb + d / 2
    bien = chia_deu(trong, ngoai, n_bien)
    giua = chia_deu(-trong, trong, n_giua + 2)[1:-1]
    ys = [-v for v in bien] + giua + bien
    return [(sx * x, y) for sx in (1, -1) for y in ys]


# ---------- độ lệch tâm, uốn dọc ----------
def uon_doc(cx, cy, H, psi, N, M33, M22, bars, d, Eb):
    """cx đi với M22, cy đi với M33. N (kN) nén dương, M (kN.m), H, cạnh (mm)."""
    Ab, L0, ra = math.pi * d * d / 4, psi * H, []
    for canh, rong, M, truc in ((cx, cy, M22, 0), (cy, cx, M33, 1)):
        e0 = max(H / 600, canh / 30, abs(M) / N * 1e3, 10.0)
        I = rong * canh ** 3 / 12
        Is = sum(Ab * b[truc] ** 2 for b in bars) + len(bars) * math.pi * d ** 4 / 64
        de = min(max(e0 / canh, 0.15), 1.5)
        D = 0.15 / (PHI_L * (0.3 + de)) * Eb * I + 0.7 * ES * Is
        Ncr = math.pi ** 2 * D / L0 ** 2 / 1e3
        if L0 / (0.288 * canh) < 14:
            eta = 1.0
        else:
            eta = 1 / (1 - N / Ncr) if N < Ncr else math.inf
        ra.append((e0, Ncr, eta))
    (e0x, Ncrx, ex), (e0y, Ncry, ey) = ra
    M33t, M22t = N * ey * e0y / 1e3, N * ex * e0x / 1e3
    return e0x, e0y, Ncrx, Ncry, M33t, M22t


# ---------- tiết diện theo cách DCE khi không cho trục trung hòa nghiêng tự do ----------
def kha_nang(cx, cy, bars, Ab, Rb, Rsc, beta, c):
    """Trả (N, M chiếu lên hướng beta). Pháp tuyến vùng nén = (M22, M33)/M; c: chiều cao vùng nén tới trục trung hòa."""
    nx, ny = math.sin(beta), math.cos(beta)          # beta = atan(M22 / M33)
    top = cx / 2 * abs(nx) + cy / 2 * abs(ny)
    goc = [(cx / 2, -cy / 2), (cx / 2, cy / 2), (-cx / 2, cy / 2), (-cx / 2, -cy / 2)]
    lim = top - min(0.8 * c, 2 * top)
    P = []
    for i in range(4):
        p, q = goc[i], goc[(i + 1) % 4]
        fp, fq = nx * p[0] + ny * p[1] - lim, nx * q[0] + ny * q[1] - lim
        if fp >= 0:
            P.append(p)
        if fp * fq < 0:
            t = fp / (fp - fq)
            P.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    A = sx = sy = 0.0
    for i in range(len(P)):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]
        cr = x0 * y1 - x1 * y0
        A += cr
        sx += (x0 + x1) * cr
        sy += (y0 + y1) * cr
    N = M = 0.0
    if len(P) > 2 and abs(A) > 1e-9:
        F = Rb * abs(A) / 2
        N, M = F, F * (nx * sx / (3 * A) + ny * sy / (3 * A))
    for x, y in bars:
        u = nx * x + ny * y
        sau = top - u
        s = max(-RS, min(Rsc, 0.0035 * (1 - sau / c) * ES))
        if sau <= 0.8 * c:
            s -= Rb
        N += s * Ab
        M += s * Ab * u
    return N / 1e3, M / 1e6


def fs_nen_uon(cx, cy, bars, d, Rb, Rsc, N, M33t, M22t):
    """FS = OB/OA: kéo tia (N, M gộp) đến đường tương tác."""
    Ab, M = math.pi * d * d / 4, math.hypot(M33t, M22t)
    beta = math.atan2(M22t, M33t)
    lo, hi = 0.05, 1e7
    for _ in range(60):
        c = math.sqrt(lo * hi)
        n, m = kha_nang(cx, cy, bars, Ab, Rb, Rsc, beta, c)
        if n * M - m * N < 0:
            lo = c
        else:
            hi = c
    return kha_nang(cx, cy, bars, Ab, Rb, Rsc, beta, lo)[0] / N


# ---------- lực cắt ----------
def doc_dai(s):
    m = re.match(r"[TR](\d+)-(\d+)(?:/(\d+))?", s)
    return int(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))


def rsw(d):
    return 170.0 if d <= 8 else 280.0


def kha_nang_cat(b, h, cbv, d_dai_ngoai, N, a, As, Rb, Rbt, Eb, lop_dai, chan):
    """lop_dai: [(d, so_nhanh, buoc)]; chan: giá trị nhỏ nhất của a/h0 áp cho phần đai khi a < h0."""
    h0 = h - cbv - d_dai_ngoai / 2
    qsw = sum(rsw(d) * n * math.pi * d * d / 4 / s for d, n, s in lop_dai)
    if qsw < 0.25 * Rbt * b:
        qsw = 0.0
    goc = 0.5 * Rbt * b * h0
    if a >= 2.5 * h0:
        kb, ks = 1.0, 1.0
    elif a >= h0:
        kb, ks = 2.5 * h0 / a, 1.0
    else:
        kb, ks = (2.5 * h0 / a if a > 0 else 5.0), max(a / h0, chan)
    qb = min(max(goc * kb, goc), 5 * goc)
    sig = abs(N) * 1e3 / (b * h - As + ES / Eb * As)
    if sig <= 0.25 * Rb:
        phi_n = 1 + sig / Rb
    elif sig <= 0.75 * Rb:
        phi_n = 1.25
    else:
        phi_n = max(0.0, 5 * (1 - sig / Rb))
    qb = min(max(qb * phi_n, goc), 5 * goc)
    return (qb + ks * qsw * h0) / 1e3


# ---------- đối chiếu ----------
class Dem:
    def __init__(self, ten):
        self.ten, self.n, self.khop, self.max = ten, 0, 0, 0.0

    def them(self, tinh, dce, dung_sai):
        lech = abs(tinh / dce - 1)
        self.n += 1
        self.khop += lech <= dung_sai
        self.max = max(self.max, lech)

    def in_ra(self):
        if self.n:
            print(f"  {self.ten:<38}{self.khop:>4}/{self.n:<4} lệch lớn nhất {self.max * 100:.3g} %")
        return self.n - self.khop


def doi_chieu_cot_tm(rows, Rsc):
    """Sheet "TM Column" (bản gốc)."""
    a, b, c = Dem("Cột: e0, Ncr, M tính"), Dem("Cột: FS nén uốn"), Dem("Cột: [Q] hai phương")
    for r, v in sorted(rows.items()):
        if r < 13 or "Z" not in v:
            continue
        f = lambda k: float(v[k])
        cx, cy, H, d = f("D"), f("E"), f("F"), f("G")
        Rb, Rbt, Eb = BETONG[v["L"]]
        bars = thep_cot(cx, cy, int(f("H")), int(f("I")), d, 30)
        e0x, e0y, Nx, Ny, M33t, M22t = uon_doc(cx, cy, H, 0.8, f("O"), f("P"), f("Q"), bars, d, Eb)
        for t, k in ((e0x, "R"), (e0y, "S"), (Nx, "T"), (Ny, "U"), (math.hypot(M33t, M22t), "Y")):
            a.them(t, f(k), 1e-9)
        b.them(fs_nen_uon(cx, cy, bars, d, Rb * GAMMA_B, Rsc, f("O"), M33t, M22t), f("Z"), 0.03)
        ds, s1, s2 = doc_dai(v["AA"])
        As = f("K") * cx * cy
        # phương 2: cao tiết diện = cạnh Y, bước dày; phương 3: cao = cạnh X, bước thưa
        for rong, cao, s, kn, ka, kq in ((cx, cy, s1, "AE", "AF", "AG"), (cy, cx, s2, "AJ", "AK", "AL")):
            c.them(kha_nang_cat(rong, cao, 30, ds, f(kn), f(ka), As, Rb, Rbt, Eb, [(ds, 2, s)], 0.0), f(kq), 1e-4)
    return [a, b, c]


def doi_chieu_cot_duan(rows, Rsc):
    """Sheet "ColumnDesign" có giá trị nén uốn (file dự án)."""
    a, b = Dem("Sheet cột: Ncr, M tính"), Dem("Sheet cột: FS nén uốn")
    for r, v in sorted(rows.items()):
        try:
            f = lambda k: float(v[k])
            cx, cy, H, psi, cbv, d = f("D"), f("E"), f("F"), f("G"), f("H"), f("I")
            nx, ny, Rb, Eb, N, M33, M22 = int(f("J")), int(f("K")), f("O"), f("P"), f("AQ"), f("AR"), f("AS")
            fs, Nx, Ny, Md = f("BB"), f("AV"), f("AW"), f("BA")
        except (KeyError, ValueError):
            continue
        if r < 3 or N <= 0 or cy <= 0:
            continue
        bars = thep_cot(cx, cy, nx, ny, d, cbv)
        _, _, tx, ty, M33t, M22t = uon_doc(cx, cy, H, psi, N, M33, M22, bars, d, Eb)
        for t, dce in ((tx, Nx), (ty, Ny), (math.hypot(M33t, M22t), Md)):
            a.them(t, dce, 1e-9)
        b.them(fs_nen_uon(cx, cy, bars, d, Rb * GAMMA_B, Rsc, N, M33t, M22t), fs, 0.03)
    return [a, b]


def doi_chieu_vach_tm(rows, Rsc):
    """Sheet "TM Wall": nén uốn."""
    a, b = Dem("Vách: e0, Ncr, M tính"), Dem("Vách: FS nén uốn")
    for r, v in sorted(rows.items()):
        if r < 13 or "AE" not in v:
            continue
        f = lambda k: float(v[k])
        t, lw, H, lb, d = f("D"), f("E"), f("F"), f("G"), f("H")
        Rb, _, Eb = BETONG[v["Q"]]
        bars = thep_vach(t, lw, lb, int(f("I")), int(f("M")), d, 30)
        assert len(bars) == int(f("O")), f"hàng {r}: số thanh khác bảng"
        e0x, e0y, Nx, Ny, M33t, M22t = uon_doc(t, lw, H, 0.8, f("T"), f("U"), f("V"), bars, d, Eb)
        for tinh, k in ((e0x, "W"), (e0y, "X"), (Nx, "Y"), (Ny, "Z"), (math.hypot(M33t, M22t), "AD")):
            a.them(tinh, f(k), 1e-9)
        b.them(fs_nen_uon(t, lw, bars, d, Rb * GAMMA_B, Rsc, f("T"), M33t, M22t), f("AE"), 0.03)
    return [a, b]


def doi_chieu_vach_cat(rows, cot, chan_chinh):
    """Cắt vách. cot: tên cột của (đai vòng, đai biên, đai móc, số nhánh móc, N1, a1, Q1, N2, a2, Q2, hàm lượng, bê tông, t, lw)."""
    a, b = Dem("Vách: [Q] phương chính"), Dem("Vách: [Q] phương phụ")
    first = 13 if cot[0] == "AF" else 3
    for r, v in sorted(rows.items()):
        if r < first:
            continue
        try:
            sv, sb, sc, nc, n1, a1, q1, n2, a2, q2, mu, bt, kt, klw = (v[k] for k in cot)
            t, lw = float(kt), float(klw)
            Rb, Rbt, Eb = BETONG[bt]
            dv, v1, v2 = doc_dai(sv)
        except (KeyError, ValueError, AttributeError):
            continue
        As = float(mu) * t * lw
        a.them(kha_nang_cat(t, lw, 30, dv, float(n1), float(a1), As, Rb, Rbt, Eb, [(dv, 2, v1)], chan_chinh), float(q1), 1e-4)
        db, b1, _ = doc_dai(sb)
        dc, _, c2 = doc_dai(sc)
        lop = [(dv, 2, v2), (db, 4, b1), (dc, int(float(nc)), c2)]   # đai vòng + 2 vùng biên + đai móc
        b.them(kha_nang_cat(lw, t, 30, dv, float(n2), float(a2), As, Rb, Rbt, Eb, lop, 0.0), float(q2), 1e-4)
    return [a, b]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsm")
    ap.add_argument("--ban", choices=("goc", "duan"), required=True)
    o = ap.parse_args()
    goc = o.ban == "goc"
    Rsc, chan = (435.0, 0.0) if goc else (400.0, 0.75)
    ket = []
    if goc:
        ket += doi_chieu_cot_tm(doc_sheet(o.xlsm, "TM Column"), Rsc)
    else:
        ket += doi_chieu_cot_duan(doc_sheet(o.xlsm, "ColumnDesign"), Rsc)
    ket += doi_chieu_vach_tm(doc_sheet(o.xlsm, "TM Wall"), Rsc)
    if goc:
        cot = ("AF", "AG", "AH", "AI", "AK", "AL", "AM", "AO", "AP", "AQ", "P", "Q", "D", "E")
        ket += doi_chieu_vach_cat(doc_sheet(o.xlsm, "TM Wall"), cot, chan)
    else:
        cot = ("AH", "AI", "AJ", "AK", "AM", "AN", "AO", "AQ", "AR", "AS", "U", "V", "D", "E")
        ket += doi_chieu_vach_cat(doc_sheet(o.xlsm, "WallDesign"), cot, chan)
    print(f"Bản {o.ban}: Rsc = {Rsc:.0f}; dung sai: e0/Ncr/M 1e-9, [Q] 0,01 %, FS 3 %")
    sai = sum(k.in_ra() for k in ket)
    print("Mọi giá trị trong dung sai." if not sai else f"{sai} giá trị ngoài dung sai.")
    sys.exit(1 if sai else 0)


if __name__ == "__main__":
    main()
