from shared import *
from terrain import STORE,G,F,arrays
def finish(M):
    # Carry the last bend out onto a supported, weathered spur. Its outer face tapers back into the cliff.
    x0,z0=3034,3644;x1,z1=3104,3709;s=np.s_[z0:z1,x0:x1];z,x=np.mgrid[z0:z1,x0:x1]
    old=np.where(M['mode'][s],M['elevation'][s],G[s])
    cx=3066+np.clip((z-3666)/10,0,1)*2;side=np.maximum(0,abs(x-cx)-2.8)
    nose=np.maximum(0,z-3676);rear=np.maximum(0,3666-z)
    rock=np.hypot(side*.99,nose*1.24)+rear*.95
    bump=150-rock*(1.12+.13*np.sin(x*.34+z*.27))
    margin=np.minimum.reduce([x-x0,x1-1-x,z-z0,z1-1-z])
    target=old+np.rint(np.maximum(0,bump-old)*ease(margin/18))
    sel=(target>old)&(M['mode'][s]!=5)
    M['mode'][s][sel]=1;M['elevation'][s][sel]=target[sel];M['skin'][s][sel]=np.where(rock<4,getid('grass_block'),np.where(np.sin(x/5+z/8)>.35,getid('andesite'),getid('stone')))[sel];M['bio'][s][sel]=5
    routes=js(Q/'routes.json');rows=[]
    for z in range(3666,3677):
        x=3066+round((z-3666)/5);rows.append([x,150,z])
        for gx in range(x-2,x+3):
            M['mode'][z,gx]=5;M['elevation'][z,gx]=150;M['skin'][z,gx]=getid('grass_block') if abs(gx-x)>1 else getid('dirt_path')
    routes.append({'name':'남사면 전망 바위','xyz':rows,'width':5});qsave('routes.json',routes)
    # The original Akala freshwater pool ended at a seven-block vertical curtain.
    # Keep the shoreline cells on their original side of the tidal datum and grade only the outlet.
    dx,dz=js(Q/'shift.json')['10'];ox,oz=dx+1408,dz+1424;z,x=np.mgrid[4122+oz:4168+oz,3332+ox:3378+ox];src=F[z-dz,x-dx];bed=G[z-dz,x-dx]
    dist=nd.distance_transform_edt(src!=62)
    w=np.minimum(src,62+np.floor(dist*.55)).astype(int)
    sel=(src==69)&(w<src)&(M['island'][z,x]==10);g=np.minimum(bed,w-1);g=np.where(bed>=62,np.maximum(62,g),g)
    np.save(STORE/'outlet.npy',np.column_stack([x[sel],z[sel],g[sel],w[sel]]))
    trees=np.load(STORE/'trees.npy');xx,yy,zz=trees[:,:3].T
    valid=(np.isin(M['mode'][zz,xx],[3,4])|(M['island'][zz,xx]==11))&~((abs(xx-3232)<=15)&(abs(zz-3730)<=12))
    trees=trees[valid].copy();trees[:,1]=M['elevation'][trees[:,2],trees[:,0]];np.save(STORE/'trees.npy',trees)
if __name__=='__main__':
    M={k:np.load(STORE/(k+'.npy'),mmap_mode='r+') for k in arrays()}
    finish(M)
