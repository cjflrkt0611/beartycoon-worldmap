"""던2 고목 속방: 성한 나무 사이에 군데군데 썩어 파인 상처 여섯, 흘러내린 썩은 줄, 선반 버섯, 꺼진 바닥, 거미줄 (12/30 사용자 "고목의 내부도 부분부분 썩은 부분을 표현")"""
from 틀 import *
O=(985,-14,2845); A=rdw(985,1065,2845,2905,-14,34); V=A.copy(); l=L_(V,O,1024,-6,2867,'south'); r=np.random.default_rng(5); n0=names(A); so0=(TT['air']|TT['plant'])[A]
yy,zz,xx=np.indices(V.shape); X=xx+O[0]; Y=yy+O[1]; Z=zz+O[2]; W_='dark_oak_wood'
방=(TT['air']|TT['plant'])[A]&(Z>=2853)&(Z<=2886)&(X>=1010)&(X<=1037)&(Y>=-6)&(Y<=22); lb,_=ND.label(방); 방=lb==lb[0-O[1],2866-O[2],1024-O[0]]; print('속방 빈칸',int(방.sum()),'높이',int(Y[방].min()),int(Y[방].max()))
wood=np.isin(n0,[W_,'pale_oak_wood']); 깊=ND.distance_transform_edt(~방); 밖=ND.distance_transform_edt(~(so0&~방))          # 방에서 벽 속으로 들어간 깊이, 바깥 빈칸까지 거리
rn=lambda sg,seed:(lambda a:(a-a.mean())/a.std())(ND.gaussian_filter(np.random.default_rng(seed).standard_normal(V.shape),sg)); 결=rn((2.6,1.3,1.3),1); 잔=rn((1.6,.8,.8),2); 얼=rn((3.5,1.6,1.6),3)
ang=np.degrees(np.arctan2(X-1024,2867-Z)); R=np.hypot(X-1024,Z-2867); H=Y+6
상처=[(-9,9.5,4.6,7.6,3.6),(52,2.2,3.0,3.6,3.2),(98,13,2.4,5.0,2.4),(-76,10.5,3.0,4.6,3.0),(-133,2.6,2.3,3.8,2.4),(146,11,2.0,3.4,2.0)]          # 각(북 0, 동 +), 높이, 반너비, 반높이, 깊이
Qm=np.full(V.shape,9.); Dp=np.zeros(V.shape); 줄=np.zeros(V.shape,bool)
for a,h,w,hh,dp in 상처:
    da=(ang-a+180)%360-180; s=np.radians(da)*np.minimum(R,12.5); s=np.where(abs(da)<70,s,99); q=np.hypot(s/w,(H-h)/hh)+.24*결; b=q<Qm; Qm[b]=q[b]; Dp[b]=dp
    줄|=(abs(s+.8*얼)<w*.33*np.clip((H+3)/(h+3),.35,1))&(H<h)&(H>=h-hh-7)&(잔>-1.1)          # 상처 밑으로 흘러내린 썩은 줄
깎=wood&(Qm<.8)&(깊<=Dp*np.clip(1-Qm/.8,0,1)**.6+.6)&(깊<=Dp+.5)&(밖>4)&(H>=0)&(ND.distance_transform_edt(~np.isin(n0,['shroomlight','cyan_stained_glass','lime_stained_glass','verdant_froglight','sea_lantern']))>1.8); V[깎]=AIR; print('파낸 칸',int(깎.sum()))
빈=방|깎; 겉=np.zeros(V.shape,bool)
for ax in(0,1,2):
    for s in(1,-1): 겉|=np.roll(빈,s,ax)
