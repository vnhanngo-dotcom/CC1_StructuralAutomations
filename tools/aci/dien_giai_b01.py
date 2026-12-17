import math

import b01_ref as r

IN, PSI, LB, LBIN = r.IN, r.PSI, r.LB, r.LBIN


def s(x, n=3):
    if x is None:
        return "—"
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",")


def Ld(x, n=3):
    return f"{s(x, n)} in ({s(x * IN, 1)} mm)"


def Ar(x, n=3):
    return f"{s(x, n)} in² ({s(x * IN * IN, 0)} mm²)"


def Ap(x):
    return f"{s(x, 5)} in²/in ({s(x * IN, 4)} mm²/mm)"


def St(x, n=0):
    return f"{s(x, n)} psi ({s(x * PSI, 2)} MPa)"


def Fo(x):
    return f"{s(x, 0)} lb ({s(x * LB, 1)} kN)"


def Mo(x):
    return f"{s(x, 0)} lb·in ({s(x * LBIN, 2)} kN·m)"


def In4(x):
    return f"{s(x, 0)} in⁴ ({s(x * IN ** 4 / 1e9, 4)}·10⁹ mm⁴)"


def trich(hang):
    out = ["| Đại lượng | Công thức (lb, in, psi) | Điều khoản | Trang PDF |", "|---|---|---|---|"]
    out += [f"| {a} | `{b}` | {c} | {d} |" for a, b, c, d in hang]
    return "\n".join(out) + "\n"


def khoi(tieu_de, trich_dan, thay_so):
    return "\n".join([f"### {tieu_de}", "", "Công thức và trích dẫn:", "", trich(trich_dan),
                      "Thay số:", ""] + [f"- {x}" for x in thay_so]) + "\n"


def dau_vao_uon(g, u, ten_keo, ten_nen):
    return (f"Đầu vào: b = {Ld(g['b'])}; h = {Ld(g['h'])}; f'c = {St(g['fc'])}; fy = {St(u['fy_tinh'])}; "
            f"As ({ten_keo}) = {Ar(u['As'])}; d = {Ld(u['d'])}; dt = {Ld(u['dt'])}; "
            f"As' ({ten_nen}) = {Ar(u['As_nen_nhap'])}; d' = {Ld(u['d_nen'])}; Es = 29 000 000 psi")


