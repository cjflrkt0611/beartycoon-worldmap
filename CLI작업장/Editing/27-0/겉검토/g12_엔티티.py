from g2_그래프 import *
V=full(); O=full('겉_지금'); NM=np.array(io.REG.names+['?']); AR=Path(L.AR); ch=V!=O
NEED={'chest','decorated_pot','campfire','soul_campfire','barrel','sign','banner','beehive','furnace','hopper','lectern','skull'}
be={}
for n in('r.9.6.mca','r.9.7.mca','r.10.6.mca','r.10.7.mca'):
    raw=(AR/n).read_bytes(); X,Z=map(int,n.split('.')[1:3])
    for k in range(1024):
        cx,cz=X*32+k%32,Z*32+k//32
        if abs(cx*16-4968)>260 or abs(cz*16-3493)>260: continue
        p=io.payload(raw,k)
        if p is None: continue
        r=io.parse(p)[1]; e=r.get('block_entities')
        if not e or e[1][0]==0 and not e[1][1:]: continue
        for c in e[1][1]: be[tuple(io.gint(c,q) for q in'xyz')]=c['id'][1]
bad=[];tc=0
for (x,y,z),i in be.items():
    X,Zz=x-4968+250,z-3493+250
    if 0<=X<501 and 0<=Zz<501 and -64<=y<160:
        tc+=1; b=NM[V[y+64,Zz,X]]; s=str(i).split(':')[-1].strip("'b")
        if s not in b and b not in s: bad.append(((x,y,z),s,str(b)))
print('블록 자료',tc,'어긋남',len(bad),bad[:8]); q=np.argwhere(np.isin(NM[V],list(NEED))); miss=[(int(p[2])+4718,int(p[0])-64,int(p[1])+3243,str(NM[V[tuple(p)]])) for p in q if (int(p[2])+4718,int(p[0])-64,int(p[1])+3243) not in be]; print('자료 없는 상자류',len(miss),miss[:8])
D=AR.parent/'entities'
for n in('r.9.6.mca','r.9.7.mca','r.10.6.mca'):
    f=D/n
    if not f.exists() or f.stat().st_size<8192: print(n,'엔티티 파일 없음/빔'); continue
    raw=f.read_bytes(); c=Counter(); nb=[]
    for k in range(1024):
        p=io.payload(raw,k)
        if p is None: continue
        r=io.parse(p)[1]; e=r.get('Entities')
        if not e: continue
        for t in e[1][1]:
            P=[__import__('struct').unpack('>d',v)[0] if isinstance(v,bytes) else v for v in t['Pos'][1][1]]; x,y,z=[int(np.floor(v)) for v in P]; X,Zz=x-4968+250,z-3493+250
            if 75<=X<426 and 75<=Zz<426 and -64<=y<159:
                i=str(t['id'][1]); c[i]+=1; print('   ',i,(x,y,z),str(t.get('Item'))[:90]) if 'item' in i else None; inb=bool(ch[y+64,Zz,X]); 
                if inb or ch[max(0,y+62):y+67,Zz-1:Zz+2,X-1:X+2].any(): nb.append((i,(x,y,z),str(NM[V[y+64,Zz,X]])))
    print(n,dict(c),'바뀐 곳 옆 엔티티',nb[:10])
