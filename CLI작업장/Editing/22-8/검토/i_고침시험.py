"""제안한 고침을 메모리에서만 적용해 다시 걷기(세계에 쓰지 않음). 막힌 창 크기도 잰다."""
import importlib; c=importlib.import_module('c_걷기'); from lib import *; import io as sio
def st(w,x,y,z,n,**p): w.V[y-w.o[1],z-w.o[2],x-w.o[0]]=io.REG.get(n,**p)
w=World(4,'후'); st(w,3241,125,3219,'air'); st(w,3241,126,3219,'air'); print('4 탁자 치움',c.lv(c.run(4,w)[1],E[4]['box']))
for no in(23,141):
    w=World(no,'후'); b=E[no]['box']; T=[q for q in LIST if b['x1']<=q[0]<=b['x2'] and b['z1']<=q[2]<=b['z2'] and 'cut_copper' in q[4]]; ys=min(q[1] for q in T); cx=(min(q[0] for q in T)+max(q[0] for q in T))//2; cz=(min(q[2] for q in T)+max(q[2] for q in T))//2; own={q[:3] for q in T}; n=0; add={}
    for x,y,z,_,k in T:
        if y<ys+2: continue
        for dx,dz in((1,0),(-1,0),(0,1),(0,-1)):
            X,Z=x+dx,z+dz
            if max(abs(X-cx),abs(Z-cz))==3:
                for q in (1,2):
                    if w.n(X,y+q,Z)=='air' and (X,y+q,Z) not in own: add[X,y+q,Z]=1
    for t in add: st(w,*t,'iron_bars',north=True,south=True,east=True,west=True,waterlogged=False)
    k,S,F,r=c.run(no,w); big={q:d for q,d in F.items() if d>3.6 and b['x1']<=q[0]//4<=b['x2'] and b['z1']<=q[1]//4<=b['z2']}
    print(no,'안쪽 철창',len(add),'층',c.lv(S,b),'3.6칸 넘는 추락',len(big),list(big.items())[:4], '난간 y',min(a[1] for a in add),max(a[1] for a in add))
E54={54:[(5183,-4,3119),(5183,-3,3119),(5190,-9,3114),(5190,-8,3114)],55:[(5159,-9,3127),(5159,-8,3127)],49:[(5188,-5,3182),(5188,-4,3182)],133:[(3177,17,4359)]}
import e_씨앗
for no,cs in E54.items():
    w=World(no,'후'); 
    for t in cs: print(no,t,'지금',w.k(*t),'위',w.k(t[0],t[1]+1,t[2])); 
    for t in cs: st(w,*t,'air')
    s={54:(5185,3114,-10),55:(5155,3137,-10),49:(5189,3179,-10),133:(3161,4373,14)}[no]; k=Walk(w); f=k.floors(s[0]*4+2,s[1]*4+2,s[2]-1,s[2]+1); S,_=k.bfs((s[0]*4+2,s[1]*4+2,f[0])); print(no,'속 비운 뒤 층',c.lv(S,E[no]['box']))
print('창 칸 높이:')
for no,x,z in((54,5183,3120),(54,5185,3120),(54,5191,3114),(55,5159,3128),(49,5187,3182),(49,5187,3179),(133,3177,4358),(133,3178,4358),(5,3071,3633),(10,3299,3145),(8,3159,3025),(9,3013,3300),(136,3205,4550),(136,3205,4551),(142,2911,4510)):
    w=World(no,'후'); b=E[no]['box']; g=[y for y in range(b['y1'],b['y2']+1) if 'glass' in w.n(x,y,z) or w.n(x,y,z).endswith('bars')]
    i=[(a,e) for a,e in((x+1,z),(x-1,z),(x,z+1),(x,z-1)) if any((a,y,e) in {q[:3] for q in LIST} for y in g)]; print(no,(x,z),'창 y',g,'안쪽',[(y,w.n(i[0][0],y,i[0][1])) for y in g] if i else '')
