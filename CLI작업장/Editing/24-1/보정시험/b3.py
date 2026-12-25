"""12/24 고친 방을 진짜 접속자로: 걷기(사람 빠르기)·누르기·타기·웅크리기. 인자: 이름 포트 사당번호,..."""
from 손님 import *; import 사당퍼즐3 as Q3
from collections import deque as DQ
nm,port,ks=sys.argv[1],int(sys.argv[2]),[int(v) for v in sys.argv[3].split(',')]; s=Srv(nm,port,ks); IN='execute in bt_shrine:room '; bad=[]
def ok(k,t,c,x=''): pr('통과' if c else '실패',k,t,'' if c else x); c or bad.append((k,t)); return c
def has(c): return 'passed' in s.ask(IN+c).lower()
def lvl(k,l):
    if s.st(k)!=l: s.ask(IN+f'run scoreboard players set {s.core(k)} bt_st {l}'); time.sleep(.6)
sc=lambda k,o:s.score(s.core(k),o); tag=lambda t:t in s.ask(IN+'run tag pA list')
def press(k,x,y,z,near=True):
    if near: s.to(a,k,x,0,z-1.6)
    i=a.ids(256+x,64+y,k*256+z); i and a.hit(i[-1]); time.sleep(.45); return bool(i)
def put(k,x,z,y=0): a.phys=False; s.to(a,k,x,y,z); a.v=[0,0,0]
def walk(k,P,sprint=False,t=9):          # 지금 자리에서 걸음
    a.sprint=sprint; a.phys=True; r=True
    for x,z in P:
        e=time.time(); r=False
        while time.time()-e<t:
            dx,dz=256+x-a.pos[0],k*256+z-a.pos[2]
            if math.hypot(dx,dz)<.2: r=True; break
            a.wish=(dx,dz); time.sleep(.01)
        if not r: break
    a.wish=(0,0); time.sleep(.12); a.phys=False; a.v=[0,0,0]; return r
def sneak(on): a.tx(43,bytes([32 if on else 0])); a.tx(13)
def T12(k,m):
    for lv,d in enumerate(Q.J(12),1):
        lvl(k,lv); A,e=m.st[lv-1]; n=d['n']; h=n//2; P=lambda c:(c[0]-h+.5,A+3.5+c[1]); put(k,.5,A+2.5); time.sleep(.6); f=s.solidfn(k); a.solid=f; Bx=set(map(tuple,d['덩이'])); W=set(map(tuple,d['벽'])); ID={c:(a.ids(256+P(c)[0],64,k*256+P(c)[1]) or [None])[-1] for c in Bx}; cells=[(i,r) for i in range(n) for r in range(n)]; r_=[]; L=0
        def upd():
            for c in cells:
                x,z=P(c)
                for y in range(3): f.O[math.floor(x),y,math.floor(z)]=c in Bx or c in W
        upd()
        def route(t):          # 지금 칸에서 t 로 걷는 길
            p=(math.floor(a.pos[0]-256)+h,math.floor(a.pos[2]-k*256)-A-3); fr=lambda c:(c not in Bx and c not in W and 0<=c[0]<n and 0<=c[1]<n) or (c[1] in(-1,n) and not f(math.floor(P(c)[0]),0,math.floor(P(c)[1])) and -2<c[0]<n+1); Z={p:None}; q=DQ([p])
            while q:
                c=q.popleft()
                if c==t: break
                for x,z in Q.D4:
                    w=(c[0]+x,c[1]+z)
                    if w not in Z and (fr(w) or w==(0,0) and False): Z[w]=c; q.append(w)
            if t not in Z: return None
            o=[]; 
            while t: o.append(P(t)); t=Z[t]
            return o[::-1]
        for c,q in d['답']:
            c=tuple(c); dx,dz=Q.D4[q]; w=route((c[0]-dx,c[1]-dz))
            if w is None or not walk(k,w): r_.append(('길 없음',c,q,w)); break
            L+=len(w); a.hit(ID[c]); time.sleep(.3); s.wait(lambda:not has('if entity @e[type=interaction,tag=q12,tag=mv]'),4); t=c
            while (t[0]+dx,t[1]+dz) not in W|(Bx-{c}) and 0<=t[0]+dx<n and 0<=t[1]+dz<n: t=(t[0]+dx,t[1]+dz)
            if not s.blk(k,P(t)[0],1,P(t)[1],'packed_ice'): r_.append(('안 밀림',c,q,t)); break
            Bx=Bx-{c}|{t}; ID[t]=ID.pop(c); upd()
        time.sleep(.5); ok(k,f'{lv}단계: 처음부터 끝까지 걸어서 {len(d["답"])}번 밀기(걸은 칸 {L})',not r_ and s.st(k)==lv+1,(r_,s.st(k)))
