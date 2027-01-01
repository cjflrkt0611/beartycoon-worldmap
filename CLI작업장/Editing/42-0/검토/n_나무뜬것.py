"""나무(반쯤 잘린 나무·줄기 없는 잎·밑 끊긴 줄기), 뜬 덩이, 지은 재질 변화, 못 원형도"""
from 읽기 import *
from collections import Counter
from scipy import ndimage as ND
S3=np.ones((3,3,3)); NAT=set('stone andesite diorite granite tuff deepslate dirt grass_block coarse_dirt gravel moss_block rooted_dirt podzol mud clay sand calcite snow snow_block powder_snow ice packed_ice basalt smooth_basalt blackstone sulfur cinnabar bedrock magma_block water lava'.split())
for k in sys.argv[1:]:
    p=P(k); ch=p.N!=p.V; z,x=np.nonzero(ch.any(0)); a,b,c,d=max(0,z.min()-14),z.max()+15,max(0,x.min()-14),x.max()+15; V=p.V[:,a:b,c:d]; N=p.N[:,a:b,c:d]; ch=V!=N; O=(c+p.O[0],p.O[1],a+p.O[2]); at=lambda q:(int(q[2])+O[0],int(q[0])+O[1],int(q[1])+O[2])
    lf=p.T(lambda n,q:n.endswith('_leaves')); lg=p.T(lambda n,q:n.endswith(('_log','_wood','_stem'))); fen=p.T(lambda n,q:n.endswith('_fence')); air=p.T(lambda n,q:n in AIR); pas=p.T(lambda n,q:n in AIR or PL(n) or WT(n,q) or n=='lava'); tr=lf|lg|fen
    sol=~pas&~tr
    print('==',k)
    # 줄기 없는 잎: 잎에서 6칸 안(택시) 줄기 없음 → 퍼시스턴트 아니면 사라짐
    for t,A in(('전',V),('후',N)):
        dist=ND.distance_transform_cdt(~lg[A],'taxicab'); far=lf[A]&(dist>6)&ND.binary_dilation(ch,S3); l,n=ND.label(tr[A],S3); hl=np.zeros(n+1,bool); hl[np.unique(l[lg[A]])]=1; near=np.unique(l[ND.binary_dilation(ch,S3)&tr[A]]); sz=np.bincount(l.ravel(),minlength=n+1)
        nolog=[i for i in near if i and not hl[i]]; gd=np.zeros(n+1,bool); u=np.zeros_like(ch); u[1:]=lg[A][1:]&sol[A][:-1]; gd[np.unique(l[u])]=1; fl=[i for i in near if i and hl[i] and not gd[i]]; ob=ND.find_objects(l)
        print(' ',t,'줄기에서 6칸 넘는 잎',int(far.sum()),'| 줄기 없는 잎 덩이',len(nolog),[(int(sz[i]),at([s.start for s in ob[i-1]])) for i in nolog][:6],'| 땅에 안 닿은 줄기 덩이',len(fl),[(int(sz[i]),at([s.start for s in ob[i-1]])) for i in fl][:6])
    # 반쯤 잘린 나무: 전에 있던 나무 덩이에서 잎·줄기가 일부만 사라짐
    l,n=ND.label(tr[V],S3); gone=tr[V]&~tr[N]; sz=np.bincount(l.ravel(),minlength=n+1); g_=np.bincount(l[gone],minlength=n+1); ob=ND.find_objects(l); part=[(int(sz[i]),int(g_[i]),at([(s.start+s.stop)//2 for s in ob[i-1]])) for i in np.nonzero(g_)[0] if i and g_[i]<sz[i]*.97]; print('  일부만 사라진 나무 덩이(크기, 사라짐, 가운데)',len(part),sorted(part,key=lambda v:-v[1])[:10])
    # 잎 절단면: 사라진 잎 곁 남은 잎이 곧은 면으로 6×6↑
    # 뜬 덩이
    def fl_(A):
        m=~pas[A]; l,n=ND.label(m,S3); s=np.bincount(l.ravel(),minlength=n+1); e=np.unique(np.r_[l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]); s[e]=0; s[0]=0; return l,s
    l,s=fl_(N); q=[i for i in np.nonzero(s)[0]]; ob=ND.find_objects(l); print('  뜬 덩이(후)',[(int(s[i]),at([o.start for o in ob[i-1]]),Counter(p.nm[N[ob[i-1]][l[ob[i-1]]==i]].tolist()).most_common(2),'새로' if ch[ob[i-1]][l[ob[i-1]]==i].any() else '원래') for i in q][:12])
    # 옆 여섯 면만 이어짐으로 본 바위(나무 제외) 뜬 덩이
    for t,A in(('전',V),('후',N)):
        m=sol[A]; l,n=ND.label(m); s=np.bincount(l.ravel(),minlength=n+1); e=np.unique(np.r_[l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]); s[e]=0; s[0]=0; near=set(np.unique(l[ND.binary_dilation(ch)&m]).tolist()); ob=ND.find_objects(l); q=[i for i in np.nonzero(s)[0] if i in near]; print('  면으로 안 이어진 땅 덩이',t,len(q),[(int(s[i]),at([o.start for o in ob[i-1]]),Counter(p.nm[A[ob[i-1]][l[ob[i-1]]==i]].tolist()).most_common(1)[0][0]) for i in sorted(q,key=lambda i:-s[i])][:10])
    # 처마(밑 빈 땅 칸)
    h=lambda A:(sol[A][1:]&(pas[A]&~p.T(WT)[A])[:-1]&ND.binary_dilation(ch)[1:]); hv,hn=h(V),h(N); print('  밑이 빈 땅 칸 전→후',int(hv.sum()),int(hn.sum()),'새로',int((hn&~hv).sum()),[at((q[0]+1,q[1],q[2])) for q in np.argwhere(hn&~hv)[:6]])
    nn=p.nm; b_=~np.array([n in NAT or n in AIR or PL(n) or n.endswith(('_ore','_leaves','_log','_wood','_stem','_fence')) for n in nn]); m=b_[V]&ch; print('  자연 아닌 재질 바뀜',int(m.sum()),[(str(nn[V[tuple(q)]]),at(q),'→',str(nn[N[tuple(q)]])) for q in np.argwhere(m)][:20])
    allb=b_[V]; B2=allb.any(0); D=ND.distance_transform_edt(~ch.any(0)); q=np.argwhere(B2&(D<=12)&(D>0)); c2=Counter();
    for zz,xx in q: c2.update(nn[V[:,zz,xx]][b_[V[:,zz,xx]]].tolist())
    print('  바뀐 열 12칸 안의 지은 재질',c2.most_common(8),'가장 가까움',round(float(D[B2&(D>0)].min()),1) if (B2&(D>0)).any() else None)
