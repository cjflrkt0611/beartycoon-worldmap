import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/24-1')
import 사당팩 as K, 사당퍼즐2 as Q2, numpy as np
from collections import deque
m=Q2.room27(); air=np.array([n.split('[')[0].split(':')[-1] in('air','light') for n in K.B.io.REG.keys])
for lv,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
    zc=a+14; F={(x,z) for x in range(-13,13) for z in range(a,e+1) if not air[m.V[-1+m.Y0,z+12,x+15]]}
    def comp(s,F,gap):
        S={s}; q=[s]
        while q:
            x,z=q.pop()
            for dx,dz in((0,1),(1,0),(0,-1),(-1,0)):
                for k in(1,2) if gap else (1,):
                    t=(x+dx*k,z+dz*k)
                    if t in F and t not in S: S.add(t); q.append(t)
        return S
    pl={}
    for i in range(1,8): x,z=Q2.PLT(i); pl[i]=(x,zc+z)
    pl[0]=(0,e-1); hub=(0,zc); ex=0
    for h in range(8):
        for g in range(8):
            G=F|{(x,zc+z) for x,z in Q2.HMAT(h)+Q2.HMAT(g)}; A=comp(hub,G,0); B=comp(hub,G,1); ra={i for i in pl if pl[i] in A}; rb={i for i in pl if pl[i] in B}
            if ra!={h,g}: print(lv,(h,g),'이어진 자리',ra)
            if rb!=ra: ex+=1; ex<6 and print(lv,(h,g),'한 칸 틈까지',rb)
    print(lv,'한 칸 틈으로 더 가는 경우',ex,'/64; 바늘 없이 자리끼리', {i:sorted(j for j in pl if pl[j] in comp(pl[i],F,1) and j!=i) for i in pl})
print('최소 길')
for lv,d in enumerate(m.D,1):
    s=(4,d['긴'],d['짧은']); P={s:None}; Q=deque([s])
    while Q:
        u=Q.popleft(); l,h,g=u
        if l==0: break
        o=[]
        if l=='가':  o=[(f'{i}로',(i,h,g)) for i in {h,g}]
        else:
            if l in(h,g): o.append(('가운데',('가',h,g)))
            if d['판'][l]: o.append(('누름',(l,(h+d['판'][l][0])%8,(g+d['판'][l][1])%8)))
            o+=[(f'틈 넘어 {j}',(j,h,g)) for j in {1:[0,7],7:[0,1],3:[4],5:[4],4:[3,5]}.get(l,[]) if not(l in(1,7) and j in(1,7))]
        for a_,t in o:
            if t not in P: P[t]=(u,a_); Q.append(t)
    w=[]
    while P[u]: w.append(P[u][1]); u=P[u][0]
    print(lv,'정답',len(d['답']),'→',len(w),w[::-1])
