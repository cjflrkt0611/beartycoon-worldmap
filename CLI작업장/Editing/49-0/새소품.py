"""49-0 꾸민 곳 퍼즐에 쓰는 소품(48-0 그림에서 보인 모양 그대로). 소품.py가 불러 씀"""
import math,numpy as np; from 몸 import Body,mix
def 반고리(c,r,쪽,두=.9):
    b=Body(51); n=9
    for i in range(n): a=math.pi*((i+.5)/n-.5)+(0 if 쪽>0 else math.pi); L=math.pi*r/n+r*.04; k=r*.2*두; b.box((math.cos(a)*r,math.sin(a)*r,0),(k,L,k),c if i%2 else mix(c,1.12),'빛',(0,0,math.degrees(a)))
    return b
def 찌():
    b=Body(52); b.box((0,1.2,0),(3.2,3,3.2),'f4f0e6','나무'); b.box((0,3.6,0),(3.2,2.2,3.2),'d8453a','나무'); b.box((0,6,0),(1,3.4,1),'d8453a','나무'); b.box((0,.35,0),(7,.4,7),'bfe3f2','빛'); return b
def 낙엽더미(k):
    b=Body(60+k); c=('c8642a','b5502a','d98a34','a8452a','c8742c')[k%5]; b.box((0,1.8,0),(15,3.6,13),c,'털'); b.box((0,4.2,0),(10,2.4,9),mix(c,1.1),'털'); b.box((.8,5.8,-.3),(5.4,1.4,5),mix(c,1.2),'털'); rng=np.random.default_rng(k)
    for _ in range(14): a=rng.random()*6.28; q=rng.random()*7+1.5; b.box((math.cos(a)*q,max(.4,5.6-q*.62),math.sin(a)*q),(3,.5,2.2),('e8a33a','d9582a','f0c04a')[rng.integers(3)],'',(int(rng.integers(-25,25)),int(rng.integers(0,180)),0))
    return b
def 흙더미(k,c,점):   # 모래·눈·재 더미
    b=Body(40+k); b.box((0,1.7,0),(15,3.4,13),c,'모래',(0,k*23,0)); b.box((0,1.3,0),(11,2.6,16),mix(c,.96),'모래',(0,k*23,0)); b.box((0,4,0),(10,2.4,9),mix(c,1.05),'모래',(0,k*23,0)); b.box((.7,5.6,-.3),(5.4,1.4,5),mix(c,1.1),'모래',(0,k*23,0)); rng=np.random.default_rng(k)
    for _ in range(7): a=rng.random()*6.28; q=rng.random()*5+3; b.box((math.cos(a)*q,max(.4,5.2-q*.62),math.sin(a)*q),(2.2,.6,1.8),점,'',(0,int(rng.integers(0,180)),0))
    return b
def 해초더미(k):   # 바닷물에 떠 있는 해초 뭉치와 조개 하나. 다섯이 모두 같은 생김새
    b=Body(90); c='5f7a3a'; [b.box((0,.5+j*.12,0),(15-j*1.5,.9,4.2),mix(c,.9+j*.06),'털',(0,j*36+k*20,0)) for j in range(5)]; b.box((0,1.5,0),(8,1.2,7),mix(c,1.12),'털',(0,k*20,0)); b.box((.6,2.5,.3),(4.2,1.6,3.6),'e9c9b0','',(0,20,0)); b.box((.6,3.5,.3),(2.8,.9,2.4),'f3dccb','',(0,20,0)); return b