def T13(k,m):
    for lv,d in enumerate(m.D,1): lvl(k,lv); A,e=m.st[lv-1]; r=[press(k,Q3.bx(j)+.5,0,A+3.5) for j in d['답']]; ok(k,f'{lv}단계 손잡이 {len(r)}번',all(r) and s.wait(lambda:s.st(k)==lv+1,6),(r,s.st(k)))
def T21(k,m):
    f=s.solidfn(k); a.solid=f
    for lv,d in enumerate(m.D,1):
        lvl(k,lv); A,e=m.st[lv-1]; W=[(x+.5,z+.5) for x,z in Q3.way21(A,d)]; put(k,W[0][0],A+1.5); a.rot=[0,0]; tn=[W[0]]+[(Q3.P21(A,c)[0]+.5,Q3.P21(A,c)[1]+.5) for c in d['답']]+[(W[-1][0],e-.6)]; t=time.time(); r=walk(k,tn,t=14); ok(k,f'{lv}단계 외길 {d["길이"]}칸을 사람 걸음으로 끝까지({time.time()-t:.0f}초)',r and s.wait(lambda:s.st(k)==lv+1,3),(r,s.rel(a,k)))
    lvl(k,2); A,e=m.st[1]; d=m.D[1]; c=Q3.P21(A,d['답'][0]); p=d['길'].index(d['답'][0]); v=(d['길'][p][0]-d['길'][p-1][0],d['길'][p][1]-d['길'][p-1][1]) if p else (0,1); put(k,c[0]+.5,c[1]+.5); time.sleep(.3); a.phys=True; a.sprint=False; a.wish=v; time.sleep(1.6); a.wish=(0,0); time.sleep(.6); a.phys=False; q=s.rel(a,k); ok(k,'꺾이는 곳에서 곧장 가면 떨어져 방 앞으로',q[2]<A+3 and q[1]>-.5,q)
def T22(k,m):
    for lv,d in enumerate(m.D,1): lvl(k,lv); A,e=m.st[lv-1]; time.sleep(2.5); r=[press(k,Q3.LVX(j,d['색수'])+.5,0,A+3.5) for j in d['답']]; ok(k,f'{lv}단계 색 기둥 {len(r)}번 눌러 물길',all(r) and s.wait(lambda:s.st(k)==lv+1,6),(r,s.st(k)))
def T24(k,m):
    a.solid=s.solidfn(k)
    for lv,d in enumerate(m.D,1):
        lvl(k,lv); A,e=m.st[lv-1]; h=d['n']//2; put(k,d['들']-h+.5,A+1.); rides=0; walk(k,[(d['들']-h+.5,A+3.5)]); t0=time.time()
        for v in d['답']:
            s.wait(lambda:not tag('bt_sl'),12); time.sleep(.15); p=s.rel(a,k); a.phys=False; x,z=math.floor(p[0])+.5,math.floor(p[2])+.5; put(k,x,z); a.phys=True; a.wish=(Q.D4[v][0],Q.D4[v][1]); g=s.wait(lambda:tag('bt_sl'),2); a.wish=(0,0); a.phys=False; rides+=g
        s.wait(lambda:not tag('bt_sl'),12); time.sleep(.3); p=s.rel(a,k); ok(k,f'{lv}단계 걸어 올라타기 {rides}/{len(d["답"])}번, 출구 자리({time.time()-t0:.0f}초)',rides==len(d['답']) and (math.floor(p[0]),math.floor(p[2]))==(d['날']-h,A+2+d['n']),p); r=walk(k,[(d['날']-h+.5,e-.4)]); ok(k,'  걸어서 나감',r and s.wait(lambda:s.st(k)==lv+1,3),s.rel(a,k))