def dg_L2(R2, RB, RC):
    g, u = R2["g"], R2["uon"]["duong"]
    fc, b, fy, b1 = g["fc"], g["b"], u["fy_tinh"], u["beta1"]
    As, Asp, dp, d = u["As"], u["As_nen_nhap"], u["d_nen"], u["d"]
    k = 0.85 * fc * b1 * b
    cY = (As * fy - Asp * (fy - 0.85 * fc)) / k
    eY = 0.003 * (cY - dp) / cY
    A, B, C = k, Asp * (87000 - 0.85 * fc) - As * fy, -87000 * Asp * dp
    cE = (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A)
    fsp = min(fy, 87000 * (cE - dp) / cE)
    a = b1 * cE
    M1 = 0.85 * fc * b * a * (d - a / 2)
    M2 = Asp * (fsp - 0.85 * fc) * (d - dp)
    uB, uC = RB["uon"]["duong"], RC["uon"]["duong"]
    td = [
        ("β1", "0,85 khi 2500 ≤ f'c ≤ 4000; 0,85 − 0,05·(f'c − 4000)/1000 khi 4000 < f'c < 8000; 0,65 khi f'c ≥ 8000", "Bảng 22.2.2.4.3", "401"),
        ("εcu, khối ứng suất", "εcu = 0,003; ứng suất 0,85·f'c trên chiều cao a = β1·c", "§22.2.2.1, §22.2.2.4.1", "400"),
        ("εty", "fy/Es (L4-A); Es = 29 000 000 psi", "§21.2.2.1, §20.2.2.2", "394, 376"),
        ("c_Y (thép nén chảy)", "[As·fy − As'·(fy − 0,85·f'c)] / (0,85·f'c·β1·b)", "Cân bằng lực, §22.2", "400–401"),
        ("c_E (thép nén chưa chảy)", "A·c² + B·c + C = 0; A = 0,85·f'c·β1·b; B = As'·(87 000 − 0,85·f'c) − As·fy; C = −87 000·As'·d'", "§22.2, §20.2.2.1 (fs' = Es·εs')", "400, 375"),
        ("fs'", "min(fy; 87 000·(c − d')/c)", "§20.2.2.1", "375"),
        ("Mn", "0,85·f'c·b·a·(d − a/2) + As'·(fs' − 0,85·f'c)·(d − d')", "§22.3.1.1, §22.2", "401"),
        ("εt, φ", "εt = 0,003·(dt − c)/c; φ theo Bảng 21.2.2", "§21.2.2, Bảng 21.2.2", "395"),
    ]
    ts = [
        dau_vao_uon(g, u, "dưới, kéo", "trên, nén"),
        f"β1 = {s(b1, 3)}; εty = {s(fy, 0)}/29 000 000 = {s(u['eps_ty'], 5)}",
        f"**A, bước 11:** c_Y = [{s(As, 3)}·{s(fy, 0)} − {s(Asp, 3)}·({s(fy, 0)} − 0,85·{s(fc, 0)})] / (0,85·{s(fc, 0)}·{s(b1, 3)}·{s(b, 3)}) = {Ld(cY)}",
        f"**A, bước 12:** εs' = 0,003·({s(cY, 3)} − {s(dp, 3)})/{s(cY, 3)} = {s(eY, 5)} {'≥' if eY >= u['eps_ty'] else '<'} εty = {s(u['eps_ty'], 5)} → "
        + ("thép nén chảy, dùng c_Y" if eY >= u["eps_ty"] else "thép nén chưa chảy, giải bước 13"),
        f"**A, bước 13:** A = {s(A, 1)}; B = {s(B, 1)}; C = {s(C, 1)} → c = [−B + √(B² − 4·A·C)]/(2·A) = {Ld(cE)}. Chương trình (chia đôi): {Ld(u['c'])}",
        f"**A, bước 16:** fs' = 87 000·({s(cE, 3)} − {s(dp, 3)})/{s(cE, 3)} = {St(fsp)}",
        f"**A, bước 15, 17:** a = {s(b1, 3)}·{s(cE, 3)} = {Ld(a)}; Mn = 0,85·{s(fc, 0)}·{s(b, 3)}·{s(a, 3)}·({s(d, 3)} − {s(a, 3)}/2) + {s(Asp, 3)}·({s(fsp, 0)} − 0,85·{s(fc, 0)})·({s(d, 3)} − {s(dp, 3)}) = {s(M1, 0)} + {s(M2, 0)} = {Mo(M1 + M2)}",
        f"**A, bước 18–21:** εt = 0,003·({s(u['dt'], 3)} − {s(u['c'], 3)})/{s(u['c'], 3)} = {s(u['eps_t'], 5)}; φ = {s(u['phi'], 4)}; φMn = {Mo(u['phiMn'])}",
        f"**B:** c = c_Y = {Ld(uB['c'])}, fs' = fy → Mn = {Mo(uB['Mn'])}, φMn = {Mo(uB['phiMn'])}",
        f"**C:** As' = 0 → c = As·fy/(0,85·f'c·β1·b) = {Ld(uC['c'])}; εt = {s(uC['eps_t'], 5)} → {uC['loai']}, φ = {s(uC['phi'], 4)}; φMn = {Mo(uC['phiMn'])}",
    ]
    return khoi("Công thức L2 — thay số CK02, hàng M dương", td, ts)


