"""설계한 물이 한 덩어리로 이어지나(면으로 닿은 물, 흐르는 물 포함): 이어짐.py <자리>…"""
import sys; sys.path.insert(0,'검토')
from 읽기 import *
from scipy import ndimage as ND
for k in sys.argv[1:]:
    p=P(k); w=p.T(WT)[p.N]; l,n=ND.label(w); src=w&(p.N!=p.V); a=np.bincount(l[src],minlength=n+1); o=np.argsort(-a)[:6]; r=[]
    for i in o:
        if a[i]<20: continue
        q=np.argwhere(l==i); r.append((int(a[i]),p.xyz([q.min(0),q.max(0)])))
    print(k,'새 물 덩어리',len(r),r)
