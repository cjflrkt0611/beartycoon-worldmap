from base import *
import heapq, math
from scipy.ndimage import distance_transform_edt, gaussian_filter1d, binary_dilation

def map_rw(n):return np.load(EDIT/(n+'.npy'),mmap_mode='r+')
def access(f,h,zone,roads,obstacles):
    x,y,z=f['center']; start=(x,z-f['size'][1]//2-3)
    for margin in (430,760):
        x0,z0=start[0]-margin,start[1]-margin
        sl=np.s_[z0:z0+2*margin+1,x0:x0+2*margin+1]
        floor=h[sl]; route=roads[sl]>-32000
        blocked=(floor<63)|(field('owner')[sl]!=0)|obstacles[sl]
        blocked=binary_dilation(blocked,iterations=2)&~route
        sz,sx=margin,margin
        queue=[(0.,sz,sx)]; seen=set();parent={};cost={(sz,sx):0.}
        while queue:
            val,zz,xx=heapq.heappop(queue)
            if (zz,xx) in seen:continue
            seen.add((zz,xx))
            if route[zz,xx]:
                path=[(zz,xx)]
                while path[-1]!=(sz,sx):path.append(parent[path[-1]])
                return np.array([(px+x0,pz+z0) for pz,px in reversed(path)])
            for dx,dz in [(2,0),(-2,0),(0,2),(0,-2),(2,2),(2,-2),(-2,2),(-2,-2)]:
                nx,nz=xx+dx,zz+dz
                if not 0<nx<floor.shape[1]-1 or not 0<nz<floor.shape[0]-1:continue
                if blocked[nz,nx] or blocked[zz+dz//2,xx+dx//2]:continue
                dh=float(floor[nz,nx])-floor[zz,xx]
                cand=val+math.hypot(dx,dz)+dh*dh*1.4
                if cand<cost.get((nz,nx),1e30):
                    cost[nz,nx]=cand;parent[nz,nx]=(zz,xx);heapq.heappush(queue,(cand,nz,nx))
    raise RuntimeError('No dry path to '+f['name'])
def main():
    h=map_rw('bed');density=map_rw('density');renew=map_rw('renew');zone=map_rw('zone');skin=map_rw('surface')
    rd=field('road'); owner=field('owner'); ob=np.zeros(rd.shape,bool); objs=np.load(E/'objects.npy');ob[objs[:,2],objs[:,0]]=1
    trails=[]; track=stage('trail',h.shape,'u1')
    for f in js(QA/'input_survey.json')['existing_sites']:
        x,y,z=f['center'];w,d,_=f['size']
        path=access(f,h,zone,rd,ob)
        start=path[0]; end=path[-1]
        entry=np.array([[x,z-d//2-1],[x,z-d//2-2]])
        path=np.concatenate([entry,path]); mid=np.rint((path[1:]+path[:-1])/2).astype(int)
        path=np.stack((path[:-1],mid),axis=1).reshape(-1,2).tolist()+[end.tolist()]
        path=np.array(path);path=path[np.r_[True,(np.diff(path,axis=0)!=0).any(axis=1)]]
        joins=np.where(rd[path[:,1],path[:,0]]>-32000)[0]
        path=path[:int(joins[0])+1];end=path[-1]
        xx,zz=path.T
        prof=gaussian_filter1d(h[zz,xx].astype(float),3);prof[0]=y-1;prof[-1]=rd[end[1],end[0]]
        for j in range(len(prof)-2,-1,-1):prof[j]=np.clip(prof[j],prof[j+1]-.75,prof[j+1]+.75)
        prof[0]=y-1
        for j in range(1,len(prof)):prof[j]=np.clip(prof[j],prof[j-1]-.75,prof[j-1]+.75)
        prof[-1]=rd[end[1],end[0]]
        for j in range(len(prof)-2,-1,-1):prof[j]=np.clip(prof[j],prof[j+1]-.75,prof[j+1]+.75)
        prof=np.rint(prof).astype(int)
        x0,x1=xx.min()-10,xx.max()+11;z0,z1=zz.min()-10,zz.max()+11;s=np.s_[z0:z1,x0:x1]
        centers=np.zeros(h[s].shape,bool); centers[zz-z0,xx-x0]=1
        floors=np.zeros_like(centers,'i2');floors[zz-z0,xx-x0]=prof
        dist,inds=distance_transform_edt(~centers,return_indices=True); floors=floors[tuple(inds)]
        ok=(owner[s]==0)&~ob[s]&(rd[s]<-32000)
        radius=1.75+.42*np.sin(np.mgrid[z0:z1,x0:x1][0]/12)
        mask=(dist<=radius)&ok
        fade=np.clip(1-(dist-radius)/5,0,1)
        heights=np.rint(h[s]*(1-fade)+floors*fade)
        h[s][ok&(dist<radius+5)]=heights[ok&(dist<radius+5)]
        zone[s][ok&(dist<radius+5)&(zone[s]==0)]=5
        track[s][mask]=1;renew[s][ok&(dist<radius+2)]=1;density[s][dist<radius+7]=0
        skin[s][mask]=getid('dirt_path')
        measured=np.where(rd[zz,xx]>-32000,rd[zz,xx],h[zz,xx])
        trails.append({'site':f['name'],'centerline_xz':path.tolist(),'floor_y':measured.tolist(),'junction_xz':end.tolist(),'threshold_xyz':[x,y,z-d//2],'width':'3–5'})
    save(EDIT/'trails.json',trails)
    # Random sampling with deterministic patch density, independent of chunk edges.
    rng=np.random.default_rng(420211); trees=[]
    for z0 in range(0,6000,300):
        n=115000
        x=rng.integers(0,6000,n);z=rng.integers(z0,z0+300,n)
        accept=rng.random(n)<density[z,x]/(8000*(n/(300*6000)))
        for xx,zz in zip(x[accept],z[accept]):
            j=int(zone[zz,xx]);cold=j in (3,4);dry=j in (7,8);wet=j in (9,10,11)
            kind=int(rng.choice([1,1,1,2] if cold else [4,4,0] if dry else [0,2,0,4] if wet else [0,2,1,4]))
            if j in (1,2) and int(skin[zz,xx]) in (getid('coarse_dirt'),getid('andesite')) and rng.random()<.42:kind=3
            ht=int(rng.integers(5,12) if kind!=4 else rng.integers(2,5))
            trees.append((int(xx),int(h[zz,xx]),int(zz),ht,kind,int(rng.integers(32760))))
    # Minimum spacing varies by canopy, with no lattice of identical stems.
    cells={};out=[]
    for row in trees:
        x,y,z,ht,kind,seed=row;gx,gz=x//8,z//8
        if any((x-t[0])**2+(z-t[2])**2<(3+(ht+t[3])/6)**2 for yy in range(gz-1,gz+2) for xx in range(gx-1,gx+2) for t in cells.get((xx,yy),[])):continue
        cells.setdefault((gx,gz),[]).append(row);out.append(row)
    np.save(EDIT/'trees_w02.npy',np.asarray(out,'i2'))
    print('New tree/shrub objects',len(out),'side trails',[(t['site'],len(t['floor_y'])) for t in trails],flush=True)
if __name__=='__main__':main()
