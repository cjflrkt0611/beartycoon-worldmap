"""37-13 야영지 차리기(정본 읽기만). 방향 셋 가운데 가장 평평한 쪽으로 돌려 놓고, 사람·탈것·깃대·횃불(던전 티어 수)·모닥불·짐을 땅 높이에 맞춤 → 방랑자자리.json"""
from 공용 import *; import json,math; from 걷는땅 import walk; from 방랑자 import P,무리; from 방랑자모습 import 탐,높이; from multiprocessing import Pool
중심={1:(3508,89,2881),2:(1632,-12,2881),3:(4539,-10,3083),4:(1150,-13,1908),5:(4219,9,2005),6:(4153,15,1170),7:(2063,2,3922),8:(2807,-6,2118),9:(2984,-12,3748)}
사람칸=[(.5,3.2,0),(-2.5,.9,-35),(2.7,.3,40),(-1.3,-2.5,10),(1.7,-2.6,-20)]   # (오른쪽, 앞, 몸 돌림): 첫째가 길잡이
탈칸=[(5.6,2.6,-12),(-6.0,-1.6,28),(5.4,-3.6,70)]; 깃=(-3.9,4.3); 짐=[(-4.3,-4.1,'barrel[facing=up]',.8),(-3.4,-4.5,'spruce_planks',.55),(3.3,-4.6,'hay_block',.8)]
def 길쪽(x,z):   # 예상 동선(38-0/동선.npz)에서 40칸 안 가장 붐비는 길의 가장 가까운 칸 쪽 방위(yaw)
    f=np.load('../38-0/동선.npz')['flow']; i,j=z//8,x//8; q=f[i-5:i+6,j-5:j+6]; c=np.argwhere(q>=q.max()*.4)-5; c=c[(c**2).sum(1)>0]; v=c[(c**2).sum(1).argmin()]; return math.degrees(math.atan2(-v[1],v[0]))
