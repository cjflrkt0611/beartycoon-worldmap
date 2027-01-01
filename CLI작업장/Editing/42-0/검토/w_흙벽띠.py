from 읽기 import *
from scipy import ndimage as ND
from collections import Counter
for k in KEYS:
    p=P(k); z,x=np.nonzero(p.F['ch']); a,b,c,d=max(0,z.min()-2),z.max()+3,max(0,x.min()-2),x.max()+3; V,N=p.V[:,a:b,c:d],p.N[:,a:b,c:d]; D=p.T(lambda n,q:n in('dirt','grass_block','coarse_dirt','rooted_dirt','podzol')); E=p.T(lambda n,q:(n in AIR or PL(n)) and not WT(n,q)); ch=ND.binary_dilation((N!=V).any(0),iterations=1); r=[]
    for A in(V,N):
        e=E[A]; s=np.zeros_like(e)
        for ax,t in((1,1),(1,-1),(2,1),(2,-1)): s|=np.roll(e,t,ax)
        q=D[A]&s; st=q.copy(); st[2:]&=q[1:-1]&q[:-2]; st[:2]=0; m=st.any(0)&ch; l,n=ND.label(m,np.ones((3,3))); sz=np.bincount(l.ravel())[1:]; i=np.argsort(-sz)[:3]; r.append((int(m.sum()),[(int(sz[j]),tuple(int(v) for v in np.argwhere(l==j+1).mean(0)[::-1]+[c+p.O[0],a+p.O[2]])) for j in i]))
    print(k,'흙 옆면 3칸↑ 드러난 열 전',r[0],'후',r[1])
    g,G=p.F['g'].astype(int),p.F['G'].astype(int); w=p.F['wat']; cc=p.F['ch']; l,n=ND.label(cc|w,np.ones((3,3))); s=np.bincount(l.ravel()); iso=[i for i in range(1,n+1) if s[i]<400 and not w[l==i].any()]; print('   못과 떨어진 바뀐 조각',len(iso),[(int(s[i]),tuple(int(v) for v in np.argwhere(l==i)[0][::-1]+[p.O[0],p.O[2]]),'높이차',sorted(set((G-g)[l==i].tolist()))[:4],Counter(p.nm[p.N[:,l==i][p.N[:,l==i]!=p.V[:,l==i]]].tolist()).most_common(2)) for i in sorted(iso,key=lambda i:-s[i])[:4]])
    # 바깥 테두리에서 원래 땅과 높이 턱
    e=cc&~ND.binary_erosion(cc); o=ND.binary_dilation(cc)&~cc; J=[]
    for zz,xx in np.argwhere(e&~w):
        for dz,dx in((0,1),(0,-1),(1,0),(-1,0)):
            u,v=zz+dz,xx+dx
            if 0<=u<cc.shape[0] and 0<=v<cc.shape[1] and not cc[u,v]:
                h1=abs(int(G[zz,xx])-int(G[u,v])); h0=abs(int(g[zz,xx])-int(g[u,v]))
                if h1>=3 and h1>h0: J.append((h1,h0,(int(xx)+p.O[0],int(zz)+p.O[2])))
    J.sort(reverse=True); print('   테두리에 새로 생긴 3칸↑ 턱',len(J),J[:5])
