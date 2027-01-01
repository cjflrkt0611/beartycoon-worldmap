"""돌기둥 벼랑 뒤 비탈 고침(독립 검토가 준 코드). python 비탈고침.py <승인판 npz> <저장 npz> <0|0.95>"""
import numpy as np, scipy.ndimage as ND, sys
src,dst,흔=sys.argv[1],sys.argv[2],float(sys.argv[3])      # 흔 0 = 발치만, 0.95 = 계단 띠까지 흩뜨림
d=dict(np.load(src,allow_pickle=True)); V,A=d['V'].copy(),d['A']; X0,Y0,Z0=map(int,d['O']); K=[str(k) for k in d['keys']]
nm=np.array([k.split('[')[0][10:] for k in K]); I=lambda n:K.index('minecraft:'+n)
pl=np.isin(nm,'short_grass tall_grass fern large_fern bush dead_bush short_dry_grass tall_dry_grass leaf_litter moss_carpet azure_bluet blue_orchid azalea flowering_azalea poppy allium oxeye_daisy dandelion cornflower'.split())
tr=np.array([n.endswith(('_leaves','_wood','_log','_fence')) for n in nm]); air=nm=='air'
def 땅(W): s=~(pl|tr|air)[W]; return W.shape[0]-1-np.argmax(s[::-1],0)
위=lambda e:np.take_along_axis(V,(h+e)[None],0)[0]
h,hA=땅(V),땅(A); top=nm[위(0)]; 흙=np.isin(top,['grass_block','dirt','moss_block']); zz,xx=np.mgrid[:300,:300]; X,Z=xx+X0,zz+Z0
기둥=np.isin(top,['basalt','smooth_basalt','polished_basalt','water','seagrass','gravel','clay'])
줄기=(nm=='oak_leaves')[위(1)]
for e in (1,2,3): 줄기|=(tr&~np.char.endswith(nm,'_leaves'))[위(e)]
L,c=ND.label(흙&(h>hA)); s=np.bincount(L.ravel()); s[0]=0; 비탈=L==s.argmax()          # 벼랑 뒤에 새로 돋운 한 덩이
칸=ND.binary_dilation(비탈,iterations=7)&흙&~줄기&((X-596)*.82-(Z-986)*.57>-25)
w=ND.gaussian_filter(흙.astype(float),1.6); hs=ND.gaussian_filter(np.where(흙,h,0).astype(float),1.6)/np.maximum(w,1e-6)
n=np.sin(.31*X+.17*Z+1.1)+np.sin(.13*X-.29*Z+2.3)+.6*np.sin(.47*X+.41*Z)
a=np.clip((ND.distance_transform_edt(~기둥)-1)/4,0,1)*np.clip((ND.distance_transform_edt(~줄기)-1)/3,0,1)*np.clip((hs-hA)/3,0,1)
g=np.where(칸,np.maximum(hA,np.round(hs+흔*n*a).astype(int)),h); 옆=((1,0),(-1,0),(0,1),(0,-1))
for _ in range(12):                                                                    # 두 칸 턱은 아래를 돋움
    q=np.max([np.where(np.roll(흙,s,(0,1)),np.roll(g,s,(0,1)),-99) for s in 옆],0); m=칸&(q-g>=2)
    if not m.any(): break
    g[m]+=1
for z,x in np.argwhere(g!=h):                                                          # 풀·꽃은 땅과 함께 옮김
    p,b=int(h[z,x]),int(g[z,x]); c=V[:,z,x]; P=[int(i) for i in c[p+1:p+3] if pl[i]]; t=int(c[p]); m=max(p,b)+3
    if not (air|pl)[c[p+1:m]].all(): continue
    c[min(p,b)+1:m]=I('air')
    if b>p: c[p:b]=I('dirt')
    c[b]=t; c[b+1:b+1+len(P)]=P
h=땅(V)
for z,x in np.argwhere(ND.binary_dilation(칸,iterations=2)&흙):                        # 그래도 남은 두 칸 흙 옆면은 현무암
    q=min(h[z+j,x+i] for i,j in 옆)
    if h[z,x]-q>=2:
        for y in range(q+1,h[z,x]):
            if nm[V[y,z,x]]=='dirt': V[y,z,x]=I('basalt[axis=y]')
def 놓(x,y,z,k): V[y-Y0,z-Z0,x-X0]=I(k)
놓(608,-15,993,'air'); 놓(609,-15,994,'air')                                            # 기둥 틈 물웅덩이 나가는 디딤
놓(597,-15,997,'air'); 놓(597,-16,997,'moss_block')                                     # 외톨이 이끼 덩이
d['V']=V; np.savez_compressed(dst,**d); print('승인판과 다른 칸',int((V!=np.load(src,allow_pickle=True)['V']).sum()))
