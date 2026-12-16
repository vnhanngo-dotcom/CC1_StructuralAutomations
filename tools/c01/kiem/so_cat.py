r"""Kiểm độc lập phần chịu cắt Rev05 (KetQua U:AA) theo docs/tinh-toan/TCVN/C01_TCVN_04_ChiuCat.md.

  python -I tools/c01/kiem/so_cat.py <dump2.json>

dump2.json: tên (Names) một ô, NoiLuc (UsedRange), KetQua A:AA — xuất bằng Excel (xem scratch dump2.ps1).
Viết lại từ công thức trong tài liệu, không chép VBA.
"""
import json
import math
import sys

sys.stdout.reconfigure(encoding="utf-8")
ex = json.load(open(sys.argv[1], encoding="utf-8-sig"))
t = ex["ten"]


def g(n):
    return float(t[n])


Cx, Cy, c, d, dsw = g("TD_Cx_Q"), g("TD_Cy_Q"), g("TD_c_Q"), g("TD_d_Q"), g("TD_dsw_Q")
s1, s2, nswX, nswY = g("TD_s1_Q"), g("TD_s2_Q"), g("TD_nswX_Q"), g("TD_nswY_Q")
Rb, Rbt, Rsw = g("VL_Rb_Q"), g("VL_Rbt_Q") * g("VL_gb1_Q"), g("VL_Rsw_Q")
Es, Eb, As = g("VL_Es_Q"), g("VL_Eb_Q"), g("TD_As_Q")
print(f"Cx {Cx} Cy {Cy} c {c} d {d} dsw {dsw} s1 {s1} s2 {s2} nswX {nswX} nswY {nswY}")
print(f"Rb {Rb} Rbt·γb1 {Rbt} Rsw {Rsw} Es {Es} Eb {Eb} As {As}")


def phi_n(sig):
    """sig: P/A, MPa, ETABS (âm nén). TCVN 8.1.3.3.2; kéo theo SP 63 sửa đổi 2 (chốt C2)."""
    if sig <= 0:
        r = -sig / Rb
        if r <= 0.25:
            return 1 + r
        if r <= 0.75:
            return 1.25
        return max(0.0, 5 * (1 - r))
    return max(0.0, 1 - sig / (2 * Rbt))


def cat(P, Q, b, h, nsw):
    h0 = h - c - dsw - d / 2
    A = Cx * Cy
    if As / A > 0.03:
        A += Es / Eb * As
    f = phi_n(P * 1e3 / A)
    qb88 = 0.3 * f * Rb * b * h0 / 1e3                       # (88)
    qb1 = 0.5 * f * Rbt * b * h0 / 1e3                       # (94)
    Asw = nsw * math.pi * dsw ** 2 / 4
    smax = Rbt * b * h0 ** 2 / (Q * 1e3) if Q > 0 else math.inf   # (98)
    tiso = []
    for s in (s1, s2):
        qsw = Rsw * Asw / s                                  # (92)
        qs1 = qsw * h0 / 1e3 if (qsw >= 0.25 * Rbt * b and s <= smax) else 0.0   # (96), (98) -> (95); C3
        tiso.append(Q / (qb1 + qs1) if qb1 + qs1 > 0 else (999 if Q > 0 else 0))
    r88 = Q / qb88 if qb88 > 0 else (999 if Q > 0 else 0)
    ok3 = not (Q > qb1 and max(s1, s2) > min(0.5 * h0, 300))  # 10.3.4.3
    return f, max(r88, *tiso), ok3


nl = ex["noiluc"]
hr = next(i for i, row in enumerate(nl) if "V2" in row and "V3" in row)
cV2, cV3 = nl[hr].index("V2"), nl[hr].index("V3")
r0 = ex["nlRow0"]
kq = ex["ketqua"]
lech, n, nnot = 0.0, 0, 0
for i, row in enumerate(kq):
    if i < 7 or not isinstance(row[0], (int, float)) or not isinstance(row[6], (int, float)):
        continue
    dong, P = int(row[1]), row[6]
    v = nl[dong - r0]
    qx, qy = abs(float(v[cV3])), abs(float(v[cV2]))
    fx, rx, okx = cat(P, qx, Cy, Cx, nswX)
    fy, ry, oky = cat(P, qy, Cx, Cy, nswY)
    kl = "OK" if rx <= 1 and ry <= 1 and okx and oky else "Not OK"
    e = [row[20], row[21], row[22], row[23], row[24]]
    p = [qx, qy, fx, rx, ry]
    for a, b_ in zip(e, p):
        lech = max(lech, abs(a - b_) / (1 + abs(b_)))
    if kl != row[25]:
        print(f"KHÁC kết luận hàng {i + 1}: Excel {row[25]} Python {kl}")
    nnot += kl == "Not OK"
    n += 1
    if n <= 5 or kl == "Not OK" and nnot <= 5:
        print(f"hàng {i + 1} P {P:9.1f} Qx {qx:7.1f} Qy {qy:7.1f} | φn Py {fx:.4f} Ex {row[22]:.4f} | X Py {rx:.4f} Ex {row[23]:.4f} | Y Py {ry:.4f} Ex {row[24]:.4f} | {row[25]} / {kl} | {row[26] or ''}")
print(f"\nSố tổ hợp {n}; Not OK {nnot}; lệch tương đối lớn nhất (Qx, Qy, φn, tỉ số X, Y) {lech:.2e}")
