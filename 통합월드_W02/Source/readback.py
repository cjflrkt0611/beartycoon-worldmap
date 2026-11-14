"""Independent paired save scan. Unmodified compressed records prove equivalence; changed records compare every locked voxel."""
from base import *
from audit_sources import NATURAL
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from collections import Counter
AIR=np.array([n in ('air','cave_air','void_air') for n in names]);NAT=np.array([n in NATURAL or n.endswith('_terracotta') for n in names])
WET=np.array([n in ('water','lava') for n in names]);water=np.array([n=='water' for n in names]);lava=np.array([n=='lava' for n in names]);sunlo=np.array([n=='sunflower' and p.get('Properties',{}).get('half')=='lower' for n,p in zip(names,pal)]);sunhi=np.array([n=='sunflower' and p.get('Properties',{}).get('half')=='upper' for n,p in zip(names,pal)])
srcwet=np.array([wet and p.get('Properties',{}).get('level','0')=='0' for wet,p in zip(WET,pal)])
soil=np.array([n in ['grass_block','dirt','coarse_dirt','rooted_dirt','podzol','moss_block'] for n in names])
def init():
    global owner, road, lock, zone, basis, doors, pier
    owner=field('owner');road=field('road');zone=mmap(EDIT/'zone.npy')
    lock=(owner!=0)|(road>-32000);obj=np.load(E/'objects.npy');lock[obj[:,2],obj[:,0]]=1
    basis={k:before(k) for k in ['height','ground','topid','biome']}
    doors=threshold_blocks();pier=pier_blocks()