def 연잎더미(k):   # 연잎곰이 밑에 숨은 모습에서 얼굴만 뺀 것. 다섯이 모두 같은 생김새
    b=Body(27); g1='5f8a4a'; g2='76a35a'; r=(4,10+k*31,-3); w=19
    b.box((0,2.1,0),(13,4.2,11.4),'6b7350','털'); [b.box((0,4.6+dy,-.4),q,c,'잎',r) for dy,q,c in((0,(w,.9,w-5),g1),(0,(w-5,.9,w),g1),(.1,(w-2.4,.95,w-2.4),g1),(.5,(.7,.35,w-2),g2),(.5,(w-2,.35,.7),g2))]
    x,y,z=-4,5,2.4; b.box((x,y+1.2,z),(2.4,2.6,2.4),'e6a9c0','잎'); b.box((x,y+.7,z),(4,1.5,1.4),'f0c4d2','잎',(0,45,0)); b.box((x,y+.7,z),(4,1.5,1.4),'f0c4d2','잎',(0,-45,0)); b.box((x,y+2.7,z),(1.2,.8,1.2),'f6d98a'); return b
def 북버섯(k):
    b=Body(70+k); c=('d8453a','e8a33a','7a5fb0','3f8fb0')[k]; b.box((0,2.6+k*.5,0),(3.4,5.2+k,3.4),'efe6d4','나무'); y=5.6+k; b.box((0,y,0),(12-k,2.6,12-k),c,'털'); b.box((0,y+1.9,0),(8.6-k,1.8,8.6-k),mix(c,1.1),'털'); [b.box((x,y+.4,z),(2,1.6,2),'fbf6ea','털') for x,z in((5.4-k/2,2),(-5.2+k/2,-2.4),(1.6,5.4-k/2))]; return b
def 울림돌(k):
    b=Body(80+k); c=('c8742c','b5502a','d9a04a','8f4a34')[k]; h=7+k*2.4; b.box((0,h/2,0),(8.4,h,7.4),c,'돌',(0,k*23,0)); b.box((0,h+.6,0),(6,1.4,5.4),mix(c,1.15),'돌',(0,k*23,0)); b.box((0,h*.55,0),(9,1.6,8),'5fb0a8','쇠',(0,k*23,0)); return b
def 솥(k):
    b=Body(90+k); c=('5a5652','b5623a','7f8a90','c89a5a')[k]; b.box((0,4,0),(9.6,7,9.6),c,'쇠' if k%2==0 else '돌'); b.box((0,7.9,0),(11-k*.6,1.2,11-k*.6),mix(c,1.2),'쇠' if k%2==0 else '돌'); b.box((0,8.3,0),(7,.8,7),mix(c,.45)); b.box((0,4,0),(10.6,1.4,10.6),mix(c,.8)); return b
def 탑(): b=Body(95); [b.box((0,y,0),(w,h,w*.9),c,'돌',(0,a,0)) for y,w,h,c,a in((2.6,15,5.2,'85877e',8),(7.2,11.6,4.2,'99958c',-22),(11,8.6,3.6,'8f8d86',31))]; return b
def 꼭대기돌(): b=Body(96); b.box((0,1.6,0),(5.8,3.2,5.2),'a8a59b','돌',(0,-12,0)); return b
def 넣기(add,P):
    """add(이름, 몸, 가운데에 맞춤). P = 소품 모듈(반짝 모양을 씀)"""
    for k,s in((1,1),(2,-1)): add(f'half{k}',반고리('ffd66a',16,s),True)
    add('bobber',찌()); [add(f'leaf{k}',낙엽더미(k)) for k in range(5)]; [add(f'weed{k}',해초더미(k)) for k in range(5)]; [add(f'lily{k}',연잎더미(k)) for k in range(5)]
    for n,c,t in(('sandp','e0c88f','c9ac70'),('snowp','f4f8fc','d3e0ec'),('ashp','55504c','3b3836')): [add(f'{n}{k}',흙더미(k,c,t)) for k in range(5)]
    for n,g in(('shroom',북버섯),('chime',울림돌),('pot',솥)): [add(f'{n}{k}',g(k)) for k in range(4)]
    add('cairn',탑()); add('capstone',꼭대기돌())
    for n,c in(('snow','f4fbff'),('petal','ff9a6a'),('sprout','9be070')): add(n,P.반짝(c),True)
