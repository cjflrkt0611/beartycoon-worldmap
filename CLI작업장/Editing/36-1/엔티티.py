"""엔티티.py <이름> <항목> plan|write : 목록에서 새로 놓은 블록의 빈 블록 엔티티를 더하고, 없앤 블록의 옛 엔티티를 지움"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import numpy as np
G_=mod('G',WS/'Source/15-1_고침.py'); nm,TAG,mode=sys.argv[1:4]; d=np.load(f'합_{nm}.npz'); K=[k.split('[')[0].split(':')[-1] for k in d['keys']]; be=np.array([k in G_.BEID for k in K]); c,b,a=d['c'],d['b'],d['a']; q=be[a]|be[b]; by={}
for (x,y,z),i in zip(c[q].tolist(),a[q].tolist()): by.setdefault((x>>9,z>>9),{}).setdefault(((z&511)>>4)*32+((x&511)>>4),[]).append((x,y,z,K[i]))
if mode=='write' and G_.game_on(): sys.exit('게임이 켜져 있음')
new=old=rm=0
for (rx,rz),ch in by.items():
    f=Path(L.AR)/f'r.{rx}.{rz}.mca'; raw=f.read_bytes(); Pp={}
    for i,l in ch.items():
        k,r=io.parse(io.payload(raw,i)); v=io.chunk_volume(r); arr=list(r['block_entities'][1][1]) if 'block_entities' in r else []; pos=lambda g:tuple(io.gint(g,t) for t in 'xyz'); want={(x,y,z):n for x,y,z,n in l}; keep=[]
        for g in arr:
            p=pos(g)
            if p in want and want[p] not in G_.BEID: rm+=1; continue
            keep.append(g)
        have={pos(g) for g in keep}
        for p,n in want.items():
            if n not in G_.BEID: continue
            x,y,z=p; assert mode=='plan' or io.REG.names[v[y+64,z&15,x&15]]==n,(p,n,io.REG.names[v[y+64,z&15,x&15]])
            if p in have: old+=1
            else: keep.append(G_.be_new({'후':n,'x':x,'y':y,'z':z})); new+=1
        r['block_entities']=(9,(10,keep)); Pp[i]=io.serialize(k,r)
    if mode=='write' and Pp: G_.lock(TAG,True); io.write_region(f,raw,Pp); G_.lock(TAG,False)
print('엔티티',nm,mode,'더함',new,'이미',old,'지움',rm)
