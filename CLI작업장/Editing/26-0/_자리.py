from 공통 import *
x0,x1,z0,z1,y0,y1=BOX['쌍둥이']; V=load('두산손질')[0]; A=load('두산오름')[0]; S=snap('쌍둥이'); T=C.tables(); G=ground(V)+y0; Ga=ground(A)+y0; d=np.load('길_두산오름.npz'); tr=np.zeros(G.shape,bool)
for i in range(6):
    for a,b,_ in d[f'q{i}']: tr[int(round(a)),int(round(b))]=True
s=~(T['air'][V]|T['plant'][V]|T['fluid'][V]|T['tree'][V]); hol=np.array([(T['air'][V[:,j]]&(np.arange(y0,y1)[:,None]<G[j])).sum(0) for j in range(G.shape[0])])
tree=T['tree'][V].any(0); done=(V!=S).any(0); art=T['art'][V]
def show(t,a,b,c,e,H,st=1):
    print(t,'x',a,b); 
    for z in range(c,e+1,st): print(z,' '.join(f"{int(H[z-z0,x-x0]):3d}"+('*' if tr[z-z0,x-x0] else '^' if tree[z-z0,x-x0] else ' ') for x in range(a,b+1,st)))
show('B 지금',1832,1864,3832,3864,G,2); show('B 앞',1832,1864,3832,3864,Ga,2); show('B 빈칸',1832,1864,3832,3864,hol,2)
show('A 지금',1680,1716,3752,3790,G,2); show('A 앞',1680,1716,3752,3790,Ga,2); show('A 빈칸',1680,1716,3752,3790,hol,2)
show('C',1804,1830,3812,3904,G,3); show('6',1872,1892,3696,3786,G,3)
show('D',1754,1766,3746,3760,G); show('10',1738,1752,3750,3762,G)
