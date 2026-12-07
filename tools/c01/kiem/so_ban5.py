r"""So kết quả bản 5 (chay_ban5.ps1) với Python (ban5_cases.py) và TinhCot bản 1.

  python -I tools/c01/kiem/so_ban5.py <cases.json> <excel.json>
"""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")
cs = json.load(open(sys.argv[1], encoding="utf-8"))
ex = json.load(open(sys.argv[2], encoding="utf-8-sig"))


def so(x):
    return isinstance(x, (int, float))


tong = {"py": [], "tc5": [], "tc1": [], "m": []}
print("| Tổ hợp | P | M2 | M3 | FS Python | FS VBA b5 | FS TinhCot b5 | FS TinhCot b1 | VBA/Py − 1 |")
print("|---|---|---|---|---|---|---|---|---|")
for c in cs:
    e = ex[c["td"]["ten"]]
    for i, t in enumerate(c["to"]):
        fv, m2v, m3v = e["vba"][i]
        f5, f1, fp = e["tc5"][i], e["tc1"][i], t["fs_py"]
        if so(fv) and so(fp):
            tong["py"].append((abs(fv / fp - 1), t["th"]))
        if so(fv) and so(f5):
            tong["tc5"].append((abs(fv - f5), t["th"]))
        if so(f5) and so(f1):
            tong["tc1"].append((abs(f5 - f1), t["th"]))
        if so(m2v) and t["m2s"] is not None:
            tong["m"].append((max(abs(m2v - t["m2s"]), abs(m3v - t["m3s"])), t["th"]))
        r = f"{fv / fp - 1:+.2%}" if so(fv) and so(fp) else "—"
        f = lambda x: f"{x:.4f}" if so(x) else str(x)
        print(f"| {t['th']} | {t['P']:.0f} | {t['M2']:.1f} | {t['M3']:.1f} | {f(fp)} | {f(fv)} | {f(f5)} | {f(f1)} | {r} |")
for k, lab in [("py", "VBA bản 5 so Python (lệch tương đối)"), ("tc5", "VBA bản 5 so TinhCot bản 5 (lệch tuyệt đối)"),
               ("tc1", "TinhCot bản 5 so TinhCot bản 1 (lệch tuyệt đối)"), ("m", "M2*, M3* VBA so Python (kN·m)")]:
    v = tong[k]
    if v:
        mx = max(v)
        print(f"{lab}: {len(v)} tổ hợp, lớn nhất {mx[0]:.3g} ({mx[1]}), trung bình {sum(a for a, _ in v) / len(v):.3g}")
