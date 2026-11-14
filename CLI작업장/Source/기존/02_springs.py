from terrain_io import *
import importlib,math
hyd=importlib.import_module('02_fluid')
def fix():
    for label,box in hyd.zones.items():
        if label=='협곡':continue
        y0,y1=52,90;v=hyd.slab(WORLD,box,y0,y1);orig=v.copy()
        hot=hyd.lava[v].any(axis=0)
        # Use a 16-block horizontal exclusion zone for both surface and submerged water.
        pad=np.pad(hot,16);buffer=np.zeros_like(hot)
        for dz in range(-16,17):
            for dx in range(-16,17):
                if dx*dx+dz*dz<=256:buffer|=pad[16+dz:16+dz+hot.shape[0],16+dx:16+dx+hot.shape[1]]
        v[hyd.wet[v]&buffer[None]]=getid('basalt')
        # Keep the water basins sealed at their stored water level. Construct a broad
        # shoulder only where an existing side actually opens into an air cell.
        w=hyd.wet[v];openair=(v==0)
        adj=np.zeros_like(w)
        adj[:,1:]|=w[:,:-1];adj[:,:-1]|=w[:,1:];adj[:,:,1:]|=w[:,:,:-1];adj[:,:,:-1]|=w[:,:,1:]
        wet_edge=adj&openair
        for z,x in zip(*np.where(wet_edge.any(axis=0))):
            hi=int(np.where(wet_edge[:,z,x])[0][-1])
            c=v[:hi+1,z,x];c[c==0]=getid('andesite')
        # Cut two small spillways through the closest facing banks of successive terraces.
        ids=np.where(hyd.wet[v],np.arange(y0,y1+1)[:,None,None],-99).max(axis=0)
        cx,cz={'온천1':(1822,699),'온천2':(446,1479),'온천3':(1791,1779)}[label]
        coords=[]
        for ox,oz in [(-51,-43),(-10,-4),(48,34)]:
            x=cx+ox-box[0];z=cz+oz-box[1]
            h=ids[z-10:z+11,x-10:x+11];lev=int(np.median(h[h>0]))
            mask=(ids==lev);zz,xx=np.indices(mask.shape)
            mask&=((xx-x)/53)**2+((zz-z)/43)**2<1
            coords.append((lev,np.transpose(np.where(mask))))
        outlets=[]
        for (high,A),(low,B) in zip(coords,coords[1:]):
            if high<=low:continue
            best=10**9
            for a in A[::3]:
                ds=((B-a)**2).sum(axis=1);j=int(ds.argmin())
                if ds[j]<best:best,p,r=int(ds[j]),a,B[j]
            n=max(1,int(math.ceil(np.linalg.norm(r-p))));line=np.rint(np.linspace(p,r,n+1)).astype(int)
            for i,(z,x) in enumerate(line):
                # A source at the upper lip feeds a descending run of <=7 cells per step.
                surface=round(high+(low-high)*i/n);k=surface-y0
                for off in [-1,0,1]:
                    xx=x+off
                    if buffer[z,xx]:continue
                    v[k-1,z,xx]=getid('andesite')
                    prop=1+min(6,i%7)
                    match=next((j for j,s in enumerate(states) if names[j]=='water' and s.get('Properties',(0,{}))[1].get('level',(0,''))[1]==str(prop)),getid('water'))
                    v[k,z,xx]=getid('water') if i==0 or i==n else match
                    v[k+1:,z,xx]=0
            outlets.append([high,low,n])
        # Dry banks at the height of their adjacent channel, without plugging its drop.
        w=hyd.wet[v];adj=np.zeros_like(w)
        adj[:,1:]|=w[:,:-1];adj[:,:-1]|=w[:,1:];adj[:,:,1:]|=w[:,:,:-1];adj[:,:,:-1]|=w[:,:,1:]
        air=adj&(v==0);stream=w.any(axis=0)
        for z,x in zip(*np.where(air.any(axis=0)&~stream)):
            hi=np.where(air[:,z,x])[0][-1];c=v[:hi+1,z,x];c[c==0]=getid('andesite')
        def write(x,z,g,c):c[y0+64:y1+65]=v[:,z-box[1],x-box[0]]
        edit_area(label+'물가',box,write);print(label,outlets)
if __name__=='__main__':fix()
