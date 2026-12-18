import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c01_ref as r

sys.stdout.reconfigure(encoding="utf-8")
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "tests/cases/ACI/C01"
out.mkdir(parents=True, exist_ok=True)


def chu_nhat(t3, t2, c, d, n3, n2, dai, fc=28, fy=420, fyt=420, ts=None, nl=None):
    return {"vat_lieu": {"fc_MPa": fc, "fy_MPa": fy, "fyt_MPa": fyt},
            "tiet_dien": {"loai": "chu_nhat", "t3_mm": t3, "t2_mm": t2, "c_mm": c},
            "cot_thep": {"d_mm": d, "n_theo_t3": n3, "n_theo_t2": n2, "dai": dai},
            "tham_so": ts, "noi_luc": nl}


def tron(D, c, d, n, dai, fc=28, fy=420, fyt=420, ts=None, nl=None):
    return {"vat_lieu": {"fc_MPa": fc, "fy_MPa": fy, "fyt_MPa": fyt},
            "tiet_dien": {"loai": "tron", "D_mm": D, "c_mm": c},
            "cot_thep": {"d_mm": d, "n_thanh": n, "dai": dai},
            "tham_so": ts, "noi_luc": nl}


def th(ten, P, M3, M2, V2=0, V3=0, T=0):
    return {"ten": ten, "P_chan_kN": P[0], "P_dau_kN": P[1], "M3_chan_kNm": M3[0], "M3_dau_kNm": M3[1],
            "M2_chan_kNm": M2[0], "M2_dau_kNm": M2[1], "V2_chan_kN": V2, "V2_dau_kN": V2,
            "V3_chan_kN": V3, "V3_dau_kN": V3, "T_chan_kNm": T, "T_dau_kNm": T}


