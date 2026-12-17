import argparse
import json
import re
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path

from openpyxl import load_workbook

THU_MUC_GOC = Path(__file__).resolve().parents[2]
DANH_MUC_MAC_DINH = THU_MUC_GOC / "docs" / "XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx"
SHEET_DANH_MUC = ("DanhMuc_TCVN", "DanhMuc_ACI_AISC")
COT_TEN_MAU = "Tên file mẫu (thư viện)"
DUOI_FILE = (".xlsx", ".xlsm")
THU_MUC_BO_QUA = {"_nhap", ".git", "archive"}

LOI = "LOI"
CANH_BAO = "CANH_BAO"

RE_MAU = re.compile(r"^(?P<ma>[LABCSFMX]\d{2})_(?P<bo>TCVN|ACI|ASCE|AISC)_(?P<mota>.+)$")
RE_CHUNG = re.compile(r"^(?P<so>0\d{3})_(?P<mota>.+)$")
RE_ISO = re.compile(
    r"^(?P<duan>[^-_]+)-(?P<donvi>[^-_]+)-(?P<khoi>[^-_]+)-(?P<tang>[^-_]+)"
    r"-(?P<loai>[^-_]+)-(?P<bomon>[^-_]+)-(?P<so>[^-_]+)_(?P<mota>.+)$"
)
RE_MOTA = re.compile(r"^[A-Z][A-Za-z0-9]*$")
RE_HAU_TO_CAM = re.compile(r"^(P\d{2}(\.\d{2})?|C\d{2}|S\d|A\d|B\d|CR|Rev\d+|R\d+|v\d+|ban\d+|b\d+|nhap|draft|final|old|cu)$", re.IGNORECASE)
RE_TRANG_THAI = re.compile(r"^(S[0-4]|A\d|B\d|CR)$")
RE_LAN_SUA = re.compile(r"^(P\d{2}(\.\d{2})?|C\d{2})$")
RE_MA_DU_AN = re.compile(r"^[A-Z0-9]{2,6}$")
RE_PHAN_CHIA = re.compile(r"^[A-Z0-9]{2}$")
RE_TIEU_CHUAN_GOC = re.compile(r"^(TCVN [\d-]+:\d{4}|ACI \d+-\d{2}|ASCE(/SEI)? \d+-\d{2}|AISC \d+-\d{2})")

DON_VI = "CC1"
LOAI_HOP_LE = ("CA", "SH")
BO_MON = "S"
MA_DU_AN_MAU = "XXX"
PHAN_CHIA_MAU = "XX"
THU_MUC_THEO_BO = {"TCVN": "TCVN", "ACI": "ACI", "ASCE": "ASCE", "AISC": "AISC"}
THU_MUC_TIEU_CHUAN = {"TCVN", "ACI", "AISC", "ASCE"}
DO_DAI_MOTA_TOI_DA = 30

VUNG_DINH_DANH = ("BT_Ma", "BT_Ten", "BT_TieuChuan", "BT_TrangThai", "BT_Rev", "DA_Ma")
VUNG_NGUOI_NHAP = ("BT_Ngay", "BT_NguoiLap", "DA_Ten")
VUNG_BAT_BUOC = VUNG_DINH_DANH + VUNG_NGUOI_NHAP
VUNG_ISO_CHO_H10 = {
    "donvi": "BT_DonVi",
    "khoi": "BT_Khoi",
    "tang": "BT_Tang",
    "loai": "BT_Loai",
    "bomon": "BT_BoMon",
    "so": "BT_So",
}


@dataclass
class MucDanhMuc:
    ten_mau: str
    so: str
    ma: str
    tieu_chuan: str


@dataclass
class DanhMuc:
    theo_ten: dict
    theo_so: dict

    def ten_cung_ma(self, ma):
        return sorted(m.ten_mau for m in self.theo_ten.values() if m.ma == ma)


@dataclass
class KetQuaFile:
    duong_dan: str
    dang_ten: str = ""
    so: str = ""
    thu_muc: str = ""
    van_de: list = field(default_factory=list)

    def them(self, muc, noi_dung):
        self.van_de.append((muc, noi_dung))

    @property
    def so_loi(self):
        return sum(1 for muc, _ in self.van_de if muc == LOI)


class LoiKhongChayDuoc(Exception):
    pass


def chu(gia_tri):
    if gia_tri is None:
        return ""
    if isinstance(gia_tri, float) and gia_tri.is_integer():
        return str(int(gia_tri))
    return str(gia_tri).strip()


