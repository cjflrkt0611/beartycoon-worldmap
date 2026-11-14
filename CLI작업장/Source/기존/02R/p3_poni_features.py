"""④ Poni features: natural arch over the gateway canyon, altar site, low stone-wall remnants, forest-trail trees, NE plain boulders."""
import sys,math,json; sys.path.insert(0,'/home/claude/r2/scripts')
from ed import *
from poni_geo import BOX,x0,z0,LAND,Z,TOP
H=np.load('/home/claude/r2/log/poni_H.npy')
T=json.load(open('/home/claude/r2/log/track_포니.json'))
rng=np.random.default_rng(7)
def Hg(x,z): return int(H[z-z0,x-x0])
B={n:gid(n) for n in ['red_terracotta','terracotta','orange_terracotta','grass_block','moss_block','dirt','coarse_dirt','gravel','mossy_cobblestone','cobblestone','andesite','stone']}
OL=sid('oak_log',axis='y'); JL=sid('jungle_log',axis='y')
OLV=sid('oak_leaves',distance='1',persistent='true',waterlogged='false'); JLV=sid('jungle_leaves',distance='1',persistent='true',waterlogged='false')
PL={}   # (x,z) -> {y:block}
def put(x,z,y,b,over=False):
    d=PL.setdefault((x,z),{})
    if over or y not in d: d[y]=b
path=set()
for k,v in T.items():
    for x,z,y in v:
        for dz in range(-4,5):
            for dx in range(-4,5):
                if dx*dx+dz*dz<=16: path.add((x+dx,z+dz))
# 1) natural arch spanning the gateway canyon (connected to both walls; passage below)
ARCH=(4484,4796,4520,4804); AC=4501
for x in range(ARCH[0],ARCH[2]+1):
    for z in range(ARCH[1],ARCH[3]+1):
        dx=x-AC; dzc=abs(z-4800)
        top=89+round(1.5*math.cos(dx/9))-(1 if dzc>=4 else 0)
        bot=80+round(0.055*dx*dx)+(1 if dzc>=3 else 0)
        if bot>=top: continue
        for y in range(bot,top+1):
            if y>Hg(x,z): put(x,z,y,B['red_terracotta'] if (y//3)%3 else B['terracotta'],True)
        put(x,z,top,B['grass_block'] if dzc<3 else B['moss_block'],True)
# 2) altar site at the deepest end of the main canyon (structure later): flat floor + rubble ring
AX,AZ=4648,4546
for x in range(AX-16,AX+17):
    for z in range(AZ-16,AZ+17):
        r=math.hypot(x-AX,z-AZ)
        if r<=12.5 and (x,z): put(x,z,66,B['mossy_cobblestone'] if rng.random()<0.16 else B['coarse_dirt'],True)
        elif 12.5<r<=15 and rng.random()<0.22 and Hg(x,z)<=67: put(x,z,Hg(x,z)+1,B['mossy_cobblestone'])
# 3) low stone-wall remnants on the sea side of the south coast road (1 block high, broken)
road=[p for p in T['R1'] if p[1]>=4790 and p[0]<=4500]
segs=0
for i in range(0,len(road)-1,13):
    if rng.random()<0.35: continue
    seg=road[i:i+rng.integers(4,9)]
    for x,z,y in seg:
        wx,wz=x,z+6
        if (wx,wz) in path or not LAND[wz-z0,wx-x0]: continue
        g=Hg(wx,wz)
        if abs(g-y)<=1: put(wx,wz,g+1,B['mossy_cobblestone'] if rng.random()<0.6 else B['cobblestone'])
    segs+=1
# 4) dense trees along the E–W forest trail on the mesa tops
trail=T['F1']+T['F2']
tp=np.array([[p[0],p[1]] for p in trail])
trees=[]
for x in range(4400,4670,3):
    for z in range(4630,4720,3):
        x2=x+int(rng.integers(-1,2)); z2=z+int(rng.integers(-1,2))
        if not LAND[z2-z0,x2-x0] or Hg(x2,z2)<96 or (x2,z2) in path: continue
        d=np.min(np.hypot(tp[:,0]-x2,tp[:,1]-z2))
        if 5.5<=d<=17 and rng.random()<0.55 and all((x2-a)**2+(z2-b)**2>=16 for a,b in trees):
            trees.append((x2,z2))
for x,z in trees:
    g=Hg(x,z); jung=rng.random()<0.6; h=int(rng.integers(5,9)); LOG=JL if jung else OL; LV=JLV if jung else OLV
    for y in range(g+1,g+h+1): put(x,z,y,LOG,True)
    R=2.6 if h<7 else 3.1
    for dy in range(-2,3):
        for dz in range(-3,4):
            for dx in range(-3,4):
                if dx*dx+dz*dz+1.3*dy*dy<=R*R and not (dx==0 and dz==0 and dy<=0):
                    xx,zz=x+dx,z+dz
                    if (xx,zz) in path and g+h+dy<Hg(xx,zz)+5: continue
                    put(xx,zz,g+h+dy,LV)
    put(x,z,g,B['dirt'],True)
# 5) NE rocky plain: scattered boulders away from the narrow path
for _ in range(110):
    x=int(rng.integers(4680,4835)); z=int(rng.integers(4490,4640))
    if not LAND[z-z0,x-x0] or not Z['ne'][z-z0,x-x0] or (x,z) in path: continue
    r=rng.uniform(0.8,2.3); g=Hg(x,z)
    for dz in range(-2,3):
        for dx in range(-2,3):
            if dx*dx+dz*dz<=r*r and (x+dx,z+dz) not in path:
                hh=1 if dx*dx+dz*dz>r*r*0.4 else int(rng.integers(1,3))
                for k in range(hh): put(x+dx,z+dz,Hg(x+dx,z+dz)+1+k,[B['cobblestone'],B['andesite'],B['mossy_cobblestone'],B['stone']][int(rng.integers(0,4))])
print('trees',len(trees),'wall segs',segs,'cells',len(PL))
def edit(x,z,g,col):
    d=PL.get((x,z))
    if not d: return
    for y,b in d.items():
        if names[col[y+64]] in ('air','cave_air','short_grass','tall_grass','fern') or b in (B['red_terracotta'],B['terracotta'],B['grass_block'],B['moss_block'],B['coarse_dirt'],B['mossy_cobblestone'],OL,JL,B['dirt']):
            col[y+64]=b
xs=[k[0] for k in PL]; zs=[k[1] for k in PL]
edit_area('포니_지형요소',(min(xs),min(zs),max(xs),max(zs)),edit)
