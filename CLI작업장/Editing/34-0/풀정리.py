import sys; K_=sys.argv[1]; sys.argv[1]='-'
from 쓴뒤검사 import *
BX={'학원':(1622,1930,4630,4966,-30,130),'남':(4930,5030,2280,2360,-10,150),'북':(5110,5180,1550,1610,30,160)}
b=BX[K_]; V=rdw(*b); O=(b[0],b[4],b[2]); W=V.copy(); q=pl(V)
if K_=='학원': A=put(V.copy(),O,['고침학원'],'b'); put(A,O,['학원바위'],'b'); q&=~pl(A)
else: A=put(V.copy(),O,['고침_절벽'],'b'); q&=~pl(A)
n=names(V); b_=np.zeros_like(n); b_[1:]=n[:-1]; print(K_,int(q.sum()),collections.Counter(b_[q].tolist()).most_common(6)); W[q]=AIR; nn=names(W); up=np.zeros_like(q); up[1:]=q[:-1]; W[up&np.isin(n,PL)]=AIR; lst(f'합_풀_{K_}',V,W,O)