QU = "kN, kN·m; dấu ETABS: P < 0 nén; M3, M2 nội lực ETABS ở chân (Bottom) và đầu (Top) cột"
CA = [
    ("CK01_Vuong_MotPhuong_Tran",
     "Cột 500x500 12Ø25, f'c 30 (β1 nội suy): U1 nén uốn một phương M3, cột ngắn cong hai chiều; U2 lực nén lớn, FS bị chặn ở φPn,max",
     True,
     chu_nhat(500, 500, 40, 25, 4, 4, {"d_mm": 10, "s_mm": 300, "n_nhanh_2": 2, "n_nhanh_3": 2}, fc=30,
              ts={"lu_mm": 3000, "beta_dns": 0.6, "d_agg_mm": 20},
              nl=[th("U1", (-2500, -2480), (250, -150), (0, 0), V2=150),
                  th("U2", (-5500, -5480), (20, -20), (10, -10), V2=10, V3=10)])),
    ("CK02_Det_HaiPhuong",
     "Cột 700x300 10Ø22: nén uốn hai phương, trục trung hòa xiên; cắt hai phương có tương tác (22.5.1.11)",
     True,
     chu_nhat(700, 300, 40, 22, 5, 2, {"d_mm": 10, "s_mm": 200, "n_nhanh_2": 2, "n_nhanh_3": 3},
              ts={"lu_mm": 3000, "beta_dns": 0.6, "d_agg_mm": 20},
              nl=[th("U1", (-1500, -1480), (200, -150), (60, -40), V2=230, V3=200)])),
    ("CK03_Manh_M2min",
     "Cột 400x400 8Ø20, f'c 35, lu 6 m: cột mảnh cong một chiều phương 3, phương 2 dùng M2,min; L14-A hai lần kiểm",
     True,
     chu_nhat(400, 400, 40, 20, 3, 3, {"d_mm": 10, "s_mm": 250, "n_nhanh_2": 2, "n_nhanh_3": 2}, fc=35,
              ts={"lu_mm": 6000, "beta_dns": 0.6, "d_agg_mm": 20},
              nl=[th("U1", (-1800, -1790), (60, 40), (10, 5), V2=20, V3=5)])),
    ("CK04_Keo_LechTam",
     "Cột 600x400 10Ø20 chịu kéo P = +400 kN và mô men hai phương: φ = 0,90, lực kéo giảm Vc và Tth",
     True,
     chu_nhat(600, 400, 40, 20, 4, 3, {"d_mm": 10, "s_mm": 200, "n_nhanh_2": 2, "n_nhanh_3": 3},
              ts={"lu_mm": 3600, "beta_dns": 0.6, "d_agg_mm": 20},
              nl=[th("U1", (400, 390), (150, -120), (20, -10), V2=200, V3=30, T=5)])),
    ("CK05_Tron_HaiPhuong",
     "Cột tròn D600 10Ø22, f'c 30: mô men hai phương quy về một phương theo hướng tổng; đa giác 72 cạnh cùng diện tích thay hình tròn",
     False,
     tron(600, 40, 22, 10, {"d_mm": 10, "s_mm": 250}, fc=30,
          ts={"lu_mm": 3500, "beta_dns": 0.6, "d_agg_mm": 20},
          nl=[th("U1", (-2500, -2490), (250, -200), (180, -150), V2=150, V3=110)])),
    ("CK06_UonThuan_DungTam",
     "Cột 600x400 10Ø22: U1 uốn thuần một phương N = 0; U2 nén đúng tâm Mu = 0 (FS = φPn,max/Pu); U3 kéo đúng tâm Mu = 0 (FS = 0,9·fy·Ast/|Pu|)",
     True,
     chu_nhat(600, 400, 40, 22, 4, 3, {"d_mm": 10, "s_mm": 250, "n_nhanh_2": 2, "n_nhanh_3": 3},
              ts={"lu_mm": 3000, "beta_dns": 0.6, "d_agg_mm": 20},
              nl=[th("U1", (0, 0), (200, -150), (0, 0), V2=100),
                  th("U2", (-3000, -2990), (0, 0), (0, 0)),
                  th("U3", (500, 490), (0, 0), (0, 0))])),
    ("CK07_Vuong_45do",
     "Ca chuẩn: cột 500x500 8Ø22, f'c 32, mô men hai phương bằng nhau (β = 45°), nén vừa; đối xứng nên θ = 45°",
     False,
     chu_nhat(500, 500, 40, 22, 3, 3, {"d_mm": 10, "s_mm": 250, "n_nhanh_2": 2, "n_nhanh_3": 2}, fc=32,
              ts={"lu_mm": 3200, "beta_dns": 0.6, "d_agg_mm": 20},
              nl=[th("U1", (-2000, -1990), (150, -120), (150, -120), V2=90, V3=90)])),
    ("CK08_Det_700x200",
     "Cột dẹt 700x200 12Ø16, mô men chủ yếu cạnh dài (M3 150, M2 30): trục trung hòa lệch xa hướng mô men (cách trục cố định sai nhiều nhất); phương 2 mảnh",
     True,
     chu_nhat(700, 200, 40, 16, 6, 2, {"d_mm": 10, "s_mm": 200, "n_nhanh_2": 2, "n_nhanh_3": 4},
              ts={"lu_mm": 3000, "beta_dns": 0.6, "d_agg_mm": 20},
              nl=[th("U1", (-800, -790), (150, -100), (30, -20), V2=120, V3=30)])),
    ("CK09_MatOnDinh_KhongDat",
     "Cột 600x300 6Ø16, đai Ø8 a300 2 nhánh mỗi phương, lu 6 m: U1 Pu ≥ 0,75·Pc phương 2 (MẤT ỔN ĐỊNH, FS = 0); U2 kéo lớn làm Vc = 0, V3 vượt giới hạn tiết diện (22.5.1.2), thiếu Av,min, s > s_max_cat; cấu tạo không đạt: ρ < 1 %, đai < No. 10, s > 16db, thiếu nhánh giữ thanh giữa cạnh t3 (khoảng hở > 150 mm)",
     True,
     chu_nhat(600, 300, 40, 16, 3, 2, {"d_mm": 8, "s_mm": 300, "n_nhanh_2": 2, "n_nhanh_3": 2}, fc=30,
              ts={"lu_mm": 6000, "beta_dns": 0.6, "d_agg_mm": 20},
              nl=[th("U1", (-1900, -1890), (40, -30), (20, -15), V2=20, V3=10),
                  th("U2", (1100, 1090), (20, -15), (5, -5), V2=50, V3=420)])),
    ("CK10_Vach_NgoaiPhamVi",
     "Vách 1500x300 8Ø32 (loai_cau_kien = vach, ρ > 1 % nên cần đai, §11.7.4.1), fy 700: nhãn fy > 690 (fy_tinh 690, Po dùng 550, fyt chặn 420); khung lệch không chạy P-Δ (VƯỢT PHẠM VI); bỏ cắt trong mặt phẳng V2 (để C02); bước thép dọc > 450 mm; lớp bảo vệ 15 < 20 mm (vách không tiếp xúc thời tiết, Bảng 20.5.1.3.1); khung lệch nên ngưỡng bỏ qua độ mảnh klu/r ≤ 22 (6.2.5.1a): phương 2 klu/r = 39,3 không được bỏ qua dù < 40; khoảng hở giữa hai đai < 4/3·dagg; thiếu nhánh giữ thanh giữa cạnh t3; cần hai lớp thép",
     True,
     chu_nhat(1500, 300, 15, 32, 4, 2, {"d_mm": 10, "s_mm": 35, "n_nhanh_2": 2, "n_nhanh_3": 2}, fc=30,
              fy=700, fyt=700,
              ts={"lu_mm": 3400, "beta_dns": 0.6, "d_agg_mm": 20, "loai_cau_kien": "vach", "khung": "lech",
                  "PDelta_ETABS": "khong"},
              nl=[th("U1", (-2000, -1980), (800, -600), (20, -10), V2=300, V3=50)])),
]

