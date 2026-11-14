"""④ Poni routes: dock→village→south coast road (low wall remnants)→gateway canyon (arch)→main canyon→altar site;
beach link; E–W forest trail on the mesas with an X-axis bridge; viewpoint; NE rocky plain narrow path."""
import sys,math,json; sys.path.insert(0,'/home/claude/r2/scripts')
from route import *
from poni_geo import BOX,x0,z0,LAND,Z,TOP
H=np.load('/home/claude/r2/log/poni_H.npy')
def Hg(x,z): return int(H[z-z0,x-x0])
def raster(pts):
    out=[tuple(pts[0])]
    for x,z in pts[1:]:
        px,pz=out[-1]
        while (px,pz)!=(x,z):
            if px!=x: px+=1 if x>px else -1
            elif pz!=z: pz+=1 if z>pz else -1
            out.append((px,pz))
    return out
def smooth(pts,w=9):
    a=np.array(pts,float); k=np.ones(w)/w
    xs=np.convolve(np.pad(a[:,0],(w//2,w//2),mode='edge'),k,'valid'); zs=np.convolve(np.pad(a[:,1],(w//2,w//2),mode='edge'),k,'valid')
    return raster([(int(round(x)),int(round(z))) for x,z in zip(xs,zs)])
def dense(ctrl):
    out=[]
    for (ax,az),(bx,bz) in zip(ctrl,ctrl[1:]):
        n=max(abs(bx-ax),abs(bz-az))
        for t in range(n): out.append((ax+(bx-ax)*t/n,az+(bz-az)*t/n))
    out.append(ctrl[-1]); return out
def follow(pts,y0=None,fill=2):
    ys=[Hg(x,z) for x,z in pts]
    if y0 is not None: ys[0]=y0
    for i in range(1,len(ys)): ys[i]=min(ys[i],ys[i-1]+1)
    for i in range(len(ys)-2,-1,-1): ys[i]=min(ys[i],ys[i+1]+1)
    return [(x,z,int(y)) for (x,z),y in zip(pts,ys)]
R1=[(4329,4774),(4345,4778),(4360,4792),(4366,4812),(4378,4836),(4402,4858),(4432,4874),(4462,4891),(4490,4894),(4504,4886),(4507,4862),(4507,4830),(4501,4790),(4508,4752),(4515,4725),(4511,4690),(4505,4650),(4501,4618),(4504,4590),(4530,4568),(4565,4558),(4600,4550),(4636,4546)]
R2=[(4504,4590),(4470,4588),(4440,4594),(4410,4599),(4378,4604),(4352,4612)]
R1t=follow(smooth(raster([(int(a),int(b)) for a,b in dense(R1)]),7),y0=64)
R2t=follow(smooth(raster([(int(a),int(b)) for a,b in dense(R2)]),7))
# forest trail: shelf ramp from the beach up the west face of mesa B, across B, bridge, across C to the viewpoint, shelf down to the NE plain
rp=[]
for z in range(4732,4659,-1):
    row=H[z-z0]; xe=next(x for x in range(4330,4460) if row[x-x0]>=96)
    rp.append((xe+3,z))
rp=raster(smooth(rp,9))
ylo=min(Hg(x,rp[0][1]) for x in range(rp[0][0]-18,rp[0][0])); yhi=98
ry=[min(yhi,ylo+round((yhi-ylo)*min(1,max(0,i-3)/(len(rp)-10)))) for i in range(len(rp))]
for i in range(1,len(ry)): ry[i]=min(ry[i],ry[i-1]+1)
RAMP=[(x,rp[0][1],ylo) for x in range(rp[0][0]-20,rp[0][0])]+[(x,z,y) for (x,z),y in zip(rp,ry)]
FT=[RAMP[-1][:2],(4420,4676),(4450,4688),(4478,4691)]
FT2=[(4540,4691),(4570,4684),(4600,4672),(4630,4656),(4660,4642),(4670,4640)]
F1=[(x,z,98) for x,z in smooth(raster([(int(a),int(b)) for a,b in dense(FT)]),7)]
F2=[(x,z,98) for x,z in smooth(raster([(int(a),int(b)) for a,b in dense(FT2)]),7)]
# bridge rims: where mesa top meets the gateway canyon at z=4691
row=H[4691-z0]; xs=[x for x in range(4478,4545) if row[x-x0]<96]
BX0,BX1=min(xs)-1,max(xs)+1
BR=[(x,4691,98) for x in range(F1[-1][0],F2[0][0]+1)]
# descent from the viewpoint to the NE plain (shelf on the east face)
dp=raster([(4672,4640),(4677,4634)]+[(4677,z) for z in range(4633,4589,-1)]+[(4680,4589),(4688,4589)])
n=len(dp); top0=98; bot=Hg(4688,4589)
yd=[top0 if i<4 else max(bot,top0-round((i-4)*0.5)) for i in range(n)]
DESC=[(x,z,y) for (x,z),y in zip(dp,yd)]
NEP=[(4688,4589),(4704,4584),(4716,4570),(4732,4566),(4748,4552),(4744,4536),(4758,4522),(4774,4516)]
NEt=follow(smooth(raster([(int(a),int(b)) for a,b in dense(NEP)]),5))
tracks=dict(R1=R1t,R2=R2t,RAMP=RAMP,F1=F1,BR=BR,F2=F2,DESC=DESC,NE=NEt)
json.dump({k:[list(map(int,p)) for p in v] for k,v in tracks.items()},open('/home/claude/r2/log/track_포니.json','w'))
print({k:(v[0],v[-1],len(v)) for k,v in tracks.items()},'bridge rims',BX0,BX1)
if __name__=='__main__' and len(sys.argv)>1:
    carve('포니_주길',R1t,3.6); carve('포니_해변연결',R2t,3.4)
    carve('포니_숲길경사',RAMP,3.4); carve('포니_숲길',F1,3.4); carve('포니_숲길',F2,3.4)
    carve('포니_전망',[(4668,4640,98)],5.5,stairs_on=False); carve('포니_숲길',BR,3.4)
    carve('포니_평원하강',DESC,3.2); carve('포니_평원길',NEt,1.8)
    PL=gid('spruce_planks'); FE=sid('spruce_fence',east='true',north='false',south='false',waterlogged='false',west='true')
    def bridge(x,z,g,col):
        if 4688<=z<=4694 and BX0<=x<=BX1:
            col[98+64]=PL; col[99+64:104+64]=0
            if z in (4688,4694): col[99+64]=FE
    edit_area('포니_숲길다리',(BX0,4688,BX1,4694),bridge)
