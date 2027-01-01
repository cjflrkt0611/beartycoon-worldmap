"""18번: 밭을 밟지 않는 물가 길 다섯 점 찾기"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; os.chdir(H+'/../37-1'); from 읽기 import *; import scipy.ndimage as ND
G=땅(3180,3460,2750,3030,70,150); n=G.nm; u=np.zeros_like(G.V); u[1:]=G.V[:-1]; ox,oy,oz=G.o; wat=n[G.V]=='water'; up=np.zeros_like(wat); up[:-1]=G.air[1:]>0; wat&=up; farm=(n[G.V]=='farmland').any(0)|(n[G.V]=='wheat').any(0); WY=np.where(wat.any(0),wat.argmax(0),-99); df=ND.distance_transform_edt(~farm); ok=G.W&G.fre&np.isin(n[u],['grass_block','dirt_path','coarse_dirt','gravel','packed_mud','mossy_cobblestone','cobblestone','stone','andesite']); ok[:-1]&=G.fre[1:]; ok&=(df>=1)[None]
dw,(iz,ix)=ND.distance_transform_edt(~wat.any(0),return_indices=True); top=np.where(ok.any(0),ok.shape[0]-1-ok[::-1].argmax(0),-1); C=np.argwhere((top>=0)&(dw<=2.3)&(abs(WY[iz,ix]-top)<=2)); rng=np.random.default_rng(1); print(len(C)); B=[]
def line(a,b):
    p=None
    for t in np.linspace(0,1,40):
        z,x=np.round(a+(b-a)*t).astype(int); h=top[z,x]
        if h<0 or df[z,x]<1 or (p is not None and abs(h-p)>1): return False
        p=h
    return True
for _ in range(1500):
    P=[C[rng.integers(len(C))]]
    while len(P)<5:
        d=np.hypot(*(C-P[-1]).T); q=C[(top[C[:,0],C[:,1]]<=top[tuple(P[-1])])&(d>=6)&(d<=14)&np.all([np.hypot(*(C-p).T)>=6 for p in P],0)]; rng.shuffle(q); q=next((c for c in q[:25] if line(P[-1],c)),None)
        if q is None: break
        P.append(q)
    if len(P)==5: B.append([(int(p[1])+ox+.5,int(top[tuple(p)])+oy,int(p[0])+oz+.5,round(float(dw[tuple(p)]),1)) for p in P])
print(len(B)); import collections; print(collections.Counter((int(b[2][0])//30*30,int(b[2][2])//30*30) for b in B)); seen=set()
for b in B:
    k=(int(b[2][0])//30,int(b[2][2])//30)
    if k not in seen: seen.add(k); print(b)
