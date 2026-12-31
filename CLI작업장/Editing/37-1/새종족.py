"""37-7 새로 디자인한 종족 견본. 함수마다 Body를 돌려줌"""
from 몸 import *
# ── 화산: 용암등. 주먹으로 땅을 짚고 걷는 큰 몸, 등에 식은 용암 기둥과 숨구멍
def lava(seed,skin='6e5148',rock='3f3a3b',glow='ff8a34',cloth='7a4630',kid=0,fem=0,old=0,tool=None):
    b=Body(seed); r=np.random.default_rng(seed); lt=mix(skin,1.28); dk=mix(skin,.75)
    b.two((5.4,5,0),(6.6,8.4,7.4),mix(skin,.9),'돌'); b.two((5.6,1.4,2.2),(7.6,2.8,10.4),skin,'돌'); b.two((5.6,4.4,0),(7.2,1.8,8),rock,'돌'); [b.two((5.6+q,1.1,7.7),(2,2.2,1.6),mix(skin,1.1),'돌') for q in(-2.4,0,2.4)]
    b.push((0,8,-2),(20,0,0),(0,1.6,0)); b.box((0,15,-1),(20,15,14),skin,'돌'); b.box((0,9.5,-.6),(17.5,8,14.6),skin,'돌'); b.box((0,13.5,5.4),(14,13,2.6),lt,'돌')
    if cloth: b.box((0,9,6.3),(12.5,10,2.4),cloth,'천'); b.box((0,8.2,-.4),(20.6,2.2,15.6),mix(cloth,.7),'천'); b.box((0,8.2,7.8),(3.4,2.8,.8),'b88a4a','쇠')
    b.box((0,20.5,-3.6),(21.6,6,11),rock,'돌')
    if not kid:   # 등의 돌기둥과 숨구멍
        for x,z,w,h in ((-7,-5,5,8),(-2.2,-6.4,5.4,12),(3.2,-5.6,5,9.5),(7.6,-4.4,4.4,6),(-4.6,-1.6,4,6),(5,-1.2,3.8,5)):
            h*=1+.12*(r.random()-.5); b.box((x,22+h/2,z),(w,h,w),mix(rock,.92+.22*r.random()),'돌',(-14,0,-x*1.6),(x,22,z),cols=dict(top=glow) if w>4.9 else None)
        for x in(-4.6,.6,5.4): b.box((x,20.4,1.98-.0),(.9,4.6,.5),glow,'빛',(0,0,14))
    else: b.box((0,23.2,-4),(8,3,6),mix(rock,1.15),'돌'); b.box((2,25,-4),(4,2.4,3.6),rock,'돌')
    for g in(1,-1): b.box((g*10.6,19.6,-1.5),(6.4,7,10),mix(rock,1.12),'돌',(0,0,-14*g))
    b.pop()
    hy,hz=(22.6,9.2) if not kid else (21.4,8.6)
    b.push((0,hy,hz-4),(4,0,0)); b.box((0,hy+1,hz),(12.6,9,10),skin,'돌'); b.box((0,hy-3.4,hz+.8),(14,5,11),lt,'돌',art=[('front',3,2,['mmmmmmmm'],{'m':'38231f'})]); b.box((0,hy+3.7,hz+4.6),(12.4,2.2,3),mix(rock,1.2),'돌')
    b.box((0,hy+.6,hz+5.5),(3,4.4,2.2),rock,'돌'); b.box((0,hy-1.,hz+5.9),(4.4,1.8,2.2),mix(rock,1.18),'돌'); b.two((5.2,hy-1.6,hz+5.3),(2.2,2.2,.8),rock,'돌',(0,0,20)); b.two((4.2,hy-4.4,hz+6.2),(1.5,2.6,1.2),'d9cbb0'); b.eye(3.9,hy+1.9,hz+5.1,2.2,1.8,glow if 0 else 'd4581c','fbe3b0')
    if fem: b.box((0,hy+7,hz-2),(9,4.6,7),rock,'돌'); b.box((0,hy+9.6,hz-4.4),(5.4,5,5.4),mix(rock,1.2),'돌'); b.box((0,hy+4.9,hz-.6),(13.2,1.8,10.6),mix(cloth or 'a8743c',1.35),'천')
    else: b.box((-1.4,hy+6.4,hz-2),(8,3.4,7),rock,'돌'); b.box((2.6,hy+6,hz-1),(5,2.6,5.6),mix(rock,1.2),'돌')
    if old: b.box((0,hy-7.6,hz+4.8),(9,6,3),'b9b0a6','돌'); b.box((0,hy-11,hz+4.6),(5,4,2.4),'a39a92','돌')
    b.pop()
    for g in(1,-1):   # 긴 팔, 주먹 짚기(주먹 밑이 땅)
        up=tool and g==-1
        b.push((g*12,21.5,3),((-22 if up else 10),0,(4 if up else 10)*g)); b.box((g*13.4,16.4,3),(7.6,11.6,7.6),skin,'돌'); b.push((g*13.4,11.6,3),((-58 if up else -10),0,(2 if up else -10)*g)); b.box((g*13.4,7.6,3),(9.4,9,9.2),mix(skin,.92),'돌'); b.box((g*13.4,10,3),(10.2,2.8,10),rock,'돌'); b.box((g*13.4,2.6,3.2),(10,4.4,9.8),mix(skin,.84),'돌')
        for i in(-1,0,1): b.box((g*13.4+i*3.2,2.2,8.6),(2.7,3.6,1.8),mix(skin,1.02),'돌')
        if up:
            X=g*13.4
            if tool=='망치': b.box((X,1.6,14),(2,2,24),'6b4a2e','나무'); b.box((X,1.6,25),(5.6,9.4,6),'7c7f86','쇠'); b.box((X,1.6,11),(2.6,2.6,3),'b88a4a')
            if tool=='빵': b.box((X,1.6,12),(1.7,1.7,20),'8a6238','나무'); b.push((X,1.6,22),(80,0,0)); b.box((X,1.6,25),(10,1.2,10),'a5783f','나무'); b.box((X,4,25),(7.6,4,6.4),'c98a3e'); b.box((X,5.9,25),(6,1.2,5),'dca457'); [b.box((X+q,6.6,25),(.8,.3,4),'f0d6a0','',(0,24,0)) for q in(-1.8,0,1.8)]; b.pop()
        b.pop(); b.pop()
    if tool=='항아리' : b.box((0,34,-7),(9,9,9),'8a5a3a','돌',(-10,0,6))
    return b
