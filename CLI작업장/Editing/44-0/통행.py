"""걸어 닿는 땅 전후, 집터 안 닿음, 어두운 칸, 사람·엔티티와 겹침, 두 칸 턱. python 통행.py"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44+'/../39-0',H44+'/../37-1']
N_=(sys.argv[1:] or ['꾸밈'])[0]
from 놓기 import *; from 걷는땅 import walk; import glob,struct
d=np.load(H44+f'/본/_{N_}.npz',allow_pickle=True); import 사람그림 as SG; m=SG.GT.ids([str(k) for k in d['keys']]); O=[int(i) for i in d['O']]; nm=np.array(io.REG.names).astype(str); R=[]
for F in('A','V'):
    V=m[d[F]]; air,sol,st,ok,L=walk(V,nm); sky=~np.flip(np.maximum.accumulate(np.flip(~air,0),0),0); c=np.bincount(L[ok]); c[0]=0 if L[~ok].size and (L[~ok]==0).all() else c[0]; W=(L==c.argmax())&ok; R.append((V,ok,W,L)); print(F,'설 수 있는 칸',int(ok.sum()),'이어진 칸',int(W.sum()),'땅 위 갇힌 칸',int((ok&sky&~W).sum()))
V,ok,W,L=R[1]; V0,ok0,W0,_=R[0]; col0=W0.any(0); ch=(V!=V0).any(0); box=ND.binary_dilation(ch,iterations=2); t=ok&~W&box[None]; t0=ok0&~W0&box[None]
lb,k=ND.label(t.any(0)); q=ND.sum(np.ones_like(lb),lb,range(1,k+1)); print('바뀐 곳 갇힌 자리 전',int(t0.any(0).sum()),'후',int(t.any(0).sum()),'큰 것',sorted([(int(a),*[int(x) for x in (np.argwhere(lb==i+1)[0][::-1]+[O[0],O[2]])]) for i,a in enumerate(q)],reverse=True)[:12])
if N_=='꾸밈': s=np.s_[6-O[1]+1:6-O[1]+6,3480-O[2]+1:3480-O[2]+8,2338-O[0]+1:2338-O[0]+11]; print('집 안 설 칸',int(ok[s].sum()),'닿음',int(W[s].sum()))
print('못 닿게 된 열',int((col0&~W.any(0)&box).sum()),'그중 물·바위·나무·벽 위',int((col0&~W.any(0)&box&~ok.any(0)).sum()))
X0,X1,Z0,Z1=O[0]+40,O[0]+260,O[2]+40,O[2]+260; n=[]; D_=os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\entities')
for rx in range(X0>>9,(X1>>9)+1):
  for rz in range(Z0>>9,(Z1>>9)+1):
    p_=f'{D_}/r.{rx}.{rz}.mca'
    if not os.path.exists(p_) or not os.path.getsize(p_): continue
    raw=open(p_,'rb').read()
    for i in range(1024):
        p=io.payload(raw,i)
        if not p: continue
        for e in io.parse(p)[1].get('Entities',(9,(10,[])))[1][1]:
            P=[struct.unpack('>d',v)[0] for v in e['Pos'][1][1]]
            if X0<P[0]<X1 and Z0<P[2]<Z1: n.append((e['id'][1],[round(v,1) for v in P],[x for x in e.get('Tags',(9,(8,[])))[1][1]][:3]))
print('이 범위 엔티티',len(n),n[:12]); b=[(io.REG.keys[i]) for i in np.unique(V0[V0!=V]) if not(TT['plant'][i] or TT['air'][i])]; print('덮거나 없앤 원래 블록',b)
tr=np.array([k.endswith(('_leaves','_wood','_log')) for k in nm])[V]; g=t&~np.roll(tr,1,0); g[0]=0; print('나무 위 말고 못 닿는 자리',int(g.sum()),[(int(x)+O[0],int(y)+O[1],int(z)+O[2],nm[V[y-1,z,x]]) for y,z,x in np.argwhere(g)[:24]])
