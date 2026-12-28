"""29-6 고침2 ①: 고리 고원 윗면을 상자 없이 고리 전체에 큰 얼룩 셋으로 다시 칠함(지금 정본 기준) → 고침2_윗면.npz, _윗면.npz"""
from 공용 import *; from concurrent.futures import ThreadPoolExecutor as TP; t0=time.time()
x0,x1,z0,z1,y0,y1=4120,5784,2668,4300,30,92; X,Z=x1-x0,z1-z0
PL=['air','cave_air','short_dry_grass','tall_dry_grass','dead_bush','cactus','short_grass','bush','lantern','red_sandstone_wall']
T=np.zeros((Z,X),np.int16); S=np.zeros((Z,X),np.int32); U=np.zeros((Z,X),np.int32); BL=np.zeros((Z,X),np.int32)
for zz0 in range(z0,z1,373):
    for xx0 in range(x0,x1,411):
        b=(xx0,min(xx0+411,x1),zz0,min(zz0+373,z1),y0,y1); V=C.load_box(AR,*b); n=np.array(io.REG.names+['?']).astype(str); so=~np.isin(n,PL)[V]; t=np.where(so.any(0),V.shape[0]-1-np.argmax(so[::-1],0),-1); a,c=np.mgrid[0:V.shape[1],0:V.shape[2]]; s=np.s_[zz0-z0:b[3]-z0,xx0-x0:b[1]-x0]
        T[s]=np.where(t<0,-99,t+y0); S[s]=V[np.maximum(t,0),a,c]; U[s]=V[np.minimum(t+1,V.shape[0]-1),a,c]; BL[s]=V[np.maximum(t-1,0),a,c]
