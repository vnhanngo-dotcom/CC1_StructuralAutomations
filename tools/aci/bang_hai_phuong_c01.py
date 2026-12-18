import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c01_ref as r

LC = dict(r.MAC_DINH)


def chu_nhat(t3, t2, n3, n2, d, c=40.0):
    return ({"loai": "chu_nhat", "t3_mm": t3, "t2_mm": t2, "c_mm": c},
            {"d_mm": d, "n_theo_t3": n3, "n_theo_t2": n2,
             "dai": {"d_mm": 10.0, "s_mm": 200.0, "n_nhanh_2": 2, "n_nhanh_3": 2}})


CA = [
    ("K1", "Cột vuông 500×500, 12Ø25, tải 45°", chu_nhat(500, 500, 4, 4, 25), 30, 420, 2500, 250, 250),
    ("K2", "Cột vuông 500×500, 12Ø25, M3 : M2 = 3 : 1", chu_nhat(500, 500, 4, 4, 25), 30, 420, 2500, 300, 100),
    ("K3", "Cột dẹt t3 × t2 = 700×200, 10Ø20, mô men chủ yếu theo cạnh dài", chu_nhat(700, 200, 5, 2, 20),
     30, 420, 1500, 150, 40),
    ("K4", "Cột dẹt 700×200, 10Ø20, mô men chủ yếu theo cạnh ngắn", chu_nhat(700, 200, 5, 2, 20),
     30, 420, 1500, 40, 60),
    ("K5", "Vách 800×200 giống C14 Trệt–Tầng Lửng (TCVN), 16Ø32, tâm thanh cách mặt 46 mm",
     chu_nhat(800, 200, 8, 2, 32, c=20.0), 25, 420, 2023, 54, 256),
    ("K6", "Cột 600×400 (t3 × t2), 10Ø22, lực dọc nhỏ `Pu < 0,1·f'c·Ag`", chu_nhat(600, 400, 4, 3, 22),
     30, 420, 300, 300, 100),
    ("K7", "Cột vuông 500×500, 12Ø25, chịu kéo", chu_nhat(500, 500, 4, 4, 25), 30, 420, -500, 100, 50),
    ("K8", "Cột tròn D600, 12Ø25", ({"loai": "tron", "D_mm": 600.0, "c_mm": 40.0},
                                    {"d_mm": 25.0, "n_thanh": 12, "dai": {"d_mm": 10.0, "s_mm": 200.0}}),
     30, 420, 2000, 300, 200),
]


def s(x, n=3):
    if x is None:
        return "—"
    if isinstance(x, str):
        return x
    if math.isinf(x):
        return "∞"
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",")


def bang(cot, hang):
    out = ["| " + " | ".join(cot) + " |", "|" + "---|" * len(cot)]
    out += ["| " + " | ".join(h) + " |" for h in hang]
    return "\n".join(out)


def chuan_bi(ca):
    ma, mo_ta, (td, ct), fc, fy, P, M3, M2 = ca
    S = r.tiet_dien(td, ct)
    vl = {"fc": fc, "fy": fy, "fyt": fy, "fy_tinh": min(fy, 690.0)}
    return ma, mo_ta, S, vl, P * 1e3, M3 * 1e6, M2 * 1e6


def muc_so_lieu():
    hang = []
    for ca in CA:
        ma, mo_ta, S, vl, Pu, Mx, My = chuan_bi(ca)
        Ast = S["Ab"] * len(S["thanh"])
        hang.append([ma, mo_ta, s(vl["fc"], 0), s(len(S["thanh"]), 0) + "Ø" + s(S["db"], 0),
                     s(100 * Ast / S["Ag"], 2), s(Pu / 1e3, 0), s(Mx / 1e6, 0), s(My / 1e6, 0),
                     s(Pu / (vl["fc"] * S["Ag"]), 3)])
    return bang(["Ca", "Mô tả", "f'c", "Thép", "ρ %", "Pu kN", "Mu3 kN·m", "Mu2 kN·m", "Pu/(f'c·Ag)"], hang)


