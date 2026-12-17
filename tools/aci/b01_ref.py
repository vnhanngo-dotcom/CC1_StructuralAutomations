import json
import math
import sys
from pathlib import Path

IN = 25.4
PSI = 0.006894757
LB = 0.0044482216
LBIN = 0.00011298483
ES = 29000000.0
ECU = 0.003
NO3, NO4, NO5, NO10 = 9.5 / IN, 12.7 / IN, 15.9 / IN, 32.3 / IN

MAC_DINH = {"L2": "A", "L3": "A", "L4": "A", "L7": "C", "L8": "B", "L9": "C", "L12": "A",
            "L14": "A", "L15": "A", "L20": "A", "L21": "A", "L22": "A"}


def dien_tich(d):
    return math.pi * d * d / 4


def lop_thep(lops, c, dw, s_lop):
    out, y, d_truoc = [], None, None
    for n, d in lops:
        y = c + dw + d / 2 if y is None else y + d_truoc / 2 + s_lop + d / 2
        out.append((n, d, y))
        d_truoc = d
    return out


def tong(lops):
    A = sum(n * dien_tich(d) for n, d, _ in lops)
    if A == 0:
        return 0.0, 0.0
    return A, sum(n * dien_tich(d) * y for n, d, y in lops) / A


def beta1(fc):
    if fc <= 4000:
        return 0.85
    if fc >= 8000:
        return 0.65
    return 0.85 - 0.05 * (fc - 4000) / 1000


def chia_doi(f, a, b, n=200):
    fa = f(a)
    for _ in range(n):
        m = (a + b) / 2
        fm = f(m)
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
    return (a + b) / 2


def doc_dau_vao(dv):
    vl, td, ct, nl = dv["vat_lieu"], dv["tiet_dien"], dv["cot_thep"], dv["noi_luc"]
    ts = dv.get("tham_so", {})
    g = {
        "fc": vl["fc_MPa"] / PSI, "fy": vl["fy_MPa"] / PSI, "fyt": vl["fyt_MPa"] / PSI,
        "b": td["b_mm"] / IN, "h": td["h_mm"] / IN,
        "c_tren": td["c_tren_mm"] / IN, "c_duoi": td["c_duoi_mm"] / IN, "c_ben": td["c_ben_mm"] / IN,
        "s_lop": td["s_lop_mm"] / IN, "L": td.get("L_m", 0) * 1000 / IN,
        "tren": [(n, d / IN) for n, d in ct["tren"]], "duoi": [(n, d / IN) for n, d in ct["duoi"]],
        "n_nhanh": ct["dai"]["n_nhanh"], "dw": ct["dai"]["d_mm"] / IN, "s": ct["dai"]["s_mm"] / IN,
        "dai_kin": ct["dai"].get("kin", True),
        "n_gia": ct.get("gia", {}).get("n_moi_ben", 0), "d_gia": ct.get("gia", {}).get("d_mm", 0) / IN,
        "M_am": nl.get("M3_am_kNm", 0) / LBIN, "M_duong": nl.get("M3_duong_kNm", 0) / LBIN,
        "Vu": abs(nl.get("V2_kN", 0)) / LB, "Tu": abs(nl.get("T_kNm", 0)) / LBIN, "P": nl.get("P_kN", 0) / LB,
        "vong": {k: [m / LBIN for m in v] for k, v in nl.get("vong", {}).items() if not k.startswith("_")},
        "xi": ts.get("xi", 2.0), "k_gioi_han": ts.get("k_gioi_han", 480),
        "d_agg": ts.get("d_agg_mm", 20) / IN, "moi_truong": ts.get("moi_truong", "khong"),
        "L_giang": ts.get("L_giang_m", td.get("L_m", 0)) * 1000 / IN,
        "d_gia_dinh": ts.get("d_gia_dinh_mm", 20) / IN,
    }
    g["tren_l"] = lop_thep(g["tren"], g["c_tren"], g["dw"], g["s_lop"])
    g["duoi_l"] = lop_thep(g["duoi"], g["c_duoi"], g["dw"], g["s_lop"])
    return g


