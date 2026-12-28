from 발 import *
b=(5168,5201,3112,3146,-20,16); O=(b[0],b[4],b[2]); V=ld('후',*b); A=ld('전',*b); N=names(); Q=ctab()[V]; G,idx,P,h=graph(Q)
for y in(-12,-11,-10,-9,-8,-7): 
    print('y',y,'(소문자=전과 같음, 대문자=바뀜)')
    for z in range(3124,3139): print(z,' '.join((lambda s,c:(s.upper() if c else s))(str(N[V[y-O[1],z-O[2],x-O[0]]])[:6].ljust(6),V[y-O[1],z-O[2],x-O[0]]!=A[y-O[1],z-O[2],x-O[0]]) for x in range(5176,5191)))
i=nid(idx,O,(5183,-11,3131),3); F=bfs(G,i); print(P[i]+[O[1],O[2],O[0]],'양탄자 위에서 닿는 칸',int(F.sum()),(P[F].min(0)+[O[1],O[2],O[0]]).tolist(),(P[F].max(0)+[O[1],O[2],O[0]]).tolist())
