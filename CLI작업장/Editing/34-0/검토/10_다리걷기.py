from 공통검 import *
from importlib import import_module; B=import_module('9_다리끝').B
def top(V,O,x,z,ref):
    """x,z 에서 ref 높이에 가장 가까운 서는 칸 y(발 자리)"""
    c=V[:,z-O[2],x-O[0]]; a=E(c[None])[0]; ys=[y for y in range(1,len(c)-1) if a[y] and a[y+1] and not a[y-1]]; return min(ys,key=lambda y:abs(y+O[1]-ref))
for k in [int(v) for v in sys.argv[1:]] or range(7):
    t,a,ax,e0,e1=B[k]; M=46; b=(a-45,a+52,e0-M,e1+M+1,100,200) if ax=='z' else (e0-M,e1+M+1,a-45,a+52,100,200); V=rdw(*b); O=(b[0],b[4],b[2]); V[names(V)=='cave_air']=AIR
    m=(e0+e1)//2; x,z=(a+3,m) if ax=='z' else (m,a+3); ys=np.nonzero(np.isin(names(V[:,z-O[2],x-O[0]]),['spruce_planks','spruce_slab']))[0].max()+O[1]+1
    D,st=walk(V,(top(V,O,x,z,ys),z-O[2],x-O[0])); r=(D>=0); cols=r.any(0) if ax=='z' else r.any(0).T; p0=e0-M
    s0=int(cols[:e0-p0].sum()); s1=int(cols[e1-p0+1:].sum()); far0=int(cols[:12].sum()); far1=int(cols[-12:].sum())
    # 끝줄에서 바로 바깥 줄로 이어지는 폭
    H=V.shape[0]; W=[]
    for i,s in((e0,-1),(e1,1)):
        c=0; det=[]
        for q in range(a,a+7):
            xx,zz=(q,i) if ax=='z' else (i,q); x2,z2=(q,i+s) if ax=='z' else (i+s,q); y0=[y for y in np.nonzero(D[:,zz-O[2],xx-O[0]]>=0)[0]]; y1=[y for y in np.nonzero(D[:,z2-O[2],x2-O[0]]>=0)[0]]
            y0=max(y0)+O[1] if y0 else None; y1=max(y1)+O[1] if y1 else None; det.append((y0,y1)); c+=bool(y0 and y1 and abs(y0-y1)<=1)
        W.append((c,det))
    print(t,'다리 가운데서 걸어 닿는 열: 시작 쪽',s0,'(멀리 12줄',far0,') 끝 쪽',s1,'(멀리',far1,')'); print('   시작 끝줄→바깥 높이차 1 이하인 줄',W[0]); print('   끝',W[1])
