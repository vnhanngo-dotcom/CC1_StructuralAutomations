"""xl_dump.py file.xlsm "Tên sheet" [hàng_đầu hàng_cuối] -> địa chỉ | giá trị | công thức"""
import sys, re, zipfile
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding="utf-8")
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
z = zipfile.ZipFile(sys.argv[1]); want = sys.argv[2]
r0, r1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1, 10**7)
ss = []
for si in ET.fromstring(z.read("xl/sharedStrings.xml")):
    ss.append("".join(t.text or "" for t in si.iter(M + "t")))
wb = ET.fromstring(z.read("xl/workbook.xml"))
rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
path = next("xl/" + rels[s.get(R + "id")].lstrip("/").replace("xl/", "") for s in wb.find(M + "sheets") if s.get("name") == want)
shared = {}
def col2n(c):
    n = 0
    for ch in c: n = n * 26 + ord(ch) - 64
    return n
def n2col(n):
    s = ""
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s
def shift(formula, dr, dc):
    def rep(m):
        if m.group(0).startswith('"'): return m.group(0)
        sc, c, sr, r = m.group(1), m.group(2), m.group(3), m.group(4)
        c2 = c if sc else n2col(col2n(c) + dc); r2 = r if sr else str(int(r) + dr)
        return f"{sc}{c2}{sr}{r2}"
    return re.sub(r'"[^"]*"|(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\d(])', rep, formula)
for ev, el in ET.iterparse(z.open(path)):
    if el.tag == M + "c":
        ref = el.get("r"); m = re.match(r"([A-Z]+)(\d+)", ref); row = int(m.group(2))
        f = el.find(M + "f"); v = el.find(M + "v"); fs = ""
        if f is not None:
            if f.get("t") == "shared":
                si = f.get("si")
                if f.text: shared[si] = (f.text, row, col2n(m.group(1)))
                elif si in shared:
                    t0, rr, cc = shared[si]; fs = shift(t0, row - rr, col2n(m.group(1)) - cc)
            if f.text: fs = f.text
        if r0 <= row <= r1:
            val = (v.text or "") if v is not None else ""
            if el.get("t") == "s" and val: val = ss[int(val)]
            elif el.get("t") == "inlineStr": val = "".join(t.text or "" for t in el.iter(M + "t"))
            if val or fs:
                print(f"{ref}\t{val[:70]!r}\t{('=' + fs) if fs else ''}")
        el.clear()