def dg_L3(R6, R6B):
    u, ub = R6["uon"]["duong"], R6B["uon"]["duong"]
    td = [
        ("εt", "0,003·(dt − c)/c", "§21.2.2, Hình R21.2.2a", "395"),
        ("φ (cột Other)", "εt ≤ εty: 0,65; εty < εt < εty + 0,003: 0,65 + 0,25·(εt − εty)/0,003; εt ≥ εty + 0,003: 0,90", "Bảng 21.2.2", "395"),
        ("εty", "A: fy/Es; B: 0,002 (cho phép với Grade 60)", "§21.2.2.1", "394"),
        ("Kéo khống chế", "εt ≥ εty + 0,003", "§9.3.3.1", "132"),
    ]
    ts = [
        dau_vao_uon(R6["g"], u, "dưới, 2 lớp", "trên"),
        f"c = {Ld(u['c'])}; εt = 0,003·({s(u['dt'], 3)} − {s(u['c'], 3)})/{s(u['c'], 3)} = {s(u['eps_t'], 5)}",
        f"**L4-A:** εty = {s(u['eps_ty'], 5)}; εty + 0,003 = {s(u['eps_ty'] + 0.003, 5)} > εt → chuyển tiếp, không đạt §9.3.3.1",
        f"**L3-A:** φ = 0,65 + 0,25·({s(u['eps_t'], 5)} − {s(u['eps_ty'], 5)})/0,003 = {s(u['phi'], 4)}; φMn = {s(u['phi'], 4)}·{s(u['Mn'], 0)} = {Mo(u['phiMn'])}",
        f"**L3-B:** φ = 0,65 → φMn = {Mo(0.65 * u['Mn'])}",
        f"**L4-B:** εty = 0,002 → φ = 0,65 + 0,25·({s(ub['eps_t'], 5)} − 0,002)/0,003 = {s(ub['phi'], 4)}",
    ]
    return khoi("Công thức L3, L4 — thay số CK06, hàng M dương", td, ts)


def dg_L7(R4, R7):
    g, v = R4["g"], R4["cat"]
    bw, d, sq = g["b"], v["d"], v["sqrt_fc"]
    v7, g7 = R7["cat"], R7["g"]
    td = [
        ("Av,min/s", "max(0,75·√f'c·bw/fyt; 50·bw/fyt)", "Bảng 9.6.3.4(a), (b)", "140"),
        ("√f'c", "Không giới hạn khi Av ≥ Av,min; ngược lại ≤ 100 psi", "§22.5.3.1, §22.5.3.2", "405"),
        ("Vc (a)", "[2·λ·√f'c + Nu/(6·Ag)]·bw·d, dùng khi Av ≥ Av,min", "Bảng 22.5.5.1(a)", "406"),
        ("Vc (b)", "[8·λ·ρw^(1/3)·√f'c + Nu/(6·Ag)]·bw·d, dùng khi Av ≥ Av,min", "Bảng 22.5.5.1(b)", "406"),
        ("Vc (c)", "[8·λs·λ·ρw^(1/3)·√f'c + Nu/(6·Ag)]·bw·d, dùng khi Av < Av,min", "Bảng 22.5.5.1(c)", "406"),
        ("λs", "√(2/(1 + d/10)) ≤ 1, d tính bằng in", "(22.5.5.1.3)", "407"),
        ("Giới hạn Vc", "0 ≤ Vc ≤ 5·λ·√f'c·bw·d", "§22.5.5.1.1", "407"),
    ]
    ts = [
        f"CK04: bw = {Ld(bw)}; d = {Ld(d)}; f'c = {St(g['fc'])}, √f'c = {s(sq, 3)}; fyt = {St(v['fyt_tinh'])}; ρw = {s(v['rho_w'] * 100, 3)} %",
        f"Av,min/s = max(0,75·{s(sq, 3)}·{s(bw, 3)}/{s(v['fyt_tinh'], 0)}; 50·{s(bw, 3)}/{s(v['fyt_tinh'], 0)}) = {Ap(v['Av_min_s'])}; Av/s = {Ap(v['Av_s'])} → {'Av ≥ Av,min' if v['KT_Avmin'] else 'Av < Av,min'}",
        f"(a): 2·{s(sq, 3)}·{s(bw, 3)}·{s(d, 3)} = {Fo(v['Vc_a'])}",
        f"(b): 8·{s(v['rho_w'], 5)}^(1/3)·{s(sq, 3)}·{s(bw, 3)}·{s(d, 3)} = 8·{s(v['rho_w'] ** (1 / 3), 4)}·… = {Fo(v['Vc_b'])}",
        f"Giới hạn 5·√f'c·bw·d = {Fo(5 * sq * bw * d)}; C = max(a, b) = {Fo(v['Vc'])}",
        "Ngưỡng (b) > (a): 8·ρw^(1/3) > 2 ⇔ ρw^(1/3) > 0,25 ⇔ ρw > 0,25³ = 1/64 = 1,5625 % (không phụ thuộc f'c, bw, d vì hai công thức cùng nhân √f'c·bw·d)",
        f"CK07 (Av < Av,min): Av/s = {Ap(v7['Av_s'])} < {Ap(v7['Av_min_s'])}; √f'c = min({s(math.sqrt(g7['fc']), 3)}; 100) = {s(v7['sqrt_fc'], 3)}; "
        f"λs = √(2/(1 + {s(v7['d'], 3)}/10)) = {s(v7['lambda_s'], 4)}; Vc(c) = 8·{s(v7['lambda_s'], 4)}·{s(v7['rho_w'] ** (1 / 3), 4)}·{s(v7['sqrt_fc'], 3)}·{s(g7['b'], 3)}·{s(v7['d'], 3)} = {Fo(v7['Vc_c'])}",
    ]
    return khoi("Công thức L7 — thay số CK04 (và CK07 cho Bảng 22.5.5.1(c))", td, ts)


