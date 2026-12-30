exec(open('검토/공.py',encoding='utf8').read())
from collections import Counter
KS=lambda i:io.REG.keys[int(i)]
# 없앤 사람 손/나무 블록
for n in SITE:
    P,f,b,O,V,A,l=싣기(n,12,12,12); ch=V!=A; NA=names(A); NV=names(V)
    m=ch&(np.isin(NA,['candle','oak_wood','oak_leaves','cobblestone','mossy_cobblestone','cut_copper','moss_carpet'])|np.char.endswith(NA,'_log')); 
    for q in np.unique(NA[m]):
        p=np.argwhere(m&(NA==q)); print(n,'없앤',q,len(p),[(int(x)+O[0],int(y)+O[1],int(z)+O[2],KS(V[y,z,x])[:40]) for y,z,x in p[:10]])
    # 엔티티
    import struct
    ER=AR.parent/'entities'; T=[]
    for cx in range(b[0]>>4,(b[1]>>4)+1):
        for cz in range(b[4]>>4,(b[5]>>4)+1):
            p=ER/f'r.{cx>>5}.{cz>>5}.mca'
            if not p.exists() or p.stat().st_size<8192: continue
            pl=io.payload(p.read_bytes(),(cx&31)+(cz&31)*32)
            if not pl: continue
            r=io.parse(pl)[1]
            for g in (r['Entities'][1][1] or []):
                pos=[struct.unpack('>d',q)[0] if isinstance(q,(bytes,bytearray)) else q for q in g['Pos'][1][1]]; T.append((g['id'][1],[round(v,1) for v in pos]))
    print(n,'엔티티',len(T),T[:12])
