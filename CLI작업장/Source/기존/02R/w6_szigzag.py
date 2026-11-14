"""② S plateau entry: zigzag shelf trail on the south face (5 legs, 4 hairpins with rests), road end → plateau road."""
import sys,math,json; sys.path.insert(0,'/home/claude/r2/scripts')
from route import *
G=np.load('/home/claude/r2/ng.npy')
def Tg(x,z): return int(G[z,x])
def zc(x,y):
    for z in range(2370,2270,-1):
        if Tg(x,z)>=y+8: return z
    return 2271
def raster(pts):
    out=[pts[0]]
    for x,z in pts[1:]:
        px,pz=out[-1]
        while (px,pz)!=(x,z):
            if px!=x: px+=1 if x>px else -1
            elif pz!=z: pz+=1 if z>pz else -1
            out.append((px,pz))
    return out
XA,XB=4966,5076
start=(4918,2330)
y=Tg(XA,zc(XA,76))
y=76
track=[]
appr=raster([start,(4940,2338),(XA,zc(XA,y))])
yy=Tg(*start)
for p in appr:
    yy=min(yy+1,max(yy-1,min(y,Tg(*p)))); track.append([p[0],p[1],yy])
y=track[-1][2]
top=int(np.median(G[2276:2282,5070:5082]))
rise=(top-y-4*8)/5
legs=[];turns=[]; xa,xb=XA,XB; shift=0
for k in range(5):
    xs=list(range(xa,xb+1)) if xb>xa else list(range(xa,xb-1,-1)); n=len(xs)
    r=round(rise*(k+1))-round(rise*k)
    yv=[y+round(r*min(1,max(0,(i-5)/(n-12)))) for i in range(n)]
    zs=[zc(x,v)-shift*max(0,1-i/22) for i,(x,v) in enumerate(zip(xs,yv))]
    zs=np.convolve(np.pad(zs,(4,4),mode='edge'),np.ones(9)/9,'valid').round().astype(int)
    if shift: zs[0]=track[-1][1]
    pts=raster([(x,int(z)) for x,z in zip(xs,zs)])
    leg=[[x,z,y+round(r*min(1,max(0,(abs(x-xa)-5)/(n-12))))] for x,z in pts]
    for i in range(1,len(leg)): leg[i][2]=min(leg[i][2],leg[i-1][2]+1)
    track+=leg; legs.append(leg); y=leg[-1][2]; xe,ze=leg[-1][0],leg[-1][1]
    if k<4:
        for j in range(1,9): track.append([xe,ze-j,y+j])
        y+=8; turns.append((xe,ze-8,y)); shift=zc(xe,y)-(ze-8)
    xa,xb=xb,xa
# onto the plateau top and to the existing plateau road
P=list(np.load('/home/claude/r2/nnames.npy')).index('dirt_path'); topn=np.load('/home/claude/r2/ntop.npy',mmap_mode='r')
end=tuple(track[-1][:2])
goal=None
for rr in range(1,140):
    for dx in range(-rr,rr+1):
        for dz in (-rr,rr):
            x,z=end[0]+dx,end[1]+dz
            if topn[z,x]==P and G[z,x]>200 and z<end[1]-15: goal=(x,z); break
        if goal: break
    if goal: break
line=astar(G,end,goal,(4950,2120,5200,2330),barrier=lambda x,z:G[z,x]<200 and (x,z)!=end)
line=smooth_line(line,7)
for x,z in line[1:]:
    yy=track[-1][2]; track.append([x,z,max(yy-1,min(yy+1,Tg(x,z)))])
for p in track: p[2]=min(p[2],Tg(p[0],p[1])+2)
for i in range(1,len(track)): track[i][2]=min(track[i][2],track[i-1][2]+1)
for i in range(len(track)-2,-1,-1): track[i][2]=min(track[i][2],track[i+1][2]+1)
print('legs',[(l[0],l[-1]) for l in legs]); print('turns',turns,'goal',goal,'n',len(track),track[-1])
track=[[int(a),int(b),int(c)] for a,b,c in track]
json.dump(track,open('/home/claude/r2/log/track_바람S.json','w')); json.dump([list(map(int,t)) for t in turns],open('/home/claude/r2/log/track_바람S_쉼터.json','w'))
if __name__=='__main__' and len(sys.argv)>1:
    for x,z,yv in turns: carve('바람S_쉼터',[(x,z,yv)],5.2,stairs_on=False)
    carve('바람S_지그재그',[tuple(p) for p in track],3.6)
