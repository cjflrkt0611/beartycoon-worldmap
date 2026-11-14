from shared import *
from scipy.interpolate import PchipInterpolator
import heapq, math
G=actual('ground');H=actual('height');F=actual('fluid');R=field('road');O=field_owner()
STORE_PATH=OUT3/'Editing'
def poly(points):
    a=np.asarray(points,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    p=np.rint(PchipInterpolator(t,a,axis=0)(np.linspace(0,t[-1],int(t[-1]*2)+1))).astype(int)
    return p[np.r_[True,np.any(np.diff(p,axis=0),axis=1)]]
def fill_old(M):
    for i in [3,18]:
        p=np.asarray(js(E/'routes.json')[i]['points_xz'])
        if i==18:p=p[p[:,0]>=2500]
        (x0,z0),(x1,z1)=p.min(0)-30,p.max(0)+31
        s=np.s_[z0:z1,x0:x1];z,x=np.mgrid[z0:z1,x0:x1]
        dist=cKDTree(p).query(np.stack([x,z],axis=-1))[0]
        old=(dist<14)&(R[s]>-32000)&(O[s]==0)
        ok=~nd.binary_dilation(old,iterations=2);g=G[s].astype(float); smooth=nd.gaussian_filter(g*ok,7)/np.maximum(.001,nd.gaussian_filter(ok.astype(float),7))
        use=old&(M['mode'][s]==0)
        # Discard obsolete roads and all their scarps, reconstruct ground from both shoulders.
        M['mode'][s][use]=1;v=M['elevation'][s];v[use]=smooth.round()[use]
        M['skin'][s][use]=np.where(v<62,getid('gravel'),getid('grass_block'))[use];M['bio'][s][use]=np.where(v<62,9,0)[use]
def current(M,x,z):
    return np.where(M['mode'][z,x]>0,M['elevation'][z,x],G[z,x])
def windy():
    a=(4710,1293);end=(4364,2554)
    step=4;x0,x1=4040,4952;z0,z1=1288,2584
    g=G[z0:z1:step,x0:x1:step].astype(float);h=H[z0:z1:step,x0:x1:step].astype(float)
    rough=nd.maximum_filter(g,3)-nd.minimum_filter(g,3); wall=np.maximum(0,g-93)
    friction=1+.15*rough+.14*wall+.05*np.minimum(15,h-g)+1.8*(g<64)
    st=((a[1]-z0)//step,round((a[0]-x0)/step));en=(round((end[1]-z0)/step),round((end[0]-x0)/step))
    q=[(0,st)];score={st:0};parent={};visited=set()
    while q:
        _,p=heapq.heappop(q)
        if p==en:break
        if p in visited:continue
        visited.add(p)
        for dz,dx in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            zz,xx=p[0]+dz,p[1]+dx;n=(zz,xx)
            if not(0<=zz<g.shape[0] and 0<=xx<g.shape[1]):continue
            c=score[p]+math.hypot(dx,dz)*friction[n]+1.7*abs(g[p]-g[n])
            if c<score.get(n,1e30):score[n]=c;parent[n]=p;heapq.heappush(q,(c+math.dist(n,en),n))
    line=[en]
    while line[-1]!=st:line.append(parent[line[-1]])
    pts=np.array([(x0+x*step,z0+z*step) for z,x in line[::-1]],float)
    pts=nd.gaussian_filter1d(pts,2.5,axis=0);pts=np.vstack([a,pts[3:-3:5],end]);return poly(pts)
def route(M,label,p,width=3,deck=None):
    x,z=p.T;y0=current(M,x,z);yy=nd.gaussian_filter1d(y0.astype(float),9)
    yy[0],yy[-1]=y0[0],y0[-1]
    if deck is not None:
        a,b,lvl=deck;sel=(x>=a)&(x<=b); yy=np.maximum(yy,lvl-np.maximum.reduce([a-x,x-b,np.zeros(len(x))])*.19);yy[sel]=lvl
    for _ in range(3):
        for j in range(1,len(p)):yy[j]=np.clip(yy[j],yy[j-1]-.43,yy[j-1]+.43)
        for j in range(len(p)-2,-1,-1):yy[j]=np.clip(yy[j],yy[j+1]-.43,yy[j+1]+.43)
    hh=np.rint(yy).astype(int)
    # Use continuous local nearest-distance grades at bends, including both shoulders.
    (x0,z0),(x1,z1)=p.min(0)-19,p.max(0)+20;s=np.s_[z0:z1,x0:x1];az,ax=np.mgrid[z0:z1,x0:x1]
    d,near=cKDTree(p).query(np.stack([ax,az],axis=-1));road=d<=width+.25
    old=current(M,ax,az);blend=ease((width+12-d)/12)
    target=np.rint(old+(hh[near]-old)*blend);target[road]=hh[near][road]
    shoulder=(d<width+12)&~road&(old>=62)&(target!=old)
    if deck:
        a,b,lvl=deck;spann=(ax>=a)&(ax<=b);shoulder&=~spann
    M['mode'][s][shoulder]=1;M['elevation'][s][shoulder]=target[shoulder];M['skin'][s][shoulder]=getid('grass_block');M['bio'][s][shoulder]=0
    M['mode'][s][road]=5;M['elevation'][s][road]=target[road]
    rough=(d>width-1)&((np.sin(ax*.51+az*.19)+np.cos(az*.61))>.64)
    M['skin'][s][road]=np.where(rough,getid('coarse_dirt'),getid('dirt_path'))[road]
    if deck:
        span=road&spann;M['mode'][s][span]=6;M['skin'][s][span]=getid('dark_oak_planks')
    return {'name':label,'xyz':np.column_stack([x,hh,z]).tolist(),'width':2*width+1}
def build_roads(M):
    fill_old(M)
    inland=poly([(3826,2564),(3848,2570),(3883,2553),(3925,2529),(3970,2536),(3994,2540),(4140,2540),(4173,2546),(4204,2562),(4250,2575),(4295,2565),(4331,2554),(4364,2554)])
    routes=[route(M,'로비 북동문–강 다리–바람 계곡',inland,3,(4006,4135,71))]
    routes.append(route(M,'툰드라 남동문–바람 고개–계곡',windy(),3))
    path=poly([(2492,3748),(2540,3796),(2600,3814),(2660,3799),(2725,3756),(2790,3730),(2857,3742),(2935,3762),(2998,3746),(3055,3726),(3116,3742),(3190,3763),(3250,3748),(3330,3765),(3395,3790),(3450,3808),(3450,3818)])
    routes.append(route(M,'로비 남부–해안 초지–잔교',path,3))
    # Restore the shelter above the water with a proper landing; the old south road ended at the displaced cape.
    zz=np.arange(3819,3866);xx=np.full_like(zz,3450);p=np.column_stack([xx,zz])
    start=int(M['elevation'][3818,3450]);ht=np.rint(np.interp(zz,[3819,3830,3850,3865],[start,66,66,63])).astype(int)
    for z,y in zip(zz,ht):
        M['mode'][z,3447:3454]=6;M['skin'][z,3447:3454]=getid('dark_oak_planks');M['elevation'][z,3447:3454]=y
    routes.append({'name':'남부 잔교','xyz':np.column_stack([xx,ht,zz]).tolist(),'width':7})
    # Save the nearby seabed cross-section for the open space below the pier.
    bed=M['elevation'][3819:3866,3442].copy()
    np.save(STORE_PATH/'pier_bed.npy',bed)
    # Rim walk follows the upper surface from an existing track toward a break in the trees.
    zz,xx=np.where((R[3100:3350,2960:3230]>-32000)|(actual('topid')[3100:3350,2960:3230]==getid('dirt_path')))
    if len(xx):j=np.argmin((xx+2960-3090)**2+(zz+3100-3260)**2);a=(xx[j]+2960,zz[j]+3100)
    else:a=(3076,3214)
    rim=poly([a,(3103,3310),(3146,3357),(3140,3420),(3106,3477),(3075,3540),(3083,3584),(3059,3628)])
    routes.append(route(M,'로비 고원 남쪽 전망길',rim,2))
    qsave('routes.json',routes)

