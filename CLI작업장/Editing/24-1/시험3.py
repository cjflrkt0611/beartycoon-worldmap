"""12/24 수정한 방의 자동 풀이(사당퍼즐시험.py 가 불러 씀)"""
import 사당퍼즐3 as Q3
def num2(q): return len(re.findall('흔적하나',ask(IN+f'as @e[type=marker,{q}] run say 흔적하나')))
def S21(k,a,e):
    d=D[k-1]; W=Q3.way21(a,d); ok('길이 이어지고 보이지 않는 칸뿐',all(blk(x,-1,z,'barrier') for x,z in W) and all(abs(p[0]-q[0])+abs(p[1]-q[1])==1 for p,q in zip(W,W[1:])),len(W)); X={x for x,z in W}; no=[(x,z) for x in range(-13,13,4) for z in range(a+4,e-3,3) if (x,z) not in W]; ok('길 밖은 모두 빈 구덩이',all(blk(x,-1,z,'air') for x,z in no),len(no))
    N=len(d['촛불']); lit=lambda:sum(has(f'if entity @e[type=marker,tag=k21,tag=g{k},tag=i{i},tag=lit]') for i in range(N)); ok('처음에는 켜진 촛불이 없음',lit()==0 and not has(f'if entity @e[type=block_display,tag=cd,x={X0-15},y=60,z={Z0+a},dx=30,dy=9,dz={e-a}]'))
    j=len(W)//2; step3=lambda L:[(near(x+.5,z+.5),ticks(2)) for x,z in L]; step3(W[:j]); ok('앞이 안 보임',wait(lambda:'blindness' in ask(f'data get entity {ME} active_effects'))); n1=lit(); ok('지나온 촛불만 켜짐',0<n1<N,(n1,N)); ask(to(0,-7,a+9)); ok('벗어나면 방 앞으로',back(a),pos()); ok('  켜진 촛불은 남음',lit()==n1,lit()); step3(W); ok('  끝까지 가면 촛불이 모두 켜짐',lit()==N,lit()); ask(to(0,0,e-1)); ok('  건너면 다시 보임',wait(lambda:'blindness' not in ask(f'data get entity {ME} active_effects')))
