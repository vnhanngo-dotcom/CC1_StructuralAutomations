r"""Bản tính đối chứng (Python chuẩn, không cần thư viện ngoài) cho bảng tính C01 bản cơ bản.

Độ bền tiết diện thẳng góc chữ nhật, nén (kéo) lệch tâm xiên, theo mô hình biến dạng phi tuyến
TCVN 5574:2018 mục 8.1.2.7, biểu đồ hai đoạn thẳng của bê tông (6.1.4.3) và cốt thép (6.2.4):
  - giả thiết tiết diện phẳng, bỏ qua bê tông chịu kéo;
  - giới hạn: εb,max ≤ εb,u (70), εs,max ≤ εs,u = 0,025 (71); εb,u theo (86) khi toàn tiết diện chịu nén;
  - góc trục trung hòa là ẩn số: mô men chịu được cùng hướng với mô men tác dụng;
  - FS = OB/OA: tăng tỉ lệ (N; M33; M22) đến khi chạm khả năng chịu lực.
Uốn dọc theo 8.1.2.2.4, 8.1.2.4.2 (44)–(48), φL nhập trực tiếp.

Giả thiết: tiết diện và cốt thép đối xứng hai trục (dùng |M33|, |M22|).
Dùng: python -I tools/c01/ndm_ref.py  (chạy các ví dụ kiểm)
"""
import math

ES = 2.0e5
EB0, EB1RED, EB2, ESU = 0.002, 0.0015, 0.0035, 0.025


def thep_cot(cx, cy, nx, ny, d, cbv):
    ax, ay = cx / 2 - cbv - d / 2, cy / 2 - cbv - d / 2
    A = math.pi * d * d / 4
    xs = [-ax + 2 * ax * i / (nx - 1) for i in range(nx)]
    ys = [-ay + 2 * ay * i / (ny - 1) for i in range(ny)]
    bars = [(x, -ay, A) for x in xs] + [(x, ay, A) for x in xs]
    bars += [(-ax, y, A) for y in ys[1:-1]] + [(ax, y, A) for y in ys[1:-1]]
    return bars


def thep_vach(t, lw, lb, n_bien, n_giua, d_bien, d_giua, cbv):
    """Hai lớp theo bề dày t; mỗi mặt: n_bien thanh mỗi vùng biên (dài lb), n_giua thanh ở giữa."""
    out = []
    ngoai, trong = lw / 2 - cbv - d_bien / 2, lw / 2 - lb + d_bien / 2
    sb = (ngoai - trong) / (n_bien - 1) if n_bien > 1 else 0
    for sx in (-1, 1):
        xb, xg = sx * (t / 2 - cbv - d_bien / 2), sx * (t / 2 - cbv - d_giua / 2)
        Ab, Ag = math.pi * d_bien ** 2 / 4, math.pi * d_giua ** 2 / 4
        for j in range(n_bien):
            out.append((xb, -ngoai + j * sb, Ab))
        for j in range(n_giua):
            out.append((xg, -trong + 2 * trong * (j + 1) / (n_giua + 1), Ag))
        for j in range(n_bien):
            out.append((xb, trong + j * sb, Ab))
    return out


