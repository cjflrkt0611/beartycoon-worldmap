import sys,json,hashlib,pathlib; sys.path.insert(0,'/home/claude/r2/scripts')
from rio import *
W=pathlib.Path('/home/claude/r2/world'); O=pathlib.Path('/home/claude/r2/orig')
out={}
for f in sorted(W.glob('*.mca')):
    a=f.read_bytes(); b=(O/f.name).read_bytes()
    if a==b: continue
    rows=[]
    rx,rz=map(int,f.name.split('.')[1:3])
    for i in range(1024):
        pa,pb=payload(a,i),payload(b,i)
        if pa==pb: continue
        va=volumes(chunk(a,i))[0]; vb=volumes(chunk(b,i))[0]
        na=np.array(names)[va]; nb=np.array(names)[vb]
        d=int((na!=nb).sum())
        if d: rows.append([rx*32+i%32,rz*32+i//32,d])
    out[f.name]=rows
    print(f.name,len(rows),sum(r[2] for r in rows),flush=True)
json.dump(out,open('/home/claude/r2/log/final_diff.json','w'))
