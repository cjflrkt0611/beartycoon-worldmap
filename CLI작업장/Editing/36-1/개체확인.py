"""바뀔 범위 안의 개체·블록 엔티티와 데이터팩이 쓰는 좌표가 겹치는지(읽기만)"""
import re,glob; from 공용 import *
SV=AR.parent; print(AR); 
for n in ['광1','광3','광4','광5','광6','광7','광8','광9','광10']:
    d=np.load(f'합_{n}.npz'); c=d['c']; lo,hi=c.min(0),c.max(0); s=set(map(tuple,c.tolist())); K=d['keys']; out=[]
    for rx in range(lo[0]>>9,(hi[0]>>9)+1):
        for rz in range(lo[2]>>9,(hi[2]>>9)+1):
            f=SV/'entities'/f'r.{rx}.{rz}.mca'
            if not f.exists() or f.stat().st_size<8192: continue
            raw=f.read_bytes()
            for i in range(1024):
                x0,z0=(rx*32+i%32)*16,(rz*32+i//32)*16
                if x0>hi[0]+2 or x0+16<lo[0]-2 or z0>hi[2]+2 or z0+16<lo[2]-2: continue
                p=io.payload(raw,i)
                if not p: continue
                for e in io.parse(p)[1].get('Entities',(9,(10,[])))[1][1]:
                    P=[float(v) for v in e['Pos'][1][1]]; 
                    if all(a-2<=q<=b+2 for a,q,b in zip(lo,P,hi)): out.append((e['id'][1],[round(q,1) for q in P],tuple(int(np.floor(q)) for q in P) in s))
    print(n,'리전',sorted({(a>>9,b>>9) for a,b in c[:,[0,2]].tolist()}),'범위',lo.tolist(),hi.tolist(),'개체',len(out),out[:8])
