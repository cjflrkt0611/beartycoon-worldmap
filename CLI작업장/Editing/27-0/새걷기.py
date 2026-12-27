"""새 구조: 남문 밖에서 방마다 걸음 수, 밖으로 새는 구멍"""
import sys; sys.path.insert(0,'../26-0'); from 걸음 import *
d=np.load(Path(__file__).resolve().parent/f'{sys.argv[1]}.npz'); V=ids(d['keys'])[d['v']]; H,K=feet(V); nm=np.array(io.REG.names+['?'])
def near(x,y,z,r=2):
    q=[(abs(a)+abs(c)+abs(e),(y+64+e,z+170+a,x+170+c)) for a in range(-r,r+1) for c in range(-r,r+1) for e in (-1,0,1) if H[y+64+e,z+170+a,x+170+c]>=0]; return min(q)[1] if q else None
D,Pv=dist(H,K,[near(0,3,130)])
PT={'수호자의 전당':(0,3,60),'빛의 우물':(0,3,14),'동 다리 전당 들머리':(50,3,0),'서 미로 들머리':(-50,3,0),'북 열주 성소':(0,3,-60),'동 오름 어귀':(83,3,16),'서 오름 어귀':(-83,3,22),'북 오름 어귀':(24,3,-83),'2층 발코니 동':(25,23,16),'2층 발코니 서':(-25,23,22),'2층 발코니 북':(24,23,-25),'부장품 방 SW':(-36,23,36),'부장품 방 NE':(36,23,-36),'대회랑 어귀 서':(-34,23,-22),'왕의 방':(0,63,12),'별의 방':(0,83,0)}
for k,p in PT.items(): s=near(*p); print(k,'걸음',None if s is None else D.get(s),end=' · ')
print()
if sys.argv[1]!='지금2_피라미드':
    def r(a,b): s,t=near(*PT[a]),near(*PT[b]); DD,_=dist(H,K,[s]); return DD.get(t)
    for a,c in (('빛의 우물','동 오름 어귀'),('빛의 우물','서 오름 어귀'),('빛의 우물','북 오름 어귀'),('동 오름 어귀','2층 발코니 동'),('2층 발코니 동','대회랑 어귀 서'),('대회랑 어귀 서','왕의 방')): print(a,'→',c,r(a,c))
