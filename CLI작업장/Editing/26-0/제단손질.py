"""독립 검토 지적만 고침: 제단4 → 제단5. 구멍 메움, 묻힌 벽감, 둔덕 두 칸 턱, 돌 밑 잔디, 모서리로만 이어진 조각. 돌 마당 위 기둥은 그대로."""
from 공통 import *; import 넓은제단설계 as D
V=load('제단4')[0]; V4=V.copy(); V0=snap('신전'); x0,x1,z0,z1,y0,y1=BOX['신전']; T=C.tables(); rng=np.random.default_rng(55)
AIR,GR,DI=R('air'),R('grass_block',snowy='false'),R('dirt'); NM=np.array(io.REG.names+['?']); zz,xx=np.mgrid[z0:z1,x0:x1]; dx,dz=xx-D.CX,zz-D.CZ; ch=ndi.binary_dilation((V!=V0).any(0)); court=np.maximum(abs(dx),abs(dz))<=54
soil=np.isin(NM,['grass_block','moss_block','dirt','coarse_dirt','podzol','rooted_dirt']); N4=np.array([[0,1,0],[1,0,1],[0,1,0]],bool); solid=lambda W:~(T['air'][W]|T['plant'][W]|T['fluid'][W])
wet=(T['fluid'][V]&(V!=V0)).any(0); wet=ndi.binary_dilation(wet,iterations=1); way=(abs(dx)<=12)|(abs(dz)<=8)
zone=ch&~court&~wet&~way; gg=lambda: ground(V)
def put(z,x,g,t):
    """열의 땅 윗면을 g→t(배열 층)로. 흙이면 풀, 바위면 둘레 바위"""
    top=V[g,z,x]; up=[V[g+1,z,x]] if T['plant'][V[g+1,z,x]] and not T['air'][V[g+1,z,x]] else []; nb=[V[t,z+a,x+b] for a,b in ((0,1),(0,-1),(1,0),(-1,0)) if t<V.shape[0]]
    grass=any(NM[k]=='grass_block' for k in nb) or (soil[top] and t<g); 
    for y in range(min(g,t),max(g,t)+4):
        if y>t and (y<=g or (T['plant'][V[y,z,x]])): V[y,z,x]=AIR
    for y in range(g if t>g else t-1,t): V[y,z,x]=DI if grass else R('stone') if soil[V[y,z,x]] or T['air'][V[y,z,x]] or T['plant'][V[y,z,x]] else V[y,z,x]
    V[t,z,x]=GR if grass else next((k for k in nb if not (T['air'][k] or T['plant'][k]) and NM[k] in ('stone','andesite','cobblestone','mossy_cobblestone','tuff')),R('andesite'))
    if grass and up and NM[up[0]] not in ('vine',): V[t+1,z,x]=up[0]
    elif grass and rng.random()<.4: V[t+1,z,x]=R('short_grass')
def pits():
    g=gg(); m=g.astype(int); f=np.where(zone,999,m)
    for _ in range(400):
        n=np.maximum(m,np.minimum(f,ndi.minimum_filter(f,footprint=N4|np.eye(3,dtype=bool)&np.array([[0,0,0],[0,1,0],[0,0,0]],bool),mode='nearest')))
        if (n==f).all(): break
        f=n
    lb,k=ndi.label((f>m)&zone); c=0
    for i in range(1,k+1):
        q=np.argwhere(lb==i)
        if len(q)>8: print('  큰 웅덩이 그대로',len(q),(q.mean(0)+[z0,x0]).round().tolist()); continue
        for z,x in q: put(z,x,m[z,x],f[z,x]); c+=1
    return c