GHI = {"Po_kN": "(22.4.2.2)", "phiPn_max_kN": "0,65·0,80·Po, Bảng 22.4.2.1", "rho": "§10.6.1.1",
       "FS_kiem": "L14-A: lần kiểm 1 (Mc,min phương 3; Mc phương 2), lần kiểm 2 (Mc phương 3; Mc,min phương 2)",
       ".FS": "Phần 1 bước 25–26: FS theo tia", ".theta_deg": "Góc pháp tuyến trục trung hòa, phần 1 bước 24",
       ".c_mm": "Chiều sâu trục trung hòa, phần 1 bước 23", ".eps_t": "Phần 1 bước 16", ".phi": "Bảng 21.2.2",
       ".phiPn_kN": "φPn tại điểm trên mặt khả năng", ".phiMn3_kNm": "φMn3", ".phiMn2_kNm": "φMn2",
       ".Mu3_kNm": "Mô men phương 3 của lần kiểm khống chế", ".Mu2_kNm": "Mô men phương 2 của lần kiểm khống chế",
       "klu_r": "§6.2.5.1", "delta": "(6.6.4.5.2)", "Pc": "(6.6.4.4.2)", "Cm": "(6.6.4.5.3a)",
       "M2min": "(6.6.4.5.4)", "Mc_": "δ·|M2|", "Vc": "Bảng 22.5.5.1", "Vs": "(22.5.8.5.3)",
       "phiVn": "0,75·(Vc + Vs)", "tiso_V": "Vu/φVn", "phiTth": "Bảng 22.7.4.1(a)",
       "khe_dai": "s − dw, §25.7.2.1(a)", "n_giu_yc": "Số thanh trên mỗi mặt phải có nhánh đai giữ, §25.7.2.3",
       "s_doc_max": "min(3h; 450), §11.7.2.1", "s_doc_mm": "Bước thép dọc vách theo cạnh t3"}
DON_VI = (("_kNm", "kN·m"), ("_kN", "kN"), ("_mm2", "mm²"), ("_mm", "mm"), ("_deg", "độ"))


def don_vi(k):
    for s, u in DON_VI:
        if k.endswith(s):
            return u
    return "-"


def ghi(k):
    for s, t in GHI.items():
        if s in k:
            return t
    return ""


for ten, mo_ta, bien, d in CA:
    d["noi_luc"] = [{"_quy_uoc": QU, **x} for x in d["noi_luc"]]
    R = r.tinh(d)
    kq = {}
    for k, v in r.ket_qua_si(R).items():
        v = r.lam_tron(float(v), 6)
        if abs(v) < 1e-9:
            v = 0.0
        ds = {"tuyet_doi": 1e-6} if v == 0 else {"tuong_doi": 0.005}
        kq[k] = {"gia_tri": v, "don_vi": don_vi(k), "dung_sai": ds, "ghi_chu": ghi(k)}
    for k, v in r.nhan(R).items():
        kq[k] = {"gia_tri": v, "don_vi": "nhãn", "dung_sai": {}, "ghi_chu": "Khớp đúng"}
    ca = {"ma": "C01", "tieu_chuan": "ACI 318M-19 (SI)", "ten": f"{ten}: {mo_ta}", "nguon": "doc_lap",
          "nguon_chi_tiet": "tools/aci/c01_ref.py theo tài liệu docs/tinh-toan/ACI/C01_ACI_00…04 (ACI 318M-19, N, mm, MPa), các lựa chọn đề xuất L1–L25; chương trình tự kiểm bằng tools/aci/kiem_c01_ref.py, tính tay tự kiểm docs/tinh-toan/ACI/C01_ACI_06_TinhTay_TuKiem.pdf",
          "ca_bien": bien, "tham_so_lua_chon": dict(r.MAC_DINH), "dau_vao": d, "ket_qua": kq,
          "nguoi_lap": "Claude (chạy tools/aci/c01_ref.py)", "ngay": "2026-12-18", "nguoi_kiem": "",
          "ghi_chu": "NHÁP. Giá trị mong đợi chỉ dùng chính thức sau khi Nhân chốt G0 cho D-05 (lựa chọn L1–L25) và Đức kiểm lại; ca nào Đức tính tay lại thì đổi nguon thành tinh_tay."}
    (out / f"{ten}.json").write_text(json.dumps(ca, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ten, len(kq))
