import os,sys,numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"; sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
W=B+r"\CLI작업장\월드\BearTycoon_W07_6000\dimensions\minecraft\overworld\region"
SN=os.path.join(B,'CLI작업장','백업','06-4')
FL=('_log','_wood','leaves','_planks','wool','carpet','hay','bookshelf','short_grass','tall_grass','fern','dead_bush','bush','flower','dandelion','poppy','tulip','daisy','allium','orchid','bluet','cornflower','lily','rose','peony','lilac','sunflower','dry_grass','vine','leaf_litter','scaffolding','petals','moss_carpet','hanging_moss','eyeblossom','azalea')
def fl(n): return any(k in n for k in FL)
def work(f):
    p=os.path.join(SN,f) if os.path.exists(os.path.join(SN,f)) else os.path.join(W,f)
    raw=open(p,'rb').read(); WA=np.zeros((512,512),bool); LA=np.zeros((512,512),bool); st=dict(lava=0,lava_air_below=0,lava_side_air=0,flam6=0); fpos=[]
    for i in range(1024):
        try: _,c=io.parse(io.payload(raw,i))
        except Exception: continue
        v=io.chunk_volume(c); N=io.REG.names
        la=np.isin(v,[j for j,n in enumerate(N) if n=='lava']); wa=np.isin(v,[j for j,n in enumerate(N) if n in('water','bubble_column')])
        cz,cx=i//32,i%32; WA[cz*16:cz*16+16,cx*16:cx*16+16]=wa[100:].any(0); LA[cz*16:cz*16+16,cx*16:cx*16+16]=la[100:].any(0)
        if not la.any(): continue
        air=np.isin(v,[j for j,n in enumerate(N) if n in('air','cave_air')])
        st['lava']+=int(la.sum()); st['lava_air_below']+=int((la[1:]&air[:-1]).sum())
        side=np.zeros_like(la)
        side[:,1:,:]|=air[:,:-1,:]; side[:,:-1,:]|=air[:,1:,:]; side[:,:,1:]|=air[:,:,:-1]; side[:,:,:-1]|=air[:,:,1:]
        st['lava_side_air']+=int((la&side).sum())
        fm=np.isin(v,[j for j,n in enumerate(N) if fl(n)])
        if fm.any():
            dl=nd.binary_dilation(la,iterations=6)
            k=fm&dl; st['flam6']+=int(k.sum())
            for y,z,x in list(zip(*np.nonzero(k)))[:3]: fpos.append((int(f.split('.')[1])*512+cx*16+int(x),int(y)-64,int(f.split('.')[2])*512+cz*16+int(z),N[v[y,z,x]]))
    return f,st,WA,LA,fpos
if __name__=='__main__':
    fs=['r.%d.%d.mca'%(x,z) for x in range(5) for z in range(5)]
    with Pool(8) as p: res=p.map(work,fs)
    WA=np.zeros((2560,2560),bool); LA=WA.copy(); tot={}
    for f,st,wa,la,fp in res:
        x,z=map(int,f.split('.')[1:3]); WA[z*512:z*512+512,x*512:x*512+512]=wa; LA[z*512:z*512+512,x*512:x*512+512]=la
        if st['lava']: print(f,st,fp[:3])
        for k,v in st.items(): tot[k]=tot.get(k,0)+v
    print('합계',tot)
    d=nd.distance_transform_edt(~WA); print('용암 열 → 물 열 최소 거리(2D, Y36↑)',round(float(d[LA].min()),1),'16 미만 열',int((LA&(d<16)).sum()))
    ys,xs=np.nonzero(LA&(d<16)); 
    if len(xs): print('  자리 X',xs.min(),xs.max(),'Z',ys.min(),ys.max())