def phia(g, hang):
    if hang == "am":
        return g["tren_l"], g["c_tren"], g["duoi_l"], g["c_duoi"]
    return g["duoi_l"], g["c_duoi"], g["tren_l"], g["c_tren"]


def uon(g, hang, lc):
    keo, c_keo, nen, _ = phia(g, hang)
    Mu = g["M_am"] if hang == "am" else g["M_duong"]
    fc, b, h = g["fc"], g["b"], g["h"]
    fy = min(g["fy"], 100000.0)
    b1 = beta1(fc)
    eps_ty = fy / ES if lc["L4"] == "A" else 0.002
    As, yb = tong(keo)
    Asp, dp = tong(nen)
    d = h - yb if As > 0 else h - c_keo - g["dw"] - g["d_gia_dinh"] / 2
    dt = h - keo[0][2] if keo else d
    r = {"As": As, "d": d, "dt": dt, "As_nen_nhap": Asp, "d_nen": dp, "beta1": b1, "eps_ty": eps_ty, "fy_tinh": fy}
    if lc["L2"] == "C":
        Asp = 0.0
    k = 0.85 * fc * b1 * b

    def can_bang(c):
        fsp = min(fy, ES * ECU * (c - dp) / c)
        return k * c + Asp * (fsp - 0.85 * fc) - As * fy

    if Asp > 0 and lc["L2"] == "B":
        c = (As * fy - Asp * (fy - 0.85 * fc)) / k
        fsp = fy
        if c <= dp:
            Asp, c, fsp = 0.0, As * fy / k, 0.0
    elif Asp > 0:
        c = chia_doi(can_bang, 1e-9, 2 * h)
        if c <= dp:
            Asp, c = 0.0, As * fy / k
        fsp = min(fy, ES * ECU * (c - dp) / c) if Asp > 0 else 0.0
    else:
        c = As * fy / k
        fsp = 0.0
    a = b1 * c
    Mn = 0.85 * fc * b * a * (d - a / 2) + Asp * (fsp - 0.85 * fc) * (d - dp)
    eps_t = ECU * (dt - c) / c if c > 0 else float("inf")
    if eps_t <= eps_ty:
        phi, loai = 0.65, "nen"
    elif eps_t < eps_ty + 0.003:
        phi, loai = (0.65 + 0.25 * (eps_t - eps_ty) / 0.003 if lc["L3"] == "A" else 0.65), "chuyen_tiep"
    else:
        phi, loai = 0.90, "keo"
    phiMn = phi * Mn
    Rn = abs(Mu) / (0.9 * b * d * d)
    can = 1 - 2 * Rn / (0.85 * fc)
    rho_tc = 0.85 * b1 * (fc / fy) * 0.003 / (0.006 + eps_ty)
    if can < 0:
        rho_req, nhan_As = None, "TIET DIEN NHO"
    else:
        rho_req = 0.85 * fc / fy * (1 - math.sqrt(can))
        nhan_As = "CAN THEP NEN" if rho_req > rho_tc else ""
    As_req = rho_req * b * d if rho_req is not None and not nhan_As else None
    fy_min = min(g["fy"], 80000.0)
    As_min = max(3 * math.sqrt(fc) * b * d / fy_min, 200 * b * d / fy_min)
    if Mu == 0:
        KT_Asmin = True
    else:
        KT_Asmin = As >= As_min or (lc["L20"] == "A" and As_req is not None and As >= 4 / 3 * As_req)
    a1 = As * fy / (0.85 * fc * b)
    phiMn1 = 0.9 * As * fy * (d - a1 / 2)
    r.update({"c": c, "a": a, "As_nen_tinh": Asp, "fs_nen": fsp, "Mn": Mn, "eps_t": eps_t, "phi": phi, "loai": loai,
              "phiMn": phiMn, "FS_M": phiMn / abs(Mu) if Mu else None, "KT_tc": eps_t >= eps_ty + 0.003,
              "Rn": Rn, "rho_req": rho_req, "rho_tc": rho_tc, "As_req": As_req, "nhan_As": nhan_As,
              "As_min": As_min, "KT_Asmin": KT_Asmin, "phiMn1": phiMn1,
              "T3_T1": phiMn / phiMn1 if phiMn1 else None, "Mu": Mu})
    return r


