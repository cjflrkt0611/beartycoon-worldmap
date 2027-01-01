from 읽기 import *
from collections import Counter
from scipy import ndimage as ND
NAT=set('stone andesite diorite granite tuff deepslate dirt grass_block coarse_dirt gravel moss_block rooted_dirt podzol mud clay sand calcite snow snow_block powder_snow ice packed_ice basalt smooth_basalt blackstone sulfur cinnabar bedrock magma_block water lava cobblestone mossy_cobblestone dirt_path bone_block dripstone_block'.split())
S3=np.ones((3,3,3))
for k in KEYS:
    p=P(k); ch=p.N!=p.V; c2=ch.any(0); nn=p.nm; b=~np.array([n in NAT or n in AIR or PL(n) or n.endswith(('_ore','_leaves','_log','_wood','_stem','_fence')) for n in nn])[p.V]; B2=b.any(0); D=ND.distance_transform_edt(~c2); l,n=ND.label(ND.binary_dilation(B2,np.ones((3,3)),iterations=3)); print('==',k)
    g,G=p.F['g'].astype(int),p.F['G'].astype(int)
    for i,o in enumerate(ND.find_objects(l)):
        m=(l[o]==i+1)&B2[o]; d=float(D[o][m].min())
        if d>25: continue
        vals=Counter(nn[p.V[(slice(None),)+o]][b[(slice(None),)+o]&(l[o]==i+1)[None]].tolist()).most_common(4); mm=np.zeros_like(c2); mm[o]=m; rim=ND.binary_dilation(mm,iterations=4)&~mm&c2; z,x=np.nonzero(mm)
        print('  지은 것',vals,'x',x.min()+p.O[0],x.max()+p.O[0],'z',z.min()+p.O[2],z.max()+p.O[2],'바뀐 열까지',round(d,1),'4칸 안 바뀐 땅 높이차',(int((G-g)[rim].min()),int((G-g)[rim].max())) if rim.any() else None)
    # 반쯤 잘린 나무(줄기별 잎)
    lf=p.T(lambda n,q:n.endswith('_leaves')); tk=p.T(lambda n,q:n.endswith(('_log','_wood','_stem','_fence'))); z,x=np.nonzero(c2); a,b_,c,d=max(0,z.min()-12),z.max()+13,max(0,x.min()-12),x.max()+13; V,N=p.V[:,a:b_,c:d],p.N[:,a:b_,c:d]
    if k in '12':  # 큰 자리는 높이를 줄임
        pass
    l,n=ND.label(tk[V],S3)
    if not n: continue
    dist,ix=ND.distance_transform_edt(l==0,return_indices=True); own=np.where((lf[V])&(dist<7),l[tuple(ix)],0); bef=np.bincount(own.ravel(),minlength=n+1); kept=np.bincount(own[lf[N]].ravel(),minlength=n+1); s0=np.bincount(l.ravel(),minlength=n+1); s1=np.bincount(l[tk[N]].ravel(),minlength=n+1); ob=ND.find_objects(l)
    bad=[(int(s0[i]),int(s1[i]),int(bef[i]),int(kept[i]),(ob[i-1][2].start+c+p.O[0],ob[i-1][0].start+p.O[1],ob[i-1][1].start+a+p.O[2])) for i in range(1,n+1) if s1[i]>3 and ((bef[i]>20 and kept[i]<.85*bef[i]) or s1[i]<.95*s0[i])]
    print('  줄기는 남고 잎 15%↑ 또는 줄기 5%↑ 잃은 나무 (줄기 전·후, 잎 전·후, 자리)',len(bad),sorted(bad,key=lambda v:v[3]/max(1,v[2]))[:8])
    # 땅·줄기에 기대지 않은 잎 덩이(뜬 잎), 새로 생긴 것
    def lone(A):
        t=(lf|tk)[A]; l,n=ND.label(t,S3); s=np.ones(n+1,bool); s[0]=0; solid=~p.T(lambda n,q:n in AIR or PL(n) or WT(n,q))[A]&~t; tch=t&ND.binary_dilation(solid); s[np.unique(l[tch])]=0; s[np.unique(l[tk[A]])]=0; return s[l]
    a0,a1=lone(V),lone(N); l1,n1=ND.label(a1&~a0|a1&ND.binary_dilation(V!=N),S3); print('  뜬 잎 덩이 새로',n1,[(int((l1==i).sum()),tuple(int(v) for v in np.argwhere(l1==i)[0][[2,0,1]]+np.array([c+p.O[0],p.O[1],a+p.O[2]]))) for i in range(1,min(n1,6)+1)])
    pr=[q.get('persistent') for n_,q in zip(nn,p.pr) if n_.endswith('_leaves')]; print('  잎 persistent',Counter(pr))