def doc_danh_muc(duong_dan):
    if not duong_dan.is_file():
        raise LoiKhongChayDuoc(f"không thấy file danh mục: {duong_dan}")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        wb = load_workbook(duong_dan, read_only=True, data_only=True)
    theo_ten, theo_so = {}, {}
    try:
        for ten_sheet in SHEET_DANH_MUC:
            if ten_sheet not in wb.sheetnames:
                raise LoiKhongChayDuoc(f"file danh mục thiếu sheet {ten_sheet}")
            cot = None
            for hang in wb[ten_sheet].iter_rows(values_only=True):
                o = [chu(v) for v in hang]
                if cot is None:
                    if COT_TEN_MAU in o:
                        cot = {ten: o.index(ten) for ten in (COT_TEN_MAU, "Số", "Mã", "Tiêu chuẩn sử dụng")}
                    continue
                ten_mau = o[cot[COT_TEN_MAU]] if len(o) > cot[COT_TEN_MAU] else ""
                if not ten_mau:
                    continue
                muc = MucDanhMuc(ten_mau, o[cot["Số"]], o[cot["Mã"]], o[cot["Tiêu chuẩn sử dụng"]])
                theo_ten[ten_mau] = muc
                theo_so[muc.so] = muc
            if cot is None:
                raise LoiKhongChayDuoc(f"sheet {ten_sheet} không có cột '{COT_TEN_MAU}'")
    finally:
        wb.close()
    if not theo_ten:
        raise LoiKhongChayDuoc("danh mục không có bảng tính nào")
    return DanhMuc(theo_ten, theo_so)


def tieu_chuan_goc(tieu_chuan_danh_muc):
    phan_dau = tieu_chuan_danh_muc.split(",")[0].strip()
    khop = RE_TIEU_CHUAN_GOC.match(phan_dau)
    return khop.group(1) if khop else ""


def chuan_hoa_tieu_chuan(chuoi):
    chuoi = re.sub(r"\bACI (\d+)M-", r"ACI \1-", chuoi.replace("ASCE/SEI", "ASCE"))
    return re.sub(r"\s+", " ", chuoi).strip()


def co_tieu_chuan(bt_tieu_chuan, goc):
    return chuan_hoa_tieu_chuan(goc) in chuan_hoa_tieu_chuan(bt_tieu_chuan)


def kiem_mota(kq, mota):
    phan = mota.split("_")
    if len(phan) > 1:
        hau_to = [p for p in phan[1:] if RE_HAU_TO_CAM.match(p)]
        if hau_to:
            kq.them(LOI, f"tên có hậu tố '{'_'.join(hau_to)}': trạng thái, lần sửa, bản nháp ghi ở 00_ThongTin hoặc git tag, không ghi vào tên (QD01 mục 1)")
        else:
            kq.them(LOI, f"mô tả '{mota}' có dấu gạch dưới (kiến trúc mục 5.1)")
        return
    if not RE_MOTA.match(mota):
        kq.them(LOI, f"mô tả '{mota}' phải là chữ tiếng Anh không dấu, không khoảng trắng, không gạch ngang, viết hoa chữ đầu (kiến trúc mục 5.1)")
    if len(mota) > DO_DAI_MOTA_TOI_DA:
        kq.them(LOI, f"mô tả '{mota}' dài {len(mota)} ký tự, tối đa {DO_DAI_MOTA_TOI_DA} (kiến trúc mục 5.1)")


def kiem_ten_mau(kq, duong_dan, khop, danh_muc):
    ma, bo, mota = khop.group("ma"), khop.group("bo"), khop.group("mota")
    kiem_mota(kq, mota)
    ten = f"{ma}_{bo}_{mota}"
    muc = danh_muc.theo_ten.get(ten)
    if muc is None:
        cung_ma = danh_muc.ten_cung_ma(ma)
        goi_y = f"; danh mục có: {', '.join(cung_ma)}" if cung_ma else f"; mã {ma} chưa có trong danh mục"
        kq.them(LOI, f"'{ten}' không có trong danh mục bảng tính (QD01 mục 1){goi_y}")
    thu_muc = duong_dan.parent.name
    if thu_muc in THU_MUC_TIEU_CHUAN and bo in THU_MUC_THEO_BO and thu_muc != THU_MUC_THEO_BO[bo]:
        kq.them(LOI, f"file bộ {bo} nằm trong templates/{thu_muc}/, phải ở templates/{THU_MUC_THEO_BO[bo]}/")
    return {
        "ma": ma,
        "muc": muc,
        "duan": MA_DU_AN_MAU,
        "donvi": DON_VI,
        "khoi": PHAN_CHIA_MAU,
        "tang": PHAN_CHIA_MAU,
        "loai": "CA",
        "bomon": BO_MON,
        "so": muc.so if muc else "",
        "la_mau": True,
    }


