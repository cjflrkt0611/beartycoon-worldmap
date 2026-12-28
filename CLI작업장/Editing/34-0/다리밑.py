"""서쪽 다리 밑 남은 흙벽 → 돌 (독립 검토 14번) → 합_다리밑흙.npz"""
from 공 import *
b=(1605,1630,4855,4890,-25,10); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; I=B.id; n=names(A); E=(TT['air']|TT['plant'])[A]; s=np.zeros(E.shape,bool); s[:,1:]|=E[:,:-1]; s[:,:-1]|=E[:,1:]; s[:,:,1:]|=E[:,:,:-1]; s[:,:,:-1]|=E[:,:,1:]
d=np.isin(n,['dirt','coarse_dirt','rooted_dirt'])&s; d&=np.roll(np.isin(n,['dirt','coarse_dirt','rooted_dirt','grass_block'])&s,1,0)|np.roll(d,-1,0)
for z,y,x in [(q[1],q[0],q[2]) for q in np.argwhere(d)]: V[y,z,x]=I(['stone','andesite','stone','tuff'][(x//3+z//3+y)%4])
lst('합_다리밑흙',A,V,O)
