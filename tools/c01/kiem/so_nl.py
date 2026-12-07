r"""So kết quả bản 2 (Excel) với Python và với TinhCot.

  python -I tools/c01/kiem/so_nl.py <cases.json> <excel.json>
"""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")
cs = json.load(open(sys.argv[1], encoding="utf-8"))
ex = json.load(open(sys.argv[2], encoding="utf-8-sig"))
kq = ex["ketqua"]
worst, nkl, rows = 0.0, 0, []
for c, k in zip(cs, kq):
    fe, fp = k["fs"], c["fs_py"]
    if fp is None or not isinstance(fe, (int, float)):
        nkl += 1
        rows.append((c["th"], c["P"], c["M2"], c["M3"], fp, fe, k["kl"], None)); continue
    d = (fe / fp - 1) * 100
    worst = max(worst, abs(d))
    rows.append((c["th"], c["P"], c["M2"], c["M3"], fp, fe, k["kl"], d))
for r in rows:
    print(f"{r[0]:8s} P {r[1]:9.1f} M2 {r[2]:8.1f} M3 {r[3]:7.1f} | FS Py {r[4] if r[4] is None else round(r[4],4)!s:8s} Excel {r[5]!s:8.8s} {r[6]:9s} lệch {'' if r[7] is None else f'{r[7]:+.3f}%'}")
print(f"\nSố tổ hợp {len(cs)}; lệch FS lớn nhất {worst:.3f}%; không so được {nkl}")
print("Thời gian:", round(ex["giay"], 1), "s,", round(ex["giay"] / max(1, ex["so"]), 3), "s/tổ hợp")
for t in ex["tinhcot"]:
    print(f"TinhCot tổ hợp #{t['idx']+1}: FS TinhCot {t['fs_tinhcot']} | KetQua {kq[t['idx']]['fs']}")
print("Report:", json.dumps(ex["report"], ensure_ascii=False, indent=1))
