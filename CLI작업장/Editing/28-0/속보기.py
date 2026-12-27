import sys; from 그림도구 import *
d=np.load('지금_고목.npz'); k=ids(d['keys']); NM=np.array(io.REG.names); v=d['v']; nm=NM[k]
def sub(x0,x1,y0,y1,z0,z1): return nm[v[y0+64:y1+65,z0-2520:z1+1-2520,x0-640:x1+1-640]]
from collections import Counter
s=sub(985,1060,-30,30,2830,2905); print(Counter(s[~np.isin(s,['air','dark_oak_wood','dark_oak_leaves','dirt','stone','grass_block'])]).most_common(40))
ch={'air':'.','dark_oak_wood':'#'}
for y in (-9,-7,0,6):
    a=sub(985,1060,y,y,2836,2900); print('Y',y); [print(''.join(ch.get(c,'o' if c in('dirt','stone','grass_block','rooted_dirt','podzol') else '*') for c in r)) for r in a[0][::4]]
