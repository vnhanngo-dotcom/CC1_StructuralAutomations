import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b01_ref as r

sys.stdout.reconfigure(encoding="utf-8")

IN, PSI, LBIN, LB = r.IN, r.PSI, r.LBIN, r.LB
ket = []


def so(ten, v, e, tol=1e-6):
    ok = abs(v - e) <= tol * max(1.0, abs(e))
    ket.append(ok)
    print(("DAT " if ok else "SAI ") + f"{ten}: {v:.8g} | {e:.8g}")


def dau_vao(b, h, c_duoi, c_tren, duoi, tren, dw, fc, fy, fyt=420, s=150, n_nhanh=2, M_am=0.0, M_duong=0.0, V=0.0, T=0.0, P=0.0,
            vong=None, L=6.0):
    nl = {"M3_am_kNm": M_am, "M3_duong_kNm": M_duong, "V2_kN": V, "T_kNm": T, "P_kN": P}
    if vong:
        nl["vong"] = vong
    return {"vat_lieu": {"fc_MPa": fc, "fy_MPa": fy, "fyt_MPa": fyt},
            "tiet_dien": {"b_mm": b, "h_mm": h, "c_tren_mm": c_tren, "c_duoi_mm": c_duoi, "c_ben_mm": c_tren,
                          "s_lop_mm": 25.4, "L_m": L},
            "cot_thep": {"tren": tren, "duoi": duoi, "dai": {"n_nhanh": n_nhanh, "d_mm": dw, "s_mm": s}},
            "noi_luc": nl}


print("1. Dầm cốt đơn: b = 12 in, d = 21,5 in, 3 No. 9 (As = 3,0 in²), f'c = 4000 psi, fy = 60 000 psi, tính tay")
d9 = math.sqrt(3.0 / 3 * 4 / math.pi) * IN
dw = 0.5 * IN
c_duoi = 2.5 * IN - dw - d9 / 2
dv = dau_vao(12 * IN, 24 * IN, c_duoi, 1.5 * IN, [[3, d9]], [], dw, 4000 * PSI, 60000 * PSI, M_duong=200.0)
R = r.tinh(dv)
u = R["uon"]["duong"]
a = 3.0 * 60000 / (0.85 * 4000 * 12)
Mn = 3.0 * 60000 * (21.5 - a / 2)
so("As (in²)", u["As"], 3.0)
so("d (in)", u["d"], 21.5)
so("a (in) = As·fy/(0,85·f'c·b) = 4,4118", u["a"], a)
so("c (in) = a/0,85 = 5,1903", u["c"], a / 0.85)
so("Mn (lb·in) = As·fy·(d − a/2) = 3 472 941", u["Mn"], Mn)
so("eps_t = 0,003·(21,5 − c)/c", u["eps_t"], 0.003 * (21.5 - a / 0.85) / (a / 0.85))
so("phi", u["phi"], 0.9)
so("As_min (in²) = 200·b·d/fy = 0,86 (> 3√f'c·b·d/fy = 0,816)", u["As_min"], 200 * 12 * 21.5 / 60000)
so("phiMn (kN·m) = 0,9·Mn đổi đơn vị", u["phiMn"] * LBIN, 0.9 * Mn * 0.11298483 / 1000)
so("phiMn (kip·ft) = 260,47", u["phiMn"] / 12000, 0.9 * Mn / 12000)

print("2. Nghiệm c dạng kín của tài liệu (phần 1 bước 11–14) so với chia đôi trong b01_ref")


def c_dang_kin(As, Asp, dp, fc, fy, b):
    b1 = r.beta1(fc)
    k = 0.85 * fc * b1 * b
    cY = (As * fy - Asp * (fy - 0.85 * fc)) / k
    if Asp > 0 and cY > 0 and 0.003 * (cY - dp) / cY >= fy / r.ES:
        return cY
    A, B, C = k, Asp * (87000 - 0.85 * fc) - As * fy, -87000 * Asp * dp
    cE = (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A)
    if Asp == 0 or cE <= dp:
        return As * fy / k
    return cE


bo = [(300, 600, [[4, 25], [3, 25]], [[3, 22]], 28, 420),
      (250, 500, [[5, 28], [3, 28]], [[2, 28]], 35, 420),
      (300, 700, [[3, 20]], [[3, 32]], 40, 500),
      (400, 800, [[6, 32], [6, 32]], [[4, 32], [2, 32]], 60, 420)]
for b, h, duoi, tren, fc, fy in bo:
    dv = dau_vao(b, h, 40, 40, duoi, tren, 10, fc, fy, M_duong=100.0)
    u = r.tinh(dv)["uon"]["duong"]
    fyp = min(fy / PSI, 100000)
    ck = c_dang_kin(u["As"], u["As_nen_nhap"], u["d_nen"], fc / PSI, fyp, b / IN)
    so(f"c {b}x{h} f'c {fc} (fs' = {u['fs_nen']:.0f} psi)", u["c"], ck, 1e-7)

print("3. Độ võng: công thức tài liệu phần 4 mục 3.3 so với lời giải đàn hồi quen thuộc")
w, L, EI = 1.0, 240.0, 1.0e9
for ten, MA, MC, MB, e in (("tựa đơn 5wL⁴/384EI", 0, w * L * L / 8, 0, 5 * w * L ** 4 / (384 * EI)),
                           ("ngàm hai đầu wL⁴/384EI", -w * L * L / 12, w * L * L / 24, -w * L * L / 12, w * L ** 4 / (384 * EI)),
                           ("ngàm một đầu, tựa một đầu wL⁴/192EI tại giữa nhịp", -w * L * L / 8, w * L * L / 16, 0, w * L ** 4 / (192 * EI))):
    so(ten, 5 * L * L / (48 * EI) * (MC + 0.1 * (MA + MB)), e, 1e-9)

print("4. Tiết diện nứt: mô men tĩnh vùng nén bằng mô men tĩnh thép quy đổi")
for b, As, d, Asp, dp, n in ((12, 3.0, 21.5, 0, 0, 8.04), (12, 4.0, 21.0, 1.2, 2.5, 7.0)):
    kd, Icr = r.tiet_dien_nut(b, As, d, Asp, dp, n)
    so(f"b={b} As={As} As'={Asp}", b * kd * kd / 2 + (n - 1) * Asp * (kd - dp), n * As * (d - kd), 1e-9)

print("5. Cắt: Vc Bảng 22.5.5.1(a) = 2·√f'c·bw·d, tính tay với số ví dụ 1")
dv = dau_vao(12 * IN, 24 * IN, c_duoi, c_duoi, [[3, d9]], [[3, d9]], dw, 4000 * PSI, 60000 * PSI, fyt=60000 * PSI,
             s=10 * IN, V=150.0)
V = r.tinh(dv, {"L7": "A"})["cat"]
so("Vc_a (lb) = 2·63,246·12·21,5 = 32 634", V["Vc_a"], 2 * math.sqrt(4000) * 12 * 21.5)
so("Vs (lb) = 0,3927·60000·21,5/10 = 50 658", V["Vs"], 2 * math.pi * 0.25 / 4 * 60000 * 21.5 / 10)
so("lambda_s = √(2/(1 + 21,5/10)) = 0,7968", V["lambda_s"], math.sqrt(2 / (1 + 2.15)))

n_sai = ket.count(False)
print(f"Tổng: {len(ket)} phép so, {n_sai} sai")
sys.exit(1 if n_sai else 0)
