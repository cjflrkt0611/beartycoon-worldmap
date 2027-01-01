"""등불·무늬·방 안 자리의 걷는 길이(사다리 포함 걷는 칸)와 방 평면"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; os.chdir(H+'/../37-1'); from 읽기 import *; from 팩 import 자리읽기; 자=자리읽기(); from collections import deque
for i in(7,17):
    s=자[i]; P=s['등']+[s['곰자리']]; x0=int(min(p[0] for p in P))-12; x1=int(max(p[0] for p in P))+13; z0=int(min(p[2] for p in P))-12; z1=int(max(p[2] for p in P))+13; y=s['등'][0][1]; G=땅(x0,x1,z0,z1,y-12,y+12); ox,oy,oz=G.o; i7=lambda p:(int(p[1])-oy,int(p[2])-oz,int(p[0])-ox)
    def bfs(a):
        D={a:0}; q=deque([a])
        while q:
            c=q.popleft()
            for d in((0,1),(0,-1),(1,0),(-1,0)):
                for h in(0,1,-1,-2):
                    n=(c[0]+h,c[1]+d[0],c[2]+d[1])
                    if n in D or not all(0<=n[k]<G.W.shape[k] for k in range(3)) or not(G.ok[n]>0): continue
                    D[n]=D[c]+1; q.append(n)
        return D
    print(i,'등불 사이 걸음'); [print('  ',[bfs(i7(a)).get(i7(b)) for b in P]) for a in P]
s=자[7]; G=땅(3008,3046,3220,3252,90,115); G.표(103,3008,3044,3221,3250); G.표(104,3008,3044,3221,3250)
G=땅(3212,3236,3230,3256,125,148); G.표(138,3212,3234,3232,3254); G.표(139,3212,3234,3232,3254)