def lay(a):
    g,(X,Y,Z)=a; R=16; V=rdw(X-R,X+R,Z-R,Z+R,Y-10,Y+20); nm=np.array(io.REG.names).astype(str); air,sol,st,ok,L=walk(V,nm); air=air>0; st=(st>0)&(ok>0)
    bad=np.array([q.endswith(('_leaves','_log','ice')) or q in('campfire','fire','lava','magma_block','cactus','sweet_berry_bush') for q in nm]+[False])[V]
    def gr(x,z):   # 서는 높이
        i,j=int(math.floor(z))-Z+R,int(math.floor(x))-X+R; c=[k for k in range(1,28) if st[k,i,j] and not bad[k-1,i,j] and abs(k-10)<=3]
        return min(c,key=lambda k:abs(k-10))+Y-10 if c else None
    def gm(x,z,e=.38):   # 발이 턱에 걸치면 높은 쪽
        q=[v for v in (gr(x+a,z+b) for a in(-e,e) for b in(-e,e)) if v is not None]; return (max(q),max(q)-min(q)) if len(q)==4 else (Y,9)
    sz=무리[g-1][5]; n=sum(p[0]==g for p in P); who=[p[2] for p in P if p[0]==g]; ride={탐[f'탈것{g}_{j}']:j for j in range(len(sz)) if f'탈것{g}_{j}' in 탐}; best=None; 길=길쪽(X,Z)
    for t in range(0,360,15):
        r=math.radians(t); f=(-math.sin(r),math.cos(r)); rt=(-math.cos(r),-math.sin(r)); at=lambda u,v,rt=rt,f=f:(X+.5+rt[0]*u+f[0]*v,Z+.5+rt[1]*u+f[1]*v)   # yaw t 앞 f, 오른쪽 rt
        pts=[at(*c[:2]) for c in 사람칸[:n]]+[at(c[0]+du,c[1]+dv) for c in 탈칸[:len(sz)] for du in(-.8,0,.8) for dv in(-1,0,1)]+[at(*깃),at(*깃[:1],깃[1]-1),at(0,0)]+[at(*b[:2]) for b in 짐]+[at(u,v) for u in(-3,0,3) for v in(5,7,9,11)]
        h=[gr(*q) for q in pts]; miss=sum(q is None for q in h); hh=[abs(q-Y) for q in h if q is not None]; s=miss*3+sum(hh)+max(hh)*2+sum(gm(*at(*c[:2]))[1]*4+abs(gm(*at(*c[:2]))[0]-Y)*2 for c in 사람칸[:n])+sum(gm(*at(*c[:2]),.8)[1]*4 for c in 탈칸[:len(sz)])
        s+=5*(1-math.cos(math.radians(t-길)))
        if best is None or s<best[0]: best=(s,t,at,miss,max(hh))
    s,t,at,miss,mx=best; W=lambda a:(a+180)%360-180; g_=lambda x,z:(lambda q:Y if q is None else q)(gr(x,z)); 사,탈,소={},{},[]; vx,vz=at(1.2,9.4); view=[math.floor(vx)+.5,0,math.floor(vz)+.5]; view[1]=g_(view[0],view[2])
    for j,(kd,kw,w) in enumerate(sz): x,z=at(*탈칸[j][:2]); 탈[f'탈것{g}_{j}']=[x,gm(x,z,.6)[0],z,W(t+탈칸[j][2])]
    slot=0
    for k in who:
        if k in ride: q=f'탈것{g}_{ride[k]}'; x,y,z,yw=탈[q]; r=math.radians(yw); b=.12; 사[k]=[x+math.sin(r)*b,round(y+높이(q),3),z-math.cos(r)*b,yw]
        else: u,v,d=사람칸[slot]; slot+=1; x,z=at(u,v); 사[k]=[x,gm(x,z)[0],z,W(t+d)]
        사[k].append(view)
    B=lambda b,x,z,s,dy=0.: 소.append(['b',b,x-s[0]/2,g_(x,z)+dy,z-s[2]/2,list(s),0])
    B('campfire[lit=true]',*at(0,0),(1,1,1)); fx,fz=at(*깃); hy=4.4
    B('stripped_spruce_log',fx,fz,(.16,hy,.16)); y0=g_(fx,fz); 소.append(['b','cyan_wool',fx+.08,y0+hy-1.15,fz-.04,[1.7,1.0,.08],0]); 소.append(['b','yellow_wool',fx+.08,y0+hy-.72,fz-.05,[1.7,.16,.10],0]); 소.append(['b','gold_block',fx-.13,y0+hy,fz-.13,[.26,.2,.26],0]); B('cobblestone',fx,fz,(.5,.22,.5))
    T=무리[g-1][2]; r0=math.radians(t)
    for i in range(T):   # 깃대 앞 부채꼴로 티어 수만큼
        a=math.radians((i-(T-1)/2)*30); u,v=깃[0]+1.25*math.sin(a),깃[1]+1.25*math.cos(a); x,z=at(u,v); y=g_(x,z); 소.append(['b','spruce_planks',x-.05,y,z-.05,[.1,.62,.1],0]); 소.append(['b','torch',x-.5,y+.55,z-.5,[1,1,1],0])
    for u,v,b,s_ in 짐: B(b,*at(u,v),(s_,s_,s_))
    return g,사,탈,소,(t,miss,mx,round(s,1),(X,Y,Z))
if __name__=='__main__':
    O=dict(사람={},탈것={},소품={})
    후보={}
    with Pool(5) as p:
        best_={}
        for r_ in p.imap(lay,[(g,(x+a,y,z+b)) for g,c in 중심.items() for x,y,z in 후보.get(g,[c]) for a in(-3,0,3) for b in(-3,0,3)]):
            if r_[0] not in best_ or r_[4][3]<best_[r_[0]][4][3]: best_[r_[0]]=r_
        for g,a,b,c,i in best_.values(): O['사람'].update(a); O['탈것'].update(b); O['소품'][str(g)]=c; print(g,무리[g-1][0],'방향·빈 칸·높이 차',i,'소품',len(c))
    json.dump(O,open('방랑자자리.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
