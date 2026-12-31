"""종족별 대표를 한 줄로(같은 축척). python 종족그림.py [id…]"""
import sys; from 사람그림 import *; from multiprocessing import Pool
LINE=[('neugeut','사람(몸집 큰)'),('sarak','사람(사막)'),('jigeul','바위살'),('kkokkkok','바위살'),('uttuk','잎귀'),('sorereu','잎귀'),('holhol','깃머리'),('hwii','깃머리'),('kkirik','땅딸보'),('chalkak','땅딸보'),('chongchong','지느러미'),('jjapjjal','지느러미'),('solsol','꽃송이'),('arisong','개구리'),('chalbak','개구리'),('hoho','눈털보')]
W,H=300,420
def one(a):
    k,yaw=a; return draw(None,None,person(k,0,0,0,yaw,4,False),(0,1.55,6.2),(0,1.2,0),30,(W,H),title=None,ss=1)
if __name__=='__main__':
    ks=sys.argv[1:] or [k for k,_ in LINE]
    with Pool(6) as p: L=p.map(one,[(k,y) for y in(25,200) for k in ks],chunksize=2)
    n=len(ks); c=8; R=-(-n//c); I=Image.new('RGB',(W*c,H*2*R))
    for i,a in enumerate(L): j=i%n; I.paste(a,((j%c)*W,((j//c)*2+i//n)*H))
    I.save(PV/('종족_대표.png' if len(sys.argv)<2 else '종족_고른것.png')); print(PV,I.size)
