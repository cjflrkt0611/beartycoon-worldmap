"""5번: 학원·별채 건물 40칸 안에 남은 흙·잔디 옆면 비탈(저장된 세계만)"""
from 공 import *
b=(1610,2010,4470,5010,-35,60); V=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; T=TT; H,Z,X=V.shape; n=names(V); ii,jj=np.mgrid[:Z,:X]; E=(T['air']|T['plant'])[V]
BW=np.char.find(n,'deepslate')>=0; BW|=np.char.endswith(n,'_bricks')|np.isin(n,['andesite_wall','polished_andesite','smooth_stone']); BW&=(n!='deepslate'); f=BW.sum(0)>=3; f=ND.binary_closing(f,iterations=2); l,k=ND.label(f,np.ones((3,3))); c=np.bincount(l.ravel()); sl=ND.find_objects(l)
big=[(int(c[j+1]),(sl[j][1].start+X0,sl[j][0].start+Z0),(sl[j][1].stop-1+X0,sl[j][0].stop-1+Z0)) for j in range(k) if c[j+1]>=60]; print('건물 덩이',big)
f=np.isin(l,[j for j in range(1,k+1) if c[j]>=60]); f[:4534-Z0]=False; D=ND.distance_transform_edt(~f); zone=D<=40
s=~(E|T['tree'][V]); s[-1]=False; g=H-1-s[::-1].argmax(0); sd=np.zeros_like(E); air=E
sd[:,1:]|=air[:,:-1]; sd[:,:-1]|=air[:,1:]; sd[:,:,1:]|=air[:,:,:-1]; sd[:,:,:-1]|=air[:,:,1:]
so=np.isin(n,['dirt','grass_block','coarse_dirt','rooted_dirt','podzol'])&sd&zone[None]&(np.arange(H)[:,None,None]>=g-14)&(np.arange(H)[:,None,None]<=g); two=so&(np.roll(so,1,0)|np.roll(so,-1,0)); print('건물 40칸 안 흙·잔디 옆면',int(so.sum()),'그중 2칸↑ 벽',int(two.sum()))
# 같은 종류 비탈: 9x9 안에 1칸 단이 셋 이상(높이차 3↑)인 곳의 흙 옆면
rg=ND.maximum_filter(g,9)-ND.minimum_filter(g,9); m=so.any(0)&(rg>=3)&(rg<=14); d=ND.uniform_filter(so.sum(0).astype(float),9); m&=d>.16; l,k=ND.label(ND.binary_dilation(m,np.ones((3,3)),iterations=2)); L=[]
for j,s in enumerate(ND.find_objects(l),1):
    q=(l[s]==j)&m[s]; cc=int((so[(slice(None),)+s]&q[None]).sum()); tt=int((two[(slice(None),)+s]&q[None]).sum())
    if cc>=25: zz,xx=np.nonzero(q); o=np.argmax(d[s]*q); a,b_=np.unravel_index(o,q.shape); L.append((cc,tt,(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0),'y',int(g[s][q].min()+Y0),int(g[s][q].max()+Y0),'가장 빽빽',(int(b_+s[1].start+X0),int(g[s][a,b_]+Y0),int(a+s[0].start+Z0)),'건물까지',int(D[s][q].min())))
print('비탈 덩이(옆면칸, 2칸↑벽칸, 자리)'); [print('  ',*a) for a in sorted(L,key=lambda a:-a[0])[:25]]
l,k=ND.label(ND.binary_dilation(two,np.ones((3,3,3)))); print('2칸↑ 흙벽 덩이',sorted([(int((two[s]&(l[s]==j)).sum()),(s[2].start+X0,s[0].start+Y0,s[1].start+Z0),(s[2].stop-1+X0,s[0].stop-1+Y0,s[1].stop-1+Z0)) for j,s in enumerate(ND.find_objects(l),1)],key=lambda a:-a[0])[:14])
