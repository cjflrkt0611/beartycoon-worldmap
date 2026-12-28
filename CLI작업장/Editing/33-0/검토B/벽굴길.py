from 자동 import *
X=[(x,z) for x in range(4270,5640,230) for z in range(1290,2420,230)]; k=int(sys.argv[1])
for j,(x,z) in enumerate(X):
    if j%4!=k: continue
    x0,x1,z0,z1,y0,y1=x-24,x+254,z-24,z+254,-40,200
    V,A,ch,I,aa=two('바람벽',x0,x1,z0,z1,y0,y1)
    if not ch.any(): continue
    O=(x0,y0,z0); P=lambda W:(TT['air']|TT['plant'])[W]; a,v=P(A),P(V)
    # 바깥과 이어진 빈칸: 맨 위 하늘에서
    def ext(p):
        l,n=ND.label(p); s=np.unique(l[-1]); r=np.zeros(n+1,bool); r[s]=1; r[0]=0; return r[l],l
    ea,_=ext(a); ev,lv=ext(v); shut=ea&v&~ev; l,n=ND.label(shut); z_=np.bincount(l.ravel()); 
    o=[(int(z_[i]),P3(np.argwhere(l==i)[0],O)) for i in np.argsort(-z_[1:])[:8]+1 if z_[i]>=6] if n else []
    # 지붕 덮였던(동굴) 빈칸이 메워진 곳
    cov=np.zeros_like(a); s=~a&~(TT['tree']|TT['fluid'])[A]; cov=(np.cumsum(s[::-1],0)[::-1]>0)&a; fl=cov&~v&ch; l2,n2=ND.label(ND.binary_dilation(fl,iterations=2)); l2=l2*fl; z2=np.bincount(l2.ravel()); 
    o2=[(int(z2[i]),P3(np.argwhere(l2==i).min(0),O),P3(np.argwhere(l2==i).max(0),O)) for i in np.argsort(-z2[1:])[:6]+1 if z2[i]>=20] if n2 else []
    art=TT['art']; aA=art[A]; q=aA&~art[V]&ch; near=ND.binary_dilation(ch,iterations=2)&aA; nm=LN(A)
    up=np.zeros_like(a); up[1:]=aA[:-1]; up2=np.zeros_like(a); up2[2:]=aA[:-2]; blk=(up|up2)&a&~v&ch
    print(f'\n== x{x0}~{x1} z{z0}~{z1}: 막힌 굴',o,'| 지붕 밑 빈칸 메움',o2,'| 없앤 인공',int(q.sum()),'| 옆 인공',int(near.sum()),cnt(nm[near],6),'| 인공 위 빈칸 메움',int(blk.sum()),[P3(p,O) for p in np.argwhere(blk)[:4]]); sys.stdout.flush()
