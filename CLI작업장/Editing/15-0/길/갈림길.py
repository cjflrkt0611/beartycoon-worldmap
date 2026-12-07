"""길 노선망의 갈림길 차수(몇 거리인지) 재기. 입력 Editing/15-0/길/노선.npz(4칸 격자)."""
import sys, json, numpy as np
from pathlib import Path
from scipy import ndimage as nd
WS=Path(__file__).resolve().parents[3]
d=np.load(WS/'Editing/15-0/길/노선.npz'); K=int(d['K']); o=d['origin']
NET=(d['W']>0)|d['OLD']
NET=nd.binary_closing(NET,iterations=1)
ys,xs=np.nonzero(NET); res=[]
R1,R2=3,5
for i,j in zip(ys,xs):
    a0,a1,b0,b1=max(0,i-R2),i+R2+1,max(0,j-R2),j+R2+1
    win=NET[a0:a1,b0:b1]; yy,xx=np.mgrid[a0:a1,b0:b1]; r=np.hypot(yy-i,xx-j)
    ring=win&(r>=R1)&(r<=R2)
    lab,n=nd.label(ring,structure=np.ones((3,3)))
    if n>=3: res.append((n,i,j))
# 가까운 점 묶기
res.sort(reverse=True); taken=np.zeros(NET.shape,bool); out=[]
for n,i,j in res:
    if taken[max(0,i-6):i+7,max(0,j-6):j+7].any(): continue
    taken[i,j]=True; out.append(dict(거리=n,x=int(o[0]+j*K),z=int(o[1]+i*K)))
print('갈림길',len(out),'5거리 이상',[g for g in out if g['거리']>=5])
print('차수 분포',{k:sum(1 for g in out if g['거리']==k) for k in range(3,9)})
json.dump(out,open(WS/'QA/15-0/길_갈림길.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
