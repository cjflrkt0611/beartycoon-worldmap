"""Move four island volumes from read-only W05, using the measured owner mask."""
from terrain_io import *
from base import biomes
from functools import lru_cache
from collections import Counter
actual=ROOT/'통합월드_W05/QA/actual'
shift={11:(64,96),10:(32,160),9:(-16,176),8:(-16,128)}
owner=np.load(OUT/'Editing/01_owner_W05.npz')['mask']
g=np.load(actual/'ground.npy',mmap_mode='r')
dest=np.zeros_like(owner)
for k,(dx,dz) in shift.items():
    z,x=np.where(owner==k)
    assert np.all((owner[z+dz,x+dx]==0)|(owner[z+dz,x+dx]==k))
    assert not dest[z+dz,x+dx].any()
    dest[z+dz,x+dx]=k
@lru_cache(24)
def source(rx,rz):
    return region_path(OLD,rx,rz).read_bytes()
def get(cx,cz):
    return chunk(source(cx//32,cz//32),cz%32*32+cx%32)
def run():
    used=(np.isin(owner,list(shift))|(dest>0)).reshape(375,16,375,16).any(axis=(1,3))
    rows=[]; totals=Counter()
    for rz,rx in sorted(set((z//32,x//32) for z,x in zip(*np.where(used)))):
        path=region_path(WORLD,rx,rz);raw=path.read_bytes();buf=bytearray(raw[:8192]);expected={}
        for i in range(1024):
            cx,cz=rx*32+i%32,rz*32+i//32; rec=payload(raw,i)
            if rec is None:continue
            if used[cz,cx]:
                sl=np.s_[cz*16:cz*16+16,cx*16:cx*16+16]; target=dest[sl]; old=np.isin(owner[sl],list(shift))
                root=chunk(raw,i);v,b=volumes(root);a=v.copy();ob=b.copy()
                for tag in ('block_entities','fluid_ticks','block_ticks'):
                    arr=root[tag][1][1];arr[:]=[e for e in arr if not (old|target.astype(bool))[e['z'][1]%16,e['x'][1]%16]]
                vacant=old&(target==0)
                if vacant.any():
                    z,x=np.where(vacant); gx=cx*16+x;gz=cz*16+z
                    # Bathymetry transitions at the edge of the former island envelope.
                    bed=np.rint(37+4*np.sin(gx/69+gz/127)+2*np.cos(gz/39)).astype(int)
                    for j,(lz,lx) in enumerate(zip(z,x)):
                        y=bed[j]+64;c=v[:,lz,lx];c[75:y]=getid('stone');c[y:y+1]=getid('gravel');c[y+1:127]=getid('water');c[127:]=0
                    b[:,vacant[2::4,2::4]]=biomes.index('minecraft:ocean') if 'minecraft:ocean' in biomes else int(np.load(actual/'biome.npy',mmap_mode='r')[5000,4200])
                for k in np.unique(target[target>0]):
                    dx,dz=shift[k];m=target==k;r=get(cx-dx//16,cz-dz//16);vv,bb=volumes(r)
                    v[:,m]=vv[:,m];q=m[2::4,2::4];b[:,q]=bb[:,q]
                    for tag in ('block_entities','block_ticks','fluid_ticks'):
                        for e in r[tag][1][1]:
                            if m[e['z'][1]%16,e['x'][1]%16]:
                                e['x']=(3,e['x'][1]+dx);e['z']=(3,e['z'][1]+dz);root[tag][1][1].append(e)
                    totals[int(k)]+=int(m.sum())
                for s in root['sections'][1][1]:
                    n=s['Y'][1]+4;sv=slice(n*16,n*16+16);sb=slice(n*4,n*4+4)
                    if not np.array_equal(a[sv],v[sv]):s['block_states']=(10,local(v[sv],states))
                    if not np.array_equal(b[sb],ob[sb]):s['biomes']=(10,local(b[sb],biomes,False))
                root['Heightmaps'][1]['WORLD_SURFACE']=(12,packed(384-np.argmax((v!=0)[::-1],axis=0),9))
                rec=zlib.compress(serialize(root),4);expected[i]=(digest(v),digest(b));rows.append([int(cx),int(cz),int((v!=a).sum())])
            entry=struct.pack('>IB',len(rec)+1,2)+rec;entry+=bytes(-len(entry)%4096)
            buf[i*4:i*4+4]=struct.pack('>I',(len(buf)//4096<<8)+len(entry)//4096);buf.extend(entry)
        tmp=path.with_suffix('.stage02');tmp.write_bytes(buf);check=tmp.read_bytes()
        for i,ds in expected.items():
            v,b=volumes(chunk(check,i));assert (digest(v),digest(b))==ds
        assert raw==path.read_bytes();tmp.replace(path)
    (OUT/'QA/02_섬이동_청크.json').write_text(json.dumps(dict(chunks=rows,shift=shift,columns=totals)),encoding='utf8')
if __name__=='__main__':run()