@lru_cache(maxsize=7)
def raw_new(rx,rz):return (NEW/REG/f'r.{rx}.{rz}.mca').read_bytes()
@lru_cache(maxsize=48)
def neighbor(cx,cz):
    raw=raw_new(cx//32,cz//32)
    return volumes(parse(zlib.decompress(payload(raw,cz%32*32+cx%32))))[0]
def summary(v,b):
    h=(319-np.argmax((~AIR[v])[::-1],axis=0)).astype('i2')
    g=(319-np.argmax(NAT[v][::-1],axis=0)).astype('i2')
    z,x=np.mgrid[:16,:16]
    return {'height':h,'ground':g,'topid':v[h+64,z,x],'biome':b[32].repeat(4,axis=0).repeat(4,axis=1)}
def verify_region(pair):
    rx,rz=pair; filename=f'r.{rx}.{rz}.mca'; meta=js(QA/'regions'/(filename+'.json'))
    old=(OLD/REG/filename).read_bytes();new=raw_new(rx,rz)
    assert digest(old)==meta['W01'] and digest(new)==meta['W02']
    baseline_meta=js(BASE/f'QA/region_done/{rx}_{rz}.json')
    assert digest(old)==baseline_meta['sha256']
    sh=(min(512,6000-rz*512),min(512,6000-rx*512))
    fields={k:np.zeros(sh,dt) for k,dt in [('height','i2'),('ground','i2'),('topid','u2'),('biome','u2'),('fluid','i2'),('boat','?'),('changed','?')]}
    C=Counter(); C.update({k:0 for k in 'chunks changed_chunks protected_columns protected_changed_voxels protected_changed_biome_cells unplanned_changed_columns changed_columns changed_blocks marker_hash_errors heightmap_errors w01_preview_mismatches orphan_fluid lava_contacts lava_chunk_face_contacts sunflower_lower sunflower_upper sunflower_pair_errors sunflower_support_errors garden_pairs void_columns'.split()})
    for i in range(1024):
        cx=rx*32+i%32;cz=rz*32+i//32;r=payload(new,i);prior=payload(old,i)
        if cx>=375 or cz>=375:assert r is None and prior is None;continue
        root=parse(zlib.decompress(r)); assert (root['xPos'][1],root['zPos'][1],root['DataVersion'][1])==(cx,cz,4903)
        assert root['Status'][1]=='minecraft:full'
        v,b=volumes(root); summary2=summary(v,b)
        x,z=cx*16,cz*16;s=np.s_[z:z+16,x:x+16];ss=np.s_[i//32*16:i//32*16+16,i%32*16:i%32*16+16]
        C['chunks']+=1;locked=lock[s];C['protected_columns']+=int(locked.sum())
        if r!=prior:
            oo,bo=volumes(parse(zlib.decompress(prior))); diff=(v!=oo)
            delta=diff.any(axis=0);C['changed_columns']+=int(delta.sum());C['changed_blocks']+=int(diff.sum());C['changed_chunks']+=1
            for xx,yy,zz,k in doors.get((cx,cz),[]):
                assert v[yy+64,zz%16,xx%16]==k
                C['authorized_ruin_threshold_edits']+=int(diff[yy+64,zz%16,xx%16]);diff[yy+64,zz%16,xx%16]=False
            for xx,yy,zz,k in pier.get((cx,cz),[]):
                assert v[yy+64,zz%16,xx%16]==k
                C['authorized_pier_edits']+=int(diff[yy+64,zz%16,xx%16]);diff[yy+64,zz%16,xx%16]=False
            C['protected_changed_voxels']+=int(diff[:,locked].sum())
            C['unplanned_changed_columns']+=int((diff.any(axis=0)&(zone[s]==0)).sum())
            qlock=locked.reshape(4,4,4,4).any(axis=(1,3));C['protected_changed_biome_cells']+=int((b[:,qlock]!=bo[:,qlock]).sum())
            baseline=summary(oo,bo);fields['changed'][ss]=delta
        else:baseline=summary2;oo,bo=v,b
        C['marker_hash_errors']+=int(digest(oo.tobytes()+bo.tobytes())!=baseline_meta['expected_scene_sha256'][f'{cx},{cz}'])
        C['w01_preview_mismatches']+=sum(int((a!=basis[k][s]).sum()) for k,a in baseline.items())
        for k,a in summary2.items():fields[k][ss]=a
        words=np.asarray(root['Heightmaps'][1]['WORLD_SURFACE'][1],np.int64).view('u8')
        hm=((words[:,None]>>(np.arange(7,dtype='u8')*9))&511).ravel()[:256].reshape(16,16)
        C['heightmap_errors']+=int((hm!=summary2['height']+65).sum());C['void_columns']+=int((v[0]!=getid('bedrock')).sum() if not np.any(owner[s]) else (summary2['height']<-62).sum())
        # Decode state-specific tests only for chunks whose palette contains the relevant block.
        keys={p['Name'][1] for sec in root['sections'][1][1] for p in sec['block_states'][1]['palette'][1][1]}
        if 'minecraft:lava' in keys or 'minecraft:water' in keys:
            wet=WET[v]; fields['fluid'][ss]=np.where(wet.any(axis=0),319-np.argmax(wet[::-1],axis=0),-64)
            C['orphan_fluid']+=int((srcwet[v[1:]]&AIR[v[:-1]]).sum())
        else:fields['fluid'][ss]=-64
        fields['boat'][ss]=water[v[125]]&water[v[126]]&AIR[v[127]]&AIR[v[128]]
        if 'minecraft:lava' in keys:
            w=water[v];la=lava[v]
            for ax in range(3):
                a=[slice(None)]*3;d=a.copy();a[ax]=slice(1,None);d[ax]=slice(None,-1)
                C['lava_contacts']+=int((w[tuple(a)]&la[tuple(d)]).sum()+(la[tuple(a)]&w[tuple(d)]).sum())
            for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
                face=la[:,:,-1 if dx>0 else 0] if dx else la[:,-1 if dz>0 else 0,:]
                if face.any() and 0<=cx+dx<375 and 0<=cz+dz<375:
                    nv=neighbor(cx+dx,cz+dz);op=nv[:,:,0 if dx>0 else -1] if dx else nv[:,0 if dz>0 else -1,:]
                    C['lava_chunk_face_contacts']+=int((face&water[op]).sum())
        if 'minecraft:sunflower' in keys:
            lo=sunlo[v];hi=sunhi[v];C['sunflower_lower']+=int(lo.sum());C['sunflower_upper']+=int(hi.sum())
            C['sunflower_pair_errors']+=int((lo[:-1]!=hi[1:]).sum()+lo[-1].sum()+hi[0].sum())
            C['sunflower_support_errors']+=int((lo[1:]&~soil[v[:-1]]).sum());C['garden_pairs']+=int(lo[:,owner[s]==9].sum())
    np.savez_compressed(QA/'tiles'/f'{rx}_{rz}.npz',**fields)
    save(QA/'tiles'/f'{rx}_{rz}.json',dict(C));return dict(C)
def main():
    (QA/'tiles').mkdir(exist_ok=True);jobs=[(x,z) for z in range(12) for x in range(12)]
    subset=sorted({(cx//32,cz//32) for cx,cz in set(threshold_blocks())|set(pier_blocks())}) if '--doors' in sys.argv else jobs
    if '--shelf' in sys.argv:subset=[(x,z) for x,z in jobs if x>=5 and z>=8]
    with ProcessPoolExecutor(max_workers=7,initializer=init) as ex:
        for i,r in enumerate(ex.map(verify_region,subset)):
            if (i+1)%12==0:print('readback',i+1,'/144',flush=True)
    counts=Counter()
    for rx,rz in jobs:counts.update(js(QA/'tiles'/f'{rx}_{rz}.json'))
    save(QA/'readback.json',dict(counts));print(dict(counts),flush=True)
if __name__=='__main__':main()
