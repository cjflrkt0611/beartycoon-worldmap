"""29-5 텁터비 사막: 초승달 모래언덕·묻힌 참배길·마른 강·탁자바위·고리 고원 윗면(시안, 정본 쓰기 0) → 안_사막.npz(바뀐 칸 목록), 위_사막.npz"""
import sys,time; sys.path[:0]=['../29-0','../28-0','../26-0','../29-1']
from 짓기 import *; import 위지도 as U; from 공통 import C,L,Path; t0=time.time(); T=lambda *a:print(f'[{time.time()-t0:.0f}s]',*a,flush=True)
x0,x1,z0,z1,y0,y1=4260,5620,2660,4070,-24,76; W_=Path('_상자.npy')
if not W_.exists(): V=C.load_box(Path(L.AR),x0,x1,z0,z1,y0,y1); u=np.nonzero(np.bincount(V.ravel()))[0]; lt=np.zeros(u.max()+1,np.uint16); lt[u]=np.arange(len(u)); np.save(W_,lt[V]); np.save('_상자키.npy',np.array([io.REG.keys[q] for q in u]))
V=ids(np.load('_상자키.npy'))[np.load(W_)]; A=V.copy(); H,Z,X=V.shape; O=(x0,y0,z0); B=Bd(V[:1,:1,:1],O); B.V=V; I=B.id; T('상자',V.shape)
M=U.load('사막'); mo=M['o']; sl=np.s_[z0-mo[1]:z1-mo[1],x0-mo[0]:x1-mo[0]]; h=M['hg'][sl].astype(int)-64; art=M['art'][sl]>0; ring=np.load('../29-1/_고리.npy')[sl]; nmf=M['names'][M['top'][sl]].astype(str); r=np.random.default_rng(295); zz,xx=np.mgrid[0:Z,0:X]; XX,ZZ=xx+x0,zz+z0
def ns(s): a=ND.gaussian_filter(r.standard_normal((Z//2+2,X//2+2)).astype(np.float32),s/2,mode='wrap'); a=a.repeat(2,0).repeat(2,1)[:Z,:X]; a=ND.uniform_filter(a,3); return a/a.std()
# 새로 넣을 다른 시안 자리도 비켜 감
other=np.zeros((Z,X),bool)
for f in('골목','골짜기','비탈'): L_=np.load(f'../29-1/_줄_{f}.npz')['cs']; other[np.clip(L_[:,1].astype(int)-z0,0,Z-1),np.clip(L_[:,0].astype(int)-x0,0,X-1)]=1
other=ND.binary_dilation(other,iterations=16); m_=np.s_[2975-z0:3215-z0,5050-x0:5345-x0]; other[m_]=1
sand=(nmf=='sand')&(h<12); lab,k=ND.label(sand); cn=np.bincount(lab.ravel()); cn[0]=0; ins=lab==cn.argmax(); ins=ND.binary_fill_holes(ND.binary_closing(ins,iterations=3)); inside=ins&(((XX-4968)**2+(ZZ-3493)**2)**.5<680)&~((XX<4600)&(ZZ<3080)); sand&=inside; T('안 모래',int(sand.sum()))
far=np.clip((ND.distance_transform_edt(~(ND.binary_dilation(art,iterations=6)|other|~inside|~sand&~ND.binary_dilation(sand)))-3)/24,0,1)
wd=np.radians(35); dune=np.zeros((Z,X),np.float32)
def cres(cx,cz,Lg,ht,a=0):
    w=int(Lg*2.6); i0,j0=int(cz-z0),int(cx-x0); s=np.s_[max(0,i0-w):min(Z,i0+w),max(0,j0-w):min(X,j0+w)]; 
    if s[0].start>=s[0].stop or s[1].start>=s[1].stop: return
    u=(XX[s]-cx)*np.cos(wd+a)+(ZZ[s]-cz)*np.sin(wd+a); v=-(XX[s]-cx)*np.sin(wd+a)+(ZZ[s]-cz)*np.cos(wd+a); c=u-(v*v)/(Lg*1.5)+wob[s]*Lg*.06; w_=np.clip(1-(v/(Lg*.95))**2,0,1); up=np.clip((c+Lg*1.35)/(Lg*1.35),0,1); dn=np.clip(1-c/(Lg*.34),0,1); dune[s]=np.maximum(dune[s],ht*w_**1.2*np.where(c<0,up**1.6*(1.6-.6*up),dn))
wob=ns(9); P=[]
for cx,cz,n,R in((4660,3130,7,100),(5290,3720,11,150),(4560,3650,8,115),(5230,3400,6,90),(4800,3880,8,130),(4850,3085,5,85),(5120,3950,5,100),(5420,3650,5,90),(4480,3420,5,80),(4720,3330,5,80)):
    for _ in range(n): a,q=r.random()*6.28,R*np.sqrt(r.random()); Lg=float(r.uniform(20,58)); cres(cx+q*np.cos(a)*1.3,cz+q*np.sin(a)*.85,Lg,Lg*float(r.uniform(.17,.235)),r.normal(0,.12))
RV=None; dune=ND.gaussian_filter(dune,.8)+.2*np.sin((XX*np.cos(wd)+ZZ*np.sin(wd)+4*wob)/2.6)*(dune>1); dune=np.where(sand,dune*far,0)
# 마른 강
from scipy.interpolate import CubicSpline; pts=np.array([(4742,2905),(4790,2975),(4868,2958),(4945,3008),(5000,2992),(5040,3018)],float); RV=q=CubicSpline(np.arange(6),pts)(np.linspace(0,5,1600)); rr=np.ones((Z,X),bool); rr[(q[:,1]-z0).astype(int),(q[:,0]-x0).astype(int)]=0; dr=ND.distance_transform_edt(rr)+1.7*ns(11); ed=np.clip(np.minimum((XX-4742)/30,(5046-XX)/40),0,1); wv=4+4*ed; river=(dr<wv)&sand&~ND.binary_dilation(art,iterations=3); dep=np.where(river,np.clip((wv-dr)/2.2,0,2.4)*np.clip(ed+.3,0,1),0); dune=np.where(dr<26,dune*np.clip((dr-9)/16,0,1),dune); bank=(dr<wv+7)&sand&~river
# 참배길 자리는 언덕을 낮춤
tt=np.linspace(0,1,700)[:,None]; pp=np.array((4622,3108.))+np.array((318.,230.))*tt+np.c_[-34*np.sin(tt[:,0]*3.1),30*np.sin(tt[:,0]*3.1)]; rr=np.ones((Z,X),bool); rr[(pp[:,1]-z0).astype(int),(pp[:,0]-x0).astype(int)]=0; dp=ND.distance_transform_edt(rr); dune*=np.clip((dp-9)/22,.12,1)
# 탁자바위: 벽과 같은 층 빛
lay=[]; cf=np.s_[:,3740-z0:3860-z0,4300-x0:4470-x0]; W=A[cf]; fc=ND.binary_dilation(W==AIR)&(W!=AIR); nmA=np.array(io.REG.names+['?']).astype(str)
for k in range(H): c=W[k][fc[k]]; c=c[np.char.endswith(nmA[c],'terracotta')]; lay.append(int(np.bincount(c).argmax()) if len(c)>5 else -1)
for k in range(H-2,-1,-1): lay[k]=lay[k+1] if lay[k]<0 else lay[k]
N3=None; rocks=np.zeros((Z,X),bool)
def mesa(cx,cz,R,ht,base=None,cap=True):
    i0,j0=int(cz-z0),int(cx-x0); w=int(R*1.7)+4
    if not(w<i0<Z-w and w<j0<X-w): return 0
    s=np.s_[i0-w:i0+w+1,j0-w:j0+w+1]; ok=~(art[s]|other[s])
    if not ok.all() or river[s].any(): return 0
    a,b=np.mgrid[-w:w+1,-w:w+1]; th=np.arctan2(a,b); p=r.random(4)*6.28; rad=R*(1+.16*np.sin(2*th+p[0])+.12*np.sin(3*th+p[1])+.08*np.sin(5*th+p[2])); d=np.hypot(a*r.uniform(.8,1.25),b); g=h[s]; gb=int(np.median(g)); rough=ND.gaussian_filter(r.standard_normal((ht+3,)+a.shape),(.6,1.2,1.2)); rough/=rough.std(); prof=ND.gaussian_filter1d(r.standard_normal(ht+3),.9); prof/=prof.std()
    for k in range(-2,ht+1):
        t=max(k,0)/ht; Rk=rad*(1.16-.34*t**.7+(.10 if k>=ht-2 and cap else 0))+.055*R*prof[k+2]+.5*rough[k+2]; m=d<Rk
        if k==ht: m=d<Rk-1.2-.6*rough[k+2]
        y=gb+k-y0; 
        if y>=H-3: break
        q=V[y][s]; v=lay[min(y+int(14),H-1)] if ring_ else lay[min(y+14,H-1)]; q[m]=v if v>0 else I('terracotta')
    fd=(d<rad*1.16+1.5); rocks[s]|=fd
    # 발치 부스러기
    tal=(d>rad*1.05)&(d<rad*1.45+1)&(r.random(a.shape)<.10)
    for i,j in np.argwhere(tal): y=g[i,j]+1-y0; V[y,s[0].start+i,s[1].start+j]=I('orange_terracotta' if r.random()<.5 else 'terracotta'); rocks[s[0].start+i,s[1].start+j]=1
    return 1
ring_=False; nm=0
for cx,cz,R,n in((4560,3440,38,7),(5330,3310,32,7),(5120,3870,44,8),(4650,3920,34,6),(5420,3500,26,4),(4470,3560,24,4)):
    for i in range(n): a,q=r.random()*6.28,R*r.random(); Rk=float(r.uniform(4,7) if i else r.uniform(9,13)); nm+=mesa(cx+q*np.cos(a),cz+q*np.sin(a),Rk,int(Rk*r.uniform(1.0,1.7)))
dune=np.where(ND.distance_transform_edt(~rocks)<9,dune*np.clip(ND.distance_transform_edt(~rocks)/9,0,1),dune); T('탁자바위',nm)
# 모래언덕 쌓기
SD,SS=I('sand'),I('sandstone'); nh=h+np.rint(dune).astype(int); dm=nh>h; cr=ND.generate_binary_structure(2,1)
for _ in range(14): nh=np.where(dm,np.maximum(h,np.minimum(nh,ND.minimum_filter(nh,footprint=cr)+1)),nh)
up=(nh>h)&~rocks; pl=0
for z,x in np.argwhere(up):
    a,b=h[z,x]-y0,nh[z,x]-y0; V[a+1:b+1,z,x]=SD; 
    if V[b+1,z,x]!=AIR and io.REG.names[V[b+1,z,x]] in('dead_bush','cactus','short_dry_grass','tall_dry_grass'): V[b+1,z,x]=AIR
    if b-a>4: V[a+1:b-3,z,x]=SS
n5=ns(4)
for z,x in np.argwhere(river&~rocks):
    d=int(round(dep[z,x])); a=h[z,x]-y0; V[a-d+1:a+2,z,x]=AIR; V[a-d,z,x]=I('packed_mud' if n5[z,x]>.3 else 'gravel' if n5[z,x]<-.8 else 'coarse_dirt' if n5[z,x]<0 else 'mud_bricks' if 0 else 'terracotta'); nh[z,x]=h[z,x]-d
    if V[a-d-1,z,x]==SD: V[a-d-1,z,x]=SS
gr=0
for z,x in np.argwhere(bank&~rocks&(n5>.1)&(r.random((Z,X))<.34)):
    y=nh[z,x]-y0; 
    if V[y+1,z,x]==AIR and V[y,z,x]==SD: V[y+1,z,x]=I('short_dry_grass' if r.random()<.75 else 'dead_bush'); gr+=1
def snag(x,z,L_):   # 마른 나무
    i,j=z-z0,x-x0; y=nh[i,j]+1; a=r.random()*6.28; [B.s(x,y+k,z,'stripped_acacia_log' if k>L_//2 else 'acacia_log',axis='y') for k in range(L_)]
    for t in range(3):
        a+=2.1; px,pz,py=float(x),float(z),y+L_-1-t; 
        for q in range(int(r.integers(2,5))): 
            ox,oz=round(px),round(pz); px+=np.cos(a); pz+=np.sin(a); B.s(round(px),py,oz,'stripped_acacia_log',axis='x') if round(px)!=ox else None; B.s(round(px),py,round(pz),'stripped_acacia_log',axis='x'); 
            if q%2: py+=1; B.s(round(px),py,round(pz),'stripped_acacia_log',axis='y')
for t in(180,430,700,960,1200,1420):
    p=RV[t]; d=RV[t+5]-RV[t-5]; d/=np.linalg.norm(d); sd=1 if t%3 else -1; x,z=int(p[0]-d[1]*11*sd),int(p[1]+d[0]*11*sd)
    if sand[z-z0,x-x0] and not other[z-z0,x-x0]: snag(x,z,int(r.integers(5,8)))
# 묻힌 참배길: 끊긴 판돌·기둥·넘어진 석상
a_,b_=np.array((4622,3108.)),np.array((4940,3338.)); d=(b_-a_)/np.linalg.norm(b_-a_); nn=np.array((-d[1],d[0])); col=st=0
def top(x,z): return int(nh[z-z0,x-x0])
def fre(x,z,k=3): i,j=int(z)-z0,int(x)-x0; return not(art[i-k:i+k+1,j-k:j+k+1].any() or rocks[i-k:i+k+1,j-k:j+k+1].any())
for t in np.linspace(.02,.98,30):
    p=a_+(b_-a_)*t+np.array((-34*np.sin(t*3.1),30*np.sin(t*3.1)))
    for sd in(-1,1):
        e=p+nn*sd*8+r.normal(0,.8,2)
        if r.random()<.72 and fre(*e):
            x,z=int(e[0]),int(e[1]); y=top(x,z); L_=int(r.integers(2,9)); [B.s(x+u,y,z+v,'cut_sandstone') for u in(-1,0,1) for v in(-1,0,1)]; [B.s(x,y+k,z,'cut_sandstone' if k%4 else 'chiseled_sandstone') for k in range(1,L_+1)]; col+=1
            if L_>=6: [B.s(x+u,y+L_+1,z+v,'smooth_sandstone_slab') for u in(-1,0,1) for v in(-1,0,1)]; B.s(x,y+L_+1,z,'smooth_sandstone')
            elif L_<4 and r.random()<.6:      # 넘어진 토막
                for k in range(2,2+int(r.integers(2,5))): B.s(x+k,top(x+k,z)+1,z+int(k>3),'smooth_sandstone') if fre(x+k,z,1) else None
    if r.random()<.75 and fre(*p,5):
        for u in range(-4,5):
            for v in range(-4,5):
                if np.hypot(u,v)<3.6*r.uniform(.55,1.15): x,z=int(p[0]+u),int(p[1]+v); V[top(x,z)-y0,z-z0,x-x0]=I(['cut_sandstone','smooth_sandstone','sandstone','chiseled_sandstone'][min(3,int(r.integers(12))//3)])
def head(cx,cz):     # 반쯤 묻힌 석상 머리
    g=min(top(cx+u,cz+v) for u in(-3,3) for v in(-3,3))
    for y in range(-2,8):
        for u in range(-4,5):
            for v in range(-4,5):
                R_=(u/3.4)**2+(v/3.6)**2+((y-2.6)/4.6)**2
                if R_<1: B.s(cx+u,g+y,cz+v,'smooth_sandstone')
                if abs(u)==4 and abs(v)<3 and 0<=y<6: B.s(cx+u,g+y,cz+v,'cut_sandstone' if y%2 else 'gold_block' if 0 else 'yellow_terracotta')
                if y>=6 and abs(u)<4 and abs(v)<4 and R_<1.5: B.s(cx+u,g+y,cz+v,'yellow_terracotta' if (u%2) else 'blue_terracotta')
    for u in(-2,2): B.s(cx+u,g+4,cz+3,'black_terracotta'); B.s(cx+u,g+5,cz+3,'cut_sandstone')
    for k in(2,3): B.s(cx,g+k,cz+4,'cut_sandstone')
    B.s(cx-1,g+1,cz+3,'chiseled_sandstone'); B.s(cx,g+1,cz+3,'chiseled_sandstone'); B.s(cx+1,g+1,cz+3,'chiseled_sandstone')
hd=0
for t in(.33,.72):
    p=a_+(b_-a_)*t+np.array((-34*np.sin(t*3.1),30*np.sin(t*3.1)))-nn*14*(1 if t<.5 else -1)
    if fre(*p,6): head(int(p[0]),int(p[1])); hd+=1
T('기둥',col,'석상',hd,'마른 풀',gr)
# 고리 고원 윗면: 위장 무늬 대신 바람결 층, 마른 풀, 선돌
R0=np.hypot(XX-4968,ZZ-3493); th=np.arctan2(ZZ-3493,XX-4968); base=ND.gaussian_filter(r.standard_normal((400,900)),(2,2.6),mode='wrap'); base/=base.std(); wb=16*ns(48)+5*ns(15); f=base[((R0+wb*1.5)/5).astype(int)%400,((th*560+wb*2)/13).astype(int)%900]; f=ND.gaussian_filter(f,2.); f=f/f.std()+.55*ns(5)+.45*ns(22)+.32*r.standard_normal((Z,X)); f/=f.std(); TER=[n for n in('terracotta','orange_terracotta','brown_terracotta','red_sand','coarse_dirt','red_terracotta')]
rt=ring&np.isin(nmf,TER)&~art&~other&(h>34); g2=h-y0; g2=np.clip(g2,0,H-2); cur=nmf; mt=np.where(f>1.35,I('terracotta'),np.where(f>.2,I('orange_terracotta'),np.where(f>-1.2,I('red_sand'),I('terracotta')))); steep=ND.maximum_filter(h,3)-ND.minimum_filter(h,3)>2; q_=rt&~steep&(g2<H-2); V[g2[q_],zz[q_],xx[q_]]=mt[q_]; T('고원 윗면 다시 칠한 칸',int(q_.sum()))
tf=ns(13); gg=q_&(tf>.7)&(r.random((Z,X))<.26)&(V[g2+1,zz,xx]==AIR)&~other; V[(g2+1)[gg],zz[gg],xx[gg]]=np.where(r.random(int(gg.sum()))<.8,I('short_dry_grass'),I('dead_bush'))
ring_=True; hd=0; cd=np.argwhere(ND.binary_erosion(q_,iterations=12)); r.shuffle(cd); pt=[]
for i,j in cd:
    if len(pt)>=26: break
    if any(np.hypot(i-a,j-b)<(16 if (len(pt)%3) else 90) for a,b in pt[-1:]) or any(np.hypot(i-a,j-b)<12 for a,b in pt) : continue
    if h[i,j]>62: continue
    hd+=mesa(j+x0,i+z0,float(r.uniform(2.2,4.5)),int(r.integers(5,10))); pt.append((i,j))
T('선돌',hd)
# 뜬 모래 막기·정리
nmA=np.array(io.REG.names+['?']).astype(str); fall=np.isin(np.arange(len(nmA)),[k for k,n in enumerate(nmA) if n in('sand','red_sand','gravel')]); w=fall[V[1:]]&(V[:-1]==AIR); w&=(V[1:]!=A[1:])|(V[:-1]!=A[:-1]); T('밑 빈 모래',int(w.sum())); V[:-1][w]=I('orange_terracotta')
pln=np.isin(np.arange(len(nmA)),[k for k,n in enumerate(nmA) if n in('short_dry_grass','dead_bush','tall_dry_grass','cactus','short_grass','bush','leaf_litter')]); w=pln[V[1:]]&~(np.isin(np.arange(len(nmA)),[k for k,n in enumerate(nmA) if n in('sand','red_sand','coarse_dirt','dirt','grass_block','cactus','podzol') or n.endswith('terracotta')])[V[:-1]]); w&=(V[:-1]!=A[:-1]); T('받침 잃은 풀',int(w.sum())); V[1:][w]=AIR
ch=V!=A; print('사람 손 자리 건드림',int((ch.any(0)&art).sum()),'다른 시안 자리',int((ch.any(0)&other).sum()),'상자 위끝',int(ch[-1].sum()))
i,j,k=np.nonzero(ch); T('바뀐 칸',len(i)); u,iv=np.unique(np.r_[A[ch],V[ch]],return_inverse=True); n=len(i); np.savez_compressed('안_사막.npz',c=np.c_[k+x0,i+y0,j+z0].astype(np.int32),b=iv[:n].astype(np.int32),a=iv[n:].astype(np.int32),keys=np.array([io.REG.keys[q] for q in u]))
# 재기: 모래 경사·걷기 턱
top_=np.where(V!=AIR,1,0); hn=H-1-np.argmax(top_[::-1],0)+y0; s=sand&~rocks; gy,gx=np.gradient(ND.gaussian_filter(nh.astype(float),2)); g0y,g0x=np.gradient(ND.gaussian_filter(h.astype(float),2)); print('평평한 들(경사 0.08 미만) 전',f'{(np.hypot(g0y,g0x)[s]<.08).mean():.0%}','후',f'{(np.hypot(gy,gx)[s]<.08).mean():.0%}','언덕 최고',float(dune.max().round(1)),'2칸 턱 전',int(((abs(np.diff(h,axis=0))>=2)[:, :]&s[1:]).sum()),'후',int(((abs(np.diff(nh,axis=0))>=2)&s[1:]).sum()))
np.savez_compressed('위_사막.npz',hn=hn.astype(np.int16),sf=nmA[V[np.clip(hn-y0,0,H-1),zz,xx]]); T('끝')
