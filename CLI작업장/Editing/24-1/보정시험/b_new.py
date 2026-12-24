"""21~35호를 진짜 접속자로: 누르기·타기·밟기·따라 하기가 사람에게도 되는지. 인자: 이름 포트 사당번호,..."""
from 손님 import *; import 사당퍼즐2 as Q2
nm,port,ks=sys.argv[1],int(sys.argv[2]),[int(v) for v in sys.argv[3].split(',')]; s=Srv(nm,port,ks); IN='execute in bt_shrine:room '; bad=[]
def ok(k,t,c,x=''): pr('통과' if c else '실패',k,t,'' if c else x); c or bad.append((k,t)); return c
def has(c): return 'passed' in s.ask(IN+c).lower()
def lvl(k,l):
    if s.st(k)!=l: s.ask(IN+f'run scoreboard players set {s.core(k)} bt_st {l}'); time.sleep(.3)
sc=lambda k,o:s.score(s.core(k),o); tag=lambda t:t in s.ask(IN+'run tag pA list')
def press(k,x,y,z,near=True):
    if near: s.to(a,k,x,0,z-1.6)
    i=a.ids(256+x,64+y,k*256+z); i and a.hit(i[-1]); time.sleep(.45); return bool(i)
def T21(k,m):
    A,e=m.st[0]; s.to(a,k,.5,-3,A+9); ok(k,'눈가림 걸림',s.wait(lambda:'blindness' in s.ask('data get entity pA active_effects'),3)); s.to(a,k,.5,-8,A+9); ok(k,'빠지면 방 앞으로',s.wait(lambda:s.rel(a,k)[2]<A+4 and s.rel(a,k)[1]>-.5,4),s.rel(a,k)); ok(k,'  돌아오면 보임',s.wait(lambda:'blindness' not in s.ask('data get entity pA active_effects'),4))
    # 외길을 실제 걸음으로
    d=m.D[0]; P=[(Q2.P1(A,c)[0]+.5,Q2.P1(A,c)[1]+.5) for c in d['답']]; P=[(P[0][0],A+1.5)]+P+[(P[-1][0],e-1.5)]; walk(k,P); ok(k,'외길을 걸어서 건넘',s.wait(lambda:s.st(k)==2,3),s.rel(a,k))
def walk(k,P,sp=False):
    a.solid=s.solidfn(k); s.to(a,k,P[0][0],0,P[0][1]); a.v=[0,0,0]; a.phys=True
    for x,z in P[1:]:
        t=time.time()
        while time.time()-t<8:
            dx,dz=256+x-a.pos[0],k*256+z-a.pos[2]
            if math.hypot(dx,dz)<.22: break
            a.wish=(dx,dz); time.sleep(.02)
    a.wish=(0,0); time.sleep(.2); a.phys=False
def T22(k,m):
    d=m.D[0]; A,e=m.st[0]; L=len(d['손잡이']); time.sleep(2.5); r=[press(k,Q2.LVX(j,L)+.5,0,A+3.5) for j in d['답']]; ok(k,'기둥 눌러 물길이 차고 열림',all(r) and s.wait(lambda:s.st(k)==2,6),r)
def T23(k,m):
    A,e=m.st[0]; s.to(a,k,.0,0,A+2.); ok(k,'돌판에서 방으로',s.wait(lambda:s.rel(a,k)[1]<-5,3),s.rel(a,k)); p=s.rel(a,k); time.sleep(.6); ok(k,'  한 번만 옮겨짐',s.rel(a,k)==p)
def T24(k,m):
    A,e=m.st[0]; d=m.D[0]; h=d['n']//2; c=[d['들'],0]; s.to(a,k,c[0]-h+.5,0,A+3.5); rides=0
    for v in d['답']:
        s.wait(lambda:not tag('bt_sl'),6); p=s.rel(a,k); s.to(a,k,math.floor(p[0])+.5+Q.D4[v][0],0,math.floor(p[2])+.5+Q.D4[v][1]); time.sleep(.2); rides+=tag('bt_sl')
    s.wait(lambda:not tag('bt_sl'),6); time.sleep(.3); p=s.rel(a,k); ok(k,f'화살 {rides}번 타고 출구',(math.floor(p[0]),math.floor(p[2]))==(d['날']-h,A+3+d['n']),p)
    # 벽을 보는 화살에서 빠져나오기
    G=d['판']; n=d['n']; f=next((i,r,q) for i in range(n) for r in range(1,n-1) for q in [G[i][r]-4] if G[i][r]>=4 and 0<=i+Q.D4[q][0]<n and G[i+Q.D4[q][0]][r+Q.D4[q][1]]==1); s.to(a,k,f[0]-h+.5,0,A+3.5+f[1]); time.sleep(.3); s.wait(lambda:not tag('bt_sl'),4); time.sleep(.6); ok(k,'벽 보는 화살 위에서 다시 안 실림',not tag('bt_sl') and tag('bt_go'))
