import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c01_ref as r

LC = dict(r.MAC_DINH)
KET = []


def so(ten, gia_tri, mong_doi, dung_sai=1e-3):
    lech = abs(gia_tri - mong_doi) / max(abs(mong_doi), 1e-12)
    KET.append((ten, gia_tri, mong_doi, lech, lech <= dung_sai))


def dung(ten, dieu_kien):
    KET.append((ten, dieu_kien, True, 0.0 if dieu_kien else 1.0, bool(dieu_kien)))


def cot_vuong(n=4, d=25.0, fc=30.0, fy=420.0, canh=500.0):
    td = {"loai": "chu_nhat", "t3_mm": canh, "t2_mm": canh, "c_mm": 40.0}
    ct = {"d_mm": d, "n_theo_t3": n, "n_theo_t2": n, "dai": {"d_mm": 10.0, "s_mm": 300.0,
                                                             "n_nhanh_2": 2, "n_nhanh_3": 2}}
    vl = {"fc": fc, "fy": fy, "fyt": fy, "fy_tinh": min(fy, 690.0)}
    return r.tiet_dien(td, ct), vl


def kiem_nen_keo_thuan():
    S, vl = cot_vuong()
    Ast = S["Ab"] * len(S["thanh"])
    P, Mx, My, _ = r.kha_nang(S, vl, 0.3, 1e7, True)
    so("Nén thuần: P(c→∞) = 0,85·f'c·(Ag − Ast) + fy·Ast", P, 0.85 * vl["fc"] * (S["Ag"] - Ast) + vl["fy"] * Ast)
    P, Mx, My, _ = r.kha_nang(S, vl, 0.3, 1e-3, True)
    so("Kéo thuần: P(c→0) = −fy·Ast", P, -vl["fy"] * Ast)
    Po, Pn_max, _ = r.Po_va_cap(S, vl)
    so("Pn,max = 0,80·Po (Bảng 22.4.2.1(a))", Pn_max, 0.8 * Po)
    S6, vl6 = cot_vuong(fy=600.0)
    Po6, _, Ast6 = r.Po_va_cap(S6, vl6)
    so("Po dùng fy ≤ 550 MPa (§22.4.2.1)", Po6, 0.85 * 30 * (S6["Ag"] - Ast6) + 550 * Ast6)


def kiem_cot_kep_dang_kin():
    td = {"loai": "chu_nhat", "t3_mm": 300.0, "t2_mm": 600.0, "c_mm": 40.0}
    ct = {"d_mm": 25.0, "n_theo_t3": 3, "n_theo_t2": 2, "dai": {"d_mm": 10.0, "s_mm": 200.0,
                                                                 "n_nhanh_2": 2, "n_nhanh_3": 2}}
    vl = {"fc": 30.0, "fy": 420.0, "fyt": 420.0, "fy_tinh": 420.0}
    S = r.tiet_dien(td, ct)
    b, h = 300.0, 600.0
    dp = 40 + 10 + 12.5
    d = h - dp
    As = Asp = 3 * r.dien_tich(25.0)
    b1 = r.beta1(30.0)
    A = 0.85 * 30 * b1 * b
    B = Asp * (600 - 0.85 * 30) - As * 420
    C = -600 * Asp * dp
    c = (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A)
    fsp = 600 * (c - dp) / c
    a = b1 * c
    Mn = 0.85 * 30 * a * b * (h / 2 - a / 2) + Asp * (fsp - 0.85 * 30) * (h / 2 - dp) + As * 420 * (d - h / 2)
    c_tim = r.chia_doi(lambda x: r.kha_nang(S, vl, math.pi / 2, x, True)[0], 1.0, 600.0)
    P, Mx, My, et = r.kha_nang(S, vl, math.pi / 2, c_tim, True)
    so("Uốn thuần cốt kép, thép nén chưa chảy: c so dạng kín (B01 bước 13)", c_tim, c)
    so("Uốn thuần cốt kép: Mn so dạng kín", My, Mn)
    dung("Uốn thuần: Mx = 0 khi θ = 90°", abs(Mx) < 1e-6 * abs(My))
    so("εt = 0,003·(d − c)/c", et, 0.003 * (d - c) / c)