def dg_L8(R2):
    U, v, g = R2["uon"], R2["cat"], R2["g"]
    td = [
        ("d", "Từ mép nén tới trọng tâm thép kéo", "§2.2 (ký hiệu d)", "—"),
        ("ρw", "As/(bw·d)", "Bảng 22.5.5.1 (ký hiệu)", "406"),
        ("L8-B", "d = min(d_trên, d_dưới); ρw = min(As_trên, As_dưới)/(bw·d)", "Lựa chọn của bảng tính", "—"),
    ]
    dt, dd = U["am"]["d"], U["duong"]["d"]
    At, Ad = U["am"]["As"], U["duong"]["As"]
    ts = [
        f"CK02: thép trên kéo (hàng M âm) As = {Ar(At)}, d_trên = {Ld(dt)}; thép dưới kéo (hàng M dương) As = {Ar(Ad)}, d_dưới = {Ld(dd)}",
        f"**B:** d = min = {Ld(min(dt, dd))}; ρw = {s(min(At, Ad), 3)}/({s(g['b'], 3)}·{s(min(dt, dd), 3)}) = {s(v['rho_w'] * 100, 3)} %",
        f"**A_am:** ρw = {s(At, 3)}/({s(g['b'], 3)}·{s(dt, 3)}) = {s(At / (g['b'] * dt) * 100, 3)} %",
        f"**A_duong:** ρw = {s(Ad, 3)}/({s(g['b'], 3)}·{s(dd, 3)}) = {s(Ad / (g['b'] * dd) * 100, 3)} % > 1,5625 % → (b) lớn hơn (a) khi L7 = C",
    ]
    return khoi("Công thức L8 — thay số CK02", td, ts)


