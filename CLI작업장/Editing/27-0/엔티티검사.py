import sys; sys.path.insert(0,'../26-0'); from 공통 import *; G_=mod('G',WS/'Source/15-1_고침.py'); bad=[]; n=0; miss=[]
for c in (6,7):
    raw=(Path(L.AR)/f'r.9.{c}.mca').read_bytes()
    for i in range(1024):
        X=(9*32+i%32)*16; Z=(c*32+i//32)*16
        if not(4968-176<=X<=4968+171 and 3493-176<=Z<=3493+171): continue
        nm,r=io.parse(io.payload(raw,i)); v=io.chunk_volume(r); et,arr=r['block_entities'][1] if 'block_entities' in r else (10,[]); S=set()
        for g in arr:
            x,y,z=(io.gint(g,k) for k in 'xyz'); S.add((x,y,z)); b=io.REG.names[v[y+64,z&15,x&15]]; n+=1
            if b not in G_.BEID and not b.endswith(('_sign','_banner','_bed','_head','skull')): bad.append((b,x,y,z))
        for a,e,q in np.argwhere(np.isin(np.array(io.REG.names)[v],['decorated_pot','campfire','soul_campfire','chest'])):
            if (X+q,a-64,Z+e) not in S: miss.append((int(X+q),int(a-64),int(Z+e)))
print('블록 엔티티',n,'블록과 안 맞음',bad[:5],'빠짐',len(miss),miss[:5])