def kiem_ten_chung(kq, khop, danh_muc):
    so, mota = khop.group("so"), khop.group("mota")
    kiem_mota(kq, mota)
    muc = danh_muc.theo_so.get(so)
    if muc is None:
        kq.them(LOI, f"số {so} không có trong danh mục bảng tính")
    elif muc.ten_mau != f"{so}_{mota}":
        kq.them(LOI, f"số {so} trong danh mục là '{muc.ten_mau}', tên file là '{so}_{mota}'")
    return {
        "ma": "",
        "muc": muc,
        "duan": MA_DU_AN_MAU,
        "donvi": DON_VI,
        "khoi": PHAN_CHIA_MAU,
        "tang": PHAN_CHIA_MAU,
        "loai": "CA",
        "bomon": BO_MON,
        "so": so,
        "la_mau": True,
    }


def kiem_ten_iso(kq, khop, danh_muc):
    g = khop.groupdict()
    if not RE_MA_DU_AN.match(g["duan"]):
        kq.them(LOI, f"mã dự án '{g['duan']}' phải là 2–6 chữ in hoa hoặc số (kiến trúc mục 5.2)")
    if g["donvi"] != DON_VI:
        kq.them(LOI, f"đơn vị thực hiện '{g['donvi']}' phải là {DON_VI}")
    for truong, ten_truong in (("khoi", "khối"), ("tang", "tầng")):
        if not RE_PHAN_CHIA.match(g[truong]):
            kq.them(LOI, f"{ten_truong} '{g[truong]}' phải gồm 2 chữ in hoa hoặc số (XX, ZZ, T1, B1, 01…)")
    if g["loai"] not in LOAI_HOP_LE:
        kq.them(LOI, f"loại '{g['loai']}' phải là {' hoặc '.join(LOAI_HOP_LE)}")
    if g["bomon"] != BO_MON:
        kq.them(LOI, f"bộ môn '{g['bomon']}' phải là {BO_MON}")
    kiem_mota(kq, g["mota"])
    muc = None
    if not re.fullmatch(r"\d{4}", g["so"]):
        kq.them(LOI, f"số '{g['so']}' phải gồm 4 chữ số (QD02 mục 1)")
    elif g["loai"] == "CA":
        muc = danh_muc.theo_so.get(g["so"])
        if muc is None:
            kq.them(LOI, f"số {g['so']} không có trong danh mục bảng tính")
        else:
            mota_dung = muc.ten_mau.split("_", 2)[-1]
            if g["mota"] != mota_dung:
                kq.them(LOI, f"số {g['so']} là {muc.ten_mau}: mô tả phải là '{mota_dung}', không phải '{g['mota']}'")
    return {
        "ma": muc.ma if muc and muc.ma != "—" else "",
        "muc": muc,
        "duan": g["duan"],
        "donvi": g["donvi"],
        "khoi": g["khoi"],
        "tang": g["tang"],
        "loai": g["loai"],
        "bomon": g["bomon"],
        "so": g["so"],
        "la_mau": False,
    }


def tim_vung_ten(wb, ten):
    vung = wb.defined_names.get(ten)
    if vung is None and "00_ThongTin" in wb.sheetnames:
        vung = getattr(wb["00_ThongTin"], "defined_names", {}).get(ten)
    return vung


def gia_tri_vung_ten(wb, ten):
    vung = tim_vung_ten(wb, ten)
    if vung is None:
        return None, False
    dich = list(vung.destinations)
    if len(dich) != 1:
        return None, False
    ten_sheet, o = dich[0]
    if ten_sheet not in wb.sheetnames or ":" in o:
        return None, False
    return wb[ten_sheet][o.replace("$", "")].value, True


