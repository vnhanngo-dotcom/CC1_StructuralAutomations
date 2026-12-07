r"""Kiểm bản 5: sinh tiết diện cột và tổ hợp thử, FS đối chứng bằng ndm_ref.py (Python độc lập).

  python -I tools/c01/kiem/ban5_cases.py <cases.json> [so_to_hop_moi_tiet_dien]
Dấu theo ETABS: P âm là nén; N = −P đưa vào ndm_ref. Mỗi tiết diện có tổ hợp nén, kéo, uốn một phương, uốn xiên.
Kết quả dùng cho chay_ban5.ps1 (VBA bản 5, TinhCot bản 5, TinhCot bản 1) rồi so_ban5.py.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ndm_ref import TietDien, thep_cot, uon_doc  # noqa: E402

BT = {"B22.5": (13.0, 28750), "B30": (17.0, 32500), "B25": (14.5, 30000)}
THEP = {"CB500-V": (435, 435, 400), "CB400-V": (350, 350, 350)}   # Rs, Rsc dài hạn, Rsc ngắn hạn (Bảng 13)

TD = [
    {"ten": "C1", "Cx": 200, "Cy": 500, "c": 30, "nX": 2, "nY": 5, "d": 16, "H": 3000, "psiX": 0.8, "psiY": 0.8,
     "CapBT": "B22.5", "Thep": "CB500-V", "gb1": 1.0, "gb3": 0.85, "NganHan": "Có", "PhiL": 2.0, "E0Hai": "Có", "Pmax": 1800, "M2": 25, "M3": 90},
    {"ten": "C2", "Cx": 400, "Cy": 600, "c": 30, "nX": 3, "nY": 4, "d": 20, "H": 3600, "psiX": 0.7, "psiY": 0.7,
     "CapBT": "B30", "Thep": "CB500-V", "gb1": 1.0, "gb3": 0.85, "NganHan": "Không", "PhiL": 1.6, "E0Hai": "Có", "Pmax": 5500, "M2": 220, "M3": 300},
    {"ten": "C3", "Cx": 300, "Cy": 700, "c": 35, "nX": 3, "nY": 7, "d": 20, "H": 3300, "psiX": 1.0, "psiY": 0.8,
     "CapBT": "B25", "Thep": "CB400-V", "gb1": 0.9, "gb3": 1.0, "NganHan": "Có", "PhiL": 2.0, "E0Hai": "Không", "Pmax": 3800, "M2": 90, "M3": 260},
    {"ten": "C4", "Cx": 500, "Cy": 500, "c": 40, "nX": 4, "nY": 4, "d": 25, "H": 4200, "psiX": 0.8, "psiY": 0.8,
     "CapBT": "B30", "Thep": "CB500-V", "gb1": 1.0, "gb3": 0.85, "NganHan": "Có", "PhiL": 1.0, "E0Hai": "Có", "Pmax": 6500, "M2": 300, "M3": 300},
]


def main():
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    rnd = random.Random(20261204)
    out = []
    for t in TD:
        Rb0, Eb = BT[t["CapBT"]]
        Rs, Rscd, Rscn = THEP[t["Thep"]]
        Rsc = Rscn if t["NganHan"] == "Có" else Rscd
        bars = thep_cot(t["Cx"], t["Cy"], t["nX"], t["nY"], t["d"], t["c"])
        td = TietDien(t["Cx"], t["Cy"], bars, Rb0 * t["gb1"] * t["gb3"], Rs, Rsc, 120, 120)
        to = []
        for i in range(n):
            kieu = i % 8
            P = -rnd.uniform(0.05, 1.0) * t["Pmax"] if kieu < 6 else rnd.uniform(0.02, 0.25) * t["Pmax"]
            M2 = rnd.uniform(-1, 1) * t["M2"]
            M3 = rnd.uniform(-1, 1) * t["M3"]
            if kieu == 2:
                M2 = 0.0      # chỉ M3
            if kieu == 3:
                M3 = 0.0      # chỉ M2
            N = -P
            m33s, m22s = uon_doc(t["Cx"], t["Cy"], t["H"], t["psiX"], t["psiY"], N, M3, M2, bars, Eb, t["PhiL"], t["E0Hai"] == "Có")
            fs = None
            if math.isfinite(m33s) and math.isfinite(m22s) and (m33s or m22s):
                fs = td.fs(N, m33s, m22s)[0]
            to.append({"th": f"{t['ten']}_{i:02d}", "P": round(P, 3), "M2": round(M2, 3), "M3": round(M3, 3), "fs_py": fs,
                       "m2s": m22s if math.isfinite(m22s) else None, "m3s": m33s if math.isfinite(m33s) else None})
        out.append({"td": t, "to": to})
        print(t["ten"], "xong", sum(o["fs_py"] is None for o in to), "tổ hợp không có FS")
    json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