def dg_L9(R1B, R5):
    g1, v1 = R1B["g"], R1B["cat"]
    g5, v5, t5x = R5["g"], R5["cat"], R5["xoan"]
    Ag1, Ag5 = g1["b"] * g1["h"], g5["b"] * g5["h"]
    td = [
        ("Nu", "−P (ETABS âm là nén; ACI Nu dương là nén)", "Bảng 22.5.5.1, chú thích [1]", "406"),
        ("Số hạng lực dọc", "Nu/(6·Ag) ≤ 0,05·f'c", "Bảng 22.5.5.1, §22.5.5.1.2", "406–407"),
        ("k_N trong Tth, Tcr", "√(1 + Nu/(4·Ag·λ·√f'c))", "Bảng 22.7.4.1(a)(c), Bảng 22.7.5.1(c)", "426"),
        ("Tth", "λ·√f'c·(Acp²/pcp)·k_N", "Bảng 22.7.4.1(a)", "426"),
    ]
    t1 = v1["Nu_tinh"] / (6 * Ag1)
    t5 = v5["Nu_tinh"] / (6 * Ag5)
    ts = [
        f"CK01 phương án B: Nu = +{Fo(v1['Nu_tinh'])} (nén); Nu/(6·Ag) = {s(v1['Nu_tinh'], 0)}/(6·{s(Ag1, 2)}) = {St(t1, 2)} ≤ 0,05·f'c = {St(0.05 * g1['fc'], 1)}; "
        f"Vc(a) = (2·{s(v1['sqrt_fc'], 3)} + {s(t1, 2)})·{s(g1['b'], 3)}·{s(v1['d'], 3)} = {Fo(v1['Vc_a'])}",
        f"CK05 phương án C: Nu = {Fo(v5['Nu_tinh'])} (kéo); Nu/(6·Ag) = {St(t5, 2)}; Vc(a) = (2·{s(v5['sqrt_fc'], 3)} + ({s(t5, 2)}))·{s(g5['b'], 3)}·{s(v5['d'], 3)} = {Fo(v5['Vc_a'])}",
        f"CK05: k_N = √(1 + ({s(v5['Nu_tinh'], 0)})/(4·{s(Ag5, 1)}·{s(min(math.sqrt(g5['fc']), 100), 3)})) = {s(t5x['k_N'], 4)}; "
        f"Tth = {Mo(t5x['Tth'])}; φTth = 0,75·Tth = {Mo(t5x['phiTth'])}",
    ]
    return khoi("Công thức L9 — thay số CK01 (nén) và CK05 (kéo)", td, ts)