def kiem_thong_tin(kq, duong_dan, mong_doi):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            wb = load_workbook(duong_dan, read_only=True, data_only=True)
    except Exception as loi:
        kq.them(LOI, f"không mở được file: {loi}")
        return
    try:
        if "00_ThongTin" not in wb.sheetnames:
            kq.them(LOI, "thiếu sheet 00_ThongTin (QD01 mục 2)")
            return
        gia_tri = {}
        thieu = []
        o_trong = []
        for ten in VUNG_BAT_BUOC:
            v, co = gia_tri_vung_ten(wb, ten)
            if not co:
                thieu.append(ten)
            elif chu(v) == "":
                o_trong.append(ten)
            else:
                gia_tri[ten] = chu(v)
        if thieu:
            kq.them(LOI, f"thiếu vùng tên trỏ một ô: {', '.join(thieu)} (QD01 mục 2–4)")
        trong_dinh_danh = [t for t in o_trong if t in VUNG_DINH_DANH]
        trong_nguoi_nhap = [t for t in o_trong if t in VUNG_NGUOI_NHAP]
        if trong_dinh_danh:
            kq.them(LOI, f"ô trống: {', '.join(trong_dinh_danh)} (QD01 mục 2)")
        if trong_nguoi_nhap:
            kq.them(CANH_BAO, f"ô trống: {', '.join(trong_nguoi_nhap)}, người lập nhập khi dùng (QD01 mục 2, mục 3)")

        muc = mong_doi["muc"]
        if "BT_Ma" in gia_tri and mong_doi["ma"] and gia_tri["BT_Ma"] != mong_doi["ma"]:
            kq.them(LOI, f"BT_Ma = '{gia_tri['BT_Ma']}', tên file là mã {mong_doi['ma']}")
        if "BT_TieuChuan" in gia_tri and muc is not None:
            goc = tieu_chuan_goc(muc.tieu_chuan)
            if goc and not co_tieu_chuan(gia_tri["BT_TieuChuan"], goc):
                kq.them(LOI, f"BT_TieuChuan = '{gia_tri['BT_TieuChuan']}', danh mục ghi {goc} (QD02 mục 3)")
        if "BT_TrangThai" in gia_tri and not RE_TRANG_THAI.match(gia_tri["BT_TrangThai"]):
            kq.them(LOI, f"BT_TrangThai = '{gia_tri['BT_TrangThai']}', phải là S0, S1–S4, A1…, B1…, CR (kiến trúc mục 5.2)")
        if "BT_Rev" in gia_tri and not RE_LAN_SUA.match(gia_tri["BT_Rev"]):
            kq.them(LOI, f"BT_Rev = '{gia_tri['BT_Rev']}', phải dạng P01.01, P01 hoặc C01 (kiến trúc mục 5.2)")
        if "DA_Ma" in gia_tri and gia_tri["DA_Ma"] != mong_doi["duan"]:
            if mong_doi["la_mau"]:
                kq.them(CANH_BAO, f"DA_Ma = '{gia_tri['DA_Ma']}', file mẫu thư viện để {MA_DU_AN_MAU} (kiến trúc mục 5.2)")
            else:
                kq.them(LOI, f"DA_Ma = '{gia_tri['DA_Ma']}', tên file là dự án {mong_doi['duan']}")

        chua_co = []
        for truong, ten in VUNG_ISO_CHO_H10.items():
            v, co = gia_tri_vung_ten(wb, ten)
            if not co:
                chua_co.append(ten)
            elif mong_doi[truong] and chu(v) != mong_doi[truong]:
                kq.them(LOI, f"{ten} = '{chu(v)}', theo tên file phải là '{mong_doi[truong]}'")
        if chua_co:
            kq.them(CANH_BAO, f"chưa có vùng tên trường ISO {', '.join(chua_co)}: chờ H-10 chốt tên trong 0001_CalcTemplate")
    finally:
        wb.close()


def duong_dan_hien_thi(duong_dan):
    try:
        return duong_dan.resolve().relative_to(THU_MUC_GOC).as_posix()
    except ValueError:
        return str(duong_dan)


def kiem_file(duong_dan, danh_muc, chi_ten=False):
    kq = KetQuaFile(duong_dan_hien_thi(duong_dan))
    ten = duong_dan.stem
    if duong_dan.name.startswith("~$"):
        kq.dang_ten = "tam"
        kq.them(LOI, "file tạm của Excel, không đưa lên git (QD04 mục 2)")
        return kq
    if duong_dan.suffix.lower() not in DUOI_FILE:
        kq.dang_ten = "khac"
        kq.them(LOI, f"đuôi '{duong_dan.suffix}' không phải {' hoặc '.join(DUOI_FILE)} (QD01 mục 1)")
        return kq
    if (khop := RE_MAU.match(ten)) is not None:
        kq.dang_ten = "mau"
        mong_doi = kiem_ten_mau(kq, duong_dan, khop, danh_muc)
    elif (khop := RE_CHUNG.match(ten)) is not None:
        kq.dang_ten = "chung"
        mong_doi = kiem_ten_chung(kq, khop, danh_muc)
    elif (khop := RE_ISO.match(ten)) is not None:
        kq.dang_ten = "iso"
        mong_doi = kiem_ten_iso(kq, khop, danh_muc)
    else:
        kq.dang_ten = "khong_ro"
        kq.them(LOI, "tên không theo dạng <Mã>_<Bộ>_<MoTa>, <Số>_<MoTa> hay tên ISO 19650 <DuAn>-CC1-<Khoi>-<Tang>-<Loai>-S-<Số>_<MoTa> (kiến trúc mục 5)")
        return kq
    kq.so = mong_doi["so"]
    kq.thu_muc = str(duong_dan.resolve().parent)
    if duong_dan.suffix.lower() == ".xlsm":
        kq.them(CANH_BAO, "file .xlsm: chỉ dùng khi VBA đã được duyệt (QD01 mục 1, mục 6)")
    if not chi_ten:
        kiem_thong_tin(kq, duong_dan, mong_doi)
    return kq


