import json
import math
import sys
from pathlib import Path

KN = 1000.0
KNM = 1.0e6
ES = 200000.0
ECU = 0.003
NO10, NO13, NO16, NO32 = 9.5, 12.7, 15.9, 32.3
SO_CANH_TRON = 72
SO_LAP = 80

MAC_DINH = {"L2": "A", "L3": "A", "L5": "A", "L6": "A", "L8": "A", "L9": "A", "L10": "B",
            "L11": "A", "L12": "A", "L13": "A", "L14": "A", "L15": "A", "L16": "A", "L17": "A",
            "L18": "A", "L19": "C", "L21": "A"}


def dien_tich(d):
    return math.pi * d * d / 4


def beta1(fc):
    if fc <= 28:
        return 0.85
    if fc >= 55:
        return 0.65
    return 0.85 - 0.05 * (fc - 28) / 7


def chia_doi(f, a, b, n=SO_LAP):
    fa = f(a)
    for _ in range(n):
        m = (a + b) / 2
        fm = f(m)
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
    return (a + b) / 2


def vi_tri_deu(n, dau, cuoi):
    if n == 1:
        return [(dau + cuoi) / 2]
    return [dau + (cuoi - dau) * i / (n - 1) for i in range(n)]


def tiet_dien(td, ct):
    if td["loai"] == "chu_nhat":
        t3, t2 = td["t3_mm"], td["t2_mm"]
        ax, ay = t3 / 2, t2 / 2
        da_giac = [(-ax, -ay), (ax, -ay), (ax, ay), (-ax, ay)]
        Ag = t3 * t2
        Ix, Iy = t2 * t3 ** 3 / 12, t3 * t2 ** 3 / 12
        db, dw, c = ct["d_mm"], ct["dai"]["d_mm"], td["c_mm"]
        lui = c + dw + db / 2
        if "toa_do_mm" in ct:
            thanh = [(x, y) for x, y in ct["toa_do_mm"]]
        else:
            n3, n2 = ct["n_theo_t3"], ct["n_theo_t2"]
            xs = vi_tri_deu(n3, -ax + lui, ax - lui)
            ys = vi_tri_deu(n2, -ay + lui, ay - lui)
            thanh = [(x, -ay + lui) for x in xs] + [(x, ay - lui) for x in xs]
            thanh += [(-ax + lui, y) for y in ys[1:-1]] + [(ax - lui, y) for y in ys[1:-1]]
        kich_thuoc = {"x": t3, "y": t2}
    else:
        D = td["D_mm"]
        r = D / 2
        n = SO_CANH_TRON
        rd = r * math.sqrt(math.pi / (n / 2 * math.sin(2 * math.pi / n)))
        da_giac = [(rd * math.cos(2 * math.pi * i / n), rd * math.sin(2 * math.pi * i / n)) for i in range(n)]
        Ag = math.pi * r * r
        Ix = Iy = math.pi * r ** 4 / 4
        db, dw, c = ct["d_mm"], ct["dai"]["d_mm"], td["c_mm"]
        rt = r - c - dw - db / 2
        nt = ct["n_thanh"]
        goc0 = ct.get("goc_dau_deg", 0.0)
        thanh = [(rt * math.cos(math.radians(goc0) + 2 * math.pi * i / nt),
                  rt * math.sin(math.radians(goc0) + 2 * math.pi * i / nt)) for i in range(nt)]
        kich_thuoc = {"x": D, "y": D}
    return {"da_giac": da_giac, "Ag": Ag, "Ix": Ix, "Iy": Iy, "thanh": thanh, "Ab": dien_tich(db),
            "db": db, "kich_thuoc": kich_thuoc, "loai": td["loai"]}


def cat_nua_mat_phang(da_giac, nx, ny, s0):
    out = []
    n = len(da_giac)
    for i in range(n):
        p, q = da_giac[i], da_giac[(i + 1) % n]
        sp, sq = p[0] * nx + p[1] * ny - s0, q[0] * nx + q[1] * ny - s0
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def dien_tich_trong_tam(da_giac):
    if len(da_giac) < 3:
        return 0.0, 0.0, 0.0
    A = Sx = Sy = 0.0
    n = len(da_giac)
    for i in range(n):
        x0, y0 = da_giac[i]
        x1, y1 = da_giac[(i + 1) % n]
        k = x0 * y1 - x1 * y0
        A += k
        Sx += (x0 + x1) * k
        Sy += (y0 + y1) * k
    A /= 2
    if abs(A) < 1e-9:
        return 0.0, 0.0, 0.0
    return abs(A), Sx / (6 * A), Sy / (6 * A)


