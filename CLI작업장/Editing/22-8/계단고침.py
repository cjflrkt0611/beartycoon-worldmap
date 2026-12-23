"""독립 검토(22-8_계단_독립검토) 지적 고침 목록 → Editing/22-8/계단고침_목록.json (세계 읽기만)
1 시계탑 안쪽 철창 2 길드 회관 탁자 옮김 3 막힌 창 4곳+증류 연구소 4 탑 본채 5를 10 설계로 5 난간 틈 6 이음·계단 모양 값"""
import sys,json; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parent/'검토')]
from lib import *; import f_상태 as F
W={no:World(no,'후') for no in NOS}; OUTL={}; st0={}
def setk(w,p,i):
    c=(p[1]-w.o[1],p[2]-w.o[2],p[0]-w.o[0])
    if p not in st0: st0[p]=int(w.V[c])
    w.V[c]=i
R=lambda n,**k:io.REG.get(n,**k); AIR=R('air')
FN=dict(north='false',south='false',east='false',west='false',waterlogged='false'); touched={no:set() for no in NOS}
def put(no,p,i): setk(W[no],p,i); touched[no].add(p)
def ps(s): n,_,q=s.partition('['); return R(n[10:],**dict(t.split('=') for t in q[:-1].split(','))) if q else R(n[10:])
# 1
for no in(23,141):
    w=W[no]; b=E[no]['box']; T=[q for q in LIST if b['x1']<=q[0]<=b['x2'] and b['z1']<=q[2]<=b['z2'] and 'cut_copper' in q[4]]; own={q[:3] for q in T}; ys=min(q[1] for q in T); cx=(min(q[0] for q in T)+max(q[0] for q in T))//2; cz=(min(q[2] for q in T)+max(q[2] for q in T))//2; add=set()
    for x,y,z,_,k in T:
        if y<ys+2: continue
        for dx,dz in DV.values():
            if max(abs(x+dx-cx),abs(z+dz-cz))==3:
                for q in(1,2):
                    if w.n(x+dx,y+q,z+dz)=='air' and (x+dx,y+q,z+dz) not in own: add.add((x+dx,y+q,z+dz))
    for p in add: put(no,p,R('iron_bars',**FN))
    print(no,'철창',len(add))
# 2
t=[(3241,125,3219),(3241,126,3219)]; n=[(3237,125,3222),(3237,126,3222)]; assert all(W[4].n(*q)=='air' for q in n+[(3237,127,3222)]) and W[4].n(3237,124,3222)!='air'; print('탁자 위',W[4].n(3241,127,3219))
for a,b in zip(t,n): put(4,b,W[4].i(*a)); put(4,a,AIR)
# 3
for no,cs in {54:[(5183,-4,3119),(5183,-3,3119),(5190,-9,3114),(5190,-8,3114)],55:[(5159,-9,3127),(5159,-8,3127)],49:[(5188,-5,3182),(5188,-4,3182)],133:[(3177,17,4359)]}.items():
    for p in cs: print(no,p,W[no].n(*p)); put(no,p,AIR)
# 4
D4=['north','east','south','west']
def turn(s):
    if '[' not in s: return s
    n,q=s[:-1].split('['); return n+'['+','.join(f'{D4[(D4.index(a)+1)%4] if a in D4 else a}={D4[(D4.index(v)+1)%4] if v in D4 else ({"x":"z","z":"x"}.get(v,v) if a=="axis" else v)}' for a,v in(t.split('=') for t in q.split(',')))+']'
b5=E[5]['box']; b10=E[10]['box']; L5=[q for q in LIST if b5['x1']<=q[0]<=b5['x2'] and b5['z1']<=q[2]<=b5['z2']]; L10=[q for q in LIST if b10['x1']<=q[0]<=b10['x2'] and b10['z1']<=q[2]<=b10['z2']]
for x,y,z,a,c in L5: assert W[5].i(x,y,z)==ps(c); put(5,(x,y,z),ps(a))
bad=0
for x,y,z,a,c in L10:
    p=(3056+22-(z-3138),y+1,3609+(x-3287)); bad+=W[5].i(*p)!=ps(turn(a)); put(5,p,ps(turn(c)))
print('5: 되돌림',len(L5),'새로',len(L10),'전 상태 다름',bad)
# 5
for no,p,n in((55,(5163,-5,3126),None),(136,(3203,5,4553),None),(49,(5188,-1,3178),None)):
    w=W[no]; f=[w.n(p[0]+a,p[1],p[2]+c) for a in(-2,-1,0,1,2) for c in(-2,-1,0,1,2)]; f=[q for q in f if q.endswith('_fence')]; print(no,p,'지금',w.n(*p),'밑',w.n(p[0],p[1]-1,p[2]),f[:3]); put(no,p,R(f[0],**FN))
# 6: 이음·모양. 바뀐 칸과 옆 칸
for no in NOS:
    w=W[no]; A=World(no,'전'); b=E[no]['box']; ch={q[:3] for q in LIST if b['x1']<=q[0]<=b['x2'] and b['z1']<=q[2]<=b['z2']}|touched[no]
    near={(x+a,y,z+c) for x,y,z in ch for a,c in((0,0),(1,0),(-1,0),(0,1),(0,-1))}
    for p in sorted(near):
        i=w.i(*p); n=io.REG.names[i]; q=dict(io.REG.props[i])
        if n.endswith(('_fence','_pane','bars')) and 'north' in q:
            v={**q,**{d:'true' if F.conn(w,*p,d) else 'false' for d in DV}}
            if p not in ch: v={d:(v[d] if d in DV and any((p[0]+DV[d][0],p[1],p[2]+DV[d][1])==c for c in ch) else q[d]) for d in q}
        elif n.endswith('_stairs') and p in ch and w.i(*p)!=A.i(*p): v={**q,'shape':F.shape(w,*p)}
        else: continue
        if v!=q: setk(w,p,R(n,**v))
    print(no,'이음 끝')
L=[]
for no in NOS:
    w=W[no]
    for p,i in st0.items():
        b=w.o
        c=w.i(*p)
        if c is not None and c!=i: L.append(dict(x=p[0],y=p[1],z=p[2],전=io.REG.keys[i],후=io.REG.keys[c]))
json.dump(L,open(WS/'Editing/22-8/계단고침_목록.json','w',encoding='utf8'),ensure_ascii=False); print('목록',len(L),'겹침',len(L)-len({(d['x'],d['y'],d['z']) for d in L}))
