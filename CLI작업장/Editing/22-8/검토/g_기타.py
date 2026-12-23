"""위→아래 되돌아 걷기, 탑 본채 쌍둥이 배치, 남은 사다리 둘레, 옛 사다리 구멍, 지붕 뚫림."""
import importlib; c=importlib.import_module('c_걷기'); from lib import *
print('== 위층에서 바깥 바닥까지 점프 없이 되돌아 걷기')
top={4:(130,144),5:(94,119),10:(93,118),8:(111,128),9:(92,113),23:(16,44),141:(-9,19),49:(-10,-1),54:(-10,-1),55:(-10,0),133:(14,20),136:(-6,5),142:(-11,6),143:(-10,7)}
for no,(g,t) in top.items():
    w=World(no,'후'); k=Walk(w); b=E[no]['box']; A=[q for q in LIST if b['x1']<=q[0]<=b['x2'] and b['z1']<=q[2]<=b['z2'] and 'stairs' in q[4] and q[1]>=t-2]
    x,y,z=max(A,key=lambda q:q[1])[:3]; dx,dz=DV[w.p(x,y,z)['facing']]; X,Zz=(x+dx)*4+2,(z+dz)*4+2; f=k.floors(X,Zz,y+.5,y+1.6)
    if not f: print(no,'꼭대기 참에 못 섬',(x+dx,y+1,z+dz)); continue
    S,F=k.bfs((X,Zz,f[0])); print(no,NAMES[no],'시작',(x+dx,f[0],z+dz),'층',c.lv(S,b),'기록 상자 밖까지',any(not(b['x1']-1<=q[0]//4<=b['x2']+1 and b['z1']-1<=q[1]//4<=b['z2']+1) and q[2]<g+3 for q in S))
print('== 탑 본채 둘: 건물 겹치기'); D=['north','east','south','west']
def turn(s,k):
    if '[' not in s: return s
    n,p=s[:-1].split('['); o=[]
    for t in p.split(','):
        a,v=t.split('='); a=D[(D.index(a)+k)%4] if a in D else a; v=D[(D.index(v)+k)%4] if v in D else ({'x':'z','z':'x'}.get(v,v) if a=='axis' and k%2 else v); o.append(a+'='+v)
    return n+'['+','.join(sorted(o))+']'
def cells(w,b): return {(x-b['x1'],y-b['y1'],z-b['z1']):w.k(x,y,z) for x in range(b['x1'],b['x2']+1) for y in range(b['y1'],b['y2']+1) for z in range(b['z1'],b['z2']+1)}
for wh in('전','후'):
    a,b=World(5,wh),World(10,wh); ca,cb=cells(a,a.b),cells(b,b.b); best=[]
    for k in range(4):
        W,ZN=a.b['x2']-a.b['x1']+1,a.b['z2']-a.b['z1']+1; r={}
        for (x,y,z),s in ca.items():
            p,q,u,v=x,z,W,ZN
            for _ in range(k): p,q,u,v=v-1-q,p,v,u
            r[p,y,q]=turn(s,k)
        best.append((sum(1 for t in set(r)&set(cb) if r[t]!=cb[t]),k,r))
    m=min(best,key=lambda t:t[0]); df=[t for t in set(m[2])&set(cb) if m[2][t]!=cb[t] and 3<=t[1]]; print(wh,'회전',m[0:2],'바닥 위 다른 칸',len(df)); r=m[2]
    if wh=='후':
        n=lambda d:sorted({(x,z) for (x,y,z),s in d.items() if s.startswith('dark_oak_log') and all(d.get((x,q,z),'').startswith('dark_oak_log') for q in range(5,25))}); print('  중심 기둥 상대 자리: 5번(돌려 맞춤)',n(r),'10번',n(cb))
print('== 남은 사다리 위아래')
for no in(5,10,8,133):
    w=World(no,'후'); L_=collections.defaultdict(list)
    for i,n in enumerate(io.REG.names):
        if n=='ladder':
            for Y,Zz,X in np.argwhere(w.V==i): L_[int(X)+w.o[0],int(Zz)+w.o[2]].append(int(Y)+w.o[1])
    for (x,z),v in L_.items(): print(no,(x,z),min(v),max(v),'위',[w.k(x,y,z) for y in range(max(v)+1,max(v)+5)],'옆(위층 높이)',{d:[(w.n(x+a,max(v)+q,z+e)) for q in(0,1,2)] for d,(a,e) in DV.items()})
print('== 옛 사다리 자리·새 구멍: 위가 하늘로 뚫렸나')
for no in NOS:
    b=E[no]['box']; A,B=World(no,'전'),World(no,'후'); o=[]
    for x,z in sorted({(q[0],q[2]) for q in LIST if b['x1']<=q[0]<=b['x2'] and b['z1']<=q[2]<=b['z2']}):
        t=lambda w:max([y for y in range(b['y1'],b['y2']+4) if boxes(w.i(x,y,z) or 0)],default=None)
        if t(A)!=t(B): o.append((x,z,'맨 위 막는 칸',t(A),'→',t(B)))
    print(no,o)