def kha_nang(S, vl, theta, c, tru_be_tong=True):
    fc, fy = vl["fc"], vl["fy_tinh"]
    nx, ny = math.cos(theta), math.sin(theta)
    s_max = max(x * nx + y * ny for x, y in S["da_giac"])
    a = beta1(fc) * c
    vung_nen = cat_nua_mat_phang(S["da_giac"], nx, ny, s_max - a)
    Ac, xc, yc = dien_tich_trong_tam(vung_nen)
    Cc = 0.85 * fc * Ac
    P, Mx, My = Cc, Cc * xc, Cc * yc
    eps_min = None
    for x, y in S["thanh"]:
        s = x * nx + y * ny
        eps = ECU * (s - (s_max - c)) / c
        fs = max(-fy, min(fy, ES * eps))
        if tru_be_tong and s >= s_max - a:
            fs -= 0.85 * fc
        F = fs * S["Ab"]
        P += F
        Mx += F * x
        My += F * y
        eps_min = eps if eps_min is None else min(eps_min, eps)
    eps_t = -eps_min
    return P, Mx, My, eps_t


def he_so_phi(eps_t, eps_ty, lc):
    if lc["L6"] == "B" and eps_t < eps_ty + 0.003:
        return 0.65
    if eps_t <= eps_ty:
        return 0.65
    if eps_t >= eps_ty + 0.003:
        return 0.90
    return 0.65 + 0.25 * (eps_t - eps_ty) / 0.003


def Po_va_cap(S, vl):
    Ast = S["Ab"] * len(S["thanh"])
    Po = 0.85 * vl["fc"] * (S["Ag"] - Ast) + min(vl["fy"], 550.0) * Ast
    return Po, 0.80 * Po, Ast


def gioi_han_c(S):
    D = max(S["kich_thuoc"].values())
    return 1e-4 * D, 1e4 * D


def diem_tren_kinh_tuyen(S, vl, theta, goc_PM, chieu=None, lc=None):
    c_min, c_max = gioi_han_c(S)
    tru = (lc or MAC_DINH)["L5"] == "A"

    def lech(lnc):
        P, Mx, My, _ = kha_nang(S, vl, theta, math.exp(lnc), tru)
        M = Mx * chieu[0] + My * chieu[1] if chieu else math.hypot(Mx, My)
        return math.atan2(P, M) - goc_PM

    lnc = chia_doi(lech, math.log(c_min), math.log(c_max))
    c = math.exp(lnc)
    return c, kha_nang(S, vl, theta, c, tru)


def uu_tien_P(S, Pu, Mu):
    return abs(Pu) * max(S["kich_thuoc"].values()) > Mu


def goc_mo_men(Mx, My):
    return math.atan2(My, Mx)


def fs_tia(S, vl, Pu, Mux, Muy, lc, theta_co_dinh=None):
    Mux, Muy = abs(Mux), abs(Muy)
    Mu = math.hypot(Mux, Muy)
    Po, Pn_max, Ast = Po_va_cap(S, vl)
    eps_ty = vl["fy_tinh"] / ES
    if Mu == 0:
        if Pu > 0:
            return {"FS": 0.65 * Pn_max / Pu, "phi": 0.65, "theta_deg": None, "c": None, "chan_tran": True}
        if Pu < 0:
            return {"FS": 0.90 * vl["fy_tinh"] * Ast / -Pu, "phi": 0.90, "theta_deg": None, "c": None,
                    "chan_tran": False}
        return {"FS": None}
    beta = goc_mo_men(Mux, Muy)
    goc_PM = math.atan2(Pu, Mu)
    tru = lc["L5"] == "A"
    if theta_co_dinh is not None:
        theta = theta_co_dinh
        chieu = (math.cos(beta), math.sin(beta))
        c, (P, Mx, My, eps_t) = diem_tren_kinh_tuyen(S, vl, theta, goc_PM, chieu, lc)
        M = Mx * chieu[0] + My * chieu[1]
    else:
        if Muy == 0:
            theta = 0.0
        elif Mux == 0:
            theta = math.pi / 2
        else:
            def lech_goc(th):
                _, (P, Mx, My, _) = diem_tren_kinh_tuyen(S, vl, th, goc_PM, None, lc)
                return goc_mo_men(Mx, My) - beta

            theta = chia_doi(lech_goc, 0.0, math.pi / 2, 60)
        c, (P, Mx, My, eps_t) = diem_tren_kinh_tuyen(S, vl, theta, goc_PM, None, lc)
        M = math.hypot(Mx, My)
    phi = he_so_phi(eps_t, eps_ty, lc)
    FS = phi * (P / Pu if uu_tien_P(S, Pu, Mu) else M / Mu)
    chan_tran = False
    if Pu > 0 and 0.65 * Pn_max / Pu < FS:
        FS = 0.65 * Pn_max / Pu
        chan_tran = True
    return {"FS": FS, "phi": phi, "theta_deg": math.degrees(theta), "c": c, "eps_t": eps_t,
            "phiPn": phi * P, "phiMx": phi * Mx, "phiMy": phi * My, "chan_tran": chan_tran}


