"""곳마다 곰·퍼즐 자리를 정본 땅에서 맞춤(읽기만) → 본/자리.json. python 자리잡기.py [번호…]
뜻한 자리(닻)에서 가장 가까운, 설 수 있고 걸어 닿고 머리가 트인 칸을 고른다. 모양이 있는 퍼즐은 모양 전체가 들어가는 곳을 찾는다."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../40-1',H+'/../37-1']; os.chdir(H+'/../37-1')
from 읽기 import *; from 곳 import 곳; import json; from multiprocessing import Pool
class 판:
    def __init__(s,n):
        _,cx,cz=곳[n][:3]; s.R=56; s.o=(cx-s.R,-64,cz-s.R); G=땅(cx-s.R,cx+s.R,cz-s.R,cz+s.R,-64,120); s.G=G; s.V=G.V; s.nm=G.nm; tp=np.append(TT['plant'],np.zeros(len(s.nm)-len(TT['plant']),bool)); s.plant=tp[s.V]; s.wat=(s.nm=='water')[s.V]; s.air=np.isin(s.nm,('air','cave_air','light'))[s.V]; s.fre=s.air|s.plant; s.so=~(s.air|s.plant|s.wat); s.W=G.W&s.fre; s.W[:-1]&=s.fre[1:]; s.W[:-2]&=s.fre[2:]; s.st=G.st&s.fre
    def q(s,x,y,z): return (y+64,z-s.o[2],x-s.o[0])
    def ys(s,x,z): return [int(k)-64 for k in np.nonzero(s.W[:,z-s.o[2],x-s.o[0]])[0]]
    def 서기(s,x,z,y=None):
        c=s.ys(x,z)
        if not c: return None
        return (max(c) if y is None else min(c,key=lambda v:abs(v-y))) if y is None or min(abs(v-y) for v in c)<=2 else None
    def 모양(s,닻,꼴,r=10,dy=0,y=None,풀=.6,돌림=(0,)):
        """꼴=[(dx,dz)…] 모두 같은 높이(±dy)로 설 수 있는 가운데"""
        best=None
        for dx in range(-r,r+1):
            for dz in range(-r,r+1):
                d=math.hypot(dx,dz)
                if d>r or best and d>=best[0]: continue
                x,z=닻[0]+dx,닻[1]+dz; y0=s.서기(x,z,y)
                if y0 is None: continue
                for t in 돌림:
                    P=[(x+round(a*math.cos(t)-b*math.sin(t)),z+round(a*math.sin(t)+b*math.cos(t))) for a,b in 꼴]
                    if all(any(s.W[s.q(u,y0+e,w)] for e in range(-dy,dy+1)) for u,w in P):
                        c=d+풀*sum(bool(s.plant[s.q(u,y0,w)]) for u,w in P)/max(1,len(P)/4)
                        if best is None or c<best[0]: best=(c,(x,y0,z),t)
        return best and (best[1],best[2])
    def 점(s,x,z,y=None,r=6):
        b=s.모양((x,z),[(0,0)],r,0,y,.4); return b and b[0]
    def 보임(s,a,b):
        a=np.array(a,float); b=np.array(b,float); L=np.linalg.norm(b-a)
        for t in np.arange(.4,L-.5,.2):
            p=a+(b-a)*t/L; k=s.q(math.floor(p[0]),math.floor(p[1]),math.floor(p[2]))
            if not all(0<=i<n for i,n in zip(k,s.V.shape)) or s.so[k]: return False
        return True
    def 풀사이(s,a,b):
        a=np.array(a,float); b=np.array(b,float); L=np.linalg.norm(b-a); return sum(bool(s.plant[s.q(*[math.floor(v) for v in a+(b-a)*t/L])]) for t in np.arange(.6,L-.6,.5))/2
    def 보기(s,점들,r0=5,r1=12,쪽=None,y=None):
        """점들이 모두 보이는 설 자리. 쪽=(dx,dz) 이면 그쪽에서 봄"""
        c=np.mean([p[:3] for p in 점들],0); best=None
        for dx in range(-r1,r1+1):
            for dz in range(-r1,r1+1):
                d=math.hypot(dx,dz)
                if not r0<=d<=r1: continue
                x,z=int(c[0])+dx,int(c[2])+dz; y0=s.서기(x,z,y)
                if y0 is None or abs(y0-c[1])>6: continue
                e=(x+.5,y0+1.62,z+.5); v=sum(s.보임(e,(p[0]+.5,p[1]+.7,p[2]+.5)) for p in 점들); w=abs(d-(r0+r1)/2)*.05+abs(y0-c[1])*.06-(0 if 쪽 is None else (dx*쪽[0]+dz*쪽[1])/d*.5); k=v-w-.12*sum(s.풀사이(e,(p[0]+.5,p[1]+.9,p[2]+.5)) for p in 점들)
                if best is None or k>best[0]: best=(k,(x,y0,z),v)
        return best[1],best[2]
    def 길(s,a,b):
        """두 점 사이를 곧게 걸을 때 막힌 칸 수(한 칸 턱까지는 괜찮음)"""
        n=0; y=a[1]
        for t in np.linspace(0,1,int(math.dist(a,b)*2)+2): x,z=round(a[0]+(b[0]-a[0])*t),round(a[2]+(b[2]-a[2])*t); c=[v for v in s.ys(x,z) if abs(v-y)<=1]; n+=not c; y=c and min(c,key=lambda v:abs(v-y)) or y
        return n