print('메운 구멍',pits())
n=0
for _ in range(8):                                  # 둔덕 두 칸 턱 낮춤, 홀로 솟은 칸 깎음
    g=gg(); gr=soil[V[g,np.arange(g.shape[0])[:,None],np.arange(g.shape[1])]]&zone; big=np.where(gr|(~zone&(V[D.B-y0]==GR)),g,999); lo=ndi.minimum_filter(big,footprint=N4); hi=ndi.maximum_filter(np.where(gr,g,-9),footprint=N4); al=ndi.maximum_filter(g,footprint=N4); lift=g-lo
    q=np.argwhere(gr&((lift>=2)&(lift<6)|(g>al)&(g>D.B-y0)))
    if not len(q): break
    for z,x in q: t=lo[z,x]+1 if lift[z,x]>=2 else al[z,x]; put(z,x,g[z,x],t); n+=1
print('낮춘 둔덕 칸',n,'다시 메운 구멍',pits())
# 묻힌 벽감: 앞 9칸 가운데 넷 이상 막혔으면 벽으로 메우고 랜턴은 가까운 빈 벽감으로
R_,lo=54,D.TOP[-2]; at=lambda d,u,v,y:(lambda p:(y+D.B-y0,p[1]+D.CZ-z0,p[0]+D.CX-x0))(D.P(d,u,v)); keep=[];lamp=[]; LN=R('lantern',hanging='false',waterlogged='false')
for d in D.DIRS:
    for v0 in range(-36,37,6):
        if abs(v0)<12 or (d=='남' and 10<v0<22): continue
        bl=sum(bool(solid(V[at(d,R_+1,v0+q,lo+y)])) for q in (-1,0,1) for y in (2,3,4)); hl=NM[V[at(d,R_,v0,lo+2)]]=='lantern'
        if bl>=4:
            for q in (-1,0,1):
                for y in (2,3,4): V[at(d,R_,v0+q,lo+y)]=R(('stone_bricks','andesite','mossy_stone_bricks','polished_andesite')[rng.integers(4)])
            print('  벽감 메움',d,v0,'막힌 칸',bl,'랜턴' if hl else ''); lamp+=[(d,v0)] if hl else []
        else: keep.append((d,v0,hl))
for d,v in lamp:
    c=[k for k in keep if k[0]==d and not k[2]]
    if c: k=min(c,key=lambda k:abs(k[1]-v)); V[at(d,R_,k[1],lo+2)]=LN; keep[keep.index(k)]=(k[0],k[1],True); print('  랜턴 옮김',d,v,'→',k[1])
# 모서리로만 이어진 조각
s=solid(V); lb,k=ndi.label(s); sz=np.bincount(lb.ravel()); d_=(V!=V0); c=0
for i in np.unique(lb[d_&s]):
    if sz[i]<=8: V[lb==i]=AIR; c+=int(sz[i])
print('뗀 조각 칸',c)
cov=(V==GR); cov[:-1]&=s[1:]; cov&=(V!=V0).any(0)[None]; cov[-1]=False; V[cov]=DI; print('돌 밑 잔디→흙',int(cov.sum()))
# 받침 잃은 덩굴·풀
for _ in range(3):
    pl=T['plant'][V]&~T['air'][V]&(V!=V0); vn=NM[V]=='vine'; bad=pl&~vn; bad[1:]&=~soil[V[:-1]]; V[bad]=AIR; e=0
    for y,z,x in np.argwhere(vn&d_):
        pr=io.REG.props[V[y,z,x]]; ok=any(pr.get(f)=='true' and (solid(V[y,z+a,x+b]) or V[y+1,z,x]==V[y,z,x]) for f,(a,b) in {'east':(0,1),'west':(0,-1),'south':(1,0),'north':(-1,0)}.items())
        if not ok: V[y,z,x]=AIR; e+=1
    print('받침 없는 풀',int(bad.sum()),'덩굴',e)
df=V!=V4; y,z,x=np.nonzero(df); print('제단4와 다른 칸',len(y)); inn=df&court[None]; Y=np.nonzero(inn)[0]; print('돌 마당 위(Y205↑) 바뀐 칸',int(inn[205-y0:].sum()),[(int(c+x0),int(a+y0),int(b+z0)) for a,b,c in np.argwhere(inn) if a+y0>=205][:20])
u,i=np.unique(V,return_inverse=True); np.savez_compressed(ED/'새_제단5.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u]))
