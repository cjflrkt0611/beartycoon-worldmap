"""던5 천공 신전: 하늘 제단 북쪽 단. 창기둥 제단에 이미 선 기둥과 같은 짜임·돌로 — 골 진 낡은 창기둥 둘이 금 간 돌들보를 이고 문을 이루고, 바깥 기둥은 낮아지며 부러져 있음. 흰 석영·빛 블록 없음"""
from 틀 import *
import math,ast
O=(5020,192,1735); A=rdw(5020,5105,1735,1820,192,250); V=A.copy(); l=L_(V,O,5062,208,1772,'north')
_s=open('../26-0/넓은제단설계.py',encoding='utf8').read(); _k={'LT','GV_','LOW'}; _f={'stone','column','bracket','slab'}; PT=0; ndi=ND
for q in ast.parse(_s).body:                                  # 하늘 제단을 지을 때 쓴 기둥 만들기를 그대로 씀
    if isinstance(q,ast.FunctionDef) and q.name in _f or isinstance(q,ast.Assign) and getattr(q.targets[0],'id','') in _k: exec(ast.get_source_segment(_s,q))
class B:
    def __init__(s,seed): s.rng=np.random.default_rng(seed)
    def mix(s,d): k=list(d); w=np.array(list(d.values()),float); return k[int(s.rng.choice(len(k),p=w/w.sum()))]
    def i(s,x,y,z): return int(round(y))-O[1],int(round(z))-O[2],int(round(x))-O[0]
    def p(s,x,y,z,t):
        n=t.split('[')[0]; V[s.i(x,y,z)]=io.REG.get(n,**(dict(e.split('=') for e in t[:-1].split('[')[1].split(',')) if '[' in t else {}))
    def g(s,x,y,z): return io.REG.names[int(V[s.i(x,y,z)])]
def 기둥(u,v,h,kind,r,seed):
    b=B(seed); x,_,z=l.w(u,0,v); g=ground(l,u,v,2,-6)          # 밑동은 가장 낮은 땅까지 받침
    for du in range(-r-1,r+2):
        for dv in range(-r-1,r+2):
            if math.hypot(du,dv)<=r+1.45:
                k=g
                while k>-7 and l.soft(u+du,k,v+dv): l.s_(u+du,k,v+dv,b.mix({'tuff':3,'andesite':3,'mossy_cobblestone':2})); k-=1
    column(b,x,z,h-g,kind,208+g-1+0,r); return b,x,z,g
기둥(-7,0,15,'창',2,33); 기둥(7,0,15,'창',2,34)                # 문을 이루는 창기둥 한 쌍
기둥(-15,2,8,'창',2,31); 기둥(15,2,12,'부',2,37)               # 바깥으로 낮아지는 기둥: 왼쪽은 작은 창, 오른쪽은 부러짐
기둥(-14,-8,5,'부',2,35)                                      # 앞 왼쪽 그루터기
# 두 창기둥이 이고 있는 낡은 돌들보: 가운데가 금 가고 밑이 떨어져 나감
b=B(40)
for u in range(-10,11):
    for k in range(3):
        for e in(-1,0,1):
            q=abs(u)
            if q>=9 and (k==0 or b.rng.random()<.35) or k==0 and -3<=u<=1 and not(u==-3 and e==0) or k==1 and u in(-1,0) and e!=0 or k==2 and b.rng.random()<.13: continue
            if k==1 and u==-1 and e==0: continue
            x,y,z=l.w(u,11+k,e)
            if l.soft(u,11+k,e): b.p(x,y,z,stone(b,20,k==1 or u%4==0))
for u,n_ in((-5,3),(4,2),(6,4),(-8,3)):                        # 들보에서 늘어진 덩굴
    for k in range(n_):
        h=(11 if not -3<=u<=1 else 12)+2-k
        if l.g(u,h,-2) in('air','cave_air') and (not l.soft(u,h,-1) or k): x,y,z=l.w(u,h,-2); V[b.i(x,y,z)]=io.REG.get('vine',**{q:str(q==l.D['inn']).lower() for q in('north','south','east','west','up')})
for u,h,v,m in((3,0,-4,'diorite'),(4,0,-4,'bone_block[axis=x]'),(4,0,-5,'andesite'),(5,0,-4,'diorite'),(4,1,-4,'cobblestone'),(-4,0,-6,'mossy_cobblestone'),(7,0,-7,'diorite'),(-7,0,-4,'cobblestone')):   # 떨어진 들보 조각
    if l.soft(u,h,v) and not l.soft(u,h-1,v): x,y,z=l.w(u,h,v); b.p(x,y,z,m)
for u in range(-4,5):                                          # 닳은 문지방과 바닥 새김
    for v in range(-9,4):
        R=np.hypot(u,v+3)
        if l.soft(u,-1,v) or not l.soft(u,0,v): continue
        if v in(-1,0,1) and abs(u)<=3: l.s_(u,-1,v,'polished_andesite' if b.rng.random()<.6 else 'polished_tuff' if b.rng.random()<.7 else 'cracked_stone_bricks')
        elif 2.6<=R<3.5: l.s_(u,-1,v,'polished_tuff' if b.rng.random()<.75 else 'mossy_cobblestone')
PO=None; POT=l.w(0,0,0)
if __name__=='__main__': 던마무리(l,V,A,O,'던5','창기둥문',[('시안 · 멀리서',눈(l,4,-1.3,-33),눈(l,0,8,0),68),('시안 · 정면',눈(l,0,-1.3,-21),눈(l,0,9,0),80),('시안 · 비스듬히',눈(l,-15,-1.3,-17),눈(l,1,8,0),82)],False,PO)
