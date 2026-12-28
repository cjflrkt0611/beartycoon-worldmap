from 공통검 import *
b=(1640,1960,4650,4996,-30,152); V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,['학원바위']); np.save('_a.npy',np.zeros(1))
H,Z,X=V.shape; T=TT; nA,nV=names(A),names(V); ch=V!=A
# 1) 바뀐 블록 종류
c0=collections.Counter(nA[ch].tolist()); c1=collections.Counter(nV[ch].tolist()); print('바뀌기 전 종류',c0.most_common(40)); print('바뀐 뒤 종류',c1.most_common(30))
# 2) 드러난 옆면
SOIL=['dirt','coarse_dirt','rooted_dirt','mud','packed_mud','grass_block','podzol','muddy_mangrove_roots','dirt_path','farmland']
def sides(W,n):
    e=(T['air']|T['plant'])[W]; so=np.isin(n,SOIL); f=np.zeros(W.shape,np.int8)
    for ax in(1,2):
        for s in(1,-1):
            r=np.roll(e,s,ax); sl=[slice(None)]*3; sl[ax]=0 if s==1 else -1; r[tuple(sl)]=False; f+=(so&r)
    return f
g=hmap(V,O)-O[1]
art=~((T['air']|T['plant']|T['tree']|T['fluid'])[V]|np.isin(nV,SOIL+['stone','andesite','diorite','granite','tuff','deepslate','cobblestone','mossy_cobblestone','moss_block','smooth_basalt','gravel','dripstone_block','calcite','sand','clay','cobbled_deepslate','bedrock','water','basalt','blackstone','moss_carpet','sandstone','bone_block','snow_block','snow','ice','packed_ice'])); print('인공 종류 상위',collections.Counter(nV[art].tolist()).most_common(12))
col=ND.binary_opening(art.sum(0)>=4,np.ones((3,3))); d=ND.distance_transform_edt(~col); print('건물 열',int(col.sum()))
fA,fV=sides(A,nA),sides(V,nV)
for r0,r1 in((0,1),(1,10),(10,20),(20,40),(40,70)):
    m=(d>=r0)&(d<r1); out=[]
    for f,n in((fA,nA),(fV,nV)):
        F=(f>0)&m[None]; h2=F.copy(); h2[1:]&=F[:-1]; hh=(F[1:]&F[:-1]).any(0)
        out.append((int(F.sum()),'2칸↑ 열',int(hh.sum())))
    print('건물에서',r0,'~',r1,'흙·잔디 옆면 칸 전/후',out)
# 남은 덩어리
m=(d<40); F=(fV>0)&m[None]; cc=F.any(0); l,k=ND.label(ND.binary_dilation(cc,iterations=2)); R=[]
for j,s in enumerate(ND.find_objects(l),1):
    q=(l[s]==j)&cc[s]; n=int((F[:,s[0],s[1]]&(l[s]==j)[None]).sum()); FF=F[:,s[0],s[1]]&(l[s]==j)[None]; h2=int((FF[1:]&FF[:-1]).any(0).sum()); ys=np.nonzero(FF.any((1,2)))[0]; R.append((n,h2,(s[1].start+O[0],s[1].stop+O[0]-1),(int(ys[0]+O[1]),int(ys[-1]+O[1])),(s[0].start+O[2],s[0].stop+O[2]-1)))
R.sort(reverse=True); print('남은 흙 옆면 덩이(칸, 2칸↑열, x, y, z)'); [print('  ',r) for r in R[:28]]
np.savez_compressed('_학원옆면.npz',cc=F.sum(0),d=d,g=g)
# 그림: 위에서 본 지도에 흙 옆면 표시
topmap(V,O,'검토_학원위.png',3,50); I=Image.open(PV/'검토_학원위.png'); a=np.asarray(I).copy(); M=np.repeat(np.repeat(F.sum(0),3,0),3,1); a[M==1]=(255,140,0); a[M>=2]=(255,0,0); Image.fromarray(a).save(PV/'검토_학원흙옆면지도.png')
