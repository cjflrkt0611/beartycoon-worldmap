"""검토2 공통: 전/후 상자 읽기(임시 폴더에 블록 이름표와 함께 저장)."""
import sys, importlib.util, numpy as np; from pathlib import Path
from scipy import ndimage as ndi
WS=Path(__file__).resolve().parents[3]; HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(WS/'Source'))
import b31_io as io, b94_lib as L
sp=importlib.util.spec_from_file_location('C',WS/'Source/12-13_공통.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
OUT=HERE/'재확인'
TMP=Path(r'C:\Users\처리\AppData\Local\Temp\claude\2f963cfccab7262e\186bc962-50e9-48b4-a55a-49e24970c251\scratchpad')
B={'바람서':(4200,4760,1720,2170),'바람북서':(4520,4880,1280,1700),'바람북동':(5220,5620,1300,1740),'바람남':(4830,5300,2040,2460),'바람남동':(5170,5680,1910,2340),'바람가운데':(4640,5480,1480,2080),
 '새벽NW':(2400,3130,2640,3200),'새벽NE':(3130,3860,2640,3200),'새벽SW':(2400,3130,3200,3760),'새벽SE':(3130,3860,3200,3760)}
BK={k:WS/'백업/15-1'/('22-7_새벽벽_전' if k[:2]=='새벽' else '22-7_바람벽_전')/'region' for k in B}; NOW=Path(L.AR)
Y={k:((-40,160) if k[:2]=='새벽' else (-45,230)) for k in B}
def get(n,w):
    """w '전'/'후' → V(int32, 이 프로세스 번호)"""
    f=TMP/f'{n}_{w}.npz'; x0,x1,z0,z1=B[n]; y0,y1=Y[n]
    if not f.exists():
        d=BK[n] if w=='전' else NOW
        if w=='전':
            miss=[p for p in {(x>>9,z>>9) for x in (x0,x1-1,(x0+x1)//2) for z in (z0,z1-1,(z0+z1)//2)} if not (d/f'r.{p[0]}.{p[1]}.mca').exists()]
            if miss: print(n,'백업에 없는 리전(안 바뀐 것으로 보고 정본으로 대신):',miss)
        V=C.load_box(d,x0,x1,z0,z1,y0,y1)
        if w=='전' and miss:
            N=C.load_box(NOW,x0,x1,z0,z1,y0,y1)
            for r in miss:
                a,b=max(r[0]*512,x0)-x0,min(r[0]*512+512,x1)-x0; c,e=max(r[1]*512,z0)-z0,min(r[1]*512+512,z1)-z0; V[:,c:e,a:b]=N[:,c:e,a:b]
        u,i=np.unique(V,return_inverse=True); np.savez(f,v=i.reshape(V.shape).astype(np.uint16),k=np.array([io.REG.keys[q] for q in u]))
    d=np.load(f); m=ids(d["k"]); return m[d['v']]
def ids(keys):
    R=io.REG; ix={k:i for i,k in enumerate(R.keys)}; o=[]
    for k in keys:
        k=str(k)
        if k in ix: o.append(ix[k]); continue
        nm=k.split('[')[0].split(':')[-1]; pr=dict(p.split('=') for p in k.split('[')[1].rstrip(']').split(',')) if '[' in k else {}
        i=R.get(nm,**pr); assert R.keys[i]==k,(k,R.keys[i]); ix={q:j for j,q in enumerate(R.keys)}; o.append(i)
    return np.array(o,np.int32)
def sol(V): T=C.tables(); return ~(T['air'][V]|T['plant'][V]|T['fluid'][V]|T['tree'][V])
def topy(S): return np.where(S.any(0),S.shape[0]-1-np.argmax(S[::-1],0),0)
def art(V):
    T=C.tables(); a=T['art'].copy(); nm=io.REG.names; a[:len(nm)]&=~np.array([n.endswith('_ore') for n in nm]); return a[V]