def S22(k,a,e):
    d=D[k-1]; ticks(60); ok('처음에는 안 열림',st()==k); g=[(i,q) for i,q in enumerate(t for t in d['이음'] if t[2] is not None)]; P_=Q2.G22(d,a)
    def gates(on):
        w=[]
        for n,(u,v,c,inv) in g: (x0,z0),(x1,z1)=P_(u),P_(v); op=(c in on)!=bool(inv); y=-3.7 if op else -6; w+=[n] if blk((x0+x1)//2,-5,(z0+z1)//2,'barrier')==op or not has(f'if entity @e[type=block_display,tag=gt{k}_{n},x={X0+(x0+x1)//2+.5},y={64+y},z={Z0+(z0+z1)//2+.5},distance=..0.1]') else []
        return w
    ok('수문이 색대로 서 있음',not gates(set()),gates(set())); c=d['답'][0]; click(k,c); ok('기둥 하나 = 그 색 수문만 움직임',not gates({c}),gates({c}))
    for j in d['답'][1:-1]: click(k,j)
    ticks(60); ok('하나 모자라면 안 열림',st()==k); click(k,d['답'][-1])
def S24(k,a,e):
    d=D[k-1]; n=d['n']; h=n//2; near(d['들']-h+.5,a+2.5); ticks(3); near(d['들']-h+.5,a+3.5); ticks(3); bad_=[]; G=d['판']; c=(d['들'],0); rv=0; V=d['거꾸로']
    for i,v in enumerate(d['답']):
        wait(lambda:not tag('bt_sl')); near(c[0]-h+Q.D4[v][0]+.5,a+3+c[1]+Q.D4[v][1]+.5); c=(c[0]+Q.D4[v][0],c[1]+Q.D4[v][1])
        while G[c[0]][c[1]]>=4: q=(V if rv else G)[c[0]][c[1]]-4; c=(c[0]+Q.D4[q][0],c[1]+Q.D4[q][1])
        ticks(4); wait(lambda:not tag('bt_sl') and cell()==(c[0]-h,a+3+c[1]),8) or bad_.append((i,v,cell(),(c[0]-h,a+3+c[1]))); ticks(3)
        if G[c[0]][c[1]]==3: rv^=1
        if bad_: break
    ok('답대로 갈아타 출구 자리에 닿음',not bad_ and c==(d['날'],n-1),bad_); ask(to(0,0,e-.4))
def S30(k,a,e):
    d=D[k-1]; P={(i,r):(Q3.KX[i],Q3.KZ(a,r)) for i,r,*_ in d['쪽']}; bad_=[]; ask(to(0,-10,a+9)); ok('떨어지면 방 앞으로',back(a)); near(Q3.KX[d['들']]+.5,a+1.5); wait(lambda:tag('bt_sl'),4); wait(lambda:not tag('bt_sl'),6); cur=min((c for c in P if c[0]==d['들']),key=lambda c:c[1]); rot=0
    def on(c): p=pos(); return abs(p[0]-P[c][0]-.5)<.1 and abs(p[2]-P[c][1]+.5)<.1 and abs(p[1])<.05
    on(cur) or bad_.append(('첫 섬',cur,pos()))
    for m_ in d['답'][0 if d['답'][0]!='시작' else 1:]:
        if bad_: break
        x,z=P[cur]
        if m_=='돌림': near(x+1.5,z-.5); ticks(3); near(x-.5,z+1.5); ticks(4); rot+=1
        else:
            i,r,q,red,sw=next(c for c in d['쪽'] if tuple(c[:2])==cur); q=(q+rot*red)%4; near(x+.5,z+.5); wait(lambda:tag('bt_sl'),4) or bad_.append('안 쏨'); wait(lambda:not tag('bt_sl'),8); u=list(cur)
            while 1:
                u=[u[0]+Q.D4[q][0],u[1]+Q.D4[q][1]]
                if tuple(u) in P or not(0<=u[0]<3 and 0<=u[1]<d['R']): break
            cur=tuple(u)
            if cur in P: on(cur) or bad_.append((m_,cur,pos()))
    ok('답대로 섬을 건너감',not bad_ and cur[1]==d['R'],bad_); wait(lambda:st()==k+1,3)
def S31(k,a,e):
    d=D[k-1]; B=[[(i,r),tuple(u)] for i,r,*u in d['주사위']]; I=lambda i:QS(k,i)
    def look(i): c,u=B[i]; x,z=Q3.DXZ(d,a,c); return has(f'if entity {I(i)[:-1]},scores={{bt_m0={u[0]},bt_m1={u[1]},bt_m2={u[2]}}}] positioned {X0+x}.0 64 {Z0+z}.0 if entity @e[type=interaction,tag=q31,distance=..0.1]') and all(blk(x+p,y,z+q,'barrier') for p in(-1,0) for q in(-1,0) for y in(0,1)) and has(f'if entity @e[type=item_display,tag=d1,x={X0+x},y=65,z={Z0+z},distance=..0.2]')
    def one(j,q): near(*[v-1.7*w for v,w in zip(Q3.DXZ(d,a,B[j][0]),Q.D4[q])]); c,u=B[j]; B[j]=[(c[0]+Q.D4[q][0],c[1]+Q.D4[q][1]),Q3.ROLL(u,q)]; say(f'tag {ME} add pusher'); ask(IN+f'as {I(j)} at @s run function bt_shrine:s31/go{q}'); wait(lambda:not has('if entity @e[type=interaction,tag=q31,tag=mv]')); return look(j)
    A=d['답']; c0=[list(b) for b in B]; r=[one(*q) for q in A[:3]]; ok('구르며 윗면 색이 바뀜',all(r),r); x,z=m.rs[k]; near(x,z); ok('노란 판이 처음으로 되돌림',wait(lambda:all(blk(Q3.DXZ(d,a,b[0])[0],0,Q3.DXZ(d,a,b[0])[1],'barrier') for b in c0),6)); ticks(5); B[:]=[list(b) for b in c0]; ok('  색도 처음으로',all(look(i) for i in range(len(B)))); r=[one(*q) for q in A[:-1]]; ok('답대로 굴러감',all(r),r); ok('하나 모자라면 안 열림',st()==k); one(*A[-1])
def walk(L,spd=4.3):          # L=[(x,z,머무는 틱)] 사람 빠르기로 걸음(틱을 하나씩 넘김)
    for x,z,w in L:
        p=pos(); D_=math.hypot(x-p[0],z-p[2]); n=max(1,math.ceil(D_/spd*20/2))
        for i in range(1,n+1): ask(to(p[0]+(x-p[0])*i/n,0,p[2]+(z-p[2])*i/n)); step(2)
        w and step(w)
def S32(k,a,e):
    d=Q3.E32[k-1]; dr={q:(x0,z0) for q,x0,z0,*_ in d['문']}; opn=lambda q:blk(dr[q][0],1,a+dr[q][1],'air'); say('tick freeze'); st0=(0,a+3)
    near(0,a+1); step(3); X_=lambda q:next((x,a+z) for c,x,z in d['발판'] if c==q); ok('처음에는 문이 닫힘',not any(opn(q) for q in dr))
    near(*X_(0)); step(4); ok('사람이 서면 열리고 비키면 닫힘',opn(0)); near(0,a+1); step(4); ok('  비키면 닫힘',not opn(0)); rec=lambda:walk([(-4,a+3,2)]); end_=lambda:(ask(IN+f'as {CORE} at @s run function bt_shrine:s32/finish'),step(2)); fin_=lambda:(near(0,a+1),step(4),near(-4,a+3),step(4))
    if k==1: rec(); walk([(*X_(0),70)]); near(-4,a+3); step(3); near(0,a+1); go=[(-.0,a+10.5,0),(0,a+14,0)]; t0_=0
    elif k==2: rec(); walk([(*X_(0),45),(*X_(1),45),(*X_(2),50)]); go=[(0,a+13.8,0),(0,a+16.5,0),(-6,a+19.8,0),(-6,a+22.5,0),(6,a+25.8,0),(6,a+28.5,0)]
    else: rec(); walk([(*X_(0),95),(*X_(2),90)]); end_(); near(0,a+1); step(4); rec(); walk([(-2,a+6,0),(0,a+10.8,0),(1,a+10.8,40),(4,a+10.8,0),(9,a+12,60)]); go=[(-2,a+15,0),(-2,a+18.6,0)]
    if k!=2: end_()
    n=0
    while tag('bt_rec') and n<320: step(4); n+=4
    ok('메아리가 남음',not tag('bt_rec') and sc(CORE,'bt_n')>10,sc(CORE,'bt_n'))
    if k==3: near(0,a+1)
    def cross():          # 닫힌 문 앞에서는 기다리고 열리면 지나감
        near(go[0][0],go[0][1]) if k!=3 else near(0,a+1); L_=[]
        for x,z,_ in go[1 if k!=3 else 0:]:
            n=0
            while n<700:
                q=[c for c in dr if min(pos()[2],z)<a+dr[c][1]+.5<max(pos()[2],z)]
                if all(opn(c) for c in q): walk([(x,z,0)]); L_.append(n); break
                step(4); n+=4
            else: return False,L_,(x,z-a),[sc(CORE,o) for o in('bt_n','bt_l','bt_a','bt_v','bt_g')],ask(IN+f'run data get entity @e[type=armor_stand,tag=ec1,x={X0},y=64,z={Z0},distance=..115,limit=1] Pos')[-90:]
        return True,L_
    r=cross(); ok('메아리가 연 문으로 모두 지나감',r[0],r); say('tick unfreeze'); ask(to(0,0,e-.5)); wait(lambda:st()==k+1,3)
def S34(k,a,e):
    d=D[k-1]; RL,JN,(s_,sd),g,dead,ge=Q3.rails34(d,a); n=len(JN); ok('선로가 모두 놓임',all(blk(x,0,z,'rail') for x,z in RL),sum(not blk(x,0,z,'rail') for x,z in RL)); jn=lambda j:sc(f'@e[type=marker,tag=k34,tag=jn,tag=g{k},tag=i{j},x={X0},y=64,z={Z0},distance=..115,limit=1]','bt_v')
    def ride(): ask(to(0,Q3.BH,a+3)); r=wait(lambda:tag('bt_sl'),5); r2=wait(lambda:not tag('bt_sl'),25); ticks(5); return r and r2
    V=lambda:[jn(j) for j in range(n)]; ok('갈림길 처음 값',V()==d['처음'],V()); r=ride(); ok('그냥 타면 처음으로 돌아와 되돌려짐',r and st()==k and abs(pos()[1]-Q3.BH)<.2 and pos()[2]<a+6 and V()==d['처음'],(pos(),V())); [click(k,j) for j in d['답'][:-1]]; w=V(); ride(); ok('하나 모자라면 못 풀고 맞춘 값은 남음',st()==k and V()==w,(V(),w)); click(k,d['답'][-1]); ok('기둥으로 맞춤',V()==d['정답값'],V()); ok('탐',ride()); 
def S35(k,a,e):
    d=D[k-1]; sp=d['간격']; G=Q3.lines35(d); x0=Q3.X35(d); f=lambda c:(x0+sp*c[0]+1+(sp-1)/2,a+3+sp*c[1]+1+(sp-1)/2); P=[f(c) for c in d['답']]; P=[(P[0][0],a+2.5)]+P+[(P[-1][0],a+3+len(G)+.5)]; bad_=[q for q,w in zip(P,P[1:]) for t in range(7) if blk(q[0]+(w[0]-q[0])*t/6,0,q[1]+(w[1]-q[1])*t/6,'barrier')]; ok('답 길에 벽이 없음',not bad_,bad_); S=len(G); w=sum(blk(x0+x,0,a+3+z,'barrier')!=bool(G[x,z]) for x in range(0,S,2) for z in range(S)); ok('보이지 않는 벽이 설계대로',w==0,w); fl={(x,z) for x in range(x0,x0+S,3) for z in range(a+3,a+3+S,3) if not blk(x,-1,z,'polished_andesite')}; ok('바닥에 표시 없음',not fl,sorted(fl)[:4]); [(near(*q),ticks(2)) for q in P[1:6]]; n0=int(num2(f'tag=p35')); ok('지나온 자리마다 흰 빛이 남음',n0>=4,n0); (wx,wz)=next((P[1][0]+x*(sp/2-.05+.0),P[1][1]+z*(sp/2-.05)) for x,z in Q.D4 if blk(P[1][0]+x*sp/2+x*.3,0,P[1][1]+z*sp/2+z*.3,'barrier')); near(P[1][0]+(wx-P[1][0])*.75,P[1][1]+(wz-P[1][1])*.75); ticks(4); w0=int(num2('tag=w35')); ticks(60); ok('닿은 벽에도 남고 3초 뒤에도 그대로',w0>=1 and int(num2('tag=w35'))>=w0,(w0,)); ticks(4); ask(to(0,0,e-.5))
