"""닻마다 그 땅에서 되는 퍼즐과 자리를 모두 찾음(정본 읽기만) → 본/될것.json. python 놓기.py <k/n>"""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H0+'/../48-0']
from 자리잡기 import *; import scipy.ndimage as ND, re; H=H0
땅바닥=re.compile(r'^(grass_block|dirt|coarse_dirt|rooted_dirt|podzol|mycelium|(pale_)?moss_block|mud|packed_mud|clay|gravel|sand|red_sand|(red_)?sandstone|smooth_sandstone|stone|andesite|diorite|granite|tuff|calcite|deepslate|cobbled_deepslate|(smooth_|polished_)?basalt|blackstone|snow_block|packed_ice|(\w+_)?terracotta|dripstone_block|(mossy_)?cobblestone|netherrack|black_concrete_powder|gray_concrete_powder)$')
숨길=re.compile(r'(log|wood|stone|cobble|andesite|tuff|basalt|granite|diorite|terracotta|bricks|planks|stairs|wall|leaves|mushroom|stem|snow_block|ice|deepslate|mud)')
R0=46
class 판3(판):
    def __init__(s,cx,cz):
        import numpy as np; s.R=R0; x0,x1,z0,z1=max(0,cx-R0),min(5999,cx+R0),max(0,cz-R0),min(5999,cz+R0); g=GR[z0:z1+1,x0:x1+1]; c=int(g[min(cz-z0,g.shape[0]-1),min(cx-x0,g.shape[1]-1)]); y0=max(-64,int(max(g.min(),c-40))-10); y1=min(318,int(min(g.max(),c+40))+34); s.o=(x0,y0,z0); G=땅(x0,x1,z0,z1,y0,y1); s.G=G; s.V=G.V; s.nm=G.nm
        ex=lambda a:np.append(a,np.zeros(len(s.nm)-len(a),bool)); s.plant=ex(TT['plant'])[s.V]; s.wat=(s.nm=='water')[s.V]; s.air=np.isin(s.nm,('air','cave_air','light'))[s.V]; s.fre=s.air|s.plant; s.so=~(s.air|s.plant|s.wat); W=G.W&s.fre; W[:-1]&=s.fre[1:]; W[:-2]&=s.fre[2:]; s.W=W
        바=np.array([bool(땅바닥.match(n)) for n in s.nm])[s.V]; 쓸=W.copy(); 쓸[1:]&=바[:-1]; 쓸[0]=False; 공=np.array([n in('short_grass','fern','short_dry_grass','leaf_litter','dandelion','poppy','snow','moss_carpet') for n in s.nm])[s.V]
        n=W.shape[0]; k=n-1-쓸[::-1].argmax(0); s.ok=쓸.any(0); s.h=np.where(s.ok,k+y0,-999); pl=np.take_along_axis(s.plant,k[None],0)[0]|np.take_along_axis(s.plant,np.minimum(k+1,n-1)[None],0)[0]; s.pl=pl*1.-.5*np.take_along_axis(공,k[None],0)[0]*pl
        art=ND.binary_dilation(AR[z0:z1+1,x0:x1+1],iterations=2); s.art=art[:s.ok.shape[0],:s.ok.shape[1]]; s.cr=np.isin(s.nm,('wheat','carrots','potatoes','beetroots'))[s.V].any(0); SS=GS[z0:z1+1,x0:x1+1]; s.편=(SS<=(5 if cx>3437 and cz>4760 else 4))[:s.ok.shape[0],:s.ok.shape[1]]; s.ok&=~s.art&~s.cr&s.편;   # 벽 구실 하는 지형 위는 뺌
        s.h[~s.ok]=-999
        wy=np.where(s.wat.any(0),n-1-s.wat[::-1].argmax(0),-1); s.wy=np.where(wy>=0,wy+y0,-999); s.dep=np.zeros_like(s.wy); 
        d=np.ones_like(s.ok); 
        for j in range(4): q=np.take_along_axis(s.wat,np.maximum(wy-j,0)[None],0)[0]&(wy-j>=0); d&=q; s.dep+=d
        up=np.take_along_axis(s.air,np.minimum(wy+1,n-1)[None],0)[0]&np.take_along_axis(s.air,np.minimum(wy+2,n-1)[None],0)[0]; s.dep[~up|(wy<0)]=0; s.c=(cx-x0,cz-z0); zz,xx=np.mgrid[:s.ok.shape[0],:s.ok.shape[1]]; s.r=np.hypot(xx-s.c[0],zz-s.c[1])
        u,q=np.unique(s.V[s.fre==0],return_counts=True); s.둘=dict(zip(s.nm[u],q.tolist()))
    def q(s,x,y,z): return (y-s.o[1],z-s.o[2],x-s.o[0])
    def ys(s,x,z):
        if not(0<=z-s.o[2]<s.W.shape[1] and 0<=x-s.o[0]<s.W.shape[2]): return []
        return [int(k)+s.o[1] for k in np.nonzero(s.W[:,z-s.o[2],x-s.o[0]])[0]]
    def H(s,x,z): i,j=z-s.o[2],x-s.o[0]; return int(s.h[i,j]) if 0<=i<s.h.shape[0] and 0<=j<s.h.shape[1] and s.ok[i,j] else None
    def 점(s,x,z): h=s.H(x,z); return None if h is None else (x,h,z)
    def 네모(s,w,d,lim=34,dh=0):   # w×d(x×z) 가 모두 같은 높이로 평평한 곳의 가운데. 닻에서 가깝고 풀이 적은 곳
        ho=s.h.astype(float); mx=ND.maximum_filter(ho,(d,w),mode='constant',cval=9e3); mn=ND.minimum_filter(ho,(d,w),mode='constant',cval=-999); m=(mn>-900)&(mx-mn<=dh)&(s.r<lim); 
        if not m.any(): return None
        c=s.r+22*ND.uniform_filter(s.pl,(d,w)); c[~m]=1e9; i,j=np.unravel_index(c.argmin(),c.shape); return (int(j)+s.o[0],int(s.h[i,j]),int(i)+s.o[2])
    def 트임(s,a,b): return s.보임((a[0]+.5,a[1]+1.3,a[2]+.5),(b[0]+.5,b[1]+1.3,b[2]+.5))
    def 길점(s,n,lo,hi,rng,판정=lambda p:True,꺾=75,tries=260,lim=30):
        zz,xx=np.nonzero(s.ok&(s.r<lim)); 
        if len(xx)<40: return None
        best=None
        for _ in range(tries):
            k=rng.integers(len(xx)); p=s.점(int(xx[k])+s.o[0],int(zz[k])+s.o[2]); L=[p]; th=rng.random()*6.283; 
            if not 판정(p): continue
            while len(L)<n:
                for _ in range(7):
                    t=th+math.radians(rng.uniform(-꺾,꺾)); d=rng.uniform(lo,hi); q=s.점(round(L[-1][0]+math.cos(t)*d),round(L[-1][2]+math.sin(t)*d))
                    if q and abs(q[1]-L[-1][1])<=5 and 판정(q) and all(math.dist(q,o)>lo*.8 for o in L) and s.길(L[-1],q)==0: L.append(q); th=t; break
                else: break
            if len(L)<n: continue
            sc=sum(s.pl[p[2]-s.o[2],p[0]-s.o[0]] for p in L)+.02*s.r[L[0][2]-s.o[2],L[0][0]-s.o[0]]
            if best is None or sc<best[0]: best=(sc,L)
            if sc<1: break
        return best and best[1]
    def 곁(s,p,lo,hi,피=(),보=()):   # p 가까이 설 자리(곰·보기)
        b=None
        for dx in range(-hi,hi+1):
            for dz in range(-hi,hi+1):
                d=math.hypot(dx,dz)
                if not lo<=d<=hi: continue
                q=s.점(p[0]+dx,p[2]+dz)
                if q is None or abs(q[1]-p[1])>3 or any(math.hypot(q[0]-o[0],q[2]-o[2])<1.8 for o in 피): continue
                v=sum(not s.트임(q,o) for o in 보); c=3*v+abs(q[1]-p[1])*.3+s.pl[q[2]-s.o[2],q[0]-s.o[0]]+.05*abs(d-(lo+hi)/2)
                if b is None or c<b[0]: b=(c,q,v)
        return b and b[1]
