"""Read back given regions from the working world, update cur arrays g/h/fl/top (copy-on-write into new files)."""
import sys, numpy as np, pathlib, subprocess
sys.path.insert(0,'/home/claude/r2/scripts')
from rio import *
import zlib
W=pathlib.Path('/home/claude/r2/world')
AIRN=('air','cave_air','void_air')
def region_arrays(rx,rz):
    raw=(W/f'r.{rx}.{rz}.mca').read_bytes()
    sh=(min(512,6000-rz*512),min(512,6000-rx*512))
    F={k:np.zeros(sh,'i2') for k in ['height','ground','fluid']}; T=np.zeros(sh,'u2')
    zz,xx=np.mgrid[:16,:16]
    for i in range(1024):
        r=payload(raw,i)
        if r is None: continue
        v,b=volumes(parse(zlib.decompress(r)))
        AIR=np.array([n in AIRN for n in names]); NAT=nat_ids(); WET=np.array([n in ('water','lava') for n in names])
        h=319-np.argmax((~AIR[v])[::-1],axis=0); g=319-np.argmax(NAT[v][::-1],axis=0)
        wet=WET[v]; fl=np.where(wet.any(axis=0),319-np.argmax(wet[::-1],axis=0),-64)
        s=np.s_[i//32*16:i//32*16+16,i%32*16:i%32*16+16]
        F['height'][s]=h;F['ground'][s]=g;F['fluid'][s]=fl;T[s]=v[h+64,zz,xx]
    return F,T
def update(regs,prefix='n'):
    G={k:np.load(f'/home/claude/r2/{k}.npy') for k in ['g','h','fl','top']}; N=list(np.load('/home/claude/r2/names.npy'))
    for rx,rz in regs:
        F,T=region_arrays(rx,rz)
        for n in names:
            if n not in N: N.append(n)
        lut=np.array([N.index(n) for n in names],'u2')
        s=np.s_[rz*512:rz*512+T.shape[0],rx*512:rx*512+T.shape[1]]
        G['g'][s]=F['ground'];G['h'][s]=F['height'];G['fl'][s]=F['fluid'];G['top'][s]=lut[T]
    for k,a in G.items(): np.save(f'/home/claude/r2/{prefix}{k}.npy',a)
    np.save(f'/home/claude/r2/{prefix}names.npy',np.array(N))
if __name__=='__main__':
    regs=[tuple(map(int,a.split('.'))) for a in sys.argv[1:]]
    update(regs)
