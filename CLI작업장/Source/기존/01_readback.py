"""Independent W05 readback: decode every stored chunk and rebuild surface arrays."""
import sys, zlib, pathlib, numpy as np, json, time
ROOT=pathlib.Path('/mnt/user-data/uploads/베어타이쿤 월드맵')
sys.path[:0]=[str(ROOT/'통합월드_W02/Source'),str(ROOT/'통합월드_W01/Source')]
from base import volumes, payload, names, parse
from audit_sources import NATURAL
from concurrent.futures import ProcessPoolExecutor
WORLD=pathlib.Path('/mnt/user-data/outputs/W07/통합월드_W07/Minecraft/BearTycoon_W07_6000/dimensions/minecraft/overworld/region')
OUT=pathlib.Path('/home/claude/work/rb'); OUT.mkdir(exist_ok=True)
AIR=np.array([n in ('air','cave_air','void_air') for n in names])
NAT=np.array([n in NATURAL or n.endswith('_terracotta') for n in names])
WET=np.array([n in ('water','lava') for n in names])
def region(pair):
    rx,rz=pair; f=OUT/f'{rx}_{rz}.npz'
    if f.exists(): return pair
    raw=(WORLD/f'r.{rx}.{rz}.mca').read_bytes()
    sh=(min(512,6000-rz*512),min(512,6000-rx*512))
    F={k:np.zeros(sh,d) for k,d in [('height','i2'),('ground','i2'),('topid','u2'),('biome','u1'),('fluid','i2')]}
    zz,xx=np.mgrid[:16,:16]; n=0
    for i in range(1024):
        cx,cz=rx*32+i%32,rz*32+i//32
        r=payload(raw,i)
        if r is None: continue
        root=parse(zlib.decompress(r)); assert (root['xPos'][1],root['zPos'][1])==(cx,cz)
        v,b=volumes(root); n+=1
        h=(319-np.argmax((~AIR[v])[::-1],axis=0)).astype('i2'); g=(319-np.argmax(NAT[v][::-1],axis=0)).astype('i2')
        wet=WET[v]; fl=np.where(wet.any(axis=0),319-np.argmax(wet[::-1],axis=0),-64)
        s=np.s_[i//32*16:i//32*16+16,i%32*16:i%32*16+16]
        F['height'][s]=h;F['ground'][s]=g;F['topid'][s]=v[h+64,zz,xx];F['fluid'][s]=fl
        F['biome'][s]=b[32].repeat(4,0).repeat(4,1)
    np.savez(f,chunks=n,**F); return pair
if __name__=='__main__':
    pairs=[(x,z) for z in range(12) for x in range(12)]
    t=time.time()
    if len(sys.argv)>1: region((5,5)); print('one region',time.time()-t); sys.exit()
    with ProcessPoolExecutor(2) as ex:
        for k,p in enumerate(ex.map(region,pairs)): print(k,p,round(time.time()-t),flush=True)
    print('DONE',flush=True)