def dg_xoan(R5, R5B, R5L14B):
    g, t, U = R5["g"], R5["xoan"], R5["uon"]
    tb = R5B["xoan"]
    sq = min(math.sqrt(g["fc"]), 100)
    fyt, fy = min(g["fyt"], 60000), min(g["fy"], 60000)
    a_min = 5 * math.sqrt(g["fc"]) * t["Acp"] / fy - t["At_s_req"] * t["ph"] * fyt / fy
    b_min = 5 * math.sqrt(g["fc"]) * t["Acp"] / fy - (25 * g["b"] / fyt) * t["ph"] * fyt / fy
    td = [
        ("Acp, pcp", "b·h; 2·(b + h)", "§22.7.4.1 (ký hiệu)", "425"),
        ("Tth", "λ·√f'c·(Acp²/pcp)·k_N, √f'c ≤ 100", "Bảng 22.7.4.1(a), §22.7.2.1", "426, 423"),
        ("Bỏ qua xoắn", "Tu < φ·Tth, φ = 0,75", "§22.7.1.1, Bảng 21.2.1(c)", "423, 393"),
        ("Tcr (L12-B)", "4·λ·√f'c·(Acp²/pcp)·k_N; Tu tính = min(Tu; φ·Tcr)", "Bảng 22.7.5.1(a), §22.7.3.2", "426, 424"),
        ("Aoh, ph, Ao", "x1·y1; 2·(x1 + y1); Ao = 0,85·Aoh", "§22.7.6.1, §22.7.6.1.1", "427–428"),
        ("At/s", "Tu/(φ·2·Ao·fyt·cot θ), θ = 45°", "(22.7.6.1a), §22.7.6.1.2(a)", "427, 429"),
        ("Al,req", "Tu·ph/(φ·2·Ao·fy·tan θ)", "(22.7.6.1b)", "427"),
        ("Al,min", "nhỏ hơn của (a) 5·√f'c·Acp/fy − (At/s)·ph·fyt/fy và (b) 5·√f'c·Acp/fy − (25·bw/fyt)·ph·fyt/fy", "§9.6.4.3(a), (b)", "140"),
        ("Al,prov (L14-A)", "As_trên + As_dưới + As_giá − As,req_trên − As,req_dưới", "§9.5.4.3 (cộng thép xoắn vào thép uốn)", "136"),
        ("fy, fyt khi tính xoắn", "≤ 60 000 psi", "§22.7.2.2, Bảng 20.2.2.4(a)", "423, 378"),
    ]
    ra, rd = U["am"]["As_req"], U["duong"]["As_req"]
    ts = [
        f"CK05: b = {Ld(g['b'])}, h = {Ld(g['h'])}; Tu = {Mo(g['Tu'])}; f'c = {St(g['fc'])}, √f'c = {s(sq, 3)}; fy = fyt = {St(fy)}",
        f"Acp = {s(t['Acp'], 2)} in²; pcp = {s(t['pcp'], 3)} in; k_N = {s(t['k_N'], 4)} (P kéo, L9)",
        f"Tth = {s(sq, 3)}·{s(t['Acp'], 2)}²/{s(t['pcp'], 3)}·{s(t['k_N'], 4)} = {Mo(t['Tth'])}; φTth = {Mo(t['phiTth'])} < Tu → phải tính xoắn",
        f"x1 = {Ld(t['x1'])}; y1 = {Ld(t['y1'])}; Aoh = {s(t['Aoh'], 2)} in²; ph = {s(t['ph'], 3)} in; Ao = 0,85·Aoh = {s(t['Ao'], 2)} in²",
        f"**L12-A:** At/s = {s(t['Tu_tk'], 0)}/(0,75·2·{s(t['Ao'], 2)}·{s(fyt, 0)}) = {Ap(t['At_s_req'])}",
        f"**L12-A:** Al,req = {s(t['Tu_tk'], 0)}·{s(t['ph'], 3)}/(0,75·2·{s(t['Ao'], 2)}·{s(fy, 0)}) = {Ar(t['Al_req'])}",
        f"Al,min: (a) = {Ar(a_min)}; (b) = {Ar(b_min)}; nhỏ hơn = {Ar(t['Al_min'])}; Al cần = max(Al,req; Al,min) = {Ar(t['Al_can'])}",
        f"**L14-A:** Al,prov = {s(U['am']['As'], 3)} + {s(U['duong']['As'], 3)} + {s(t['As_ben'], 3)} − {s(ra, 3)} − {s(rd, 3)} = {Ar(t['Al_prov'])}; FS_Al = {s(t['FS_Al'], 3)}",
        f"**L14-B:** Al,prov = As_giá = {Ar(R5L14B['xoan']['Al_prov'])}; FS_Al = {s(R5L14B['xoan']['FS_Al'], 3)}",
        f"**L12-B:** Tcr = 4·Tth = {Mo(tb['Tcr'])}; Tu tính = min({s(g['Tu'], 0)}; 0,75·{s(tb['Tcr'], 0)}) = {Mo(tb['Tu_tk'])}",
    ]
    return khoi("Công thức L12, L14 — thay số CK05", td, ts)


