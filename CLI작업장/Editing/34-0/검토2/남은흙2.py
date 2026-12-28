"""5번(다시): 건물 = 자연물이 아닌 블록이 3칸↑ 쌓인 열 덩이 40열↑, 학원·별채만. 40칸 안 흙·잔디 옆면"""
from 공 import *
b=(1600,2010,4480,5010,-35,60); V=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; T=TT; H,Z,X=V.shape; n=names(V); ii,jj=np.mgrid[:Z,:X]; E=(T['air']|T['plant'])[V]
NAT=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','granite','dripstone_block','stone','andesite','diorite','tuff','deepslate','cobblestone','mossy_cobblestone','moss_block','smooth_basalt','gravel','sand','clay','calcite','coal_ore','iron_ore','copper_ore','muddy_mangrove_roots','moss_carpet','bedrock']
art=~(E|T['tree'][V]|T['fluid'][V]|np.isin(n,NAT)); f=art.sum(0)>=3; f=ND.binary_closing(f,np.ones((3,3)),iterations=2); l,k=ND.label(f,np.ones((3,3))); c=np.bincount(l.ravel()); sl=ND.find_objects(l); keep=[]
for j in range(1,k+1):
    s=sl[j-1]
    if c[j]>=40:
        x0,z0,x1,z1=s[1].start+X0,s[0].start+Z0,s[1].stop-1+X0,s[0].stop-1+Z0; ok=x1>=1770 and x0<=1930 and z0>=4530 and z1<=4990 or c[j]>1500; print('건물 덩이',int(c[j]),(x0,z0),(x1,z1),'넣음' if ok else '뺌'); keep+= [j] if ok else []
f=np.isin(l,keep); D=ND.distance_transform_edt(~f); zone=D<=40; zone[:, :4]=False
s=~(E|T['tree'][V]); s[-1]=False; g=H-1-s[::-1].argmax(0); sd=np.zeros_like(E); sd[:,1:]|=E[:,:-1]; sd[:,:-1]|=E[:,1:]; sd[:,:,1:]|=E[:,:,:-1]; sd[:,:,:-1]|=E[:,:,1:]
Y=np.arange(H)[:,None,None]; al=np.isin(n,['dirt','grass_block','coarse_dirt','rooted_dirt','podzol'])&sd&(Y>=g-14)&(Y<=g); so=al&zone[None]; two=so&(np.roll(so,1,0)|np.roll(so,-1,0)); print('건물 40칸 안 흙·잔디 옆면',int(so.sum()),'2칸↑ 벽',int(two.sum()))
rg=ND.maximum_filter(g,9)-ND.minimum_filter(g,9); d=ND.uniform_filter(so.sum(0).astype(float),9); m=so.any(0)&(rg>=3)&(d>.13); l,k=ND.label(ND.binary_dilation(m,np.ones((3,3)),iterations=2)); L=[]
for j,s in enumerate(ND.find_objects(l),1):
    q=(l[s]==j)&m[s]; cc=int((so[(slice(None),)+s]&q[None]).sum()); tt=int((two[(slice(None),)+s]&q[None]).sum())
    if cc>=20: o=np.argmax(d[s]*q); a,b_=np.unravel_index(o,q.shape); L.append((cc,tt,(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0),'y',int(g[s][q].min()+Y0),int(g[s][q].max()+Y0),'가장 빽빽',(int(b_+s[1].start+X0),int(g[s][a,b_]+Y0),int(a+s[0].start+Z0)),'건물까지',int(D[s][q].min())))
print('비탈 덩이(옆면칸, 2칸↑벽칸)'); [print('  ',*a) for a in sorted(L,key=lambda a:-a[0])[:25]]
l,k=ND.label(ND.binary_dilation(two,np.ones((3,3,3)))); print('2칸↑ 흙벽 덩이'); [print('  ',*a) for a in sorted([(int((two[s]&(l[s]==j)).sum()),(s[2].start+X0+1,s[0].start+Y0+1,s[1].start+Z0+1),(s[2].stop-2+X0,s[0].stop-2+Y0,s[1].stop-2+Z0)) for j,s in enumerate(ND.find_objects(l),1)],key=lambda a:-a[0])[:12]]
np.savez_compressed('검토2/_남은흙.npz',so=so.any(0),g=g+Y0,D=D)
# 지도: 회색=땅 높이, 빨강=흙 옆면, 주황=2칸 벽, 파랑=건물, 흰줄=40칸
im=np.clip((g+Y0+25)*5,0,200).astype(np.uint8); I=np.stack([im]*3,-1); w=T['fluid'][V][g,ii,jj]; I[w]=(40,80,160); I[f]=(90,90,220); I[so.any(0)]=(230,40,40); I[two.any(0)]=(255,170,0); I[(D>40)&(D<=41)]=(255,255,255)
J=Image.fromarray(I).resize((X*3,Z*3),0); dr=ImageDraw.Draw(J)
for x in range(1600,2010,50): dr.text(((x-X0)*3,2),str(x),fill=(255,255,0))
for z in range(4500,5010,50): dr.text((2,(z-Z0)*3),str(z),fill=(255,255,0))
J.save(PV/'검토2_남은흙지도.png')