def phiM_tai_P(S, vl, Pu, theta, chieu, lc):
    eps_ty = vl["fy_tinh"] / ES
    tru = lc["L5"] == "A"
    Po, Pn_max, Ast = Po_va_cap(S, vl)
    if Pu > 0.65 * Pn_max:
        return 0.0
    c_min, c_max = gioi_han_c(S)

    def lech(lnc):
        P, Mx, My, et = kha_nang(S, vl, theta, math.exp(lnc), tru)
        return he_so_phi(et, eps_ty, lc) * P - Pu

    c = math.exp(chia_doi(lech, math.log(c_min), math.log(c_max)))
    P, Mx, My, et = kha_nang(S, vl, theta, c, tru)
    phi = he_so_phi(et, eps_ty, lc)
    if chieu is None:
        return phi * math.hypot(Mx, My), phi * Mx, phi * My
    return phi * (Mx * chieu[0] + My * chieu[1]), phi * Mx, phi * My


def fs_P_khong_doi(S, vl, Pu, Mux, Muy, lc):
    Mux, Muy = abs(Mux), abs(Muy)
    Mu = math.hypot(Mux, Muy)
    if Mu == 0:
        return None
    beta = goc_mo_men(Mux, Muy)
    if Muy == 0:
        theta = 0.0
    elif Mux == 0:
        theta = math.pi / 2
    else:
        def lech_goc(th):
            _, Mx, My = phiM_tai_P(S, vl, Pu, th, None, lc)
            return goc_mo_men(Mx, My) - beta

        theta = chia_doi(lech_goc, 0.0, math.pi / 2, 60)
    M, _, _ = phiM_tai_P(S, vl, Pu, theta, None, lc)
    return M / Mu


def fs_bresler_nghich_dao(S, vl, Pu, Mux, Muy, lc):
    Po, Pn_max, Ast = Po_va_cap(S, vl)
    if Pu <= 0:
        return None
    Rx = fs_tia(S, vl, Pu, Mux, 0.0, lc)["FS"] * Pu
    Ry = fs_tia(S, vl, Pu, 0.0, Muy, lc)["FS"] * Pu
    phiPo = 0.65 * (0.85 * vl["fc"] * (S["Ag"] - Ast) + vl["fy_tinh"] * Ast)
    nghich = 1 / Rx + 1 / Ry - 1 / phiPo
    phiPn = 1 / nghich if nghich > 0 else float("inf")
    return min(phiPn, 0.65 * Pn_max) / Pu


def fs_duong_dong_muc(S, vl, Pu, Mux, Muy, lc, alpha):
    Mux, Muy = abs(Mux), abs(Muy)
    Mnx, _, _ = phiM_tai_P(S, vl, Pu, 0.0, (1.0, 0.0), lc)
    Mny, _, _ = phiM_tai_P(S, vl, Pu, math.pi / 2, (0.0, 1.0), lc)
    if Mnx <= 0 or Mny <= 0:
        return 0.0
    t = (Mux / Mnx) ** alpha + (Muy / Mny) ** alpha
    return None if t == 0 else 1 / t ** (1 / alpha)


def fs_truc_co_dinh(S, vl, Pu, Mux, Muy, lc):
    beta = goc_mo_men(abs(Mux), abs(Muy))
    return fs_tia(S, vl, Pu, Mux, Muy, lc, theta_co_dinh=beta)["FS"]


def goc_luoi(S, u):
    if u >= math.pi / 2 - 1e-12:
        return math.pi / 2
    k = (S["kich_thuoc"]["x"] / S["kich_thuoc"]["y"]) ** 2
    return math.atan(math.tan(u) * k)


def luoi_kinh_tuyen(S, vl, buoc_goc_deg, so_c, lc, c_dau=0.05, c_cuoi=2.0, goc_deu=False):
    tru = lc["L5"] == "A"
    eps_ty = vl["fy_tinh"] / ES
    D = max(S["kich_thuoc"].values())
    cs = [D * c_dau * (c_cuoi / c_dau) ** (j / (so_c - 1)) for j in range(so_c)]
    luoi = []
    n_goc = int(round(90 / buoc_goc_deg))
    for k in range(n_goc + 1):
        u = math.radians(k * buoc_goc_deg)
        th = u if goc_deu else goc_luoi(S, u)
        dong = []
        for c in cs:
            P, Mx, My, et = kha_nang(S, vl, th, c, tru)
            phi = he_so_phi(et, eps_ty, lc)
            dong.append((phi * P, phi * Mx, phi * My))
        luoi.append(dong)
    return luoi


