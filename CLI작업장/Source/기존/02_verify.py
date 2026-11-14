from terrain_io import *
from functools import lru_cache
from collections import deque
import importlib,math
sea=importlib.import_module('02_islands')
@lru_cache(24)
def reg(rx,rz):return region_path(WORLD,rx,rz).read_bytes()
@lru_cache(360)
def vox(cx,cz):return volumes(chunk(reg(cx//32,cz//32),cz%32*32+cx%32))[0]
def col(x,z):return vox(x//16,z//16)[:,z%16,x%16]
def landings():
    fields=ROOT/'통합월드_W05/QA/actual'
    h=np.load(fields/'height.npy',mmap_mode='r').copy()
    g=sea.g.copy()
    top=np.load(fields/'topid.npy',mmap_mode='r').copy()
    changes=json.loads((OUT/'QA/02_섬이동_청크.json').read_text())['chunks']
    for cx,cz,_ in changes:
        v=vox(cx,cz);s=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];gg=surface(v);hh=319-np.argmax((v!=0)[::-1],axis=0)
        g[s]=gg;h[s]=hh;top[s]=np.take_along_axis(v,(hh+64)[None,:,:],axis=0)[0]
    wet=np.isin(top,[i for i,n in enumerate(names) if n=='water'])&(h==62)
    valid=wet&(g<=56)
    for xx in range(-4,5):
        for zz in range(-4,5):
            if xx*xx+zz*zz<=16:valid&=np.roll(np.roll(wet&(g<=56),xx,1),zz,0)
    def fronts(k,side):
        land=(sea.dest==k)&(g>=62)&~wet
        zz=np.where(land.any(axis=1))[0];out=[]
        for z in zz[::3]:
            xs=np.where(land[z])[0];coast=int(xs[-1] if side==1 else xs[0])
            for offset in range(4,33):
                x=coast+offset*side
                if valid[z,x]:
                    out.append([x,int(z),coast]);break
        return out
    results=[]
    for a,b in [(11,10),(10,9),(9,8)]:
        opts=[]
        for x,z,l in fronts(a,1):
            for u,w,r in fronts(b,-1):
                if b==8 and w<4595+sea.shift[8][1]:continue
                d=math.hypot(x-u,z-w)
                if 145<d<242:opts.append((abs(d-184)+.13*(abs(x-l)+abs(u-r)),x,z,u,w,l,r,d))
        for _,x,z,u,w,l,r,d in sorted(opts):
            xx=np.rint(np.linspace(x,u,math.ceil(d*2))).astype(int);zz=np.rint(np.linspace(z,w,len(xx))).astype(int)
            if not valid[zz,xx].all():continue
            results.append(dict(islands=[a,b],start=[x,z],end=[u,w],shore=[[l,z],[r,w]],length=round(d,2),sec=round(d/8+2,2),depth=int((62-g[zz,xx]).min())));break
    print(results,flush=True)
    # Shore map from final readback, not a concept sketch.
    for k,t in [(11,'버려진섬'),(10,'아칼라'),(9,'멜레멜레'),(8,'포니이동')]:
        z,x=np.where((sea.owner==k)|(sea.dest==k));box=(int(x.min())-5,int(z.min())-5,int(x.max())+5,int(z.max())+5)
        sl=np.s_[box[1]:box[3]+1,box[0]:box[2]+1];plot(t,sea.g[sl],g[sl],box,int(z.mean()))
    (OUT/'QA/02_항로.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':landings()