class TietDien:
    def __init__(self, cx, cy, bars, Rb, Rs, Rsc, nfx=200, nfy=200):
        self.cx, self.cy, self.bars, self.Rb, self.Rs, self.Rsc = cx, cy, bars, Rb, Rs, Rsc
        dx, dy = cx / nfx, cy / nfy
        self.fib = [(-cx / 2 + (i + .5) * dx, -cy / 2 + (j + .5) * dy) for i in range(nfx) for j in range(nfy)]
        self.dA = dx * dy

    def noi_luc(self, th, k):
        """th: góc pháp tuyến vùng nén, đo từ trục M33 (trục y) về trục M22 (trục x); k = c/Hn."""
        nx, ny = math.sin(th), math.cos(th)
        top = self.cx / 2 * abs(nx) + self.cy / 2 * abs(ny)
        Hn = 2 * top
        c = k * Hn
        ut = max(top - (x * nx + y * ny) for x, y, _ in self.bars)
        ebu = EB2 - (EB2 - EB0) * (1 - Hn / c) if c > Hn else EB2
        etop = min(ebu, ESU * c / (ut - c)) if ut > c else ebu
        N = M33 = M22 = 0.0
        for x, y in self.fib:
            e = etop * (1 - (top - (x * nx + y * ny)) / c)
            if e > 0:
                F = self.Rb * min(e / EB1RED, 1) * self.dA
                N += F; M33 += F * y; M22 += F * x
        for x, y, A in self.bars:
            e = etop * (1 - (top - (x * nx + y * ny)) / c)
            s = max(-self.Rs, min(self.Rsc, e * ES)) - self.Rb * max(0.0, min(e / EB1RED, 1))
            N += s * A; M33 += s * A * y; M22 += s * A * x
        return N / 1e3, M33 / 1e6, M22 / 1e6, etop, etop * (ut - c) / c, c

    def theo_huong(self, k, beta, buoc=40):
        lo, hi = 0.0, math.pi / 2
        for _ in range(buoc):
            th = (lo + hi) / 2
            n, a, b, *_ = self.noi_luc(th, k)
            if math.atan2(b, a) < beta:
                lo = th
            else:
                hi = th
        th = (lo + hi) / 2
        return (th,) + self.noi_luc(th, k)

    def fs(self, N, M33, M22):
        M33, M22 = abs(M33), abs(M22)
        beta, M = math.atan2(M22, M33), math.hypot(M33, M22)
        f = lambda k: (lambda r: (r[1] * M - math.hypot(r[2], r[3]) * N, r))(self.theo_huong(k, beta))
        lo, hi = 1e-3, 1e3
        for _ in range(60):
            m = math.sqrt(lo * hi)
            if f(m)[0] < 0:
                lo = m
            else:
                hi = m
        r = f(lo)[1]
        return math.hypot(r[2], r[3]) / M, math.degrees(r[0]), math.degrees(beta), r


def uon_doc(cx, cy, H, psix, psiy, N, M33, M22, bars, Eb, phiL=2.0, hai_phuong=True):
    out = []
    for C, B, M, psi, truc in ((cx, cy, M22, psix, 0), (cy, cx, M33, psiy, 1)):
        if N <= 0:
            out.append(abs(M)); continue
        L0 = psi * H
        lam = L0 / (C / math.sqrt(12))
        ea = max(H / 600, C / 30, 10)
        e1 = abs(M) / N * 1e3
        e0 = max(e1, ea) if (hai_phuong or e1 > 0) else 0
        de = min(max(e0 / C, 0.15), 1.5)
        kb = 0.15 / (phiL * (0.3 + de))
        I = B * C ** 3 / 12
        Is = sum(A * b[truc] ** 2 for *b, A in [(x, y, A) for x, y, A in bars])
        D = kb * Eb * I + 0.7 * ES * Is
        Ncr = math.pi ** 2 * D / L0 ** 2 / 1e3
        eta = 1.0 if lam <= 14 else (1 / (1 - N / Ncr) if N < Ncr else math.inf)
        out.append(N * eta * e0 / 1e3)
    M22s, M33s = out
    return M33s, M22s


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    ca = [
        ("Vách C14 Trệt–Tầng Lửng 200x800", 200, 800, thep_vach(200, 800, 350, 3, 2, 32, 32, 30), 2022.7, 53.94, 256.38),
        ("Vách W1 Mezz–Story2 200x5000", 200, 5000, thep_vach(200, 5000, 1250, 12, 15, 16, 16, 30), 6506.15, 1084.36, 304.865),
        ("Cột C14 Base–Trệt 700x200", 700, 200, thep_cot(700, 200, 7, 2, 16, 30), 2229.8, 22.30, 121.30),
    ]
    for ten, cx, cy, bars, N, M33, M22 in ca:
        for nf in ((40, 40),):
            td = TietDien(cx, cy, bars, 17 * 0.85 if cy == 5000 else 13 * 0.85, 435, 435, *nf)
            fs, th, b, r = td.fs(N, M33, M22)
            print(f"{ten} lưới {nf}: FS {fs:.4f} góc TTH {th:.3f} góc M {b:.3f} x {r[6]:.1f}")
