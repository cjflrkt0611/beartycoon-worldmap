"""두 사람: 30·27·25·31·26, 30 내린 뒤 저절로 다시 쏘는 때"""
from sn import *
s=S2('t5',25803,[25,26,27,30,31],2)
def two(k):
    s.enter(k,a,b); time.sleep(1.2); pr(k,'둘 다 안',s.dim('pA'),s.dim('pB'),'같은 칸',s.score('pA','bt_room')==s.score('pB','bt_room'))
def out():
    for v in(a,b): v.phys=False
    s.ask(*[f'scoreboard players set {v.name} bt_quit 1' for v in(a,b)]); s.wait(lambda:not s.dim('pA') and not s.dim('pB'),6); time.sleep(.8)
sl=lambda n:'bt_sl' in s.tags(n)
def K30(m):
    k=30; A,e=m.st[0]; d=m.D[0]; X=Q2.KX[d['들']]+.5
    s.to(a,k,X,0,A+1.5); s.to(b,k,X+.3,0,A+1.4); s.wait(lambda:sl('pA') and sl('pB'),4); pr(' 둘이 한 대포: 둘 다 뜸',sl('pA'),sl('pB')); s.wait(lambda:not sl('pA') and not sl('pB'),6); t=time.time(); time.sleep(.1); pr('  내린 자리',s.rel(a,k),s.rel(b,k)); s.wait(lambda:sl('pA'),5); pr('  가만히 있으면 다시 쏘기까지',round(time.time()-t,2),'초'); s.wait(lambda:not sl('pA'),5); 
    # A 섬에 서 있고 화살 돌려 둠, B 떨어짐
    x,z=Q2.KX[0],Q2.KZ(A,0); s.to(a,k,x+1.4,0,z-.4); c=next(c for c in d['쪽'] if c[4]); s.to(b,k,Q2.KX[c[0]]-.5,0,Q2.KZ(A,c[1])+1.5); time.sleep(.3); pr('  푸른 칸 뒤 돌림',s.score(s.core(k),'bt_ro')); s.to(b,k,0,-7,A+9); time.sleep(.4); pr('  B 가 떨어지면 돌림',s.score(s.core(k),'bt_ro'),'A 자리',s.rel(a,k),'B',s.rel(b,k))
def K27(m):
    k=27; A,e=m.st[0]; d=m.D[0]; C=s.core(k); zc=A+14; x,z=Q2.PLT(4); hd=lambda:(s.score(C,'bt_hl'),s.score(C,'bt_hr')); h0=hd(); s.to(a,k,x,0,zc+z); time.sleep(.3); h1=hd(); hx,hz=next(q for q in Q2.HMAT(h1[0]) if math.hypot(*q)>5); s.to(a,k,hx+.5,0,zc+hz+.5); time.sleep(.3); pr(' A 바늘 위',s.rel(a,k),h0,h1); s.to(b,k,0,-7,zc-4); time.sleep(.6); pr('  B 떨어짐 → 바늘',hd(),'A',s.rel(a,k),'(손님은 스스로 떨어지지 않음) A 발밑 빔',s.blk(k,hx,-1,zc+hz,'air'))
def K25(m):
    k=25; A,e=m.st[0]; d=m.D[0]; C=s.core(k); q=next((i,r) for i in range(3) for r in range(d['R']) if d['높이'][i][r]==0 and (i,r)!=(1,0)); s.ask(IN+f'as {C} at @s run function bt_shrine:s25/set1_0'); time.sleep(.3); s.to(a,k,Q2.IX[q[0]]+.5,Q2.HY(0),Q2.IZ(A,q[1])+.5); s.to(b,k,Q2.IX[1]+2,Q2.HY(0),Q2.IZ(A,0)+1.5); time.sleep(.2); pr(' A 낮은 섬',s.rel(a,k),'B 가 [높게] 밟음 bt_g',s.score(C,'bt_g')); s.wait(lambda:s.rel(a,k)[2]<A+2,8); pr('  A',s.rel(a,k),'물',s.score(C,'bt_hl'),'g',s.score(C,'bt_g'),'B',s.rel(b,k))
def K26(m):
    global a
    k=26; A,e=m.st[0]; d=m.D[0]; n=d['n']; PU='@e[type=armor_stand,tag=pg1,x=256,y=64,z=%d,distance=..115,limit=1]'%(k*256); g=lambda:tuple(float(v)-o for v,o in zip(re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d',s.ask(IN+f'run data get entity {PU} Pos')).groups(),(256,64,k*256))); X=lambda i:Q2.FX(n,i)+.5; at=lambda v,c:s.to(v,k,X(c[0]),0,A+4.5+c[1])
    at(a,(3,0)); at(b,(3,0)); time.sleep(.2); a.close(); s.wait(lambda:'No entity' in s.ask('data get entity pA Pos'),8); time.sleep(.4); pr(' 이어받음 B','bt_drv' in s.tags('pB')); a=s.join('pA'); time.sleep(1); pr(' 돌아온 뒤 몰이꾼 A/B','bt_drv' in s.tags('pA'),'bt_drv' in s.tags('pB')); p=[g()]
    for v in(a,b): at(v,(4,0)); time.sleep(.2); p.append(g())
    pr('  A 한 칸, B 한 칸 → 인형 x',[round(q[0],1) for q in p])
def K31(m):
    k=31; A,e=m.st[0]; d=m.D[0]; h=d['W']//2; b0=(3,1); s.to(b,k,3-h+.5,0,A+4.5+2); s.to(a,k,3-h+.5,0,A+4.5); time.sleep(.3); i=a.ids(256+3-h+.5,64,k*256+A+5.5); a.hit(i[-1]); time.sleep(.5); pr(' 바위 앞에 사람이 서 있어도 밀림',s.blk(k,3-h,0,A+6,'mossy_cobblestone'),'그 사람',s.rel(b,k))
try:
    a=s.join('pA'); b=s.join('pB')
    for k in(30,27,25,31,26):
        two(k)
        try: globals()[f'K{k}'](s.rooms[k])
        except Exception: import traceback; pr(traceback.format_exc()[-700:])
        out()
finally: s.stop()
