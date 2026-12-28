"""고침2 길을 얹어 검토자의 걷기로 다시 잼: 길검증.py <이름> <npz…>"""
import sys; n=sys.argv[1]; F=sys.argv[2:]; sys.argv=sys.argv[:1]; sys.path.insert(0,'.')
import 발; from 발 import *; from 공용 import rdl,inb
import os; L_=[rdl(f'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/29-6/{f}') for f in F]
def ldn(b):
    V=ld('후',*b)
    for c,_,a in L_: m=inb(c,b); k=c[m]; V[k[:,1]-b[4],k[:,2]-b[2],k[:,0]-b[0]]=a[m]
    return V
SE={'골목':((5214,-11,3016),(5270,54,2972)),'골짜기':((4462,-11,3778),(4344,57,3836)),'비탈':((4395,-10,2863),(4548,56,2866))}
s0,s1=SE[n]; d=np.load(ED/f'29-1/_줄_{n}.npz'); o=np.load(ED/f'29-1/길_{n}.npz')['o']; pm=d['path']; Z,X=pm.shape; b=(int(o[0]),int(o[0])+X,int(o[2]),int(o[2])+Z,-32,92); O=(b[0],b[4],b[2]); V=ldn(b)
Q=ctab()[V]; near=ND.binary_dilation(pm>0,iterations=3)
if n=='비탈': near[2856-O[2]:2870-O[2],4390-O[0]:4416-O[0]]=1
Q2=Q.copy(); Q2[:,~near]=99
for lab,kw in(('뛰기 됨',{}),('뛰지 않고',dict(up=.6))):
    G,idx,Pp,h=graph(Q2,**kw); a,c=nid(idx,O,s0,6),nid(idx,O,s1,6); f,g=bfs(G,a),bfs(G,c); print(n,lab,'오름',bool(f[c]),'내림',bool(g[a]))
G,idx,Pp,h=graph(Q2); a=nid(idx,O,s0,6); C_=nid(idx,O,s1,6); hm=np.full(idx.shape,np.nan,np.float32); hm[Pp[:,0],Pp[:,1],Pp[:,2]]=h
for r in(2,3):
    k=np.ones(len(Pp),bool)
    for dz in range(r):
        for dx in range(r):
            if dz==dx==0: continue
            z,x=Pp[:,1]+dz,Pp[:,2]+dx; gg=(z<Z)&(x<X); fl=np.zeros(len(Pp),bool)
            for dy in range(-2,3):
                y=Pp[:,0]+dy; q=gg&(y>=0)&(y<idx.shape[0]); v=np.full(len(Pp),np.nan); v[q]=hm[y[q],z[q],x[q]]; fl|=abs(v-h)<=1.3*(dz+dx)
            k&=fl
    H=G[k][:,k]; w=np.nonzero(k)[0]; i,j=((Pp[w]-Pp[a])**2).sum(1).argmin(),((Pp[w]-Pp[C_])**2).sum(1).argmin(); FF=bfs(H,i); print(n,f'{r}칸 너비 이어짐',bool(FF[j]),'높이',float(h[w][FF].max()+O[1]))
if n=='비탈':
    G,idx,Pp,h=graph(Q2,up=.6); a,c=nid(idx,O,s0,6),nid(idx,O,s1,6); f=bfs(G,a); import scipy.sparse as SP; g=bfs(SP.csr_matrix(G).T.tocsr(),c)
    pr=lambda m:[tuple((Pp[i][[2,0,1]]+O).tolist())+(float(h[i]+O[1]),) for i in np.nonzero(m)[0][np.argsort(-h[np.nonzero(m)[0]])[:5]]]
    print('아래서 닿은 가장 높은',pr(f)); i=np.nonzero(g)[0]; i=i[np.argsort(h[i])[:5]]; print('위로 갈 수 있는 가장 낮은',[tuple((Pp[q][[2,0,1]]+O).tolist())+(float(h[q]+O[1]),) for q in i])
