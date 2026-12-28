"""문·창·통행(독립), 돌 위 풀 이름별, 마당·길 윗면 바뀜, 재질 뒤섞임, 턱 가장자리 잔디"""
from 세계 import *
A,V=two(); na,nv=names(A),names(V); H,Z,X=V.shape; T=TT; ii,jj=np.mgrid[:Z,:X]; EA,EV=E_(A),E_(V)
def top(W): s=~(E_(W)|T['tree'][W]); s[-1]=False; return H-1-s[::-1].argmax(0)
gA,gV=top(A),top(V); tV,tA=nv[gV,ii,jj],na[gA,ii,jj]
PL=['short_grass','fern','bush','tall_grass','large_fern','dandelion','poppy','azure_bluet','blue_orchid','oxeye_daisy','cornflower','allium','firefly_bush','lily_of_the_valley','azalea','sweet_berry_bush','wildflowers','pink_petals','dead_bush','small_dripleaf']
OK=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','mud','moss_block','clay','muddy_mangrove_roots','farmland']
for t,n in(('전',na),('후',nv)):
    B=np.full_like(n,'x'); B[1:]=n[:-1]; q=np.isin(n,PL)&~np.isin(B,OK+PL); print(t,'돌 위 풀·꽃',int(q.sum()),dict(collections.Counter(n[q].tolist())))
ks=np.array(io.REG.keys+['?']); lo=np.array(['half=lower' in q for q in ks]); up=np.array(['half=upper' in q for q in ks])
for t,W,n in(('전',A,na),('후',V,nv)):
    d=np.isin(n,['tall_grass','large_fern']); print(t,'반쪽 풀',P(np.argwhere((lo[W]&d)[:-1]&~(up[W]&d)[1:])))
dr=np.char.endswith(na,'_door')&lo[A]; q=np.argwhere(dr); print('문(아래칸)',len(q))
def start(E): s=np.nonzero((~E[:-2]&E[1:-1]&E[2:])[:,4704-Z0,1840-X0])[0]+1; return int(s[np.abs(s+Y0).argmin()]),4704-Z0,1840-X0
DA,DV=walk(A,start(EA))[0],walk(V,start(EV))[0]; bad=[]; ok=0
for y,z,x in q:
    c=np.s_[max(y-1,0):y+2,z-1:z+2,x-1:x+2]; a,b_=int((DA[c]>=0).sum()),int((DV[c]>=0).sum()); ok+=a>0
    if a>0 and b_==0: bad.append(P([(y,z,x)])[0])
print('전에 닿던 문',ok,'그중 이제 못 닿는 문',bad)
ds=np.char.endswith(na,'_door')|np.char.endswith(na,'pane')|np.char.endswith(na,'glass')|np.char.endswith(na,'_trapdoor')|np.char.endswith(na,'_fence_gate')|(na=='iron_bars'); k=ND.binary_dilation(ds,np.ones((3,3,3)))&EA&~EV; print('문·창 둘레 새로 막힘',int(k.sum()),P(np.argwhere(k)[:8]))
NATF=['grass_block','dirt','stone','andesite','tuff','mud','moss_block','cobblestone','mossy_cobblestone','coarse_dirt','gravel','podzol']
f=np.zeros(EA.shape,bool); f[1:]=~np.isin(na[:-1],NATF)&~EA[:-1]; lost=(DA>=0)&(DV<0)&EV&f; l,k=ND.label(lost,np.ones((3,3,3))); sl=ND.find_objects(l)
print('걸어 닿던 건물 바닥',int(((DA>=0)&f).sum()),'→',int(((DV>=0)&f).sum()),'잃음',int(lost.sum()),[(int((l[s]==j).sum()),(s[2].start+X0,s[0].start+Y0,s[1].start+Z0)) for j,s in enumerate(sl[:12],1)])
b=(jj+X0>=1796)&(jj+X0<=1862)&(ii+Z0>=4552)&(ii+Z0<=4660)&(gA+Y0>=3)&(gA+Y0<=6)&(tA!=tV); print('별채 마당·길 윗면(y3~6) 바뀐 열',int(b.sum()),collections.Counter([f'{p}→{q_}' for p,q_ in zip(tA[b],tV[b])]).most_common(12))
w=b&(gA!=gV); print('  높이까지 바뀐 열',[(int(x+X0),int(gA[z,x]+Y0),int(gV[z,x]+Y0),int(z+Z0),str(tA[z,x]),str(tV[z,x])) for z,x in np.argwhere(w)][:20])
l,k=ND.label(b&~w,np.ones((3,3))); print('  무리',sorted([(int((l[s]==j).sum()),(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0)) for j,s in enumerate(ND.find_objects(l),1)],key=lambda a:-a[0])[:8])
fam=lambda t: np.select([np.isin(t,['grass_block','dirt','coarse_dirt','podzol','rooted_dirt']),t=='moss_block',np.isin(t,['mud','clay','muddy_mangrove_roots']),np.isin(t,['stone','andesite','tuff','cobblestone','mossy_cobblestone','gravel'])],[1,2,3,4],0)
for k,(x0,x1,z0,z1) in dict(북둑서끝=(1680,1725,4430,4490),서언덕물가=(1683,1700,4640,4680),서언덕북=(1690,1725,4598,4642),동물가=(1840,1885,4497,4540),북둑가운데=(1760,1830,4480,4520)).items():
    r=[]
    for t in(tA,tV):
        a=fam(t)[z0-Z0:z1-Z0,x0-X0:x1-X0]; m1=(a[1:]>0)&(a[:-1]>0); m2=(a[:,1:]>0)&(a[:,:-1]>0); r.append(f'{(((a[1:]!=a[:-1])&m1).sum()+((a[:,1:]!=a[:,:-1])&m2).sum())/(m1.sum()+m2.sum()):.2f}')
    print('재질이 갈리는 이웃 비율',k,r[0],'→',r[1])
fl=ND.maximum_filter(gV,3)==ND.minimum_filter(gV,3); z_=(jj+X0>=1770)&(jj+X0<1900)&(ii+Z0>=4534)&(ii+Z0<4640)&(tV=='grass_block')&(gV+Y0<3); print('별채언덕 잔디 열',int(z_.sum()),'그중 3x3이 평평하지 않은 곳',int((z_&~fl).sum()))