def muc_phuong_an():
    hang, chi_tiet = [], []
    for ca in CA:
        ma, mo_ta, S, vl, Pu, Mx, My = chuan_bi(ca)
        A = r.fs_tia(S, vl, Pu, Mx, My, LC)
        Ap = r.fs_P_khong_doi(S, vl, Pu, Mx, My, LC)
        B = r.fs_bresler_nghich_dao(S, vl, Pu, Mx, My, LC)
        C1 = r.fs_duong_dong_muc(S, vl, Pu, Mx, My, LC, 1.0)
        C2 = r.fs_duong_dong_muc(S, vl, Pu, Mx, My, LC, 1.5)
        D = r.fs_truc_co_dinh(S, vl, Pu, Mx, My, LC)
        bresler_ngoai = Pu < 0.1 * vl["fc"] * S["Ag"]
        hang.append([ma, s(A["FS"]), s(Ap), s(B) + (" *" if B is not None and bresler_ngoai else ""),
                     s(C1), s(C2), s(D),
                     s(None if D is None else 100 * (D / A["FS"] - 1), 1)])
        chi_tiet.append([ma, s(A["theta_deg"], 1), s(math.degrees(math.atan2(My, Mx)), 1),
                         s(A["c"], 0), s(A["eps_t"], 4), s(A["phi"], 3), "có" if A["chan_tran"] else "không"])
    return (bang(["Ca", "(A) tia", "(A′) P không đổi", "(B) Bresler nghịch đảo", "(C) đồng mức α = 1",
                  "(C) đồng mức α = 1,5", "(D) trục cố định", "(D)/(A) − 1, %"], hang),
            bang(["Ca", "θ trục trung hòa, °", "Hướng mô men tải β, °", "c, mm", "εt", "φ", "Chặn φPn,max"],
                 chi_tiet))


def muc_luoi():
    cau_hinh = [(5.0, 40, True), (5.0, 30, False), (5.0, 40, False), (10.0, 40, False), (15.0, 40, False)]
    hang = []
    for ca in CA:
        ma, mo_ta, S, vl, Pu, Mx, My = chuan_bi(ca)
        A = r.fs_tia(S, vl, Pu, Mx, My, LC)["FS"]
        dong = [ma, s(A)]
        for buoc, so_c, deu in cau_hinh:
            luoi = r.luoi_kinh_tuyen(S, vl, buoc, so_c, LC, goc_deu=deu)
            F = r.fs_luoi(S, vl, Pu, Mx, My, LC, luoi)
            dong.append(s(F) + f" ({s(100 * (F / A - 1), 1)} %)")
        hang.append(dong)
    return bang(["Ca", "(A) chính xác"] + [f"{'θ đều' if d else 'u'} {s(b, 0)}° × {n} c" for b, n, d in cau_hinh],
                hang)


def muc_lua_chon_khac():
    hang = []
    for ca in CA:
        ma, mo_ta, S, vl, Pu, Mx, My = chuan_bi(ca)
        A = r.fs_tia(S, vl, Pu, Mx, My, LC)["FS"]
        L5 = r.fs_tia(S, vl, Pu, Mx, My, LC | {"L5": "B"})["FS"]
        L6 = r.fs_tia(S, vl, Pu, Mx, My, LC | {"L6": "B"})["FS"]
        hang.append([ma, s(A), s(L5) + f" ({s(100 * (L5 / A - 1), 1)} %)",
                     s(L6) + f" ({s(100 * (L6 / A - 1), 1)} %)"])
    return bang(["Ca", "Mặc định", "L5 = B: không trừ bê tông chỗ thép", "L6 = B: φ = 0,65 ở vùng chuyển tiếp"],
                hang)


