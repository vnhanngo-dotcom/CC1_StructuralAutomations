import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b01_ref as r
import dien_giai_b01 as dg

GOC = Path(__file__).resolve().parents[2]
CA = {p.stem.split("_")[0]: json.loads(p.read_text(encoding="utf-8"))["dau_vao"]
      for p in sorted((GOC / "tests/cases/ACI/B01").glob("CK*.json"))}


def s(x, n=3):
    if x is None:
        return "—"
    if isinstance(x, bool):
        return "Đạt" if x else "Không đạt"
    if isinstance(x, str):
        return x
    t = f"{x:,.{n}f}".replace(",", " ").replace(".", ",")
    return t


def R(ma, **lc):
    return r.tinh(CA[ma], lc)


def bang(tieu_de, cot, hang):
    out = [tieu_de, "", "| " + " | ".join(cot) + " |", "|" + "---|" * len(cot)]
    out += ["| " + " | ".join(h) + " |" for h in hang]
    return "\n".join(out) + "\n"


def lech(a, b):
    return "—" if not a or a is None or b is None else s((b / a - 1) * 100, 1) + " %"


def main():
    p = []
    p.append("""# B01 Dầm BTCT ACI — Số liệu cho các lựa chọn phương pháp (phụ lục G0)

> Sinh tự động bởi `python -I tools/aci/bang_lua_chon_b01.py` từ đầu vào các ca kiểm nháp `tests/cases/ACI/B01/CK*.json`.
> Mục đích: giúp Nhân chốt L1–L22 (`B01_ACI_00_TongQuan.md` mục 4) bằng con số. Không phải kết luận thiết kế.
> Cột "Đề xuất" là phương án trong cột "Chọn" của tài liệu. Chênh lệch tính so với phương án đề xuất.
> Mỗi lựa chọn có mục "Công thức": công thức theo N, mm, MPa, điều khoản, trang file PDF ACI 318-19 bản hệ SI (`ACI-318M-19-Metric.pdf`, trang PDF = trang in + 2) và thay số cho một ca, đủ để kiểm tay. Diễn giải sinh bằng `tools/aci/dien_giai_b01.py` từ cùng kết quả của chương trình.
> Chương trình tính: `tools/aci/b01_ref.py`, tự kiểm bằng `tools/aci/kiem_b01_ref.py` (46 phép so với tính tay hệ SI, lời giải giải tích và hệ số bản Inch-Pound quy đổi).

## Các ca dùng để so

| Ca | Mô tả |
|---|---|""")
    for f in sorted((GOC / "tests/cases/ACI/B01").glob("CK*.json")):
        ten = json.loads(f.read_text(encoding="utf-8"))["ten"]
        p.append(f"| {f.stem.split('_')[0]} | {ten.split(': ', 1)[1]} |")
    p.append("")

    hang = []
    for ma in ("CK01", "CK02", "CK06"):
        for h in ("duong",):
            vals = {k: R(ma, L2=k)["uon"][h] for k in "ABC"}
            a = vals["A"]["phiMn"] / r.KNM
            for k in "ABC":
                u = vals[k]
                hang.append([ma, k + (" (đề xuất)" if k == "A" else ""), s(u["c"], 1), s(u["fs_nen"], 1),
                             s(u["phiMn"] / r.KNM, 1), lech(a, u["phiMn"] / r.KNM), u["loai"]])
    p.append(bang("## L2 — Thép nén khi tính Mn (hàng M dương)\n\nA: tương thích biến dạng; B: giả thiết thép nén chảy; C: bỏ thép nén.",
                  ["Ca", "Phương án", "c (mm)", "fs' (MPa)", "φMn (kN·m)", "Lệch", "Loại"], hang))
    p.append("Nhận xét: CK02 (thép nén chưa chảy) là ca phân biệt A với B. Phương án C chỉ khác A khi thép nén thực sự làm việc.\n")
    p.append(dg.dg_L2(R("CK02"), R("CK02", L2="B"), R("CK02", L2="C")))

    hang = []
    for k3 in "AB":
        for k4 in "AB":
            u = R("CK06", L3=k3, L4=k4)["uon"]["duong"]
            hang.append([k3, k4, s(u["eps_ty"], 5), s(u["eps_t"], 5), u["loai"], s(u["phi"], 4), s(u["phiMn"] / r.KNM, 1),
                         s(u["KT_tc"])])
    p.append(bang("## L3, L4 — Hệ số φ vùng chuyển tiếp và εty (CK06, hàng M dương)\n\nL3 A: nội suy theo εt; B: lấy 0,65. L4 A: εty = fy/Es; B: 0,002.",
                  ["L3", "L4", "εty", "εt", "Loại", "φ", "φMn (kN·m)", "§9.3.3.1"], hang))
    p.append("Nhận xét: hàng này đã không đạt §9.3.3.1 nên L3 chỉ đổi con số báo cáo. L4 chỉ đổi εty khoảng 5 % với thép 420 MPa.\n")
    p.append(dg.dg_L3(R("CK06"), R("CK06", L4="B")))

    hang = []
    for ma in CA:
        base = R(ma)["cat"]
        row = [ma, s(base["rho_w"] * 100, 2) + " %", s(base["KT_Avmin"])]
        for k in "ABC":
            v = R(ma, L7=k)["cat"]
            row.append(s(v["Vc"] / r.KN, 1))
        row.append(s(base["FS_V"], 3))
        row.append(s(R(ma, L7="A")["cat"]["FS_V"], 3))
        hang.append(row)
    p.append(bang("## L7 — Vc khi Av ≥ Av,min\n\nA: Bảng 22.5.5.1(a); B: (b); C: lớn hơn của (a), (b) (đề xuất). Khi Av < Av,min (CK07) cả ba dùng (c).",
                  ["Ca", "ρw", "Av ≥ Av,min", "Vc A (kN)", "Vc B (kN)", "Vc C (kN)", "FS_V C", "FS_V A"], hang))
    p.append("Nhận xét: (b) chỉ lớn hơn (a) khi `0,66·ρw^(1/3) > 0,17`, tức **ρw > (0,17/0,66)³ = 1,709 %** (bản Inch-Pound: 1,5625 %). Dầm thường có ρw dưới mức này nên C cho kết quả bằng A; C chỉ khác A ở dầm rất nhiều thép. Nếu Nhân chọn A thì bảng tính bớt một cột và không đổi kết quả ở các ca trên.\n")
    p.append(dg.dg_L7(R("CK04"), R("CK07")))

    hang = []
    for ma in CA:
        row = [ma]
        for k in ("B", "A_am", "A_duong"):
            v = R(ma, L8=k)["cat"]
            row += [s(v["d"], 1), s(v["Vc"] / r.KN, 1)]
        hang.append(row)
    p.append(bang("## L8 — d và ρw khi tính cắt\n\nB (đề xuất): d = min(d_trên, d_dưới), ρw theo thép ít hơn. A_am: theo thép trên kéo. A_duong: theo thép dưới kéo.",
                  ["Ca", "d B (mm)", "Vc B (kN)", "d A_am", "Vc A_am", "d A_duong", "Vc A_duong"], hang))
    p.append("Nhận xét: B luôn cho Vc nhỏ nhất. L8 và L7 liên quan nhau: theo A, ρw lấy theo thép kéo nhiều hơn nên có thể vượt 1,709 % (CK02, CK06 hàng dương), khi đó Bảng 22.5.5.1(b) lớn hơn (a) và Vc tăng rõ rệt. CK07 (Av < Av,min) dùng (c) có ρw^(1/3) nên Vc tăng theo ρw dù ρw dưới 1,709 %. Theo B, ρw lấy thép ít hơn nên L7 gần như không đổi kết quả.\n")
    p.append(dg.dg_L8(R("CK02")))

    hang = []
    for ma in ("CK01", "CK05"):
        P = CA[ma]["noi_luc"]["P_kN"]
        for k in "ABC":
            res = R(ma, L9=k)
            v, t = res["cat"], res["xoan"]
            hang.append([ma, s(P, 0), k + (" (đề xuất)" if k == "C" else ""), s(v["Vc"] / r.KN, 1), s(v["FS_V"], 3),
                         s(t["phiTth"] / r.KNM, 2)])
    p.append(bang("## L9 — Lực dọc trong Vc, Tth\n\nA: bỏ qua; B: lấy P của hàng; C: chỉ lấy khi kéo (đề xuất). P theo dấu ETABS, âm là nén.",
                  ["Ca", "P (kN)", "Phương án", "Vc (kN)", "FS_V", "φTth (kN·m)"], hang))
    p.append("Nhận xét: CK01 nén 100 kN: B cho Vc lớn hơn, C bỏ phần có lợi. CK05 kéo 80 kN: A bỏ phần bất lợi, C giữ lại.\n")
    p.append(dg.dg_L9(R("CK01", L9="B"), R("CK05")))

    hang = []
    for k12 in "AB":
        for k14 in "AB":
            t = R("CK05", L12=k12, L14=k14)["xoan"]
            hang.append([k12, k14, s(t["Tu_tk"] / r.KNM, 2), s(t["FS_dai_TV"], 3), s(t["Al_can"], 0),
                         s(t["Al_prov"] if t["Al_prov"] is not None else None, 0), s(t["FS_Al"], 3)])
    p.append(bang("## L12, L14 — Xoắn (CK05)\n\nL12 A: thiết kế cho Tu; B: giảm về φTcr. L14 A: Al đã có = tổng thép dọc trừ thép uốn yêu cầu; B: chỉ thép giá.",
                  ["L12", "L14", "Tu tính (kN·m)", "FS đai", "Al cần (mm²)", "Al có (mm²)", "FS_Al"], hang))
    p.append("Nhận xét: L14 quyết định FS_Al. B rất an toàn: chỉ tính thép giá, bỏ phần dư của thép trên, dưới mà §9.5.4.3 cho cộng.\n")
    p.append(dg.dg_xoan(R("CK05"), R("CK05", L12="B"), R("CK05", L14="B")))

    hang = []
    for k15 in "AB":
        for k21 in "AB":
            for k22 in "AB":
                v = R("CK01", L15=k15, L21=k21, L22=k22)["vong"]
                hang.append([k15, k21, k22, s(v["Ie"] / 1e9, 3), s(v["Delta_TT"], 2), s(v["Delta_DH"], 2),
                             s(v["Delta_L"], 2), s(v["Delta_sau"], 2)])
    p.append(bang("## L15, L21, L22 — Độ võng (CK01, L = 6 m)\n\nL15 A: Ie giữa nhịp; B: trung bình (Ie_giữa + (Ie_A + Ie_B)/2)/2. L21 A: Ie tải toàn phần cho cả tải dài hạn; B: Ie riêng. L22 A: Δ_TT − Δ_DH; B: Δ_(D+L) − Δ_D (cần thêm sheet D).",
                  ["L15", "L21", "L22", "Ie (10⁹ mm⁴)", "Δ_TT (mm)", "Δ_DH (mm)", "Δ_L (mm)", "Δ_sau (mm)"], hang))
    v = R("CK01")["vong"]
    p.append(f"Giới hạn CK01: L/360 = {s(v['gh_L'], 1)} mm, L/480 = {s(v['gh_sau'], 1)} mm. "
             "Nhận xét:\n\n"
             "- **L15:** Ie giữa nhịp (A, đề xuất) cho độ võng **nhỏ hơn** cách lấy trung bình (B): Δ_TT 6,39 so với 8,32 mm, tức A nhỏ hơn B 23 % (B lớn hơn A 30 %) ở ca này, vì mặt cắt gối nứt nhiều. Tiêu chuẩn cho phép A với dầm lăng trụ (§24.2.3.7), nhưng A không thiên an toàn. B ở đây dùng cùng bố trí thép cho hai gối.\n"
             "- **L21:** Ie riêng cho tải dài hạn (B) làm Δ_DH, Δ_sau nhỏ hơn (kém an toàn như tài liệu ghi), nhưng làm Δ_L theo L22 A lớn hơn. A nhất quán hơn.\n"
             "- **L22:** A cho Δ_L nhỏ hơn B vì phần L dài hạn nằm trong DH; mức chênh phụ thuộc tỉ lệ L dài hạn trong tổ hợp DH (CK01 giả định D chiếm khoảng 83 % DH).\n")
    p.append(dg.dg_vong(R("CK01"), R("CK01", L15="B"), R("CK01", L21="B"), R("CK01", L22="B")))

    v = R("CK01")["vong"]
    fs_a = v["fs_2_3fy"]
    fs_b = v["fs_su_dung"]
    cc = (CA["CK01"]["tiet_dien"]["c_duoi_mm"] + CA["CK01"]["cot_thep"]["dai"]["d_mm"])
    hang = []
    for ten, fs in (("A (2/3)·fy (đề xuất)", fs_a), ("B từ M_TT giữa nhịp, tiết diện nứt", fs_b)):
        smax = min(380 * (280 / fs) - 2.5 * cc, 300 * (280 / fs))
        hang.append([ten, s(fs, 1), s(smax, 0)])
    p.append(bang("## L17 — fs khi kiểm phân bố thép (CK01, thép dưới)", ["Phương án", "fs (MPa)", "s_max (mm)"], hang))
    p.append("Nhận xét: A thường cho fs lớn hơn ứng suất sử dụng thực nên s_max nhỏ hơn, thiên an toàn.\n")
    p.append(dg.dg_L17(R("CK01")))

    hang = []
    for ma in CA:
        for h in ("am", "duong"):
            ua, ub = R(ma, L20="A")["uon"][h], R(ma, L20="B")["uon"][h]
            if ua["KT_Asmin"] != ub["KT_Asmin"] or ua["As"] < ua["As_min"]:
                hang.append([ma, h, s(ua["As"], 0), s(ua["As_min"], 0),
                             s(ua["As_req"] if ua["As_req"] is not None else None, 0), s(ua["KT_Asmin"]), s(ub["KT_Asmin"])])
    p.append(bang("## L20 — §9.6.1.3 (As ≥ 4/3·As,req thay cho As,min)\n\nChỉ liệt kê hàng có As < As,min.",
                  ["Ca", "Hàng", "As (mm²)", "As,min (mm²)", "As,req (mm²)", "A (đề xuất)", "B"], hang or [["—"] * 7]))
    p.append(dg.dg_L20(R("CK01")))
    p.append("""## Lựa chọn không có số để so

| # | Lý do |
|---|---|
| L1, L11, L16, L18, L19 | Cách tổ chức bảng tính, nhập liệu, cách gọi tên thép; không đổi kết quả khi đầu vào giống nhau |
| L5 | Cách hiển thị FS; các ca đều in cả φMn và As,req |
| L6 | Cần vị trí tải tập trung và kiểu gối để lấy V tại d; bảng tính không có dữ liệu này |
| L10, L13 | Phương án đề xuất là phương án an toàn hoặc phổ biến; phương án kia cần dữ liệu bảng tính không có |

## Lịch sử

| Bản | Ngày | Người | Thay đổi |
|---|---|---|---|
| b1 | 16/12/2026 | Đức | Bản đầu, sinh từ 7 ca kiểm nháp |
| b2 | 17/12/2026 | Đức | Thêm mục "Công thức" cho từng lựa chọn: công thức, điều khoản, trang PDF, thay số một ca |
| b3 | 17/12/2026 | Đức | Chuyển sang ACI 318M-19 (hệ SI): chương trình, công thức, thay số tính trực tiếp bằng N, mm, MPa; ngưỡng L7 đổi 1,5625 % → 1,709 % |
| b4 | 18/12/2026 | Đức | Thêm CK08–CK10 vào bảng các ca |
""")
    return "\n".join(p)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(main(), end="")
