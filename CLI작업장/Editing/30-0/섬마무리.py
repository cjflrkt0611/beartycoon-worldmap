"""섬: 묻힌 짐승 올리기, 서쪽 끝 물 8칸, 목록 밖 변경 합쳐 세기. 섬마무리.py"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import json,struct,shutil,collections
G_=mod('G',WS/'Source/15-1_고침.py'); assert not G_.game_on(); AR=Path(L.AR); bk=WS/'백업/15-1/30-3_섬_녹슨_전/entities'; bk.mkdir(exist_ok=True)
for rx,rz in((6,8),(6,9),(7,9),(5,8),(7,10),(6,10)):
    f=AR.parent/'entities'/f'r.{rx}.{rz}.mca'
    if not f.exists() or f.stat().st_size<8192: continue
    raw=f.read_bytes(); P={}
    for i in range(1024):
        p=io.payload(raw,i)
        if p is None: continue
        nm,R=io.parse(p); ch=False
        for g in(R['Entities'][1][1] if 'Entities' in R else []):
            pos=g['Pos'][1][1]; x,y,z=[struct.unpack('>d',c)[0] for c in pos]; X,Y,Z=int(np.floor(x)),int(np.floor(y+.01)),int(np.floor(z)); v=C.load_box(AR,X,X+1,Z,Z+1,Y,Y+40)[:,0,0]; n=[io.REG.names[k] for k in v.tolist()]; fr=[k in('air','snow') or C.PLANT(k) for k in n]
            if fr[0] or g['id'][1].endswith('marker') or n[0]=='water': continue
            k=0
            while not(fr[k] and fr[k+1]): k+=1
            if k and k<30 and n[0] in('dirt','stone','grass_block','coarse_dirt'): pos[1]=struct.pack('>d',Y+k+.2); ch=True; print(g['id'][1],X,Y,'→',Y+k,Z)
        if ch: P[i]=io.serialize(nm,R)
    if P: shutil.copy2(f,bk/f.name); G_.lock('30-3',True); io.write_region(f,raw,P); G_.lock('30-3',False)
A={}
for t in('녹슨','물방울','베른','꽃바람'):
    d=np.load(f'합_{t}.npz'); 
    for r in {(a,b) for a,b in zip((d['c'][:,0]>>9).tolist(),(d['c'][:,2]>>9).tolist())}: q=(d['c'][:,0]>>9==r[0])&(d['c'][:,2]>>9==r[1]); A.setdefault(r,[]).append((t,d['c'][q]))
out=0
for (rx,rz),l in A.items():
    b0=WS/f'백업/15-1/30-3_섬_{l[0][0]}_전/region'; b0=b0 if b0.exists() else b0.parent; V0=C.load_box(b0,rx*512,rx*512+512,rz*512,rz*512+512,-64,120); V1=C.load_box(AR,rx*512,rx*512+512,rz*512,rz*512+512,-64,120); d=V0!=V1
    for t,c in l: d[c[:,1]+64,c[:,2]&511,c[:,0]&511]=0
    out+=int(d.sum())
print('네 섬 목록을 합쳐도 밖인 칸',out)
c=[];b=[];a=[];K={}
if (AR/'r.-1.9.mca').exists() or (AR/'r.-1.8.mca').exists():
    for r in(8,9):
        V=C.load_box(AR,0,2,r*512,r*512+512,-17,120); T=C.tables(); W=C.load_box(AR,-2,0,r*512,r*512+512,-17,120) if (AR/f'r.-1.{r}.mca').exists() else None; T=C.tables(); f=np.isin(np.array(io.REG.names),['water','lava'])[V]
        for y,z,x in np.argwhere(f): c.append((x,y-17,z+r*512)); b.append(K.setdefault(io.REG.keys[V[y,z,x]],len(K))); a.append(K.setdefault('minecraft:air',len(K)))
        if W is not None:
            for y,z in np.argwhere(T['fluid'][W[:,:,1]]&f[:,:,0]): c.append((-1,y-17,z+r*512)); b.append(K.setdefault(io.REG.keys[W[y,z,1]],len(K))); a.append(K.setdefault('minecraft:stone',len(K)))
print('서끝',len(c),c[:12]); np.savez_compressed('합_서끝.npz',c=np.array(c,np.int32),b=np.array(b,np.int32),a=np.array(a,np.int32),keys=np.array(list(K)))
