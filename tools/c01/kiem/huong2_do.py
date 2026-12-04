r"""Đo hướng 2 (dựng sẵn mặt tương tác, nội suy) so với cách tính đầy đủ của bản 2, trên nhiều tiết diện.

  python -I tools/c01/kiem/huong2_do.py <ket_qua.json> [so_to_hop_moi_tiet_dien] [so_tien_trinh]

Cả hai cách dùng cùng phép tính thớ như sheet TT (lưới 40×40, dò góc 18 lần, 38 điểm k cố định, chia đôi k 12 lần),
nên chênh lệch đo được chỉ là sai số của bước nội suy:
  - chính xác: như bản 2 (TT): đường cong tại đúng β của tổ hợp, chặn k giữa hai điểm cố định rồi chia đôi 12 lần;
  - hướng 2: đường cong (39 điểm: kéo đúng tâm + 38 k) dựng sẵn ở các góc 0, Δ, 2Δ, … 90°; tia O→A cắt đường gấp khúc
    của hai đường kề β, nội suy tuyến tính theo β.
Uốn dọc (η, M*) tính đúng như nhau ở hai cách (ndm_ref.uon_doc).
"""
import json
import math
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ndm_ref import EB0, EB1RED, EB2, ES, ESU, thep_cot, thep_vach, uon_doc  # noqa: E402

KS = [0.01, 0.02, 0.035, 0.05, 0.07, 0.09, 0.11, 0.13, 0.15, 0.18, 0.21, 0.24, 0.27, 0.3, 0.34, 0.38, 0.42, 0.46, 0.5,
      0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.06, 1.13, 1.22, 1.35, 1.55, 1.9, 2.6, 4.5, 20]
NIN, NOUT = 18, 12

# tiết diện thử: tên, Cx, Cy, thép, Rb (đã nhân γb), Rs, Rsc, Eb, H, ψ
TD = {
    "V200x800": (200, 800, ("vach", 200, 800, 350, 3, 2, 32, 32, 30), 13 * 0.85, 435, 400, 28750, 3000, 0.8),
    "C600x600": (600, 600, ("cot", 600, 600, 5, 5, 25, 30), 17 * 0.85, 435, 400, 32500, 3600, 0.8),
    "V200x3000": (200, 3000, ("vach", 200, 3000, 600, 5, 12, 20, 14, 30), 13 * 0.85, 435, 400, 28750, 3300, 0.8),
    "C300x700": (300, 700, ("cot", 300, 700, 3, 7, 20, 30), 13 * 0.85, 435, 400, 28750, 3000, 0.8),
    "C400x400": (400, 400, ("cot", 400, 400, 3, 3, 16, 30), 13 * 0.85, 435, 400, 28750, 3600, 1.0),
}


