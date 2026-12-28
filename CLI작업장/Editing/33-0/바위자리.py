"""고원 다섯에 풍화 바위 자리 고르기 → _바위자리.json"""
import numpy as np, json, scipy.ndimage as ND; from PIL import Image, ImageDraw; from pathlib import Path
d=np.load('_고원.npz'); G,F=d['G'].astype(int),d['F']; X0,Z0=4230,1030; PV=Path('../../Preview/33-0')
top=G>100; top=ND.binary_opening(top,np.ones((9,9))); lb,n=ND.label(top); 
bad=(F&(1|4|8)>0)|~top; free=ND.distance_transform_edt(~bad); tr=ND.distance_transform_edt(~(F&2>0)); free=np.minimum(free,tr+1.5)
gy,gx=np.gradient(ND.gaussian_filter(G.astype(float),2)); sl=ND.maximum_filter(np.hypot(gx,gy),13)
PL=dict(서=(4330,4690,1770,2105),북서=(4595,4815,1345,1630),북동=(5295,5545,1360,1665),남동=(5250,5580,1975,2265),남=(4900,5215,2115,2345)); rg=np.random.default_rng(8); out=[]
cx_,cz_=5065,1780
for nm,(a,b,c,e) in PL.items():
    M=np.zeros(G.shape,bool); M[c-Z0:e-Z0,a-X0:b-X0]=1; M&=sl<.75; pts=[]
    def pick(r,sep,k,near=None,kinds=None):
        for _ in range(k):
            s=np.where(M&(free>r),1.,0)
            zz,xx=np.mgrid[:G.shape[0],:G.shape[1]]
            for q in pts: s[np.hypot(xx-q[0]+X0,zz-q[1]+Z0)<sep+q[2]+r]=0
            if near is not None: dd=np.hypot(xx-near[0]+X0,zz-near[1]+Z0); s*=(dd<near[2]+r+26)
            idx=np.argwhere(s>0)
            if not len(idx): continue
            w=free[tuple(idx.T)]; 
            if near is None: i=idx[rg.choice(np.argsort(-w)[:max(1,len(w)//6 if r<14 else len(w)//12)])]
            else: i=idx[rg.integers(len(idx))]
            pts.append((int(i[1]+X0),int(i[0]+Z0),r,kinds[len(pts)%len(kinds)] if kinds else ''))
    pick(17,60,1); big=[q for q in pts if q[2]==17]
    if not big: pick(14,60,1); big=[q for q in pts if q[2]==14]
    for q in big[:1]: pick(5,4,2,near=q)
    pick(10,34,2); m=[q for q in pts if q[2]==10]
    for q in m[:1]: pick(4,3,2,near=q)
    pick(6,26,1)
    for q in pts: out.append(dict(고원=nm,x=q[0],z=q[1],r=q[2],y=int(G[q[1]-Z0,q[0]-X0])))
    print(nm,[(q[0],q[1],q[2]) for q in pts])
json.dump(out,open('_바위자리.json','w',encoding='utf8'),ensure_ascii=False); im=Image.open(PV/'_고원.png'); dr=ImageDraw.Draw(im)
for q in out: dr.ellipse([q['x']-X0-q['r'],q['z']-Z0-q['r'],q['x']-X0+q['r'],q['z']-Z0+q['r']],outline=(255,160,0),width=3)
im.save(PV/'_바위자리.png'); print(len(out))
