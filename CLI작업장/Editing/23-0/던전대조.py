"""던전 N: 짓기 전 백업(높이 80 내림·섬 옮김 맞춤)과 지금 정본을 상자째 대조. 읽기만. → 대조_N.npz"""
import sys,json,collections; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(WS/'Source')]
import importlib, numpy as np; C=importlib.import_module('12-13_공통'); import b31_io as io, b94_lib as L
N=int(sys.argv[1]); B={1:'옮김1',2:'옮김2',3:'새3',4:'4',5:'5',6:'6',7:'7호'}[N]; BK=WS/f'백업/16-0/16-0_던전{B}_전/region'
sx,sz=(96,-92) if N==7 else (0,0); E=WS/'Editing/16-0'
S=set(); far=0
def add(p,shift80=True):
    global far
    r=json.load(open(p,encoding='utf8')); r=r['칸'] if isinstance(r,dict) else r
    for c in r:
        q=(c['x'],c['y'],c['z']); S.add(q)
add(E/f'던전새/{N}/던전새{N}_칸.json')
xs=np.array(sorted(S)); 
if N==3: xs=xs[xs[:,0]<4100]
if N==1: pass
m=24; x0,y0,z0=xs.min(0)-m; x1,y1,z1=xs.max(0)+m+1; y0=max(y0,17); y1=y1+20
NOW=C.load_box(L.AR,int(x0+sx),int(x1+sx),int(z0+sz),int(z1+sz),int(y0-80),int(y1-80))
print(N,'상자(지금)',(x0+sx,x1+sx,y0-80,y1-80,z0+sz,z1+sz),[p.name for p in BK.glob('*')])
for d in ((0,0,0),):
    try: P=C.load_box(BK,int(x0+d[0]),int(x1+d[0]),int(z0+d[2]),int(z1+d[2]),int(y0+d[1]),int(y1+d[1]))
    except Exception as e: print('못 읽음',d,repr(e)[:200]); continue
    print('밀기',d,'같은 비율',round(float((P==NOW).mean()),4))
    M=np.zeros(NOW.shape,bool); q=xs-np.array([x0,y0,z0]); ok=((q>=0)&(q<np.array([M.shape[2],M.shape[0],M.shape[1]]))).all(1); q=q[ok]; M[q[:,1],q[:,2],q[:,0]]=True
    df=P!=NOW; nm=np.array(io.REG.names)
    print(' 목록 칸',int(M.sum()),'그 중 다름',int((df&M).sum()),'목록 밖 다름',int((df&~M).sum()))
    o=np.argwhere(df&~M); 
    if len(o):
        print('  목록 밖 y분포(지금)',sorted(collections.Counter(((o[:,0]+y0-80)//8*8).tolist()).items()))
        print('  ',collections.Counter(zip(nm[P[df&~M]].tolist(),nm[NOW[df&~M]].tolist())).most_common(25))
    np.savez_compressed(WS/f'Editing/23-0/대조_{N}.npz',P=P,A=NOW,M=M,o=np.array([x0+sx,y0-80,z0+sz]),keys=np.array(io.REG.keys))
