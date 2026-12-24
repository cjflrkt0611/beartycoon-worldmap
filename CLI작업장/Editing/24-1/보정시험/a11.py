"""11호: 썰매가 손님 화면으로 보내는 움직임이 고른지, 답대로 풀리는지, 점프·웅크리기·중간 포기"""
from 손님 import *; from 손님 import _r
s=Srv('a11',25751,[11]); k=11; J=Q.J(11); BD=_r['minecraft:entity_type']['entries']['minecraft:block_display']['protocol_id']; M=[]
o0=Bot.on
def on(b_,i,b):
    if b_.state=='play':
        if i==1:
            e,p=rv(b); t,p=rv(b,p+16)
            if t==BD: M.append((time.time(),'생김',struct.unpack_from('>3d',b,p)))
        elif i==53:
            e,p=rv(b); 
            if b_.ents.get(e,(0,))[0]==BD: M.append((time.time(),'이동',tuple(v/4096 for v in struct.unpack_from('>3h',b,p))))
        elif i==35: 
            e,p=rv(b)
            if b_.ents.get(e,(0,))[0]==BD: M.append((time.time(),'자리',struct.unpack_from('>3d',b,p)))
        elif i==107: M.append((time.time(),'태움',tuple(b)))
        elif i==72: M.append((time.time(),'순간이동',struct.unpack_from('>3d',b,rv(b)[1])))
    o0(b_,i,b)
Bot.on=on
try:
    a=s.join('pA'); pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; a.solid=s.solidfn(k); tag=lambda t:t in s.ask('execute in bt_shrine:room run tag pA list')
    def rest(): s.wait(lambda:not tag('bt_sl'),6)
    for lv,(aa,e_) in enumerate(m.st,1):
        d=J[lv-1]; n=d['n']; h=n//2; cell=lambda p:(math.floor(p[0])+h,math.floor(p[2])-aa-3); W=set(map(tuple,d['벽'])); a.phys=False; a.wish=(0,0); s.to(a,k,d['들']-h+.5,0,aa+2.5); a.v=[0,0,0]; a.phys=True; time.sleep(.3); c=(d['들'],-1); bad=[]
        for q in [0]+d['답']:
            i,r=c
            while 1:
                u,v=i+Q.D4[q][0],r+Q.D4[q][1]
                if (u,v)==(d['날'],n): i,r=u,v; break
                if not(0<=u<n and 0<=v<n) or (u,v) in W: break
                i,r=u,v
            M.clear(); y0=s.rel(a,k)[1]; a.wish=Q.D4[q]; s.wait(lambda:tag('bt_sl'),3); ys=s.rel(a,k); a.wish=(0,0); a.phys=False; rest(); time.sleep(.1); p=s.rel(a,k); a.v=[0,0,0]; a.phys=True; g=cell(p)
            if lv==1 and q==0 and c[1]==-1: 
                t0=M[0][0]; pr('  탄 동안 발 높이',ys,'(타기 전',y0,')'); [pr('   ',round((t-t0)*1000),'ms',w,v if w!='태움' else '') for t,w,v in M]
            mv=[v for t,w,v in M if w=='이동']; dt=[round((y[0]-x[0])*1000) for x,y in zip(M,M[1:]) if x[1]==y[1]=='이동']; L=[round(math.hypot(v[0],v[2]),2) for v in mv]
            if g!=(i,r) or p[1]!=0: bad.append((c,q,(i,r),g,p))
            pr('  ',lv,'쪽',q,c,'→',g,'한 틱 이동',L[1:] and (min(L[1:]),max(L)),'간격ms 최대',max(dt or [0]),'멈출 때 순간이동',[tuple(round(z%256,2) for z in v) for t,w,v in M if w=='순간이동'][-1:])
            if g!=(i,r): break
            c=(i,r)
        pr(lv,'어긋남',bad); a.phys=False; s.to(a,k,0,0,e_-.5); time.sleep(.4); pr('  단계',s.st(k),'남은 썰매','passed' in s.ask('execute in bt_shrine:room if entity @e[type=block_display,tag=sl11]').lower())
    # 점프로 건너기
    s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st 1'); pr('점프 힘',s.ask('attribute pA minecraft:jump_strength get').strip()[-60:])
    # 웅크려 내리기(계속 누름): 중간에 멈추지 않아야 함
    aa,e_=m.st[0]; d=J[0]; h=d['n']//2; s.to(a,k,d['들']-h+.5,0,aa+2.5); a.v=[0,0,0]; a.phys=True; time.sleep(.3); a.wish=(0,1); s.wait(lambda:tag('bt_sl'),3); a.wish=(0,0); a.phys=False
    for _ in range(12): a.tx(43,bytes([0x20])); time.sleep(.05)
    a.tx(43,b'\0'); rest(); time.sleep(.2); pr('웅크려도 끝까지',cell_:=(math.floor(s.rel(a,k)[0])+h,math.floor(s.rel(a,k)[2])-aa-3),s.rel(a,k))
    # 미끄러지는 중 포기
    s.to(a,k,d['들']-h+.5,0,aa+2.5); a.v=[0,0,0]; a.phys=True; time.sleep(.3); a.wish=(0,1); s.wait(lambda:tag('bt_sl'),3); a.phys=False; a.wish=(0,0); s.ask('scoreboard players set pA bt_quit 1'); time.sleep(.5); pr('미끄러지다 포기: 밖',not s.dim('pA'),s.ask('tag pA list').strip()[-60:],s.ask('attribute pA minecraft:jump_strength get').strip()[-50:],s.pos('pA'))
finally: s.stop()
