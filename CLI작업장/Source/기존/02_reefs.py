from terrain_io import *
import importlib
from PIL import ImageFilter
S=importlib.import_module('02_islands');H=importlib.import_module('02_fluid')
def run():
    lanes=json.loads((OUT/'QA/02_항로.json').read_text())
    for k,(dx,dz) in S.shift.items():
        zz,xx=np.where((S.owner==k)|(S.dest==k));x0,z0,x1,z1=int(xx.min())-22,int(zz.min())-22,int(xx.max())+22,int(zz.max())+22
        box=(x0,z0,x1,z1);sl=np.s_[z0:z1+1,x0:x1+1]
        # Read only the band in which seabed or the sea surface can occur.
        v=H.slab(WORLD,box,8,63);wet=(v[54]==getid('water'));solid=ground_ids[v]
        g=63-np.argmax(solid[::-1],axis=0);candidate=(S.owner[sl]==k)|(S.dest[sl]==k)
        def blur(arr,r):return np.asarray(Image.fromarray(np.uint8(arr)).filter(ImageFilter.GaussianBlur(r)),dtype=float)
        seam=np.zeros_like(wet)
        for mask in [S.dest[sl]==k,S.owner[sl]==k]:
            w=blur(mask*255,5);seam|=(w>0)&(w<255)
        near=blur(g,5);eligible=wet&(g<54)&seam&(S.owner[sl]<12)&((S.owner[sl]==0)|(S.owner[sl]>=8))
        y=np.where(eligible,np.rint(near),g).astype('i2')
        z,x=np.mgrid[z0:z1+1,x0:x1+1]
        meadow=(S.owner[sl]==k)&(S.dest[sl]==0)&wet&(g<53)&(g>30)
        tide=np.sin(x/17+np.sin(z/42))+.86*np.cos(z/13+.68*np.sin(x/33))+.5*np.sin((x-z)/7)
        coral=meadow&(tide>1.65)
        for row in lanes:
            a,b=row['start'];c,d=row['end'];s=np.clip(((x-a)*(c-a)+(z-b)*(d-b))/((c-a)**2+(d-b)**2),0,1)
            coral&=(x-a-s*(c-a))**2+(z-b-s*(d-b))**2>15**2
        active=(eligible&(y!=g))|coral
        def edit(x,z,old,col):
            iz,ix=z-z0,x-x0
            if not active[iz,ix]:return
            h=int(y[iz,ix]);prev=int(g[iz,ix])
            if abs(old-prev)>1:return
            col[min(h,prev)+64:h+64]=getid('stone');col[h+64]=getid('gravel')
            col[h+65:127]=getid('water')
            if coral[iz,ix]:
                col[h+64]=getid('brain_coral_block' if tide[iz,ix]<2.02 else 'tube_coral_block')
                if tide[iz,ix]>2.15:col[h+65]=getid('brain_coral' if np.sin(x/13)>0 else 'tube_coral')
        edit_area('해저'+str(k),box,edit)
if __name__=='__main__':run()
