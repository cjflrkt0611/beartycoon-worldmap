"""맵 전체: 땅 높이(나무 빼고), 하늘 트인 물 수면 높이, 물 깊이. 읽기만. _물.npz"""
import sys,os,time
def one(a):
    from 공 import np,TT,rdw
    rx,rz=a; p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'_물조각',f'{rx}_{rz}.npz')
    if os.path.exists(p): return a,0
    V=rdw(rx*512,rx*512+512,rz*512,rz*512+512,-64,320); skip=(TT['air']|TT['plant']|TT['tree']); import 도구
    nm=np.array(도구.io.REG.names+['?']).astype(str); wat=np.isin(nm,['water','kelp','kelp_plant','seagrass','tall_seagrass','bubble_column','lily_pad'])
    w=wat[V]; s=~skip[V]&~w; H=V.shape[0]
    g=np.where(s.any(0),H-1-np.argmax(s[::-1],0),0); wt=np.where(w.any(0),H-1-np.argmax(w[::-1],0),-1)
    ok=wt>g; d=np.zeros_like(g); 
    d=np.where(ok,wt-g,0); t=np.take_along_axis(V,g[None],0)[0]
    np.savez_compressed(p,g=(g-64).astype(np.int16),w=np.where(ok,wt-64,-999).astype(np.int16),d=d.astype(np.int16),n=nm[t]); return a,int(ok.sum())
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; import os; t=time.time(); os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)),'_물조각'),exist_ok=True)
    from 공 import AR; R=sorted(tuple(map(int,f.name.split('.')[1:3])) for f in AR.glob('r.*.*.mca')); R=[r for r in R if 0<=r[0]<12 and 0<=r[1]<12]; print(AR,len(R),flush=True)
    with ProcessPoolExecutor(6) as ex:
        for a,k in ex.map(one,R): pass
    print('끝',round(time.time()-t,1))
