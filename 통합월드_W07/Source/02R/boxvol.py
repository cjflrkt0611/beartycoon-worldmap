import sys, numpy as np, pathlib, zlib
sys.path.insert(0,'/home/claude/r2/scripts')
from rio import *
W=pathlib.Path('/home/claude/r2/world')
def load(box,y0,y1,world=W):
    """returns V[y-y0, z-z0, x-x0] of names indices (global names list of rio) for box incl."""
    x0,z0,x1,z1=box; V=np.zeros((y1-y0+1,z1-z0+1,x1-x0+1),np.uint16); cache={}
    for cz in range(z0//16,z1//16+1):
        for cx in range(x0//16,x1//16+1):
            rx,rz=cx//32,cz//32
            if (rx,rz) not in cache: cache={(rx,rz):(world/f'r.{rx}.{rz}.mca').read_bytes()}
            raw=cache[(rx,rz)]; v,_=volumes(chunk(raw,32*(cz%32)+cx%32))
            for lz in range(16):
                z=cz*16+lz
                if not z0<=z<=z1: continue
                xs=[cx*16+lx for lx in range(16) if x0<=cx*16+lx<=x1]
                if not xs: continue
                V[:,z-z0,xs[0]-x0:xs[-1]-x0+1]=v[y0+64:y1+65,lz,xs[0]-cx*16:xs[-1]-cx*16+1]
    return V
def fluid_check(box,y0=40,y1=120,world=W):
    V=load(box,y0,y1,world)
    nm=np.array(names); water=np.isin(nm,['water']); lava=np.isin(nm,['lava']); air=np.isin(nm,['air','cave_air'])
    Wt=water[V]; A=air[V]; L=lava[V]
    issues=[]
    # interior only (skip box edge cells)
    for (dy,dz,dx) in [(0,0,1),(0,0,-1),(0,1,0),(0,-1,0),(-1,0,0)]:
        S=np.roll(A,(-dy,-dz,-dx),axis=(0,1,2))
        bad=Wt&S
        bad[:,0,:]=bad[:,-1,:]=False; bad[:,:,0]=bad[:,:,-1]=False; bad[0]=False
        for y,z,x in zip(*np.nonzero(bad)): issues.append((x+box[0],y+y0,z+box[1],(dx,dy,dz)))
    # lava near water (16 buffer horizontally) - coarse
    nlava=int(L.sum())
    levels={}
    return issues,nlava,int(Wt.sum())
if __name__=='__main__':
    b=tuple(map(int,sys.argv[1].split(',')))
    iss,nl,nw=fluid_check(b)
    print('water',nw,'lava',nl,'leaks',len(iss)); print(iss[:30])
