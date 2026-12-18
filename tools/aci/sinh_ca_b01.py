import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import b01_ref as r

sys.stdout.reconfigure(encoding="utf-8")
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "tests/cases/ACI/B01"
out.mkdir(parents=True, exist_ok=True)
def dv(b,h,c,duoi,tren,dai,fc=28,fy=420,fyt=420,nl=None,gia=None,L=6.0):
    nl = {"_quy_uoc": "kN, kN·m; dấu ETABS: M3 < 0 thép trên kéo, P < 0 nén; vong: [Start, Mid, End] M3 tải sử dụng", **nl}
    return {"vat_lieu":{"fc_MPa":fc,"fy_MPa":fy,"fyt_MPa":fyt},
     "tiet_dien":{"b_mm":b,"h_mm":h,"c_tren_mm":c,"c_duoi_mm":c,"c_ben_mm":c,"s_lop_mm":30,"L_m":L},
     "cot_thep":{"_quy_uoc":"[số thanh, đường kính mm] theo lớp, lớp 1 sát mép","tren":tren,"duoi":duoi,"dai":dai,**({"gia":gia} if gia else {})},
     "noi_luc":nl,"tham_so":{"xi":2.0,"k_gioi_han":480,"d_agg_mm":20,"moi_truong":"khong","d_gia_dinh_mm":20}}
CA = [
 ("CK01_CotDon", "Dầm 300x600 cốt đơn, uốn và cắt thường, có võng; P nén 100 kN bị bỏ khi tính Vc (L9)", False,
  dv(300,600,40,[[3,20]],[[2,16]],{"n_nhanh":2,"d_mm":10,"s_mm":150},nl={"M3_am_kNm":-60,"M3_duong_kNm":120,"V2_kN":150,"T_kNm":0,"P_kN":-100,"vong":{"TT":[-80,90,-80],"DH":[-55,60,-55],"D":[-45,50,-45]}})),
 ("CK02_CotKep_NenChuaChay", "Dầm 300x600 cốt kép 7Ø25 / 3Ø22, M dương: thép nén chưa chảy (fs' < fy)", True,
  dv(300,600,40,[[4,25],[3,25]],[[3,22]],{"n_nhanh":2,"d_mm":10,"s_mm":150},nl={"M3_am_kNm":-100,"M3_duong_kNm":420,"V2_kN":250,"T_kNm":0,"P_kN":0})),
 ("CK03_M0", "Dầm 300x500, hàng M âm bằng 0: FS_M không tính, không yêu cầu As,min", True,
  dv(300,500,40,[[3,18]],[[2,18]],{"n_nhanh":2,"d_mm":10,"s_mm":200},nl={"M3_am_kNm":0,"M3_duong_kNm":80,"V2_kN":60,"T_kNm":0,"P_kN":0})),
 ("CK04_CatLon_DaiDay", "Dầm 300x600, V = 500 kN, đai 4 nhánh Ø10 a100: Vs,req > 0,33·√f'c·bw·d, bước đai tối đa giảm một nửa", True,
  dv(300,600,40,[[4,25]],[[3,25]],{"n_nhanh":4,"d_mm":10,"s_mm":100},nl={"M3_am_kNm":-250,"M3_duong_kNm":150,"V2_kN":500,"T_kNm":0,"P_kN":0})),
 ("CK05_Xoan_Keo", "Dầm 400x700, T = 60 kN·m > φTth, đai kín Ø12 a100, thép giá 2Ø14 mỗi bên; P kéo 80 kN giảm Vc, Tth", True,
  dv(400,700,40,[[4,22]],[[4,22]],{"n_nhanh":2,"d_mm":12,"s_mm":100,"kin":True},gia={"n_moi_ben":2,"d_mm":14},nl={"M3_am_kNm":-150,"M3_duong_kNm":100,"V2_kN":200,"T_kNm":60,"P_kN":80})),
 ("CK06_ChuyenTiepPhi", "Dầm 250x500 5Ø25 hai lớp, f'c 25: εt trong vùng chuyển tiếp, φ nội suy, không đạt §9.3.3.1", True,
  dv(250,500,40,[[3,25],[2,25]],[[2,14]],{"n_nhanh":2,"d_mm":10,"s_mm":150},fc=25,nl={"M3_am_kNm":-30,"M3_duong_kNm":250,"V2_kN":120,"T_kNm":0,"P_kN":0})),
 ("CK07_AvNhoHon_Min_DLon", "Dầm 300x1000, đai Ø6 a250 fyt 240 MPa: Av < Av,min, Vc theo Bảng 22.5.5.1(c) có λs < 1; h > 900 mm cần thép giá", True,
  dv(300,1000,40,[[4,25]],[[3,20]],{"n_nhanh":2,"d_mm":6,"s_mm":250},fyt=240,gia={"n_moi_ben":2,"d_mm":12},nl={"M3_am_kNm":-200,"M3_duong_kNm":250,"V2_kN":120,"T_kNm":0,"P_kN":0})),
 ("CK08_Xoan_Dai4Nhanh", "Dầm 400x700, T = 45 kN·m > φTth, V = 350 kN, đai kín 4 nhánh Ø12 a100: chỉ hai nhánh ngoài chịu xoắn, mỗi nhánh nhận 1/4 phần cắt (phần 3 bước 18)", True,
  dv(400,700,40,[[4,22]],[[4,22]],{"n_nhanh":4,"d_mm":12,"s_mm":100,"kin":True},gia={"n_moi_ben":2,"d_mm":14},nl={"M3_am_kNm":-150,"M3_duong_kNm":120,"V2_kN":350,"T_kNm":45,"P_kN":0})),
 ("CK09_MotThanh_MepKeo", "Dầm 250x400, M dương: một thanh Ø22 ở mép kéo, kiểm phân bố thép theo bề rộng mặt kéo (§24.3.3); M âm: As < As,min nhưng ≥ (4/3)·As,req (§9.6.1.3)", True,
  dv(250,400,40,[[1,22]],[[2,12]],{"n_nhanh":2,"d_mm":10,"s_mm":150},nl={"M3_am_kNm":-15,"M3_duong_kNm":30,"V2_kN":40,"T_kNm":0,"P_kN":0})),
 ("CK10_Vong_KhongNut", "Dầm 300x600, Ma = 35 kN·m ≤ (2/3)·Mcr: Ie = Ig (Bảng 24.2.3.5(a)), tải nhỏ", True,
  dv(300,600,40,[[3,18]],[[2,16]],{"n_nhanh":2,"d_mm":10,"s_mm":200},nl={"M3_am_kNm":-30,"M3_duong_kNm":35,"V2_kN":50,"T_kNm":0,"P_kN":0,"vong":{"TT":[-30,35,-30],"DH":[-20,25,-20],"D":[-15,20,-15]}})),
]
NGAY = {"CK08_Xoan_Dai4Nhanh": "2026-12-18", "CK09_MotThanh_MepKeo": "2026-12-18", "CK10_Vong_KhongNut": "2026-12-18"}
GHI = {"c_mm":"Trục trung hòa, phần 1 bước 11–14","eps_t":"Phần 1 bước 18","phi":"Bảng 21.2.2","fs_nen_MPa":"Ứng suất thép nén, 0 khi bỏ thép nén",
 "phiMn_kNm":"§9.5.1.1(a)","FS_M":"φMn/|Mu| (L5)","As_req_mm2":"Một lớp thép kéo, tham khảo","As_min_mm2":"§9.6.1.2",
 "Vc_kN":"Bảng 22.5.5.1 (L7)","lambda_s":"(22.5.5.1.3)","phiVn_kN":"§22.5.1.1","Delta_L_mm":"Δ_TT − Δ_DH (L22)","Delta_sau_mm":"λΔ·Δ_DH + Δ_L",
 "Al_can_mm2":"max(Al,req; Al,min)","FS_Al":"L14","At_s_req_mm2_mm":"(22.7.6.1a) θ = 45°"}
