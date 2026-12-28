"""바람 고원으로 들어가던 옛 흙길(점선)을 둘레 땅으로 되돌림. 인자 조각 0~5 → 합_옛길<k>.npz"""
from 공 import *
PL=[(4720,1286),(4690,1298),(4640,1315),(4605,1370),(4595,1400),(4570,1430),(4550,1470),(4540,1540),(4500,1562),(4440,1562),(4400,1595),(4340,1680),(4315,1730),(4295,1790),(4288,1850),(4290,1950),(4285,2010),(4300,2050),(4335,2100),(4340,2140),(4365,2250),(4378,2300),(4380,2380),(4398,2420),(4385,2500),(4365,2548),(4280,2560),(4240,2567),(4190,2560),(4134,2538)]
BX=[(4420,4760,1265,1480),(4270,4600,1480,1720),(4250,4400,1720,2050),(4260,4470,2050,2260),(4320,4440,2260,2480),(4110,4430,2480,2600)]
k=int(sys.argv[1]); c_=BX[k]; p=14; b=(c_[0]-p,c_[1]+p,c_[2]-p,c_[3]+p,-40,120); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; H,Z,X=V.shape; T=TT; ii,jj=np.mgrid[:Z,:X]; xx,zz=jj+O[0],ii+O[2]
D=np.full((Z,X),1e9)
for (x0,z0),(x1,z1) in zip(PL,PL[1:]): e=(x1-x0,z1-z0); t=(((xx-x0)*e[0]+(zz-z0)*e[1])/(e[0]**2+e[1]**2)).clip(0,1); D=np.minimum(D,np.hypot(xx-x0-t*e[0],zz-z0-t*e[1]))
s=~(T['air']|T['plant']|T['tree'])[V]; g=H-1-s[::-1].argmax(0); top=names(V[g,ii,jj]); bare=np.isin(top,['coarse_dirt','dirt','rooted_dirt','dirt_path','packed_mud']); peb=np.isin(top,['gravel','cobblestone','mossy_cobblestone','cobbled_deepslate'])
lim=np.where((zz>1400)&(zz<1720)&(xx>4330),26,13.); lim=np.where((xx>4318)&(xx<4452)&(zz>2070)&(zz<2145),60,lim); near=(D<lim)|((xx>4318)&(xx<4452)&(zz>2068)&(zz<2145)); inb=(xx>=c_[0])&(xx<c_[1])&(zz>=c_[2])&(zz<c_[3])
m=bare&near; m|=peb&near&ND.binary_dilation(m,iterations=2)&(D<9)
q=np.load('../33-0/합_입구길1.npz')['c']; kx=np.zeros((Z,X),bool); w=(q[:,0]>=b[0])&(q[:,0]<b[1])&(q[:,2]>=b[2])&(q[:,2]<b[3]); kx[q[w,2]-O[2],q[w,0]-O[0]]=True; kx=ND.binary_dilation(kx,iterations=2); 
if k==1:
    ro0=np.isin(top,['stone','andesite','tuff','cobblestone','gravel'])&(D<30)&(g+O[1]<60); lb,nn=ND.label(ro0,np.ones((3,3))); sz=np.bincount(lb.ravel()); t_=np.unique(lb[ND.binary_dilation(m,iterations=3)&ro0]); pt=np.isin(lb,[v for v in t_ if v and 12<sz[v]<900]); print('길 옆 돌판',int(pt.sum()),[int(sz[v]) for v in t_ if v and 12<sz[v]<900]); m|=pt
m&=~kx&inb
sk=~T['tree'][V[(g+1).clip(0,H-1),ii,jj]]
# 둘레 재질: 가까운 자연 땅의 풀/돌 비율
gr=(top=='grass_block')&~m; ro=np.isin(top,['stone','andesite','tuff'])&~m; fg=ND.gaussian_filter(gr.astype(float),5); fr=ND.gaussian_filter(ro.astype(float),5); rn=np.random.default_rng(20+k); nz=ND.gaussian_filter(rn.normal(0,1,(Z,X)),2.2); nz/=nz.std(); toR=(fr/(fg+fr+1e-6)+nz*.13)>.62; dn=np.where(ii<Z,g-ND.minimum_filter(g,3),0); toR|=(dn>=3)
if k==1: toR&=~pt
ig=B.id('grass_block'); is_=B.id('stone'); V[g[m&~toR],ii[m&~toR],jj[m&~toR]]=ig; V[g[m&toR],ii[m&toR],jj[m&toR]]=is_
# 한 칸 아래 거친 흙도 흙으로
lo=(g-1).clip(0); u=names(V[lo,ii,jj]); cc=m&np.isin(u,['coarse_dirt','dirt_path','gravel','rooted_dirt']); V[lo[cc],ii[cc],jj[cc]]=B.id('dirt')
# 풀: 둘레와 같은 밀도·종류
ab=V[(g+1).clip(0,H-1),ii,jj]; ring=ND.binary_dilation(m,iterations=12)&~m&gr; pl=T['plant'][ab]&(ab!=AIR); nm=names(ab); C=collections.Counter(nm[ring&pl].tolist()); one=[(a,c) for a,c in C.items() if a in('short_grass','fern','bush','dandelion','azure_bluet','oxeye_daisy','cornflower','allium','poppy','leaf_litter','wildflowers','firefly_bush','clover')]; dens=float(pl[ring].mean()) if ring.any() else 0; print(k,'지운 칸',int(m.sum()),'돌로',int((m&toR).sum()),'둘레 풀 밀도',round(dens,2),one[:7])
if one:
    P=np.array([c for _,c in one],float); P/=P.sum(); nz2=ND.gaussian_filter(rn.normal(0,1,(Z,X)),2.5); nz2/=nz2.std(); loc=ND.gaussian_filter((pl&ring).astype(float),8)/np.maximum(ND.gaussian_filter(ring.astype(float),8),1e-3)
    for i,j in np.argwhere(m&~toR&(ab==AIR)):
        if rn.random()<np.clip(loc[i,j]*1.05+nz2[i,j]*.12,0,.9): 
            a=one[rn.choice(len(one),p=P)][0]; 
            if a not in('leaf_litter','wildflowers'): V[g[i,j]+1,i,j]=B.id(a)
print('  물·인공·나무 바뀜',int(((T['fluid']|T['tree'])[A]&(V!=A)).sum())); lst(f'합_옛길{k}',A,V,O)