def cat(g, U, lc):
    fc, b, h = g["fc"], g["b"], g["h"]
    bw, Ag = b, b * h
    if lc["L8"] == "B":
        d = min(U["am"]["d"], U["duong"]["d"])
        rho_w = min(U["am"]["As"], U["duong"]["As"]) / (bw * d)
    else:
        hang = "am" if lc["L8"] == "A_am" else "duong"
        d = U[hang]["d"]
        rho_w = U[hang]["As"] / (bw * d)
    fyt = min(g["fyt"], 60000.0)
    Av = g["n_nhanh"] * dien_tich(g["dw"])
    s = g["s"]
    Av_min_s = max(0.75 * math.sqrt(fc) * bw / fyt, 50 * bw / fyt)
    KT_Avmin = Av / s >= Av_min_s
    sq = math.sqrt(fc) if KT_Avmin else min(math.sqrt(fc), 100.0)
    Nu = -g["P"]
    Nu_tinh = {"A": 0.0, "B": Nu, "C": min(Nu, 0.0)}[lc["L9"]]
    tn = min(Nu_tinh / (6 * Ag), 0.05 * fc)
    lam_s = min(1.0, math.sqrt(2 / (1 + d / 10)))
    Vc_a = (2 * sq + tn) * bw * d
    Vc_b = (8 * rho_w ** (1 / 3) * sq + tn) * bw * d
    Vc_c = (8 * lam_s * rho_w ** (1 / 3) * sq + tn) * bw * d
    if KT_Avmin:
        Vc = {"A": Vc_a, "B": Vc_b, "C": max(Vc_a, Vc_b)}[lc["L7"]]
    else:
        Vc = Vc_c
    Vc = min(max(Vc, 0.0), 5 * sq * bw * d)
    Vs = Av * fyt * d / s
    phi = 0.75
    phiVn = phi * (Vc + Vs)
    Vu = g["Vu"]
    Vs_req = max(0.0, Vu / phi - Vc)
    Can_Avmin = Vu > phi * math.sqrt(fc) * bw * d
    Av_s_req = max(Vs_req / (fyt * d), Av_min_s if Can_Avmin else 0.0)
    lon = Vs_req > 4 * math.sqrt(fc) * bw * d
    s_max_doc = min(d / 4, 12.0) if lon else min(d / 2, 24.0)
    s_max_ngang = min(d / 2, 12.0) if lon else min(d, 24.0)
    s_ngang = (b - 2 * g["c_ben"] - g["dw"]) / (g["n_nhanh"] - 1) if g["n_nhanh"] > 1 else 0.0
    return {"d": d, "rho_w": rho_w, "fyt_tinh": fyt, "Av": Av, "Av_s": Av / s, "Av_min_s": Av_min_s,
            "KT_Avmin": KT_Avmin, "sqrt_fc": sq, "Nu_tinh": Nu_tinh, "lambda_s": lam_s, "Vc_a": Vc_a, "Vc_b": Vc_b,
            "Vc_c": Vc_c, "Vc": Vc, "Vs": Vs, "phiVn": phiVn, "FS_V": phiVn / Vu if Vu else None,
            "KT_tiet_dien": Vu <= phi * (Vc + 8 * math.sqrt(fc) * bw * d), "Can_Avmin": Can_Avmin,
            "Vs_req": Vs_req, "Av_s_req": Av_s_req, "s_max_doc": s_max_doc, "s_ngang": s_ngang,
            "s_max_ngang": s_max_ngang, "KT_s": s <= s_max_doc and s_ngang <= s_max_ngang,
            "phiVn1": 0.75 * (2 * math.sqrt(fc) * bw * d + Av * fyt * d / s)}