# ── 숲: 엘프. 길고 가는 몸, 뒤로 누운 긴 귀, 옷과 머리로 저마다 다르게
def elf(seed,skin='efd2b4',hair='c9a35a',eye='4f8a5a',top='5d7348',pant='4a4030',cloak=None,style='긴',robe=0,hood=0,circ=None,wide=0,apron=None,mark=None,kid=0,old=0,hold=None,boot='4b3524',sleeve=1,soft=0):
    b=Body(seed); d=mix(skin,.86); hd=mix(hair,.82); w=7.6+wide; LEG=13.5 if not kid else 9
    b.two((1.9,LEG/2,0),(3.4,LEG,3.6),pant,'천'); b.two((1.9,LEG*.23,.15),(3.9,LEG*.46,4.3),boot,'천'); b.two((1.9,.8,.9),(3.9,1.6,6),mix(boot,.85)); b.two((1.9,LEG*.46,.15),(4.3,.9,4.7),mix(boot,1.35))
    y=LEG
    b.box((0,y+3,0),(w-1.4,6,4),top,'천'); b.box((0,y+8,0),(w,5.4,4.6),top,'천'); b.box((0,y+3.2,0),(w-.8,1.5,4.7),'6b4a2c'); b.box((0,y+3.2,2.3),(1.6,1.8,.5),'d8b04e','쇠')
    b.box((0,y+9.9,1.9),(3,1.8,1.4),skin); b.box((0,y+11.6,-.2),(2.8,2.4,2.8),d)
    for a in range(4):   # 옷자락
        L=(LEG-1.5 if robe else 5.6); s=(0,0,2.1) if a==0 else (0,0,-2.1) if a==1 else (3.1+wide/2,0,0) if a==2 else (-3.1-wide/2,0,0); sz=(w-1,L,.8) if a<2 else (.8,L,4.4); ro=(-9 if robe else -13,0,0) if a==0 else (9 if robe else 13,0,0) if a==1 else (0,0,(10 if robe else 14)*(1 if a==2 else -1))
        b.box((s[0],y+2.6-L/2,s[2]),sz,mix(top,.94),'천',ro,(s[0],y+2.6,s[2]),art=[(f,0,int(L)-1,['g'*12],{'g':'d2b25c'}) for f in('front','back','left','right')] if robe else None)
    if apron: b.box((0,y+4.5,2.7),(5.6,9.6,.7),apron,'천'); b.box((0,y-3.2,3.3),(6.4,6.4,.7),apron,'천',(-12,0,0),(0,y,3)); b.two((2,y+10,1.2),(1,1.6,4.6),apron)
    for g in(1,-1):   # 팔
        u=hold and g==-1; b.push((g*(w/2+1.2),y+10,0),((-34 if u else 4),0,(4 if u else 9)*g)); b.box((g*(w/2+1.2),y+7.4,0),(3.1,6.2,3.4),top if sleeve else skin,'천' if sleeve else ''); b.box((g*(w/2+1.2),y+10,0),(3.9,1.8,4.2),mix(top,1.18),'천')
        b.push((g*(w/2+1.2),y+4.5,0),((-46 if u else -10),0,0)); b.box((g*(w/2+1.2),y+2,0),(2.7,5.6,3),skin); b.box((g*(w/2+1.2),y+2.8,0),(3.3,3.2,3.6),'6b4a2c' if not robe else top,'천')
        if robe: b.box((g*(w/2+1.2),y+1.6,-.6),(4.4,3.4,5.4),top,'천')
        if u:
            X=g*(w/2+1.2); Y=y-1
            if hold=='활':
                b.push((X,Y,2),(80,0,0)); b.box((X,Y,2),(1.5,6,1.7),'5b3a22','나무')
                for q in(1,-1): b.box((X,Y+q*5.4,1.4),(1.3,6,1.5),'8a6238','나무',(-14*q,0,0)); b.box((X,Y+q*10.4,-.8),(1.2,5.6,1.3),'9a7044','나무',(-34*q,0,0)); b.box((X,Y+q*13.2,-2.6),(1.3,1.6,1.4),'d8b04e','쇠')
                b.box((X,Y,-2.7),(.45,26,.45),'f2ecd8'); b.pop()
            if hold=='지팡이': b.box((X,Y,1),(1.3,1.3,38),'6e5334','나무'); b.box((X,Y,20),(3.4,3.4,3.4),'9fd6b0','빛',(45,0,45)); b.two((0,0,0),(.01,.01,.01),skin) if 0 else None; b.box((X+1.6,Y,19),(.9,1,6),'6e5334','나무',(0,18,0)); b.box((X-1.6,Y,19),(.9,1,6),'6e5334','나무',(0,-18,0))
            if hold=='등': b.push((X,Y,0),(80,0,0)); b.lamp(X,Y-3.4,0,'b9f0a0','4c5a3c',1.1); b.pop()
            if hold=='도끼': b.box((X,Y,3),(1.2,1.2,15),'7a5230','나무'); b.box((X,Y-1.8,9),(1,5.4,4),'aab0b2','쇠')
            if hold=='가위': b.box((X,Y,3),(.7,1,8),'b9bec0','쇠',(0,8,0)); b.box((X,Y,3),(.7,1,8),'9aa0a4','쇠',(0,-8,0))
            if hold=='묘목': b.box((X,Y,2.6),(3.6,3.4,3),'8a5a3a'); b.box((X,Y,6),(.8,.8,5),'6e5334'); b.box((X,Y+1,8.4),(2.6,1,2.6),'7fae58','',(20,0,30)); b.box((X,Y-1.4,7.6),(2.4,1,2.4),'93c068','',(-20,0,-20))
        b.pop(); b.pop()
    # 머리
    h=y+16.4; e=eye; f=[ 'ssssssss','ssssssss','sbbssbbs','sllssllss'[:8],'sweSSews'.lower(),'ssssssss','sssnnsss','sssmmsss'][0:]; f=['ssssssss','sbbssbbs','ssssssss','sllssllss'[:8],'swessews','cssnnssc','sssmmsss','.ssssss.']
    if kid or soft: f[1]='ssssssss'; f[2]='wessssew' if 0 else 'slsssslS'.lower(); f[3]='swessews'
    pal=dict(b=blend(hd,skin,.35),l='4a362b',w='f6f1e4',e=e,n=d,m='b5695c',c=blend(skin,'e07a5c',.32))
    if mark: f[5]='kssnnssk'; f[4]='wekssKew'.replace('K','k') if 0 else f[4]; pal['k']=mark
    if old: f[3]='sllssllss'[:8]; f[4]='ssssssss'
    b.push((0,h-4,0),(3,0,0)); b.box((0,h,0),(7.6,8,7.4),skin,art=[('front',0,0,f,pal)]); b.box((0,h-3.6,.6),(5.6,1.6,6.6),skin)
    for g in(1,-1):   # 귀: 가늘고 뒤로 눕힘
        b.push((g*3.6,h-.2,-.4),(0,-34*g if 0 else 32*g,20*g)); b.box((g*5.4,h-.1,-.4),(4.4,2.2,1),skin); b.box((g*5.2,h-.3,.05),(3.2,1.1,.4),blend(skin,'d9806a',.35)); b.box((g*8.4,h+.35,-.4),(3,1.3,.8),skin); b.box((g*10.4,h+.7,-.4),(1.8,.7,.6),skin)
        if mark or wide: b.box((g*7,h-1.1,-.3),(.7,1.2,1.3),'d8b04e','쇠')
        b.pop()
    if not hood:
        b.box((0,h+3.6,-.5),(8.4,2.2,8),hair,'털'); b.box((0,h+.6,-3.6),(8.3,7.6,1.8),hair,'털'); b.two((3.95,h+1.6,-1.8),(1,5,4.4),hair,'털')
        b.box((-1.8,h+3.,3.7),(4.4,2,1.1),hair,'털',(0,0,10)); b.box((2.6,h+3.2,3.65),(3,1.8,1.),hd,'털',(0,0,-14))
        if style=='긴': b.box((0,h-5,-4.),(8,10,1.8),hair,'털',(5,0,0),(0,h,-4)); b.box((0,h-12,-4.6),(6.6,7,1.5),hd,'털',(8,0,0),(0,h-8,-4)); b.two((3.6,h-3.6,3.1),(1.2,8,1.2),hair,'털')
        if style=='땋음': b.box((0,h-3.4,-4.6),(3,3.6,2.6),hair,'털'); b.box((0,h-6.6,-4.8),(2.5,3.2,2.2),hd,'털'); b.box((0,h-9.6,-4.8),(2.2,3.2,2),hair,'털'); b.box((0,h-11.8,-4.8),(1.6,1.6,1.6),'c9a24c'); b.box((0,h-13.6,-4.8),(1.5,2.4,1.4),hair,'털')
        if style=='묶음': b.box((0,h+3.6,-5.),(2.8,2.6,2.4),'c9a24c'); b.box((0,h+1,-6.8),(4,7,2.4),hair,'털',(-14,0,0)); b.box((0,h-4.4,-6.4),(3,5,1.8),hd,'털',(6,0,0))
        if style=='곱슬': [b.box((x,h+yy,z),(q,q,q),hair if i%2 else hd,'털',(0,0,20*i)) for i,(x,yy,z,q) in enumerate(((-3.6,4,-3,3.6),(0,5.2,-2.6,4),(3.6,4.2,-3,3.6),(-4.3,.4,-3.4,3.4),(4.3,.4,-3.4,3.4),(0,1,-5,4.4),(-2.6,5,1.4,3),(2.6,5,1.2,3)))]
        if style=='단발': b.two((4.1,h-.8,-1.2),(1.2,6.4,5.6),hair,'털'); b.box((0,h-2.6,-4.2),(8.6,4,1.8),hair,'털')
        if style=='짧은': b.box((1.2,h+5.,-.6),(5.6,1.6,6),hair,'털',(0,0,-8)); b.two((4,h-.6,.6),(.9,2.8,1.4),hair,'털')
    else:
        c=cloak; b.box((0,h+3.9,-.8),(9.4,2.2,9.4),c,'천'); b.two((4.5,h-.4,-1),(1.4,8.6,8.6),c,'천'); b.box((0,h-.2,-4.8),(9.4,8.8,1.8),c,'천'); b.box((0,h+3.2,-6),(5,4,3),c,'천',(-20,0,0)); b.box((0,h+.6,-7.2),(2.6,3.4,2.4),c,'천',(-34,0,0)); b.box((-2,h+2.6,3.5),(3.6,2.2,.9),hair,'털',(0,0,12)); b.two((3.4,h-2.6,3.3),(1.1,6,1),hair,'털')
    if circ: b.box((0,h+2.2,0),(8.7,.9,8.4),circ); b.box((0,h+2.4,4.3),(1.5,1.9,.6),'8fe0c0','빛')
    b.pop()
    if cloak: b.box((0,y+10.9,-.2),(w+3.6,1.8,6.4),cloak,'천'); b.box((0,y+9.6,2.7),(1.7,1.7,.6),'d8b04e','쇠'); L=y+8; b.box((0,y+10.4-L/2,-3.2),(w+3.4,L,1),cloak,'천',(6,0,0),(0,y+10.4,-3)); b.two((w/2+1.4,y+10.2-L*.42,-2.6),(1.2,L*.84,2.6),mix(cloak,.88),'천',(5,0,4),(w/2+1.2,y+10.4,-2.6))
    return b
