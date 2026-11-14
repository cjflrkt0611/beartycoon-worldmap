from shared import *
from collections import Counter,deque
from readback import NAT,AIR
from terrain import arrays
@lru_cache(maxsize=500)
def vox(cx,cz):return volumes(getroot(W03,cx,cz))[0]
def vcol(x,z):return vox(x//16,z//16)[:,z%16,x%16]
passable=np.array([n in ('air','cave_air','short_grass','fern','poppy','dandelion','short_dry_grass') for n in names])
def floor(x,z,expected):
    v=vcol(x,z);ys=np.arange(max(-62,expected-2),min(317,expected+2)+1);idx=ys+64
    hit=(~AIR[v[idx]])&~passable[v[idx]]&~np.isin(v[idx],[getid('water'),getid('lava')])&passable[v[idx+1]]&passable[v[idx+2]]
    ys=ys[hit];return int(ys[np.abs(ys-expected).argmin()]) if len(ys) else None
def paths():
    result={};samples=[]
    for r in js(Q/'routes.json')+[{'name':'B3 계곡 '+k,'xyz':js(QA/f'B3_valley_{k}.json')} for k in 'AB']:
        trace=[];err=Counter()
        for x,y,z in r['xyz']:
            real=floor(x,z,y)
            if real is None:err['head_or_floor']+=1;continue
            if trace:
                a,b,c=trace[-1];dx,dz=x-a,z-c
                if max(abs(dx),abs(dz))>1:err['gap']+=1
                if abs(b-real)>1:err['step']+=1
                if dx!=0 and dz!=0:
                    for u,w in [(a,z),(x,c)]:
                        mid=floor(u,w,round((real+b)/2))
                        if mid is not None and abs(mid-real)<=1 and abs(mid-b)<=1:
                            trace.append((u,mid,w));break
                    else:err['diagonal_corner']+=1
            trace.append((x,real,z))
        result[r['name']]={'centers':len(r['xyz']),'cardinal_positions':len(trace),'maximum_step':max(abs(a[1]-b[1]) for a,b in zip(trace[:-1],trace[1:])), 'errors':dict(err),'from_xyz':trace[0],'to_xyz':trace[-1]}
        samples+=trace
    (Q/'cardinal.csv').write_text(''.join(f'{x+.5},{z+.5},{y+1}\n' for x,y,z in sorted(set(samples))))
    qsave('walks.json',result);return result
def academy():
    tm=ROOT/SOURCES['TM'][0];obj=np.load(E/'objects.npy');obj=obj[(abs(obj[:,0]-1787)<115)&(abs(obj[:,2]-4430)<102)]
    pset=set(map(tuple,obj[:,:3].tolist()));ct=Counter();by={}
    @lru_cache(maxsize=192)
    def src(cx,cz):return volumes(getroot(tm,cx,cz))[0]
    @lru_cache(maxsize=192)
    def orig(cx,cz):return volumes(getroot(W02,cx,cz))[0]
    builds=[('본관',1792,4405,38,19),('도서관',1750,4480,23,16),('실습동',1840,4475,20,16),('서탑',1745,4398,10,10),('동탑',1836,4398,10,10)]
    for name,x,z,wx,wz in builds:
        stats=Counter()
        for gx,yy,gz in pset:
            if abs(gx-x)>wx or abs(gz-z)>wz:continue
            lx,lz=gx-1280,gz-3606
            a=orig(gx//16,gz//16)[yy+64,gz%16,gx%16];b=src(lx//16,lz//16)[yy+64,lz%16,lx%16];c=vcol(gx,gz)[yy+64]
            if a==b or a==0:continue
            stats['W02_added_solid_voxels']+=1
            if a==c:stats['same_as_proposal']+=1
            if c!=b and names[c] not in ('air','grass_block','stone','dirt','short_grass','fern','dandelion','dirt_path','gravel','oak_log','oak_leaves','birch_log','birch_leaves'):stats['residual_artificial']+=1
        by[name]=dict(stats);ct.update(stats)
    qsave('academy.json',{'measured_against':'TwinMarsh 04 original region NBT','buildings':by,'total':dict(ct)})
def sources():
    verified={};src=js(QA/'input_survey.json')['sources']
    for code,detail in src.items():
        p=ROOT/detail['path']/REG
        for n,expected in detail['regions'].items():assert digest((p/n).read_bytes())==expected
        verified[code]=len(detail['regions'])
    # Source-to-world observations using the actual coordinate transforms and saved NBT.
    check=[];trs=js(E/'transforms.json'); sx,sz=field('source_x'),field('source_z')
    for t in trs:
        k=t['id'];x0,z0,x1,z1=t['global_core_bbox_xz'];x,z=(x0+x1)//2,(z0+z1)//2
        own=field_owner()[z0:z1+1:5,x0:x1+1:5]
        yy,xx=np.where(own==k);j=np.argmin((xx*5+x0-x)**2+(yy*5+z0-z)**2)
        x,z=x0+int(xx[j])*5,z0+int(yy[j])*5
        lx,lz=int(sx[z,x]),int(sz[z,x])+(-256 if k==12 else 0);dx,dz=js(Q/'shift.json').get(str(k),[0,0])
        root=getroot(ROOT/SOURCES[t['code']][0],lx//16,lz//16)
        # Some native palettes use keys that predate integration. Count their true top block with their own lookup.
        h=-65;name='air'
        for sec in root['sections'][1][1]:
            if 'block_states' not in sec:continue
            bs=sec['block_states'][1];palette=bs['palette'][1][1]
            ar=decode(bs).reshape(16,16,16)[:,lz%16,lx%16]
            for j in range(16):
                n=palette[ar[j]]['Name'][1];y=sec['Y'][1]*16+j
                if y>h and n not in ['minecraft:air','minecraft:cave_air','minecraft:void_air']:h=y;name=n
        col=vcol(x+dx,z+dz);hy=int(np.where(~AIR[col])[0][-1]-64)
        check.append({'code':t['code'],'name':t['name'],'native_xyz':[lx,h,lz],'native_top':name,'W03_xyz':[x+dx,hy,z+dz],'W03_top':names[col[hy+64]]})
    qsave('sources.json',{'unchanged_native_region_hashes':verified,'true_native_cross_checks':check})
if __name__=='__main__':print(paths());academy();sources()
