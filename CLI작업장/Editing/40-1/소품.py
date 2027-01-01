"""퍼즐 소품과 곰 스물두 마리(열 + 땅곰 열둘) → 게임 모형(bt_hide). 몸.py 상자를 그대로 씀. 모형들() → {이름:(모형 JSON, 그림, 배율, 올림)}"""
import sys,os,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../37-1',H+'/../40-0',H+'/../43-0',H+'/../49-0']; os.chdir(H+'/../37-1')
from 몸 import Body,mix; from 몸모형 import convert; import 곰돌이 as C, 땅곰 as E, 새소품, numpy as np
def 도토리():
    b=Body(21); c='c98f52'; b.box((0,-.7,0),(6.4,5.4,6.4),c,'나무'); b.box((0,-.7,0),(5,6.6,5),c,'나무'); b.box((0,-1.2,0),(7.2,3.6,5),c,'나무'); b.box((0,-1.2,0),(5,3.6,7.2),c,'나무'); b.box((0,-4.4,0),(1.6,1.6,1.6),mix(c,.7),'나무'); d='7a5232'; b.box((0,2.4,0),(8,2.2,8),d,'나무'); b.box((0,3.7,0),(5.6,1.6,5.6),mix(d,1.12),'나무'); b.box((0,5.2,0),(1.2,2.2,1.2),mix(d,.75),'나무'); return b
def 구멍():
    b=Body(22); [b.box((math.cos(a)*6.6,.5,math.sin(a)*6.6),(5.6,1.2,2.8),'8a6a48','흙' if 0 else '',(0,-math.degrees(a)+90,0)) for a in np.arange(8)*math.pi/4]; b.box((0,.2,0),(11,.5,11),'2c2018'); b.box((0,.21,0),(8,.5,13),'2c2018'); b.box((0,.21,0),(13,.5,8),'2c2018')
    b.box((7.6,8,-4),(.9,16,.9),'8a6444','나무'); b.box((10.8,13.4,-4),(5.6,4,.5),'d9a04a','천'); b.box((10.6,13.4,-3.7),(1.8,2.2,.3),'7a5232'); return b
def 돌(n):
    b=Body(30+n); c=('8f8d86','85877e','99958c')[n%3]; w=1+.12*((n*7)%3-1); b.box((0,3.2,0),(10*w,5.4,8.4),c,'돌',(0,n*37,0)); b.box((0,3.2,0),(8*w,6.6,7),mix(c,1.06),'돌',(0,n*37,0)); b.box((0,2.2,0),(11.4*w,3.6,7),mix(c,.94),'돌',(0,n*37,0)); b.box((.8,6.4,.4),(5,1,4.4),'6f8a4a','털',(0,n*37+15,0)); return b
def 고리(c,r=16,두=3.2,물=0):   # 세운 고리(가운데가 0). 물=1이면 눕힘
    b=Body(23); n=14
    for i in range(n):
        a=2*math.pi*i/n; L=2*math.pi*r/n+1.4
        if 물: b.box((math.cos(a)*r,0,math.sin(a)*r),(두,두*.8,L),c if i%2 else mix(c,1.1),'',(0,-math.degrees(a),0))
        else: k=두*(1.25 if i%2 else 1); b.box((math.cos(a)*r,math.sin(a)*r,0),(k,L,k),c if i%2 else mix(c,.96),'털',(0,0,math.degrees(a)))
    return b
def 그루터기():
    b=Body(24); c='8a6444'; [b.box((0,2.6,0),(13,5.2,13*.42),c,'나무',(0,q,0)) for q in(0,45,90,135)]; [b.box((0,5.3,0),(11.6,.6,11.6*.42),'d8b98a','나무',(0,q,0)) for q in(0,45,90,135)]; b.box((0,5.75,0),(6,.5,3),'fbfaf6','털'); b.box((-1.2,5.8,-1.2),(3,.5,2.6),'fbfaf6','털'); b.box((1.4,5.8,-.9),(2.6,.5,2.4),'fbfaf6','털'); return b
def 등(on):
    b=Body(25); fr='4a4038'; b.box((0,.8,0),(8,1.6,8),fr,'쇠'); b.box((0,5.2,0),(6,7.4,6),'ffd27a' if on else '55524a','빛' if on else '쇠'); on and b.box((0,5.2,0),(3.4,5,6.6),'fff0c0','빛'); on and b.box((0,5.2,0),(6.6,5,3.4),'fff0c0','빛')
    [b.box((x,5.2,z),(1.1,7.6,1.1),fr,'쇠') for x in(-3.2,3.2) for z in(-3.2,3.2)]; b.box((0,9.5,0),(8,1.4,8),fr,'쇠'); b.box((0,10.8,0),(5,1.6,5),fr,'쇠'); b.box((0,12.6,0),(1,2.4,3.6),mix(fr,1.4),'쇠'); return b
def 빈자리():
    b=Body(26); [b.box((math.cos(a)*4.6,.25,math.sin(a)*4.6),(3.8,.6,2.2),'6b4f36','',(0,-math.degrees(a)+90,0)) for a in np.arange(8)*math.pi/4]; b.box((0,.1,0),(8,.3,8),'4a3626'); return b