class Thop:
    """Tiết diện thớ 40×40, tính như sheet TT."""

    def __init__(self, ten):
        cx, cy, th, Rb, Rs, Rsc, Eb, H, psi = TD[ten]
        self.ten, self.cx, self.cy, self.Rb, self.Rs, self.Rsc, self.Eb, self.H, self.psi = ten, cx, cy, Rb, Rs, Rsc, Eb, H, psi
        self.bars = thep_vach(*th[1:]) if th[0] == "vach" else thep_cot(*th[1:])
        dx, dy = cx / 40, cy / 40
        self.fib = [(-cx / 2 + (i + .5) * dx, -cy / 2 + (j + .5) * dy) for i in range(40) for j in range(40)]
        self.dA = dx * dy
        self.As = sum(b[2] for b in self.bars)
        self.N0 = (Rb * cx * cy + Rsc * self.As) / 1e3
        self.Nt = Rs * self.As / 1e3

    def nl(self, th, k):
        nx, ny = math.sin(th), math.cos(th)
        top = self.cx / 2 * abs(nx) + self.cy / 2 * abs(ny)
        Hn = 2 * top
        c = k * Hn
        ut = max(top - (x * nx + y * ny) for x, y, _ in self.bars)
        ebu = EB2 - (EB2 - EB0) * (1 - Hn / c) if c > Hn else EB2
        et = min(ebu, ESU * c / (ut - c)) if ut > c else ebu
        a, b0 = et / c, et * (1 - top / c)  # e = a·(x nx + y ny) + b0
        N = M33 = M22 = 0.0
        Rb, Rs, Rsc = self.Rb, self.Rs, self.Rsc
        for x, y in self.fib:
            e = a * (x * nx + y * ny) + b0
            if e > 0:
                F = e / EB1RED
                F = Rb if F >= 1 else Rb * F
                N += F; M33 += F * y; M22 += F * x
        N *= self.dA; M33 *= self.dA; M22 *= self.dA
        for x, y, A in self.bars:
            e = a * (x * nx + y * ny) + b0
            s = e * ES
            s = Rsc if s > Rsc else (-Rs if s < -Rs else s)
            if e > 0:
                s -= Rb * min(e / EB1RED, 1.0)
            N += s * A; M33 += s * A * y; M22 += s * A * x
        return N / 1e3, M33 / 1e6, M22 / 1e6

    def diem(self, k, beta):
        """Điểm trên kinh tuyến β (dò góc θ 18 lần như TT). Trả (M, N)."""
        lo, hi = 0.0, math.pi / 2
        for _ in range(NIN):
            th = (lo + hi) / 2
            n, a, b = self.nl(th, k)
            if (math.atan2(b, a) if (a or b) else 0.0) < beta:
                lo = th
            else:
                hi = th
        n, a, b = self.nl((lo + hi) / 2, k)
        return math.hypot(a, b), n

    def duong(self, beta):
        """Đường cong 39 điểm (M, N): kéo đúng tâm + 38 k."""
        return [(0.0, -self.Nt)] + [self.diem(k, beta) for k in KS]

    def fs_dung(self, N, M33, M22):
        """Như TT: s_j = N_j·M − M_j·N; chặn ở điểm đầu tiên s ≥ 0; chia đôi k 12 lần."""
        M33, M22 = abs(M33), abs(M22)
        beta, M = math.atan2(M22, M33), math.hypot(M33, M22)
        s_at = lambda k: (lambda p: (p[1] * M - p[0] * N, p))(self.diem(k, beta))
        j = None
        for i, k in enumerate(KS):
            if s_at(k)[0] >= 0:
                j = i; break
        if j is None:
            return None
        klo, khi = (KS[0] / 10 if j == 0 else KS[j - 1]), KS[j]
        for _ in range(NOUT):
            km = math.sqrt(klo * khi)
            s, p = s_at(km)
            if s < 0:
                klo = km
            else:
                khi = km
        return p[0] / M


def cat_tia(duong, M, N):
    """Tia O→(M, N) cắt đường gấp khúc. Trả FS = |OB|/|OA| hoặc None; kèm chỉ số đoạn cắt."""
    s = [p[1] * M - p[0] * N for p in duong]
    for j in range(1, len(duong)):
        if s[j - 1] < 0 <= s[j]:
            (m1, n1), (m2, n2) = duong[j - 1], duong[j]
            # điểm trên đoạn: P = P1 + u(P2 − P1); cùng hướng với (M, N): (P)×(M,N) = 0
            den = (n2 - n1) * M - (m2 - m1) * N
            u = -s[j - 1] / den if den else 0.0
            pm, pn = m1 + u * (m2 - m1), n1 + u * (n2 - n1)
            return (pm * M + pn * N) / (M * M + N * N), j
    return None, None


_td, _luoi = {}, {}


def _lay(ten):
    if ten not in _td:
        _td[ten] = Thop(ten)
    return _td[ten]


def viec_duong(arg):
    ten, beta_deg = arg
    return ten, beta_deg, _lay(ten).duong(math.radians(beta_deg))