겉&=np.isin(names(V),[W_,'pale_oak_wood']); G=lambda n,**p:io.REG.get(n,**p)
def 칠(m,n,**p): V[m]=G(n,**p)
벽=겉&(H>=0); 칠(벽&(Qm<1.5)&(Qm+.18*잔<1.32),'pale_oak_wood',axis='y'); 썩=벽&(Qm<1.02); 칠(썩,'soul_soil'); 칠(썩&(잔>.35),'gray_terracotta'); 칠(썩&(Qm<.78),'mud'); 칠(썩&(Qm<.72)&(결+잔<-.2),'black_terracotta'); 칠(벽&줄&(Qm>=1.02),'gray_terracotta'); 칠(벽&줄&(Qm>=1.02)&(얼>.2),'black_terracotta')
# 바닥: 널이 삭아 꺼진 자리(한 칸 낮음)와 진흙·옅은 이끼
nf=noise((60,80),2.3,9); nt=noise((60,80),.9,4); F=np.zeros((60,80)); 
for a,h,w,hh,dp in 상처:
    if h<9 or 1: ra=np.radians(a); cx,cz=1024+np.sin(ra)*8.5,2867-np.cos(ra)*8.5; F=np.maximum(F,np.exp(-(np.hypot(*(np.indices((60,80))[::-1]+np.array([985,2845])[:,None,None]-np.array([cx,cz])[:,None,None]))/(4.2 if h<9 else 2.2))**2))
f0=0
for z,x in np.ndindex(60,80):
    if not 방[-6-O[1],z,x] or z+O[2]>2879: continue
    q=F[z,x]+.28*nf[z,x]; y=-7-O[1]; 
    if names(V)[y,z,x] if False else io.REG.names[int(V[y,z,x])] not in('dark_oak_planks',W_,'pale_oak_wood'): continue
    if q>.86 and not so0[y-1,z,x] and not so0[y-2,z,x] and z+O[2]<2876: V[y,z,x]=AIR; V[y-1,z,x]=G('mud' if nt[z,x]>-.2 else 'soul_soil'); f0+=1
    elif q>.50: V[y,z,x]=G('mud' if nt[z,x]>.5 else 'rooted_dirt' if nt[z,x]>-.3 else 'pale_moss_block')
    elif q>.36 and nt[z,x]>0: V[y,z,x]=G('pale_oak_planks' if nt[z,x]<.4 else 'dark_oak_wood',**({} if nt[z,x]<.4 else {'axis':'y'}))
print('꺼진 바닥',f0)
def soft(p): return bool((TT['air']|TT['plant'])[V[p]])
nm=lambda p:io.REG.names[int(V[p])]
at=lambda x,y,z:(y-O[1],z-O[2],x-O[0])
# 상처에서 바닥으로 뻗은 죽은 뿌리
def 뿌리(P,a,b,seed):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float); T=np.linspace(0,len(P)-1,len(P)*22); C_=CubicSpline(range(len(P)),P)(T); w=noise((len(T),3),(7,0),seed)
    for i,c in enumerate(C_):
        R_=a+(b-a)*i/len(T); c=c+w[i]*.25; k=int(np.ceil(R_))
        for e in np.ndindex(2*k+1,2*k+1,2*k+1):
            q=np.round(c+np.array(e)-k).astype(int); t=at(*q)
            if (np.linalg.norm(q-c)<=R_+.05 or e==(k,k,k)) and q[1]>=-8 and soft(t): g=(q-c)@np.array([0,.8,.5]); V[t]=G('dead_horn_coral_block') if g>.3*R_ else G('pale_oak_wood',axis='y') if g<-.4*R_ else G('dead_tube_coral_block')