def 구석(s,rng,바닥=None):   # 나무·바위·벽에 등을 댄 칸. 앞이 트여 있음
    so=s.so; best=None; zz,xx=np.nonzero(s.ok&(s.r<32)|(s.h>-900)&(s.r<32)); 이름=s.nm
    for k in rng.permutation(len(xx))[:2600]:
        i,j=int(zz[k]),int(xx[k]); y=int(s.h[i,j]); 
        if y<-900 or not(3<i<so.shape[1]-4 and 3<j<so.shape[2]-4): continue
        K=y-s.o[1]; b=[(a,c) for a,c in((1,0),(-1,0),(0,1),(0,-1)) if so[K,i+c,j+a] and so[K+1,i+c,j+a] and 숨길.search(이름[s.V[K,i+c,j+a]])]
        if not 1<=len(b)<=3: continue
        a,c=b[0]; f=(-a,-c)
        if not all(s.H(j+s.o[0]+f[0]*t,i+s.o[2]+f[1]*t) is not None and abs(s.H(j+s.o[0]+f[0]*t,i+s.o[2]+f[1]*t)-y)<=1 for t in(1,2,3,4,8)): continue
        sc=-1.2*len(b)+s.pl[i,j]*1.5+.03*s.r[i,j]-(1.2*bool(so[K+2:K+7,i,j].any()))
        if best is None or sc<best[0]: best=(sc,(j+s.o[0],y,i+s.o[2]),f,이름[s.V[K,i+c,j+a]])
    return best
