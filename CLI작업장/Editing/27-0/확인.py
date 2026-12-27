"""지운 정본(지금2)과 새 구조안의 통행·구멍·구덩이·사다리 확인. 세계를 다시 읽어 지금2와 같은지도 봄"""
import sys; sys.path.insert(0,'../26-0'); from 걸음 import *
import 공통 as K0
ED2=Path(__file__).resolve().parent; nmf=lambda:np.array(io.REG.names+['?'])
def go(f):
    d=np.load(ED2/f'{f}.npz'); V=ids(d['keys'])[d['v']]; H,K=feet(V)
    def near(x,y,z,r=2):
        q=[(abs(a)+abs(c)+abs(e),(y+64+e,z+170+a,x+170+c)) for a in range(-r,r+1) for c in range(-r,r+1) for e in (-1,0,1) if H[y+64+e,z+170+a,x+170+c]>=0]; return min(q)[1] if q else None
    return V,H,K,near
V,H,K,near=go('지금2_피라미드'); C=K0.C; W=C.load_box(Path(K0.L.AR),4968-170,4968+171,3493-170,3493+171,-64,200); print('정본=지금2',bool((W==V).all()))
D,_=dist(H,K,[near(0,3,130)])
for k,p in {'수호자의 전당':(0,3,60),'회랑 남서(굴 자리)':(-41,3,37),'회랑 북':(0,3,-42),'미로 들머리':(-47,3,0),'성소':(0,3,-60),'왕의 방':(0,45,-12),'왕의 방 사다리 자리':(-12,45,-24)}.items(): s=near(*p); print(k,None if s is None else D.get(s),end=' · ')
N=nmf()[V]; print('\n지하 남은 비사암(가운데 ±63, Y-62~-13)',int((~np.isin(N[2:52,107:234,107:234],['sandstone','bedrock'])).sum()))
print('--- 새 구조안'); V,H,K,near=go('새_피라미드안'); N=nmf()[V]
s=near(66,-11,0,8) or near(60,-10,5,8); D,_=dist(H,K,[s]); print('구덩이 바닥',s and (s[2]-170,s[0]-64,s[1]-170),'→ 다리 들머리',D.get(near(50,3,0)),'→ 동 오름 어귀',D.get(near(83,3,16)))
T=C.tables(); air=T['air'][V]; p=[(x,z) for x in range(50,86) for z in range(-12,13) if not air[3+64,z+170,x+170]]; m=np.zeros((25,36),bool)
for x,z in p: m[z+12,x-50]=1
print('\n'.join(''.join('#' if q else '.' for q in r) for r in m))
print('사다리 이어짐',all(N[y+64,155,185]=='ladder' for y in range(64,85)),'뒷벽',all(not air[y+64,154,185] for y in range(64,85)),'어귀',near(13,83,-12))
print('우물 물기둥 뚫림(Y5~66)',bool(air[5+64+1:66+64,168:173,168:173].all()),'물 깊이',int((N[:,170,170]=='water').sum()))
