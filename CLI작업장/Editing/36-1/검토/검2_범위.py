exec(open('공용.py',encoding='utf8').read())
from collections import Counter
BK=Path('../../백업/15-1'); SN=Path('../../../output/월드정본/BearTycoon_W07_건축배치_정본_20261230_1839/dimensions/minecraft/overworld/region')
def bes(r):
    L=list(r['block_entities'][1][1]) if 'block_entities' in r else []
    return {tuple(io.gint(g,t) for t in 'xyz'):repr(g) for g in L}
def cmp(f,PA,PB,t):
    A=PA.read_bytes(); B=PB.read_bytes(); rx,rz=map(int,f.split('.')); P=[]; be=[]; ks=Counter(); c=Counter()
    for i in range(1024):
        a,b=io.payload(A,i),io.payload(B,i)
        if a==b: continue
        ra,rb=io.parse(a)[1],io.parse(b)[1]; va,vb=io.chunk_volume(ra),io.chunk_volume(rb); ox,oz=(rx*32+i%32)*16,(rz*32+i//32)*16
        for k in set(ra)|set(rb):
            if k in('sections','block_entities'): continue
            if k not in ra or k not in rb or repr(ra[k])!=repr(rb[k]): ks[k]+=1
        for y,z,x in np.argwhere(va!=vb): P.append((ox+int(x),int(y)-64,oz+int(z))); c[io.REG.names[int(va[y,z,x])]+'→'+io.REG.names[int(vb[y,z,x])]]+=1
        ea,eb=bes(ra),bes(rb); be+=[(p,'앞' if p in ea else '',(ea.get(p) or '')[:90],(eb.get(p) or '')[:90]) for p in set(ea)|set(eb) if ea.get(p)!=eb.get(p)]
        NB=np.array(io.REG.names+['?']).astype(str)
        for p in eb:
            if NB[vb[p[1]+64,p[2]&15,p[0]&15]] in('air','stone','cave_air'): be.append((p,'찌꺼기'))
        for y,z,x in np.argwhere(np.isin(NB[vb],['barrel'])):
            p=(ox+int(x),int(y)-64,oz+int(z)); 
            if p not in eb: be.append((p,'통에 엔티티 없음'))
    print('==',t,f,'칸',len(P)); 
    if P: q=np.array(P); print('  범위',q.min(0),q.max(0)); print('  ',c.most_common(8)); np.save(f'검토/검2_{t}.npy',q)
    print('  필드',dict(ks),'BE',len(be),be[:8])
for n,f in [('광1r','6.6'),('광3r','2.4'),('광4r','9.5'),('광5r','2.2'),('광7r','7.0'),('광8r','6.10'),('광9r','3.8'),('광10r','5.2'),('광6','8.3'),('광6되돌림','9.3')]:
    cmp(f,BK/f'36-1_{n}_전/region/r.{f}.mca',AR/f'r.{f}.mca',n)
cmp('9.3',SN/'r.9.3.mca',AR/'r.9.3.mca','9.3_짓기전대비')
cmp('8.3',SN/'r.8.3.mca',AR/'r.8.3.mca','8.3_짓기전대비')
cmp('7.1',BK/'36-1_고침_전/region/r.7.1.mca',AR/'r.7.1.mca','7.1')
