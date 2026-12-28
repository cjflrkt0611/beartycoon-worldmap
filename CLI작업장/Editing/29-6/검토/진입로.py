"""진입로 셋: 길 둘레 6칸만 떼어 걸어 보기, 폭·추락·단·재질"""
from 발 import *
SE={'골목':((5214,-11,3016),(5270,54,2972)),'골짜기':((4462,-11,3778),(4344,57,3836)),'비탈':((4412,-10,2862),(4548,56,2866))}
for n,(s0,s1) in SE.items():
    d=np.load(ED/f'29-1/_줄_{n}.npz'); o=np.load(ED/f'29-1/길_{n}.npz')['o']; pm=d['path']; Z,X=pm.shape; b=(int(o[0]),int(o[0])+X,int(o[2]),int(o[2])+Z,-32,92); O=(b[0],b[4],b[2]); V=ld('후',*b); Q=ctab()[V]; N=names(); cor=ND.binary_dilation(pm>0,iterations=3)
    print('=====',n,b,'줄 칸',int((pm>0).sum()),d.files); Qc=Q.copy(); Qc[:,~cor]=99
    for nm,up in(('뛰기 1칸',1.25),('뛰지 않고',.6)):
        G,idx,P,h=graph(Qc,up=up); a,c=nid(idx,O,s0,6),nid(idx,O,s1,6)
        F,B=bfs(G,a),bfs(G.T.tocsr(),a); print(nm,'들머리',P[a][[2,0,1]]+O,'꼭대기',P[c][[2,0,1]]+O,'오름',bool(F[c]),'내림',bool(B[c]),'길 선 자리',len(P),'닿음',int(F.sum()))
        if up>1 or F[c]:
            D,pr=dijkstra(G,indices=a,unweighted=True,return_predecessors=True); c2=c
            if not F[c]: continue
            L_=[c]; 
            while L_[-1]!=a: L_.append(pr[L_[-1]])
            L_=L_[::-1]; q=P[L_]; hh=h[L_]; dh=np.diff(hh); print('   걸음',len(L_),'뛴 곳(0.6↑)',int((dh>.6).sum()),'반 칸 오름',int(((dh>.1)&(dh<=.6)).sum()),'1칸 넘는 내림',int((dh<-1.05).sum()),'뛴 자리',[tuple((q[i+1][[2,0,1]]+O).tolist()) for i in np.nonzero(dh>.6)[0][:10]])
    # 전체 지형에서 최단로, 폭: 높이차 1.05 안으로 이어지는 선 자리에서 걸음 자리마다 들어가는 가장 큰 정사각형
    G,idx,P,h=graph(Q); a,c=nid(idx,O,s0,6),nid(idx,O,s1,6); D,pr=dijkstra(G,indices=a,unweighted=True,return_predecessors=True); L_=[c]; 
    while L_[-1]!=a: L_.append(pr[L_[-1]])
    print('전체 지형 최단 걸음',len(L_))
    # 길 노면: 줄 칸마다 선 높이(줄 h 와 가까운 것)
    G,idx,P,h=graph(Qc); a=nid(idx,O,s0,6); c=nid(idx,O,s1,6); D,pr=dijkstra(G,indices=a,unweighted=True,return_predecessors=True); L_=[c]
    while L_[-1]!=a: L_.append(pr[L_[-1]])
    L_=L_[::-1]; hm=np.full((idx.shape[0],Z,X),np.nan,np.float32); hm[P[:,0],P[:,1],P[:,2]]=h; Wd=[];Fal=[]
    for i in L_:
        y,z,x=P[i]; best=9; 
        for ux,uz in((1,0),(0,1),(1,1),(1,-1)):
            k=1
            for sg in(1,-1):
                ph,py=h[i],y
                for t in range(1,9):
                    zz,xx=z+uz*t*sg,x+ux*t*sg
                    if not(0<=zz<Z and 0<=xx<X): break
                    col=idx[max(0,py-1):py+2,zz,xx]; j=col[col>=0]
                    if not len(j): break
                    e=j[abs(h[j]-ph).argmin()]
                    if abs(h[e]-ph)>1.05: break
                    ph,py=h[e],P[e][0]; k+=1
            best=min(best,k*(1 if ux*uz==0 else 1.0))
        Wd.append(best); wd=0
        for dz in(-3,-2,-1,0,1,2,3):
            for dx in(-3,-2,-1,0,1,2,3):
                zz,xx=z+dz,x+dx
                if 0<=zz<Z and 0<=xx<X and Q[y+1,zz,xx]in(0,40,41) and Q[y,zz,xx]in(0,40,41):
                    col=Q[:y,zz,xx]; g=np.nonzero((col>0)&(col<40)|(col==99))[0]; dp=y-(g.max()+1) if len(g) else 30; wd=max(wd,dp)
        Fal.append(wd)
    Wd,Fal=np.array(Wd),np.array(Fal); q=P[L_][:,[2,0,1]]+O; print('폭(가운데 줄 기준, 가장 좁은 방향) 분포',dict(sorted(collections.Counter(Wd.tolist()).items())),'좁은 자리',[tuple(q[i].tolist()) for i in np.nonzero(Wd<=2)[0][::3]][:12]); print('3칸 안 낙차 4칸↑ 걸음',int((Fal>=4).sum()),'10칸↑',int((Fal>=10).sum()),'최대',int(Fal.max()),tuple(q[Fal.argmax()].tolist()),'/',len(L_)); 
    g=[V[P[i][0]-1,P[i][1],P[i][2]] for i in L_]; print('노면',collections.Counter(N[g].tolist()).most_common(8)); np.save(HERE/f'_길줄_{n}.npy',np.c_[q,Wd,Fal]); print('줄 표본',[tuple(k) for k in q[::12].tolist()]); near=ND.binary_dilation(pm>0,iterations=1); 
    # 길 위 3칸 안 놓인 물건
    ob=[]
    for i in range(0,len(L_)):
        y,z,x=P[i if False else L_[i]]; 
        for zz in range(max(0,z-2),min(Z,z+3)):
            for xx in range(max(0,x-2),min(X,x+3)):
                for yy in(y,y+1,y+2):
                    nn=N[V[yy,zz,xx]]
                    if nn not in('air',) and not nn.endswith(('terracotta','sandstone')) and nn not in('stone','red_sand','sand'): ob.append((nn,(xx+O[0],yy+O[1],zz+O[2])))
    ob=sorted(set(ob)); print('길 옆 물건',collections.Counter(k[0] for k in ob),[k for k in ob if k[0] in('lantern','short_dry_grass','dead_bush') or 1][:14])
