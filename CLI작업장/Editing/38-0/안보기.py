"""꾸민 실내 보기. python 안보기.py 인형집|눈 <저장> <번호…>  (인형집=층마다 지붕 걷고 위에서 비스듬히, 눈=방마다 눈높이, 앞에 '전'을 붙이면 지금 모습)"""
from 살림 import *; from 설계 import 안; import 사람그림 as SG
GT=SG.GT; _tx=GT.tex
import inspect
from functools import lru_cache
@lru_cache(None)
def tex2(n,top):
    m={'spruce_shelf':'spruce_planks'}
    if n.endswith('_shelf'): 
        a=np.array(_tx(n.replace('_shelf','_planks'),top)).copy(); r=np.random.default_rng(len(n)); 
        if not top:
            for u0,c in((1,(170,60,50)),(6,(70,120,160)),(11,(200,170,70))): a[4:12,u0:u0+4,:3]=c
        return a
    if n.endswith('_carpet') : n=n.replace('_carpet','_wool')
    if n.endswith(('_banner','_bed')): n='white_wool' if top and n.endswith('_bed') else n.replace('_wall_banner','_wool').replace('_banner','_wool').replace('_bed','_wool')
    if n.startswith('potted_') or n in('azalea',): return np.ones((16,16,3),np.float32)*np.array((95,150,70) if n not in('potted_poppy','potted_red_mushroom','potted_crimson_fungus') else (190,70,55),np.float32)
    if n=='campfire': return np.ones((16,16,3),np.float32)*np.array((235,140,50),np.float32)
    if n.endswith('candle'): return np.ones((16,16,3),np.float32)*np.array((250,220,140),np.float32)
    if n in('water_cauldron','lava_cauldron'): return np.ones((16,16,3),np.float32)*np.array((60,110,190) if top and n[0]=='w' else (240,120,30) if top else (75,75,80),np.float32)
    for q in('_slab','_stairs','_pressure_plate'):
        if n.endswith(q) and n.split('_')[0] in('oak','spruce','dark'): n=n.replace(q,'_planks')
    a=np.array(_tx(n,top),np.float32)[...,:3]; m_=a.reshape(-1,3).mean(0)
    if m_[0]>120 and m_[2]>140 and m_[1]<90 and 'purple' not in n and 'magenta' not in n: miss.add(n); a=np.ones((16,16,3),np.float32)*np.array((130,115,95),np.float32)
    return a
miss=set(); GT.tex=tex2
def load(i,old=False):
    z=np.load(f'안_{i}.npz',allow_pickle=True); K=[str(k) for k in z['keys']]; m=GT.ids(K); return m[z['A' if old else 'V']],tuple(int(a) for a in z['O'])
def 층(a):
    i,y,old=a; V,O=load(i,old); k=y-O[1]; H=V.copy(); H[min(k+3,V.shape[0]-1):]=AIR; H[:max(0,k-3)]=AIR
    from 실내 import 상자; x0,x1,z0,z1,_,_=상자(i); r,_,_,_=방(i,V,np.array(io.REG.names).astype(str)); q=np.argwhere(r[k]); lo,hi=q.min(0),q.max(0); cx,cz=O[0]+(lo[1]+hi[1])/2+.5,O[2]+(lo[0]+hi[0])/2+.5; w=max(hi[1]-lo[1]+3,(hi[0]-lo[0]+3)*1.15); d=w*1.02+2
    I=SG.draw(H,O,[],(cx,y+d*1.0,cz+d*.55),(cx,y,cz+w*.02),58,(760,640),title=f'{i} {이름[i]} {y}층{" (전)" if old else " (후)"}',ss=2); return I
def 눈(a):
    i,y,j,old=a; V,O=load(i,old); k=y-O[1]; r,_,h,_=방(i,V,np.array(io.REG.names).astype(str)); seeds=안[i][y][1]; c,rr,use=seeds[j]; 
    Vn,_=load(i); rn,_,hn,_=방(i,Vn,np.array(io.REG.names).astype(str)); q=np.argwhere(rn[k]); t=q[np.argmin(((q-[rr,c])**2).sum(1))]
    nm=np.array(io.REG.names).astype(str)[Vn]; free=rn[k]&~(nm[k+2]=='dark_oak_slab'); l,_=ND.label(free); C=np.argwhere(l==l[tuple(t)]); 
    best=None; cen=C.mean(0); AIRS=np.array([n in('air','cave_air') or n.endswith('_carpet') for n in np.array(io.REG.names).astype(str)]); E=AIRS[V if old else Vn][k+1]
    # 눈앞이 가장 넓게 트인 자리와 방향(빛줄기 9개)
    for p in C[::max(1,len(C)//50)]:
        if not E[tuple(p)]: continue
        for t in range(12):
            th=t*np.pi/6; D=[]
            for o in np.linspace(-.6,.6,9):
                u,q_=np.array((np.sin(th+o),np.cos(th+o))),1.
                while q_<16 and E[tuple(np.clip((p+.5+u*q_).astype(int),0,np.array(E.shape)-1))]: q_+=.5
                D.append(q_)
            s=min(D)*2+min(np.mean(D),9)
            if best is None or s>best[0]: best=(s,p,th)
    p,th=best[1],best[2]; return SG.draw(V,O,[],(O[0]+p[1]+.5,y+1.62,O[2]+p[0]+.5),(O[0]+p[1]+.5+np.cos(th)*5,y+.7,O[2]+p[0]+.5+np.sin(th)*5),84,(480,310),title=f'{i} {이름[i]} {y} {use}{" (전)" if old else " (후)"}',ss=2)
if __name__=='__main__':
    md,out=sys.argv[1:3]; ks=[int(a) for a in sys.argv[3:]]; old=md[0]=='전'; md=md.replace('전','')
    T=[(i,y,old) for i in ks for y in 안[i]] if md=='인형집' else [(i,y,j,old) for i in ks for y in 안[i] for j in range(len(안[i][y][1]))]
    with Pool(2) as p: R=p.map(층 if md=='인형집' else 눈,T,chunksize=1)
    n=3 if md=='인형집' else 4; w,h=R[0].size; I=Image.new('RGB',(w*n,h*-(-len(R)//n))); [I.paste(a,(q%n*w,q//n*h)) for q,a in enumerate(R)]; I.save(out,quality=90); print(I.size,miss)