뿌리([(1017.4,4,2856),(1017.6,0,2857.4),(1018.2,-3.4,2859),(1017.4,-5.8,2861.6),(1015.6,-6.4,2865)],.95,.6,1)
뿌리([(1028,2,2856),(1027.4,-2,2857),(1027.4,-5.6,2860),(1029.4,-6.4,2863.6)],.9,.6,2)
뿌리([(1012,-1,2874.5),(1014.4,-4.4,2873.4),(1016.4,-6.2,2871),(1016.4,-6.6,2868)],.95,.6,3)
뿌리([(1036,6,2867),(1034.6,1,2866.4),(1034.2,-3,2867.4),(1032.2,-6,2869)],.9,.6,4)
# 선반 버섯: 상처 가장자리
def 선반(a,h,k):
    ra=np.radians(a); d=np.array([np.sin(ra),-np.cos(ra)])
    for t in np.arange(6,18,.25):
        x,z=np.round([1024+d[0]*t,2867+d[1]*t]).astype(int)
        if not soft(at(x,h-6,z)): break
    x,z=np.round([1024+d[0]*(t-.6),2867+d[1]*(t-.6)]).astype(int); p=np.array([-d[1],d[0]])
    for u in np.arange(-k,k+.1,.5):
        for v in np.arange(0,k*.75+.1,.5):
            if (u/k)**2+(v/(k*.75+.01))**2<=1.05:
                q=at(*np.round([x+p[0]*u-d[0]*v,h-6,z+p[1]*u-d[1]*v]).astype(int)); 
                if soft(q): V[q]=G('brown_mushroom_block',up='true',north='true',south='true',east='true',west='true',down='false')
for a,h,k in((-34,4,1.6),(-32,7,1.2),(17,12,1.4),(33,5,1.3),(72,4,1.6),(82,9,1.4),(-100,7,1.8),(-60,15,1.4),(-116,4,1.4),(126,9,1.4),(112,16,1.4)): 선반(a,h,k)
# 썩은 속에서 새는 버섯 빛, 거미줄, 이끼, 버섯
for a,h in((-14,9),(52,2),(-133,3),(98,14)):
    ra=np.radians(a); L_c=[p for p in np.argwhere(깎) if 0] 
    c=np.argwhere(겉&(Qm<.6)&(abs((ang-a+180)%360-180)<16)&(abs(H-h)<2)); c=[p for p in c if nm(tuple(p)) in('mud','black_terracotta','soul_soil','gray_terracotta')]
    if len(c): p=max(c,key=lambda p:깊[tuple(p)]); V[tuple(p)]=G('shroomlight')
웹=G('cobweb'); E=(TT['air'])[V]&(방|깎)
nb=lambda p:sum(not soft((p[0]+a,p[1]+b,p[2]+c)) for a,b,c in((1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)))
for p in np.argwhere(E&(Z<2880)):
    p=tuple(p); h=H[p]; t=nb(p); 상=Qm[p]<1.15
    if h>=3 and t>=2 and r.random()<(.30 if 상 else .16 if t>=3 else 0): V[p]=웹
    elif h<3 and 상 and t>=3 and r.random()<.3: V[p]=웹
def 실(a,b,sag=0.):
    a,b=np.array(a,float),np.array(b,float)
    for t in np.linspace(0,1,int(np.linalg.norm(b-a)*1.6)+1):
        q=at(*np.round(a+(b-a)*t-[0,sag*4*t*(1-t),0]).astype(int))
        if TT['air'][V[q]]: V[q]=웹
def 부채(a,h,n_,L_):                                                        # 골 진 벽 구석에 친 부채꼴 거미줄
    ra=np.radians(a); d=np.array([np.sin(ra),-np.cos(ra)]); p=np.array([-d[1],d[0]]); t=6.
    while soft(at(*np.round([1024+d[0]*t,h-6,2867+d[1]*t]).astype(int))) and t<18: t+=.25
    c=np.array([1024+d[0]*(t-.7),h-6,2867+d[1]*(t-.7)]); E_=[]
    for k in range(n_):
        w=np.radians(-75+150*k/(n_-1)); e=c+np.array([p[0]*np.sin(w)-d[0]*.35*np.cos(w),-np.cos(w)*.9+.15,p[1]*np.sin(w)-d[1]*.35*np.cos(w)])*L_; 실(c,e); E_.append(c+(e-c)*.72)
    [실(E_[k],E_[k+1]) for k in range(n_-1)]
