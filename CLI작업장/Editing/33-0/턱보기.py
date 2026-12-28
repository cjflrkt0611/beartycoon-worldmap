from 도구 import *; b=(900,1260,1020,1260,100,215); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); G=hmap(V,O); L=n=='lava'; T=np.where(L.any(0),V.shape[0]-1-np.argmax(L[::-1],0)+O[1],0)
print('동쪽 z=1070~1115, x 1118~1150 (땅/용암)')
for z in range(1070,1118,3): print(z,' '.join((f'{T[z-O[2],x-O[0]]:>4}L' if T[z-O[2],x-O[0]]>=G[z-O[2],x-O[0]] else f'{G[z-O[2],x-O[0]]:>4} ') for x in range(1118,1150,2)))
def prof(p,q):
    N=int(np.hypot(q[0]-p[0],q[1]-p[1])/2); return [int(G[int(round(p[1]+(q[1]-p[1])*t/N))-O[2],int(round(p[0]+(q[0]-p[0])*t/N))-O[0]]) for t in range(N+1)]
print('서 (1020,1120)->(955,1160)',prof((1020,1120),(955,1160))); print('남서 (1040,1155)->(991,1241)',prof((1040,1155),(991,1241)))
print('동 비탈 바닥 재질',collections.Counter(n[:, 1080-O[2]:1110-O[2],1135-O[0]:1230-O[0]][L[:,1080-O[2]:1110-O[2],1135-O[0]:1230-O[0]]].tolist()))
# 비탈 용암 두께
q=L[:,1095-O[2],1135-O[0]:1235-O[0]].sum(0); print('두께',q[::6]); print('용암 윗면 z=1095', T[1095-O[2],1131-O[0]:1240-O[0]:4]); lv=[io.REG.props[i].get('level') for i in V[L][:0]]; u,c=np.unique([io.REG.keys[i] for i in V[L]],return_counts=True); print(dict(zip(u,c)))
