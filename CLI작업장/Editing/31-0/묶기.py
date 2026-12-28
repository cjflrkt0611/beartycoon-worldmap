"""지울 칸 모두 묶기 → 합_뜬것.npz (22-7_배열쓰기 꼴). 정본은 읽기만"""
import sys,glob,collections; sys.path.insert(0,'../26-0'); from 공통 import *; from 뜬것보기 import grp; S=np.ones((3,3,3),bool)
d=np.load('_숲후.npz'); o=d['o']; V=ids(d['keys'])[d['v0']]; k=np.unpackbits(d['k'])[:V.size].reshape(V.shape).astype(bool); N=np.array(io.REG.names); T=C.tables(); n=len(N); ends=lambda *e:np.array([a.endswith(e) for a in N])
wd,lf=ends('_log','_wood'),ends('_leaves')
# 잎 잃은 줄기 하나와 거기 달린 잎
l,_=ndi.label(wd[V[:75]],S); q=l[4-(-30)-8:4-(-30)+4,2784-o[2]:2790-o[2],762-o[0]:768-o[0]]; j=np.bincount(q[q>0]).argmax(); m=l==j; k[:75]|=m; near=ndi.binary_dilation(m,S,iterations=4)&lf[V[:75]]; k[:75]|=near; print('잎 잃은 줄기',int(m.sum()),'달린 잎',int(near.sum()))
P={}
for y,z,x in np.argwhere(k): P[(int(x+o[0]),int(y+o[1]),int(z+o[2]))]=1
cn=collections.Counter()
for f in glob.glob('뜬_*.npz'):
    d_=np.load(f); nm=np.array([s.split(':')[1].split('[')[0] for s in d_['keys']]); c,v,l_=d_['c'],d_['v'],d_['k']
    if not len(l_): continue
    s=np.flatnonzero(np.r_[True,l_[1:]!=l_[:-1]]); e=np.r_[s[1:],len(l_)]
    for a,b in zip(s,e):
        w=collections.Counter(nm[v[a:b]].tolist()); g=collections.Counter(); [g.update({grp(q):t}) for q,t in w.items()]; x0,y0,z0=c[a:b].min(0)
        if x0>=6000 or 'mangrove_log' in w or w['dark_oak_planks']>50 or w['spruce_stairs']>5 or b-a>700: continue
        if g['그밖']>0 and f[2:-4] not in('1_5','2_5','1_6','2_6'): continue
        cn[f[2:-4]]+=b-a; [P.setdefault(tuple(q),1) for q in c[a:b].tolist()]
print('전체 찾기에서',dict(cn))
z=collections.Counter()
for f in glob.glob('남_*.npz'):
    d_=np.load(f)
    if '풀' not in d_: continue
    for q,w in zip(d_['풀'],d_['풀v']):
        if w in('leaf_litter','fern','short_grass'): P[(int(q[2]),int(q[0]),int(q[1]))]=1; z[str(w)]+=1
    for w in('덩굴','매달'):
        for q in d_[w]:
            if q[2]<6000: P[(int(q[2]),int(q[0]),int(q[1]))]=1; z[w]+=1
print('받침 없는 것',dict(z))
AIR=int(np.flatnonzero(N=='air')[0]); T=C.tables(); n=len(io.REG.names); N=np.array(io.REG.names); so=~(T['air'][:n]|T['fluid'][:n]|T['plant'][:n])&~np.isin(N,['vine','snow','moss_carpet','leaf_litter'])
def left(P):   # 지운 뒤 숲 상자에 남는 뜬 칸
    V2=V.copy(); q=np.array(list(P))-o; h=np.all((q>=0)&(q<[V.shape[2],V.shape[0],V.shape[1]]),1); q=q[h]; V2[q[:,1],q[:,2],q[:,0]]=AIR; l,m=ndi.label(so[V2],S); an=np.zeros(m+1,bool); an[0]=1
    for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    q=~an[l]; print('남는 뜬 칸',int(q.sum())); return V2,q
for _ in range(4):
    V2,q=left(P)
    if not q.any(): break
    for y,z,x in np.argwhere(q): P[(int(x+o[0]),int(y+o[1]),int(z+o[2]))]=1
c=np.array(sorted(P,key=lambda q:(q[0]>>9,q[2]>>9)),np.int32); K={}; b=np.zeros(len(c),np.int32); kk=lambda s:K.setdefault(s,len(K)); a=np.full(len(c),kk('minecraft:air'))
rg=(c[:,0]>>4)*100000+(c[:,2]>>4)
for r in np.unique(rg):
    i=np.flatnonzero(rg==r); X,Z=int(c[i[0],0])>>4<<4,int(c[i[0],2])>>4<<4; W=C.load_box(Path(L.AR),X,X+16,Z,Z+16,-64,320)[c[i,1]+64,c[i,2]-Z,c[i,0]-X]; b[i]=[kk(io.REG.keys[w]) for w in W]
    wl=[io.REG.props[w].get('waterlogged')=='true' for w in W]; 
    if any(wl): a[i[np.array(wl)]]=kk('minecraft:water[level=0]')
ok=b!=a; c,b,a=c[ok],b[ok],a[ok]; np.savez_compressed('합_뜬것.npz',c=c,b=b,a=a,keys=np.array(list(K))); nm=np.array([s.split(':')[1].split('[')[0] for s in K]); g=collections.Counter(grp(q) for q in nm[b]); print('지울 칸',len(c),dict(g),'리전',sorted({(int(x)>>9,int(z)>>9) for x,_,z in c})); print(collections.Counter(nm[b].tolist()).most_common(40))
u=np.unique(V2,return_inverse=True); np.savez_compressed('숲_깨끗.npz',v=u[1].reshape(V2.shape).astype(np.uint16),keys=np.array([io.REG.keys[i] for i in u[0]]),o=o)
