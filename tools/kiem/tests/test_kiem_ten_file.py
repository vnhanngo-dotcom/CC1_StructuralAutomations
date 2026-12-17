import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook
from openpyxl.workbook.defined_name import DefinedName

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import kiem_ten_file as k

HANG_DANH_MUC = {
    "DanhMuc_TCVN": [
        ("0001_CalcTemplate", "0001", "—", "—"),
        ("B01_TCVN_RCBeam", "1101", "B01", "TCVN 5574:2018"),
    ],
    "DanhMuc_ACI_AISC": [
        ("B01_ACI_RCBeam", "1201", "B01", "ACI 318-19"),
        ("L04_ASCE_LoadCombination", "6204", "L04", "ASCE 7-22 §2.3, §2.4"),
        ("M02_AISC_SteelBeam", "5302", "M02", "AISC 360-22 Ch.F"),
    ],
}

THONG_TIN_DUNG = {
    "BT_Ma": "B01",
    "BT_Ten": "RC beam",
    "BT_TieuChuan": "ACI 318-19",
    "BT_TrangThai": "S0",
    "BT_Rev": "P01.01",
    "BT_Ngay": "16/12/2026",
    "BT_NguoiLap": "duc",
    "DA_Ma": "XXX",
    "DA_Ten": "Thư viện bảng tính",
    "BT_DonVi": "CC1",
    "BT_Khoi": "XX",
    "BT_Tang": "XX",
    "BT_Loai": "CA",
    "BT_BoMon": "S",
    "BT_So": "1201",
}


def tao_danh_muc(thu_muc):
    wb = Workbook()
    wb.remove(wb.active)
    for ten_sheet, hang in HANG_DANH_MUC.items():
        ws = wb.create_sheet(ten_sheet)
        ws.append(["DỰ ÁN"])
        ws.append([])
        ws.append(["STT", "Nhóm", k.COT_TEN_MAU, "Số", "Mã", "Nội dung", "Tiêu chuẩn sử dụng"])
        for i, (ten, so, ma, tc) in enumerate(hang, 1):
            ws.append([i, "", ten, so, ma, "", tc])
    duong_dan = thu_muc / "danh_muc.xlsx"
    wb.save(duong_dan)
    return duong_dan


def tao_bang_tinh(duong_dan, thong_tin=None, co_sheet=True):
    wb = Workbook()
    ws = wb.active
    ws.title = "00_ThongTin" if co_sheet else "TinhToan"
    if co_sheet:
        for hang, (ten, gia_tri) in enumerate((thong_tin or {}).items(), 1):
            ws.cell(hang, 3, gia_tri)
            wb.defined_names[ten] = DefinedName(ten, attr_text=f"'00_ThongTin'!$C${hang}")
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    wb.save(duong_dan)
    return duong_dan


class KiemTenFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tam = tempfile.TemporaryDirectory()
        cls.goc = Path(cls._tam.name)
        cls.danh_muc = k.doc_danh_muc(tao_danh_muc(cls.goc))

    @classmethod
    def tearDownClass(cls):
        cls._tam.cleanup()

    def kiem_ten(self, ten, thu_muc="templates/ACI"):
        return k.kiem_file(self.goc / thu_muc / ten, self.danh_muc, chi_ten=True)

    def loi(self, kq):
        return [n for m, n in kq.van_de if m == k.LOI]

    def test_ten_mau_dung(self):
        kq = self.kiem_ten("B01_ACI_RCBeam.xlsx")
        self.assertEqual(kq.dang_ten, "mau")
        self.assertEqual(self.loi(kq), [])

    def test_mau_khong_co_trong_danh_muc_goi_y_ten_dung(self):
        kq = self.kiem_ten("B01_ACI_Beam.xlsx")
        self.assertEqual(len(self.loi(kq)), 1)
        self.assertIn("B01_ACI_RCBeam", self.loi(kq)[0])

    def test_mau_sai_thu_muc(self):
        kq = self.kiem_ten("B01_ACI_RCBeam.xlsx", "templates/TCVN")
        self.assertTrue(any("templates/ACI/" in n for n in self.loi(kq)))

    def test_asce_dung_thu_muc(self):
        kq = self.kiem_ten("L04_ASCE_LoadCombination.xlsx", "templates/ASCE")
        self.assertEqual(self.loi(kq), [])

    def test_asce_sai_thu_muc(self):
        kq = self.kiem_ten("L04_ASCE_LoadCombination.xlsx", "templates/ACI")
        self.assertTrue(any("templates/ASCE/" in n for n in self.loi(kq)))

    def test_hau_to_lan_sua_trong_ten(self):
        for ten in ("B01_ACI_RCBeam_P01.xlsx", "B01_ACI_RCBeam_Rev12.xlsx", "B01_ACI_RCBeam_nhap.xlsx"):
            with self.subTest(ten=ten):
                self.assertTrue(any("hậu tố" in n for n in self.loi(self.kiem_ten(ten))))

    def test_mo_ta_sai_quy_tac(self):
        for ten in ("B01_ACI_rcBeam.xlsx", "B01_ACI_RC-Beam.xlsx", "B01_ACI_RC Beam.xlsx",
                    "B01_ACI_" + "A" * 31 + ".xlsx"):
            with self.subTest(ten=ten):
                self.assertTrue(self.loi(self.kiem_ten(ten)))

    def test_ten_chung(self):
        self.assertEqual(self.loi(self.kiem_ten("0001_CalcTemplate.xlsx", "templates")), [])
        self.assertTrue(self.loi(self.kiem_ten("0001_Template.xlsx", "templates")))
        self.assertTrue(self.loi(self.kiem_ten("0099_Template.xlsx", "templates")))

    def test_ten_iso_dung(self):
        for ten in ("DHIA-CC1-T1-ZZ-CA-S-1201_RCBeam.xlsx", "XXX-CC1-XX-XX-SH-S-0001_DanhMucBangTinh.xlsx"):
            with self.subTest(ten=ten):
                kq = self.kiem_ten(ten, "du_an")
                self.assertEqual(kq.dang_ten, "iso")
                self.assertEqual(self.loi(kq), [])

    def test_ten_iso_sai_tung_truong(self):
        truong_hop = {
            "dh-CC1-T1-ZZ-CA-S-1201_RCBeam.xlsx": "mã dự án",
            "DHIA-ABC-T1-ZZ-CA-S-1201_RCBeam.xlsx": "đơn vị",
            "DHIA-CC1-T12-ZZ-CA-S-1201_RCBeam.xlsx": "khối",
            "DHIA-CC1-T1-Z-CA-S-1201_RCBeam.xlsx": "tầng",
            "DHIA-CC1-T1-ZZ-DR-S-1201_RCBeam.xlsx": "loại",
            "DHIA-CC1-T1-ZZ-CA-A-1201_RCBeam.xlsx": "bộ môn",
            "DHIA-CC1-T1-ZZ-CA-S-121_RCBeam.xlsx": "4 chữ số",
            "DHIA-CC1-T1-ZZ-CA-S-1999_RCBeam.xlsx": "không có trong danh mục",
            "DHIA-CC1-T1-ZZ-CA-S-1101_RCColumn.xlsx": "mô tả phải là 'RCBeam'",
            "DHIA-CC1-T1-ZZ-CA-S-1201_RCBeam_C01.xlsx": "hậu tố",
        }
        for ten, cum_tu in truong_hop.items():
            with self.subTest(ten=ten):
                loi = self.loi(self.kiem_ten(ten, "du_an"))
                self.assertTrue(any(cum_tu in n for n in loi), loi)

    def test_ten_khong_ro_dang(self):
        kq = self.kiem_ten("Beam-Rev12.xlsx")
        self.assertEqual(kq.dang_ten, "khong_ro")
        self.assertTrue(self.loi(kq))

    def test_file_tam_va_duoi_sai(self):
        self.assertTrue(self.loi(self.kiem_ten("~$B01_ACI_RCBeam.xlsx")))
        self.assertTrue(self.loi(self.kiem_ten("B01_ACI_RCBeam.xls")))

    def test_xlsm_canh_bao(self):
        kq = self.kiem_ten("B01_ACI_RCBeam.xlsm")
        self.assertEqual(self.loi(kq), [])
        self.assertTrue(any(m == k.CANH_BAO and ".xlsm" in n for m, n in kq.van_de))

    def test_thong_tin_dung_khong_loi_khong_canh_bao(self):
        f = tao_bang_tinh(self.goc / "tt1/templates/ACI/B01_ACI_RCBeam.xlsx", THONG_TIN_DUNG)
        kq = k.kiem_file(f, self.danh_muc)
        self.assertEqual(kq.van_de, [])

    def test_thong_tin_lech_ten_file(self):
        thong_tin = dict(THONG_TIN_DUNG, BT_Ma="B02", BT_TieuChuan="ACI 318-14", BT_TrangThai="NHÁP",
                         BT_Rev=12, BT_So="1101", DA_Ma="MAU-001")
        f = tao_bang_tinh(self.goc / "tt2/templates/ACI/B01_ACI_RCBeam.xlsx", thong_tin)
        kq = k.kiem_file(f, self.danh_muc)
        loi = " | ".join(self.loi(kq))
        for cum_tu in ("BT_Ma", "BT_TieuChuan", "BT_TrangThai", "BT_Rev", "BT_So"):
            self.assertIn(cum_tu, loi)
        self.assertTrue(any(m == k.CANH_BAO and "DA_Ma" in n for m, n in kq.van_de))

    def test_thong_tin_iso_dung_va_lech_du_an(self):
        thong_tin = dict(THONG_TIN_DUNG, DA_Ma="DHIA", BT_Khoi="T1", BT_Tang="ZZ")
        f = tao_bang_tinh(self.goc / "tt3/du_an/DHIA-CC1-T1-ZZ-CA-S-1201_RCBeam.xlsx", thong_tin)
        self.assertEqual(k.kiem_file(f, self.danh_muc).van_de, [])
        f2 = tao_bang_tinh(self.goc / "tt4/du_an/DHIA-CC1-T1-ZZ-CA-S-1201_RCBeam.xlsx",
                           dict(thong_tin, DA_Ma="XXX", BT_Tang="B1"))
        loi = " | ".join(self.loi(k.kiem_file(f2, self.danh_muc)))
        self.assertIn("DA_Ma", loi)
        self.assertIn("BT_Tang", loi)

    def test_tieu_chuan_bo_my_lay_goc_bo_dieu_khoan(self):
        thong_tin = dict(THONG_TIN_DUNG, BT_Ma="L04", BT_TieuChuan="ASCE 7-22", BT_So="6204")
        f = tao_bang_tinh(self.goc / "tt5/templates/ASCE/L04_ASCE_LoadCombination.xlsx", thong_tin)
        self.assertEqual(self.loi(k.kiem_file(f, self.danh_muc)), [])

    def test_thieu_vung_ten_bat_buoc_va_vung_iso(self):
        thong_tin = {t: v for t, v in THONG_TIN_DUNG.items() if t not in ("BT_TrangThai", "BT_So")}
        f = tao_bang_tinh(self.goc / "tt6/templates/ACI/B01_ACI_RCBeam.xlsx", thong_tin)
        kq = k.kiem_file(f, self.danh_muc)
        self.assertTrue(any("BT_TrangThai" in n for n in self.loi(kq)))
        self.assertTrue(any(m == k.CANH_BAO and "BT_So" in n for m, n in kq.van_de))

    def test_thieu_sheet_thong_tin(self):
        f = tao_bang_tinh(self.goc / "tt7/templates/ACI/B01_ACI_RCBeam.xlsx", co_sheet=False)
        self.assertTrue(any("00_ThongTin" in n for n in self.loi(k.kiem_file(f, self.danh_muc))))

    def test_file_hong(self):
        f = self.goc / "tt8/templates/ACI/B01_ACI_RCBeam.xlsx"
        f.parent.mkdir(parents=True)
        f.write_bytes(b"khong phai xlsx")
        self.assertTrue(any("không mở được" in n for n in self.loi(k.kiem_file(f, self.danh_muc))))

    def test_quet_thu_muc_bo_qua_nhap(self):
        thu_muc = self.goc / "tt9/templates"
        tao_bang_tinh(thu_muc / "ACI/B01_ACI_RCBeam.xlsx", THONG_TIN_DUNG)
        tao_bang_tinh(thu_muc / "_nhap/L04_TCVN_LoadCombination_nhap.xlsx")
        (thu_muc / "ACI/ghi_chu.txt").write_text("x")
        self.assertEqual([f.name for f in k.liet_ke_file([thu_muc])], ["B01_ACI_RCBeam.xlsx"])

    def test_thieu_da_ten(self):
        thong_tin = {t: v for t, v in THONG_TIN_DUNG.items() if t != "DA_Ten"}
        f = tao_bang_tinh(self.goc / "tt11/templates/ACI/B01_ACI_RCBeam.xlsx", thong_tin)
        self.assertTrue(any("DA_Ten" in n for n in self.loi(k.kiem_file(f, self.danh_muc))))

    def test_o_trong_dinh_danh_la_loi_nguoi_nhap_la_canh_bao(self):
        thong_tin = dict(THONG_TIN_DUNG, BT_Ten=None, BT_Rev="  ", BT_NguoiLap=None, DA_Ten="")
        f = tao_bang_tinh(self.goc / "tt12/templates/ACI/B01_ACI_RCBeam.xlsx", thong_tin)
        kq = k.kiem_file(f, self.danh_muc)
        loi = " | ".join(self.loi(kq))
        canh_bao = " | ".join(n for m, n in kq.van_de if m == k.CANH_BAO)
        self.assertIn("BT_Ten", loi)
        self.assertIn("BT_Rev", loi)
        self.assertNotIn("BT_NguoiLap", loi)
        self.assertIn("BT_NguoiLap", canh_bao)
        self.assertIn("DA_Ten", canh_bao)

    def test_vung_ten_cap_sheet_thong_tin(self):
        f = self.goc / "tt13/templates/ACI/B01_ACI_RCBeam.xlsx"
        f.parent.mkdir(parents=True)
        wb = Workbook()
        ws = wb.active
        ws.title = "00_ThongTin"
        for hang, (ten, gia_tri) in enumerate(THONG_TIN_DUNG.items(), 1):
            ws.cell(hang, 3, gia_tri)
            ws.defined_names[ten] = DefinedName(ten, attr_text=f"'00_ThongTin'!$C${hang}")
        wb.save(f)
        self.assertEqual(k.kiem_file(f, self.danh_muc).van_de, [])

    def test_asce_sei_cung_la_asce(self):
        for ghi in ("ASCE/SEI 7-22", "ASCE 7-22", "ASCE  7-22 §2.3"):
            with self.subTest(ghi=ghi):
                thong_tin = dict(THONG_TIN_DUNG, BT_Ma="L04", BT_TieuChuan=ghi, BT_So="6204")
                f = tao_bang_tinh(self.goc / f"tt14/{len(ghi)}/templates/ASCE/L04_ASCE_LoadCombination.xlsx", thong_tin)
                self.assertEqual(self.loi(k.kiem_file(f, self.danh_muc)), [])
        thong_tin = dict(THONG_TIN_DUNG, BT_Ma="L04", BT_TieuChuan="ASCE/SEI 7-16", BT_So="6204")
        f = tao_bang_tinh(self.goc / "tt14/sai/templates/ASCE/L04_ASCE_LoadCombination.xlsx", thong_tin)
        self.assertTrue(any("BT_TieuChuan" in n for n in self.loi(k.kiem_file(f, self.danh_muc))))

    def test_aci_318m_ban_si_cung_la_aci_318(self):
        for ghi in ("ACI 318M-19", "ACI 318M-19 (SI)", "ACI 318-19"):
            with self.subTest(ghi=ghi):
                thong_tin = dict(THONG_TIN_DUNG, BT_TieuChuan=ghi)
                f = tao_bang_tinh(self.goc / f"tt20/{len(ghi)}/templates/ACI/B01_ACI_RCBeam.xlsx", thong_tin)
                self.assertEqual(self.loi(k.kiem_file(f, self.danh_muc)), [])
        for ghi in ("ACI 318M-14", "ACI 318-14"):
            with self.subTest(ghi=ghi):
                thong_tin = dict(THONG_TIN_DUNG, BT_TieuChuan=ghi)
                f = tao_bang_tinh(self.goc / f"tt20/sai/{len(ghi)}/templates/ACI/B01_ACI_RCBeam.xlsx", thong_tin)
                self.assertTrue(any("BT_TieuChuan" in n for n in self.loi(k.kiem_file(f, self.danh_muc))))

    def test_trung_so_trong_mot_thu_muc(self):
        thu_muc = self.goc / "tt15/templates/ACI"
        tao_bang_tinh(thu_muc / "B01_ACI_RCBeam.xlsx", THONG_TIN_DUNG)
        tao_bang_tinh(thu_muc / "B01_ACI_RCBeam.xlsm", THONG_TIN_DUNG)
        cac_kq = [k.kiem_file(f, self.danh_muc) for f in k.liet_ke_file([thu_muc, thu_muc])]
        k.kiem_trung_so(cac_kq)
        self.assertEqual(len(cac_kq), 2)
        for kq in cac_kq:
            self.assertTrue(any("cùng số 1201" in n for n in self.loi(kq)), kq.van_de)

    def test_khong_bao_trung_so_khac_thu_muc(self):
        tao_bang_tinh(self.goc / "tt16/a/B01_ACI_RCBeam.xlsx", THONG_TIN_DUNG)
        tao_bang_tinh(self.goc / "tt16/b/B01_ACI_RCBeam.xlsx", THONG_TIN_DUNG)
        cac_kq = [k.kiem_file(f, self.danh_muc) for f in k.liet_ke_file([self.goc / "tt16"])]
        k.kiem_trung_so(cac_kq)
        self.assertEqual([self.loi(kq) for kq in cac_kq], [[], []])

    def test_ma_thoat(self):
        dm = str(self.goc / "danh_muc.xlsx")
        dung = tao_bang_tinh(self.goc / "tt10/templates/ACI/B01_ACI_RCBeam.xlsx", THONG_TIN_DUNG)
        sai = tao_bang_tinh(self.goc / "tt10/templates/ACI/B01_ACI_Beam.xlsx", THONG_TIN_DUNG)
        self.assertEqual(k.main([str(dung), "--danh-muc", dm]), 0)
        self.assertEqual(k.main([str(sai), "--danh-muc", dm, "--json"]), 1)
        self.assertEqual(k.main([str(dung), "--danh-muc", str(self.goc / "khong_co.xlsx")]), 2)
        self.assertEqual(k.main([str(self.goc / "khong_co"), "--danh-muc", dm]), 2)


if __name__ == "__main__":
    unittest.main()