def fs_luoi(S, vl, Pu, Mux, Muy, lc, luoi):
    Mux, Muy = abs(Mux), abs(Muy)
    Mu = math.hypot(Mux, Muy)
    Po, Pn_max, Ast = Po_va_cap(S, vl)
    goc_PM = math.atan2(Pu, Mu)
    beta = goc_mo_men(Mux, Muy)
    he_so, huong = [], []
    for dong in luoi:
        w = [math.atan2(p, math.hypot(mx, my)) for p, mx, my in dong]
        j = next((i for i in range(len(w) - 1) if (w[i] - goc_PM) * (w[i + 1] - goc_PM) <= 0), None)
        if j is None:
            j, t = (0, 0.0) if goc_PM < w[0] else (len(w) - 2, 1.0)
        else:
            t = (goc_PM - w[j]) / (w[j + 1] - w[j]) if w[j + 1] != w[j] else 0.0
        p = [dong[j][i] + t * (dong[j + 1][i] - dong[j][i]) for i in range(3)]
        M = math.hypot(p[1], p[2])
        he_so.append(p[0] / Pu if uu_tien_P(S, Pu, Mu) else M / Mu)
        huong.append(goc_mo_men(p[1], p[2]))
    k = next((i for i in range(len(huong) - 1) if (huong[i] - beta) * (huong[i + 1] - beta) <= 0),
             len(huong) - 2)
    t = (beta - huong[k]) / (huong[k + 1] - huong[k]) if huong[k + 1] != huong[k] else 0.0
    FS = he_so[k] + t * (he_so[k + 1] - he_so[k])
    if Pu > 0:
        FS = min(FS, 0.65 * Pn_max / Pu)
    return FS


def doc_dau_vao(dv):
    vl, td, ct = dv["vat_lieu"], dv["tiet_dien"], dv["cot_thep"]
    g = {"vl": {"fc": vl["fc_MPa"], "fy": vl["fy_MPa"], "fyt": vl.get("fyt_MPa", vl["fy_MPa"]),
                "fy_tinh": min(vl["fy_MPa"], 690.0)},
         "S": tiet_dien(td, ct), "td": td, "ct": ct, "ts": dv.get("tham_so", {}),
         "noi_luc": dv.get("noi_luc", [])}
    return g


def tu_hop(nl):
    P_bot, P_top = nl["P_chan_kN"] * KN, nl["P_dau_kN"] * KN
    return {"ten": nl.get("ten", ""), "Pu": -max(P_bot, P_top, key=abs),
            "M3": (nl["M3_chan_kNm"] * KNM, nl["M3_dau_kNm"] * KNM),
            "M2": (nl["M2_chan_kNm"] * KNM, nl["M2_dau_kNm"] * KNM),
            "V2": max(abs(nl.get("V2_chan_kN", 0)), abs(nl.get("V2_dau_kN", 0))) * KN,
            "V3": max(abs(nl.get("V3_chan_kN", 0)), abs(nl.get("V3_dau_kN", 0))) * KN,
            "T": max(abs(nl.get("T_chan_kNm", 0)), abs(nl.get("T_dau_kNm", 0))) * KNM}


def M1_M2(cap_mo_men):
    a, b = cap_mo_men
    if abs(a) >= abs(b):
        M2, M1 = a, b
    else:
        M2, M1 = b, a
    if M2 == 0:
        return 0.0, 0.0, 0.0
    ti_so = -M1 / M2
    return abs(M1), abs(M2), ti_so


def do_manh_mot_phuong(g, U, truc, lc):
    S, vl, ts = g["S"], g["vl"], g["ts"]
    h = S["kich_thuoc"][truc]
    Ig = S["Ix"] if truc == "x" else S["Iy"]
    cap = U["M3"] if truc == "x" else U["M2"]
    M1, M2, ti_so = M1_M2(cap)
    lu = ts.get("lu_" + truc + "_mm", ts.get("lu_mm", 3000.0))
    k = 1.0 if lc["L11"] == "A" else ts.get("k_" + truc, 1.0)
    r = math.sqrt(Ig / S["Ag"]) if lc["L12"] == "A" else (0.30 * h if S["loai"] == "chu_nhat" else 0.25 * h)
    ti_mang = k * lu / r
    gioi_han = 22.0 if ts.get("khung", "khong_lech") == "lech" else min(34 + 12 * ti_so, 40)
    bo_qua = ti_mang <= gioi_han
    Pu = U["Pu"]
    Ec = 4700 * math.sqrt(vl["fc"])
    beta_dns = ts.get("beta_dns", 0.6) if lc["L10"] == "B" else ts["beta_dns"]
    EI = 0.4 * Ec * Ig / (1 + beta_dns)
    Pc = math.pi ** 2 * EI / (k * lu) ** 2
    M2_min = max(Pu, 0) * (15 + 0.03 * h)
    Cm = 0.6 - 0.4 * ti_so if (lc["L13"] == "A" and M2 > 0) else 1.0
    if Pu <= 0 or bo_qua:
        delta = 1.0
    elif Pu >= 0.75 * Pc:
        delta = float("inf")
    else:
        delta = max(1.0, Cm / (1 - Pu / (0.75 * Pc)))
    Mc = delta * M2
    Mc_min = delta * max(M2, M2_min) if not bo_qua and Pu > 0 else M2
    return {"lu": lu, "k": k, "r": r, "klu_r": ti_mang, "gioi_han": gioi_han, "bo_qua": bo_qua,
            "M1": M1, "M2": M2, "M1_M2": ti_so, "Ec": Ec, "EI": EI, "Pc": Pc, "Cm": Cm, "delta": delta,
            "M2_min": M2_min, "Mc": Mc, "Mc_min": Mc_min, "vuot_1_4": M2 > 0 and Mc > 1.4 * M2}


