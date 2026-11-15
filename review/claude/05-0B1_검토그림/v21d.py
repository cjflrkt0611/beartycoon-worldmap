import os, sys, collections, numpy as np
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, B + r"\CLI작업장\Source")
import b31_io as io
import importlib.util
spec=importlib.util.spec_from_file_location('v',os.path.join(os.path.dirname(os.path.abspath(__file__)),'v21b.py')); v=importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
for f in sys.argv[1:]:
    ro=open(os.path.join(v.O,f),'rb').read(); rw=open(os.path.join(v.SNAP,f),'rb').read()
    cnt=collections.Counter(); above=collections.Counter()
    for i in range(1024):
        po,pw=io.payload(ro,i),io.payload(rw,i)
        if po==pw: continue
        _,a=io.parse(po);_,b=io.parse(pw)
        va,vb=io.chunk_volume(a),io.chunk_volume(b)
        d=va!=vb
        if not d.any(): continue
        ga,_,_=v.ground(va); gb,_,_=v.ground(vb)
        yy=np.arange(384)[:,None,None]; m=d&(yy<np.minimum(ga,gb)[None]-8)
        for y,z,x in zip(*np.where(m)):
            cnt[(io.REG.names[va[y,z,x]],io.REG.names[vb[y,z,x]])]+=1
            above[io.REG.names[va[ga[z,x],z,x]]]+=1
    print(f, cnt.most_common(8)); print('  ground block above:', above.most_common(5))
