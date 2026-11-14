from shared import *
from readback import AIR,NAT,WET
from terrain import arrays,STORE
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
A3=Q/'actual';CACHE=Q/'view_cache';A3.mkdir(exist_ok=True);CACHE.mkdir(exist_ok=True)
SIZES={'height':'i2','ground':'i2','topid':'u2','biome':'u1','fluid':'i2'}
def readregion(pair):
    rx,rz=pair;old=raw(W02,rx,rz);new=raw(W04,rx,rz);expected=js(QA/'regions'/f'r.{rx}.{rz}.mca.json')['W02'];assert digest(old)==expected
    shape=(min(512,6000-rz*512),min(512,6000-rx*512));dst={k:np.zeros(shape,dt) for k,dt in SIZES.items()}
    co=Counter();buf=bytearray(8192);M=arrays();shifts={int(k):v for k,v in js(Q/'shift.json').items()}
    spill=np.load(STORE/'outlet.npy')
    zz,xx=np.mgrid[:16,:16];water=np.array([n=='water' for n in names]);tm=mmap(E/'Sources/TM/voxels.npy');tpal=np.array(js(E/'palette_maps.json')['12'])
    for i in range(1024):
        r=payload(new,i);prev=payload(old,i)
        if r is None:assert prev is None;continue
        cx,cz=rx*32+i%32,rz*32+i//32;root=parse(zlib.decompress(r));assert (root['xPos'][1],root['zPos'][1])==(cx,cz)
        v,b=volumes(root);co['chunks']+=1
        h=(319-np.argmax((~AIR[v])[::-1],axis=0)).astype('i2');g=(319-np.argmax(NAT[v][::-1],axis=0)).astype('i2')
        wet=WET[v];f=np.where(wet.any(0),319-np.argmax(wet[::-1],axis=0),-64)
        sl=np.s_[i//32*16:i//32*16+16,i%32*16:i%32*16+16];abs_s=np.s_[cz*16:cz*16+16,cx*16:cx*16+16]
        for k,val in [('height',h),('ground',g),('topid',v[h+64,zz,xx]),('biome',b[32].repeat(4,0).repeat(4,1)),('fluid',f)]:dst[k][sl]=val
        hm=np.asarray(root['Heightmaps'][1]['WORLD_SURFACE'][1],np.int64).view('u8');hv=((hm[:,None]>>(np.arange(7,dtype='u8')*9))&511).ravel()[:256].reshape(16,16)
        co['height_errors']+=int((hv!=h+65).sum())
        if r!=prev:
            co['changed_chunks']+=1;mode=M['mode'][abs_s];island=M['island'][abs_s]
            ov,_=volumes(parse(zlib.decompress(prev)));diff=(v!=ov)
            co['different_blocks']+=int(diff.sum());co['different_columns']+=int(diff.any(0).sum())
            co['new_unsupported_water']+=int(((water[v[1:]]&AIR[v[:-1]])&~(water[ov[1:]]&AIR[ov[:-1]])).sum())
            for k in np.unique(island[island>0]):
                dx,dz=shifts[k];mask=island==k;sroot=getroot(W02,cx-dx//16,cz-dz//16);vv,bb=volumes(sroot)
                co['island_copied_columns']+=int(mask.sum());dif=(v[:,mask]!=vv[:,mask])
                extra=(k==11)&np.isin(v[:,mask],[getid(n) for n in ('birch_leaves','oak_leaves','birch_log','oak_log')])&np.isin(vv[:,mask],[0,getid('short_grass'),getid('fern')])
                if k==10:
                    local_spill=spill[(spill[:,0]//16==cx)&(spill[:,1]//16==cz)]
                    used=np.zeros((16,16),bool)
                    for ax,az,bg,wl in local_spill:
                        lx,lz=ax%16,az%16
                        assert g[lz,lx]==bg and h[lz,lx]==max(wl,bg)
                        assert np.all(water[v[bg+65:wl+65,lz,lx]]) and np.all(AIR[v[max(wl,bg)+65:,lz,lx]])
                        used[lz,lx]=True;co['outlet_verified_columns']+=1
                    co['outlet_changed_voxels']+=int(dif[:,used[mask]].sum());dif[:,used[mask]]=False
                co['island_new_vegetation']+=int((dif&extra).sum());co['island_voxel_errors']+=int((dif&~extra).sum())
            mz,mx=np.where(mode==3)
            if len(mx):
                tv=tpal[tm[cz*16+mz-3350,cx*16+mx-1280]].T
                forbidden=np.array([('bricks' in n or 'glass' in n or 'planks' in n or 'stairs' in n or 'slab' in n or 'wall' in n) for n in names])
                co['academy_columns']+=len(mx);co['academy_extra_masonry']+=int((forbidden[v[:,mz,mx]]&(v[:,mz,mx]!=tv)).sum())
        if True:
            # Whole saved voxels from Y32 upward. Camera stays above the water surface.
            top=int(h.max());dat=v[96:top+65].astype('<u2').tobytes()+b[32].astype('u1').tobytes()
            if buf is None:buf=bytearray(8192)
            comp=zlib.compress(dat,1);buf[i*8:i*8+8]=struct.pack('>II',len(buf),len(comp));buf.extend(comp)
    (CACHE/f'{rx}_{rz}.bin').write_bytes(buf)
    for k in SIZES:
        arr=np.load(A3/(k+'.npy'),mmap_mode='r+');arr[rz*512:rz*512+shape[0],rx*512:rx*512+shape[1]]=dst[k]
    co['zero_height_columns']=int((dst['height']<=-64).sum())
    return dict(co)
def main():
    for k,dt in SIZES.items():np.lib.format.open_memmap(A3/(k+'.npy'),mode='w+',shape=(6000,6000),dtype=dt)
    jobs=[(x,z) for z in range(12) for x in range(12)];tot=Counter()
    with ProcessPoolExecutor(max_workers=7) as ex:
        for j,c in enumerate(ex.map(readregion,jobs)):
            tot.update(c)
            if (j+1)%12==0:print('saved regions',j+1,'/144',flush=True)
    qsave('readback.json',dict(tot));print(dict(tot))
if __name__=='__main__':main()