def xoan(g, U, V, lc):
    fc, b, h = g["fc"], g["b"], g["h"]
    bw, Ag = b, b * h
    Acp, pcp = b * h, 2 * (b + h)
    sq = min(math.sqrt(fc), 100.0)
    Nu_tinh = V["Nu_tinh"]
    kN = math.sqrt(1 + Nu_tinh / (4 * Ag * sq)) if Nu_tinh else 1.0
    Tth = sq * Acp ** 2 / pcp * kN
    phi = 0.75
    Tu = g["Tu"]
    r = {"Acp": Acp, "pcp": pcp, "k_N": kN, "Tth": Tth, "phiTth": phi * Tth, "Can_xoan": Tu >= phi * Tth}
    Tcr = 4 * sq * Acp ** 2 / pcp * kN
    Tu_tk = min(Tu, phi * Tcr) if lc["L12"] == "B" else Tu
    dw, s = g["dw"], g["s"]
    x1 = b - 2 * g["c_ben"] - dw
    y1 = h - g["c_tren"] - g["c_duoi"] - dw
    Aoh, ph = x1 * y1, 2 * (x1 + y1)
    Ao = 0.85 * Aoh
    d = V["d"]
    trai = math.sqrt((g["Vu"] / (bw * d)) ** 2 + (Tu_tk * ph / (1.7 * Aoh ** 2)) ** 2)
    phai = phi * (V["Vc"] / (bw * d) + 8 * math.sqrt(fc))
    fyt_T, fy_T = min(g["fyt"], 60000.0), min(g["fy"], 60000.0)
    At_s = Tu_tk / (phi * 2 * Ao * fyt_T)
    Av_s_V = V["Vs_req"] / (V["fyt_tinh"] * d)
    mot_nhanh = At_s + Av_s_V / g["n_nhanh"]
    Ab = dien_tich(dw)
    dai_min = max(0.75 * math.sqrt(fc) * bw / fyt_T, 50 * bw / fyt_T)
    Al_req = Tu_tk * ph / (phi * 2 * Ao * fy_T)
    Al_min = min(5 * math.sqrt(fc) * Acp / fy_T - At_s * ph * fyt_T / fy_T,
                 5 * math.sqrt(fc) * Acp / fy_T - (25 * bw / fyt_T) * ph * fyt_T / fy_T)
    Al_can = max(Al_req, Al_min)
    As_ben = 2 * g["n_gia"] * dien_tich(g["d_gia"])
    if lc["L14"] == "A":
        ra, rd = U["am"]["As_req"], U["duong"]["As_req"]
        ra = 0.0 if U["am"]["Mu"] == 0 else ra
        rd = 0.0 if U["duong"]["Mu"] == 0 else rd
        Al_prov = None if ra is None or rd is None else U["am"]["As"] + U["duong"]["As"] + As_ben - ra - rd
    else:
        Al_prov = As_ben
    s_doc_cao = y1 / (g["n_gia"] + 1)
    n_t = g["tren"][0][0] if g["tren"] else 0
    n_d = g["duoi"][0][0] if g["duoi"] else 0
    s_doc_rong = max(x1 / (n_t - 1) if n_t > 1 else x1, x1 / (n_d - 1) if n_d > 1 else x1)
    d_goc = min([x[0][1] for x in (g["tren"], g["duoi"]) if x] or [0.0])
    d_nho = min(d_goc, g["d_gia"]) if g["n_gia"] else d_goc
    r.update({"Tcr": Tcr, "Tu_tk": Tu_tk, "x1": x1, "y1": y1, "Aoh": Aoh, "ph": ph, "Ao": Ao,
              "v_trai": trai, "v_phai": phai, "KT_tiet_dien_T": trai <= phai, "At_s_req": At_s,
              "Av_s_V": Av_s_V, "Can_mot_nhanh": mot_nhanh, "FS_dai_TV": (Ab / s) / mot_nhanh if mot_nhanh else None,
              "KT_dai_min_T": g["n_nhanh"] * Ab / s >= dai_min, "s_max_T": min(ph / 8, 12.0),
              "KT_s_T": s <= min(ph / 8, 12.0), "Al_req": Al_req, "Al_min": Al_min, "Al_can": Al_can,
              "As_ben": As_ben, "Al_prov": Al_prov, "FS_Al": Al_prov / Al_can if Al_prov is not None and Al_can > 0 else None,
              "s_doc_cao": s_doc_cao, "s_doc_rong": s_doc_rong,
              "KT_cau_tao_doc": s_doc_cao <= 12 and s_doc_rong <= 12 and d_nho >= max(0.042 * s, 0.375),
              "Dai_kin": g["dai_kin"]})
    return r