def cat_mot_phuong(g, U, truc, lc):
    S, vl, td, ct = g["S"], g["vl"], g["td"], g["ct"]
    if truc == "2" and g["ts"].get("loai_cau_kien", "cot") == "vach":
        return None
    fc = vl["fc"]
    fyt = min(vl["fyt"], 420.0)
    if S["loai"] == "chu_nhat":
        h = S["kich_thuoc"]["x"] if truc == "2" else S["kich_thuoc"]["y"]
        bw = S["kich_thuoc"]["y"] if truc == "2" else S["kich_thuoc"]["x"]
        n_nhanh = ct["dai"]["n_nhanh_" + truc]
    else:
        h = bw = td["D_mm"]
        n_nhanh = 2
    d = 0.8 * h if lc["L17"] == "A" else h - td["c_mm"] - ct["dai"]["d_mm"] - ct["d_mm"] / 2
    Vu = U["V2"] if truc == "2" else U["V3"]
    Av = n_nhanh * dien_tich(ct["dai"]["d_mm"])
    s = ct["dai"]["s_mm"]
    Av_min_s = max(0.062 * math.sqrt(fc) * bw / fyt, 0.35 * bw / fyt)
    du_Avmin = Av / s >= Av_min_s
    sqrt_fc = min(math.sqrt(fc), 8.3)
    Ast = S["Ab"] * len(S["thanh"])
    rho_w = 0.5 * Ast / (bw * d)
    Nu = U["Pu"] if lc["L16"] == "A" else min(U["Pu"], 0.0)
    N_hang = min(Nu / (6 * S["Ag"]), 0.05 * fc)
    lam_s = min(1.0, math.sqrt(2 / (1 + 0.004 * d)))
    Vc_a = (0.17 * sqrt_fc + N_hang) * bw * d
    Vc_b = (0.66 * rho_w ** (1 / 3) * sqrt_fc + N_hang) * bw * d
    Vc_c = (0.66 * lam_s * rho_w ** (1 / 3) * sqrt_fc + N_hang) * bw * d
    if du_Avmin:
        Vc = {"A": Vc_a, "B": Vc_b, "C": max(Vc_a, Vc_b)}[lc["L19"]]
    else:
        Vc = Vc_c
    Vc = min(max(Vc, 0.0), 0.42 * sqrt_fc * bw * d)
    Vs = Av * fyt * d / s
    phiVn = 0.75 * (Vc + Vs)
    can_Avmin = Vu > 0.5 * 0.75 * Vc
    Vs_req = max(0.0, Vu / 0.75 - Vc)
    s_max = min(d / 2, 600.0) if Vs_req <= 0.33 * math.sqrt(fc) * bw * d else min(d / 4, 300.0)
    return {"bw": bw, "d": d, "Vu": Vu, "Av": Av, "Av_min_s": Av_min_s, "du_Avmin": du_Avmin, "s": s,
            "KT_s_cat": s <= s_max + 1e-6,
            "rho_w": rho_w, "Nu": Nu, "lam_s": lam_s, "Vc": Vc, "Vs": Vs, "phiVn": phiVn,
            "ti_so": Vu / phiVn if phiVn > 0 else float("inf"),
            "KT_tiet_dien": Vu <= 0.75 * (Vc + 0.66 * math.sqrt(fc) * bw * d),
            "can_Avmin": can_Avmin, "KT_Avmin": du_Avmin or not can_Avmin, "s_max_cat": s_max}


def cat_hai_phuong(r2, r3):
    if r2 is None:
        return {"xet_tuong_tac": False, "tong": None, "dat": r3["ti_so"] <= 1}
    a, b = r2["ti_so"], r3["ti_so"]
    if a <= 0.5 or b <= 0.5:
        return {"xet_tuong_tac": False, "tong": None, "dat": a <= 1 and b <= 1}
    return {"xet_tuong_tac": True, "tong": a + b, "dat": a + b <= 1.5 and a <= 1 and b <= 1}


