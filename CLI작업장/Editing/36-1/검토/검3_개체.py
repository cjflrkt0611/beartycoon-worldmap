import re,glob; exec(open('검토/검3_공.py',encoding='utf8').read()); SV=AR.parent
for n in SITE:
    c=np.load(f'합_던{n}.npz')['c']; lo,hi=c.min(0),c.max(0); s=set(map(tuple,c.tolist())); out=[]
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
                    P=[float(v) for v in e['Pos'][1][1]]
                    if all(a-2<=q<=b+2 for a,q,b in zip(lo,P,hi)): out.append((e['id'][1],[round(q,1) for q in P],tuple(int(np.floor(q)) for q in P) in s))
    print('던',n,'개체',len(out),collections.Counter(o[0] for o in out),[o for o in out if o[2]][:6])
