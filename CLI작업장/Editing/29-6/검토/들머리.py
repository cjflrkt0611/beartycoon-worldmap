"""길3 들머리가 바깥 땅과 이어지는지: 들머리에서 닿는 곳 / 들머리로 올 수 있는 곳 (길 칸은 빼고)"""
from 발 import *
SE={'골목':((5214,-11,3016),(5270,54,2972)),'골짜기':((4462,-11,3778),(4344,57,3836)),'비탈':((4412,-10,2862),(4548,56,2866))}
for n,(s0,s1) in SE.items():
    b=(s0[0]-90,s0[0]+91,s0[2]-90,s0[2]+91,-32,70); O=(b[0],b[4],b[2])
    for w in('전','후'):
        V=ld(w,*b); Q=ctab()[V]; G,idx,P,h=graph(Q); a=nid(idx,O,s0,6); F=bfs(G,a); B=bfs(G.T.tocsr(),a); e=lambda M:(P[:,1]<3)|(P[:,2]<3)|(P[:,1]>177)|(P[:,2]>177)
        r=np.hypot(P[:,1]+O[2]-s0[2],P[:,2]+O[0]-s0[0]); print(n,w,'시작 발',(P[a]+[O[1],O[2],O[0]]).tolist(),'나가 닿는 칸',int(F.sum()),'들어올 수 있는 칸',int(B.sum()),'둘 다',int((F&B).sum()),'상자 가장자리 오가기',int((F&B&e(0)).sum()))
        k=F&B&(r<14); print('   14칸 안 오가는 칸',int(k.sum()),'y 범위',(P[k,0].min()+O[1],P[k,0].max()+O[1]) if k.any() else None)
        if w=='후' and n=='비탈':
            pm=np.load(ED/'29-1/_줄_비탈.npz')['path']>0; o=np.load(ED/'29-1/길_비탈.npz')['o']; zz=P[:,1]+O[2]-int(o[2]); xx=P[:,2]+O[0]-int(o[0]); inn=(zz>=0)&(zz<pm.shape[0])&(xx>=0)&(xx<pm.shape[1]); pd=ND.binary_dilation(pm,iterations=1); t=np.zeros(len(P),bool); t[inn]=pd[zz[inn],xx[inn]]; t&=r>7; q=np.nonzero(~t)[0]; H=G[q][:,q]; i=int(np.searchsorted(q,a)); F2=bfs(H,i); B2=bfs(H.T.tocsr(),i); m=F2&B2; print('   길 칸을 막고 오가는 칸',int(m.sum()),'가장자리까지',int((m&e(0)[q]).sum()),'들어오기만',int(B2.sum()),'나가기만',int(F2.sum()))
            y0=P[a,0]; N=names()
            for dy in(0,): 
                for z in range(76,112): print(z+O[2],''.join('#' if Q[y0+dy,z,x]!=0 else ('o' if Q[y0+dy-1,z,x] in(16,8) else '.') for x in range(66,112)))
