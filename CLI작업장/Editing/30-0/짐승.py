"""새 땅에 묻히거나 공중에 뜬 짐승을 땅 위로. 짐승.py [write]"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import struct,shutil
G_=mod('G',WS/'Source/15-1_고침.py'); assert not G_.game_on(); AR=Path(L.AR); wr='write' in sys.argv; bk=WS/'백업/15-1/30-6_짐승_전/entities'; bk.mkdir(parents=True,exist_ok=True); SK=('marker','item_display','block_display','text_display','interaction','armor_stand','item_frame','painting','end_crystal','boat','raft','minecart','bat','bee','parrot','phantom','ghast','allay','vex')
for rx,rz in [(a,b) for a in(2,3,4) for b in(8,9)]+[(a,b) for a in(5,6,7) for b in(8,9,10)]+[(a,b) for a in range(6,11) for b in(0,1,2)]:
    f=AR.parent/'entities'/f'r.{rx}.{rz}.mca'
    if not f.exists() or f.stat().st_size<8192: continue
    raw=f.read_bytes(); P={}
    for i in range(1024):
        p=io.payload(raw,i)
        if p is None: continue
        nm,R=io.parse(p); ch=False
        for g in(R['Entities'][1][1] if 'Entities' in R else []):
            if any(s in g['id'][1] for s in SK): continue
            pos=g['Pos'][1][1]; x,y,z=[struct.unpack('>d',c)[0] for c in pos]; X,Y,Z=int(np.floor(x)),int(np.floor(y+.01)),int(np.floor(z)); v=C.load_box(AR,X,X+1,Z,Z+1,-64,200)[:,0,0]; n=[io.REG.names[k] for k in v.tolist()]; fr=[k in('air','snow') or C.PLANT(k) for k in n]; o=Y+64
            if not fr[o] and n[o] in('dirt','stone','grass_block','coarse_dirt','sand','gravel','snow_block','packed_ice','red_terracotta','terracotta','mud'):
                k=o
                while not(fr[k] and fr[k+1]): k+=1
                pos[1]=struct.pack('>d',k-64+.2); ch=True; print('묻힘',g['id'][1],X,Y,'→',k-64,Z)
            elif fr[o] and all(fr[o-j] for j in(1,2,3,4)): print('뜸',g['id'][1],X,Y,Z)
        if ch: P[i]=io.serialize(nm,R)
    if P and wr: shutil.copy2(f,bk/f.name); G_.lock('30-6',True); io.write_region(f,raw,P); G_.lock('30-6',False)
