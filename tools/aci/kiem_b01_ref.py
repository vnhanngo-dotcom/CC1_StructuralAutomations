import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b01_ref as r

sys.stdout.reconfigure(encoding="utf-8")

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
                          "s_lop_mm": 25, "L_m": L},
            "cot_thep": {"tren": tren, "duoi": duoi, "dai": {"n_nhanh": n_nhanh, "d_mm": dw, "s_mm": s}},
            "noi_luc": nl}


print("1. Dầm cốt đơn: b = 300, h = 600, 3Ø25 (c = 40, đai Ø10 → d = 537,5 mm), f'c = 28 MPa, fy = 420 MPa, tính tay")
As = 3 * math.pi * 25 ** 2 / 4
dv = dau_vao(300, 600, 40, 40, [[3, 25]], [], 10, 28, 420, M_duong=200.0)
u = r.tinh(dv)["uon"]["duong"]
a = As * 420 / (0.85 * 28 * 300)
Mn = As * 420 * (537.5 - a / 2)
so("As (mm²) = 3·π·25²/4 = 1472,6", u["As"], As)
so("d (mm) = 600 − 40 − 10 − 12,5", u["d"], 537.5)
so("a (mm) = As·fy/(0,85·f'c·b) = 86,62", u["a"], a)
so("c (mm) = a/0,85 = 101,91", u["c"], a / 0.85)
so("Mn (N·mm) = As·fy·(d − a/2) = 305 655 550", u["Mn"], Mn)
so("eps_t = 0,003·(537,5 − c)/c", u["eps_t"], 0.003 * (537.5 - a / 0.85) / (a / 0.85))
so("phi", u["phi"], 0.9)
so("As_min (mm²) = 1,4·b·d/fy = 537,5 (> 0,25·√f'c·b·d/fy = 507,9)", u["As_min"], 1.4 * 300 * 537.5 / 420)
so("phiMn (kN·m) = 0,9·Mn/10⁶ = 275,10", u["phiMn"] / 1e6, 0.9 * Mn / 1e6)

print("2. Nghiệm c dạng kín của tài liệu (phần 1 bước 11–14) so với chia đôi trong b01_ref")


def c_dang_kin(As, Asp, dp, fc, fy, b):
    b1 = r.beta1(fc)
    k = 0.85 * fc * b1 * b
    cY = (As * fy - Asp * (fy - 0.85 * fc)) / k
    if Asp > 0 and cY > 0 and 0.003 * (cY - dp) / cY >= fy / r.ES:
        return cY
    A, B, C = k, Asp * (600 - 0.85 * fc) - As * fy, -600 * Asp * dp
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
    ck = c_dang_kin(u["As"], u["As_nen_nhap"], u["d_nen"], fc, min(fy, 690), b)
    so(f"c {b}x{h} f'c {fc} (fs' = {u['fs_nen']:.1f} MPa)", u["c"], ck, 1e-7)

print("3. Độ võng: công thức tài liệu phần 4 mục 3.3 so với lời giải đàn hồi quen thuộc")
w, L, EI = 1.0, 6000.0, 1.0e13
for ten, MA, MC, MB, e in (("tựa đơn 5wL⁴/384EI", 0, w * L * L / 8, 0, 5 * w * L ** 4 / (384 * EI)),
                           ("ngàm hai đầu wL⁴/384EI", -w * L * L / 12, w * L * L / 24, -w * L * L / 12, w * L ** 4 / (384 * EI)),
                           ("ngàm một đầu, tựa một đầu wL⁴/192EI tại giữa nhịp", -w * L * L / 8, w * L * L / 16, 0, w * L ** 4 / (192 * EI))):
    so(ten, 5 * L * L / (48 * EI) * (MC + 0.1 * (MA + MB)), e, 1e-9)

print("4. Tiết diện nứt: mô men tĩnh vùng nén bằng mô men tĩnh thép quy đổi")
for b, As_, d, Asp, dp, n in ((300, 1473.0, 537.5, 0, 0, 8.04), (300, 2580.0, 530.0, 774.0, 60.0, 7.0)):
    kd, Icr = r.tiet_dien_nut(b, As_, d, Asp, dp, n)
    so(f"b={b} As={As_} As'={Asp}", b * kd * kd / 2 + (n - 1) * Asp * (kd - dp), n * As_ * (d - kd), 1e-9)