향=lambda a,b:round(math.degrees(math.atan2(-(b[0]-a[0]),b[2]-a[2])))
def 찾기(a):
    k,d=a; cx,cz=d['x'],d['z']; rng=np.random.default_rng(k); s=판3(cx,cz); O={}
    def 넣(퍼,**v): O[퍼]=v
    def 봄(c,L,lo=5,hi=9): return s.곁(c,lo,hi,(),L) or s.곁(c,3,hi+5)
    # 평평한 터
    q=s.네모(7,7)
    if q: x,y,z=q; 넣('짚단',가운데=(x,y,z-1),곰자리=(x,y,z+1,0),보기=s.점(x,z+3) and (x,y,z+3))
    q=s.네모(7,6)
    if q: x,y,z=q; 넣('무늬',본=(x-2,y,z),판=(x+2,y,z),곰자리=(x,y,z-2,0),보기=(x,y,z+2))
    for w,e in((13,7),(7,13)):
        q=s.네모(w,e)
        if q and '도토리' not in O: x,y,z=q; u,v=(5,1) if w>e else (1,5); st,ho=(x-u,y,z-v),(x+u-(u==5),y,z+v-(v==5)); 넣('도토리',시작=st,구멍=ho,밭=(x-w//2,x+w//2+.9,z-e//2,z+e//2+.9,y),곰자리=(*((ho[0]+1,y,ho[2]+1)),향((ho[0]+1,y,ho[2]+1),st)),보기=(st[0]-(u==5),y,st[2]-(v==5)))
    q=s.네모(5,5)
    if q:
        x,y,z=q; 돌=None
        for _ in range(60):
            t=rng.random()*6.283; p=s.점(round(x+math.cos(t)*9),round(z+math.sin(t)*9))
            if p and abs(p[1]-y)<=3 and s.길(p,q)==0: 돌=p; break
        if 돌: u=(돌[0]-x,돌[2]-z); b=(x-int(np.sign(u[0]))*2,y,z-int(np.sign(u[1]))*(0 if abs(u[0])>abs(u[1]) else 2)) if abs(u[0])>abs(u[1]) else (x,y,z-int(np.sign(u[1]))*2); 넣('돌',가운데=q,돌=돌,꼴='탑',곰자리=(*b,향(b,돌)),보기=s.곁(돌,2,5,(돌,)) or 돌)
    # 소리 따라
    for dh in(0,1,2):
        q=s.네모(11,7,30,dh)
        if q:
            x,y,z=q; L=[s.점(x+u,z+v) for u,v in((-4,0),(-2,-2),(2,-2),(4,0))]
            if all(L): 넣('따라',북=L,곰자리=(*s.점(x,z+1),0),보기=s.점(x,z+3) or s.곁(s.점(x,z+1),2,5)); break
    # 숨 쉬는 하나(땅)
    for dh in(0,1):
        q=s.네모(9,7,30,dh)
        if q:
            x,y,z=q; L=[s.점(x+u,z+v) for u,v in((-3,-1),(0,2),(1,-2),(3,1),(-2,2) if 0 else (-3,3) if s.점(x-3,z+3) else (-1,0))]
            if all(L): 넣('다른하나',더미=L,곰자리=(*L[3],0),보기=s.곁(q,5,8,(),L)); break
    # 걸어가는 것
    L=s.길점(5,8,13,rng); 
    if L: b=s.곁(L[-1],3,5,(L[-1],),(L[-1],)); b and 넣('꽃',점=L,곰자리=(*b,향(b,L[-1])),보기=s.곁(L[0],3,5,(L[0],),L[:2]) or L[0])
    L=s.길점(4,9,13,rng)
    if L: 넣('졸졸',길=L,곰자리=(*L[-1],향(L[-1],L[-2])),보기=s.곁(L[0],5,8,(),(L[0],)) or L[0])
    fr=s.fre
    def 둘레(p): i,j=p[2]-s.o[2],p[0]-s.o[0]; K=p[1]-s.o[1]; return 2<i<fr.shape[1]-3 and 2<j<fr.shape[2]-3 and bool(fr[K+1:K+4,i-1:i+2,j-1:j+2].all())
    L=s.길점(4,10,14,rng,둘레,60)
    if L: b=s.곁(L[-1],3,5,(L[-1],),(L[-1],)); b and 넣('고리',그루터기=L[0],고리=[(*q,향(p,q)) for p,q in zip(L,L[1:])],곰자리=(*b,향(b,L[-1])),보기=s.곁(L[0],2,4,(L[0],),L[:2]) or L[0],시간=int(max(200,sum(math.dist(p,q) for p,q in zip(L,L[1:]))*5.6)))
    # 등불 넷: 가운데 둘레 네 쪽
    for _ in range(80):
        zz,xx=np.nonzero(s.ok&(s.r<26)); 
        if len(xx)<30: break
        m=rng.integers(len(xx)); c=s.점(int(xx[m])+s.o[0],int(zz[m])+s.o[2]); t0=rng.random()*6.28; L=[s.점(round(c[0]+math.cos(t0+j*1.57)*rng.uniform(5,8)),round(c[2]+math.sin(t0+j*1.57)*rng.uniform(5,8))) for j in range(4)]
        if all(L) and max(p[1] for p in L+[c])-min(p[1] for p in L+[c])<=4 and all(s.길(c,p)==0 for p in L): 넣('등불',등=L,시간=320,곰자리=(*c,0),보기=s.곁(c,3,5,L+[c],L) or c); O['등불']['곰자리']=(*c,향(c,O['등불']['보기'])); break
    # 구석: 숨은 곰, 자는 곰
    b=구석(s,rng)
    if b: _,p,f,n=b; yw=향((0,0,0),(f[0],0,f[1])); v=s.점(p[0]+f[0]*4,p[2]+f[1]*4); 넣('변장',곰자리=(*p,yw),보기=v,기댄=str(n)); 넣('살금',곰자리=(*p,yw),보기=s.점(p[0]+f[0]*8,p[2]+f[1]*8),기댄=str(n))
    # 물
    w2=(ND.minimum_filter((s.dep>=2).astype(int),3)>0)&(s.r<38); w1=(s.dep>=1)&(s.r<38); best=None
    for i,j in np.argwhere(w2):
        x,z=int(j)+s.o[0],int(i)+s.o[2]; y=int(s.wy[i,j])+1   # 물 바로 위 칸
        for dx in range(-5,6):
            for dz in range(-5,6):
                r_=math.hypot(dx,dz)
                if not 2.2<=r_<=5: continue
                c=s.ys(x+dx,z+dz); c=[v for v in c if 2<=v-y<=14 and s.편[z+dz-s.o[2],x+dx-s.o[0]]]
                if not c: continue
                u=max(c); up=u-y; fl_=2.1+math.sqrt(up)*1.45
                if r_>fl_: continue
                if not all(s.fre[min(u+1-s.o[1]-int(up*t*t),s.fre.shape[0]-1),z+round(dz*(1-t))-s.o[2],x+round(dx*(1-t))-s.o[0]] or t>.9 for t in np.linspace(0,1,9)): continue
                sc=abs(up-5)*.25+abs(r_-3)*.3+.02*s.r[i,j]
                if best is None or sc<best[0]: best=(sc,(x,y,z),(x+dx,u,z+dz),int(s.dep[i,j]))
    if best:
        _,w,a_,dp=best; b=s.곁(w,3,9,(w,)) 
        if b and b[1]>=w[1]-1: 넣('풍덩',고리=w,발판=a_,깊이=dp,곰자리=(*b,향(b,w)),보기=s.곁(b,2,6,(b,),(w,)) or b)
    best=None
    for i,j in np.argwhere(w1&(s.dep>=1)):
        x,z=int(j)+s.o[0],int(i)+s.o[2]; y=int(s.wy[i,j])+1
        for dx,dz in((2,0),(-2,0),(0,2),(0,-2)):
            p=s.점(x+dx,z+dz)
            if p and 0<=p[1]-y<=1:
                sc=.05*s.r[i,j]+(p[1]-y)*.4-.3*min(3,s.dep[i,j])
                if best is None or sc<best[0]: best=(sc,(x,y,z),p,int(s.dep[i,j]))
    if best:
        _,w,p,dp=best; b=s.곁(p,3,5,(p,),(p,)); b and 넣('찌',찌=w,앉는곳=p,깊이=dp,곰자리=(*b,향(b,w)),보기=s.곁(p,2,4,(b,),(w,)) or p)
    ho=np.where(s.dep>=1,s.wy,-999).astype(float); m=(ND.minimum_filter(ho,(8,11),mode='constant',cval=-999)>-900)&(ND.maximum_filter(ho,(8,11))-ND.minimum_filter(ho,(8,11))==0)&(s.r<36)
    if m.any():
        c=np.where(m,s.r,1e9); i,j=np.unravel_index(c.argmin(),c.shape); x,z,y=int(j)+s.o[0],int(i)+s.o[2],int(s.wy[i,j])+1; L=[(x+u,y,z+v) for u,v in((-4,-1),(-1,2),(2,-1),(0,-3),(4,2))]; b=None
        for r_ in range(5,16):
            for t in np.linspace(0,6.28,24): b=b or (lambda p:p if p and abs(p[1]-y)<=2 else None)(s.점(round(x+math.cos(t)*r_),round(z+math.sin(t)*r_)))
        if b: 넣('연잎',더미=L,깊이=[int(s.dep[p[2]-s.o[2],p[0]-s.o[0]]) for p in L],곰자리=(*L[3],0),보기=b)
    # 겹쳐 보기: 서는 자리 → 가까운 반쪽(7~10칸) → 먼 반쪽(18~26칸). 둘 다 보이고 고리 둘레가 비어 있음
    zz,xx=np.nonzero(s.ok&(s.r<30))
    for _ in range(900 if len(xx)>50 else 0):
        m=rng.integers(len(xx)); a_=s.점(int(xx[m])+s.o[0],int(zz[m])+s.o[2]); t=rng.random()*6.28; D2=rng.uniform(18,26); D1=rng.uniform(7,10); f=s.점(round(a_[0]+math.cos(t)*D2),round(a_[2]+math.sin(t)*D2))
        if not f or abs(f[1]-a_[1])>4: continue
        f=(f[0],f[1]+1,f[2]); e=np.array(a_)+(.5,1.62,.5); F=np.array(f)+(.5,.9,.5); n_=s.점(round(a_[0]+math.cos(t)*D1),round(a_[2]+math.sin(t)*D1))
        if not n_: continue
        R1=.8; R2=R1*np.linalg.norm(F-e)/D1; F[1]=max(F[1],s.H(f[0],f[2])+R2+.15); u=(F-e)/np.linalg.norm(F-e); N_=e+u*D1
        if N_[1]-R1<n_[1]+.05: continue
        px=np.array((-u[2],0,u[0]))/math.hypot(u[0],u[2])
        if all(s.보임(e,F+px*a2*R2+(0,b2*R2,0)) for a2,b2 in((0,0),(1.1,0),(-1.1,0),(0,1.1),(0,-.95),(.75,-.7),(-.75,.75))):
            b=s.곁(a_,3,5,(a_,),(a_,))
            if b: 넣('맞춤',서는자리=a_,조각=[[*map(float,N_),0,R1],[*map(float,F),0,float(R2)]],곰자리=(*b,향(b,a_)),보기=a_)
            break
    j=lambda v:[j(q) for q in v] if isinstance(v,(list,tuple)) else v.item() if isinstance(v,np.generic) else v
    return k,dict(x=cx,z=cz,지역=d['지역'],둘=sorted(s.둘.items(),key=lambda a:-a[1])[:14],물=float((s.dep>0).mean()),될={p:{q:j(w) for q,w in v.items()} for p,v in O.items() if v.get('보기')})
def 준비(): global GR,AR,GS; GS=np.load(H+'/본/가파름.npy',mmap_mode='r'); Z=np.load(H+'/../35-0/판독_전체_20261229.npz',allow_pickle=True); GR=Z['ground'].astype(np.int32); AR=Z['art']
if __name__=='__main__':
    import time; t0=time.time(); 손=sys.argv[1]=='손질'; k,n=('손질',1) if 손 else map(int,sys.argv[1].split('/')); D=json.load(open(H+('/본/닻_손질.json' if 손 else '/본/닻.json'),encoding='utf8')); J=[(900+i,d) for i,d in enumerate(D)] if 손 else [(i,d) for i,d in enumerate(D) if i%n==k]   # 손질: 살펴본 뒤 더한 닻(900번대)
    if len(sys.argv)>2: J=J[:int(sys.argv[2])]
    with Pool(5,준비) as p: R=dict(p.imap_unordered(찾기,J,1))
    json.dump(R,open(f'{H}/본/될것_{k}.json','w',encoding='utf8'),ensure_ascii=False); import collections; print(len(R),round(time.time()-t0),'초',collections.Counter(p for v in R.values() for p in v['될']).most_common(),'적은 곳',sorted((len(v['될']),i) for i,v in R.items())[:8])
