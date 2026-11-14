"""TN01 local coordinates: +x east, +z south. All design dimensions are provisional."""
import numpy as np, json
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parents[1];WP=D/'WorldPainter';QA=D/'QA'
W,H=1280,1024; SEA=62; BR=(335,459,596,110); CX,CZ=876,329; BASE=139
def smooth(v):v=np.clip(v,0,1);return v*v*(3-2*v)
def gauss(x,z,cx,cz,rx,rz):return np.exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)
def noise(scale,seed):
    rng=np.random.default_rng(seed); step=rng.uniform(-1,1,(H//scale+4,W//scale+4));z,x=np.mgrid[:H,:W];u=smooth(x%scale/scale);v=smooth(z%scale/scale);i=x//scale;j=z//scale
    return ((1-u)*step[j,i]+u*step[j,i+1])*(1-v)+((1-u)*step[j+1,i]+u*step[j+1,i+1])*v
# four route branches. Heights at their shared nodes and on bridgeheads are explicit.
routes={
'west':[(150,1023,85),(170,935,88),(134,858,91),(182,779,94),(248,731,98),(265,647,104),(307,600,110),(326,596,110),(335,596,110)],
'castle':[(459,596,110),(480,596,110),(519,583,110),(582,572,112),(637,531,115),(678,516,116),(745,512,116),(815,484,120),(854,455,124),(871,428,130),(876,407,136),(876,391,139),(876,369,139),(876,337,139)],
'wind':[(1160,1023,69),(1126,946,75),(1052,906,80),(985,827,85),(929,795,91),(920,721,96),(866,660,102),(787,618,107),(745,559,112),(745,512,116)],
'lobby':[(682,1023,74),(688,961,77),(744,901,81),(817,880,86),(852,831,89),(889,803,90),(929,795,91)]}
def samples(points):
    p=np.array(points,float);v=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        n=max(2,int(np.linalg.norm((b-c)[[0,1]])*1.7));t=np.arange(n)[:,None]/n
        xy=.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
        xy[:,2]=b[2]+(c[2]-b[2])*t[:,0];v.extend(xy)
    return np.array(v+[p[-1]])
def generate():
    z,x=np.mgrid[:H,:W];wide=noise(160,194);mid=noise(57,72);fine=noise(19,183);micro=noise(7,56)
    base=92+10*wide+4*mid+2*fine+7*np.sin(x/174+z/189)-13*smooth((z-720)/304)
    north=smooth((665-z)/420)
    # Slanted massif lobes. False summits and discontinuous beds depend on local geology, not on layer index.
    geom=x+21*mid+6*fine; zz=z+28*wide+9*mid
    m=np.zeros_like(x,dtype=float)
    for cx,cz,rx,rz,amp,tilt in [(192,144,213,189,122,-.35),(379,110,175,98,100,.17),(552,74,145,144,88,-.32),(770,66,151,113,110,.28),(1026,76,236,100,83,-.24),(1187,150,147,113,62,.5),(103,365,124,83,64,-.48),(1180,521,119,185,58,.34),(1114,707,124,106,39,-.35)]:
        ux=geom-cx;uz=zz-cz-tilt*ux;d=np.sqrt((ux/rx)**2+(uz/rz)**2)
        body=np.clip(1-d/1.65,0,1)**1.22
        shoulder=.29*smooth((1.16-d)/.18)+.15*smooth((.72-d)/(.10+.03*np.sin(geom/44)))+.08*smooth((.35-d)/.08)
        m=np.maximum(m,amp*(.62*body+shoulder))
    # Wide glacial benches support both abutments, with erratic ridges below the castle.
    # These precede the gorge cut: changes ride the watershed and do not follow the road outline.
    upland=18*gauss(x,z,570,515,470,240)+7*gauss(x,z,206,767,210,155)+6*gauss(x,z,801,603,236,180)
    crag=smooth((m-23)/65)
    flutes=(np.maximum(0,fine+.28*micro)-.2)*13+(mid*.7+micro*.3)*4
    land=base+upland+m+(4*mid+2*fine+1.1*micro)*smooth(m/24)+flutes*crag
    # Keep editor's 0–255 height transform exact; soften only the high summits without slicing a flat cap.
    land=np.where(land>221,221+35*np.tanh((land-221)/35),land)
    deckland=110+2.8*mid+2*fine+.8*micro
    broad=smooth(1-(((x-397)/228)**2+((z-596)/127)**2))
    land=land*(1-broad)+deckland*broad
    # Fortress outcrop: fractured and tapered umbilicus, continuous saddle below south gate.
    dx=(x-CX)/(121+11*mid+3*fine);dz=(z-CZ)/(85+8*fine+4*mid);d=(np.abs(dx)**3+np.abs(dz)**3)**(1/3)
    blend=smooth((1.75-d)/.76);bench=BASE+3.8*mid+2*fine
    land=land*(1-blend)+bench*blend
    enclosure=smooth((1.08-d)/.23);land=land*(1-enclosure)+BASE*enclosure
    # Closed elongated glacial trough. Warp along its length; no claimed flow into T08.
    cen=397+.19*(596-z)+32*np.sin((z-596)/97)+7*np.sin((z-596)/38)
    along=(z-532)/386; wid=(43+11*np.cos((z-596)/97)+4*fine)
    # Opposing slopes cut different beds. The middle has ice-polished shelves;
    # the outer rock face breaks into connected buttresses and small reentrants.
    r0=np.sqrt(((x-cen)/wid)**2+along**4)
    r=r0+smooth((r0-.46)/.43)*(.13*fine+.062*micro+.075*mid)
    val=land.copy()
    # Y62 at rim of underwater bed; shallow margin before the steep ice-scoured cliffs.
    bed=SEA-10*(1-smooth((r-.05)/.43))+1.3*fine*(1-smooth((r-.18)/.30))
    foot=smooth((r-.56)/(.17+.04*fine));wall=smooth((r-.74-.036*mid)/(.32+.09*fine));lip=smooth((r-1.09)/.37)
    ribs=(5*fine+2.5*micro)*smooth((r-.58)/.23)*(1-smooth((r-1.08)/.36))
    land=bed+foot*6+wall*(val-SEA-11)+lip*5+ribs
    land=np.where(r>=1.46,val,land)
    # Freeze an enclosed reservoir only. The gentle shelf gives ordinary dry neighbors exactly Y62.
    rd=np.full((H,W),1e4,np.float32);grade=np.zeros((H,W),np.float32)
    linekeys={}
    for name,points in routes.items():
        path=samples(points)
        # Fit the route to the actual snowfield. Only the nodes shared between branches,
        # the castle threshold, and measured external sockets carry fixed grades.
        px=np.clip(np.rint(path[:,0]).astype(int),0,W-1);pz=np.clip(np.rint(path[:,1]).astype(int),0,H-1)
        distance=np.r_[0,np.cumsum(np.hypot(np.diff(path[:,0]),np.diff(path[:,1])))]
        gr=np.interp(np.arange(int(distance[-1])+2),distance,land[pz,px])
        gr=np.convolve(np.pad(gr,(13,13),mode='edge'),np.hanning(27)/np.hanning(27).sum(),mode='valid')
        original=np.interp(distance,np.arange(len(gr)),gr);new=original.copy()
        fixed=[points[0],points[-1]]
        if name=='castle':fixed.extend([(745,512,116),(876,391,139),(876,369,139)])
        if name=='wind':fixed.extend([(929,795,91)])
        for xx0,zz0,y0 in fixed:
            j=np.argmin((path[:,0]-xx0)**2+(path[:,1]-zz0)**2)
            influence=smooth(1-np.abs(distance-distance[j])/70)
            new=new*(1-influence)+y0*influence
        path[:,2]=new;linekeys[name]=path
        for px,pz,y in path[::2].tolist()+[path[-1].tolist()]:
            ix=int(px);iz=int(pz);a=max(0,ix-20);b=min(W,ix+21);c=max(0,iz-20);e=min(H,iz+21)
            dist=np.hypot(x[c:e,a:b]-px,z[c:e,a:b]-pz);old=rd[c:e,a:b];sel=dist<old;grade[c:e,a:b][sel]=y;old[sel]=dist[sel]
    weight=smooth((20-rd)/14);land=land*(1-weight)+grade*weight
    # Bridgehead shoulders follow the bank. Keep the hollow under the arch open.
    for edge,sgn in [(BR[0],1),(BR[1],-1)]:
        u=(x-edge)*sgn;infl=smooth((12-abs(z-596))/5)*smooth((15-u)/14)*smooth((u+10)/8)
        land=land*(1-infl)+110*infl
    h=np.rint(land).astype('int16')
    lake=(r<.60)&(h<SEA)
    drynear=np.zeros_like(lake)
    for dz0,dx0 in ((1,0),(-1,0),(0,1),(0,-1)):drynear|=np.roll(lake,(dz0,dx0),(0,1))
    h[drynear&~lake]=SEA
    slope=np.hypot(*np.gradient(land))
    # classes: snow,stone,andesite,coarse dirt,grass,path,gravel,waterbed,tuff
    cold=1.05-1.25*smooth((z-700)/315)+.32*wide+.19*mid+.10*fine+.003*(h-100)
    stone=(slope>.88+.34*fine)|((mid+.4*fine>.74)&(h>102));rockpatch=wide+.65*mid+.38*fine
    t=np.where(cold+.2*fine>.20,0,np.where(wide+.6*mid>-.48,4,3));t=np.where(stone,np.select([rockpatch>.30,rockpatch<-.62],[2,8],default=1),t)
    path=rd<=4.14+.24*mid;verge=(rd<5.0+.45*fine)&~path
    # Compact ice lenses on shaded lower faces are solid rock-bound ice, not floating fluid.
    lens=(r>.68)&(r<1.14)&(h>SEA+2)&(h<84+6*fine)&(mid+.54*fine>.10)&(slope>.45)
    t=np.where(lens,9,t)
    scoured=(~stone)&(t==0)&(cold+.32*fine<.49)&(micro+.85*fine>.22)
    t=np.where(scoured,np.where(mid>0,6,3),t)
    t=np.where(verge,np.where(mid>.1,6,3),t);t=np.where(path,5,t);t=np.where(lake,7,t).astype('uint8')
    biome=np.zeros_like(t);biome[(z>735+100*mid)&(x<590+70*wide)]=1;biome[(z>777+84*mid)&(x>839+59*wide)]=2;biome[(h>157)&(m>43)]=3;biome[lake]=4
    # Anchor classes to actual 4x4 Minecraft biome cells (also provided to WP).
    biome[(x-150)**2/58**2+(z-1023)**2/54**2<1]=0  # T08 north-edge snowy_plains probe
    biome=np.repeat(np.repeat(biome[2::4,2::4],4,0),4,1)
    for fn,arr in {'heightmap_16bit':(h.astype('uint16')*257),'terrain_classes':t,'biome_classes':biome,'frozen_reservoir':lake.astype('uint8')*255}.items():Image.fromarray(arr).save(WP/(fn+'.png'))
    np.savez_compressed(WP/'terrain.npz',height=h,terrain=t,biome=biome,ice=lake,road=path,slope=slope.astype('float16'))
    np.savez_compressed(WP/'routes.npz',**linekeys)
    print('terrain Y',h.min(),h.max(),'ice',lake.sum(),'road',path.sum(),flush=True)
if __name__=='__main__':generate()

