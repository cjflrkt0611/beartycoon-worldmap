"""큰 강줄기 후보 셋: 가장 덜 깎는 길, 깎는 높이, 낚시 자리 거리. 4칸 간격, 읽기만"""
import numpy as np, json, heapq
from scipy import ndimage as ND
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image,ImageDraw,ImageFont
x0,z0=2400,2500; q=np.load('_땅.npz'); g=ND.median_filter(q['g'][::4,::4],5).astype(float); b=ND.maximum_filter(q['built'],5)[::4,::4]; w=q['w'][::4,::4]; H,W=g.shape
b=ND.binary_opening(b,iterations=1)|ND.maximum_filter(q['built'],3)[::4,::4]&False|(ND.uniform_filter(q['built'].astype(np.float32),9)[::4,::4]>.12)
far=ND.distance_transform_edt(~b)*4
t=json.load(open('../41-0/_자리.json',encoding='utf8'))
slope=np.hypot(*np.gradient(ND.gaussian_filter(g,2)))/4
def path(pts):
    C=1+np.clip(g-84,0,40)**1.6/18+np.where(far<14,60,0)+np.where(far<26,4,0)+np.clip(84-g,0,30)*.0; C[w>-999]=np.minimum(C[w>-999],.6); C=C+ND.gaussian_filter(np.random.default_rng(4).standard_normal(C.shape),9)*9*.6; C=np.maximum(C,.4)
    ids=np.arange(H*W).reshape(H,W); R,Cc,D=[],[],[]
    for dz,dx in ((0,1),(1,0),(1,1),(1,-1),(1,2),(2,1),(1,-2),(2,-1)):
        a=np.s_[0:H-dz,max(0,-dx):W-max(0,dx)]; e=np.s_[dz:H,max(0,dx):W+min(0,dx)]; c=(C[a]+C[e])/2*np.hypot(dz,dx); R.append(ids[a].ravel());Cc.append(ids[e].ravel());D.append(c.ravel())
    G=coo_matrix((np.concatenate(D),(np.concatenate(R),np.concatenate(Cc))),shape=(H*W,H*W)).tocsr(); o=[]
    for p,r in zip(pts,pts[1:]):
        s=ids[(p[1]-z0)//4,(p[0]-x0)//4]; e=ids[(r[1]-z0)//4,(r[0]-x0)//4]; _,pr=dijkstra(G,directed=False,indices=s,return_predecessors=True); k=e; l=[]
        while k!=s: l.append(k); k=pr[k]
        o+=[s]+l[::-1]
    o=np.array(o); return np.c_[o%W,o//W]
cand={'가 서쪽으로 도는 강':[(3232,2976),(3092,2936),(2864,3080),(2748,3260),(2700,3464),(2690,3600),(2700,3800)],
 '나 호수를 지나 남쪽으로':[(3232,2976),(3404,3020),(3440,3150),(3420,3260),(3350,3480),(3380,3600),(3380,3810)],
 '다 호수에서 나와 남쪽으로':[(3344,3180),(3400,3260),(3350,3480),(3380,3600),(3380,3810)]}
Z=np.load('../41-0/_방안.npz'); S=4; fs=Z['fs']|Z['cave']; wet=Z['wet']; gg=np.load('../41-0/_흐름.npz')['g']; land=~wet&(gg>-40); hill=np.zeros_like(land); hill[2690//4:3700//4,2450//4:3820//4]=1; hill&=land
def stat(m): D=ND.distance_transform_edt(~(fs|m))*4; return round(float(np.median(D[hill]))),round(100*float((D[hill]>200).mean()))
print('지금(동굴 뒤)',stat(np.zeros_like(fs))); out={}
ponds={k:Z[k][1] for k in('언1','언2','언3','언4','언5')}; import itertools
for n,p in cand.items():
    P=path(p); out[n]=P; h=g[P[:,1],P[:,0]]; lv=np.minimum.accumulate(h); L=np.hypot(*np.diff(P,axis=0).T).sum()*4; top=h>60; m=np.zeros_like(fs); m[P[:,1]+z0//4,P[:,0]+x0//4]=1; m=ND.binary_dilation(m,iterations=2)
    c=(h-lv)[top]; print(n,'길이',round(L),'고원 위',round(L*top.mean()),'깎는 높이 평균/최대',round(c.mean(),1),c.max(),'| 수면 처음/벼랑',lv[0],lv[top][-1],'지은 것 14칸 안',int((far[P[:,1],P[:,0]]<14).sum()),'| 강만',stat(m))
    r=sorted((stat(m|ponds[a]|ponds[c_])+((a,c_),) for a,c_ in itertools.combinations(ponds,2)),key=lambda t:t[1]*3+t[0]); print('   못 둘까지 좋은 순',r[:3])
    print('   ',[(int(x*4+x0),int(z*4+z0),int(h[i]),int(lv[i])) for i,(x,z) in enumerate(P) if i%max(1,len(P)//22)==0])
np.savez('_후보.npz',**{k[0]:v for k,v in out.items()})
gy,gx=np.gradient(g); sh=np.clip(1-.06*(gx+gy),.45,1.4)[...,None]; c=np.stack([95+g*.9,135+g*.55,80+g*.55],-1)*sh; c[w>-999]=(40,110,215); c[q['built'][::4,::4]]=(150,110,80)
im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((W*3,H*3),0); d=ImageDraw.Draw(im); ft=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',20)
for (n,P),col in zip(out.items(),((0,235,255),(255,230,60),(255,130,200))): d.line([tuple(a) for a in (P*3+1).tolist()],fill=col,width=9); a=P[len(P)*2//5]*3; d.text((a[0]+12,a[1]),n,font=ft,fill=col,stroke_width=3,stroke_fill=(20,20,20))
for k,v in ponds.items():
    zz,xx=np.nonzero(v); [d.point]; d.ellipse(((xx.mean()-600)*3-14,(zz.mean()-625)*3-14,(xx.mean()-600)*3+14,(zz.mean()-625)*3+14),outline=(255,255,255),width=3)
im.save('../../Preview/41-1/강후보.png')
