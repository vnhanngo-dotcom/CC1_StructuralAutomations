# So kết quả Excel (chay_excel.ps1) với bản đối chứng ndm_ref.py:
#   python -I tools/c01/kiem/so_python.py tools/c01/kiem/cases.json <excel_out.json>
import sys,json,math
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0,'tools/c01'); import ndm_ref as r
cases=json.load(open(sys.argv[1],encoding='utf-8')); ex=json.load(open(sys.argv[2],encoding='utf-8-sig'))
BT={"B22.5":(13.0,28750),"B30":(17.0,32500)}; TH={"CB500-V":(435,435,400)}
cur={}
print('| Trường hợp | M*33 Excel / Py | M*22 Excel / Py | θ Excel / Py | FS Excel | FS Python | Lệch | Tính lại (s) |')
print('|---|---|---|---|---|---|---|---|')
for c,e in zip(cases,ex):
    cur.update(c); g=cur
    Rb,Eb=BT[g['VL_CapBT']]; Rs,Rscl,Rscs=TH[g['VL_Thep']]; Rsc=Rscs if g['VL_NganHan']=='Có' else Rscl
    if g['TD_Loai']=='Cột': bars=r.thep_cot(g['TD_Cx'],g['TD_Cy'],g['TD_nX'],g['TD_nY'],g['TD_d'],g['TD_c'])
    else: bars=r.thep_vach(g['TD_Cx'],g['TD_Cy'],g['TD_Lb'],g['TD_nB'],g['TD_nG'],g['TD_dB'],g['TD_dG'],g['TD_c'])
    m33,m22=r.uon_doc(g['TD_Cx'],g['TD_Cy'],g['TD_H'],g['TD_PsiX'],g['TD_PsiY'],g['NL_N'],g['NL_M33'],g['NL_M22'],bars,Eb,g['TD_PhiL'],g['TD_E0Hai']=='Có')
    td=r.TietDien(g['TD_Cx'],g['TD_Cy'],bars,Rb*g['VL_gb1']*g['VL_gb3'],Rs,Rsc,60,60)
    fs,th,b,_=td.fs(g['NL_N'],m33,m22)
    print(f"| {c['ten']} | {e['NL_M33t']:.2f} / {m33:.2f} | {e['NL_M22t']:.2f} / {m22:.2f} | {e['TT_Theta']:.2f} / {th:.2f} | {e['KQ_FS']:.4f} | {fs:.4f} | {100*(e['KQ_FS']/fs-1):+.2f} % | {e['giay']:.2f} |",flush=True)
