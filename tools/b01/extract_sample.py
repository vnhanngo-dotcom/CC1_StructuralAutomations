import sys, re, json, collections
sp = sys.argv[1]
def load(path):
    v = collections.defaultdict(dict)
    for line in open(path, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        m = re.match(r"([A-Z]+)(\d+)$", p[0])
        if m and len(p) > 1:
            s = p[1]
            v[int(m.group(2))][m.group(1)] = s[1:-1] if len(s) >= 2 and s[0] in "'\"" else s
    return v
def num(s):
    try: return float(s)
    except: return s
nl = load(f"{sp}/dce_beam/noiluc_all.txt"); bf = load(f"{sp}/dce_beam/bf.txt"); td = load(f"{sp}/dce_beam/tinhdam.txt")
def col2n(c):
    n = 0
    for ch in c: n = n*26 + ord(ch) - 64
    return n
out = {"noiluc": {}, "bf": [], "rows": []}
for r in range(1, 12):
    out["noiluc"][r] = {c: num(v) for c, v in nl[r].items() if col2n(c) <= col2n("DK")}
for r in sorted(bf):
    if r == 1: continue
    out["bf"].append([num(bf[r].get(c, "")) for c in "ABCDEFGHIJ"])
name = L = None
for r in range(8, 32):
    d = td[r]
    if d.get("A"): name, L, lbl = d["A"], num(d.get("G")), d.get("H")
    row = {"name": name, "L": L, "lbl": lbl, "pos": d["K"]}
    for i, (nc, dc) in enumerate(zip(["R","T","V","X","Z"], ["S","U","W","Y","AA"]), 1):
        row[f"Tn{i}"] = num(d.get(nc, "")); row[f"Td{i}"] = num(d.get(dc, ""))
    for i, (nc, dc) in enumerate(zip(["AI","AK","AM","AO","AQ"], ["AJ","AL","AN","AP","AR"]), 1):
        row[f"Bn{i}"] = num(d.get(nc, "")); row[f"Bd{i}"] = num(d.get(dc, ""))
    row["nw"] = num(d.get("AW", "")); row["dw"] = num(d.get("AY", "")); row["sw"] = num(d.get("AZ", ""))
    # DCE results for comparison
    for k in ("O","P","Q","AF","AG","AH","BE","BG","BI","BH","CN","CO","CQ"):
        row["dce_" + k] = num(d.get(k, ""))
    out["rows"].append(row)
json.dump(out, open(f"{sp}/d01/sample.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out["bf"]), "dòng nội lực;", len(out["rows"]), "hàng tính;", [ (x["name"], x["lbl"], x["pos"]) for x in out["rows"][:4]])