def kiem_tich_phan_luoi():
    S, vl = cot_vuong(n=3, canh=400.0)
    tru_luoi = 600
    for theta, c in [(0.2, 150.0), (0.9, 320.0), (1.3, 90.0)]:
        nx, ny = math.cos(theta), math.sin(theta)
        s_max = max(x * nx + y * ny for x, y in S["da_giac"])
        a = r.beta1(vl["fc"]) * c
        h = 400.0 / tru_luoi
        A = Sx = Sy = 0.0
        for i in range(tru_luoi):
            x = -200 + (i + 0.5) * h
            for j in range(tru_luoi):
                y = -200 + (j + 0.5) * h
                if x * nx + y * ny >= s_max - a:
                    A += h * h
                    Sx += h * h * x
                    Sy += h * h * y
        vung = r.cat_nua_mat_phang(S["da_giac"], nx, ny, s_max - a)
        Ac, xc, yc = r.dien_tich_trong_tam(vung)
        so(f"Vùng nén cắt đa giác so tích phân lưới 600×600, θ = {theta}, c = {c}: diện tích", Ac, A, 2e-3)
        so(f"  mô men tĩnh Sx", Ac * xc, Sx, 5e-3)
        so(f"  mô men tĩnh Sy", Ac * yc, Sy, 5e-3)


def kiem_doi_xung():
    S, vl = cot_vuong()
    P, Mx, My, _ = r.kha_nang(S, vl, math.pi / 4, 250.0, True)
    so("Cột vuông đối xứng, θ = 45°: Mx = My", Mx, My, 1e-9)
    R = r.fs_tia(S, vl, 2000e3, 200e6, 200e6, LC)
    so("Cột vuông, tải 45°: trục trung hòa tìm được θ = 45°", R["theta_deg"], 45.0, 1e-4)
    R1 = r.fs_tia(S, vl, 2000e3, 300e6, 0.0, LC)
    R2 = r.fs_tia(S, vl, 2000e3, 0.0, 300e6, LC)
    so("Cột vuông: FS(M3) = FS(M2) cùng độ lớn", R1["FS"], R2["FS"], 1e-6)
    R = r.fs_tia(S, vl, 2000e3, 250e6, 90e6, LC)
    Pn, Mx, My = R["phiPn"], R["phiMx"], R["phiMy"]
    so("Điểm chạm cùng phương tải: φMy/φMx = Muy/Mux", My / Mx, 90 / 250, 1e-4)
    so("Điểm chạm cùng phương tải: φPn/φMx = Pu/Mux", Pn / Mx, 2000e3 / 250e6, 1e-4)


def kiem_tron():
    td = {"loai": "tron", "D_mm": 600.0, "c_mm": 40.0}
    ct = {"d_mm": 25.0, "n_thanh": 12, "dai": {"d_mm": 10.0, "s_mm": 300.0}}
    vl = {"fc": 30.0, "fy": 420.0, "fyt": 420.0, "fy_tinh": 420.0}
    S = r.tiet_dien(td, ct)
    so("Tròn: diện tích đa giác 72 cạnh = π·D²/4", r.dien_tich_trong_tam(S["da_giac"])[0], S["Ag"], 1e-9)
    F1 = r.fs_tia(S, vl, 2000e3, 400e6, 0.0, LC)["FS"]
    F2 = r.fs_tia(S, vl, 2000e3, 400e6 / math.sqrt(2), 400e6 / math.sqrt(2), LC)["FS"]
    so("Tròn 12 thanh: FS theo 0° và 45° cùng độ lớn mô men (lệch do vị trí thanh ≤ 1 %)", F2, F1, 1e-2)