def kiem_trung_so(cac_kq):
    nhom = {}
    for kq in cac_kq:
        if kq.dang_ten in ("mau", "chung") and kq.so:
            nhom.setdefault((kq.thu_muc, kq.so), []).append(kq)
    for (_, so), cung_so in nhom.items():
        if len(cung_so) < 2:
            continue
        for kq in cung_so:
            khac = [Path(x.duong_dan).name for x in cung_so if x is not kq]
            kq.them(LOI, f"cùng thư mục có file khác cùng số {so}: {', '.join(khac)}; mỗi số chỉ giữ một file (QD04 mục 4)")


def liet_ke_file(cac_duong_dan):
    ket_qua = []
    for dd in cac_duong_dan:
        if dd.is_file():
            ket_qua.append(dd)
        elif dd.is_dir():
            for f in sorted(dd.rglob("*")):
                if not f.is_file() or THU_MUC_BO_QUA.intersection(f.relative_to(dd).parts[:-1]):
                    continue
                if f.suffix.lower() in DUOI_FILE:
                    ket_qua.append(f)
        else:
            raise LoiKhongChayDuoc(f"không thấy: {dd}")
    da_co = set()
    khong_lap = []
    for f in ket_qua:
        if f.resolve() not in da_co:
            da_co.add(f.resolve())
            khong_lap.append(f)
    return khong_lap


def in_ket_qua(cac_kq, dang_json):
    tong_loi = sum(kq.so_loi for kq in cac_kq)
    tong_canh_bao = sum(len(kq.van_de) - kq.so_loi for kq in cac_kq)
    if dang_json:
        print(json.dumps({
            "so_file": len(cac_kq),
            "so_loi": tong_loi,
            "so_canh_bao": tong_canh_bao,
            "file": [{"duong_dan": kq.duong_dan, "dang_ten": kq.dang_ten,
                      "van_de": [{"muc": m, "noi_dung": n} for m, n in kq.van_de]} for kq in cac_kq],
        }, ensure_ascii=False, indent=2))
        return
    for kq in cac_kq:
        nhan = "KHÔNG LỖI" if kq.so_loi == 0 else "CÓ LỖI"
        print(f"[{nhan}] {kq.duong_dan}")
        for muc, noi_dung in kq.van_de:
            print(f"    {'LỖI     ' if muc == LOI else 'CẢNH BÁO'}  {noi_dung}")
    print(f"\n{len(cac_kq)} file · {tong_loi} lỗi · {tong_canh_bao} cảnh báo")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Kiểm tên file bảng tính theo kiến trúc mục 5 và vùng tên 00_ThongTin.")
    ap.add_argument("duong_dan", nargs="*", type=Path, help="file hoặc thư mục; mặc định templates/")
    ap.add_argument("--danh-muc", type=Path, default=DANH_MUC_MAC_DINH, help="file danh mục bảng tính")
    ap.add_argument("--chi-ten", action="store_true", help="chỉ kiểm tên, không mở file")
    ap.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    tham_so = ap.parse_args(argv)
    for luong in (sys.stdout, sys.stderr):
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8")
    try:
        danh_muc = doc_danh_muc(tham_so.danh_muc)
        cac_file = liet_ke_file(tham_so.duong_dan or [THU_MUC_GOC / "templates"])
    except LoiKhongChayDuoc as loi:
        print(f"Không chạy được: {loi}", file=sys.stderr)
        return 2
    if not cac_file:
        print("Không có file .xlsx, .xlsm nào để kiểm.", file=sys.stderr)
        return 2
    cac_kq = [kiem_file(f, danh_muc, tham_so.chi_ten) for f in cac_file]
    kiem_trung_so(cac_kq)
    in_ket_qua(cac_kq, tham_so.json)
    return 1 if any(kq.so_loi for kq in cac_kq) else 0


if __name__ == "__main__":
    sys.exit(main())
