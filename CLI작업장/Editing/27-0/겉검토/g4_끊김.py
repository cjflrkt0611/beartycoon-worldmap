from g2_그래프 import *
V=crop(full()); g=G(V); s=g.node(0,-14,172); NM=np.array(io.REG.names+['?'])
def gt(x,y,z): return V[y-Y0,z+R,x+R]
# 덫 둘레 땅높이
O=crop(full('겉_지금')); gr=lambda A: ground(A)+Y0
g1,g0=gr(V),gr(O)
for k in range(4):
    print(SN[k],'면 앞 땅높이 (줄=w 150..166, 칸=u -26..26 두칸씩)  지금')
    for w in range(150,168,2): print(w,' '.join(f"{int(g1[rot(k,u,w)[1]+R,rot(k,u,w)[0]+R]):4d}" for u in range(-26,27,2)),'  전 ',' '.join(f"{int(g0[rot(k,u,w)[1]+R,rot(k,u,w)[0]+R]):4d}" for u in range(-26,27,4)))
# 점프가 드는 자리: 정문에서 문 안까지 0점프 가중 최단
import heapq
def wpath(a,b,jc=1000,up=1.25,down=1.05):
    m=(g.h<=up)&(g.h>=-down); M=sp.csr_matrix((1+jc*(g.h[m]>.6),(g.a[m],g.b[m])),(g.N,g.N)); d,p=cg.dijkstra(M,indices=a,return_predecessors=True); q=[b]
    if p[b]<0: return None
    while q[-1]!=a: q.append(p[q[-1]])
    return q[::-1],d[b]
def name(i): p=g.pos(i); return io.REG.keys[gt(*p)].split(':')[-1]
def show(t,a,b,down=1.05):
    r=wpath(a,b,down=down)
    if r is None: print(t,'길 없음'); return
    q,d=r; js=[(g.pos(q[i]),name(q[i]),g.pos(q[i+1]),name(q[i+1])) for i in range(len(q)-1) if (g.E[q[i+1]].max()-g.E[q[i]].min()>0) and stephi(q[i],q[i+1])>.6]
    print(t,'칸',len(q),'점프',len(js),'최소 머리',min(int(g.clr[i]) for i in q)); [print('    ',j) for j in js[:12]]
def stephi(i,j):
    dz,dx=g.P[j,1]-g.P[i,1],g.P[j,2]-g.P[i,2]; e={(1,0):0,(-1,0):1,(0,1):2,(0,-1):3}[(int(dz),int(dx))]; return float((g.E[j,e^1]-g.E[i,e]).min())
n=g.node
def N(k,u,y,w): x,z=rot(k,u,w); return n(x,y,z)
if __name__=='__main__':
    for k in range(4):
        x,z=rot(k,0,172); y=max(y for y in range(-24,0) if n(x,y,z)>=0); print(SN[k],'들머리',(x,y,z))
        a=n(x,y,z); show(SN[k]+' 들머리→문앞',a,N(k,0,3,136)); show(' 문앞→문안',N(k,0,3,136),N(k,0,3,120))
        for sg in(1,-1):
            show(f' 문안→탑문 {sg}',N(k,0,3,120),N(k,sg*19,25,131)); show(f' 탑문→문안 {sg}',N(k,sg*19,25,131),N(k,0,3,120))
        show(' 탑문→넓은단 가운데',N(k,19,25,131),N(k,0,25,122)); show(' 넓은단→둘째 단',N(k,0,25,122),N(k,12,54,78)); show(' 둘째 단→사당 앞',N(k,12,54,78),N(k,0,75,57)); show(' 넓은단→사당 앞',N(k,0,25,122),N(k,0,75,57))
        for sg in(1,-1): show(f' 사당→꼭대기 단 {sg}',N(k,0,75,57),N(k,sg*13,102,23))
        show(' 꼭대기 단→정자 속',N(k,13,102,23),N(k,7,104,7)); show(' 내려오기 정자→들머리',N(k,7,104,7),a)
    show('남문안→전당',N(0,0,3,120),N(0,0,3,60))
