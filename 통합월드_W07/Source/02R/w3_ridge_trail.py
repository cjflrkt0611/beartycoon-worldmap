"""③ Trail on the ridge: switchback climb (5 legs, 4 rest turns) on the tundra-facing face, crest walk, rests."""
import sys,math,json; sys.path.insert(0,'/home/claude/r2/scripts')
from route import *
from ridge_geo import BOX, C, S, L, ytop
T=np.load('/home/claude/r2/log/ridge_target.npy')
def Tg(x,z): return int(T[z-BOX[1],x-BOX[0]])
def zc(x,y):
    cm=max(Tg(x,z) for z in range(1266,1350))
    tgt=min(y+8,cm)
    for z in range(1266,1350):
        if Tg(x,z)>=tgt: return z
    return 1349
def raster(pts):
    out=[pts[0]]
    for x,z in pts[1:]:
        px,pz=out[-1]
        while (px,pz)!=(x,z):
            if px!=x: px+=1 if x>px else -1
            elif pz!=z: pz+=1 if z>pz else -1
            out.append((px,pz))
    return out
legs=[]; turns=[]
y=88; xa,xb=4244,4184
start=(4232,1283)
track=[]
appr=raster([start,(4240,1283),(4244,zc(4244,y))])
for p in appr: track.append([p[0],p[1],min(y,Tg(*p))])
shift=0
for k in range(4):
    xs=list(range(xa,xb-1,-1)) if xa>xb else list(range(xa,xb+1))
    n=len(xs); rise=30 if k<3 else 34
    ys=[y+round(rise*min(1,max(0,(i-4)/(n-10)))) for i in range(n)]
    zs=[zc(x,yy)+shift*max(0,1-i/20) for i,(x,yy) in enumerate(zip(xs,ys))]
    zs=np.convolve(np.pad(zs,(4,4),mode='edge'),np.ones(9)/9,'valid').round().astype(int)
    if shift: zs[0]=track[-1][1]
    pts=raster([(x,int(z)) for x,z in zip(xs,zs)])
    leg=[]
    for x,z in pts:
        i=abs(x-xa); leg.append([x,z,y+round(rise*min(1,max(0,(i-4)/(n-10))))])
    for i in range(1,len(leg)): leg[i][2]=min(leg[i][2],leg[i-1][2]+1)
    track+=leg; legs.append(leg)
    y=leg[-1][2]; xe,ze=leg[-1][0],leg[-1][1]
    if k<3:
        for j in range(1,9): track.append([xe,ze+j,y+j])     # hairpin: short stair up the fall line
        y=y+8; turns.append((xe,ze+8,y)); shift=ze+8-zc(xe,y)
    else:
        turns.append((xe,ze,y))
    xa,xb=xb,xa
# from the last turn along the top to the crest start P0
top=raster([(turns[-1][0],turns[-1][1]),(int(C[0][0]),int(C[0][1]))])
yy=turns[-1][2]
for p in top[1:]:
    yy=min(yy+1,int(round(ytop(0)))); track.append([p[0],p[1],yy])
# crest walk along the centreline
cs=raster([(int(round(x)),int(round(z))) for x,z in C])
ss=np.interp(np.arange(len(cs)),np.linspace(0,len(cs)-1,len(C)),S)
crest=[[x,z,int(round(ytop(s)))] for (x,z),s in zip(cs,ss)]
for i in range(1,len(crest)): crest[i][2]=max(min(crest[i][2],crest[i-1][2]+1),crest[i-1][2]-1)
crest[0][2]=min(crest[0][2],track[-1][2]+1)
track+=crest
for p in track: p[2]=min(p[2],Tg(p[0],p[1])+2)
for i in range(1,len(track)): track[i][2]=min(track[i][2],track[i-1][2]+1)
for i in range(len(track)-2,-1,-1): track[i][2]=min(track[i][2],track[i+1][2]+1)
turns=[(x,z,min(y,Tg(x,z)+2)) for x,z,y in turns]
print('legs',[(l[0][:3],l[-1][:3]) for l in legs]); print('turns',turns); print('track',len(track),'end',track[-1])
json.dump([[int(a),int(b),int(c)] for a,b,c in track],open('/home/claude/r2/log/track_연결고원.json','w'))
rests=[t for t in turns[:-1]]+[tuple(crest[int(len(crest)*f)]) for f in (0.3,0.62)]
json.dump(rests,open('/home/claude/r2/log/track_연결고원_쉼터.json','w'))
if __name__=='__main__' and len(sys.argv)>1:
    clean=[(a,b,c) for a,b,c in track]
    for x,z,y in rests: carve('연결고원_쉼터',[(x,z,y)],5.2,stairs_on=False)
    carve('연결고원_길',clean,3.6)