def tiet_dien_nut(b, As, d, Asp, dp, n):
    def giai(Asp):
        A = b / 2
        B = (n - 1) * Asp + n * As
        C = -((n - 1) * Asp * dp + n * As * d)
        return (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A)
    kd = giai(Asp)
    if Asp > 0 and kd <= dp:
        Asp = 0.0
        kd = giai(0.0)
    Icr = b * kd ** 3 / 3 + n * As * (d - kd) ** 2 + (n - 1) * Asp * (kd - dp) ** 2
    return kd, Icr


def Ie_tinh(Ma, Mcr, Icr, Ig):
    Ma = abs(Ma)
    if Ma <= 2 / 3 * Mcr:
        return Ig
    return min(Ig, Icr / (1 - (2 / 3 * Mcr / Ma) ** 2 * (1 - Icr / Ig)))


def vong(g, lc):
    if "TT" not in g["vong"]:
        return None
    fc, b, h, L = g["fc"], g["b"], g["h"], g["L"]
    Ec = 57000 * math.sqrt(fc)
    n = ES / Ec
    fr = 7.5 * math.sqrt(fc)
    Ig, yt = b * h ** 3 / 12, h / 2
    Mcr = fr * Ig / yt
    As, yb = tong(g["duoi_l"])
    Asp, dp = tong(g["tren_l"])
    d = h - yb
    kd, Icr = tiet_dien_nut(b, As, d, Asp, dp, n)
    MA, MC, MB = g["vong"]["TT"]
    Ie_mid = Ie_tinh(MC, Mcr, Icr, Ig)
    Ie = Ie_mid
    r = {"Ec": Ec, "n": n, "fr": fr, "Ig": Ig, "Mcr": Mcr, "kd": kd, "Icr": Icr, "Ie_mid": Ie_mid}
    if lc["L15"] == "B":
        At, ybt = tong(g["tren_l"])
        Ab_, db = tong(g["duoi_l"])
        kdA, IcrA = tiet_dien_nut(b, At, h - ybt, Ab_, db, n)
        Ie_A = Ie_tinh(MA, Mcr, IcrA, Ig)
        Ie_B = Ie_tinh(MB, Mcr, IcrA, Ig)
        Ie = (Ie_mid + (Ie_A + Ie_B) / 2) / 2
        r.update({"Ie_A": Ie_A, "Ie_B": Ie_B})

    def delta(M, I):
        return 5 * L * L / (48 * Ec * I) * (M[1] + 0.1 * (M[0] + M[2]))

    D_TT = delta(g["vong"]["TT"], Ie)
    Ie_DH = Ie if lc["L21"] == "A" else Ie_tinh(g["vong"]["DH"][1], Mcr, Icr, Ig)
    D_DH = delta(g["vong"]["DH"], Ie_DH)
    if lc["L22"] == "B" and "D" in g["vong"]:
        D_L = D_TT - delta(g["vong"]["D"], Ie)
    else:
        D_L = D_TT - D_DH
    rho_p = Asp / (b * d)
    lam = g["xi"] / (1 + 50 * rho_p)
    D_sau = lam * D_DH + D_L
    fs_dv = n * MC * (d - kd) / Icr if Icr else None
    r.update({"Ie": Ie, "Ie_DH": Ie_DH, "Delta_TT": D_TT, "Delta_DH": D_DH, "Delta_L": D_L, "rho_p": rho_p,
              "lambda_Delta": lam, "Delta_sau": D_sau, "gh_L": L / 360, "gh_sau": L / g["k_gioi_han"],
              "KT_L": D_L <= L / 360, "KT_sau": D_sau <= L / g["k_gioi_han"], "fs_su_dung": fs_dv,
              "fs_2_3fy": 2 / 3 * g["fy"]})
    return r


def cover_yc(moi_truong, d):
    if moi_truong == "dat":
        return 3.0
    if moi_truong == "ngoai_troi":
        return 1.5 if d <= NO5 + 1e-9 else 2.0
    return 1.5


