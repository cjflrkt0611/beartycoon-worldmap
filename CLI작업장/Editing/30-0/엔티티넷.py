import sys; sys.path.insert(0,'../26-0'); from 공통 import *
Q=[(1838,-4,4456),(3853,29,1059),(4380,2,1118),(4522,31,1521)]
def has(dr,q):
    x,y,z=q; f=Path(dr)/f'r.{x>>9}.{z>>9}.mca'
    if not f.exists(): return None
    b=C.load_box(Path(dr),x,x+1,z,z+1,y,y+1)[0,0,0]; return io.REG.keys[b]
B=WS/'백업/15-1'
for q in Q: print(q,'정본',has(L.AR,q),{p.name:has(p,q) for p in sorted(B.glob('30-*_전')) if (p/f'r.{q[0]>>9}.{q[2]>>9}.mca').exists()})
