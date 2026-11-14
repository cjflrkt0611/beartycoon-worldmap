"""② W plateau entry: X-axis bridge from the ridge end (Y217) to the W plateau top, + top path to plateau roads."""
import sys,json; sys.path.insert(0,'/home/claude/r2/scripts')
from route import *
PL=gid('spruce_planks'); FE=sid('spruce_fence',east='true',north='false',south='false',waterlogged='false',west='true')
X0,X1,Z0,Z1,Y=4277,4327,1851,1857,217
def edit(x,z,g,col):
    if not(X0<=x<=X1 and Z0<=z<=Z1): return
    col[Y+64]=PL; col[Y+65:Y+70]=0
    if z in (Z0,Z1): col[Y+65]=FE
edit_area('W고원_연결다리',(X0,Z0,X1,Z1),edit)
# path on the plateau top from the bridge head to the nearest existing top road
G=np.load('/home/claude/r2/g.npy')
top=np.load('/home/claude/r2/ntop.npy',mmap_mode='r'); nm=list(np.load('/home/claude/r2/nnames.npy')); P=nm.index('dirt_path')
line=astar(G,(4328,1854),(4486,1942),(4320,1800,4520,2000),barrier=lambda x,z:G[z,x]<205)
line=smooth_line(line,9)
ys=profile(G,line,y0=217)
tr=[(int(x),int(z),int(y)) for (x,z),y in zip(line,ys)]
# stop where it meets the existing plateau road network
for i,(x,z,y) in enumerate(tr):
    pass
print(len(tr),tr[0],tr[-1],'max fill',max(y-int(G[z,x]) for x,z,y in tr))
json.dump(tr,open('/home/claude/r2/log/track_W고원상부.json','w'))
carve('W고원_상부길',tr,3.0)
