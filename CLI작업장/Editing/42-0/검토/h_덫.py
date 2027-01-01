"""걸어 들어가거나 떨어질 수 있는데 걸어서 못 나오는 자리(덫): 전·후 비교. 앞으로 퍼짐(바깥에서 갈 수 있는 곳)과 거꾸로 퍼짐(바깥으로 나올 수 있는 곳)의 차이"""
from f_걷기 import *
def both(M,rimg,climb):
    n,w,fl,hb,sol=M; u1=D(n); u1[-1]=1; u2=D(u1); u2[-1]=1; land=((n&~w&U(sol))|hb)&u1; surf=w&~D(w)&u1; wc=w if climb else w&~fl; js=(land|surf)&u2; nu=(n|land)&u1
    def run(fwd):
        seen=rimg&land; fr=seen.copy(); c=0
        while fr.any():
            c+=1
            if fwd: new=side(fr)&nu|side(fr&w)&w|side(U(fr&js))&land|D(fr&~land)&n|D(fr&w)&w|U(fr&wc)&w
            else:
                new=side(fr&nu)|(w&side(fr&w))|(js&D(side(fr&land)))|(~land&U(fr&n))|(w&U(fr&w))|(wc&D(fr&w)); new&=(n|hb)
            fr=new&~seen; seen|=fr
        return seen
    F=run(True); R=run(False); return F,R,land
def go(k,x0=None,x1=None,pad=14,climb=False):
    p=P(k); ch=(p.N!=p.V); c2=ch.any(0); zz,xx=np.nonzero(c2); a,b=max(0,zz.min()-pad),min(c2.shape[0],zz.max()+pad+1); c,d=max(0,xx.min()-pad),min(c2.shape[1],xx.max()+pad+1)
    if x0 is not None: c,d=max(c,x0-p.O[0]),min(d,x1-p.O[0]); q=np.nonzero(c2[:,c:d].any(1))[0]; a,b=max(0,q.min()-pad),min(c2.shape[0],q.max()+pad+1)
    yy=np.nonzero(ch[:,a:b,c:d].any((1,2)))[0]; y0,y1=max(0,yy.min()-6),min(ch.shape[0],yy.max()+12); s=np.s_[y0:y1,a:b,c:d]; O=(c+p.O[0],y0+p.O[1],a+p.O[2]); g={'전':p.F['g'],'후':p.F['G']}; res={}
    for t,A in(('전',p.V[s]),('후',p.N[s])):
        M=masks(p,A); gg=g[t][a:b,c:d]-O[1]; r=np.zeros(A.shape,bool); H=A.shape[0]; Y=np.arange(H)[:,None,None]; r=(np.abs(Y-gg[None]-1)<=1); ed=np.zeros(A.shape[1:],bool); ed[[0,-1]]=1; ed[:,[0,-1]]=1; r&=ed[None]
        F,R,land=both(M,r,climb); trap=F&~R&(land|M[1]); res[t]=trap; l,n=ND.label(ND.binary_dilation(trap,np.ones((3,3,3)))); l=l*trap; o=ND.find_objects(l); L=[]
        cs=ND.binary_dilation(ch[s],np.ones((3,3,3)))
        for i,q in enumerate(o):
            m=l[q]==i+1; e=np.argwhere(m); L.append((int(m.sum()),'바뀐 곳' if (m&cs[q]).any() else '원래',tuple(int(v) for v in(e[:,2].min()+q[2].start+O[0],e[:,0].min()+q[0].start+O[1],e[:,1].min()+q[1].start+O[2])),tuple(int(v) for v in(e[:,2].max()+q[2].start+O[0],e[:,0].max()+q[0].start+O[1],e[:,1].max()+q[1].start+O[2])),'물' if (M[1][q]&m).any() else '마름'))
        L.sort(key=lambda v:-v[0]); 
        if t=='후': L=[v for v in L if v[1]=='바뀐 곳']
        W=M[1]&~D(M[1])&~M[2]; print(k,(x0,x1),t,'덫',len(L),L[:12],'| 수면 칸',int(W.sum()),'못 나오는 수면',int((W&~R).sum()),flush=True)
        if t=='후':
            B=W&~R&ND.binary_dilation(ch[s],np.ones((3,3,3))); l,n=ND.label(B,np.ones((3,3,3))); print('   바뀐 못 가운데 못 나오는 물',[(int((l==i).sum()),tuple(int(v)+o_ for v,o_ in zip(np.argwhere(l==i)[0][::-1],(O[0],O[1],O[2])))) for i in range(1,min(n,15)+1)])
if __name__=='__main__':
    a=sys.argv[1:]; go(a[0],*(map(int,a[1:3]) if len(a)>2 else ()))
