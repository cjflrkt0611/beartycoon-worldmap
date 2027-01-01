"""자리마다 정본 땅에 곰과 소품을 세운 눈높이 계산 그림(읽기만). python 그림.py <저장> [자리…]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../37-1']; out=os.path.abspath(sys.argv[1]); os.chdir(H+'/../37-1'); import math
from multiprocessing import Pool; from 사람그림 import *; import 소품 as P, 곰돌이 as C; from 팩 import 자리읽기,번호,무늬,A_,B_; 자=자리읽기(); W0,H0=560,380
눈={2:(3031.2,105,3301.5),13:(2971.5,106,2929.5),6:(2907.5,104,3190.0),7:(3020.0,103.5,3244.6),10:(3219.6,138.2,3242.5),12:(2858.5,95,3518.0),16:(3066.0,103,3626.0),21:(3216.0,99,3017.5),18:(3456.5,97,2929.5)}   # 그림만 이 자리에서 봄
def one(i):
    s=자[i]; t=s['퍼즐']; n=번호[s['곰']]; F=C.샘플[n-1][3]; x,y,z,yaw=s['곰자리']; B=[]; w=lambda b,p,yw=0,sc=1.,dy=0:B.extend(b.world(p[0],p[1]+dy,p[2],yw,sc)); pose='숨' if t=='살금' or (t=='톡' and n==3) else '앉' if t in('톡','졸졸','돌','짚단') else '서'; w(F(포즈=pose),(x,y,z),yaw); foc=[(x,y+.5,z)]
    if t=='졸졸': L=s['길']; w(F(포즈='서'),L[0],30); foc=[(L[0][0],L[0][1]+.6,L[0][2])]
    if t=='돌':
        for k in range(8):
            p=(s['가운데'][0]+2.35*math.cos(k*math.pi/4),s['가운데'][1],s['가운데'][2]+2.35*math.sin(k*math.pi/4)); w(P.돌(k) if k!=s['빈칸'] else P.빈자리(),p,k*45)
        w(P.돌(s['빈칸']),s['돌'],20); foc.append(s['돌'])
    if t=='짚단': [B.extend(prop(('b','hay_block',s['가운데'][0]+2*j-.5,s['가운데'][1],s['가운데'][2]-.5,1,0))) for j in(-1,0,1)]
    if t=='도토리': a=(s['시작'][0],s['밭'][4],s['시작'][1]); h=(s['구멍'][0],s['밭'][4],s['구멍'][1]); w(P.도토리(),a,0,1.,.4); w(P.구멍(),h); foc+=[a,h]
    if t=='고리': w(P.그루터기(),s['그루터기']); [w(P.고리('fbfaf6'),p,p[3],1.5,1.35) for p in s['고리']]; foc=[p[:3] for p in s['고리'][:2]]
    if t=='등불': [w(P.등(k<2),p,0,1.5) for k,p in enumerate(s['등'])]; foc+=s['등'][:3]
    if t=='풍덩': w(P.고리('9fd6ea',물=1,두=2.6),s['고리'],0,1.25,.12); foc.append(s['고리'])
    if t=='꽃':
        for p in s['꽃']:
            if p[3] in('반짝','반딧불','물방울'): w(P.반짝(*{'반짝':('ffe08a',),'반딧불':('d8f07a',),'물방울':('7cc7ea',1)}[p[3]]),p,20,.75,1.)
            else: B.extend(prop(('b',p[3],p[0]-.85,p[1],p[2]-.85,(1.7,1.7,1.7),0))) if 0 else w(P.반짝('ff8a8a'),p,0,.5,.6)
        foc+=[p[:3] for p in s['꽃'][:2]]
    if t=='무늬':
        for k,key in enumerate(('본','판')):
            for j in range(9): q=s[key]; B+=prop(('b',A_ if 무늬[1][j]=='1' and k==0 else B_,q[0]+(j%3-1)*.6-.28,q[1]+.02,q[2]+(j//3-1)*.6-.28,(.56,.07,.56),0))
        foc+=[s['본'],s['판']]
    if i in(13,19,3): foc=[(x,y+.5,z)]
    if i==17: foc=s['등'][:1]
    c=np.mean([p[:3] for p in foc],0); v=np.array(눈.get(i,s['보기']),float); 안=t in('살금','톡','등불','무늬') or i==15; b=(int(c[0])-46,int(c[0])+47,int(c[2])-46,int(c[2])+47,max(-64,int(y)-26),int(y)+34); V=rdw(*b)
    return draw(V,(b[0],b[4],b[2]),B,(v[0],v[1]+1.62,v[2]),tuple(c),78 if 안 else 72,(W0,H0),title=f"{i}. {s['곰']} · {t} · {s['곳']}",feet=[(x,y,z,.5)],ss=1)
if __name__=='__main__':
    ks=[int(a) for a in sys.argv[2:]] or list(자)
    with Pool(6) as p: R=p.map(one,ks,chunksize=1)
    n=3; I=Image.new('RGB',(W0*n,H0*-(-len(ks)//n))); [I.paste(m,(W0*(i%n),H0*(i//n))) for i,m in enumerate(R)]; I.save(out,quality=88); print(I.size)