print(f'{time.time()-t0:.0f}s 읽음',flush=True); N=np.array(io.REG.names+['?']).astype(str); nm=N[S]; r=np.random.default_rng(2962)
def ns(s): a=ND.gaussian_filter(r.standard_normal((Z//2+2,X//2+2)).astype(np.float32),s/2,mode='wrap'); a=a.repeat(2,0).repeat(2,1)[:Z,:X]; a=ND.uniform_filter(a,3); return a/a.std()
TER=['terracotta','orange_terracotta','brown_terracotta','red_sand','coarse_dirt','red_terracotta']; c=np.isin(nm,TER)&(T>34)
M=np.load('../29-0/지도_사막.npz'); mo=M['o']; R=np.load('../29-1/_고리.npy'); Mx=lambda A,f: (lambda Q:(Q.__setitem__(np.s_[max(0,mo[1]-z0):min(Z,mo[1]+A.shape[0]-z0),:],A[max(0,z0-mo[1]):max(0,z0-mo[1])+min(Z,mo[1]+A.shape[0]-z0)-max(0,mo[1]-z0),x0-mo[0]:x1-mo[0]]),Q)[1])(np.full((Z,X),f,A.dtype))
RG=Mx(R,False); art=Mx(M['art']>0,False); hg=Mx(M['hg'].astype(int)-64,-99)
l,k=ND.label(ND.binary_erosion(c,iterations=2)); ok=np.unique(l[RG&(l>0)]); z_=np.bincount(l.ravel()); core=np.isin(l,[q for q in ok if q and z_[q]>400]); c&=ND.binary_dilation(core,iterations=6)
skip=ND.binary_dilation(art,iterations=1)
for f in('골목','골짜기','비탈'):
    o=np.load(f'../29-1/길_{f}.npz')['o']; p=ND.binary_dilation(np.load(f'../29-1/_줄_{f}.npz')['path'],iterations=1); skip[o[2]-z0:o[2]-z0+p.shape[0],o[0]-x0:o[0]-x0+p.shape[1]]|=p
rock=(hg>-99)&(T>hg+1); skip|=ND.binary_dilation(rock); steep=ND.maximum_filter(T,3)-ND.minimum_filter(T,3)>2; q=c&~skip&~steep; print('칠할 칸',int(q.sum()),'둘레',np.argwhere(q).min(0)[::-1]+[x0,z0],np.argwhere(q).max(0)[::-1]+[x0,z0])
w1,w2=ns(26),ns(26); zz,xx=np.mgrid[0:Z,0:X]
def fld(s,k): a=.72*ns(s)+.5*ns(s*.45)+k*ns(6); return ND.map_coordinates(a/a.std(),[np.clip(zz+13*w1,0,Z-1),np.clip(xx+13*w2,0,X-1)],order=1)
f1,f2=fld(38,.2),fld(30,.2); m=np.zeros((Z,X),np.uint8); m[f2>.35]=1; m[f1>1.0]=2
for _ in range(3): m=np.argmax([ND.uniform_filter((m==v).astype(np.float32),7) for v in range(3)],0).astype(np.uint8)
for v in range(3):
    l,k=ND.label(m==v); z_=np.bincount(l.ravel()); sm=(z_[l]<90)&(l>0); 
    if sm.any(): ix=ND.distance_transform_edt(sm,return_indices=True)[1]; m=np.where(sm,m[ix[0],ix[1]],m)
j1,j2=np.rint(1.7*ns(3)).astype(int),np.rint(1.7*ns(3)).astype(int); m=m[np.clip(zz+j1,0,Z-1),np.clip(xx+j2,0,X-1)]
for v in range(3):
    l,k=ND.label(m==v); z_=np.bincount(l.ravel()); sm=(z_[l]<12)&(l>0); ix=ND.distance_transform_edt(sm,return_indices=True)[1]; m=np.where(sm,m[ix[0],ix[1]],m)
ID=np.array([io.REG.get('red_sand'),io.REG.get('orange_terracotta'),io.REG.get('terracotta')]); new=ID[m]
hang=np.isin(N[BL],['air','cave_air']); new=np.where(hang&(m==0),ID[1],new); S2=np.where(q,new,S)
print('비율',[round(float((m[q]==v).mean()),2) for v in range(3)])
b0=(xx+x0>=4260)&(xx+x0<5620)&(zz+z0>=2660)&(zz+z0<4070); tf=ns(13); gr=q&~b0&(tf>.7)&(r.random((Z,X))<.26)&(U==AIR); g1,g2=io.REG.get('short_dry_grass'),io.REG.get('dead_bush'); G=np.where(r.random((Z,X))<.8,g1,g2)
i,j=np.nonzero(S2!=S); a,e=np.nonzero(gr); wrl('고침2_윗면.npz',np.r_[np.c_[j+x0,T[i,j],i+z0],np.c_[e+x0,T[a,e]+1,a+z0]],np.r_[S[i,j],U[a,e]],np.r_[S2[i,j],G[a,e]])
def dots(A,q):
    e=np.zeros(q.shape,bool)
    for v in np.unique(A[q]): l,_=ND.label((A==v)&q); s=np.bincount(l.ravel()); e|=(l>0)&(s[l]<4)
    return int(e.sum())
print('바꾼 칸',len(i),'풀',len(a),'1~3칸 점 전/후',dots(S,q),dots(S2,q),f'{time.time()-t0:.0f}s')
np.savez_compressed('_윗면.npz',S=N[S2].astype('U24')[::1],T=T,q=q,o=(x0,z0))
import 위지도 as W_
CL={'red_sand':(190,103,34),'orange_terracotta':(162,84,38),'terracotta':(152,94,67),'sand':(219,207,163)}
def draw(A):
    n=N[A]; im=np.full((Z,X,3),(150,150,110),np.uint8); [im.__setitem__(n==k,v) for k,v in CL.items()]; g=np.gradient(np.clip(T,-30,90).astype(float))[0]; return np.clip(im*(1-np.clip(g,-1,1)*.18)[...,None],0,255).astype(np.uint8)
from PIL import Image; I=Image.new('RGB',(X+8,Z//2)); I.paste(Image.fromarray(draw(S)[::2,::2]),(0,0)); I.paste(Image.fromarray(draw(S2)[::2,::2]),(X//2+8,0)); I.save('_윗면.png')
