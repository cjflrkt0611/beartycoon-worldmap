"""29-2 황혼의 숲 서쪽·남쪽 숲 끝 풀기(시안, 정본 쓰기 0). 숲끝.py 서끝|남끝 → 안_<이름>.npz, _심은곳_<이름>.npy"""
import sys,time; sys.path[:0]=['../29-0','../28-0','../26-0']
from 짓기 import *; from 마무리도구 import Nm,full,support,loose; from scipy.spatial import cKDTree
n=sys.argv[1]; t0=time.time(); d=np.load(f'지금_{n}.npz'); A=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o']); 
if n=='남끝':      # 서쪽 숲 끝을 먼저 얹고 그 위에서 이어 만듦(겹치는 귀퉁이)
    q_=np.load('지금_서끝.npz'); w_=np.load('안_서끝.npz'); a0,b0,o0=ids(q_['keys'])[q_['v']],ids(w_['keys'])[w_['v']],w_['o']; y_,z_,x_=np.nonzero(a0!=b0); X1,Z1=x_+int(o0[0])-O[0],z_+int(o0[2])-O[2]; Y1=y_+int(o0[1])-O[1]; g_=(X1>=0)&(X1<A.shape[2])&(Z1>=0)&(Z1<A.shape[1])&(Y1>=0)&(Y1<A.shape[0]); A=A.copy(); A[Y1[g_],Z1[g_],X1[g_]]=b0[y_[g_],z_[g_],x_[g_]]; print('서끝에서 얹음',int(g_.sum())); del a0,b0
V=A.copy(); H,Z,X=V.shape; M=np.load('../29-0/지도_황혼.npz'); mo=M['o']; sl=np.s_[O[2]-mo[1]:O[2]-mo[1]+Z,O[0]-mo[0]:O[0]-mo[0]+X]; art=ND.binary_dilation(M['art'][sl]>0,iterations=7); r=np.random.default_rng(12 if n=='서끝' else 34); zz,xx=np.mgrid[0:Z,0:X]
N=Nm(A); wd=N.end(('_wood','_log')); lf=N.end(('_leaves',)); vin=N.isin(['vine','moss_carpet','cocoa']); gnd=~(wd|lf|N.isin(PL_:=['air','water','short_grass','tall_grass','fern','large_fern','bush','leaf_litter','dead_bush','short_dry_grass','tall_dry_grass','azure_bluet','dandelion','poppy','oxeye_daisy','allium','lily_of_the_valley','pink_tulip','sweet_berry_bush','firefly_bush','snow','vine','moss_carpet','cocoa'])); G=np.where(gnd.any(0),H-1-np.argmax(gnd[::-1],0),0)
lab,k=ND.label(wd,np.ones((3,3,3))); ob=ND.find_objects(lab); T=[]
for i,s in enumerate(ob,1):
    h=s[0].stop-s[0].start
    if h<5: continue
    c=np.argwhere(lab[s]==i); b=c[c[:,0]<=1].mean(0); z,x=int(s[1].start+b[1]),int(s[2].start+b[2]); T.append((i,z,x,s[0].start,h,len(c)))
