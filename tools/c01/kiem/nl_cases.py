r"""Kiểm bản 2 (nhiều tổ hợp): sinh tổ hợp thử và FS đối chứng bằng ndm_ref.py.

  python -I tools/c01/kiem/nl_cases.py <cases.json> [so_to_hop]
Thông số cột = mặc định của Report (vách C14 200×800, B22.5, CB500-V, Rsc 400, γb3 0,85, ψ 0,8, H 3000).
Dấu theo ETABS: P nén âm; N = −P.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ndm_ref import TietDien, thep_vach, uon_doc  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
rnd = random.Random(20261203)
bars = thep_vach(200, 800, 350, 3, 2, 32, 32, 30)
td = TietDien(200, 800, bars, 13 * 1.0 * 0.85, 435, 400, 60, 60)
out = []
for i in range(n):
    P = rnd.choice([-1, -1, -1, 1]) * rnd.uniform(50, 4500 if i % 4 else 1200)
    M2, M3 = rnd.uniform(-320, 320), rnd.uniform(-90, 90)
    if i % 9 == 0:
        M3 = 0.0
    if i % 11 == 0:
        M2 = 0.0
    N = -P
    m33s, m22s = uon_doc(200, 800, 3000, 0.8, 0.8, N, M3, M2, bars, 28750, 2.0, True)
    fs = None
    if math.isfinite(m33s) and math.isfinite(m22s) and (m33s or m22s):
        fs = td.fs(N, m33s, m22s)[0]
    out.append({"ten": "W", "vt": f"S{i % 3}", "th": f"ULS{i:03d}", "P": round(P, 2), "M2": round(M2, 2), "M3": round(M3, 2),
                "fs_py": fs, "m2s": m22s if math.isfinite(m22s) else None, "m3s": m33s if math.isfinite(m33s) else None})
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
print("đã sinh", n, "tổ hợp;", sum(o["fs_py"] is None for o in out), "tổ hợp không có FS (N ≥ Ncr hoặc M = 0)")
