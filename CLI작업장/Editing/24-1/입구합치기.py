"""34곳 새 입구 + 옛 1호 자리(언덕) 되돌리기 → 입구_모두.json. 되돌리기는 12/24 백업(사당입구_전)과 지금 정본이 다른 칸을 백업대로"""
import json; from 입구쓰기 import *
x,y,z=SITE1_OLD; N_=60; a=(L.AR,x-N_,x+N_+1,z-N_,z+N_+1,-64,200); now=C.load_box(SRC,*a[1:]); old=C.load_box(W/'백업/15-1/24-1_사당입구_전/region',*a[1:]); K=io.REG.keys; q=np.argwhere(now!=old); r=np.hypot(q[:,2]-N_,q[:,1]-N_)
back=[dict(x=int(x-N_+c),y=int(b-64),z=int(z-N_+d),전=K[now[b,d,c]],후=K[old[b,d,c]]) for b,d,c in q]; print('되돌릴 칸',len(back),'가운데서 가장 먼 칸',round(float(r.max()),1),'y',q[:,0].min()-64,q[:,0].max()-64)
json.dump(back,open('입구_옛1호되돌림.json','w',encoding='utf8'),ensure_ascii=False)
# 새 입구 = 놓기 전 땅 + 입구_<k>.json. 지금 정본과 견줘 다른 칸만 씀(앞서 놓은 입구를 걷는 칸 포함)
T={(e['x'],e['y'],e['z']):e['후'] for e in back}; 
for k in SITE:
    if k==2: continue
    for e in json.load(open(f'입구_{k}.json',encoding='utf8')): q=(e['x'],e['y'],e['z']); assert q not in T,(k,q); T[q]=e['후']
import os; PREV=json.load(open('입구_앞판.json',encoding='utf8')) if os.path.exists('입구_앞판.json') else []
for e in PREV: T.setdefault((e['x'],e['y'],e['z']),e['전'])          # 앞판에만 있던 칸은 놓기 전으로
from collections import defaultdict; by=defaultdict(list); [by[a>>4,c>>4].append((a,b,c)) for a,b,c in T]; A=[]
def st(s): n,_,q=s.rstrip(']').partition('['); return io.REG.get(n,**dict(v.split('=') for v in q.split(',') if v))
for (cx,cz),l in sorted(by.items(),key=lambda e:(e[0][0]>>5,e[0][1]>>5)):
    v=C.load_box(L.AR,cx*16,cx*16+16,cz*16,cz*16+16,-64,320)
    for a,b,c in l:
        u=v[b+64,c&15,a&15]
        if u!=st(T[a,b,c]): A.append(dict(x=a,y=b,z=c,전=io.REG.keys[u],후=T[a,b,c]))
json.dump(A,open('입구_모두.json','w',encoding='utf8'),ensure_ascii=False); print('정본에 쓸 칸',len(A),'리전',len({(e['x']>>9,e['z']>>9) for e in A}),'뜻한 칸',len(T))
