from 공통 import *
x0,x1,z0,z1,y0,y1=BOX['쌍둥이']; V=load('두산손질2')[0]; A=load('두산오름')[0]; S=snap('쌍둥이'); T=C.tables(); G=ground(V)+y0; Ga=ground(A)+y0; d=np.load('길_두산오름.npz'); tr=np.zeros(G.shape,bool)
for i in range(6):
    for a,b,_ in d[f'q{i}']: tr[int(round(a)),int(round(b))]=True
s=~(T['air'][V]|T['plant'][V]|T['fluid'][V]|T['tree'][V]); hol=np.array([(T['air'][V[:,j]]&(np.arange(y0,y1)[:,None]<G[j])).sum(0) for j in range(G.shape[0])])
tree=T['tree'][V].any(0); done=(V!=S).any(0); art=T['art'][V]
def show(t,a,b,c,e,H,st=1):
    print(t,'x',a,b); 
    for z in range(c,e+1,st): print(z,' '.join(f"{int(H[z-z0,x-x0]):3d}"+('*' if tr[z-z0,x-x0] else '^' if tree[z-z0,x-x0] else ' ') for x in range(a,b+1,st)))
show('A 지금',1680,1720,3750,3800,G,2)
src=open('산손질2.py',encoding='utf8').read().split("def soft")[0].replace('Path(__file__).with_name','Path').replace("Path('산손질.py')","Path('산손질.py')"); g={'__file__':'산손질2.py','__name__':'x'}; exec(src,g)
V=load('두산손질')[0]
show('ceil',1680,1720,3750,3800,g['ceil'],2); show('keep거리',1680,1720,3750,3800,g['kd'],2)
c=g['cv']; j=np.argwhere(c[:,:, :]); 
for z,x in ((3766,1702),(3780,1694),(3768,1706)):
    col=[int(y+y0) for y in range(V.shape[0]) if T['air'][V[y,z-z0,x-x0]] and y+y0<G[z-z0,x-x0]]; print(z,x,col[:3],col[-3:],len(col))
