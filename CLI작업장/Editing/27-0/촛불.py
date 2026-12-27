"""남은 어두운 칸에 촛불(3자루, 빛 9)을 귀퉁이부터 놓음 → 새_피라미드안.npz 덮어씀. 속검사.py 다음에 실행"""
import sys,json; sys.path.insert(0,'../26-0'); from 공통 import *
E2=Path(__file__).resolve().parent; d=np.load(E2/'새_피라미드안.npz'); V=ids(d['keys'])[d['v']]; NM=np.array(io.REG.names+['?']); air=NM[V]=='air'; CA=R('candle',candles='3',lit='true',waterlogged='false')
D={tuple(p) for p in json.load(open(E2/'_어두운칸.json'))}; full=lambda y,z,x: NM[V[y+64,z+170,x+170]] in('smooth_sandstone','cut_sandstone','chiseled_sandstone','sandstone')
n=0; P_=[]
while D:
    def sc(p):
        x,y,z=p; w=[not air[y+65,z+b+170,x+a+170] for a,b in((1,0),(-1,0),(0,1),(0,-1))]
        if not full(y,z,x) or not air[y+65,z+170,x+170]: return -99
        k=sum(abs(q[0]-x)+abs(q[2]-z)+abs(q[1]-y)<=7 for q in D); return k+6*((w[0] or w[1]) and (w[2] or w[3]))+(2 if any(w) else -30)
    p=max(sorted(D),key=sc); x,y,z=p
    if sc(p)<-60: print('못 놓음',len(D),sorted(D)[:5]); break
    V[y+65,z+170,x+170]=CA; n+=1; P_.append((x,y,z,any(not air[y+65,z+b+170,x+a+170] for a,b in((1,0),(-1,0),(0,1),(0,-1))))); D={q for q in D if abs(q[0]-x)+abs(q[2]-z)+abs(q[1]-y)>7}
u,i=np.unique(V,return_inverse=True); np.savez_compressed(E2/'새_피라미드안.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u])); print('촛불',n,'벽에 안 붙은',[p[:3] for p in P_ if not p[3]])