def kiem_phuong_an_khac():
    S, vl = cot_vuong()
    a = r.fs_P_khong_doi(S, vl, 2000e3, 300e6, 0.0, LC)
    b = r.fs_duong_dong_muc(S, vl, 2000e3, 300e6, 0.0, LC, 1.5)
    so("Đồng mức tải một phương = P không đổi chính xác", b, a, 1e-9)
    c = r.fs_truc_co_dinh(S, vl, 2000e3, 300e6, 0.0, LC)
    d = r.fs_tia(S, vl, 2000e3, 300e6, 0.0, LC)["FS"]
    so("Trục cố định một phương = tia chính xác", c, d, 1e-9)
    luoi = r.luoi_kinh_tuyen(S, vl, 5.0, 60, LC)
    e = r.fs_luoi(S, vl, 2000e3, 250e6, 90e6, LC, luoi)
    f = r.fs_tia(S, vl, 2000e3, 250e6, 90e6, LC)["FS"]
    so("Lưới 5° × 60 điểm c so tia chính xác (≤ 1 %)", e, f, 1e-2)


def kiem_do_manh():
    td = {"loai": "chu_nhat", "t3_mm": 400.0, "t2_mm": 400.0, "c_mm": 40.0}
    ct = {"d_mm": 20.0, "n_theo_t3": 3, "n_theo_t2": 3, "dai": {"d_mm": 10.0, "s_mm": 250.0,
                                                                 "n_nhanh_2": 2, "n_nhanh_3": 2}}
    dv = {"vat_lieu": {"fc_MPa": 30, "fy_MPa": 420}, "tiet_dien": td, "cot_thep": ct,
          "tham_so": {"lu_mm": 6000.0, "beta_dns": 0.6}}
    g = r.doc_dau_vao(dv)
    U = r.tu_hop({"P_chan_kN": -1500, "P_dau_kN": -1480, "M3_chan_kNm": 60, "M3_dau_kNm": 90,
                  "M2_chan_kNm": 10, "M2_dau_kNm": -12})
    dx = r.do_manh_mot_phuong(g, U, "x", LC)
    Ec = 4700 * math.sqrt(30)
    Ig = 400 * 400 ** 3 / 12
    EI = 0.4 * Ec * Ig / 1.6
    Pc = math.pi ** 2 * EI / 6000 ** 2
    Cm = 0.6 - 0.4 * (-60 / 90)
    delta = Cm / (1 - 1500e3 / (0.75 * Pc))
    so("Độ mảnh: klu/r = 6000/(400/√12)", dx["klu_r"], 6000 / (400 / math.sqrt(12)))
    so("Độ mảnh: Pc = π²·0,4·Ec·Ig/(1 + βdns)/(k·lu)²", dx["Pc"], Pc)
    so("Độ mảnh: cong một chiều, M1/M2 = −60/90, Cm = 0,867", dx["Cm"], Cm)
    so("Độ mảnh: δ = Cm/(1 − Pu/(0,75·Pc))", dx["delta"], delta)
    so("Độ mảnh: Mc = δ·M2", dx["Mc"], delta * 90e6)
    dy = r.do_manh_mot_phuong(g, U, "y", LC)
    so("Độ mảnh: cong hai chiều, M1/M2 = +10/12, Cm = 0,267", dy["Cm"], 0.6 - 0.4 * (10 / 12))
    so("M2,min = Pu·(15 + 0,03h)", dy["M2_min"], 1500e3 * (15 + 0.03 * 400))
    dung("Phương y: Mc_min dùng M2,min khi M2,min > M2", abs(dy["Mc_min"] - dy["delta"] * dy["M2_min"]) < 1)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for f in (kiem_nen_keo_thuan, kiem_cot_kep_dang_kin, kiem_tich_phan_luoi, kiem_doi_xung, kiem_tron,
              kiem_phuong_an_khac, kiem_do_manh):
        f()
    sai = 0
    for ten, a, b, lech, ok in KET:
        print(f"{'DUNG' if ok else 'SAI '}  {ten}: {a} / {b}  (lệch {lech:.2e})")
        sai += not ok
    print(f"{len(KET)} phép so, {sai} sai")
    return 1 if sai else 0


if __name__ == "__main__":
    sys.exit(main())