def T30(k,m):
    for lv,d in enumerate(m.D,1):
        lvl(k,lv); A,e=m.st[lv-1]; put(k,Q3.KX[d['들']]+.5,A+1.5); w=[]; far=0
        for q in ['쏨']+d['답']:
            if q=='쏨':
                p0=s.rel(a,k); g=s.wait(lambda:tag('bt_sl'),4); g=g and s.wait(lambda:not tag('bt_sl'),6); time.sleep(.2); p=s.rel(a,k); w.append(g); far=max(far,math.dist((p[0],p[2]),(p0[0],p0[2]))) 
                if s.st(k)>lv: break
                put(k,p[0]+1.1,p[2]+1.1); time.sleep(.2); cx,cz=p[0],p[2]
                nx=d['답'][len([1 for _ in w])-1:]          # 다음이 돌림이면 푸른 칸, 아니면 화살판으로
            else: put(k,cx-1,cz+2); time.sleep(.3); put(k,cx+1.1,cz+1.1); time.sleep(.2)
            j=len(w); 
            T30.i=getattr(T30,'i',0)
            seq=['쏨']+d['답']; T30.i+=1
            if T30.i<len(seq) and seq[T30.i]=='쏨': put(k,cx,cz+1)
        T30.i=0; ok(k,f'{lv}단계 대포 {len(w)}번, 가장 멀리 {far:.0f}칸',all(w) and s.wait(lambda:s.st(k)==lv+1,3),(w,s.rel(a,k)))
def T31(k,m):
    for lv,d in enumerate(m.D,1):
        lvl(k,lv); A,e=m.st[lv-1]; B=[(i,r) for i,r,*_ in d['주사위']]; r=[]; put(k,0,A+.5); time.sleep(.6); ID=[(a.ids(256+Q3.DXZ(d,A,c)[0],64,k*256+Q3.DXZ(d,A,c)[1]) or [0])[-1] for c in B]
        for j,q in d['답']: X,Z=Q3.DXZ(d,A,B[j]); dx,dz=Q.D4[q]; put(k,X-1.6*dx,Z-1.6*dz); a.hit(ID[j]); r.append(s.wait(lambda:has('if entity @e[type=interaction,tag=q31,tag=mv]'),2)); s.wait(lambda:not has('if entity @e[type=interaction,tag=q31,tag=mv]'),3); time.sleep(.1); B[j]=(B[j][0]+dx,B[j][1]+dz)
        ok(k,f'{lv}단계 눌러서 {len(r)}번 굴리기',all(r) and s.wait(lambda:s.st(k)==lv+1,3),(r,s.st(k)))
def T32(k,m):
    for lv,d in enumerate(m.D,1):
        lvl(k,lv); A,e=m.st[lv-1]; f=s.solidfn(k); a.solid=f; put(k,0,A+.5); time.sleep(.5); X=lambda q:next((x,A+z) for c,x,z in d['발판'] if c==q)
        for q,x0,z0,x1,z1 in d['문']: [f.O.__setitem__((x,y,A+z),False) for x in range(x0,x1+1) for z in range(z0,z1+1) for y in range(3)]
        def gate(q):          # 문이 열릴 때까지 기다림
            x0,z0=next((x0,z0) for c,x0,z0,*_ in d['문'] if c==q); return s.wait(lambda:s.blk(k,x0,1,A+z0,'air'),25)
        def done(): sneak(1); w=s.wait(lambda:not tag('bt_rec'),2); sneak(0); return w
        if lv==1: walk(k,[(-4,A+3)]); t=time.time(); r=walk(k,[X(0)]); time.sleep(3); r=r and done(); ok(k,f'웅크리면 담기가 끝남({time.time()-t:.1f}초)',r and sc(k,'bt_v')==0); walk(k,[(0,A+10)]); g=[gate(0)]; g.append(walk(k,[(0,A+14)]))
        elif lv==2: walk(k,[(-4,A+3)]); r=walk(k,[X(0)]); time.sleep(1.8); walk(k,[X(1)]); time.sleep(2.2); walk(k,[X(2)]); time.sleep(1.5); done(); walk(k,[(0,A+13.5)]); g=[gate(0)]; g.append(walk(k,[(0,A+17),(-6,A+19.5)])); g.append(gate(1)); g.append(walk(k,[(-6,A+23),(6,A+25.5)])); g.append(gate(2)); g.append(walk(k,[(6,A+29)]))
        else:
            walk(k,[(-4,A+3)]); walk(k,[X(0)]); time.sleep(5.5); walk(k,[X(2)]); time.sleep(3); done(); walk(k,[(-1,A+6),(-4,A+4.5),(-4,A+3)]); r=walk(k,[(-1,A+6),(1,A+11)]); g=[gate(0)]; g.append(walk(k,[(4,A+11),(9,A+12)])); time.sleep(4); done(); time.sleep(.3); g.append(gate(0)); g.append(walk(k,[(4,A+11),(0,A+11),(-2,A+14.5)])); g+=[gate(1),gate(2)]; g.append(walk(k,[(-2,A+19)]))
        r=walk(k,[(0,e-.4)]) if lv!=2 else walk(k,[(0,e-.4)]); ok(k,f'{lv}단계 사람 걸음으로 통과',all(g) and s.wait(lambda:s.st(k)==lv+1,3),(g,s.rel(a,k)))
