"""Apply the W02 surface patch to actual W01 MCA records. Retain full native NBT and unchanged compressed chunks."""
from base import *
import shutil, math
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
def init():
    global M, H0, ROAD, TREES, WATER, AIR, LOOK, FLOATTOP, DOORS
    M={n:mmap(EDIT/(n+'.npy')) for n in ['zone','bed','surface','climate','renew','trail']}
    H0=field('height');ROAD=field('road');TREES={};DOORS=threshold_blocks()
    for cc,blocks in pier_blocks().items():DOORS.setdefault(cc,[]).extend(blocks)
    for row in np.load(EDIT/'trees_w02.npy'):
        x,y,z,ht,kind,seed=map(int,row)
        for cz in range((z-5)//16,(z+5)//16+1):
            for cx in range((x-5)//16,(x+5)//16+1):
                TREES.setdefault((cx,cz),[]).append((x,y,z,ht,kind,seed))
    LOOK={name:getid(name) for name in set(names)}; WATER=getid('water');AIR=getid('air')
    FLOATTOP=np.array([n not in ('air','cave_air','void_air') for n in names])
@lru_cache(maxsize=1024)
def crown(ht,k,seed):
    seed%=23; ans=[]
    if k==3:return ans
    for dy in range(1,ht+2):
        if k==1:
            w=(ht-dy)*.34+1.2
            if dy<ht*.24:continue
            if (ht-dy)%3==2:w-=.65
        else:
            c=ht*.68;v=(dy-c)/(max(2,ht*.39))
            if abs(v)>=1:continue
            w=(2.3+ht*.20 if k!=4 else 2.4)*math.sqrt(1-v*v)
        w=min(w,4.7)
        for dz in range(-5,6):
            for dx in range(-5,6):
                a=math.atan2(dz,dx); edge=w*(.93+.10*math.sin(3*a+seed)+.07*math.cos(2*a-seed))
                if (dx-.4*math.sin(seed))**2+(dz-.38*math.cos(seed))**2<=edge**2:ans.append((dx,dy,dz))
    return np.array(ans,np.int16).reshape(-1,3)
def paint(root,cx,cz):
    z0,x0=cz*16,cx*16; sl=np.s_[z0:z0+16,x0:x0+16]; mask=M['zone'][sl]>0
    v,b=volumes(root); orig=v.copy(); ob=b.copy()
    zz,xx=np.where(mask); h=M['bed'][sl][mask].astype(int); old=H0[sl][mask].astype(int)
    skin=M['surface'][sl][mask].copy(); renew=M['renew'][sl][mask].astype(bool)
    # Submerged surfaces receive alluvium even when the envelope overlaps grassland.
    wet=h<62; skin[wet&np.isin(skin,[LOOK['grass_block'],LOOK['coarse_dirt'],LOOK['podzol'],LOOK['dirt_path']])]=LOOK['gravel']
    col=v[:,zz,xx].copy()
    miny=max(-63,int(min(h.min(),old.min()))-5)
    maxy=min(319,max(int(np.where(col!=0)[0].max()-64),int(h.max())+15,62))
    ys=np.arange(miny,maxy+1)[:,None]; dep=h-ys
    sub=np.where(np.isin(skin,[LOOK['grass_block'],LOOK['podzol'],LOOK['dirt_path'],LOOK['coarse_dirt'],LOOK['mud']]),LOOK['dirt'],np.where(skin==LOOK['sand'],LOOK['sandstone'],LOOK['stone']))
    block=np.where(dep>3,LOOK['stone'],np.where(dep>0,sub,skin))
    sky=np.broadcast_to(np.where(ys<=62,WATER,AIR),dep.shape).copy()
    # Feathered margins translate the old canopy and herbs with the terrain.
    keep=(~renew)&(old>=62)&(~wet)
    if keep.any():
        src_y=np.clip(ys+old-h+64,0,383)
        keepvals=np.take_along_axis(col,src_y,axis=0)
        sky[:,keep]=keepvals[:,keep]
    repl=np.where(dep>=0,block,sky)
    # Preserve deeper W01 rock, including bedrock.
    repl=np.where(ys<np.minimum(old,h)-4,col[miny+64:maxy+65],repl)
    v[miny+64:maxy+65,zz,xx]=repl
    surface=M['surface'][sl]; height=M['bed'][sl];renew2=M['renew'][sl]>0;trail=M['trail'][sl]>0
    for tx,ty,tz,ht,k,seed in TREES.get((cx,cz),[]):
        log=['oak_log','spruce_log','birch_log','oak_log','oak_log'][k]
        leaf=['oak_leaves','spruce_leaves','birch_leaves','','oak_leaves'][k]
        if k!=3:
            shape=crown(ht,k,seed%23);dx,dy,dz=shape.T
            lx,ly,lz=tx+dx-x0,ty+dy+64,tz+dz-z0
            valid=(lx>=0)&(lx<16)&(lz>=0)&(lz<16)
            lx,ly,lz=lx[valid],ly[valid],lz[valid];ok=renew2[lz,lx]&~trail[lz,lx]&(v[ly,lz,lx]==0)
            v[ly[ok],lz[ok],lx[ok]]=LOOK[leaf]
        if x0<=tx<x0+16 and z0<=tz<z0+16:
            v[ty+65:ty+ht+65,tz-z0,tx-x0]=LOOK[log]
    # Species and undergrowth depend on wetness, substrate, climate and patch density.
    az,ax=np.mgrid[z0:z0+16,x0:x0+16]
    seed=((ax*73856093)^(az*19349663))%1009; yy=height+65
    z,x=np.mgrid[:16,:16]; allowed=renew2&~trail&(height>=62)&(v[yy,z,x]==0)
    veg=np.zeros_like(height)
    green=np.isin(surface,[LOOK['grass_block'],LOOK['podzol'],LOOK['coarse_dirt'],LOOK['mud']])
    vegetation=(np.sin(ax/35+az/59)+np.cos(az/49-ax/73)+2)/4
    dry=np.isin(M['zone'][sl],[7,8]); damp=np.isin(M['zone'][sl],[9,10,11])
    veg[green&(seed<12+vegetation*72)]=LOOK['short_grass']
    veg[green&damp&(seed<vegetation*63)]=LOOK['fern']
    veg[green&dry&(seed<vegetation*88)]=LOOK['short_dry_grass']
    veg[(surface==LOOK['sand'])&(seed<6)&dry]=LOOK['dead_bush']
    # Sugar cane only on supported shoreline with a real Y62 water neighbor.
    adj=np.zeros((16,16),bool)
    if np.any(allowed&(height==62)&damp):
        for dz,dx in [(1,0),(-1,0),(0,1),(0,-1)]:
            adj|=M['bed'][np.clip(az+dz,0,5999),np.clip(ax+dx,0,5999)]<62
        reed=allowed&adj&(height==62)&damp&np.isin(surface,[LOOK['grass_block'],LOOK['mud'],LOOK['sand'],LOOK['dirt']])&(seed<330)
        veg[reed]=LOOK['sugar_cane']
    pick=allowed&(veg>0)
    v[yy[pick],z[pick],x[pick]]=veg[pick]
    # A quart biome is protected if any native / locked column lies in the quart.
    qok=renew2.reshape(4,4,4,4).all(axis=(1,3))
    climate=M['climate'][sl][2::4,2::4]; b[:,qok]=climate[qok]
    for xx,yy,zz,k in DOORS.get((cx,cz),[]):
        v[yy+64,zz%16,xx%16]=k
    if np.array_equal(v,orig) and np.array_equal(b,ob):return None
    for sec in root['sections'][1][1]:
        sy=sec['Y'][1]+4; sv=np.s_[16*sy:16*sy+16];sb=np.s_[4*sy:4*sy+4]
        if not np.array_equal(orig[sv],v[sv]):sec['block_states']=(10,local(v[sv],states))
        if not np.array_equal(ob[sb],b[sb]):sec['biomes']=(10,local(b[sb],biomes,False))
    top=384-np.argmax(FLOATTOP[v][::-1],axis=0)
    root['Heightmaps'][1]['WORLD_SURFACE']=(12,packed(top,9))
    return zlib.compress(serialize(root),5)
def region(pair):
    rx,rz=pair;fname=f'r.{rx}.{rz}.mca';src=OLD/REG/fname; dest=NEW/REG/fname
    raw=src.read_bytes();changed=[]
    if np.any(M['zone'][rz*512:rz*512+512,rx*512:rx*512+512]):
        out=bytearray(raw[:8192])
        for i in range(1024):
            record=payload(raw,i)
            if record is None:continue
            cx=rx*32+i%32;cz=rz*32+i//32
            if np.any(M['zone'][cz*16:cz*16+16,cx*16:cx*16+16]):
                new=paint(parse(zlib.decompress(record)),cx,cz)
                if new:record=new;changed.append(i)
            part=struct.pack('>IB',len(record)+1,2)+record;part+=bytes(-len(part)%4096)
            out[4*i:4*i+4]=struct.pack('>I',len(out)//4096*256+len(part)//4096)
            out.extend(part)
        raw2=out if changed else raw
    else:raw2=raw
    temp=dest.with_suffix('.partial');temp.write_bytes(raw2);temp.replace(dest)
    meta={'region':list(pair),'changed_slots':changed,'W01':digest(raw),'W02':digest(raw2)}
    save(QA/'regions'/(fname+'.json'),meta)
    return len(changed)
def main():
    (NEW/REG).mkdir(exist_ok=True,parents=True);(QA/'regions').mkdir(exist_ok=True)
    for path in OLD.rglob('*'):
        if path.is_file() and path.suffix!='.mca' and path.name not in ['session.lock','README_KO.txt','level.dat']:
            target=NEW/path.relative_to(OLD);target.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(path,target)
    level=parse(gzip.decompress((OLD/'level.dat').read_bytes()));level['Data'][1]['LevelName']=(8,'BearTycoon W02 | 6000 × 6000')
    (NEW/'level.dat').write_bytes(gzip.compress(serialize(level),mtime=0))
    jobs=[(x,z) for z in range(12) for x in range(12)]
    if '--doors' in sys.argv:jobs=sorted({(cx//32,cz//32) for cx,cz in set(threshold_blocks())|set(pier_blocks())})
    if '--shelf' in sys.argv:jobs=[(x,z) for x,z in jobs if x>=5 and z>=8]
    with ProcessPoolExecutor(max_workers=7,initializer=init) as ex:
        for i,n in enumerate(ex.map(region,jobs)):
            if (i+1)%12==0:print('export',i+1,'/ 144',flush=True)
if __name__=='__main__':main()
