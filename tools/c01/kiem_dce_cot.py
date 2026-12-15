r"""kiem_dce_cot.py tm.txt — kiểm lại đặc tả DCE cột trên các đoạn cột trong sheet "TM Column".

Tạo tm.txt (Windows, tại thư mục gốc dự án):
  python -I tools/b01/xl_dump.py <file DCE cột .xlsm> "TM Column" 13 26 > tm.txt
Chạy bằng Python có numpy:
  .claude\skills\pdf-sang-md\.venv\Scripts\python.exe -I tools\c01\kiem_dce_cot.py tm.txt

Chỉ dùng cho tiết diện 700x200, 7 thanh mỗi cạnh dài, B22.5, CB500 (đúng bộ số của file đã đọc).
Xem docs/doi-chieu/DCE_Column_DacTa.md.
"""
import math,re,sys,json,numpy as np
rows={}
for l in open(sys.argv[1],encoding='utf-8'):
    p=l.rstrip('\n').split('\t'); m=re.match(r'([A-Z]+)(\d+)$',p[0])
    if m: rows.setdefault(int(m.group(2)),{})[m.group(1)]=p[1].strip("'")
Eb,Es,Rb,Rs=29000.,2e5,13*0.85,435.
gx=(np.arange(350)+.5)*2-350; gy=(np.arange(100)+.5)*2-100
X,Y=np.meshgrid(gx,gy); X=X.ravel(); Y=Y.ravel()
out=[]
for r,v in sorted(rows.items()):
    f=lambda k: float(v[k])
    d=f('G'); N=f('O'); Mx=f('P'); My=f('Q'); L=f('F'); L0=0.8*L
    a=30+d/2; xs=np.linspace(-(350-a),350-a,7); ys=100-a
    bars=np.array([(x,y) for y in (ys,-ys) for x in xs]); Ab=math.pi*d*d/4
    e0x=max(max(L/600,700/30),abs(My)/N*1e3,10); e0y=max(max(L/600,200/30),abs(Mx)/N*1e3,10)
    Ncr=[]
    for h,b,e,coord in ((700,200,e0x,bars[:,0]),(200,700,e0y,bars[:,1])):
        I=b*h**3/12; Is=Ab*(coord**2).sum()+len(bars)*math.pi*d**4/64
        kb=0.15/(2.0*(0.3+min(max(e/h,0.15),1.5)))
        Ncr.append(math.pi**2*(kb*Eb*I+0.7*Es*Is)/L0**2/1e3)
    eta=[1 if L0/(0.288*h)<14 else 1/(1-N/n) for h,n in zip((700,200),Ncr)]
    Mxt=N*eta[1]*e0y/1e3; Myt=N*eta[0]*e0x/1e3; Md=math.hypot(Mxt,Myt)
    chk=max(abs(Ncr[0]/f('T')-1),abs(Ncr[1]/f('U')-1),abs(Md/f('Y')-1),abs(e0x/f('R')-1),abs(e0y/f('S')-1))
    al=math.atan2(Myt,Mxt)
    def NM(th,c,rule):
        n=np.array([math.sin(th),math.cos(th)]); top=350*abs(n[0])+100*abs(n[1])
        dd=top-(X*n[0]+Y*n[1]); ds=top-bars@n
        sig=np.clip(0.0035*(1-ds/c)*Es,-Rs,Rs); inb=ds<=0.8*c
        Fc=Rb*4*np.clip((0.8*c-dd)/2+0.5,0,1)
        s=sig-Rb*(np.sign(sig) if rule=='sign' else inb)
        F=s*Ab
        return (Fc.sum()+F.sum())/1e3,(Fc@Y+F@bars[:,1])/1e6,(Fc@X+F@bars[:,0])/1e6
    def atN(N0,th,rule):
        lo,hi=0.5,1e5
        for _ in range(40):
            m=math.sqrt(lo*hi)
            if NM(th,m,rule)[0]<N0: lo=m
            else: hi=m
        return NM(th,lo,rule)
    def cap_like(N0): r=atN(N0,math.radians(85),'sign'); return math.hypot(r[1],r[2])
    def cap_true(N0):
        lo,hi=0.0,math.pi/2
        for _ in range(22):
            th=(lo+hi)/2; rr=atN(N0,th,'comp')
            if math.atan2(rr[2],rr[1])<al: lo=th
            else: hi=th
        rr=atN(N0,(lo+hi)/2,'comp'); return math.hypot(rr[1],rr[2])
    Nmax=NM(math.pi/4,1e5,'comp')[0]
    def FS(cap):
        lo,hi=0.05,Nmax*0.999/N
        for _ in range(18):
            k=(lo+hi)/2
            if cap(k*N)>k*Md: lo=k
            else: hi=k
        return k
    res=(v['A'],v['B'],v['C'],int(d),round(N),round(Md,1),chk,f('Z'),FS(cap_like),FS(cap_true))
    out.append(res)
    print('%s %-10s-%-10s d%d N=%5d Md=%6.1f  lech Ncr/e0/M %.1e | FS DCE %.3f  mo phong DCE %.3f (%+.1f%%)  uon xien dung %.3f (DCE cao hon %+.0f%%)'%(res[:7]+(res[7],res[8],(res[8]/res[7]-1)*100,res[9],(res[7]/res[9]-1)*100)),flush=True)