def xoan_nguong(g, U):
    S, vl = g["S"], g["vl"]
    if S["loai"] == "chu_nhat":
        Acp, pcp = S["Ag"], 2 * (S["kich_thuoc"]["x"] + S["kich_thuoc"]["y"])
    else:
        Acp, pcp = S["Ag"], math.pi * g["td"]["D_mm"]
    sf = math.sqrt(vl["fc"])
    Tth = 0.083 * sf * Acp ** 2 / pcp * math.sqrt(max(0.0, 1 + U["Pu"] / (0.33 * Acp * sf)))
    return {"phiTth": 0.75 * Tth, "can_xet": U["T"] > 0 and U["T"] >= 0.75 * Tth}


def cau_tao(g):
    S, vl, td, ct, ts = g["S"], g["vl"], g["td"], g["ct"], g["ts"]
    la_vach = ts.get("loai_cau_kien", "cot") == "vach"
    Ast = S["Ab"] * len(S["thanh"])
    rho = Ast / S["Ag"]
    db, dw, s = ct["d_mm"], ct["dai"]["d_mm"], ct["dai"]["s_mm"]
    d_agg = ts.get("d_agg_mm", 20.0)
    ds = sorted(math.dist(p, q) for i, p in enumerate(S["thanh"]) for q in S["thanh"][i + 1:])
    khe_min = ds[0] - db if ds else None
    khe_yc = max(40.0, 1.5 * db, 4 / 3 * d_agg)
    khe_dai = s - dw
    canh_min = min(S["kich_thuoc"].values())
    s_dai_max = min(16 * db, 48 * dw, canh_min)
    dw_min = NO13 if db > NO32 + 0.05 else NO10
    if S["loai"] == "chu_nhat" and "toa_do_mm" not in ct:
        lui = td["c_mm"] + dw + db / 2
        b3 = (S["kich_thuoc"]["x"] - 2 * lui) / max(ct["n_theo_t3"] - 1, 1) - db
        b2 = (S["kich_thuoc"]["y"] - 2 * lui) / max(ct["n_theo_t2"] - 1, 1) - db
        khe_mat = max(b3, b2)
        n_yc = {}
        for ten, n, g_mat in (("2", ct["n_theo_t2"], b2), ("3", ct["n_theo_t3"], b3)):
            n_yc[ten] = n if g_mat > 150.0 else (n + 2) // 2
        s_doc = (S["kich_thuoc"]["x"] - 2 * lui) / max(ct["n_theo_t3"] - 1, 1)
    else:
        khe_mat = None
        n_yc = None
        s_doc = None
    r = {"Ast": Ast, "rho": rho, "n_thanh": len(S["thanh"]), "khe_min": khe_min, "khe_yc": khe_yc,
         "KT_khe": khe_min is None or khe_min >= khe_yc - 1e-6, "s_dai_max": s_dai_max,
         "KT_s_dai": s <= s_dai_max + 1e-6, "dw_min": dw_min, "KT_dw": dw >= dw_min - 0.35,
         "khe_mat_max": khe_mat, "can_dai_moi_thanh": khe_mat is not None and khe_mat > 150.0,
         "KT_c": td["c_mm"] >= ts.get("c_yc_mm", (20.0 if db <= 35.8 + 0.1 else 40.0) if la_vach else 40.0), "khe_dai": khe_dai,
         "KT_khe_dai": khe_dai >= 4 / 3 * d_agg - 1e-6, "KT_fy": vl["fy"] <= 690.0,
         "vuot_pham_vi": ts.get("khung", "khong_lech") == "lech" and ts.get("PDelta_ETABS", "co") == "khong"}
    if n_yc is not None:
        for ten in ("2", "3"):
            r["n_giu_yc_" + ten] = n_yc[ten]
            r["KT_giu_thanh_" + ten] = ct["dai"]["n_nhanh_" + ten] >= n_yc[ten]
    if la_vach:
        r["rho_min"] = 0.0012 if (db <= NO16 + 0.1 and vl["fy"] >= 420) else 0.0015
        r["KT_rho"] = rho >= r["rho_min"]
        r["can_dai"] = rho > 0.01
        if s_doc is not None:
            r["s_doc"] = s_doc
            r["s_doc_max"] = min(3 * S["kich_thuoc"]["y"], 450.0)
            r["KT_s_doc"] = s_doc <= r["s_doc_max"] + 1e-6
            r["can_hai_lop"] = S["kich_thuoc"]["y"] > 250.0
        if not r["can_dai"]:
            for k in ("s_dai_max", "KT_s_dai", "dw_min", "KT_dw", "khe_dai", "KT_khe_dai", "khe_mat_max",
                      "can_dai_moi_thanh", "n_giu_yc_2", "n_giu_yc_3", "KT_giu_thanh_2", "KT_giu_thanh_3"):
                r.pop(k, None)
    else:
        r["rho_min"], r["rho_max"] = 0.01, 0.08
        r["KT_rho"] = 0.01 <= rho <= 0.08
        r["KT_so_thanh"] = len(S["thanh"]) >= 4
    return r


