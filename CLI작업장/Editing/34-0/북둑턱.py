"""북쪽 둑 가운데 남은 곧은 턱 끊기(재질은 둘레 바위) → 합_북둑턱.npz"""
from 공 import *
b=(1632,1912,4420,4540,-35,40); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; I=B.id; T=TT; H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]; xx,zz=jj+O[0],ii+O[2]; Y=np.arange(H)[:,None,None]; FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool)
RK=['stone','andesite','tuff','cobblestone','mossy_cobblestone','gravel']; NAT=RK+['dirt','grass_block','moss_block','coarse_dirt','mud','rooted_dirt']; ids={k:I(k) for k in RK[:5]}
air=lambda W:(T['air']|T['plant'])[W]; gr=lambda W:(lambda s:H-1-s[::-1].argmax(0))(~(air(W)|T['tree'][W]))
def nz(s,seed): a=ND.gaussian_filter(np.random.default_rng(seed+77).normal(0,1,(Z,X)).astype(np.float32),s); return a/a.std()
q1,q2=nz(2.4,1),nz(2.0,2); rk=np.where(q1>.8,ids['andesite'],np.where(q1<-1.1,ids['tuff'],np.where(q2>1.5,ids['cobblestone'],np.where(q2<-1.6,ids['mossy_cobblestone'],ids['stone']))))
g=gr(V); top=lambda:names(np.take_along_axis(V,g[None],0)[0]); wet=T['fluid'][V].any(0); art=(~(air(V)|T['tree'][V]|T['fluid'][V])&~np.isin(names(V),NAT)).any(0); tr=ND.binary_dilation(T['tree'][V].any(0)&False,iterations=1); lg=np.char.find(names(V),'_wood')>=0; lg|=np.char.find(names(V),'_log')>=0
LK=np.load('_잠금.npz'); s_=np.s_[0:Z,2:2+X]; lock=LK['inn'][s_]|ND.binary_dilation(LK['st'][s_]|LK['tk'][s_],np.ones((3,3)),iterations=2)|(LK['ru'][s_]<27)
NB=(xx>=1636)&(xx<1908)&(zz>=4424)&(zz<4534)&np.isin(top(),RK+['dirt','grass_block','mud','moss_block']); ok=np.isin(top(),RK+['moss_block'])&~ND.binary_dilation(wet|art|lg.any(0),np.ones((3,3)),iterations=1)&~lock&NB
def lines(g,m,n=12):
    o=[]
    for ax in(0,1): e=(g!=np.roll(g,1,ax))&m; o.append(ND.maximum_filter1d((ND.uniform_filter1d(e.astype(float),n,axis=1-ax)>.99).astype(np.uint8),n,axis=1-ax).astype(bool)&e)
    return o
mid=(xx>=1771)&(xx<=1806)&(zz>=4505)&(zz<=4520); cnt=lambda:(sum(int(o.sum()) for o in lines(g,NB)),sum(int((o&mid).sum()) for o in lines(g,NB)))
print('줄지은 단(12칸↑) 둑 전체, 가운데',cnt(),end=' '); rn=np.random.default_rng(5)
for k in range(4):
    nh=g.copy(); used=np.zeros((Z,X),bool)
    for ax,o in enumerate(lines(g,NB)):
        l,n=ND.label(o,np.array([[0,0,0],[1,1,1],[0,0,0]]) if ax==0 else np.array([[0,1,0],[0,1,0],[0,1,0]]))
        for i,sl in enumerate(ND.find_objects(l),1):
            c=np.argwhere(l[sl]==i)+[sl[0].start,sl[1].start]; q=3+int(rn.integers(0,4))
            while q<len(c)-1:
                for w in range(int(rn.integers(1,3))):
                    if q+w>=len(c): break
                    z,x=c[q+w]; z2,x2=(z-1,x) if ax==0 else (z,x-1); hi,lo=((z,x),(z2,x2)) if g[z,x]>g[z2,x2] else ((z2,x2),(z,x)); d=g[hi]-g[lo]
                    if used[hi] or used[lo]: continue
                    if d<=3 and ok[hi]: nh[hi]=g[lo]; used[hi]=used[lo]=1
                    elif d<=3 and ok[lo]: nh[lo]=g[hi]; used[hi]=used[lo]=1
                q+=5+int(rn.integers(0,4))
    F=(Y>g)&(Y<=nh)&air(V); V[F]=np.broadcast_to(rk,V.shape)[F]; C=(Y>nh)&(Y<=g); V[C]=AIR; P_=(Y>np.minimum(nh,g))&(Y<=np.maximum(nh,g)+2)&T['plant'][V]&(nh!=g); V[P_]=AIR; t=(nh!=g); V[nh[t],ii[t],jj[t]]=rk[t]; g=gr(V); print('→',cnt(),end=' ')
print(); near=ND.binary_dilation((V!=A).any(0),np.ones((3,3))); W=air(V); sd=np.zeros_like(W); sd[:,1:]|=W[:,:-1]; sd[:,:-1]|=W[:,1:]; sd[:,:,1:]|=W[:,:,:-1]; sd[:,:,:-1]|=W[:,:,1:]
q=np.isin(names(V),['dirt','coarse_dirt','rooted_dirt'])&sd&near[None]&~lock[None]; V[q]=np.broadcast_to(rk,V.shape)[q]; print('드러난 흙 → 바위',int(q.sum())); V[:]=orphan(V,A); s=~(air(V)|T['fluid'][V]); s0=~(air(A)|T['fluid'][A])
def flo(s): l,_=ND.label(s); e=np.unique(np.r_[l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]); return s&~np.isin(l,e)
pl=T['plant'][V]; bad=pl.copy(); bad[1:]&=np.isin(names(V[:-1]),RK); bad&=(V!=A)|np.r_[np.zeros((1,Z,X),bool),(V!=A)[:-1]]; V[bad]=AIR
mn=ND.minimum_filter(g,footprint=FP); print('새로 뜬',int((flo(s)&~flo(s0)).sum()),'한 칸 구멍 새로',int(((mn-g>=2)&(ND.minimum_filter(gr(A),footprint=FP)-gr(A)<2)).sum()),'물·나무 바뀜',int((T['fluid'][A]&(A!=V)).sum()),int((T['tree'][A]&(A!=V)).sum()),'높이 바뀐 열',int((g!=gr(A)).sum()))
lst('합_북둑턱',A,V,O)