def muc_do_manh():
    td, ct = chu_nhat(400, 400, 3, 3, 20)
    hang = []
    for lu, P, M3b, M3t, M2b, M2t in [(6000, 1500, 60, 90, 10, -12), (4500, 2500, 20, 30, 5, 5),
                                      (3500, 2000, 80, -60, 40, -30)]:
        dv = {"vat_lieu": {"fc_MPa": 30, "fy_MPa": 420}, "tiet_dien": td, "cot_thep": ct,
              "tham_so": {"lu_mm": lu, "beta_dns": 0.6},
              "noi_luc": [{"ten": "U", "P_chan_kN": -P, "P_dau_kN": -P, "M3_chan_kNm": M3b, "M3_dau_kNm": M3t,
                           "M2_chan_kNm": M2b, "M2_dau_kNm": M2t}]}
        RA = r.tinh(dv)["tu_hop"][0]
        RB = r.tinh(dv, {"L14": "B"})["tu_hop"][0]
        RC = r.tinh(dv, {"L13": "B"})["tu_hop"][0]
        dx, dy = RA["do_manh_x"], RA["do_manh_y"]
        hang.append([f"lu = {lu}, P = {P}, M3 = {M3b}/{M3t}, M2 = {M2b}/{M2t}",
                     s(dx["klu_r"], 1), s(dx["gioi_han"], 1), s(dx["Cm"], 3), s(dx["delta"], 3),
                     s(dy["Cm"], 3), s(dy["delta"], 3), s(RA["nen_uon"]["FS"]), s(RB["nen_uon"]["FS"]),
                     s(RC["nen_uon"]["FS"])])
    return bang(["Cột 400×400, 8Ø20, f'c 30", "klu/r", "Giới hạn (6.2.5.1b)", "Cm3", "δ3", "Cm2", "δ2",
                 "FS (L14 = A)", "FS (L14 = B)", "FS (L13 = B, Cm = 1)"], hang)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pa, ct = muc_phuong_an()
    print(f"""# C01 Cột BTCT — Phần 5: số liệu chọn cách tính nén uốn hai phương (ACI 318-19)

> Phụ lục G0, **sinh tự động** bằng `python -I tools/aci/bang_hai_phuong_c01.py > docs/tinh-toan/ACI/C01_ACI_05_SoSanhHaiPhuong.md`. Không sửa tay.
> Số do chương trình độc lập `tools/aci/c01_ref.py` tính (tự kiểm: `python -I tools/aci/kiem_c01_ref.py`). Các ca là bộ số **minh họa** để so phương án, không phải ca kiểm G2, chưa có người kiểm.
> FS là hệ số an toàn theo định nghĩa ghi ở từng cột; FS ≥ 1 là đủ khả năng. Kết luận đạt hay không là của kỹ sư.

## 1. Số liệu

Thép đối xứng hai trục, một đường kính; f'c, fy theo MPa (fy = 420 mọi ca); lớp bảo vệ 40 mm tới mặt ngoài đai Ø10 trừ K5. Mu3 làm ứng suất biến đổi theo cạnh t3, Mu2 theo cạnh t2 (phần 1 mục 2). Nội lực đã gồm độ mảnh (không phóng đại thêm ở mục 2–4).

{muc_so_lieu()}

## 2. FS theo từng phương án nén uốn hai phương (lựa chọn L2, L3)

- **(A) tia:** tương thích biến dạng, trục trung hòa xiên tự tìm, khối ứng suất §22.2.2.4; tăng (Pu, Mu3, Mu2) cùng tỉ lệ tới khi chạm mặt φ(Pn, Mn3, Mn2), có chặn φPn,max (phần 1 mục 3.3).
- **(A′) P không đổi:** cùng mặt khả năng với (A), giữ Pu, tăng mô men theo hướng tải.
- **(B) Bresler nghịch đảo:** `1/φPn = 1/φPn3 + 1/φPn2 − 1/φPo`, φPn3, φPn2 là khả năng một phương ở cùng độ lệch tâm; FS = φPn/Pu. Dấu * là ca ngoài phạm vi dùng thường thấy của cách này (`Pu < 0,1·f'c·Ag`). Không áp dụng khi kéo.
- **(C) đồng mức tải:** `(Mu3/φMn3)^α + (Mu2/φMn2)^α ≤ 1` tại P = Pu; FS là hệ số tăng mô men ở P không đổi, so với (A′).
- **(D) trục cố định:** trục trung hòa vuông góc hướng mô men tải (như DCE với AO27 = 0, xem `C01_TCVN_01_SoSanhPhuongAn.md`), lấy phần mô men chịu được chiếu lên hướng tải.

{pa}

Chi tiết điểm chạm của (A):

{ct}

## 3. Sai số khi dựng bằng lưới trong Excel (lựa chọn L23)

Lưới: tính sẵn φ(Pn, Mn3, Mn2) cho từng góc trục trung hòa và từng chiều cao vùng nén c (số điểm ghi ở cột, chia đều theo log từ 0,05D tới 2D; D là cạnh lớn). Góc trục trung hòa: cột "θ đều" chia đều θ = 0…90°; cột "u" chia đều tham số u = 0…90° rồi lấy `θ = atan(tan u · (t3/t2)²)` để dồn kinh tuyến về phía cạnh ngắn, nơi hướng mô men đổi nhanh theo θ ở tiết diện dẹt (cột tròn: θ = u). Mỗi tổ hợp: trên mỗi kinh tuyến nội suy tuyến tính theo góc P–M để được hệ số FS_k và hướng mô men α_k, rồi nội suy FS giữa hai kinh tuyến kẹp hướng mô men tải; chặn φPn,max. Trong ngoặc: lệch so với (A) chính xác; số dương là lưới cho FS lớn hơn (kém an toàn).

{muc_luoi()}

## 4. Ảnh hưởng của L5, L6 tới FS theo (A)

{muc_lua_chon_khac()}

## 5. Độ mảnh: ảnh hưởng của L13, L14

Khung không lệch (hoặc ETABS đã tính P-Δ), k = 1, βdns = 0,6, (EI)eff theo (6.6.4.4.4a). Nội lực nhập theo dấu ETABS ở chân/đầu cột (kN, kN·m). L14 = A: áp M2,min lần lượt từng phương (hai lần kiểm), B: áp đồng thời hai phương.

{muc_do_manh()}
""")


if __name__ == "__main__":
    main()
