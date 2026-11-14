"""Column-level 3D diff between two worlds over a box -> boolean mask [z,x] (box-relative)."""
import sys, numpy as np, pathlib
sys.path.insert(0,'/home/claude/r2/scripts')
from rio import *
def coldiff(box,wa,wb):
    x0,z0,x1,z1=box; M=np.zeros((z1-z0+1,x1-x0+1),bool); ra=rb=None; key=None
    for cz in range(z0//16,z1//16+1):
        for cx in range(x0//16,x1//16+1):
            k=(cx//32,cz//32)
            if k!=key:
                ra=(wa/f'r.{k[0]}.{k[1]}.mca').read_bytes(); rb=(wb/f'r.{k[0]}.{k[1]}.mca').read_bytes(); key=k
            i=32*(cz%32)+cx%32
            if payload(ra,i)==payload(rb,i): continue
            va=volumes(chunk(ra,i))[0]; vb=volumes(chunk(rb,i))[0]
            nm=np.array(names)
            d=(nm[va]!=nm[vb]).any(axis=0)
            for lz in range(16):
                z=cz*16+lz
                if not z0<=z<=z1: continue
                for lx in range(16):
                    x=cx*16+lx
                    if x0<=x<=x1 and d[lz,lx]: M[z-z0,x-x0]=True
    return M
if __name__=='__main__':
    W05=pathlib.Path('/mnt/user-data/outputs/W07/통합월드_W07/Minecraft/BearTycoon_W07_6000/dimensions/minecraft/overworld/region')
    O=pathlib.Path('/home/claude/r2/orig')
    for nm,b in [('W',(4250,1720,4750,2160)),('S',(4850,2080,5260,2360))]:
        M=coldiff(b,O,W05); np.save(f'/home/claude/r2/log/diff05_{nm}.npy',M); print(nm,int(M.sum()))
