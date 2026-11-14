"""Corridor walk test: 1-block steps, 2-block headroom, no water/lava/leaves underfoot."""
import sys, numpy as np, json
from collections import deque
sys.path.insert(0,'/home/claude/r2/scripts')
import boxvol
from rio import names
PASS={'air','cave_air','short_grass','tall_grass','fern','large_fern','snow','dandelion','poppy','cornflower','oxeye_daisy','azure_bluet','allium','blue_orchid','red_tulip','white_tulip','pink_tulip','orange_tulip','lily_of_the_valley','pink_petals','dead_bush','sweet_berry_bush','torch','wall_torch','lantern','moss_carpet','leaf_litter','wildflowers','bush','firefly_bush','short_dry_grass','tall_dry_grass','cactus_flower'}
NOTFOOT={'water','lava','air','cave_air'}|PASS
def walk(track,pad=5,box=None,world=None,start=None,end=None):
    xs=[p[0] for p in track]; zs=[p[1] for p in track]; ys=[p[2] for p in track]
    b=(min(xs)-pad-1,min(zs)-pad-1,max(xs)+pad+1,max(zs)+pad+1); y0=min(ys)-8; y1=max(ys)+8
    V=boxvol.load(b,y0,y1,**({'world':world} if world else {}))
    nm=np.array(names); P=np.isin(nm,list(PASS)); FOOT=~np.isin(nm,list(NOTFOOT)) & ~np.char.endswith(nm.astype(str),'leaves')
    ok=np.zeros(V.shape,bool); ok[:-2]=FOOT[V[:-2]]&P[V[1:-1]]&P[V[2:]]
    allow=np.zeros(V.shape[1:],bool); ylo={};yhi={}
    for x,z,y in track:
        for dz in range(-pad,pad+1):
            for dx in range(-pad,pad+1):
                if dx*dx+dz*dz<=pad*pad+1: allow[z+dz-b[1],x+dx-b[0]]=True
    ok&=allow[None]
    def near(p):
        x,z,y=p; best=None
        for dy in range(-4,5):
            for dz in range(-3,4):
                for dx in range(-3,4):
                    yy,zz,xx=y+dy-y0,z+dz-b[1],x+dx-b[0]
                    if 0<=yy<ok.shape[0] and ok[yy,zz,xx]:
                        c=abs(dx)+abs(dz)+abs(dy)
                        if best is None or c<best[0]: best=(c,(yy,zz,xx))
        return best[1] if best else None
    s=near(start or track[0]); e=near(end or track[-1])
    if s is None or e is None: return dict(connected=False,why='endpoint not standable',start=s,end=e)
    seen={s:None}; q=deque([s])
    while q:
        c=q.popleft()
        if c==e: break
        y,z,x=c
        for dz,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            for dy in (0,1,-1):
                n=(y+dy,z+dz,x+dx)
                if 0<=n[0]<ok.shape[0] and 0<=n[1]<ok.shape[1] and 0<=n[2]<ok.shape[2] and ok[n] and n not in seen:
                    if dy==1 and not P[V[y+3,z,x]]: continue      # head clearance when stepping up
                    seen[n]=c; q.append(n)
    if e not in seen:
        far=max(seen,key=lambda c:-abs(c[1]+b[1]-track[-1][1])-abs(c[2]+b[0]-track[-1][0]))
        return dict(connected=False,why='blocked',reached=[int(far[2]+b[0]),int(far[1]+b[1]),int(far[0]+y0)],nseen=len(seen))
    path=[e]
    while seen[path[-1]] is not None: path.append(seen[path[-1]])
    path=[(int(x+b[0]),int(z+b[1]),int(y+y0)) for y,z,x in path[::-1]]
    return dict(connected=True,length=len(path),start=path[0],end=path[-1],path=path)