def tinh_tu_hop(g, U, lc):
    S, vl = g["S"], g["vl"]
    dx = do_manh_mot_phuong(g, U, "x", lc)
    dy = do_manh_mot_phuong(g, U, "y", lc)
    if lc["L14"] == "A":
        kiem = [(dx["Mc_min"], dy["Mc"]), (dx["Mc"], dy["Mc_min"])]
    else:
        kiem = [(dx["Mc_min"], dy["Mc_min"])]
    if dx["bo_qua"] and dy["bo_qua"]:
        kiem = [(dx["M2"], dy["M2"])]
    if math.isinf(dx["delta"]) or math.isinf(dy["delta"]):
        ket = [{"FS": 0.0, "mat_on_dinh": True}]
    else:
        ket = [fs_tia(S, vl, U["Pu"], mx, my, lc) | {"Mux": mx, "Muy": my} for mx, my in kiem]
    chinh = min(ket, key=lambda r: float("inf") if r["FS"] is None else r["FS"])
    c2 = cat_mot_phuong(g, U, "2", lc)
    c3 = cat_mot_phuong(g, U, "3", lc)
    hai = cat_hai_phuong(c2, c3)
    C = cau_tao(g)
    hai["KT_Cat"] = hai["dat"] and all(c["KT_tiet_dien"] and c["KT_Avmin"] and c["KT_s_cat"]
                                       for c in (c2, c3) if c is not None) and C.get("KT_s_dai", True)
    return {"ten": U["ten"], "Pu": U["Pu"], "do_manh_x": dx, "do_manh_y": dy, "kiem": ket, "nen_uon": chinh,
            "cat_2": c2, "cat_3": c3, "cat_hai_phuong": hai, "xoan": xoan_nguong(g, U)}


def tinh(dv, lc=None):
    lc = MAC_DINH | (dv.get("tham_so_lua_chon") or {}) | (lc or {})
    g = doc_dau_vao(dv)
    Po, Pn_max, Ast = Po_va_cap(g["S"], g["vl"])
    tung = [tinh_tu_hop(g, tu_hop(nl), lc) for nl in g["noi_luc"]]
    return {"Po": Po, "Pn_max": Pn_max, "cau_tao": cau_tao(g), "tu_hop": tung,
            "FS_nho_nhat": min((t["nen_uon"]["FS"] for t in tung if t["nen_uon"]["FS"] is not None),
                               default=None)}


def ket_qua_si(R):
    C = R["cau_tao"]
    out = {"Po_kN": R["Po"] / KN, "phiPn_max_kN": 0.65 * R["Pn_max"] / KN, "FS_nho_nhat": R["FS_nho_nhat"],
           "rho": C["rho"], "Ast_mm2": C["Ast"]}
    if C["khe_min"] is not None:
        out["khe_min_mm"] = C["khe_min"]
    if "s_dai_max" in C:
        out["s_dai_max_mm"] = C["s_dai_max"]
        out["khe_dai_mm"] = C["khe_dai"]
    for ten in ("2", "3"):
        if "n_giu_yc_" + ten in C:
            out["n_giu_yc_" + ten] = C["n_giu_yc_" + ten]
    if "s_doc" in C:
        out["s_doc_mm"] = C["s_doc"]
        out["s_doc_max_mm"] = C["s_doc_max"]
    for t in R["tu_hop"]:
        k = t["ten"]
        n = t["nen_uon"]
        out[k + ".FS"] = n["FS"]
        if len(t["kiem"]) > 1:
            for i, kk in enumerate(t["kiem"]):
                out[f"{k}.FS_kiem{i + 1}"] = kk["FS"]
        if n.get("phi") is not None and n.get("c") is not None:
            out[k + ".theta_deg"] = n["theta_deg"]
            out[k + ".c_mm"] = n["c"]
            out[k + ".eps_t"] = n["eps_t"]
            out[k + ".phi"] = n["phi"]
            out[k + ".phiPn_kN"] = n["phiPn"] / KN
            out[k + ".phiMn3_kNm"] = n["phiMx"] / KNM
            out[k + ".phiMn2_kNm"] = n["phiMy"] / KNM
        if "Mux" in n:
            out[k + ".Mu3_kNm"] = n["Mux"] / KNM
            out[k + ".Mu2_kNm"] = n["Muy"] / KNM
        for truc, ten in (("x", "3"), ("y", "2")):
            d = t["do_manh_" + truc]
            out[f"{k}.klu_r_{ten}"] = d["klu_r"]
            if not d["bo_qua"]:
                out[f"{k}.Pc_{ten}_kN"] = d["Pc"] / KN
                out[f"{k}.Cm_{ten}"] = d["Cm"]
                out[f"{k}.M2min_{ten}_kNm"] = d["M2_min"] / KNM
            if not math.isinf(d["delta"]):
                out[f"{k}.delta_{ten}"] = d["delta"]
                out[f"{k}.Mc_{ten}_kNm"] = d["Mc"] / KNM
        for ten in ("2", "3"):
            c = t["cat_" + ten]
            if c is None:
                continue
            out[f"{k}.Vc{ten}_kN"] = c["Vc"] / KN
            out[f"{k}.Vs{ten}_kN"] = c["Vs"] / KN
            out[f"{k}.phiVn{ten}_kN"] = c["phiVn"] / KN
            out[f"{k}.tiso_V{ten}"] = c["ti_so"]
        out[k + ".phiTth_kNm"] = t["xoan"]["phiTth"] / KNM
    return out


