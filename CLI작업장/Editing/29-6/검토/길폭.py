"""진입로 폭: 3칸·2칸 너비 몸으로 끝까지 가는지(길 둘레 6칸 안), 가파른 굽이·추락 자리"""
from 발 import *
SE={'골목':((5214,-11,3016),(5270,54,2972)),'골짜기':((4462,-11,3778),(4344,57,3836)),'비탈':((4412,-10,2862),(4548,56,2866))}
for n,(s0,s1) in SE.items():
    d=np.load(ED/f'29-1/_줄_{n}.npz'); o=np.load(ED/f'29-1/길_{n}.npz')['o']; pm=d['path']; Z,X=pm.shape; b=(int(o[0]),int(o[0])+X,int(o[2]),int(o[2])+Z,-32,92); O=(b[0],b[4],b[2]); V=ld('후',*b); Q=ctab()[V]; Q[:,~ND.binary_dilation(pm>0,iterations=3)]=99; G,idx,P,h=graph(Q); a=nid(idx,O,s0,6); C_=nid(idx,O,s1,6)
    hm=np.full(idx.shape,np.nan,np.float32); hm[P[:,0],P[:,1],P[:,2]]=h
    def ok(r):
        k=np.ones(len(P),bool)
        for dz in range(0,r):
            for dx in range(0,r):
                if dz==dx==0: continue
                z,x=P[:,1]+dz,P[:,2]+dx; g=(z<Z)&(x<X); f=np.zeros(len(P),bool)
                for dy in range(-2,3):
                    y=P[:,0]+dy; q=g&(y>=0)&(y<idx.shape[0]); v=np.full(len(P),np.nan); v[q]=hm[y[q],z[q],x[q]]; f|=abs(v-h)<=1.3*(dz+dx)
                k&=f
        return k
    for r in(2,3,4):
        k=ok(r); H=G[k][:,k]; w=np.nonzero(k)[0]; e0=((P[w]-P[a])**2).sum(1); e1=((P[w]-P[C_])**2).sum(1); i,j=e0.argmin(),e1.argmin(); F=bfs(H,i); far=P[w][F]; print(n,f'{r}칸 너비','이어짐',bool(F[j]),'남은 자리',int(k.sum()),'가장 높이 닿은 발',float(h[w][F].max()+O[1]) if F.any() else None)
        if not F[j]:
            import scipy.sparse.csgraph as CG; nc,lb=CG.connected_components(H,directed=False); z=np.bincount(lb); T_=[(int(z[q]),(P[w][lb==q][:,[2,0,1]].min(0)+O).tolist(),(P[w][lb==q][:,[2,0,1]].max(0)+O).tolist()) for q in np.argsort(-z)[:7] if z[q]>15]; print('    토막',sorted(T_,key=lambda t:t[1][1]))


