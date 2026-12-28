"""29-6 통·모닥불·항아리 자리에 빈 블록 엔티티를 더함(블록은 안 바꿈). 엔티티.py plan|write"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import shutil,json
E2=Path(__file__).resolve().parent; G_=mod('G',WS/'Source/15-1_고침.py'); TAG='29-6_네곳엔티티'; mode=sys.argv[1]; Qs=[]
import numpy as np
for t in('황혼','사막','바람'):
    d=np.load(E2/f'합_{t}.npz'); nm=np.array([str(k).split('[')[0].split(':')[-1] for k in d['keys']]); a=nm[d['a']]; m=np.isin(a,['barrel','campfire','decorated_pot','lectern','chest','smoker','furnace','blast_furnace','chiseled_bookshelf','soul_campfire']); Qs+=[(int(c[0]),int(c[1]),int(c[2]),str(n)) for c,n in zip(d['c'][m],a[m])]
import collections; print(collections.Counter(q[3] for q in Qs)); assert all(G_.be_new({'후':q[3],'x':0,'y':0,'z':0}) for q in Qs)
if mode=='write' and G_.game_on(): sys.exit('게임이 켜져 있음')
by={}
for x,y,z,n in Qs: by.setdefault((x>>9,z>>9),{}).setdefault(((z&511)>>4)*32+((x&511)>>4),[]).append((x,y,z,n))
new=old=bad=0
for (a,c),ch in by.items():
    f=Path(L.AR)/f'r.{a}.{c}.mca'; raw=f.read_bytes(); Pp={}
    for i,l in ch.items():
        nm,r=io.parse(io.payload(raw,i)); v=io.chunk_volume(r); et,arr=r['block_entities'][1] if 'block_entities' in r else (10,[]); arr=list(arr); have={(io.gint(g,'x'),io.gint(g,'y'),io.gint(g,'z')) for g in arr}
        for x,y,z,n in l:
            assert io.REG.names[v[y+64,z&15,x&15]]==n,(x,y,z,n)
            if (x,y,z) in have: old+=1
            else: arr.append(G_.be_new({'후':n,'x':x,'y':y,'z':z})); new+=1
        r['block_entities']=(9,(10,arr)); Pp[i]=io.serialize(nm,r)
    if mode=='write':
        bk=WS/f'백업/15-1/{TAG}_전/region'; bk.mkdir(parents=True,exist_ok=True); (bk/f.name).exists() or shutil.copy2(f,bk); G_.lock(TAG,True)
        try: io.write_region(f,raw,Pp)
        finally: G_.lock(TAG,False)
        r2=f.read_bytes(); bad+=sum(io.payload(raw,i)!=io.payload(r2,i) for i in range(1024) if i not in Pp)+sum(not (io.chunk_volume(io.parse(io.payload(raw,i))[1])==io.chunk_volume(io.parse(io.payload(r2,i))[1])).all() for i in Pp)
print(mode,'더함',new,'이미 있음',old,'어긋난 청크',bad)
