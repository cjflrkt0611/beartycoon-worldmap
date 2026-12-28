"""난간 없이 바로 떨어지는 자리: 길 노면 칸에서 한 걸음(뛰기 포함) 옆이 4칸 넘게 비는 곳"""
from 발 import *
SE={'골목':((5214,-11,3016),(5270,54,2972)),'골짜기':((4462,-11,3778),(4344,57,3836)),'비탈':((4412,-10,2862),(4548,56,2866))}
for n,(s0,s1) in SE.items():
    d=np.load(ED/f'29-1/_줄_{n}.npz'); o=np.load(ED/f'29-1/길_{n}.npz')['o']; pm=d['path']>0; Z,X=pm.shape; b=(int(o[0]),int(o[0])+X,int(o[2]),int(o[2])+Z,-32,92); O=(b[0],b[4],b[2]); V=ld('후',*b); Q=ctab()[V]; Qc=Q.copy(); Qc[:,~ND.binary_dilation(pm,iterations=1)]=99; G,idx,P,h=graph(Qc); F=bfs(G,nid(idx,O,s0,6)); q=P[F]; hh=h[F]; pas=(Q==0)|(Q>=40)&(Q<50); E=[]
    for (y,z,x),t in zip(q,hh):
        for dz,dx in((0,1),(0,-1),(1,0),(-1,0)):
            zz,xx=z+dz,x+dx
            if not(0<=zz<Z and 0<=xx<X): continue
            k=int(np.ceil(t-.01)); 
            for up in(0,1):
                if pas[k+up:k+up+2,zz,xx].all():
                    g=np.nonzero(~pas[:k+up,zz,xx])[0]; f=(g.max()+Q[g.max(),zz,xx]/16 if len(g) else 0); E.append((float(t-f),(int(x+O[0]),int(y+O[1]),int(z+O[2])))); break
    E=[e for e in E if e[0]>=4]; c=np.array([e[0] for e in E]); L_=np.array([e[1] for e in E]) if E else np.zeros((0,3)); l,k=ND.label(ND.binary_dilation(np.isin(np.arange(Z*X).reshape(Z,X),[(p[2]-O[2])*X+p[0]-O[0] for p in L_]),np.ones((3,3)),iterations=2)); print(n,'길 칸',len(q),'난간 없이 4칸↑ 떨어지는 옆',len(E),'7칸↑',int((c>=7).sum()),'10칸↑',int((c>=10).sum()),'최대',c.max() if len(c) else 0,'곳',k,[tuple(int(v) for v in L_[i])+(round(float(c[i]),1),) for i in np.argsort(-c)[::max(1,len(c)//10)][:10]])
    # 노면 재질 이음, 등 간격
    N=names(); ln=np.argwhere((N=='lantern')[V]&ND.binary_dilation(pm,iterations=5)[None]); print('   등',len(ln),[tuple(int(v) for v in p[[2,0,1]]+O) for p in ln])
