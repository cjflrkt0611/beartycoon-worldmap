"""다섯 자리의 높이 그늘 지도: 지은 것(빨강)·물(파랑)·방안 자리(청록 테두리)·좌표. Preview/42-0/조사_*.png 와 _전체.npz"""
import numpy as np, collections, sys
from scipy import ndimage as ND
from PIL import Image,ImageDraw,ImageFont
q=np.load('../41-0/_물전체.npz'); g=q['g'][:6000,:6000].astype(int); w=q['w'][:6000,:6000]; n=np.full((6000,6000),0,np.int32); U={'':0}
for rx in range(12):
    for rz in range(12):
        try: a=np.load(f'../41-0/_물조각/{rx}_{rz}.npz')['n']
        except FileNotFoundError: continue
        u,i=np.unique(a,return_inverse=True); m=np.array([U.setdefault(str(k),len(U)) for k in u]); X,Z=rx*512,rz*512; a=m[i.reshape(a.shape)]; h,v=min(6000-Z,512),min(6000-X,512); n[Z:Z+h,X:X+v]=a[:h,:v]
names=np.array(list(U)); np.savez_compressed('_전체.npz',g=g.astype(np.int16),w=w,n=n,names=names)
NAT={'stone','andesite','diorite','granite','tuff','deepslate','dirt','grass_block','coarse_dirt','gravel','moss_block','rooted_dirt','podzol','mud','clay','sand','calcite','snow','water','','snow_block','powder_snow','ice','packed_ice','blue_ice','red_sand','sandstone','red_sandstone','basalt','smooth_basalt','blackstone','magma_block','lava','pale_moss_block','mycelium','dripstone_block','netherrack','soul_sand','cobbled_deepslate','terracotta','sulfur','cinnabar'}
ok=np.array([a in NAT or a.endswith(('_ore','_leaves','_log','_wood','_fence','terracotta')) for a in names]); Z_=np.load('../41-0/_방안.npz'); ft=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',13)
A_=(('1',3100,4020,2060,2800,['우1']),('2',1340,2640,2700,3400,['우2']),('4a',4080,4800,380,860,['우4']),('4b',4380,4680,1120,1400,['우4']),('5',1340,2000,600,1300,['우5']),('7a',1900,2220,2280,2580,['우7']),('7b',2560,2940,1960,2280,['우7']),('6a',4580,4860,2210,2480,['우6']),('6b',5360,5640,1610,1880,['우6']),('7다',2700,2980,2270,2520,['우7']),('7라',2200,2520,2440,2740,['우7']))
A_=[a for a in A_ if a[0] in sys.argv[1:]] if len(sys.argv)>1 else A_
for nm,x0,x1,z0,z1,ks in A_:
    s=np.s_[z0:z1,x0:x1]; G=g[s].astype(float); S=ND.gaussian_filter(ND.median_filter(G,5),1); gy,gx=np.gradient(S); sh=np.clip(1-.16*(gx+gy),.35,1.5)[...,None]; t=np.clip((S-S.min())/(np.ptp(S)+1),0,1)[...,None]; c=(np.array([120,160,95.])*(1-t)+np.array([225,215,185.])*t)*sh; iso=(np.floor(S/10)!=np.floor(np.roll(S,1,0)/10))|(np.floor(S/10)!=np.floor(np.roll(S,1,1)/10)); c[iso]*=.6
    c[w[s]>-999]=(50,110,215); b=~ok[n[s]]; c[b]=(205,50,40); m=np.zeros((1500,1500),bool)
    for k in ks: m|=Z_[k][0].astype(bool)
    m=np.kron(m,np.ones((4,4),bool))[s]; c[m&~ND.binary_erosion(m,iterations=2)]=(0,240,240); f=max(1,min(3,int(1500/(x1-x0)))); im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize(((x1-x0)*f,(z1-z0)*f),0); d=ImageDraw.Draw(im); st=100 if x1-x0>500 else 50
    for x in range(-(-x0//st)*st,x1,st): d.line([((x-x0)*f,0),((x-x0)*f,im.height)],fill=(255,255,255,90)); d.text(((x-x0)*f+2,2),str(x),fill=(255,255,0),font=ft)
    for z in range(-(-z0//st)*st,z1,st): d.line([(0,(z-z0)*f),(im.width,(z-z0)*f)],fill=(255,255,255)); d.text((2,(z-z0)*f+2),str(z),fill=(255,255,0),font=ft)
    M=ND.median_filter(g[s],9); 
    for z in range(-(-z0//st)*st+st//2,z1,st):
        for x in range(-(-x0//st)*st+st//2,x1,st): d.text(((x-x0)*f-8,(z-z0)*f-6),str(int(M[z-z0,x-x0])),fill=(0,0,0),font=ft)
    im.save(f'../../Preview/42-0/조사_{nm}.png'); print(nm,'지은 재질',collections.Counter(names[n[s][b]].tolist()).most_common(8),'땅',collections.Counter(names[n[s]][::3,::3].ravel().tolist()).most_common(6))
