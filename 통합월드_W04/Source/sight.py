from atlas3 import *
from scipy.ndimage import maximum_filter
def search():
    g=final('ground');h=final('height');M=arrays();coords=[]
    for k in [11,10,9,8]:
        dx,dz=js(Q/'shift.json')[str(k)];tr=js(E/'transforms.json')[k-1]
        x0,z0,x1,z1=np.array(tr['global_core_bbox_xz'])+[dx,dz,dx,dz]
        z,x=np.mgrid[z0:z1:12,x0:x1:12];m=(M['island'][z,x]==k)&(g[z,x]>=62)
        coords.append((x[m],z[m],h[z[m],x[m]]+1))
    cand=[]
    for z in range(3615,3690,3):
        for x in range(3010,3160,4):
            if g[z,x]<100 or h[z,x]!=g[z,x]:continue
            if finaltop[z,x] not in (getid('dirt_path'),getid('grass_block'),getid('stone'),getid('andesite')):continue
            eye=float(g[z,x])+2.62;counts=[]
            for tx,tz,ty in coords:
                d=np.hypot(tx-x,tz-z);use=d<512
                if not use.any():counts.append(0);continue
                vx,vz,vy=tx[use]-x,tz[use]-z,ty[use]-eye
                t=np.linspace(.002,.995,170)[:,None];xx=np.rint(x+vx*t).astype(int);zz=np.rint(z+vz*t).astype(int)
                visible=((eye+vy*t)>h[zz,xx]+1).all(0)
                counts.append(int(visible.sum()))
            if min(counts[:2])>0:cand.append((min(counts[:2])+.13*sum(counts),x,z,eye,counts))
    print(sorted(cand,reverse=True)[:12])
if __name__=='__main__':
    finaltop=final('topid');search()