# ── 바람 고원 1안: 돌탑 수행자. 떠 있는 돌, 시험을 하나 넘을 때마다 돌이 하나 는다
def cairn(seed,n=4,col='8e8576',c2='a3957c',band='b5502f',flags=1,moss=0,hold=None,tilt=1.,open_=0):
    b=Body(seed); r=np.random.default_rng(seed); y=0.; X=0.; slabs=[(21,4.6),(15.5,3.4),(18,4),(12.5,3),(15.5,4.2),(11,2.8)][:{1:1,2:2,3:4,4:5,5:6}[n]]; cs=[col,mix(c2,.88),mix(col,.8),c2,mix(col,1.08),mix(c2,.8)]
    for i,(w,h) in enumerate(slabs):
        x=(r.random()-.5)*4*tilt; rz=(r.random()-.5)*6*tilt; ry=r.random()*50-25; b.push((x,y+h/2,0),(0,ry,rz)); b.box((x,y+h/2,0),(w,h,w*.72),cs[i],'돌'); b.box((x+w*.06,y+h/2-.1,.4),(w*.8,h*.86,w*.86),mix(cs[i],.94),'돌'); 
        if i==0: b.box((x-w*.2,y+h+.15,2),(w*.42,.7,w*.4),'66784a','털'); b.box((x-w*.5,y+h*.7,1.4),(.8,h*.7,w*.3),'66784a','털')
        if moss and i in(2,4): b.box((x+w*.2,y+h+.15,1),(w*.4,.7,w*.36),'71854f','털')
        b.pop()
        if i==2:   # 허리에 두른 금줄과 소원 천
            b.push((x,y+h/2,0),(0,ry,rz)); b.box((x,y+h/2,0),(w+.9,1.5,w*.86+1.2),'c9b478','털'); [b.box((x+q,y+h/2-2.6,w*.43+.9),(1.7,4.6,.4),['e9e0c8',band][k%2],'천',(-7,0,0),(x+q,y+h/2-.6,w*.43+.9)) for k,q in enumerate((-6,-2.6,1.2,4.8))]; b.pop()
        y+=h-.15; X=x*.5
    hw,h=(13,9.4) if n>2 else (11.4,8.4); b.push((X,y+h/2,0),(0,0,(r.random()-.5)*5*tilt)); hc=mix(c2,1.12)   # 얼굴 돌: 위가 좁은 자연석
    b.box((X,y+h/2,0),(hw,h,9.6),hc,'돌'); b.box((X,y+h*.42,.2),(hw+1.4,h*.6,10.6),mix(hc,.95),'돌'); b.box((X+.6,y+h+.5,-.2),(hw*.66,1.6,7),mix(hc,.9),'돌')
    e=y+h*.62; z=5.6; b.box((X,e,0),(hw+2.2,3.2,11.6),'e6dcc2','천'); b.box((X,e,z+.35),(hw+1.2,.8,.3),band,'천'); b.box((X,y+h*.2,z-.05),(3.6 if not open_ else 2.4,.7 if not open_ else 1.6,.3),'3d352c')
    K=(X+hw/2+1.4,e,-3); b.box(K,(1.8,3,2.6),'d6caac','천'); b.box((K[0]+3.4,e-1.4,-4.4),(6.6,1.8,.6),'e6dcc2','천',(0,24,-16)); b.box((K[0]+2.6,e-3.6,-4),(6,1.8,.6),band,'천',(0,18,-44)); b.pop(); yt=y+h+1.2
    for q in range(max(0,n-2)): w=[7.4,5.4,3.6][q]; hh=[2.8,2.4,2][q]; b.push((X,yt,0),(0,40*q+15,(r.random()-.5)*8)); b.box((X+.4*(-1)**q,yt+hh/2,0),(w,hh,w*.8),[col,c2,mix(col,1.15)][q],'돌'); b.pop(); yt+=hh-.1   # 넘은 시험의 수
    A=12.6 if n>2 else 10.6
    for g in(1,-1):   # 바람에 떠 있는 손돌
        yy=(14 if n>2 else 7.6)+(2 if g<0 else 0); zz=7.; b.push((g*A,yy,zz),(0,g*16,g*10)); b.box((g*A,yy,zz),(5.4,3.8,4.6),c2,'돌'); b.box((g*A,yy,zz),(4.2,4.6,5.2),mix(c2,.93),'돌'); b.box((g*A,yy-.3,zz),(5.8,1.3,5.6),band,'천'); b.pop()
        if hold and g<0:
            Q=-A
            if hold=='지팡이':
                b.box((Q,18.5,zz+3.4),(1.4,37,1.4),'6e5334','나무'); b.box((Q,38.4,zz+3.4),(6,1.1,1.1),'d8b04e','쇠'); b.two((0,0,0),(.01,.01,.01),band) if 0 else None; [b.box((Q+q,36.2,zz+3.4),(1,3.6,2.4),'d8b04e','쇠') for q in(-2.5,2.5)]
                [b.box((Q-1.4-i*2.7,33.6-i*.9+.1*i*i,zz+2.4-i*.9),(2.4,2.8,.3),c,'천',(6*(i%2)-3,-18,10-2*i)) for i,c in enumerate(('4f86b8','f0ead8','c2503a','5f9a5a','dcb040'))]
            if hold=='등': b.lamp(Q,yy-5.4,zz+1,'ffd68a','4a3a2c',1.2); b.box((Q,yy-2,zz+1),(.4,2,.4),'4a3a2c')
            if hold=='종': b.box((Q,yy-2.4,zz+1),(.5,2,.5),'6b4a2c'); b.box((Q,yy-4.6,zz+1),(4,3.6,4),'d8a84a','쇠'); b.box((Q,yy-6.8,zz+1),(5.4,1.3,5.4),'c08f38','쇠'); b.box((Q,yy-7.8,zz+1),(1.3,1.4,1.3),'6b4a2c')
            if hold=='실': b.box((Q,yy+3.6,zz),(5,4.4,5),'a8503e','털'); b.box((Q,yy+3.6,zz),(5.4,1.2,5.4),'c9a24c','털'); b.box((Q,yy+3.6,zz),(1,9,1),'7a5a3a','나무',(0,0,30))
    return b
