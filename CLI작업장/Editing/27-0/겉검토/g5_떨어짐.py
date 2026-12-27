from g4_끊김 import *
for k in range(4):
    for sg in(1,-1): show(f'{SN[k]} 사당→꼭대기 단 {sg}',N(k,0,75,57),N(k,sg*17,102,23))
    show('  꼭대기 단→정자 속',N(k,17,102,23),N(k,7,104,7)); show('  넓은단→정자(걷기 최단)',N(k,0,25,122),N(k,7,104,7)); show('  정자→넓은단',N(k,7,104,7),N(k,0,25,122))
a=N(0,0,3,120); r=g.reach(a); print('문 안에서 걸어서만 닿는 칸',r.sum())
for t,u,y,w in(('정문',0,3,136),('넓은단',0,25,122),('사당',0,75,52),('꼭대기',17,102,23),('정자',7,104,7),('귀퉁이 단',121,25,108)):
    print(t,[bool(r[N(k,u,y,w)]) if N(k,u,y,w)>=0 else None for k in range(4)])
m=(g.h<-3.6)&r[g.a]; print('걸어서 닿는 칸에서 4칸 이상 떨어지는 가장자리',m.sum())
A=g.P[g.a[m]]; hh=g.h[m]; c=Counter()
for p,h in zip(A,hh):
    x,y,z=int(p[2])-R,int(p[0])+Y0,int(p[1])-R; k,_=max(((0,z),(1,x),(2,-z),(3,-x)),key=lambda t:t[1]); u,w=rot((4-k)%4,x,z); c[(y,w,int(round(-h)))]+=1
    c2=c
L={}
for p,h in zip(A,hh):
    x,y,z=int(p[2])-R,int(p[0])+Y0,int(p[1])-R; k,_=max(((0,z),(1,x),(2,-z),(3,-x)),key=lambda t:t[1]); u,w=rot((4-k)%4,x,z); L.setdefault((y,w),[]).append((k,u,-round(float(h),1)))
for key,v in sorted(L.items(),key=lambda t:-len(t[1]))[:45]: print(key,len(v),'깊이',min(q[2] for q in v),max(q[2] for q in v),'면',Counter(SN[q[0]] for q in v),'u',sorted({q[1] for q in v})[:4],'..',sorted({q[1] for q in v})[-4:])