def viec_to_hop(arg):
    ten, i, N, M33, M22 = arg
    t = _lay(ten)
    m33s, m22s = uon_doc(t.cx, t.cy, t.H, t.psi, t.psi, N, M33, M22, t.bars, t.Eb, 2.0, True)
    if not (math.isfinite(m33s) and math.isfinite(m22s)) or (m33s == 0 and m22s == 0):
        return ten, i, None, None, None, None
    return ten, i, m33s, m22s, t.fs_dung(N, m33s, m22s), math.degrees(math.atan2(abs(m22s), abs(m33s)))


def sinh_to_hop(ten, n, rnd, mref):
    t = _lay(ten)
    out = []
    for i in range(n):
        u = rnd.random()
        N = -rnd.uniform(0, 0.9) * t.Nt if u < 0.2 else rnd.uniform(0, 0.9) * t.N0
        v = rnd.random()
        b = 0.0 if v < 0.12 else (90.0 if v < 0.24 else rnd.uniform(0, 90))
        bm = math.radians(b)
        M = rnd.uniform(0.03, 1.4) * (mref[0] * mref[1] / math.hypot(mref[1] * math.cos(bm), mref[0] * math.sin(bm)))
        out.append((ten, i, N, M * math.cos(bm), M * math.sin(bm)))
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 400
    np_ = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    rnd = random.Random(20261204)
    t0 = time.time()
    GOC = [round(i * 1.25, 4) for i in range(73)]  # lưới 1,25°; lưới 2,5° và 5° là tập con
    with Pool(np_) as pool:
        luoi = {}
        for ten, b, d in pool.imap_unordered(viec_duong, [(ten, b) for ten in TD for b in GOC], chunksize=4):
            luoi.setdefault(ten, {})[b] = d
        print(f"dựng {len(TD)}×{len(GOC)} đường cong: {time.time() - t0:.0f} s", flush=True)
        viec = []
        for ten in TD:
            # mô men lớn nhất ở N ≈ 0,3 N0 theo hai trục, để sinh tổ hợp có FS trải rộng
            def mmax(d):
                return max(p[0] for p in d)
            viec += sinh_to_hop(ten, n, rnd, (mmax(luoi[ten][0.0]), mmax(luoi[ten][90.0])))
        kq = {}
        for k, r in enumerate(pool.imap_unordered(viec_to_hop, viec, chunksize=2)):
            kq[(r[0], r[1])] = r
            if (k + 1) % 200 == 0:
                print(f"  {k + 1}/{len(viec)} tổ hợp, {time.time() - t0:.0f} s", flush=True)
    rows = []
    for ten, i, N, M33, M22 in viec:
        _, _, m33s, m22s, fsd, beta = kq[(ten, i)]
        r = {"td": ten, "i": i, "N": N, "M33": M33, "M22": M22, "m33s": m33s, "m22s": m22s, "fs": fsd, "beta": beta}
        if fsd is not None:
            M = math.hypot(m33s, m22s)
            for buoc in (1.25, 2.5, 5.0):
                i0 = min(int(beta / buoc), int(round(90 / buoc)) - 1)
                b1, b2 = round(i0 * buoc, 4), round((i0 + 1) * buoc, 4)
                f1, j1 = cat_tia(luoi[ten][b1], M, N)
                f2, j2 = cat_tia(luoi[ten][b2], M, N)
                if f1 is None or f2 is None:
                    r[f"g{buoc}"] = None
                else:
                    w = (beta - b1) / buoc
                    r[f"g{buoc}"] = (1 - w) * f1 + w * f2
                    r[f"d{buoc}"] = abs(f1 - f2) / min(f1, f2)  # hai đường kề lệch nhau bao nhiêu
                    r[f"j{buoc}"] = max(j1, j2)  # đoạn cắt (j lớn = gần nén đúng tâm)
        rows.append(r)
    json.dump({"td": {k: TD[k][:2] for k in TD}, "rows": rows,
               "luoi": {ten: {str(b): luoi[ten][b] for b in GOC} for ten in TD}},
              open(sys.argv[1], "w", encoding="utf-8"))
    print(f"xong {len(rows)} tổ hợp trong {time.time() - t0:.0f} s")
