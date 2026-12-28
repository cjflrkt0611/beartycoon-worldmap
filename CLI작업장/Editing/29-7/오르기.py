"""돌무지 꼭대기까지 걷기: 뛰기 있음/없음, 길 위 머리 높이"""
from 볼거리 import *; import inspect; src=inspect.getsource(K.graph); f=sys.argv[1] if len(sys.argv)>1 else '합_돌무지.npz'
A,V,O=(lambda b:(C.load_box(AR,*b),None,(b[0],b[4],b[2])))(BX['돌무지']); V=A.copy(); c,b,a=rdl(f); m=inb(c,BX['돌무지']); c,a=c[m],a[m]; V[c[:,1]-O[1],c[:,2]-O[2],c[:,0]-O[0]]=a
g2={}; exec(compile('from 걷기 import *\nfrom 표 import *\n'+src.replace('dh<=1.25','dh<=.6'),'g','exec'),g2)
def test(t,gr):
    G_,idx,st,h=gr(V); q=np.argwhere(st); s=lambda x,y,z:q[np.argmin(abs(q-[y-O[1],z-O[2],x-O[0]]).sum(1))]; p0,p1=s(*P0),s(4938+4,183,1938+2); F,B_=K.reach(G_,idx,int(idx[tuple(p0)])); w=lambda p:tuple(int(p[k])+O[{0:1,1:2,2:0}[k]] for k in(2,0,1)); k=F&(np.hypot(*(np.mgrid[O[2]:O[2]+V.shape[1],O[0]:O[0]+V.shape[2]]-np.array([1938,4938])[:,None,None]))<24)[None]; print(t,'들머리',w(p0),'꼭대기',w(p1),'오름',bool(F[tuple(p1)]),'내림',bool(B_[tuple(p1)]),'닿은 가장 높은 y',int(np.nonzero(k.any((1,2)))[0].max())+O[1])
P0=(4918,167,1926); test('뛰기',K.graph); test('뛰지 않고',g2['graph'])