def T25(k,m):
    A,e=m.st[0]; d=m.D[0]; f=next(t for t in d['답'] if t[0]=='타기'); i=0; s.ask(IN+f'run scoreboard players set {s.core(k)} bt_g 0'); x0,z0,x1,z1=next(q for q in (Q2.raft(A,e,d['R'],u,v) for u,v in d['이음']) if q[1]<A+12); x,z=(x0+x1+1)/2,(z0+z1+1)/2; L=d['처음']; T=2 if L<2 else 0; s.to(a,k,x,Q2.HY(L),z); s.ask(IN+f'run scoreboard players set #n bt_s {T}',IN+f'as {s.core(k)} at @s run function bt_shrine:s25/set'); ok(k,'뗏목과 함께 오르내림',s.wait(lambda:tag('bt_sl'),6) and s.wait(lambda:not tag('bt_sl'),4),s.rel(a,k)); time.sleep(.3); p=s.rel(a,k); ok(k,'  맞는 높이에 내려 줌',abs(p[1]-Q2.HY(T))<.06 and abs(p[0]-x)<.1,(p,Q2.HY(T)))
def T26(k,m):
    A,e=m.st[0]; d=m.D[0]; n=d['n']; PU='@e[type=armor_stand,tag=pg1,x=256,y=64,z=%d,distance=..115,limit=1]'%(k*256); g=lambda:tuple(round(float(v),1) for v in re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d',s.ask(IN+f'run data get entity {PU} Pos')).groups()); x,z=Q2.FX(n,d['들'][0])+.5,A+4.5; s.to(a,k,x,0,z); time.sleep(.2); c=list(d['들'])
    for v in d['답']: c=[c[0]+Q.D4[v][0],c[1]+Q.D4[v][1]]; s.to(a,k,Q2.FX(n,c[0])+.5,0,A+4.5+c[1])
    ok(k,'인형과 함께 풀림',s.wait(lambda:s.st(k)==2,3),(g(),c)); ok(k,'  점프 막힘','0.0' in s.ask('attribute pA minecraft:jump_strength get'))
def T27(k,m):
    d=m.D[0]; A,e=m.st[0]; b=(sc(k,'bt_hl'),sc(k,'bt_hr')); x,z=Q2.PLT(4); s.to(a,k,x,0,A+14+z); time.sleep(.4); p=d['판'][4]; ok(k,'판 밟으면 바늘이 돎',(sc(k,'bt_hl'),sc(k,'bt_hr'))==((b[0]+p[0])%8,(b[1]+p[1])%8)); time.sleep(.8); ok(k,'  서 있는 동안 한 번만',(sc(k,'bt_hl'),sc(k,'bt_hr'))==((b[0]+p[0])%8,(b[1]+p[1])%8))
def T28(k,m):
    d=m.D[0]; A,e=m.st[0]; r=[]
    for _ in range(2): v=sc(k,'bt_k'); r.append(press(k,Q2.ST5(d['n'],d['판'][v]['답'])+.5,0,A+9.5)); time.sleep(.6)
    ok(k,'석상 두 번 맞혀 열림',all(r) and s.st(k)==2,(r,sc(k,'bt_n')))
def T29(k,m):
    d=m.D[0]; A,e=m.st[0]; i,r=sc(k,'bt_m0'),sc(k,'bt_m3'); j=(i+1)%d['W']; q=press(k,Q2.PX(d['W'],j)+.5,0,A+3.5+3*r); time.sleep(.5); ok(k,'빈 항아리: 남은 횟수 줄어듦',q and sc(k,'bt_b')==Q2.TRY(d)-1,sc(k,'bt_b')); press(k,Q2.PX(d['W'],i)+.5,0,A+3.5+3*r); ok(k,'  숨은 스위치 찾아 열림',s.wait(lambda:s.st(k)==2,3))
def T30(k,m):
    d=m.D[0]; A,e=m.st[0]; s.to(a,k,Q2.KX[d['들']]+.5,0,A+1.5); ok(k,'1초 뒤 쏘아 올림',s.wait(lambda:tag('bt_sl'),4)); s.wait(lambda:not tag('bt_sl'),6); time.sleep(.2); p=s.rel(a,k); t=min(c[1] for c in d['쪽'] if c[0]==d['들']); ok(k,'  첫 섬에 내림',abs(p[2]-Q2.KZ(A,t)+.5)<.15 and abs(p[1])<.05,(p,Q2.KZ(A,t)))
def T31(k,m):
    d=m.D[0]; A,e=m.st[0]; h=d['W']//2; B=[tuple(b) for b in d['바위']]; r=[]
    for b,q in d['답']:
        dx,dz=Q.D4[q]; b=tuple(b); t=(b[0]+dx,b[1]+dz); s.to(a,k,b[0]-dx-h+.5,0,A+4.5+b[1]-dz); r.append(press(k,b[0]-h+.5,0,A+4.5+b[1],False)); r[-1] or pr('   누름 상자 없음',b,[p for t_,p in a.ents.values() if t_==IT][:4]); y=-1 if t[1] in d['용암'] and not s.blk(k,t[0]-h,0,A+4+t[1],'mossy_cobblestone') else 0; r[-1]=r[-1] and s.blk(k,t[0]-h,y,A+4+t[1],'cobblestone' if y else 'mossy_cobblestone')
    ok(k,'눌러서 바위 밀기',all(r),r)
def T32(k,m):
    d=m.D[0]; A,e=m.st[0]; s.wait(lambda:sc(k,'bt_t')<20,8); c=d['빛'][0][0]; s.to(a,k,Q2.CX(c[0])+1,0,A+4+2*c[1]); ok(k,'붉은 바닥에서 들킴',s.wait(lambda:s.rel(a,k)[2]<A+2.6,8),s.rel(a,k))
def T33(k,m):
    A,e=m.st[0]; T='@e[type=sheep,tag=sh1,tag=n0,x=256,y=64,z=%d,distance=..115,limit=1]'%(k*256); g=lambda:[float(v) for v in re.search(r'\[(-?[\d.E-]+)d, (-?[\d.E-]+)d, (-?[\d.E-]+)d',s.ask(IN+f'run data get entity {T} Pos')).groups()]; p=g(); s.to(a,k,p[0]-256,0,p[2]-k*256-2.5); time.sleep(1); q=g(); ok(k,'양이 사람을 피해 달아남',q[2]>p[2]+1,(p,q))
def T34(k,m):
    d=m.D[0]; A,e=m.st[0]; n=d['칸']; r=[]
    for j in range(n):
        for _ in range(sc(k,f'bt_m{j}')): r.append(press(k,Q2.SLX(n,j)+.5,0,A+6.5))
    r.append(press(k,-5.5,0,A+6.5)); ok(k,'색 맞춰 열림',all(r) and s.wait(lambda:s.st(k)==2,3),r)
def T35(k,m):
    d=m.D[0]; A,e=m.st[0]; P=[(3*c[0]-6,A+3+3*c[1]+2) for c in d['답']]; walk(k,[(P[0][0],A+1.5)]+P+[(P[-1][0],e-.5)]); ok(k,'보이지 않는 길을 걸어서 건넘',s.wait(lambda:s.st(k)==2,3),s.rel(a,k))
try:
    a=s.join('pA')
    for k in ks:
        if not ok(k,'입장',s.enter(k,a)): continue
        time.sleep(1.2); m=s.rooms[k]; p=s.rel(a,k); ok(k,'도착 자리에 그대로',abs(p[0])<.6 and abs(p[2])<.6,p)
        try: globals()[f'T{k}'](k,m)
        except Exception as e: import traceback; ok(k,'시험 오류',False,traceback.format_exc()[-500:])
        a.phys=False; s.ask('scoreboard players set pA bt_quit 1'); ok(k,'포기하면 밖으로',s.wait(lambda:not s.dim('pA'),5)); time.sleep(.2); t=s.ask('tag pA list')+s.ask('attribute pA minecraft:jump_strength get')+s.ask('data get entity pA active_effects'); ok(k,'  흔적 없음','bt_' not in t and ('0.42' in t or '0.4199' in t) and 'blind' not in t,t[-300:])
finally: s.stop(); pr(nm,'실패',bad)
