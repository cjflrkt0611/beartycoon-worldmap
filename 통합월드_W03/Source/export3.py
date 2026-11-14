from shared import *
from terrain import arrays,STORE
from export import crown
from concurrent.futures import ProcessPoolExecutor
import shutil
from collections import defaultdict
Y=np.arange(-64,320,dtype='i2')[:,None]
NONAIR=np.array([n not in ('air','cave_air','void_air') for n in names])
def init():
    global M,shifts,tmap,tm,tpal,pier,ruin,needed,spill
    M=arrays();shifts={int(k):v for k,v in js(Q/'shift.json').items()}
    tm=mmap(E/'Sources/TM/voxels.npy');tpal=np.array(js(E/'palette_maps.json')['12'],dtype='u2')
    tmap=defaultdict(list);pier=mmap(STORE/'pier_bed.npy')
    for row in np.load(STORE/'trees.npy'):
        x,y,z,ht,k,se=map(int,row)
        if M['mode'][z,x] not in (3,4) and M['island'][z,x]!=11:continue
        y=int(M['elevation'][z,x])
        for cz in range((z-5)//16,(z+5)//16+1):
            for cx in range((x-5)//16,(x+5)//16+1):tmap[cx,cz].append((x,y,z,ht,k,se))
    # Re-site the original little shore ruin beside the new coastal path.
    obj=np.load(E/'objects.npy');obj=obj[(abs(obj[:,0]-3240)<=13)&(abs(obj[:,2]-4260)<=10)]
    ruin=defaultdict(list)
    cache={}
    for x,y,z in set(map(tuple,obj[:,:3].tolist())):
        if y<77:continue
        cc=x//16,z//16
        if cc not in cache:cache[cc]=volumes(getroot(W02,*cc))[0]
        k=int(cache[cc][y+64,z%16,x%16])
        if names[k] not in ('mossy_stone_bricks','stone_bricks','cracked_stone_bricks','cobblestone','mossy_cobblestone','dark_oak_planks','oak_log','dark_oak_log'):continue
        x,y,z=x-8,y-4,z-530
        ruin[x//16,z//16].append((x,y,z,k))
    spill=defaultdict(list)
    for x,z,g,w in np.load(STORE/'outlet.npy'):
        spill[x//16,z//16].append((x,z,g,w))
    needed=(M['mode'].reshape(375,16,375,16).any(axis=(1,3)))
    for cx,cz in set(tmap)|set(ruin):needed[cz,cx]=True
jsmap=js(E/'object_map.json')
def soil(v,zz,xx,h,skin,water=62):
    if not len(zz):return
    dep=h-Y
    sub=np.where(np.isin(skin,[getid('grass_block'),getid('dirt_path'),getid('podzol'),getid('mud'),getid('coarse_dirt')]),getid('dirt'),np.where(skin==getid('sand'),getid('sandstone'),getid('stone')))
    col=v[:,zz,xx]
    # Keep deep rock and any existing subsoil cavities below the cut.
    fill=np.where(dep>3,getid('stone'),np.where(dep>0,sub,skin))
    col=np.where(dep>=0,np.where((dep<=4)|(col==0)|(Y>=32),fill,col),np.where(Y<=water,getid('water'),0))
    col[0]=getid('bedrock');v[:,zz,xx]=col
def encode(root,v,b,orig,oldb):
    for sec in root['sections'][1][1]:
        sy=sec['Y'][1]+4;sv=slice(sy*16,sy*16+16);sb=slice(sy*4,sy*4+4)
        if not np.array_equal(v[sv],orig[sv]):sec['block_states']=(10,local(v[sv],states))
        if not np.array_equal(b[sb],oldb[sb]):sec['biomes']=(10,local(b[sb],biomes,False))
    top=384-np.argmax(NONAIR[v][::-1],axis=0);root['Heightmaps'][1]['WORLD_SURFACE']=(12,packed(top,9))
    return zlib.compress(serialize(root),4)
def edit(root,cx,cz):
    x0,z0=cx*16,cz*16;s=np.s_[z0:z0+16,x0:x0+16]
    mode=M['mode'][s];h=M['elevation'][s];skin=M['skin'][s];ids=M['island'][s]
    v,b=volumes(root);orig=v.copy();ob=b.copy()
    for tag in ('block_entities','fluid_ticks','block_ticks'):
        arr=root[tag][1][1];arr[:]=[e for e in arr if mode[e['z'][1]%16,e['x'][1]%16]==0]
    newbed=np.isin(mode,[1,4,5]);zz,xx=np.where(newbed);soil(v,zz,xx,h[zz,xx],skin[zz,xx])
    for k in np.unique(ids[ids>0]):
        dx,dz=shifts[k];r=getroot(W02,cx-dx//16,cz-dz//16);vv,bb=volumes(r);m=ids==k
        v[:,m]=vv[:,m];q=m[2::4,2::4];b[:,q]=bb[:,q]
        for tag in ('block_entities','fluid_ticks','block_ticks'):
            for e in r[tag][1][1]:
                if m[e['z'][1]%16,e['x'][1]%16]:
                    for key,d in [('x',dx),('z',dz)]:e[key]=(3,e[key][1]+d)
                    root[tag][1][1].append(e)
    mz,mx=np.where(mode==3)
    if len(mx):
        v[:,mz,mx]=tpal[tm[z0+mz-3350,x0+mx-1280]].T
        # Shape the small restored meadow, staying outside the original bridge and natural marsh water.
        mz,mx=np.where((mode==3)&(skin>0));soil(v,mz,mx,h[mz,mx],skin[mz,mx])
    q=np.isin(mode[2::4,2::4],[1,4])
    b[:,q]=M['bio'][s][2::4,2::4][q]
    for gx,gz,bg,wl in spill.get((cx,cz),[]):
        soil(v,np.array([gz%16]),np.array([gx%16]),np.array([bg]),np.array([getid('gravel')]),water=wl)
    zz,xx=np.where(mode==6)
    for lz,lx in zip(zz,xx):
        gx,gz=x0+lx,z0+lz;yy=int(h[lz,lx]);floor=yy+64
        if gz>3500:
            bg=int(pier[gz-3819]);soil(v,np.array([lz]),np.array([lx]),np.array([bg]),np.array([getid('gravel' if bg<62 else 'grass_block')]))
            support=(gx in [3447,3453] and gz in [3825,3838,3851,3863])
        else:
            bg=int(actual_ground[gz,gx]);support=(gx in [4025,4055,4085,4115] and gz in [2537,2543])
        v[floor,lz,lx]=getid('dark_oak_planks');v[floor+1:,lz,lx]=0
        if support and bg<yy:v[bg+65:floor,lz,lx]=getid('stripped_oak_log' if 'stripped_oak_log' in names else 'oak_log')
        if gz<3500 and gz in (2537,2543) and 4012<gx<4128:
            v[floor+1,lz,lx]=getid('oak_log') if gx%7==0 else getid('dark_oak_fence')
    # Native trees are preserved on islands. The new clumps grow on graded foothills and the academy meadow.
    for tx,ty,tz,ht,k,seed in tmap.get((cx,cz),[]):
        pts=crown(ht,k,seed);dx,dy,dz=pts.T;lx,lz=tx+dx-x0,tz+dz-z0
        ok=(lx>=0)&(lx<16)&(lz>=0)&(lz<16);lx,lz,ly=lx[ok],lz[ok],ty+dy[ok]+64
        island_tree=(tz>=4010 and tz<4480 and tx>=2580 and tx<3020 and M['island'][tz,tx]==11)
        ok=((ids[lz,lx]==11) if island_tree else ~np.isin(mode[lz,lx],[2,5,6]))&(v[ly,lz,lx]==0)&(Rglobal[z0+lz,x0+lx]<-32000)
        v[ly[ok],lz[ok],lx[ok]]=getid(['oak_leaves','spruce_leaves','birch_leaves'][k])
        if x0<=tx<x0+16 and z0<=tz<z0+16 and (mode[tz%16,tx%16] in [3,4] or island_tree):
            v[ty+65:ty+65+ht,tz%16,tx%16]=getid(['oak_log','spruce_log','birch_log'][k])
    zz,xx=np.where(np.isin(mode,[1,3,4])&(h>=62)&np.isin(skin,[getid('grass_block'),getid('podzol'),getid('mud')]))
    if len(zz):
        gx,gz=x0+xx,z0+zz;seed=(gx*73856093^gz*19349663)%997;hy=h[zz,xx]+65
        yes=(v[hy,zz,xx]==0)&(seed<35+24*(1+np.sin(gx/23+gz/57)))
        wet=skin[zz,xx]==getid('mud')
        flower=np.where(seed<3,getid('dandelion'),getid('short_grass'))
        v[hy[yes],zz[yes],xx[yes]]=np.where(wet,getid('fern'),flower)[yes]
    for gx,yy,gz,k in ruin.get((cx,cz),[]):
        lx,lz=gx%16,gz%16
        if k and yy>=73:
            below=yy+63
            while below>0 and names[v[below,lz,lx]] in ('air','short_grass','fern','dandelion','poppy'):
                v[below,lz,lx]=getid('stone');below-=1
            v[yy+64,lz,lx]=k
    return encode(root,v,b,orig,ob)
actual_ground=actual('ground');Rglobal=field('road')
def region(pair):
    rx,rz=pair;dest=W03/REG/f'r.{rx}.{rz}.mca';src=W02/REG/dest.name
    if not needed[rz*32:rz*32+32,rx*32:rx*32+32].any():
        shutil.copyfile(src,dest);return 0
    data=raw(W02,rx,rz);out=bytearray(data[:8192]);n=0
    for i in range(1024):
        record=payload(data,i)
        if record is None:continue
        cx,cz=rx*32+i%32,rz*32+i//32
        if needed[cz,cx]:
            record=edit(parse(zlib.decompress(record)),cx,cz);n+=1
        entry=struct.pack('>IB',len(record)+1,2)+record;entry+=bytes(-len(entry)%4096)
        out[4*i:4*i+4]=struct.pack('>I',len(out)//4096*256+len(entry)//4096);out.extend(entry)
    tmp=dest.with_suffix('.part');tmp.write_bytes(out);tmp.replace(dest);return n
def main():
    (W03/REG).mkdir(parents=True,exist_ok=True)
    for p in W02.rglob('*'):
        if p.is_file() and p.suffix!='.mca' and p.name not in ('level.dat','session.lock'):
            dest=W03/p.relative_to(W02);dest.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(p,dest)
    root=parse(gzip.decompress((W02/'level.dat').read_bytes()));root['Data'][1]['LevelName']=(8,'BearTycoon W03 | 6000 × 6000')
    (W03/'level.dat').write_bytes(gzip.compress(serialize(root),mtime=0))
    jobs=[(x,z) for z in range(12) for x in range(12)]
    if '--lookout' in sys.argv:jobs=[(5,7),(6,7),(6,8)]
    if '--roots' in sys.argv:
        m=arrays();a=np.load(STORE/'trees.npy');x,y,z=a[:,:3].T
        select=(~np.isin(m['mode'][z,x],[3,4])&(m['island'][z,x]!=11))|(m['elevation'][z,x]!=y)
        jobs=sorted({((int(x)+dx)//512,(int(z)+dz)//512) for x,y,z,*_ in a[select] for dx in (-5,5) for dz in (-5,5)})
    if '--resume' in sys.argv:jobs=[j for j in jobs if not (W03/REG/f'r.{j[0]}.{j[1]}.mca').exists()]
    with ProcessPoolExecutor(max_workers=7,initializer=init) as ex:
        for j,n in enumerate(ex.map(region,jobs)):
            if (j+1)%12==0:print('regions',j+1,'/',len(jobs),flush=True)
if __name__=='__main__':main()
