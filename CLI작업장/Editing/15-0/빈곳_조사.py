"""네 지역(엘프·화산·황혼·로비) 안의 큰 빈 곳 찾기(읽기만). 빈 곳 = 건물·인공물·랜드마크·새 길에서 먼 마른 땅. 가장 큰 빈 원부터 욕심 선택."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS=Path(__file__).resolve().parents[2]
d=np.load(WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
G=d['ground'].astype(int); F=d['fluid'].astype(int); A=d['art']; T=d['top'].astype(int); TR=d['tree']; BIO=d['biome']; BN=d['biomes']
S=4; n=6000//S
art=A[:n*S,:n*S].reshape(n,S,n,S).any((1,3)); wet=(F>G)[:n*S,:n*S].reshape(n,S,n,S).mean((1,3))>0.3
J=json.load(open(WS/'QA/15-0/길노선.json',encoding='utf8')); road=np.zeros((n,n),bool)
for r in J['노선']:
    for x,z in r['점']: road[z//S,x//S]=True
o=np.load(WS/'Editing/15-0/길/노선.npz'); K=int(o['K']); oo=o['origin']; zi,xi=np.nonzero(o['OLD']); road[(zi*K+oo[1])//S,(xi*K+oo[0])//S]=True
SIGHT=[(3088,3219),(1190,1255),(1030,2870),(4420,600),(1072,2918)]
occ=art|road
dist=nd.distance_transform_edt(~occ)*S
REG={'네 지역 사이 가운데 들':(1350,1650,2800,2900)}
out={}
for nm,(x0,z0,x1,z1) in REG.items():
    sub=dist[z0//S:z1//S,x0//S:x1//S].copy(); sub[wet[z0//S:z1//S,x0//S:x1//S]]=0
    yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]; cy,cx_=sub.shape[0]/2,sub.shape[1]/2
    edge=np.minimum.reduce([yy,xx,sub.shape[0]-1-yy,sub.shape[1]-1-xx])*S          # 지역 테두리에서 거리
    sub=np.minimum(sub,edge)                                                      # 지역 안쪽으로 빈 원만
    picks=[]
    for _ in range(7):
        sc_=sub-0.25*np.hypot(yy-cy,xx-cx_)*S
        k=np.unravel_index(np.argmax(sc_),sub.shape); r=sub[k]
        if r<35: break
        cx,cz=x0+k[1]*S+2,z0+k[0]*S+2
        g=G[cz-20:cz+20,cx-20:cx+20]; b=BN[np.bincount(BIO[cz-10:cz+10,cx-10:cx+10].ravel()).argmax()]
        picks.append(dict(x=int(cx),z=int(cz),빈반지름=int(r),땅Y=int(np.median(g)),높낮이=int(g.max()-g.min()),나무비율=round(float(TR[cz-30:cz+30,cx-30:cx+30].mean()),2),바이옴=str(b)))
        yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]; sub[np.hypot(yy-k[0],xx-k[1])*S<r*1.6]=0
    out[nm]=picks; print(nm,picks,flush=True)
json.dump(out,open(WS/'QA/15-0/빈곳_네지역.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
