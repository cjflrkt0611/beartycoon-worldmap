"""Trace shelves along measured radial rock profiles and cut the cliff laterally."""
from terrain_io import *
from math import sin,cos,hypot,pi
from collections import defaultdict
G=np.load(ROOT/'통합월드_W05/QA/actual/ground.npy',mmap_mode='r')
BRIDGES=[(4633,1636,4639,1868),(5275,1956,5281,2080),(5052,2021,5058,2113),(4772,1573,4778,1666),(5351,1651,5357,1713),(5207,2173,5237,2179)]
def polar(origin,a,y,rmax,limit=None):
    cx,cz=origin;r=np.arange(rmax);xx=np.rint(cx+r*np.cos(a)).astype(int);zz=np.rint(cz+r*np.sin(a)).astype(int)
    low=np.flatnonzero(G[zz,xx]<y)
    ri=int(low[0]-1) if len(low) else rmax-1
    if limit:ri=min(ri,limit)
    return max(0,ri)
def trace(origin,start,turn,y0,y1,rmax,steps):
    data=[]
    for t in np.linspace(0,1,steps):
        a=start+turn*t+.05*sin(3*pi*t);y=round(y0+t*(y1-y0))
        r=polar(origin,a,y,rmax)
        data.append((a,y,r))
    radii=np.convolve(np.pad([p[2] for p in data],(4,4),mode='edge'),np.ones(9)/9,mode='valid')
    out=[]
    for (a,y,r),rr in zip(data,radii):
        rad=min(r,rr)-4
        out.append((round(origin[0]+rad*cos(a)),round(origin[1]+rad*sin(a)),y,a))
    return out
def make(label,points,protected=(),summit=None,cave=None,extras=()):
    cells=defaultdict(dict); track=[]
    def stamp(line):
        for p,q in zip(line,line[1:]):
            x,z,y,a=p;u,w,h,b=q
            count=max(abs(x-u),abs(z-w),abs(y-h),1)
            for t in np.linspace(0,1,count+1):
                xx,zz,yy=round(x+(u-x)*t),round(z+(w-z)*t),round(y+(h-y)*t)
                track.append((xx,zz,yy))
                for dz in range(-5,6):
                    for dx in range(-5,6):
                        dist=hypot(dx,dz)
                        if dist>4.25+.35*sin(xx/17+zz/19):continue
                        pos=xx+dx,zz+dz
                        if dist<cells[pos].get('d',99):cells[pos]=dict(d=dist,y=yy,a=a,road=True)
    stamp(points)
    for line in extras:stamp(line)
    for (x,z),s in list(cells.items()):
        if not s.get('road'):continue
        y=s['y'];a=s['a']
        if cave and hypot(x-cave[0],z-cave[1])<12:continue
        for r in range(1,14):
            px=x+round(cos(a)*r);pz=z+round(sin(a)*r)
            if G[pz,px]<y:break
            if (px,pz) not in cells:cells[px,pz]=dict(y=y,road=False,a=a)
    if summit:
        sx,sz,sy=summit
        for dz in range(-4,5):
            for dx in range(-4,5):cells[sx+dx,sz+dz]=dict(y=sy,road=True,d=0,a=0)
    def edit(x,z,g,col):
        s=cells.get((x,z))
        if not s:return
        y=s['y']
        if any(x0<=x<=x1 and z0<=z<=z1 for x0,z0,x1,z1 in protected):return
        if g<y-2:return
        if not s['road']:
            col[y+65:y+70]=0
            return
        if not summit and g<y: y=g
        col[min(y,g)+64:y+64]=getid('stone')
        col[y+64]=getid('grass_block' if summit and max(abs(x-summit[0]),abs(z-summit[1]))<=4 else 'dirt_path')
        top=max(y+5,g+2) if g<y+11 else y+5
        col[y+65:top+64]=0
    xs,zs=zip(*cells);box=(min(xs),min(zs),max(xs),max(zs));a,b=edit_area(label,box,edit)
    plot(label,a,b,box,track[len(track)//2][1])
    (OUT/f'Editing/02_{label}_중심선.json').write_text(json.dumps(track),encoding='utf8')
def connect(p,q):
    x,z,y,a=p;u,w,h,b=q
    return [(round(x+t*(u-x)),round(z+t*(w-z)),round(y+t*(h-y)),a) for t in np.linspace(0,1,1+max(abs(x-u),abs(z-w),abs(h-y)))]
if __name__=='__main__':
    for label,c,start,turn,base,top,rmax in [('바람W',(4489,1941),pi,.72*2*pi,73,218,220),('바람S',(5067,2214),2.62,-.78*2*pi,73,212,180)]:
        pts=trace(c,start,turn,base,top,rmax,460);make(label,pts,BRIDGES)
    for label,c,branch,summit,start,turn in [('서봉',(1749,3775),(1707,3718,164),(1749,3775,246),2.85,2.0),('동봉',(1838,3787),(1844,3865,135),(1838,3787,235),.33,1.18)]:
        join=np.arctan2(branch[1]-c[1],branch[0]-c[0])
        if join<0:join+=2*pi
        pts=trace(c,start,join-start,75,branch[2],155,210)
        b=(*branch,join);pts+=connect(pts[-1],b)
        high=trace(c,join,.99,branch[2],summit[2]-4,155,200)
        pts+=connect(b,high[0])+high+connect(high[-1],(*summit,join+.99))
        side=trace(c,join,-1.62,branch[2],79,155,225)
        side=connect(b,side[0])+side
        protected=[(1863,3849,1937,3888)] if label=='동봉' else []
        make(label,pts,protected,summit,branch if label=='서봉' else None,[side])