def don_vi(k):
    for s,u in (("_kNm","kN·m"),("_kN","kN"),("_mm2_mm","mm²/mm"),("_mm2","mm²"),("_mm4","mm⁴"),("_mm","mm"),("_MPa","MPa")):
        if k.endswith(s): return u
    return "-"
def ghi(k):
    for s,t in GHI.items():
        if k.endswith(s): return t
    return ""
for ten, mo_ta, bien, d in CA:
    R = r.tinh(d)
    kq = {}
    for k, v in r.ket_qua_si(R).items():
        v = r.lam_tron(v, 6)
        ds = {"tuyet_doi": 1e-6} if v == 0 else {"tuong_doi": 0.005}
        kq[k] = {"gia_tri": v, "don_vi": don_vi(k), "dung_sai": ds, "ghi_chu": ghi(k)}
    for k, v in r.nhan(R).items():
        kq[k] = {"gia_tri": v, "don_vi": "nhãn", "dung_sai": {}, "ghi_chu": "Khớp đúng"}
    ca = {"ma": "B01", "tieu_chuan": "ACI 318M-19 (SI)", "ten": f"{ten}: {mo_ta}", "nguon": "doc_lap",
          "nguon_chi_tiet": "tools/aci/b01_ref.py theo tài liệu docs/tinh-toan/ACI/B01_ACI_00…05 bản b2 (ACI 318M-19, N, mm, MPa), các lựa chọn đề xuất L1–L22; chương trình tự kiểm bằng tools/aci/kiem_b01_ref.py",
          "ca_bien": bien, "tham_so_lua_chon": dict(r.MAC_DINH), "dau_vao": d, "ket_qua": kq,
          "nguoi_lap": "Claude (chạy tools/aci/b01_ref.py)", "ngay": NGAY.get(ten, "2026-12-17"), "nguoi_kiem": "",
          "ghi_chu": "NHÁP. Giá trị mong đợi chỉ dùng chính thức sau khi Nhân chốt G0 cho D-02 (lựa chọn L1–L22) và Đức kiểm lại; ca nào Đức tính tay lại thì đổi nguon thành tinh_tay."}
    (out / f"{ten}.json").write_text(json.dumps(ca, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ten, len(kq))
