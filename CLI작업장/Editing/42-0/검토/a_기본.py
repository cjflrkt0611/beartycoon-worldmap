from 읽기 import *
from collections import Counter
d=np.load('합_물가.npz'); c=d['c']; key=d['keys'].astype(str); bu=set()
import re
tot=0
for k in KEYS:
    p=P(k); b=p.B; m=(c[:,0]>=b[0])&(c[:,0]<b[1])&(c[:,2]>=b[2])&(c[:,2]<b[3]); cc=c[m]; iy,iz,ix=cc[:,1]-b[4],cc[:,2]-b[2],cc[:,0]-b[0]
    ch=p.N!=p.V; st=lambda q:q if ':' in q else 'minecraft:'+q
    ok=(iy>=0)&(iy<p.V.shape[0]); KK=np.array([st(q) for q in p.K]); kk=np.array([st(q) for q in key])
    vb=(KK[p.V[iy,iz,ix]]==kk[d['b'][m]]).mean(); va=(KK[p.N[iy,iz,ix]]==kk[d['a'][m]]).mean()
    M=np.zeros_like(ch); M[iy,iz,ix]=1; print(k,S[k]['name'],'V≠N',int(ch.sum()),'합',int(m.sum()),'전 같음',vb,'후 같음',va,'N에만',int((ch&~M).sum()),'합에만',int((M&~ch).sum())); tot+=ch.sum()
    s=Counter(p.nm[p.V[ch]].tolist()); a=Counter(p.nm[p.N[ch]].tolist()); print('   전',s.most_common(40)); print('   후',a.most_common(40))
print(tot,len(c),'상자 겹침 확인', len(np.unique(c,axis=0)))
