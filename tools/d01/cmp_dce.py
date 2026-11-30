import json, sys
sys.stdout.reconfigure(encoding="utf-8")
D={}
for line in open("dce_beam/tinhdam.txt",encoding="utf-8"):
    p=line.rstrip("\n").split("\t")
    if len(p)<2: continue
    v=p[1]
    if len(v)>=2 and v[0]==v[-1] and v[0] in "'\"": v=v[1:-1]
    D[p[0]]=v
which=sys.argv[1] if len(sys.argv)>1 else "thu11"
C={}
for line in open("d01/cc1_compare.tsv",encoding="utf-8-sig"):
    p_=line.rstrip(chr(13)+chr(10)).split(chr(9))
    if p_[0]==which: C[p_[1]]=p_[2:]
def num(x):
    try: return float(x)
    except: return None
rows=list(range(8,32))
name=[]; cur=""
for r in rows:
    if D.get(f"A{r}"): cur=D[f"A{r}"]
    name.append(f"{cur} {D.get(f'K{r}','')}")
Q=[("Uốn trên","M",'N','UA_M',True),("Uốn trên","Mu",'O','UA_Mu',False),("Uốn trên","A's yc",'P','UA_Aspyc',False),("Uốn trên","As yc",'Q','UA_Asyc',False),
   ("Uốn trên","As chọn",'AB','T_As',False),("Uốn trên","μ %",'AC','UA_mu',False),("Uốn trên","FS",'AD','UA_FS',False),
   ("Uốn dưới","M",'AE','UD_M',True),("Uốn dưới","Mu",'AF','UD_Mu',False),("Uốn dưới","A's yc",'AG','UD_Aspyc',False),("Uốn dưới","As yc",'AH','UD_Asyc',False),
   ("Uốn dưới","As chọn",'AS','B_As',False),("Uốn dưới","μ %",'AT','UD_mu',False),("Uốn dưới","FS",'AU','UD_FS',False),
   ("Cắt","Q",'AV','Q',True),("Cắt","Rsw",'BB','Rsw',False),("Cắt","a0",'BD','aQ',False),("Cắt","[Qmax]",'BE','Qbtmax',False),("Cắt","[Sw.max]",'BF','swmax',False),
   ("Cắt","[Qbt]",'BG','Qb1',False),("Cắt","[Sw]",'BH','swcp',False),("Cắt","[Q]",'BI','Qu',False),("Cắt","Check",'BJ','KTQ',None),
   ("Xoắn","T",'BK','T',True),("Xoắn","M cùng T",'BL','MT',True),("Xoắn","Q cùng T",'BM','QT',True),("Xoắn","[T1]",'BO','T1',False),("Xoắn","[T2]",'BP','T2',False),
   ("Xoắn","[Tm]",'BQ','Tm',False),("Xoắn","[TQ]",'BR','TQ',False),("Xoắn","Check",'BS','KTT',None),
   ("Nứt","Mdh trên",'CH','NT_Mdh',True),("Nứt","Mdh dưới",'CI','ND_Mdh',True),("Nứt","Mtt trên",'CJ','NT_Mtp',True),("Nứt","Mtt dưới",'CK','ND_Mtp',True),
   ("Nứt","acrc DH trên",'CL','NT_adh',False),("Nứt","acrc DH dưới",'CM','ND_adh',False),("Nứt","acrc NH trên",'CN','NT_anh',False),("Nứt","acrc NH dưới",'CO','ND_anh',False),
   ("Võng","f",'CQ','V_f',True),("Võng","[f]",'CR','V_fu',False)]
res=[]
for grp,lab,dc,ck,ab in Q:
    worst=(0,None,None,None); nd=0; diffs=[]
    for i,r in enumerate(rows):
        dv=D.get(f"{dc}{r}",""); cv=C[ck][i]
        if ab is None:
            dd=str(dv).replace("Not ok","Not OK").replace("OK","OK"); cc=str(cv)
            norm=lambda s: "OK" if s.strip().lower() in ("ok","đạt") else ("NOT" if "not" in s.lower() or "không" in s.lower() else s)
            if norm(dd)!=norm(cc): diffs.append(f"{name[i]}: DCE={dv} / CC1={cv}")
            continue
        a=num(dv); b=num(cv)
        if a is None or b is None:
            if (a is None)!=(b is None): diffs.append(f"{name[i]}: DCE={dv!r} / CC1={cv!r}")
            continue
        if ab: a,b=abs(a),abs(b)
        den=max(abs(a),abs(b),1e-9); rel=abs(a-b)/den
        if rel>worst[0]: worst=(rel,name[i],a,b)
        if rel>0.02 and abs(a-b)>1e-3: nd+=1
    res.append((grp,lab,worst,nd,diffs))
for grp,lab,w,nd,diffs in res:
    if diffs: print(f"{grp:9} {lab:13} khác: "+" | ".join(diffs[:6])+(f" (+{len(diffs)-6})" if len(diffs)>6 else ""))
    else:
        s=f"lệch lớn nhất {w[0]*100:5.1f}% tại {w[1]} (DCE {w[2]:.4g} / CC1 {w[3]:.4g}); số mặt cắt lệch >2%: {nd}/24" if w[1] else "khớp hoàn toàn"
        print(f"{grp:9} {lab:13} {s}")