부채(24,17,4,4.5); 부채(-48,18,4,4.5); 부채(120,17,4,4); 부채(-105,18,4,4)
for x,z,top,ln in((1018,2858,20,5),(1031,2861,20,6)):                       # 천장에 매달린 고치 둘
    y=next((y for y in range(25,5,-1) if soft(at(x,y,z)) and not soft(at(x,y+1,z))),None)
    if y is None: continue
    for k in range(5): V[at(x,y-k,z)]=G('iron_chain',axis='y',waterlogged='false')
    for h in range(ln):
        for a,b in((0,0),(1,0),(-1,0),(0,1),(0,-1)):
            if (a or b) and h in(0,ln-1): continue
            if soft(at(x+a,y-5-h,z+b)): V[at(x+a,y-5-h,z+b)]=G('white_wool' if r.random()<.3 else 'light_gray_wool')
for p in np.argwhere(TT['air'][V]&(방|깎)&(H>3)):
    p=tuple(p); up=(p[0]+1,p[1],p[2])
    if nm(up) in('mud','soul_soil','pale_oak_wood','gray_terracotta','brown_mushroom_block') and Qm[p]<1.3 and r.random()<.3:
        k=0; m=int(r.integers(1,4))
        while k<m and TT['air'][V[p[0]-k,p[1],p[2]]] and H[p]-k>3: k+=1
        for j in range(k): V[p[0]-j,p[1],p[2]]=G('pale_hanging_moss',tip=str(j==k-1).lower())
for z,x in np.ndindex(60,80):
    for y in(-7-O[1],-6-O[1]):
        if TT['air'][V[y,z,x]] and z+O[2]<2880 and nm((y-1,z,x)) in('mud','rooted_dirt','pale_moss_block') and (방|깎)[-6-O[1],z,x]:
            p=r.random(); g=nm((y-1,z,x))
            if p<.16 and g=='pale_moss_block': V[y,z,x]=G('pale_moss_carpet',bottom='true',north='none',south='none',east='none',west='none')
            elif p<.13: V[y,z,x]=G('brown_mushroom')
            break
for x,z,ax in((1021,2858,'x'),(1022,2858,'x'),(1023,2859,'z'),(1031,2864,'z')):                   # 떨어진 나뭇조각
    y=next(y for y in range(-4,-9,-1) if not soft(at(x,y,z))); 
    if y<-5: V[at(x,y+1,z)]=G('pale_oak_wood',axis=ax)
for x0,z0 in((1016,2867),(1031,2863),(1018,2876),(1031,2872),(1023,2857)):                       # 썩은 바닥 틈에서 새는 버섯 빛
    c=[(abs(x+O[0]-x0)+abs(z+O[2]-z0),y,z,x) for y in(-8-O[1],-7-O[1]) for z in range(8,34) for x in range(26,52) if nm((y,z,x)) in('mud','rooted_dirt','soul_soil','pale_moss_block','pale_oak_planks') and TT['air'][V[y+1,z,x]] and 방[-6-O[1],z,x]]
    if c: d_,y,z,x=min(c); V[y,z,x]=G('shroomlight'); print('바닥 빛',(x+O[0],y+O[1],z+O[2]),'거리',d_)
PO=None; POT=(1022,-6,2884)
if __name__=='__main__': 던마무리(l,V,A,O,'던2속','썩은속방',[('시안 · 들어서며',(1022.,-4.3,2881.),(1023.,0.,2860.),92),('시안 · 북쪽 상처',(1026.,-4.3,2872.),(1020.,2.,2855.),95),('시안 · 서쪽',(1032.,-4.3,2867.),(1012.,1.5,2867.),95),('시안 · 동쪽',(1015.,-4.3,2869.),(1036.,1.5,2864.),95),('시안 · 문 쪽으로',(1024.,-4.3,2857.),(1023.,1.,2880.),95),('시안 · 위로',(1024.,-4.3,2871.),(1024.5,14.,2862.),100)],True,PO)
