import sys; sys.path.insert(0,'Source')
import numpy as np, b94_lib as L, b31_io as io
V,(X0,Z0)=L.read_box(2760,1862,2775,1878); nm=io.REG.names
ab={'air':'.','oak_fence':'f','dark_oak_fence':'F','oak_log':'L','dark_oak_log':'D','oak_leaves':'o','dark_oak_leaves':'O','grass_block':'g','dirt':'d','short_grass':"'",'moss_carpet':'m','podzol':'p','lantern':'l'}
names=set()
for y in range(84,104):
    row=[]
    for z in range(1864,1877):
        s=''.join(ab.get(nm[V[y+64,z-Z0,x-X0]],'?') for x in range(2762,2774)); row.append(s)
        names|={nm[V[y+64,z-Z0,x-X0]] for x in range(2762,2774)}
    print(y,' '.join(row))
print(names)