def 반짝(c,두=0):   # 떠 있는 작은 빛. 두=1이면 물방울
    b=Body(27); b.box((0,0,0),(4,4,4),mix(c,1.15),'빛')
    if 두: b.box((0,0,0),(5.4,3,3),c,'빛'); b.box((0,0,0),(3,3,5.4),c,'빛'); b.box((0,-.6,0),(3,5,3),c,'빛'); b.box((0,3.4,0),(1.6,3,1.6),c,'빛')
    else: b.box((0,0,0),(9.5,1.7,1.7),c,'빛'); b.box((0,0,0),(1.7,11,1.7),c,'빛'); b.box((0,0,0),(1.7,1.7,9.5),c,'빛')
    return b
def 방울():   # 찾기 도우미: 귀 달린 동그란 방울(아래에 틈)
    b=Body(28); c='f2c24e'; [b.box((0,3.6,0),q,c,'쇠') for q in((9.6,7,7),(7,7,9.6),(9,9,5.4),(5.4,9,9),(7,8.2,7),(8.6,5.6,8.6))]
    b.box((0,2.9,0),(10.1,1.1,7.2),mix(c,.8),'쇠'); b.box((0,2.9,0),(7.2,1.1,10.1),mix(c,.8),'쇠'); b.box((0,2.9,0),(9,1.1,9),mix(c,.8),'쇠')   # 허리띠
    b.box((0,.5,4.1),(1.1,2.6,1.4),'4a3626'); b.box((0,-.4,3.9),(4.2,1.1,1.6),'4a3626')   # 울리는 틈
    for x in(-1,1): b.box((x*3.5,8.2,0),(3.1,3.,1.8),mix(c,.96),'쇠'); b.box((x*3.5,8.1,1.),(1.6,1.6,.4),'f6d9c0','털'); b.box((x*1.9,5.1,4.9),(1.1,1.5,.5),'33291c'); b.box((x*3.1,4.1,4.6),(1.4,.8,.6),'e88d6c')
    b.box((0,8.9,0),(1.6,2.,1.6),'5f8f8a','천'); [b.box((x*1.9,9.9,0),(2.8,1.9,1.2),'5f8f8a','천',(0,0,x*20)) for x in(-1,1)]; return b
def 가운데(b,name):   # 몸의 원점이 모형 가운데(8,8,8)에 오게: 굴리거나 돌릴 것
    M,A,q=convert(b,name); k=q['k']; y0=(q['올림']-(23.9/16)*q['배율'])/(.9375/16); d=23.9+k*y0
    for e in M['elements']:
        for w in('from','to'): e[w][1]=round(e[w][1]+d,4)
        if 'rotation' in e: e['rotation']['origin'][1]=round(e['rotation']['origin'][1]+d,4)
    assert all(-16<=v<=32 for e in M['elements'] for w in('from','to') for v in e[w]),name; return M,A,q['배율'],0.
def 손든꼴(M):
    V=[v for e in M['elements'] for w in('from','to') for v in e[w]]; r=max(abs(v-8) for v in V); g=round(7.2/r,3); t=lambda s,ro=(0,0,0),tr=(0,0,0):{'rotation':list(ro),'translation':list(tr),'scale':[round(g*s,3)]*3}
    return dict(gui=t(1.,(18,200,0)),ground=t(.5,(0,0,0),(0,2,0)),fixed=t(.9,(0,180,0)),firstperson_righthand=t(.62,(0,190,0),(1,4,0)),firstperson_lefthand=t(.62,(0,190,0),(1,4,0)),thirdperson_righthand=t(.5,(70,0,0),(0,2.5,1)),thirdperson_lefthand=t(.5,(70,0,0),(0,2.5,1)),head=t(.9,(0,0,0),(0,12,0)))
def 모형들():
    R={}; 곰키={}
    def add(n,b,mid=False):
        if mid: R[n]=가운데(b,n)
        else: M,A,q=convert(b,n); R[n]=(M,A,q['배율'],q['올림'])
        assert len(R[n][0]['elements'])<400
        R[n][0]['textures']={k:f'bt_hide:item/{n}' for k in('0','particle')}
        # 기울기 값이 게임 한계 안인지는 시험 서버가 아니라 클라이언트가 봄: 기존 bt_npc 모형과 같은 꼴
    for i,(no,nm,_,f) in enumerate(C.샘플+E.땅샘플,1):
        for p,t in(('서','a'),('앉','b'),('숨','c')):
            b=f(포즈=p); add(f'bear{i}{t}',b); 곰키[f'bear{i}{t}']=b.height()*.9375/16
    add('finder',방울(),True); R['finder'][0]['display']=손든꼴(R['finder'][0]); add('acorn',도토리(),True); add('hole',구멍()); [add(f'stone{n}',돌(n)) for n in range(8)]; add('ring',고리('fbfaf6'),True); add('wring',고리('9fd6ea',물=1,두=2.6),True); add('stump',그루터기()); add('lamp0',등(0)); add('lamp1',등(1)); add('spot',빈자리()); add('spark',반짝('ffe08a'),True); add('fly',반짝('d8f07a'),True); add('drop',반짝('7cc7ea',1),True); 새소품.넣기(add,sys.modules[__name__]); return R,곰키
if __name__=='__main__': R,k=모형들(); print({n:(len(v[0]['elements']),v[1].shape[0],round(v[2],3),round(v[3],3)) for n,v in R.items()}); print({a:round(b,2) for a,b in k.items()})