print("5. Cắt: tính tay với tiết diện ví dụ 1, đai 2 nhánh Ø10 a200")
dv = dau_vao(300, 600, 40, 40, [[3, 25]], [[3, 25]], 10, 28, 420, s=200, V=150.0)
V = r.tinh(dv, {"L7": "A"})["cat"]
so("Vc_a (N) = 0,17·√28·300·537,5 = 145 053", V["Vc_a"], 0.17 * math.sqrt(28) * 300 * 537.5)
so("Vs (N) = 2·π·10²/4·420·537,5/200 = 177 304", V["Vs"], 2 * math.pi * 100 / 4 * 420 * 537.5 / 200)
so("lambda_s = √(2/(1 + 0,004·537,5)) = 0,7968", V["lambda_s"], math.sqrt(2 / (1 + 0.004 * 537.5)))
so("Av,min/s (mm²/mm) = max(0,062·√28·300/420; 0,35·300/420) = 0,25", V["Av_min_s"], max(0.062 * math.sqrt(28) * 300 / 420, 0.35 * 300 / 420))

print("6. Hệ số bản SI so với hệ số bản Inch-Pound quy đổi (phát hiện chép sai hệ số; bản SI làm tròn nên lệch ≤ 3 %)")
k_can = 1 / math.sqrt(0.006894757) * 0.006894757
k_ung = 0.006894757
for ten, si, ip, he in (
        ("Vc (a): 0,17 | 2", 0.17, 2, k_can), ("Vc (b), (c): 0,66 | 8", 0.66, 8, k_can), ("Vc max: 0,42 | 5", 0.42, 5, k_can),
        ("Giới hạn tiết diện cắt, xoắn: 0,66 | 8", 0.66, 8, k_can), ("Ngưỡng Vs, Tcr: 0,33 | 4", 0.33, 4, k_can),
        ("Cần Av,min, Tth: 0,083 | 1", 0.083, 1, k_can), ("Av,min: 0,062 | 0,75", 0.062, 0.75, k_can),
        ("Av,min: 0,35 | 50", 0.35, 50, k_ung), ("As,min: 0,25 | 3", 0.25, 3, k_can), ("As,min: 1,4 | 200", 1.4, 200, k_ung),
        ("Al,min: 0,42 | 5", 0.42, 5, k_can), ("Al,min: 0,175 | 25", 0.175, 25, k_ung), ("fr: 0,62 | 7,5", 0.62, 7.5, k_can),
        ("Ec: 4700 | 57 000", 4700, 57000, k_can), ("√f'c tối đa: 8,3 | 100", 8.3, 100, math.sqrt(k_ung)),
        ("Es·0,003: 600 | 87 000", 600, 87000, k_ung), ("fs nứt: 280 | 40 000", 280, 40000, k_ung),
        ("s nứt: 380 | 15 in", 380, 15, 25.4), ("s nứt: 300 | 12 in", 300, 12, 25.4), ("λs: 0,004 | 1/10 in", 0.004, 0.1, 1 / 25.4),
        ("k_N xoắn: 0,33 | 4", 0.33, 4, k_can), ("fy uốn tối đa: 690 | 100 000", 690, 100000, k_ung),
        ("fy cắt, xoắn tối đa: 420 | 60 000", 420, 60000, k_ung), ("fy As,min tối đa: 550 | 80 000", 550, 80000, k_ung)):
    q = ip * he
    lech = abs(si / q - 1)
    ket.append(lech <= 0.03)
    print(("DAT " if lech <= 0.03 else "SAI ") + f"{ten}: SI {si:g} | IP quy đổi {q:.5g} | lệch {lech * 100:.1f} %")

n_sai = ket.count(False)
print(f"Tổng: {len(ket)} phép so, {n_sai} sai")
sys.exit(1 if n_sai else 0)