def nhan(R):
    C = R["cau_tao"]
    out = {k: C[k] for k in ("KT_rho", "KT_khe", "KT_s_dai", "KT_dw", "KT_c", "can_dai_moi_thanh", "KT_khe_dai",
                             "KT_fy", "vuot_pham_vi", "KT_giu_thanh_2", "KT_giu_thanh_3", "KT_so_thanh",
                             "can_dai", "KT_s_doc", "can_hai_lop") if k in C}
    for t in R["tu_hop"]:
        k = t["ten"]
        out[k + ".chan_tran"] = bool(t["nen_uon"].get("chan_tran", False))
        out[k + ".mat_on_dinh"] = bool(t["nen_uon"].get("mat_on_dinh", False))
        out[k + ".bo_qua_3"] = t["do_manh_x"]["bo_qua"]
        out[k + ".bo_qua_2"] = t["do_manh_y"]["bo_qua"]
        out[k + ".vuot_1_4_3"] = t["do_manh_x"]["vuot_1_4"]
        out[k + ".vuot_1_4_2"] = t["do_manh_y"]["vuot_1_4"]
        out[k + ".xet_tuong_tac_V"] = t["cat_hai_phuong"]["xet_tuong_tac"]
        out[k + ".KT_Cat2P"] = t["cat_hai_phuong"]["dat"]
        out[k + ".KT_Cat"] = t["cat_hai_phuong"]["KT_Cat"]
        for ten in ("2", "3"):
            c = t["cat_" + ten]
            if c is None:
                continue
            out[f"{k}.can_Avmin_{ten}"] = c["can_Avmin"]
            out[f"{k}.KT_Avmin_{ten}"] = c["KT_Avmin"]
            out[f"{k}.KT_tiet_dien_V{ten}"] = c["KT_tiet_dien"]
            out[f"{k}.KT_s_cat_{ten}"] = c["KT_s_cat"]
        out[k + ".can_xet_xoan"] = t["xoan"]["can_xet"]
    return out


def lam_tron(x, so=5):
    if isinstance(x, float):
        return float(f"{x:.{so}g}")
    return x


def so_ca(duong):
    ca = json.loads(Path(duong).read_text(encoding="utf-8"))
    R = tinh(ca["dau_vao"], ca.get("tham_so_lua_chon"))
    k = {**ket_qua_si(R), **nhan(R)}
    loi = []
    for ten, mg in ca["ket_qua"].items():
        if ten not in k:
            loi.append(f"{ten}: chương trình không có")
            continue
        v, e = k[ten], mg["gia_tri"]
        if isinstance(e, (bool, str)) or e is None:
            if v != e:
                loi.append(f"{ten}: {v} ≠ {e}")
            continue
        ds = mg.get("dung_sai", {})
        lech = abs(v - e)
        ok = lech <= ds["tuyet_doi"] if "tuyet_doi" in ds else lech <= ds.get("tuong_doi", 0.005) * abs(e)
        if not ok:
            loi.append(f"{ten}: {v:.6g} ≠ {e:.6g}")
    return loi


def main(args):
    if len(args) >= 2 and args[0] == "--tinh":
        for p in args[1:]:
            dv = json.loads(Path(p).read_text(encoding="utf-8"))
            lc = dv.get("tham_so_lua_chon")
            dv = dv.get("dau_vao", dv)
            R = tinh(dv, lc)
            out = {k: lam_tron(v) for k, v in {**ket_qua_si(R), **nhan(R)}.items()}
            print(json.dumps({"ca": Path(p).name, "ket_qua": out}, ensure_ascii=False, indent=1))
        return 0
    if not args:
        print("Cach dung: python -I tools/aci/c01_ref.py <ca.json>... | --tinh <file.json>...")
        return 2
    loi_tong = 0
    for p in args:
        try:
            loi = so_ca(p)
        except Exception as e:
            print(f"LOI\t{p}\t{e!r}")
            return 2
        print(("KHOP" if not loi else "LECH") + f"\t{Path(p).name}")
        for l in loi:
            print(f"\t{l}")
        loi_tong += len(loi)
    return 1 if loi_tong else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
