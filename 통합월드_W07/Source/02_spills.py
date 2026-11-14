from terrain_io import *
import importlib,math
H=importlib.import_module('02_fluid')
def run():
    records={}
    for label,box in list(H.zones.items())[1:]:
        cx,cz={'온천1':(1822,699),'온천2':(446,1479),'온천3':(1791,1779)}[label]
        v=H.slab(WORLD,box,52,90);wet=H.wet[v];layer=np.where(wet,np.arange(52,91)[:,None,None],-99).max(axis=0)
        pools=[]
        for ox,oz in [(-51,-43),(-10,-4),(48,34)]:
            x=cx+ox-box[0];z=cz+oz-box[1];h=layer[z-10:z+11,x-10:x+11];lev=int(np.median(h[h>0]))
            zz,xx=np.indices(layer.shape);mask=(layer==lev)&(((xx-x)/50)**2+((zz-z)/40)**2<1)
            pools.append((lev,np.transpose(np.where(mask))))
        permitted=np.zeros(layer.shape,bool);flows=[]
        for (high,A),(low,B) in zip(pools,pools[1:]):
            best=1e9
            for a in A[::2]:
                ds=((B-a)**2).sum(axis=1);j=int(ds.argmin())
                if ds[j]<best:best,p,r=int(ds[j]),a,B[j]
            n=max(1,int(math.ceil(np.linalg.norm(r-p))));trace=np.rint(np.linspace(p,r,n+1)).astype(int)
            for i,(z,x) in enumerate(trace):
                permitted[z-3:z+4,x-3:x+4]=True
                for off in [-1,0,1]:
                    xx=x+off;k=high-52 if i==0 else low-52
                    v[k-1,z,xx]=getid('andesite')
                    if i==0:v[k,z,xx]=getid('water')
                    else:
                        for y in range(k,high-52+1 if i==1 else k+1):
                            target='8' if y>k else '1'
                            stateid=next(j for j,s in enumerate(states) if names[j]=='water' and s.get('Properties',(0,{}))[1].get('level',(0,''))[1]==target)
                            v[y,z,xx]=stateid
                    v[high-51:,z,xx]=0
            flows.append(dict(up=high,down=low,from_xz=[int(p[1]+box[0]),int(p[0]+box[1])],to_xz=[int(r[1]+box[0]),int(r[0]+box[1])]))
        wet=H.wet[v];adj=np.zeros_like(wet)
        adj[:,1:]|=wet[:,:-1];adj[:,:-1]|=wet[:,1:];adj[:,:,1:]|=wet[:,:,:-1];adj[:,:,:-1]|=wet[:,:,1:]
        opening=(v==0)&adj
        for z,x in zip(*np.where(opening.any(axis=0)&~permitted)):
            hi=int(np.flatnonzero(opening[:,z,x])[-1]);c=v[:hi+1,z,x];c[(c==0)|H.wet[c]]=getid('andesite')
        def edit(x,z,g,c):c[116:155]=v[:,z-box[1],x-box[0]]
        edit_area(label+'월류부',box,edit);records[label]=flows
    (OUT/'Editing/02_온천_낙차.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':run()
