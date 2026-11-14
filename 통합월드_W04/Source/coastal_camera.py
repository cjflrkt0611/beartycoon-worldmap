from shared import *
from atlas3 import final
def main():
    g=final('ground');h=final('height');M=mmap(OUT3/'Editing/island.npy');coords=[]
    for k in [11,10]:
        tr=js(E/'transforms.json')[k-1];dx,dz=js(Q/'shift.json')[str(k)]
        x0,z0,x1,z1=np.array(tr['global_core_bbox_xz'])+[dx,dz,dx,dz]
        z,x=np.mgrid[z0:z1:7,x0:x1:7];sel=(M[z,x]==k)&(g[z,x]>=62);coords.append((x[sel],z[sel],h[z[sel],x[sel]]+1))
    cand=[]
    for x,y,z in js(Q/'routes.json')[2]['xyz'][::9]:
        if not 2720<x<3200:continue
        eye=y+2.5575;count=[]
        for tx,tz,ty in coords:
            sel=np.hypot(tx-x,tz-z)<485
            vx,vz,vy=tx[sel]-x,tz[sel]-z,ty[sel]-eye
            t=np.linspace(.005,.995,260)[:,None];xx=np.rint(x+vx*t).astype(int);zz=np.rint(z+vz*t).astype(int)
            count.append(int(((eye+vy*t)>h[zz,xx]+1).all(0).sum()))
        cand.append((min(count)+sum(count)*.15,x,z,y,count))
    print(sorted(cand,reverse=True)[:8])
if __name__=='__main__':main()