def cau_tao(g, U):
    b, dw = g["b"], g["dw"]
    mt = g["moi_truong"]
    d_tren = max((d for _, d in g["tren"]), default=0.0)
    d_duoi = max((d for _, d in g["duoi"]), default=0.0)
    d_ben = max(d_tren, d_duoi, g["d_gia"])
    cover = {}
    for mat, c, dl in (("tren", g["c_tren"], d_tren), ("duoi", g["c_duoi"], d_duoi), ("ben", g["c_ben"], d_ben)):
        cover[mat] = c >= cover_yc(mt, dw) and c + dw >= cover_yc(mt, dl)
    s_ho = {}
    for ten in ("tren", "duoi"):
        for i, (n, d) in enumerate(g[ten]):
            if n > 1:
                sh = (b - 2 * g["c_ben"] - 2 * dw - n * d) / (n - 1)
                s_ho[f"{ten}_{i + 1}"] = (sh, sh >= max(1.0, d, 4 / 3 * g["d_agg"]))
    nut = {}
    fs = 2 / 3 * g["fy"]
    for hang in ("am", "duong"):
        keo, c_keo, _, _ = phia(g, hang)
        if U[hang]["Mu"] == 0 or not keo:
            continue
        cc = c_keo + dw
        smax = min(15 * (40000 / fs) - 2.5 * cc, 12 * (40000 / fs))
        n1, d1 = keo[0][0], keo[0][1]
        s1 = (b - 2 * g["c_ben"] - 2 * dw - d1) / (n1 - 1) if n1 > 1 else b
        nut[hang] = {"fs": fs, "cc": cc, "s_max_nut": smax, "s_lop1": s1, "KT_nut": s1 <= smax}
    can_gia = g["h"] > 36.0
    gia = None
    if can_gia:
        cc = g["c_ben"] + dw
        smax = min(15 * (40000 / fs) - 2.5 * cc, 12 * (40000 / fs))
        sg = (g["h"] - g["c_tren"] - g["c_duoi"] - 2 * dw) / (g["n_gia"] + 1) if g["n_gia"] else None
        gia = {"s_gia": sg, "s_max": smax, "KT_gia": sg is not None and sg <= smax}
    dai_nen = {}
    for hang in ("am", "duong"):
        u = U[hang]
        if u["As_nen_tinh"] > 0:
            _, _, nen, _ = phia(g, hang)
            d_doc = min(d for _, d, _ in nen)
            d_max = max(d for _, d, _ in nen)
            co = dw >= (NO3 - 1e-9 if d_max <= NO10 + 1e-9 else NO4 - 1e-9)
            smax = min(16 * d_doc, 48 * dw, min(b, g["h"]))
            dai_nen[hang] = {"KT_co_dai": co, "s_max": smax, "KT_s": g["s"] <= smax}
    return {"cover": cover, "s_ho": s_ho, "KT_s_lop": g["s_lop"] >= 1.0, "nut": nut, "Can_gia": can_gia,
            "gia": gia, "dai_nen": dai_nen, "KT_giang": g["L_giang"] <= 50 * b}


def tinh(dv, lc=None):
    lc = {**MAC_DINH, **(lc or {})}
    g = doc_dau_vao(dv)
    U = {h: uon(g, h, lc) for h in ("am", "duong")}
    V = cat(g, U, lc)
    T = xoan(g, U, V, lc)
    D = vong(g, lc)
    C = cau_tao(g, U)
    Pu = max(-g["P"], 0.0)
    return {"g": g, "uon": U, "cat": V, "xoan": T, "vong": D, "cau_tao": C,
            "Pu_0_1fcAg": Pu / (0.1 * g["fc"] * g["b"] * g["h"])}


