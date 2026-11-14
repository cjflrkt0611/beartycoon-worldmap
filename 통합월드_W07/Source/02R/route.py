"""Generic trail tools: A* over terrain (cut-only grading), carve shelf, stairs at 1-block rises."""
import sys, math, heapq, json, numpy as np
sys.path.insert(0,'/home/claude/r2/scripts')
from ed import *
def astar(G,start,end,box,barrier=lambda x,z:False,penalty=None,slope=1.0):
    todo=[(0,0,start)];prev={start:None};dist={start:0}
    while todo:
        _,cost,p=heapq.heappop(todo)
        if p==end:break
        if dist[p]!=cost:continue
        x,z=p;h=int(G[z,x])
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            a,b=x+dx,z+dz
            if not(box[0]<=a<=box[2] and box[1]<=b<=box[3]) or barrier(a,b):continue
            dif=abs(int(G[b,a])-h)
            nc=cost+1+.28*dif*slope+3*max(0,dif-1)**2*slope+(penalty(a,b) if penalty else 0)
            if nc>=dist.get((a,b),1e20):continue
            dist[a,b]=nc;prev[a,b]=p;heapq.heappush(todo,(nc+abs(end[0]-a)+abs(end[1]-b),nc,(a,b)))
    line=[end]
    while line[-1]!=start:line.append(prev[line[-1]])
    return line[::-1]
def smooth_line(line,win=7):
    """reduce 4-connected stair-stepping: moving average then re-rasterize 4-connected"""
    a=np.array(line,float); k=np.ones(win)/win
    xs=np.convolve(np.pad(a[:,0],(win//2,win//2),mode='edge'),k,'valid'); zs=np.convolve(np.pad(a[:,1],(win//2,win//2),mode='edge'),k,'valid')
    out=[]
    for x,z in zip(np.rint(xs).astype(int),np.rint(zs).astype(int)):
        if out:
            px,pz=out[-1]
            while (px,pz)!=(x,z):
                if px!=x: px+=1 if x>px else -1
                elif pz!=z: pz+=1 if z>pz else -1
                out.append((px,pz))
        else: out.append((x,z))
    out[0]=tuple(line[0]); 
    if out[-1]!=tuple(line[-1]): out.append(tuple(line[-1]))
    dedup=[out[0]]
    for p in out[1:]:
        if p!=dedup[-1]: dedup.append(p)
    return dedup
def profile(G,line,y0=None,y1=None,dig=0):
    ys=[int(G[z,x])-dig for x,z in line]
    if y0 is not None: ys[0]=y0
    if y1 is not None: ys[-1]=y1
    for i in range(1,len(ys)): ys[i]=min(ys[i],ys[i-1]+1)
    for i in range(len(ys)-2,-1,-1): ys[i]=min(ys[i],ys[i+1]+1)
    return ys
def carve(label,track,radius=3.6,protect=lambda x,z:False,surface='dirt_path',fill_max=2,head=5,keep_roof=lambda x,z,y:False,stairs_on=True,extra=None):
    """track: list of (x,z,y). Each cell takes the y of the nearest track point."""
    cells={}
    for i,(x,z,y) in enumerate(track):
        R=int(math.ceil(radius))+1
        for dz in range(-R,R+1):
            for dx in range(-R,R+1):
                d=math.hypot(dx,dz)
                rr=radius+0.45*math.sin((x+dx)/13.0+(z+dz)/17.0)
                if d>rr: continue
                p=(x+dx,z+dz)
                if p not in cells or d<cells[p][0] or (d==cells[p][0] and y>cells[p][1]): cells[p]=(d,y,i)
    # stairs where the trail rises by one
    st={}
    if stairs_on:
        for (px,pz,py),(qx,qz,qy) in zip(track,track[1:]):
            if abs(qy-py)!=1: continue
            hi,lo=((qx,qz,qy),(px,pz,py)) if qy>py else ((px,pz,py),(qx,qz,qy))
            dx,dz=hi[0]-lo[0],hi[1]-lo[1]
            if abs(dx)+abs(dz)!=1: continue
            facing={(1,0):'east',(-1,0):'west',(0,1):'south',(0,-1):'north'}[(dx,dz)]
            for o in range(-4,5):
                c=(hi[0]+dz*o,hi[1]-dx*o)
                if c in cells and cells[c][1]==hi[2]:
                    lc=(c[0]-dx,c[1]-dz)
                    if lc in cells and cells[lc][1]==lo[2]: st[c]=stairs(facing)
    ST=gid('stone'); SURF=gid(surface)
    def edit(x,z,g,col):
        c=cells.get((x,z))
        if not c or protect(x,z): return
        d,y,i=c
        if g<y-fill_max: return             # never build embankments higher than fill_max
        if g<y: col[g+65:y+64]=ST
        col[y+64]=st.get((x,z),SURF)
        if keep_roof(x,z,y): col[y+65:y+65+head]=0
        else: col[y+65:]=0
        if extra: extra(x,z,y,col)
    xs=[p[0] for p in cells]; zs=[p[1] for p in cells]
    return edit_area(label,(min(xs),min(zs),max(xs),max(zs)),edit)
