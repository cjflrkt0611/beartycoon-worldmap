"""북동-가운데 다리 남쪽 끝: 고원 가장자리를 바위 기둥결로 넓혀 7칸이 모두 땅에 닿게 → 합_고침다리끝.npz"""
from 공 import *
b=(5325,5385,1705,1765,60,185); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; H,Z,X=V.shape; T=TT; ii,jj=np.mgrid[:Z,:X]; xx,zz=jj+O[0],ii+O[2]; n=names(A)
s=~(T['air']|T['plant']|T['tree'])[A]; s[-1]=False; h=H-1-s[::-1].argmax(0)+O[1]; rn=np.random.default_rng(5)
def nz(k): a=ND.gaussian_filter(rn.normal(0,1,(Z,X)),k); return a/a.std()
# 넓힐 자리: 다리 끝(z1731) 앞 반달 모양, 서쪽 본체와 이어짐
r=np.hypot((xx-5352)/11.5,(zz-1731)/12.0)+nz(2.6)*.10; M=(r<1)&(zz>=1731)&(h<164); M|=(zz>=1729)&(zz<=1733)&(xx>=5350)&(xx<=5359)&(h<164)&(np.abs(zz-1731)<=2)&(zz>=1731)
side=(xx>=5358)&(xx<=5360)&(zz>=1724)&(zz<1731)&(h<164)&(nz(1.5)>-.6); M|=side
lb,_=ND.label(M,np.ones((3,3))); M=lb==np.bincount(lb[M]).argmax(); out=ND.distance_transform_edt(M|(h>=160)); top=np.where(M,166,h)
top=np.where(M&(out<=1.6),166-np.clip(1.6+nz(1.4)*2.2,0,7).astype(int),top); top=np.where(M&(zz<=1734)&(xx>=5350)&(xx<=5358),166,top); foot=np.zeros((Z,X),int)
# 아래로 갈수록 좁아짐: 바깥 기둥은 일찍 끊지 않고 땅까지(뜬 돌 없게)
r1=ND.gaussian_filter(rn.normal(0,1,(H,Z,X)).astype(np.float32),(6,3,3)); r1/=r1.std(); y=np.arange(H)[:,None,None]+O[1]; rock=np.full(V.shape,B.id('stone')); rock[r1>1.0]=B.id('andesite'); rock[r1<-1.5]=B.id('tuff')
F=M[None]&(y>h[None])&(y<=top[None]); art=~((T['air']|T['plant']|T['tree']|T['fluid'])[A]); F&=~art; V[F]=rock[F]
for i,j in np.argwhere(M):
    t=top[i,j]-O[1]; V[t,i,j]=B.id('grass_block')
    if out[i,j]>1.6: V[t-1,i,j]=V[t-2,i,j]=B.id('dirt')
# 다리에서 서쪽 자갈길로: 자갈·조약돌 두 칸 폭
gp=M&(np.abs((zz-1733)-(-(xx-5351))*.15)<=1.4)&(xx<=5357)&(top==166); V[166-O[1],gp]=np.where(nz(1.2)[gp]>.5,B.id('cobblestone'),B.id('gravel'))
ab=V[(top-O[1]+1).clip(0,H-1),ii,jj]
for i,j in np.argwhere(M&~gp&(ab==AIR)):
    if rn.random()<.3: V[top[i,j]-O[1]+1,i,j]=B.id(['short_grass','fern','dandelion'][rn.choice(3,p=[.8,.1,.1])])
C=V.copy(); C[names(C)=='cave_air']=AIR; st=(170,1700,0); R=walk(C,(166-O[1]+1+0,1728-O[2],5354-O[0]))[0]; f=~(T['air']|T['plant'])[V]; lb,_=ND.label(f,np.ones((3,3,3))); f0=~(T['air']|T['plant'])[A]; l0,_=ND.label(f0,np.ones((3,3,3))); ed=lambda l:np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]))
print('넓힌 열',int(M.sum()),'다리 앞 z1731 높이',[(int(x),int(top[1731-O[2],x-O[0]])) for x in range(5350,5360)],'서쪽 고원 닿는 열',int((R[:,:,:20]>=0).any(0).sum()),'새로 뜬 것',int((f&~np.isin(lb,ed(lb))).sum())-int((f0&~np.isin(l0,ed(l0))).sum()),'인공 바뀜',int((np.isin(n,['spruce_planks','spruce_slab','spruce_fence','spruce_log'])&(V!=A)).sum())); lst('합_고침다리끝',A,V,O)
E=[('남동쪽에서',(5380,178,1762),(5353,160,1728),75),('남서쪽에서',(5335,180,1755),(5355,163,1728),75)]; eyes(V,O,E,'_고침다리끝.png')
