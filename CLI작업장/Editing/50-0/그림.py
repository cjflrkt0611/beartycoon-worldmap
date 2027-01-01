"""57~240번 자리마다 한 장: 찾아왔을 때 눈높이로 보이는 모습(정본 읽기만). python 그림.py <폴더> [k/n | 번호…]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); out=os.path.abspath(sys.argv[1]); sys.path[:0]=[H+'/../40-1',H+'/../43-0',H+'/../49-0',H+'/../40-0',H+'/../37-1',H+'/../44-0']; os.chdir(H+'/../37-1'); import json,math
from multiprocessing import Pool; import 눈그림 as N; from 눈그림 import 그림,바이옴판; from 사람그림 import rdw,prop,Image,ImageDraw,ImageFont; import 소품 as P, 새소품 as Q, 곰돌이 as C, 땅곰 as E_; from 몸 import Body; import numpy as np; from 공용 import TT
곰들={nm:f for _,nm,_,f in E_.땅샘플}; 곰들.update({s[1]:s[3] for s in C.샘플}); A={**json.load(open(H+'/../49-0/자리.json',encoding='utf8')),**json.load(open(H+'/자리.json',encoding='utf8'))}; W0,H0=480,330
W_=lambda B,b,p,yaw=0,sc=1.,dy=0:B.extend(b.world(p[0],p[1]+dy,p[2],yaw,sc)); 색={'눈송이':'f4fbff','꽃잎':'ff9a6a','새싹':'9be070','물방울':'7cc7ea','반딧불':'d8f07a','반짝':'ffe08a'}; 더미={'leaf':Q.낙엽더미,'lily':Q.연잎더미,'weed':Q.해초더미,'sandp':lambda k:Q.흙더미(k,'e0c88f','c9ac70'),'snowp':lambda k:Q.흙더미(k,'f4f8fc','d3e0ec'),'ashp':lambda k:Q.흙더미(k,'55504c','3b3836')}; 북={'shroom':Q.북버섯,'chime':Q.울림돌,'pot':Q.솥}
def 소품들(s):
    t=s['퍼즐']; B=[]; b=s['곰자리']; f=곰들[s['곰']]; F=[b]
    if t=='꽃': W_(B,P.반짝(색[s['꽃'][0][3]],int(s['꽃'][0][3]=='물방울')),s['꽃'][0],20,.75,1.); F=[s['꽃'][0]]
    elif t=='졸졸': W_(B,f(포즈='서'),s['길'][0],40); F=[s['길'][0]]
    elif t=='짚단': c=s['가운데']; [B.extend(prop(('b','hay_block',int(c[0]//1)+2*j,int(c[1]),int(c[2]//1),1,0))) for j in(-1,0,1)]; W_(B,f(포즈='서'),b,b[3]); F=[c,b]
    elif t=='고리': W_(B,P.그루터기(),s['그루터기']); W_(B,P.고리('fbfaf6'),s['고리'][0],s['고리'][0][3],1.5,1.35); F=[s['그루터기'],s['고리'][0]]
    elif t=='풍덩': W_(B,P.고리('9fd6ea',물=1,두=2.6),s['고리'],0,1.25,.12); F=[s['고리'],s['발판']]
    elif t=='찌': W_(B,Q.찌(),s['찌'],0,1.7,-.05); W_(B,f(포즈='앉'),b,b[3]); F=[s['찌'],b]
    elif t=='다른하나': [W_(B,더미[s['모형']](j),p,p[3]) for j,p in enumerate(s['더미'])]; F=s['더미']
    elif t=='맞춤': [W_(B,Q.반고리('ffd66a',16,g),p,p[3],p[4]) for p,g in zip(s['조각'],(1,-1))]; F=[s['조각'][0]]
    elif t=='등불': [W_(B,P.등(j<1),p,0,1.5) for j,p in enumerate(s['등'])]; F=s['등'][:2]
    elif t=='따라': [W_(B,북[s['모형']](j),p,0,1.25) for j,p in enumerate(s['북'])]; F=s['북']
    elif t=='무늬':
        for key in('본','판'):
            for j in range(9): q=s[key]; B+=prop(('b','orange_wool' if '010111010'[j]=='1' and key=='본' else s.get('색','light_blue_wool'),q[0]+(j%3-1)*.6-.28,q[1]+.02,q[2]+(j//3-1)*.6-.28,(.56,.07,.56),0))
        F=[s['본'],s['판']]
    elif t=='도토리': y=s['밭'][4]; W_(B,P.도토리(),(s['시작'][0],y,s['시작'][1]),0,1.,.4); W_(B,P.구멍(),(s['구멍'][0],y,s['구멍'][1])); F=[(s['시작'][0],y,s['시작'][1]),(s['구멍'][0],y,s['구멍'][1])]
    elif t=='돌': W_(B,Q.탑(),s['가운데'],0,1.5); W_(B,Q.꼭대기돌(),s['돌'],20,1.5); F=[s['가운데'],s['돌']]
    else: W_(B,f(포즈='숨'),b,b[3])
    return B,[np.array(p[:3],float) for p in F]
def one(n):
    s=A[n]; B,F=소품들(s); t=s['퍼즐']; v0=np.array(s['서는자리'] if t=='맞춤' else s['보기'],float); L=F+[v0]; M=30; lo=np.min(L,0)-M; hi=np.max(L,0)+M; X0,X1,Z0,Z1=max(0,int(lo[0])),min(5999,int(hi[0])),max(0,int(lo[2])),min(5999,int(hi[2])); Y0=max(-64,int(lo[1])+2); O=(X0,Y0,Z0); V=rdw(X0,X1,Z0,Z1,Y0,min(318,int(hi[1])+8)).copy(); bio=바이옴판(O,V.shape)
    K=lambda p:(int(math.floor(p[1]))-Y0,int(math.floor(p[2]))-Z0,int(math.floor(p[0]))-X0); 안=lambda k:all(0<=a<b for a,b in zip(k,V.shape)); 풀=lambda p:(lambda k:안(k) and TT['plant'][V[k]] and not TT['air'][V[k]])(K(p)); 막=lambda p:(lambda k:안(k) and not(TT['air'][V[k]] or TT['plant'][V[k]]))(K(p))
    공=[i for i in np.unique(V) if TT['air'][i]][0]
    for x,y,z,_ in json.load(open(H+'/본/걷을풀.json',encoding='utf8')).get(n,[]): 
        k=(y-Y0,z-Z0,x-X0)
        if 안(k): V[k]=공
    C_=np.mean(F,0)+(0,.5,0); 높=.5 if t!='꽃' else 1.
    def 점수(E):
        보=sum(0 if any(막(E+(f+(0,높,0)-E)*u) for u in np.linspace(.03,.92,24)) else 1-.1*min(6,sum(풀(E+(f+(0,높,0)-E)*u) for u in np.linspace(.03,.92,24))) for f in F)/len(F); r=math.hypot(E[0]-C_[0],E[2]-C_[2]); w=(C_-E)/np.linalg.norm(C_-E); an=max(math.degrees(math.acos(min(1,(f+(0,.5,0)-E)@w/np.linalg.norm(f+(0,.5,0)-E)))) for f in F); return 보-.025*abs(r-5.5)-.015*max(0,an-27)-.25*(풀(E)+풀(E-(0,1,0))),보
    if t=='맞춤': E=v0+(0,1.62,0); 보=점수(E)[1]
    else:
        best=(점수(v0+(0,1.62,0)),v0+(0,1.62,0)) if math.hypot(*(v0-C_)[[0,2]])>2.5 else ((-9,0),v0)
        for a in np.arange(0,360,20):
            for r in(4,5.5,7.5,10):
                x,z=math.floor(C_[0]+math.cos(math.radians(a))*r)+.5,math.floor(C_[2]+math.sin(math.radians(a))*r)+.5
                for dy in range(3,-5,-1):
                    y=math.floor(C_[1])+dy
                    if 막((x,y-.5,z)) and not 막((x,y+.5,z)) and not 막((x,y+1.5,z)):
                        if 'leaves' not in str(N.io.REG.names[V[K((x,y-.5,z))]]): e=np.array((x,y+1.62,z)); q=점수(e); best=max(best,(q,e),key=lambda a:a[0][0])
                        break
        (_,보),E=best
    w=(C_-E)/np.linalg.norm(C_-E); an=max(math.degrees(math.acos(min(1,(f+(0,.5,0)-E)@w/np.linalg.norm(f+(0,.5,0)-E)))) for f in F); fv=40 if t=='맞춤' else min(82,max(44,2*an+20)); c=C_ if t!='맞춤' else F[0]
    I=그림(V,O,tuple(E-(.5,0,.5)),tuple(c-(.5,0,.5)),fv,(W0,H0),2,bio,sun=(-.45,.62,.6),몸=B).convert('RGB'); ImageDraw.Draw(I).text((8,5),f"{n} {s['퍼즐']} · {s['곰']}",font=ImageFont.truetype('malgunbd.ttf',17),fill=(255,255,255),stroke_width=3,stroke_fill=(20,20,20)); I.save(f'{out}/{int(n):03d}.jpg',quality=86); return n,round(float(보),2)
if __name__=='__main__':
    import time; t0=time.time(); os.makedirs(out,exist_ok=True); a=sys.argv[2:]; ks=[n for n in A if int(n)>56]
    if a and '/' in a[0]: k,m=map(int,a[0].split('/')); ks=ks[k::m]
    elif a: ks=a
    '--없는것' in sys.argv and ks.__setitem__(slice(None),[n for n in A if int(n)>56 and not os.path.exists(f'{out}/{int(n):03d}.jpg')])
    with Pool(4) as p: R=list(p.imap_unordered(one,ks,1))
    print(len(R),round(time.time()-t0),'초','잘 안 보임',sorted((b,n) for n,b in R if b<.6))