def dg_vong(R1, R15B, R21B, R22B):
    g, v = R1["g"], R1["vong"]
    MA, MC, MB = g["vong"]["TT"]
    D = g["vong"]["DH"]
    As, yb = r.tong(g["duoi_l"])
    Asp, dp = r.tong(g["tren_l"])
    d = g["h"] - yb
    L = g["L"]
    k5 = 5 * L * L / (48 * v["Ec"] * v["Ie"])
    td = [
        ("Ec", "57 000·√f'c", "(19.2.2.1.b), §24.2.3.4", "358, 459"),
        ("fr", "7,5·λ·√f'c", "(19.2.3.1)", "358"),
        ("Mcr", "fr·Ig/yt, Ig = b·h³/12, yt = h/2", "(24.2.3.5)", "459"),
        ("kd, Icr", "(b/2)·kd² + [(n − 1)·As' + n·As]·kd − [(n − 1)·As'·d' + n·As·d] = 0; Icr = b·kd³/3 + n·As·(d − kd)² + (n − 1)·As'·(kd − d')²", "Cơ học đàn hồi, §24.2.3.1", "458"),
        ("Ie", "Ma ≤ (2/3)·Mcr: Ig; ngược lại Icr/[1 − ((2/3)·Mcr/Ma)²·(1 − Icr/Ig)]", "Bảng 24.2.3.5", "459"),
        ("Ie dùng cho nhịp", "A: Ie giữa nhịp; B: trung bình mặt cắt mô men dương và âm", "§24.2.3.7, §24.2.3.6", "459"),
        ("Δ", "5·L²/(48·Ec·Ie)·[MC + 0,1·(MA + MB)]", "Đàn hồi, §24.2.3.1 (B01_ACI_04 mục 3.3)", "458"),
        ("λΔ", "ξ/(1 + 50·ρ'), ξ = 2,0 (≥ 5 năm)", "(24.2.4.1.1), Bảng 24.2.4.1.3", "460"),
        ("Giới hạn", "Δ_L ≤ L/360; Δ_sau ≤ L/480", "Bảng 24.2.2", "458"),
    ]
    ts = [
        f"CK01: b = {Ld(g['b'])}, h = {Ld(g['h'])}, L = {Ld(L, 1)}; As (dưới) = {Ar(As)}, d = {Ld(d)}; As' (trên) = {Ar(Asp)}, d' = {Ld(dp)}",
        f"Ec = 57 000·√{s(g['fc'], 0)} = {St(v['Ec'])}; n = 29 000 000/Ec = {s(v['n'], 3)}; fr = 7,5·√f'c = {St(v['fr'], 1)}",
        f"Ig = {In4(v['Ig'])}; Mcr = {s(v['fr'], 1)}·{s(v['Ig'], 0)}/{s(g['h'] / 2, 3)} = {Mo(v['Mcr'])}; (2/3)·Mcr = {Mo(2 / 3 * v['Mcr'])}",
        f"kd = {Ld(v['kd'])}; Icr = {In4(v['Icr'])}",
        f"M_TT (Start, Mid, End) = {Mo(MA)}; {Mo(MC)}; {Mo(MB)}",
        f"**L15-A:** Ma = MC = {s(MC, 0)} > (2/3)·Mcr → Ie = {s(v['Icr'], 0)}/[1 − ({s(2 / 3 * v['Mcr'], 0)}/{s(MC, 0)})²·(1 − {s(v['Icr'], 0)}/{s(v['Ig'], 0)})] = {In4(v['Ie'])}",
        f"Δ_TT = 5·{s(L, 1)}²/(48·{s(v['Ec'], 0)}·{s(v['Ie'], 0)})·[{s(MC, 0)} + 0,1·({s(MA, 0)} + {s(MB, 0)})] = {s(k5, 10)}·{s(MC + 0.1 * (MA + MB), 0)} = {Ld(v['Delta_TT'], 4)}",
        f"Δ_DH: cùng Ie (L21-A), M_DH = {s(D[0], 0)}; {s(D[1], 0)}; {s(D[2], 0)} lb·in → {Ld(v['Delta_DH'], 4)}; **L22-A:** Δ_L = Δ_TT − Δ_DH = {Ld(v['Delta_L'], 4)}",
        f"ρ' = {s(Asp, 3)}/({s(g['b'], 3)}·{s(d, 3)}) = {s(v['rho_p'], 5)}; λΔ = 2,0/(1 + 50·{s(v['rho_p'], 5)}) = {s(v['lambda_Delta'], 4)}; Δ_sau = {s(v['lambda_Delta'], 4)}·{s(v['Delta_DH'], 4)} + {s(v['Delta_L'], 4)} = {Ld(v['Delta_sau'], 4)}",
        f"Giới hạn: L/360 = {Ld(v['gh_L'], 3)}; L/480 = {Ld(v['gh_sau'], 3)}",
        f"**L15-B:** Ie_A = Ie_B = {In4(R15B['vong']['Ie_A'])} (mặt cắt gối, thép trên kéo, Ma = |MA|); Ie = ({s(v['Ie_mid'], 0)} + {s(R15B['vong']['Ie_A'], 0)})/2 = {In4(R15B['vong']['Ie'])}",
        f"**L21-B:** Ie_DH tính với Ma = MC_DH = {s(D[1], 0)} → {In4(R21B['vong']['Ie_DH'])}",
        f"**L22-B:** Δ_L = Δ_TT − Δ_D, M_D = {'; '.join(s(m, 0) for m in g['vong']['D'])} lb·in → Δ_L = {Ld(R22B['vong']['Delta_L'], 4)}",
    ]
    return khoi("Công thức L15, L21, L22 — thay số CK01", td, ts)


