"""Find connected feet positions inside the two imported B3 valley paths, including actual fence detours."""
from base import *
from functools import lru_cache
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt
import heapq,math
@lru_cache(maxsize=200)
def chunk(cx,cz):
    return one_chunk(NEW,cx*16,cz*16)
passable=np.array([n in ['air','cave_air','short_grass','fern','dandelion','poppy','short_dry_grass'] for n in names])
floor_ok=np.array([n.endswith('_stairs') or n.endswith('_slab') or n in ['stone','andesite','grass_block','dirt','dirt_path','coarse_dirt','gravel','cobblestone','polished_andesite','stone_bricks','podzol','tuff'] for n in names])
@lru_cache(maxsize=40000)
def floor(x,z):
    col=chunk(x//16,z//16)[:,z%16,x%16];expected=int(field_height()[z,x]);idx=np.arange(max(63,expected-3),min(93,expected+4))+64
    valid=idx[floor_ok[col[idx]]&passable[col[idx+1]]&passable[col[idx+2]]]
    return int(valid[np.argmin(abs(valid-expected-64))]-64) if len(valid) else -500
@lru_cache(maxsize=1)
def field_height():return field('height')
def find_path(ent,controls):
    ctrl=np.array(controls+[ent['start_xz']]);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ctrl,axis=0),axis=1))]
    pts=np.rint(PchipInterpolator(t,ctrl,axis=0)(np.linspace(0,t[-1],int(t[-1]*2)+2))).astype(int)+[4104,1054]
    x0,z0=pts.min(axis=0)-50;x1,z1=pts.max(axis=0)+51
    center=np.ones((z1-z0,x1-x0),bool);center[pts[:,1]-z0,pts[:,0]-x0]=0
    dist=distance_transform_edt(center);start,goal=tuple(map(int,pts[0])),tuple(map(int,pts[-1]))
    heap=[(0.,start)];seen=set();cost={start:0.};parent={}
    while heap:
        _,p=heapq.heappop(heap)
        if p in seen:continue
        if p==goal:
            route=[p]
            while route[-1]!=start:route.append(parent[route[-1]])
            return [[x,floor(x,z),z] for x,z in reversed(route)]
        seen.add(p);x,z=p;yy=floor(x,z)
        for dx,dz in [(0,1),(0,-1),(-1,0),(1,0),(1,1),(-1,1),(1,-1),(-1,-1)]:
            nx,nz=x+dx,z+dz
            if not(x0<=nx<x1 and z0<=nz<z1) or dist[nz-z0,nx-x0]>46:continue
            dh=abs(floor(nx,nz)-yy)
            if dh>1:continue
            if dx and dz and (abs(floor(nx,z)-yy)>1 or abs(floor(x,nz)-yy)>1):continue
            new=cost[p]+math.hypot(dx,dz)+.22*dh+.07*dist[nz-z0,nx-x0]
            if new<cost.get((nx,nz),1e20):
                cost[nx,nz]=new;parent[nx,nz]=p;heapq.heappush(heap,(new+math.hypot(nx-goal[0],nz-goal[1]),(nx,nz)))
    raise RuntimeError(('no valley approach',ent['id'],start,goal,floor(*goal),min(seen,key=lambda p:math.dist(p,goal))))
