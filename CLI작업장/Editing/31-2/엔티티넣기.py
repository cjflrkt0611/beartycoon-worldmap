"""엔_<이름>.json 의 상자·종·모닥불에 빈 블록 엔티티. 엔티티넣기.py <이름> <항목> plan|write"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import shutil,json
G_=mod('G',WS/'Source/15-1_고침.py'); nm,TAG,mode=sys.argv[1:4]; Q=[q[:4] for q in json.load(open(f'엔_{nm}.json'))]; by={}
for n,x,y,z in Q: by.setdefault((x>>9,z>>9),{}).setdefault(((z&511)>>4)*32+((x&511)>>4),[]).append((x,y,z,n))
if mode=='write' and G_.game_on(): sys.exit('게임이 켜져 있음')
new=old=0
for (a,c),ch in by.items():
    f=Path(L.AR)/f'r.{a}.{c}.mca'; raw=f.read_bytes(); Pp={}
    for i,l in ch.items():
        k,r=io.parse(io.payload(raw,i)); v=io.chunk_volume(r); arr=list(r['block_entities'][1][1]) if 'block_entities' in r else []; have={tuple(io.gint(g,q) for q in 'xyz') for g in arr}
        for x,y,z,n in l:
            assert io.REG.names[v[y+64,z&15,x&15]]==n,(x,y,z,n,io.REG.names[v[y+64,z&15,x&15]])
            if (x,y,z) in have: old+=1
            else: arr.append(G_.be_new({'후':n,'x':x,'y':y,'z':z})); new+=1
        r['block_entities']=(9,(10,arr)); Pp[i]=io.serialize(k,r)
    if mode=='write': G_.lock(TAG,True); io.write_region(f,raw,Pp); G_.lock(TAG,False)
print('엔티티',mode,'더함',new,'이미',old)