def dg_L17(R1):
    g, v = R1["g"], R1["vong"]
    As, yb = r.tong(g["duoi_l"])
    d = g["h"] - yb
    MC = g["vong"]["TT"][1]
    cc = g["c_duoi"] + g["dw"]
    fa, fb = v["fs_2_3fy"], v["fs_su_dung"]
    td = [
        ("fs (A)", "(2/3)·fy", "§24.3.2.1", "463"),
        ("fs (B)", "n·Ma·(d − kd)/Icr, tiết diện nứt đàn hồi", "§24.3.2.1 (cho phép tính)", "463"),
        ("s_max", "min(15·(40 000/fs) − 2,5·cc; 12·(40 000/fs))", "Bảng 24.3.2", "462"),
    ]
    ts = [
        f"CK01: cc = c_dưới + dw = {Ld(cc)}",
        f"**A:** fs = (2/3)·{s(g['fy'], 0)} = {St(fa)}; s_max = min(15·40 000/{s(fa, 0)} − 2,5·{s(cc, 3)}; 12·40 000/{s(fa, 0)}) = {Ld(min(15 * 40000 / fa - 2.5 * cc, 12 * 40000 / fa))}",
        f"**B:** fs = {s(v['n'], 3)}·{s(MC, 0)}·({s(d, 3)} − {s(v['kd'], 3)})/{s(v['Icr'], 0)} = {St(fb)}; s_max = {Ld(min(15 * 40000 / fb - 2.5 * cc, 12 * 40000 / fb))}",
    ]
    return khoi("Công thức L17 — thay số CK01", td, ts)


def dg_L20(R1):
    g, u = R1["g"], R1["uon"]["am"]
    fc, b, d = g["fc"], g["b"], u["d"]
    fym = min(g["fy"], 80000)
    td = [
        ("As,min", "max(3·√f'c·b·d/fy; 200·b·d/fy), fy ≤ 80 000 psi", "§9.6.1.2(a), (b)", "137–138"),
        ("Miễn As,min", "As ≥ (4/3)·As,req", "§9.6.1.3", "138"),
        ("Rn, ρ", "Rn = |Mu|/(0,9·b·d²); ρ = (0,85·f'c/fy)·[1 − √(1 − 2·Rn/(0,85·f'c))]", "§9.5.1.1, §22.2 (khối Whitney)", "135, 400"),
    ]
    ts = [
        f"CK01 hàng M âm: Mu = {Mo(u['Mu'])}; b = {Ld(b)}; d = {Ld(d)}; As = {Ar(u['As'])}",
        f"As,min = max(3·{s(math.sqrt(fc), 3)}·{s(b, 3)}·{s(d, 3)}/{s(fym, 0)}; 200·{s(b, 3)}·{s(d, 3)}/{s(fym, 0)}) = max({s(3 * math.sqrt(fc) * b * d / fym, 4)}; {s(200 * b * d / fym, 4)}) = {Ar(u['As_min'])}",
        f"Rn = {s(abs(u['Mu']), 0)}/(0,9·{s(b, 3)}·{s(d, 3)}²) = {St(u['Rn'], 2)}; ρ = {s(u['rho_req'], 6)}; As,req = {Ar(u['As_req'])}; (4/3)·As,req = {Ar(4 / 3 * u['As_req'])}",
        f"As = {s(u['As'], 3)} < As,min nhưng ≥ (4/3)·As,req → **A:** đạt theo §9.6.1.3; **B:** không đạt",
    ]
    return khoi("Công thức L20 — thay số CK01, hàng M âm", td, ts)
