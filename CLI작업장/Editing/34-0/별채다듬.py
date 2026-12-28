"""별채 언덕 다시: 마당·길 안쪽과 선돌·밑동은 처음대로, 매끈한 경사판을 깨고, 한 칸 턱의 돌 테는 원래 재질로 → 합2_별채.npz"""
from 공전 import *
b=(1735,1920,4512,4664,-32,76); A=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; V=put(A.copy(),O,['별채언덕']); H,Z,X=A.shape; ii,jj=np.mgrid[:Z,:X]; T=TT; LK=np.load('_잠금.npz'); sl=np.s_[Z0-4420:Z0-4420+Z,X0-1630:X0-1630+X]; inn,st,tk=[LK[k][sl] for k in('inn','st','tk')]
Bd_=Bd(A,O); I=Bd_.id
def nz(s,seed,shape=None): a=ND.gaussian_filter(np.random.default_rng(seed+700).normal(0,1,shape or (Z,X)).astype(np.float32),s); return a/a.std()
def gr(W): s=~((T['air']|T['plant'])[W]|T['tree'][W]); s[-1]=False; return H-1-s[::-1].argmax(0)
r1=nz((4,2.6,2.6),21,(H,Z,X)); r2=nz((2.2,2.2,2.2),22,(H,Z,X)); rk=np.full((H,Z,X),I('stone')); rk[r1>.8]=I('andesite'); rk[r1<-1.1]=I('tuff'); rk[r2>1.6]=I('cobblestone'); rk[r2<-1.35]=I('mossy_cobblestone')
keep=inn|ND.binary_dilation(tk,np.ones((3,3)),iterations=2)|ND.binary_dilation(st,np.ones((3,3)),iterations=2); V[:,keep]=A[:,keep]
E0=(T['air']|T['plant'])[A]; art=~(E0|T['tree'][A]|T['fluid'][A]|isn(A,NATL)); foot=art.any(0)
# 매끈한 경사판: 한 방향으로 7칸 가까이 높이가 같은 비탈 → 덩이째 어긋나게
g=gr(V); top=np.take_along_axis(V,g[None],0)[0]; ch=(V!=A).any(0)&~keep&~foot; rock=isn(top,RK)&ch; wetn=ND.binary_dilation((T['fluid'][A]).any(0),iterations=2)
slab=np.zeros((Z,X),bool)
for ax in(0,1):
    same=(np.abs(np.diff(g,axis=1-ax,prepend=g[:,:1] if ax==0 else g[:1]))==0).astype(float); run=ND.uniform_filter1d(same,7,axis=1-ax)>.85; dr=np.abs(np.gradient(ND.uniform_filter(g.astype(float),3),axis=ax))>.35; slab|=run&dr
slab=ND.binary_dilation(slab&rock,iterations=2)&rock&~wetn&(ND.distance_transform_edt(~foot)>1.5); xx,zz=jj+X0,ii+Z0; slab|=(xx>=1798)&(xx<=1815)&(zz>=4543)&(zz<=4559)&rock&~wetn&(ND.distance_transform_edt(~foot)>1.5); s4=(3.8+nz(5,3)*.9).clip(2.6,5.6); of=nz(2.4,4)*2.4+nz(6,5)*1.8; wz,wx=nz(2.2,6)*2.6,nz(2.2,7)*2.6; gg=ND.map_coordinates(ND.gaussian_filter(g.astype(float),1.0),[ii+wz,jj+wx],order=1,mode='nearest'); u=(gg+of)/s4; f_=u-np.floor(u); tz=s4*(np.floor(u)+np.where(f_<.62,f_*.1,.062+.938*((f_-.62)/.38)))-of; nh=np.where(slab,np.clip(np.rint(tz),g-3,g+3),g).astype(int); mx,mn=ND.maximum_filter(nh,footprint=FP),ND.minimum_filter(nh,footprint=FP); nh=np.where(slab&(nh>mx),mx,np.where(slab&(nh<mn),mn,nh)); print('매끈한 비탈 깬 열',int((nh!=g).sum()))
Y=np.arange(H)[:,None,None]; F=(Y>g)&(Y<=nh)&(T['air']|T['plant'])[V]; V[F]=rk[F]; c=(Y>nh)&(Y<=g)&isn(V,NATL)&~T['fluid'][V]; V[c]=AIR; g=gr(V)
# 한 칸 턱의 돌 테 → 원래 재질
def ring(V,g):
    top=np.take_along_axis(V,g[None],0)[0]; ot=np.take_along_axis(A,gr(A)[None],0)[0]; r=isn(top,RK); dens=ND.uniform_filter(r.astype(float),5); drop=g-ND.minimum_filter(g,footprint=FP); q=r&isn(ot,SOIL)&(drop<=1)&(dens<.55)&~keep&~foot; V[g[q],ii[q],jj[q]]=np.where(isn(ot,['mud','muddy_mangrove_roots'])[q],I('mud'),I('grass_block')); return int(q.sum())
print('돌 테 되돌림',ring(V,g),ring(V,g)); V[:]=orphan(V,A)
lst('합2_별채',A,V,O); m=[T['fluid'][A]!=T['fluid'][V],art&(A!=V),T['tree'][A]&(A!=V)]; print('물·건물·나무 바뀜',[int(q.sum()) for q in m])
eyes(V,O,[('사용자 자리',(1822.9,22.8,4513),(1822,4,4545),75),('길 북쪽 끝 밑',(1822,-4,4535),(1806,-6,4552),70)],'_다듬1.png')
