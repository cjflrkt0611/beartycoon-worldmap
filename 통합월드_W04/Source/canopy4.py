from shared import *
from terrain import arrays
from export3 import encode
from readback import AIR
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
M=arrays();actual_h=mmap(Q/'actual/height.npy')
WOOD=np.array([n.endswith('_log') or n.endswith('_wood') or n.endswith('_leaves') for n in names])
SOLID=np.array([n not in ('air','cave_air','void_air','water','lava','short_grass','fern','short_dry_grass','snow','vine') and not w for n,w in zip(names,WOOD)])
@lru_cache(maxsize=8)
def record(rx,rz):return (Q/'view_cache'/f'{rx}_{rz}.bin').read_bytes()
@lru_cache(maxsize=256)
def cache(cx,cz):
    r=record(cx//32,cz//32);i=8*(cz%32*32+cx%32);off,le=struct.unpack('>II',r[i:i+8]);d=zlib.decompress(r[off:off+le])
    return np.frombuffer(d[:-16],dtype='<u2').reshape(-1,16,16)
def tile(pair):
    x0,z0=pair;xa,za=max(0,x0-16),max(0,z0-16);xb,zb=min(6000,x0+144),min(6000,z0+144)
    top=int(actual_h[za:zb,xa:xb].max())+1;yy=max(64,int(mmap(Q/'actual/ground.npy')[za:zb,xa:xb].min()))
    top=max(yy+2,top);arr=np.zeros((top-yy,zb-za,xb-xa),np.uint16)
    for cz in range(za//16,(zb-1)//16+1):
        for cx in range(xa//16,(xb-1)//16+1):
            v=cache(cx,cz);hi=min(len(v)+32,top)
            if hi>yy:arr[:hi-yy,cz*16-za:cz*16-za+16,cx*16-xa:cx*16-xa+16]=v[yy-32:hi-32]
    mask=WOOD[arr]
    if not mask.any():return np.empty((0,3),np.int16)
    labels,num=nd.label(mask)
    rooted=np.zeros(num+1,bool)
    root=mask[1:]&SOLID[arr[:-1]]
    rooted[np.unique(labels[1:][root])]=True
    for face in [labels[0],labels[-1],labels[:,:,0],labels[:,:,-1],labels[:,0],labels[:,-1]]:rooted[np.unique(face)]=True
    rooted[0]=True;orphan=~rooted[labels]
    # Limit to the central tile to avoid duplicate writes and to the neighborhood of actual cuts.
    use=mmap(Q/'canopy_cut_neighborhood.npy')[za:zb,xa:xb]
    orphan&=use[None];orphan[:,:,:x0-xa]=False;orphan[:,:,min(128+x0-xa,xb-xa):]=False
    orphan[:,:z0-za]=False;orphan[:,min(128+z0-za,zb-za):]=False
    y,z,x=np.where(orphan)
    return np.column_stack([x+xa,y+yy,z+za]).astype(np.int16)
def main():
    mode=M['mode'];beforeh=actual('height');beforeg=actual('ground')
    cut=np.isin(mode,[1,5])&(beforeh-beforeg>=3)
    near=nd.maximum_filter(cut,size=21)&(M['island']==0)
    np.save(Q/'canopy_cut_neighborhood.npy',near)
    jobs=[(x,z) for z in range(0,6000,128) for x in range(0,6000,128) if near[z:z+128,x:x+128].any()]
    out=[]
    with ProcessPoolExecutor(4) as pool:
        for i,a in enumerate(pool.map(tile,jobs)):
            if len(a):out.append(a)
            if (i+1)%120==0:print('canopy tiles',i+1,'/',len(jobs),flush=True)
    points=np.concatenate(out) if out else np.empty((0,3),np.int16)
    np.save(Q/'removed_canopy.npy',points)
    grouped=defaultdict(lambda:defaultdict(list))
    for x,y,z in points:grouped[x//512,z//512][(x//16,z//16)].append((x,y,z))
    for (rx,rz),chunkrows in grouped.items():
        source=raw(W04,rx,rz);dest=W04/REG/f'r.{rx}.{rz}.mca';out=bytearray(source[:8192])
        for i in range(1024):
            entry=payload(source,i)
            if entry is None:continue
            cx,cz=rx*32+i%32,rz*32+i//32
            if (cx,cz) in chunkrows:
                root=parse(zlib.decompress(entry));v,b=volumes(root);old=v.copy()
                for x,y,z in chunkrows[cx,cz]:v[y+64,z%16,x%16]=0
                entry=encode(root,v,b,old,b)
            chunk=struct.pack('>IB',len(entry)+1,2)+entry;chunk+=bytes(-len(chunk)%4096)
            out[4*i:4*i+4]=struct.pack('>I',len(out)//4096*256+len(chunk)//4096);out.extend(chunk)
        temp=dest.with_suffix('.part');temp.write_bytes(out);temp.replace(dest)
    qsave('canopy_cleanup.json',{'tiles_checked':len(jobs),'floating_wood_leaf_blocks_removed':len(points),'affected_regions':[list(map(int,k)) for k in grouped],'method':'Six-connected foliage/wood components, rooted in solid support; boundary-crossing components retained conservatively'})
    print(js(Q/'canopy_cleanup.json'))
if __name__=='__main__':main()
