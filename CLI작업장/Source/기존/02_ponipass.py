from terrain_io import *
import importlib,math
from collections import defaultdict
H=importlib.import_module('02_fluid');S=importlib.import_module('02_islands')
def run():
    dx,dz=S.shift[8];x0,z0,x1,z1=4296,4465,4851,4925;box=(x0,z0,x1,z1)
    v=H.slab(WORLD,box,60,155);island=S.dest[z0:z1+1,x0:x1+1]==8
    g=155-np.argmax(ground_ids[v][::-1],axis=0)
    # For the canyon pass use the floor beneath the rock arch.
    z,x=np.mgrid[z0:z1+1,x0:x1+1];u=x-dx;w=z-dz
    core=(abs(w-4450-4*np.sin((u-4548)/25))<10)&(abs(u-4564)<45)
    for iz,ix in zip(*np.where(core)):
        ys=np.where(ground_ids[v[:-3,iz,ix]]&(v[1:-2,iz,ix]==0)&(v[2:-1,iz,ix]==0))[0]+60
        if len(ys):g[iz,ix]=ys.min()
    roads={};stones={}
    def stroke(pts,width):
        coords=[]
        for a,b in zip(pts,pts[1:]):
            n=abs(b[0]-a[0])+abs(b[1]-a[1]);coords+=list(dict.fromkeys((round(a[0]+(b[0]-a[0])*t)+dx,round(a[1]+(b[1]-a[1])*t)+dz) for t in np.linspace(0,1,2*n+1)))
        ys=[int(g[z-z0,x-x0]) for x,z in coords]
        for i in range(1,len(ys)):ys[i]=min(ys[i],ys[i-1]+1)
        for i in range(len(ys)-2,-1,-1):ys[i]=min(ys[i],ys[i+1]+1)
        for (x,z),y in zip(coords,ys):
            for ddz in range(-4,5):
                for ddx in range(-4,5):
                    d=ddx*ddx+ddz*ddz;p=x+ddx,z+ddz
                    if d<=width**2 and (p not in roads or d<roads[p][0]):roads[p]=(d,y)
    stroke([(4345,4646),(4362,4646),(4378,4641),(4401,4637),(4414,4635),(4429,4629),(4440,4614),(4447,4592),(4463,4576),(4471,4554),(4477,4533),(4498,4511),(4533,4490),(4568,4471),(4564,4450),(4547,4427),(4520,4406),(4494,4394)],3.65)
    stroke([(4568,4471),(4600,4470),(4622,4478),(4633,4493),(4654,4495),(4680,4482),(4707,4469),(4724,4448)],2.5)
    rng=np.random.default_rng(2702)
    for i in range(30):
        xx=int(rng.integers(4670,4790))+dx;zz=int(rng.integers(4408,4500))+dz
        if not island[zz-z0,xx-x0] or (xx,zz) in roads:continue
        rx,rz=rng.integers(2,6,2);ht=int(rng.integers(2,6))
        for b in range(-rz,rz+1):
            for a in range(-rx,rx+1):
                p=(xx+a,zz+b);shape=1-(a/rx)**2-(b/rz)**2
                if shape>0 and p not in roads:stones[p]=max(1,round(ht*shape**.55))
    def edit(x,z,old,c):
        if not island[z-z0,x-x0]:return
        if (x,z) in roads:
            d,y=roads[x,z]
            if y<62 or old<62 or y-old>2:return
            c[min(old,y)+64:y+64]=getid('stone');c[y+64]=getid('dirt_path');c[y+65:y+69]=0
        elif (x,z) in stones and old>=65:
            c[old+65:old+65+stones[x,z]]=getid('andesite')
    edit_area('포니승하선길',box,edit)
if __name__=='__main__':run()
