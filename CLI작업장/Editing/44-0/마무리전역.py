"""전역 시안 29곳(본/승인판)을 규칙·좌표로만 고쳐 본/ 에 다시 씀. 1) 물에 안 닿는 사탕수수 걷기 2) 못 심는 땅 위 마른풀 밑을 거친 흙으로 3) 아래 고침(독립 검토). python 마무리전역.py [이름…]"""
import sys,json,collections,os; import numpy as np; import 승인검사 as G
L='들밀밭 바람언덕 비버못 주막터 눈녹은못 고사리숲 얼음못 눈솔숲 꽃바위 호박밭 반딧불못 안개숲 온천단 꺼진굴 등대터 나룻배못 버섯둔덕 마른못 묻힌기둥 바람돌 골짜기샘 개미탑들 물마시는곳 이끼문 돌탑골 옛목장 개울목 금빛나무 나무꾼'.split()
class 본:
    def __init__(s,n):
        d=np.load(f'본/승인판/_{n}.npz',allow_pickle=True); s.n=n; s.d={k:d[k] for k in d.files}; s.V=d['V'].copy(); s.V0=d['V']; s.A=d['A']; s.O=[int(v) for v in d['O']]; s.K=[str(k) for k in d['keys']]
    def i(s,x,y,z): return y-s.O[1],z-s.O[2],x-s.O[0]
    def g(s,x,y,z): return s.K[s.V[s.i(x,y,z)]].split('[')[0][10:]
    def p(s,x,y,z,t):   # t: 상태까지 다 적은 이름
        t='minecraft:'+t
        if t not in s.K: s.K.append(t)
        s.V[s.i(x,y,z)]=s.K.index(t)
    def 옛(s,x,y,z): s.V[s.i(x,y,z)]=s.A[s.i(x,y,z)]
    def 끝(s):
        s.d.update(V=s.V,keys=np.array(s.K)); np.savez_compressed(f'본/_{s.n}.npz',**s.d); C=np.argwhere(s.V!=s.A); F=[dict(x=int(x)+s.O[0],y=int(y)+s.O[1],z=int(z)+s.O[2],전=s.K[s.A[y,z,x]],후=s.K[s.V[y,z,x]]) for y,z,x in C]; json.dump(F,open(f'본/{s.n}.json','w',encoding='utf8'),ensure_ascii=False)
        e=s.V!=s.V0; return f'{s.n} 바뀐 칸 {len(F)} 승인판과 다른 칸 {int(e.sum())} '+str(collections.Counter(s.K[a].split('[')[0][10:]+'→'+s.K[b].split('[')[0][10:] for a,b in zip(s.V0[e],s.V[e])).most_common(10))
def 규칙(b,S):
    N=np.array([k.split('[')[0][10:] for k in b.K]); 물=np.array([k.startswith('minecraft:water') or 'waterlogged=true' in k or 'seagrass' in k for k in b.K])
    V=b.V; C=V!=b.A; B=C|np.roll(C,1,0); 수=N=='sugar_cane'
    for y,z,x in np.argwhere(B&수[V]&~수[np.roll(V,1,0)]):
        if not any(물[V[y-1,z+c,x+a]] for a,c in((1,0),(-1,0),(0,1),(0,-1))):
            q=y
            while 수[V[q,z,x]]: V[q,z,x]=b.K.index('minecraft:air'); q+=1
    ok=np.isin(N,sorted(S['dry_vegetation'])); ok2=np.isin(N,sorted(S['vegetation'])); 마=np.isin(N,['short_dry_grass','tall_dry_grass','dead_bush']); 풀=np.isin(N,['short_grass','fern','bush'])
    for y,z,x in np.argwhere(B&(마|풀)[V]):
        u=V[y-1,z,x]; w=(x+b.O[0],y+b.O[1],z+b.O[2])
        if 마[V[y,z,x]] and not ok[u] or 풀[V[y,z,x]] and not ok2[u]:
            if N[u] in('packed_mud','gravel'): b.p(w[0],w[1]-1,w[2],'coarse_dirt')
            elif N[u]=='sand': b.p(*w,'short_dry_grass')
            else: print('남음',b.n,w,N[u])
def 눈밑(b):   # 두꺼운 눈·딱딱한 것에 덮인 새 잔디·균사체는 게임이 흙으로 바꿈(서버 시험) → 미리 흙으로
    K=b.K; 잔=np.array([k.startswith(('minecraft:grass_block','minecraft:mycelium')) for k in K]); 덮=np.array([(k.startswith('minecraft:snow[') and 'layers=1]' not in k) or k.split('[')[0].endswith(('snow_block','_log','_wood','bricks','_tiles','_planks','cobblestone','andesite','stone','basalt','terracotta')) for k in K]); V=b.V
    for y,z,x in np.argwhere(잔[V[:-1]]&덮[V[1:]]&((V!=b.A)[:-1]|(V!=b.A)[1:])): b.p(x+b.O[0],y+b.O[1],z+b.O[2],'dirt')
def 한(n): import 전역고침 as R; b=본(n); 규칙(b,G.태그()); R.고침.get(n,lambda b:None)(b); 눈밑(b); return b.끝()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as e:
        for r in e.map(한,sys.argv[1:] or L): print(r,flush=True)
