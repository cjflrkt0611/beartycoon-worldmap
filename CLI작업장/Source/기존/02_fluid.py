from terrain_io import *
from functools import lru_cache
@lru_cache(32)
def raw(world,rx,rz):return region_path(world,rx,rz).read_bytes()
def volume(world,cx,cz):
    return volumes(chunk(raw(world,cx//32,cz//32),cz%32*32+cx%32))[0]
def slab(world,box,y0,y1):
    x0,z0,x1,z1=box;arr=np.zeros((y1-y0+1,z1-z0+1,x1-x0+1),'u2')
    for cz in range(z0//16,z1//16+1):
        for cx in range(x0//16,x1//16+1):
            xa=max(x0,cx*16);xb=min(x1+1,cx*16+16);za=max(z0,cz*16);zb=min(z1+1,cz*16+16)
            arr[:,za-z0:zb-z0,xa-x0:xb-x0]=volume(world,cx,cz)[y0+64:y1+65,za-cz*16:zb-cz*16,xa-cx*16:xb-cx*16]
    return arr
zones={'협곡':(1740,3548,1830,4042),'온천1':(1705,592,1932,800),'온천2':(327,1375,552,1572),'온천3':(1668,1678,1900,1875)}
wet=np.array([n=='water' for n in names]); lava=np.array([n=='lava' for n in names])
def faults(v):
    w=wet[v];l=lava[v];a=v==0
    unsupported=w[1:-1,1:-1,1:-1]&a[:-2,1:-1,1:-1]
    leak=w[1:-1,1:-1,1:-1]&(a[1:-1,:-2,1:-1]|a[1:-1,2:,1:-1]|a[1:-1,1:-1,:-2]|a[1:-1,1:-1,2:])
    contact=w[1:-1,1:-1,1:-1]&(l[1:-1,:-2,1:-1]|l[1:-1,2:,1:-1]|l[1:-1,1:-1,:-2]|l[1:-1,1:-1,2:]|l[2:,1:-1,1:-1]|l[:-2,1:-1,1:-1])
    return unsupported,leak,contact
def run():
    out={}
    for lab,box in zones.items():
        ds=[]
        for world in (OLD,WORLD):
            v=slab(world,box,53,86);ds.append(faults(v))
        out[lab]={}
        for key,a,b in zip(('under_air','open_side','lava_contact'),*ds):
            out[lab][key]=[int(a.sum()),int(b.sum()),int((b&~a).sum())]
        print(lab,out[lab])
    (OUT/'QA/02_유체.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':run()
