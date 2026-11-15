import os,sys,json,numpy as np
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import v25b as V; io=V.io
COLD=('snowy','frozen','ice_spikes','minecraft:grove','jagged','taiga','windswept','stony_shore','cold')
T={'windswept_hills':.2,'windswept_gravelly_hills':.2,'windswept_forest':.2,'stony_shore':.2,'taiga':.25,'old_growth_pine_taiga':.3,'old_growth_spruce_taiga':.25}
def snows(n,y):
    b=n.split(':')[1]
    if any(k in b for k in ('snowy','frozen','ice_spikes','jagged','grove')) and b!='cherry_grove': return True
    t=T.get(b)
    return t is not None and t-0.00125*max(0,y-80)<0.15
def cold(n): return any(s in n for s in COLD)
def work(f):
    raw=open(os.path.join(V.B,'CLI작업장','백업','06-1',f),'rb').read()
    chg=np.zeros((512,512),np.uint8)
    st=dict(painted_bad=0,all_bad=0,cells=0,maxy_chg_hi=[])
    names={}
    for i in range(1024):
        try: _,c=io.parse(io.payload(raw,i))
        except Exception: continue
        v=io.chunk_volume(c); b=io.chunk_biomes(c)
        nm=np.vectorize(lambda k: io.REG.names[k])
        air=np.isin(v,[j for j,n in enumerate(io.REG.names) if n in('air','cave_air','void_air')])
        lv=np.isin(v,[j for j,n in enumerate(io.REG.names) if 'leaves' in n or n.endswith('_log') or n.endswith('_wood')])
        solid=~air&~lv
        top=np.where(solid.any(0),383-np.argmax(solid[::-1],0),0)
        tb=np.take_along_axis(v,top[None],0)[0]
        SN=[j for j,n in enumerate(io.REG.names) if n in('snow','snow_block','powder_snow')]
        snow=np.isin(tb,SN)
        pl=np.vectorize(lambda k: V.kind(k))(tb)==3
        below=np.take_along_axis(v,np.clip(top-1,0,383)[None],0)[0]
        snow|=pl&np.isin(below,SN)
        cx,cz=i%32,i//32
        for qz in range(4):
            for qx in range(4):
                gy=int(top[qz*4:qz*4+4,qx*4:qx*4+4].max())-64
                if snow[qz*4:qz*4+4,qx*4:qx*4+4].any(): continue
                k=qz*4+qx
                ys=range(max(0,(gy+1+64)//4),min(96,(200+64)//4+1))
                bad=False
                for yq in ys:
                    s,q=yq//4,yq%4
                    n=io.BIO.names[b[s,q*16+k]]
                    if snows(n,yq*4-64+3): bad=True;names[n]=names.get(n,0)+1;break
                st['cells']+=1
                if bad:
                    st['all_bad']+=1;st.setdefault('xy',[]).append((int(f.split('.')[1])*512+cx*16+qx*4,int(f.split('.')[2])*512+cz*16+qz*4,gy))
                    if (chg[cz*16+qz*4,cx*16+qx*4]&8): st['painted_bad']+=1
    st['names']=names
    return f,st
if __name__=='__main__':
    fs=['r.%d.%d.mca'%(x,z) for x in range(4) for z in range(10) if os.path.exists(os.path.join(V.W,'r.%d.%d.mca'%(x,z))) and (x<3 or z<5)]
    with Pool(8) as p: res=dict(p.map(work,fs))
    json.dump(res,open(os.path.join(V.OUT,'v28d2_before.json'),'w'),indent=1,ensure_ascii=False)
    tot={}
    for f,s in res.items():
        print(f,s['painted_bad'],s['all_bad'],dict(sorted(s['names'].items(),key=lambda x:-x[1])[:4]))
    print('합계 칠한칸',sum(s['painted_bad'] for s in res.values()),'전체',sum(s['all_bad'] for s in res.values()))
