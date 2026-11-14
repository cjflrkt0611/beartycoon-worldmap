from terrain_io import *
from functools import lru_cache
from math import hypot,sin,cos,exp
G=np.load(ROOT/'통합월드_W05/QA/actual/ground.npy',mmap_mode='r')
F=np.load(ROOT/'통합월드_W05/QA/actual/fluid.npy',mmap_mode='r')
T=np.load(ROOT/'통합월드_W05/QA/actual/topid.npy',mmap_mode='r')
@lru_cache(12)
def raw(rx,rz):return region_path(OLD,rx,rz).read_bytes()
@lru_cache(256)
def vol(cx,cz):return volumes(chunk(raw(cx//32,cz//32),cz%32*32+cx%32))[0]
def column(x,z):return vol(x//16,z//16)[:,z%16,x%16]
def local_job(label,box,fn,cut=None):
    a,b=edit_area(label,box,fn);plot(label,a,b,box,cut or (box[1]+box[3])//2)
def volcano(i,x0,z0):
    box=(x0-120,z0-90,x0+105,z0+87)
    def edit(x,z,g,col):
        dx=x-x0;dz=z-z0
        r=hypot(dx/104,dz/83)
        if r>=1:return
        w=(1-r*r)**2
        sx=round(x+w*(9*sin(dz/17+i)+4*cos(dx/22)));sz=round(z+w*7*cos(dx/16+i))
        donor=column(sx,sz)
        if np.any(donor==getid('campfire')) or np.any(col==getid('campfire')):return
        col[106:]=donor[106:]
    local_job('미니화산'+str(i),box,edit)
def springs(i,x0,z0,mid):
    box=(x0-114,z0-91,x0+107,z0+87)
    def edit(x,z,g,col):
        dx=x-x0;dz=z-z0;r=max(abs(dx)/110,abs(dz)/87)
        if r>=1:return
        edge=min(1,(1-r)*5);w=edge*edge*(3-2*edge)
        sx=round(x+w*(7*sin(dz/24+i)+5*cos(dx/32+i)));sz=round(z+w*(5*cos(dx/19+i)-4*sin(dz/31)))
        src=column(sx,sz)
        # Confine the deformation to the group, including its rocky banks.
        if np.any(src==getid('campfire')) or np.any(col==getid('campfire')):return
        if names[T[sz,sx]]=='lava' or names[T[z,x]]=='lava':return
        if sx!=x or sz!=z:col[105:]=src[105:]
        # Stretch one vertical interval under the upper basin, compress another.
        threshold=mid+1 if i!=2 else mid-2
        if w>.99 and ((dx<-12 and dz<7) if i!=2 else (dx>12 and dz>2)):
            if i!=2:col[threshold+65:]=col[threshold+64:-1].copy()
            else:col[threshold+64:-1]=col[threshold+65:].copy()
    local_job('온천'+str(i),box,edit)
def entrance(label,x0,z0,material):
    box=(x0-36,z0-32,x0+36,z0+32)
    def edit(x,z,g,col):
        r=hypot((x-x0)/35,(z-z0)/31)
        if r>=1 or F[z,x]>=g or names[T[z,x]] not in ('sand','grass_block','dirt_path','gravel','coarse_dirt','short_grass','fern','terracotta','sandstone','smooth_sandstone','cut_sandstone','dirt','stone'):return
        patch=G[z-4:z+5,x-4:x+5];y=round(g+(np.median(patch)-g)*(1-r*r)**2)
        old=col[g+64]
        if y==g:return
        col[min(g,y)+64:y+64]=getid(material);col[y+64]=old;col[y+65:]=0
    local_job(label,box,edit)
def restore_se():
    box=(5280,2130,5425,2260)
    def edit(x,z,g,col):
        if x<5300 or z<2150:return
        for k in np.where(np.isin(col,[i for i,n in enumerate(names) if n=='stone_brick_stairs']))[0]:
            col[k]=getid('andesite')
    local_job('바람SE',box,edit)
if __name__=='__main__':
    for i,(x,z) in enumerate([(1729,616),(323,1391),(1665,1692)],1):volcano(i,x,z)
    for i,(x,z,y) in enumerate([(1822,699,64),(446,1479,67),(1791,1779,71)],1):springs(i,x,z,y)
    for args in [('사막북서',4221,2775,'sandstone'),('로비서문',2316,3423,'dirt'),('로비북동문',3795,2617,'dirt'),('바람협곡',4808,2045,'stone'),('로비산록',2295,3403,'dirt')]:entrance(*args)
    restore_se()

