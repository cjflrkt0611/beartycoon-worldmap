"""새로 새는 물, 전에는 닿았는데 이제 안 닿는 땅(나무 위 제외). python 자리찾기.py <이름>"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44+'/../39-0',H44+'/../37-1']; N_=sys.argv[1]
from 놓기 import *; from 걷는땅 import walk
d=np.load(H44+f'/본/_{N_}.npz',allow_pickle=True); import 사람그림 as SG; m=SG.GT.ids([str(k) for k in d['keys']]); O=[int(i) for i in d['O']]; nm=np.array(io.REG.names).astype(str); A,V=m[d['A']],m[d['V']]
def leak(V):
    w=np.isin(nm,['water','seagrass','tall_seagrass','kelp','kelp_plant'])[V]; e=(TT['air'][V]|TT['plant'][V]|(nm=='lily_pad')[V])&~w; L=np.zeros_like(w)
    for a,b in((1,0),(-1,0),(0,1),(0,-1)): L|=np.roll(w,(a,b),(1,2))&e
    L[:-1]|=w[1:]&e[:-1]; return L
n=leak(V)&~leak(A); print('새로 새는 자리',[(int(x)+O[0],int(y)+O[1],int(z)+O[2],nm[V[y,z,x]],nm[A[y,z,x]]) for y,z,x in np.argwhere(n)][:20])
def go(V): a,s,st,ok,L=walk(V,nm); c=np.bincount(L[ok]); c[0]=0; return ok,(L==c.argmax())&ok
ok0,W0=go(A); ok,W=go(V); tr=np.array([k.endswith(('_leaves','_wood','_log')) for k in nm])[V]; c0=W0.any(0); t=ok&~W&c0[None]&~W.any(0)[None]; t[1:]&=~tr[:-1]
lb,k=ND.label(t.any(0),np.ones((3,3))); [print(int((lb==i+1).sum()),[(int(x)+O[0],int(y)+O[1],int(z)+O[2],nm[V[y-1,z,x]]) for y,z,x in np.argwhere(t&(lb==i+1)[None])][:4]) for i in range(k)]