def ket_qua_si(R):
    U, V, T, D = R["uon"], R["cat"], R["xoan"], R["vong"]
    k = {}
    for h in ("am", "duong"):
        u = U[h]
        k[f"{h}_c_mm"] = u["c"] * IN
        k[f"{h}_eps_t"] = u["eps_t"]
        k[f"{h}_phi"] = u["phi"]
        k[f"{h}_fs_nen_MPa"] = u["fs_nen"] * PSI
        k[f"{h}_phiMn_kNm"] = u["phiMn"] * LBIN
        if u["FS_M"] is not None:
            k[f"{h}_FS_M"] = u["FS_M"]
        if u["As_req"] is not None and u["Mu"]:
            k[f"{h}_As_req_mm2"] = u["As_req"] * IN * IN
        k[f"{h}_As_min_mm2"] = u["As_min"] * IN * IN
    k["d_cat_mm"] = V["d"] * IN
    k["rho_w"] = V["rho_w"]
    k["lambda_s"] = V["lambda_s"]
    k["Vc_kN"] = V["Vc"] * LB
    k["Vs_kN"] = V["Vs"] * LB
    k["phiVn_kN"] = V["phiVn"] * LB
    if V["FS_V"] is not None:
        k["FS_V"] = V["FS_V"]
    k["Av_s_req_mm2_mm"] = V["Av_s_req"] * IN
    k["s_max_doc_mm"] = V["s_max_doc"] * IN
    k["phiTth_kNm"] = T["phiTth"] * LBIN
    if T["Can_xoan"]:
        k["At_s_req_mm2_mm"] = T["At_s_req"] * IN
        k["FS_dai_TV"] = T["FS_dai_TV"]
        k["Al_req_mm2"] = T["Al_req"] * IN * IN
        k["Al_can_mm2"] = T["Al_can"] * IN * IN
        if T["FS_Al"] is not None:
            k["FS_Al"] = T["FS_Al"]
        k["v_trai_MPa"] = T["v_trai"] * PSI
        k["v_phai_MPa"] = T["v_phai"] * PSI
    if D:
        k["Mcr_kNm"] = D["Mcr"] * LBIN
        k["Icr_mm4"] = D["Icr"] * IN ** 4
        k["Ie_mm4"] = D["Ie"] * IN ** 4
        k["Delta_TT_mm"] = D["Delta_TT"] * IN
        k["Delta_L_mm"] = D["Delta_L"] * IN
        k["Delta_sau_mm"] = D["Delta_sau"] * IN
    return k


def nhan(R):
    U, V, T, D, C = R["uon"], R["cat"], R["xoan"], R["vong"], R["cau_tao"]
    k = {}
    for h in ("am", "duong"):
        k[f"{h}_loai"] = U[h]["loai"]
        k[f"{h}_KT_tc"] = U[h]["KT_tc"]
        k[f"{h}_KT_Asmin"] = U[h]["KT_Asmin"]
        k[f"{h}_nhan_As"] = U[h]["nhan_As"]
    k.update({"KT_Avmin": V["KT_Avmin"], "Can_Avmin": V["Can_Avmin"], "KT_tiet_dien_V": V["KT_tiet_dien"],
              "KT_s": V["KT_s"], "Can_xoan": T["Can_xoan"]})
    if T["Can_xoan"]:
        k.update({"KT_tiet_dien_T": T["KT_tiet_dien_T"], "KT_dai_min_T": T["KT_dai_min_T"], "KT_s_T": T["KT_s_T"],
                  "KT_cau_tao_doc": T["KT_cau_tao_doc"]})
    if D:
        k.update({"KT_L": D["KT_L"], "KT_sau": D["KT_sau"]})
    k["KT_cover"] = all(C["cover"].values())
    k["KT_s_ho"] = all(v[1] for v in C["s_ho"].values())
    k["KT_nut"] = all(v["KT_nut"] for v in C["nut"].values())
    k["Can_gia"] = C["Can_gia"]
    k["vuot_pham_vi_P"] = R["Pu_0_1fcAg"] >= 1
    return k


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
    if args and args[0] == "--tinh":
        for p in args[1:]:
            ca = json.loads(Path(p).read_text(encoding="utf-8"))
            R = tinh(ca["dau_vao"], ca.get("tham_so_lua_chon"))
            out = {k: lam_tron(v) for k, v in {**ket_qua_si(R), **nhan(R)}.items()}
            print(json.dumps({"ca": Path(p).name, "ket_qua": out}, ensure_ascii=False, indent=1))
        return 0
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
