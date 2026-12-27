from 공 import *
pl=io.payload((Path(L.AR)/'r.9.6.mca').read_bytes(),0)
AO=np.load(H/'_옛.npy'); NA=NM[AO]
# 저장된 빛
raws={k:(Path(L.AR)/f'r.9.{k}.mca').read_bytes() for k in(6,7)}
c=Counter(); be={}; ents=Counter()
for cx in range(4968-90>>4,(4968+90>>4)+1):
    for cz in range(3493-90>>4,(3493+96>>4)+1):
        r=io.parse(io.payload(raws[cz>>5],(cx&31)+(cz&31)*32))[1]
        secs=r['sections'][1][1] if 'sections' in r else []
        c[('isLightOn',r['isLightOn'][1] if 'isLightOn' in r else None,'BlockLight칸수',sum('BlockLight' in s for s in secs),'SkyLight',sum('SkyLight' in s for s in secs),'Heightmaps','Heightmaps' in r)]+=1
        for g in (r['block_entities'][1][1] if 'block_entities' in r else []): be[(io.gint(g,'x')-4968,io.gint(g,'y'),io.gint(g,'z')-3493)]=str(g['id'][1])
print('빛 상태',c.most_common(8))
need={'campfire','soul_campfire','decorated_pot','chest','trapped_chest','barrel','spawner','trial_spawner','skeleton_skull','brewing_stand','hopper','furnace','suspicious_sand','lectern','bell','chiseled_bookshelf','beacon','enchanting_table','ender_chest'}
nd={rel(p):str(N[tuple(p)]) for p in np.argwhere(np.isin(N,list(need))) if max(abs(p[1]-170),abs(p[2]-170))<=90}
print('필요',Counter(nd.values()),'빠짐',[(k,v) for k,v in nd.items() if k not in be][:10],'남은 유령',[(k,v) for k,v in be.items() if k not in nd and abs(k[0])<=90 and abs(k[2])<=90][:20]); print('상자',[k for k,v in nd.items() if 'chest' in v])
# 빛
EM={'lantern':15,'soul_lantern':10,'ochre_froglight':15,'pearlescent_froglight':15,'campfire':15,'soul_campfire':10,'amethyst_cluster':5,'glowstone':15,'sea_lantern':15,'torch':14,'wall_torch':14}
nn=[str(a) for a in NM]; thru=np.array([a in('air','water','lantern','soul_lantern','iron_chain','candle','campfire','soul_campfire','amethyst_cluster','lily_pad','decorated_pot','chest','cave_air') or a.endswith(('_slab','_stairs','_wall')) for a in nn]); 
sl=np.s_[58:170,70:275,70:271]; v=V[sl]; n=N[sl]; tr=thru[v]; Lg=np.zeros(v.shape,np.int8)
for k,e in EM.items(): Lg[n==k]=e
for p in np.argwhere(n=='candle'): pr=PR[v[tuple(p)]]; Lg[tuple(p)]=3*int(pr['candles']) if pr.get('lit')=='true' else 0
at=np.where(n=='water',1,0)
for l in range(15,1,-1):
    m=Lg==l; g=ndi.binary_dilation(m)&tr&(Lg<l-1); Lg[g]=l-1
full=np.array([not thru[i] for i in range(len(nn))]); topslab=np.array([a.endswith('_slab') and PR[i].get('type') in('top','double') or a.endswith('_stairs') and PR[i].get('half')=='top' for i,a in enumerate(nn)])
F=(full|topslab)[v]; em=n=='air'; sp=np.zeros_like(em); sp[1:-1]=F[:-2]&em[1:-1]&em[2:]
yy=np.arange(58,170)-64; r=np.maximum(abs(np.arange(70,275)-170)[:,None],abs(np.arange(70,271)-170)[None]); ins=np.stack([r<=half(q)-7 for q in yy])&(yy>=0)[:,None,None]
dk=sp&ins&(Lg==0); dkr=lambda p:(int(p[2]-100),int(p[0]-6),int(p[1]-100))
print('몹 설 자리',int((sp&ins).sum()),'빛0',int(dk.sum()),[dkr(p) for p in np.argwhere(dk)[:30]]); print('빛 분포',sorted(Counter(Lg[sp&ins].tolist()).items()))
la,k=ndi.label(sp&ins&(Lg<=2),np.ones((3,3,3))); print('빛 2 이하 자리',[(dkr(np.argwhere(la==i)[0]),int((la==i).sum())) for i in range(1,min(k,10)+1)])
# 물
for p in np.argwhere(N=='water'):
    x,y,z=rel(p)
    if max(abs(x),abs(z))>90: continue
    if PR[V[tuple(p)]].get('level')!='0': print('흐르는 물',(x,y,z))
    for a,b,e in((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
        q=(p[0]+a,p[1]+b,p[2]+e)
        if N[q] not in('water',) and not full[V[q]]: print('물 옆 빈칸',(x,y,z),rel(q),N[q])
wt=np.argwhere(N=='water'); wt=wt[(abs(wt[:,1]-170)<=90)&(abs(wt[:,2]-170)<=90)]; l,k=ndi.label(N=='water'); print('물 덩어리',[(int(i),rel(np.argwhere(l==i)[0]),rel(np.argwhere(l==i)[-1])) for i in np.unique(l[tuple(wt.T)])])
# 받침
bad=[]; hang_ok=lambda q: full[V[q]] or topslab[V[q]] or N[q] in('iron_chain',) or nn[V[q]].endswith(('_wall','_slab','_stairs'))
for p in np.argwhere(np.isin(N,['lantern','soul_lantern','iron_chain','candle','decorated_pot','campfire','soul_campfire','amethyst_cluster','lily_pad'])):
    x,y,z=rel(p); 
    if max(abs(x),abs(z))>90: continue
    t=str(N[tuple(p)]); up=(p[0]+1,p[1],p[2]); dn=(p[0]-1,p[1],p[2]); pr=PR[V[tuple(p)]]
    if t=='iron_chain' or (t.endswith('lantern') and pr['hanging']=='true'):
        if not hang_ok(up): bad.append((t,x,y,z,'위',str(N[up])))
    elif t=='lily_pad': 
        if N[dn]!='water': bad.append((t,x,y,z,'밑',str(N[dn])))
    elif not (full[V[dn]] or topslab[V[dn]] ): bad.append((t,x,y,z,'밑',str(N[dn])))
    if t=='iron_chain' and N[dn] not in('iron_chain','lantern','soul_lantern'): bad.append((t,x,y,z,'사슬 끝',str(N[dn])))
print('받침 문제',len(bad),bad[:30])
sd=~np.isin(N,['air','water','cave_air']); l,k=ndi.label(sd); b=np.bincount(l.ravel()); b[0]=0; big=b.argmax(); q=np.argwhere(sd&(l!=big)); q=[p for p in q if max(abs(p[1]-170),abs(p[2]-170))<=90 and p[0]>=60]; print('떠 있는 칸(면 이웃)',len(q),[(rel(p),str(N[tuple(p)])) for p in q[:20]])