T=np.array(T); print(n,'나무',len(T),'높이',np.percentile(T[:,4],[10,50,90]),round(time.time()-t0,1))
tl=np.zeros(k+1,bool); tl[T[:,0]]=1; tk=np.where(tl[lab],lab,0); dd,ix=ND.distance_transform_edt(tk==0,return_indices=True); own=np.where((lf|vin|wd)&(dd<9),tk[ix[0],ix[1],ix[2]],0); own=np.where(tk>0,tk,own); del ix
nx=cKDTree(T[:,1:3]).query(T[:,1:3],k=2)[0][:,1]; print('나무 사이 가운데 거리',np.median(nx).round(1))
def ns1(L_,s): q=ND.gaussian_filter1d(r.standard_normal(L_+400),s)[200:200+L_]; return q/q.std()
ax=1 if n=='서끝' else 0; L_=Z if ax else X; base=(2062-O[0]) if ax else (1955-O[2]); sg=1 if ax else -1       # 안쪽 방향
e=34*ns1(L_,42)+13*ns1(L_,13)+6; e=np.clip(e,-72,92)                         # 숲 끝이 안쪽(+)·바깥쪽(-)으로 드나듦
dep=lambda z,x:((x if ax else z)-base)*sg; al=lambda z,x:(z if ax else x)
lim=slice(None)
D=np.array([dep(z,x) for _,z,x,*_ in T]); E_=e[np.array([al(z,x) for _,z,x,*_ in T])]
p=np.clip((E_+14-D)/30,0,1); p=np.where(D<E_-4,1,p*.75); near=(D>-8)&(D<120)
if not ax: near&=(T[:,2]+O[0]>2068)&(T[:,2]+O[0]<3440)
gone=T[near&(r.random(len(T))<p)&~art[T[:,1],T[:,2]]]; sd_=np.zeros(k+1,bool); [sd_.__setitem__(np.unique(q),True) for q in(own[:,0],own[:,-1],own[:,:,0],own[:,:,-1])]; gone=gone[~sd_[gone[:,0]]]; gm=np.zeros(k+1,bool); gm[gone[:,0]]=1; km=gm[own]; V[km]=AIR; print('뺀 나무',len(gone),'칸',int(km.sum()))
soil=['grass_block','dirt','podzol','coarse_dirt','moss_block','rooted_dirt']; GR=ids(['minecraft:grass_block[snowy=false]'])[0]; DI_=ids(['minecraft:dirt'])[0]
for z,x in np.argwhere((gm[lab]).any(0)):       # 밑동 자리 메움
    g=int(G[z,x]); c=V[:,z,x]; nb=[int(G[a,b]) for a in range(max(0,z-4),min(Z,z+5),2) for b in range(max(0,x-4),min(X,x+5),2) if not wd[:,a,b].any()]; y=int(np.median(nb)) if nb else g; lo=c[max(0,y-6):y]; lo[lo==AIR]=DI_; 
    if c[y]==AIR: c[y]=GR
    c[y+1:min(H,y+3)][np.isin(c[y+1:min(H,y+3)],[DI_])]=AIR
# 본뜰 나무: 안쪽의 온전한 것
S_=[t for t,dp in zip(T,D) if 30<dp<150 and 7<=t[4]<=26 and 9<t[1]<Z-9 and 9<t[2]<X-9]; r.shuffle(S_); S_=S_[:70]; ST=[]
for i,z,x,y0,h,_ in S_:
    b=np.s_[max(0,y0-2):min(H,y0+h+8),max(0,z-11):z+12,max(0,x-11):x+12]; m=own[b]==i
    if m[:,0].any() or m[:,-1].any() or m[:,:,0].any() or m[:,:,-1].any(): pass
    c=np.argwhere(m); ST.append((c+[b[0].start-int(G[z,x]),b[1].start-z,b[2].start-x],A[b][m],h))