# ── 바람 고원 2안: 눈가림 수행자. 바람을 타고 앉아 떠 있는 사람, 눈을 가리고 추를 매단다
def monk(seed,skin='c68a60',robe='a65a2c',under='e0d2b0',band='f0e8d4',hat=0,beads=1,old=0,w8=2,kid=0,flute=0):
    b=Body(seed); Y=9.
    b.box((0,Y+2,0),(12,4.4,8),robe,'천'); b.push((0,Y+2,0)); 
    for g in(1,-1): b.box((g*6.4,Y+1.6,3.4),(12,4.2,5),robe,'천',(0,28*g,4*g)); b.box((g*3.2,Y+.6,7),(8.4,3,3.4),mix(robe,.86),'천',(0,-14*g,0)); b.box((-g*2.6,Y+.4+g*.9,8.4),(4.6,2,2.4),skin)
    b.pop(); b.box((0,Y+9,-.4),(9.6,10,5.6),robe,'천'); b.box((0,Y+10.4,1.9),(3.6,7,1.6),under,'천'); b.box((0,Y+9,1.6),(3.2,12,2.2),mix(robe,.8),'천',(0,0,34)); b.box((0,Y+5,-.3),(10.2,1.8,6.2),band,'천'); b.box((0,Y+14.6,-.2),(3.4,2,3.2),mix(skin,.85))
    for g in(1,-1):
        b.push((g*5.4,Y+12.6,-.2),(-30,0,16*g)); b.box((g*6.2,Y+9.4,-.2),(4.6,7.4,5),robe,'천'); b.push((g*6.2,Y+6,-.2),(-58,-30*g,0)); b.box((g*6.2,Y+3.2,-.6),(5.2,6,6.6),mix(robe,1.08),'천'); b.box((g*6.2,Y-.8,0),(2.8,3.4,2.4),skin); b.pop(); b.pop()
    h=Y+19.4; b.push((0,h-3,0),(6,0,0)); f=['ssssssss','ssssssss','ssssssss','ssssssss','ssssssss','sssnnsss','ssssssss','sssmmsss']; b.box((0,h,0),(8,8,8),skin,art=[('front',0,0,f,dict(n=mix(skin,.84),m='7c4436',d=mix(skin,.7)))]); b.two((4.4,h-.4,-.2),(1,2.4,1.8),skin); b.box((0,h+.6,0),(8.8,2.4,8.8),band,'천',art=[(q,0,1,['.kk...kk.'],{'k':mix(band,.8)}) for q in('front',)])
    b.box((0,h+.6,-4.8),(2.6,2.8,1.4),mix(band,.9),'천'); b.box((1.5,h-3.2,-5.),(1.7,7.4,.7),band,'천',(16,0,14),(.8,h+.4,-4.8)); b.box((-1.5,h-2.6,-5.),(1.7,6.2,.7),mix(band,.9),'천',(26,0,-16),(-.8,h+.4,-4.8))
    if hat: b.box((0,h+4.4,0),(16,1.2,16),'c9a860','나무'); b.box((0,h+5.6,0),(11,1.4,11),'bd9a50','나무'); b.box((0,h+6.9,0),(6,1.6,6),'b18e46','나무')
    if old: b.box((0,h-5.6,3.4),(4.4,6,1.8),'e6e0d2','털'); b.box((0,h-10,3.2),(2.4,4,1.3),'d8d0c0','털')
    b.pop()
    if flute: b.box((-4.6,h-3.,5.6),(13,1.3,1.3),'8a6238','나무',(0,24,-10)); [b.box((-3.2-q*2,h-3.1-q*.35+.75,6.3+q*.9-1.),(.7,.3,.7),'3a2a1c') for q in range(4)]
    if beads: [b.box((5.*np.sin(a),Y+13.6-(5.4 if abs(a)<1.7 else 0)*max(0,np.cos(a))**.8,(3.4 if abs(a)<1.7 else 3.)*np.cos(a)+(.6 if abs(a)<1.7 else -.4)),(1.8,1.8,1.8),'5c3626' if i%4 else 'd8b04e','',(20,20*i,0)) for i,a in enumerate(np.linspace(-np.pi,np.pi,23)[:-1])]
    for i in range(w8):   # 매단 돌추
        g=(-1)**i; b.box((g*9.4,Y-3.4,2),(.7,6.4,.7),'8a7a5a'); b.box((g*9.4,Y-7.2,2),(5,3.6,4.4),'8a8172','돌'); b.box((g*9.4,Y-7.2,2),(4,4.2,5),'968c7a','돌')
    return b
