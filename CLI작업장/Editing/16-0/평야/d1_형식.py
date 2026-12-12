# -*- coding: utf-8 -*-
"""16-0 칸 파일 형식 살피기(세계 읽기 없음)"""
import numpy as np, json, glob, os
H=os.path.dirname(os.path.abspath(__file__)); E=os.path.dirname(H)
for p in sorted(glob.glob(E+'/**/*',recursive=True)):
    b=os.path.basename(p)
    if '칸' not in b or not b.endswith(('.json','.npz')) or '서버' in p: continue
    r=os.path.relpath(p,E)
    if b.endswith('.npz'):
        z=np.load(p,allow_pickle=True); print(r,'|',[(k,z[k].shape,str(z[k].dtype)) for k in z.files][:8])
    else:
        s=open(p,encoding='utf8').read(300).replace('\n',' '); i=s.find('"x"'); print(r,'|',s[:110],'...',s[max(i-10,0):i+60] if i>0 else 'x 없음')
rec=json.load(open(E+'/길지우기/설치기록.json',encoding='utf8')); print(len(rec),rec[0])
for e in rec:
    q=e['box']
    if (440<=q['x2'] and q['x1']<=1700 and 3380<=q['z2'] and q['z1']<=4520) or (1900<=q['x2'] and q['x1']<=3400 and 3440<=q['z2'] and q['z1']<=4450): print(e['label'],q)
