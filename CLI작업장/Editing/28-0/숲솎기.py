"""잎새 마을 둘레 나무 솎기(고목 0.8배 위에). 숲솎기.py <비율%> → 솎은숲_<비율>.npz. 정본 쓰기 0"""
from 짓기 import *; import json,time; t0=time.time(); PC=int(sys.argv[1]); d=np.load('고목안.npz'); V=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o']); V0=V.copy(); B=Bd(V,O); V=B.V; r=np.random.default_rng(2); N=len(io.REG.names); nn=NM[np.arange(N)]
a=np.load('_고목안_보조.npz'); KP=np.unpackbits(a['keep'])[:np.prod(a['sh'])].reshape(a['sh']).astype(bool)[O[1]+64:,O[2]-2520:O[2]-2520+V.shape[1],O[0]-640:O[0]-640+V.shape[2]][:V.shape[0]]
isw=np.array([n.endswith(('_log','_wood')) and not n.startswith('stripped') for n in nn]+[0]*400,bool); isl=np.array([n.endswith('_leaves') for n in nn]+[0]*400,bool)
box=np.zeros(V.shape[1:],bool); HS=[]
for e in json.load(open('../../QA/22-8/건물재기.json',encoding='utf8')):
    x,y,z=e['자리']; w,h,l=e['크기']
    if 720<x<1310 and 2580<z<3160: box[z-l//2-3-O[2]:z+l//2+4-O[2],x-w//2-3-O[0]:x+w//2+4-O[0]]=1; HS.append((x,y,z,w,l))
print('마을 건물',len(HS),HS)
wd=isw[V]&~KP&~box[None]; lf=isl[V]&~KP
lab,n=ND.label(wd,np.ones((3,3,3))); sl=ND.find_objects(lab); sz=np.bincount(lab.ravel(),minlength=n+1)
G=B.gnd(); T=[]                                              # 나무: 높이 6칸 이상 줄기 덩이
for i,s in enumerate(sl,1):
    if s[0].stop-s[0].start>=6 and sz[i]>=8:
        c=np.argwhere(lab[s]==i); b=c[c[:,0]<=c[:,0].min()+1].mean(0); T.append((i,s[2].start+b[2],s[1].start+b[1],s[0].stop-s[0].start))
T=np.array(T); print('나무',len(T),round(time.time()-t0,1))
surf=NM[V[G-O[1],np.arange(G.shape[0])[:,None],np.arange(G.shape[1])[None]]]; path=np.isin(surf,['mossy_cobblestone','cobblestone','mossy_stone_bricks','stone_bricks','dirt_path','gravel'])&~box; path=ND.binary_opening(path,np.ones((2,2)))
tr=np.zeros(box.shape,bool); tr[2864-O[2],1028-O[0]]=1; dh=ND.distance_transform_edt(~box); dp=ND.distance_transform_edt(~path); dt=ND.distance_transform_edt(~tr)
ti,tj=T[:,2].astype(int),T[:,1].astype(int); near=np.minimum(dh[ti,tj],dp[ti,tj]*1.3); zone=(near<34)|(dt[ti,tj]<125); print('마을 안 나무',int(zone.sum()))
from scipy.spatial import cKDTree; Q=T[:,1:3].copy(); alive=np.ones(len(T),bool); want=int(zone.sum()*PC/100); w=np.where(near<10,2.6,np.where(near<20,1.7,1.))*np.where(dt[ti,tj]<75,1.4,1)
for _ in range(want):                                        # 가장 붐비는 나무부터
    k=cKDTree(Q[alive]); d2,_i=k.query(Q,k=4); s=(1/np.maximum(d2[:,1:].mean(1),2))*w*(.85+.3*r.random(len(T))); s[~(zone&alive)]=-1; alive[s.argmax()]=0
gone=set(T[~alive,0].astype(int)); 
# 잎은 가장 가까운 줄기(반 해상도)에 붙임
H2=lambda A,f:f.reduceat(f.reduceat(f.reduceat(A,np.arange(0,A.shape[0],2),0),np.arange(0,A.shape[1],2),1),np.arange(0,A.shape[2],2),2)
tl=np.zeros(n+1,bool); tl[T[:,0].astype(int)]=1; l2=H2(np.where(tl[lab],lab,0).astype(np.int32),np.maximum); ix=ND.distance_transform_edt(l2==0,return_distances=True,return_indices=True); dd,ix=ix; own=l2[ix[0],ix[1],ix[2]]; g=np.zeros(n+1,bool); g[list(gone)]=1; rm2=g[own]&(dd<9)
rm=rm2.repeat(2,0).repeat(2,1).repeat(2,2)[:V.shape[0],:V.shape[1],:V.shape[2]]; rl=lf&rm&~box[None]; kill=rl|g[lab]
small=np.zeros(n+1,bool); ow=np.bincount(lab[rm&wd],minlength=n+1); small|=(ow>sz*.8)&~tl; small[0]=0; kill|=small[lab]                     # 딸린 가지 조각
hang=np.isin(V,[i for i in range(N) if nn[i] in('vine','cocoa','moss_carpet','hanging_roots','glow_lichen','sea_lantern','shroomlight','verdant_froglight','pearlescent_froglight','ochre_froglight','lantern','iron_chain','spore_blossom')])&~KP
for _ in range(3): kill|=hang&ND.binary_dilation(kill)&~ND.binary_dilation((wd|lf|KP)&~kill)
vn=np.isin(V,[i for i in range(N) if nn[i]=='vine']); nk=ND.binary_dilation(kill,iterations=3); so=(V!=ids(['minecraft:air'])[0])&~vn&~kill
sup=np.zeros(V.shape[1:],bool)
for y in range(V.shape[0]-2,-1,-1):                           # 덩굴: 옆이나 위에 붙을 것이 남았나
    s_=so[y]; e=np.zeros_like(sup); e[1:]|=s_[:-1]; e[:-1]|=s_[1:]; e[:,1:]|=s_[:,:-1]; e[:,:-1]|=s_[:,1:]; sup=vn[y]&(e|so[y+1]|sup)
    kill[y]|=vn[y]&~sup&nk[y]
o2=(wd|lf|vn)&~kill; l3,m3=ND.label(o2,np.ones((3,3,3))); big_=np.zeros(m3+1,bool); big_[np.unique(l3[tl[lab]&~kill])]=1; gd=(np.arange(V.shape[0])[:,None,None]+O[1]<=G[None]+1); big_[np.unique(l3[o2&ND.binary_dilation(KP|gd|(so&~lf&~wd))])]=1; loose=(l3>0)&~big_[l3]&ND.binary_dilation(nk,iterations=5); kill|=loose; print('허공 조각',int(loose.sum()))
Y=np.arange(V.shape[0])[:,None,None]+O[1]; base=(g[lab]&(Y<=G[None]+3)).any(0); ij=ND.distance_transform_edt(base,return_distances=False,return_indices=True); g2=ND.gaussian_filter(G[ij[0],ij[1]].astype(float),1.2).round().astype(int)
air=ids(['minecraft:air'])[0]; V[kill]=air; dirt=B.id('dirt')
for i,j in np.argwhere(base):
    t=int(g2[i,j]); c=V[:,i,j]; lo=t-6-O[1]; s=c[lo:t-O[1]+1]; s[(s==air)]=dirt; c[t-O[1]]=B.id('moss_block') if r.random()<.35 else B.id('grass_block',snowy='false')
# 드러난 땅: 풀·꽃
G3=B.gnd(); op=kill.any(0)&~base; FL=['short_grass']*9+['fern']*3+['azure_bluet','oxeye_daisy','allium']
for i,j in np.argwhere(op&(r.random(op.shape)<.16)):
    y=G3[i,j]-O[1]
    if NM[V[y,i,j]] in('grass_block','moss_block') and V[y+1,i,j]==air: V[y+1,i,j]=B.id(FL[r.integers(len(FL))])
L0=(isl[V0]|KP).any(0); L1=(isl[V]|KP).any(0); vz=(np.minimum(dh,dp*1.3)<34)|(dt<125); vz&=~KP.any(0)
print(f'없앤 나무 {len(gone)}/{int(zone.sum())} ({len(gone)/zone.sum():.0%}), 마을 안 하늘 덮음 {L0[vz].mean():.0%} → {L1[vz].mean():.0%}, 없앤 칸 {int(kill.sum())}, {time.time()-t0:.0f}초')
al=isl[V]&~KP; lb,m=ND.label(al|isw[V]|KP,np.ones((3,3,3))); hw=np.zeros(m+1,bool); hw[np.unique(lb[isw[V]|KP])]=1; fl=(lb>0)&~hw[lb]&(isl[V]); print('줄기 없는 잎(처음)',int(((lb>0)&~hw[lb]).sum())); V[fl&ND.binary_dilation(kill,iterations=6)]=air
save(f'솎은숲_{PC}.npz',B)