print('본',len(ST))
surfn=NM[V[G,zz,xx]]; ok=np.isin(surfn,soil)&~art&~(Nm(A).isin(['water']).any(0)); sl_=ND.maximum_filter(G,5)-ND.minimum_filter(G,5); ok&=sl_<5; keep=T[~gm[T[:,0]]]; pts=[tuple(q) for q in keep[:,1:3]]; tree=cKDTree(pts) ; add=[]; PL=np.zeros((Z,X),bool)
cz=np.argwhere(ok); dp=dep(cz[:,0],cz[:,1]); ee=e[al(cz[:,0],cz[:,1])]; full_=(dp>=ee+4)&(dp<8); far=np.clip((dp-(ee-46))/46,0,1)**2.2*.20*(dp<ee+4)*(dp<6); w=np.where(full_,1.,far); 
if not ax: w[(cz[:,1]+O[0]<2070)|(cz[:,1]+O[0]>3440)]=0
q=r.random(len(cz))<w*.05; c=cz[q]; w=w[q]; c_=r.permutation(len(c)); from collections import defaultdict; gd=defaultdict(list); 
for a,b in pts: gd[(a//8,b//8)].append((a,b))
def cl(a,b,R): return any((a-u)**2+(b-v)**2<R*R for i in(-1,0,1,-2,2) for j in(-1,0,1,-2,2) for u,v in gd[(a//8+i,b//8+j)])
for i in c_:
    a,b=int(c[i][0]),int(c[i][1]); R=7+3*r.random() if w[i]>=1 else 9+9*r.random()
    if not(12<a<Z-12 and 12<b<X-12) or cl(a,b,R): continue
    cc,vv,h=ST[r.integers(len(ST))]; rot=int(r.integers(4)); m=int(r.integers(2)); dz,dx=cc[:,1],cc[:,2]*(1-2*m); dz,dx=[(dz,dx),(dx,-dz),(-dz,-dx),(-dx,dz)][rot]; y=cc[:,0]+int(G[a,b]); I,J=a+dz,b+dx; g=(y>=0)&(y<H)&(I>=0)&(I<Z)&(J>=0)&(J<X)
    y,I,J,v=y[g],I[g],J[g],vv[g]
    if wd.any() and (V[y,I,J]!=AIR).mean()>.35: continue
    if art[I,J].any(): continue
    nmv=NM[v]; W=np.char.endswith(nmv.astype(str),'_wood')|np.char.endswith(nmv.astype(str),'_log'); vi=np.isin(nmv,['vine','cocoa']); free=(V[y,I,J]==AIR)|np.isin(NM[V[y,I,J]],PL_)|(W&(y<=G[I,J]+1)); free&=~vi
    V[y[free],I[free],J[free]]=v[free]; lowb=W&(y<=G[a,b]+1); 
    for yy,ii,jj in {(int(p_),int(q_),int(s_)) for p_,q_,s_ in zip(y[lowb],I[lowb],J[lowb])}:       # 뿌리 아래 빈틈
        t=yy-1
        while t>0 and V[t,ii,jj]==AIR and t>G[ii,jj]-1: V[t,ii,jj]=V[yy,ii,jj]; t-=1
    add.append((a,b,w[i]>=1)); gd[(a//8,b//8)].append((a,b)); PL[max(0,a-7):a+8,max(0,b-7):b+8]=1
print('심은 나무',len(add),'그중 이어 붙인 숲',sum(q[2] for q in add))
# 새 숲 바닥: 낙엽·고사리
fl=ND.binary_erosion(PL,iterations=2)&ok; LL=[i for i in np.unique(A) if NM[i]=='leaf_litter']; FN=io.REG.get('fern')
for a,b in np.argwhere(fl&(r.random(fl.shape)<.35)):
    y=int(G[a,b])+1
    if V[y,a,b]==AIR or NM[V[y,a,b]]=='short_grass': V[y,a,b]=LL[r.integers(len(LL))] if r.random()<.72 else FN
ch=V!=A; print('받침',support(V,ch),'조각',loose(V,V!=A,most=300)); print('바뀐 칸',int((V!=A).sum()),round(time.time()-t0,1)); np.save(f'_심은곳_{n}.npy',np.array([(b+O[0],a+O[2]) for a,b,_ in add])); np.save(f'_뺀곳_{n}.npy',gone[:,[2,1]]+[O[0],O[2]])
class _B: pass
B=_B(); B.V=V; B.O=O; save(f'안_{n}.npz',B)
# 재기: 잎 끝 줄이 곧은가
def edge(U): l=Nm(U).end(('_leaves',)).any(0); l=ND.binary_opening(l,iterations=1); P=l if ax else l.T; P=P[:, ::1]; 
def med(U):
    l=ND.binary_opening(Nm(U).end(('_leaves',)).any(0),iterations=1); l=l if ax else l[::-1].T; f=np.where(l.any(1),np.argmax(l,1),-1); q=f[f>=0]; return np.percentile(q,[5,25,50,75,95]).astype(int),f'중앙 ±8 안 {np.mean(abs(q-np.median(q))<=8):.0%}'
print('숲 끝 자리(바깥에서 칸) 전',*med(A),'후',*med(V))