def press34(k,j,A):
    put(k,Q3.bx(j)+.5,A+5.2,Q3.BH); i=a.ids(256+Q3.bx(j)+.5,64+Q3.BH,k*256+A+6.5); i and a.hit(i[-1]); time.sleep(.45); return bool(i)
def up34(k,A):          # 계단은 0.5칸씩 오르므로 한 단 높이씩 올려 가며 걸음(걷기 흉내에는 턱 오르기가 없음)
    f=a.solid; put(k,.5,A+1.); r=True
    for i in range(Q3.BH):
        x=2+i; r&=not f(x,i+1,A) and not f(x,i+2,A) and f(x,i,A); put(k,x+.5,A+1.,i+1)
    walk(k,[(12.6,A+1.),(12.6,A+4.)]); return r
def T34(k,m):
    for lv,d in enumerate(m.D,1):
        lvl(k,lv); A,e=m.st[lv-1]; a.solid=s.solidfn(k); RL,JN,(p,sd),g,dead,ge=Q3.rails34(d,A); time.sleep(.5); up34(k,A); u=s.rel(a,k); walk(k,[(4,A+5),(0,A+4.6),(0,A+3.4)]); g0=s.wait(lambda:tag('bt_sl'),4) and s.wait(lambda:not tag('bt_sl'),25); time.sleep(.3); q=s.rel(a,k); r=[press34(k,j,A) for j in d['답']]; put(k,0,A+4.8,Q3.BH); walk(k,[(0,A+3.4)]); t=time.time(); g1=s.wait(lambda:tag('bt_sl'),4) and s.wait(lambda:not tag('bt_sl'),25); ok(k,f'{lv}단계: 그냥 타면 되돌아오고, {len(r)}곳 맞추면 풀림({time.time()-t:.0f}초 주행)',u[1]>9.9 and g0 and abs(q[1]-Q3.BH)<.1 and all(r) and g1 and s.wait(lambda:s.st(k)==lv+1,3),(u,g0,q,r,g1,s.st(k)))
def T35(k,m):
    a.solid=s.solidfn(k)
    for lv,d in enumerate(m.D,1): lvl(k,lv); A,e=m.st[lv-1]; sp=d['간격']; x0=Q3.X35(d); P=[(x0+sp*c[0]+1+(sp-1)/2,A+4+sp*c[1]+(sp-1)/2) for c in d['답']]; put(k,P[0][0],A+1.5); r=walk(k,P+[(P[-1][0],e-.4)]); ok(k,f'{lv}단계 답 길을 걸어서 건넘',r and s.wait(lambda:s.st(k)==lv+1,3),(r,s.rel(a,k)))
try:
    a=s.join('pA')
    for k in ks:
        if not ok(k,'입장',s.enter(k,a)): continue
        time.sleep(1.2); m=s.rooms[k]; p=s.rel(a,k); ok(k,'도착 자리에 그대로',abs(p[0])<.6 and abs(p[2])<.6,p)
        try: globals().get(f'T{k}',lambda *q:None)(k,m)
        except Exception as e: import traceback; ok(k,'시험 오류',False,traceback.format_exc()[-600:])
        # 사람처럼 붉은 판에 서서 나감(12/25 검토: 이 길로만 점프 막힘이 남았음)
        import numpy as _n; nz=_n.array([q.split('[')[0].split(':')[-1] for q in K.B.io.REG.keys]); rz,rx=_n.argwhere(nz[m.V[m.Y0-1]]=='red_concrete')[0]; time.sleep(.3); put(k,rx-15+.5,rz-12+.5); ok(k,'붉은 판에 서면 밖으로',s.wait(lambda:not s.dim('pA'),8)); time.sleep(.4); w=s.ask('attribute pA minecraft:sneaking_speed get'); ok(k,'  웅크리기 빠르기 그대로','0.3' in w or '0.29' in w,w); t=s.ask('tag pA list')+s.ask('attribute pA minecraft:jump_strength get')+s.ask('data get entity pA active_effects'); ok(k,'  흔적 없음','bt_' not in t and ('0.42' in t or '0.4199' in t) and 'blind' not in t,t[-300:])
finally: s.stop(); pr(nm,'실패',bad)
