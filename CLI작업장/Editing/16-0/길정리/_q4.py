import numpy as np, collections
D=np.load('판독2.npz'); OX,OZ=[int(v) for v in D['origin']]; gn=D['gnames']; G=D['G']; GB=D['GB']
N=gn[np.clip(GB,0,None)]
dp=(N=='dirt_path')&(GB>=0)
def sl(x0,z0,x1,z1): return (slice(z0-OZ,z1-OZ+1),slice(x0-OX,x1-OX+1))
from scipy import ndimage as nd
for name,b,ymax in [('바람상자',(4250,1330,5830,2540),199),('사막북서',(4068,2635,4575,3031),999)]:
    s=sl(*b); m=dp[s]&(G[s]<=ymax); zz,xx=np.nonzero(m)
    # ground around: natural non-path within r3
    nb=nd.binary_dilation(m,iterations=3)&~dp[s]
    print(name,'흙길',int(m.sum()),'Y',G[s][m].min(),G[s][m].max(),'x',xx.min()+b[0],xx.max()+b[0],'z',zz.min()+b[1],zz.max()+b[1],'둘레',collections.Counter(N[s][nb].tolist()).most_common(6))
    lab,n=nd.label(m,np.ones((3,3))); sz=np.bincount(lab.ravel())[1:]; print('  무리',n,'큰것',sorted(sz)[-6:])
m2=dp[sl(4250,1330,5830,2540)]; print('바람상자 전체 흙길',int(m2.sum()),'Y>=200',int((m2&(G[sl(4250,1330,5830,2540)]>=200)).sum()))
