"""곳마다 두 장: 찾아왔을 때 보이는 모습 / 풀고 나온 곰. python 그림.py <폴더> [번호…] (읽기만)"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); out=sys.argv[1]=os.path.abspath(sys.argv[1]); sys.path[:0]=[H,H+'/../40-1',H+'/../43-0',H+'/../40-0',H+'/../37-1',H+'/../44-0']; os.chdir(H+'/../37-1'); import json,math
from multiprocessing import Pool; import 눈그림 as N; from 눈그림 import 그림,바이옴판; from 사람그림 import rdw,prop,Image,ImageDraw,ImageFont; import 소품 as P, 곰돌이 as C, 땅곰 as E; from 몸 import Body,mix; import numpy as np
곰들={nm:f for _,nm,_,f in E.땅샘플}; 곰들.update({s[1]:s[3] for s in C.샘플}); A_=json.load(open(H+'/본/자리.json',encoding='utf8')); W0,H0=640,420
def 반고리(c,r,쪽,두=.9):   # 반쪽 고리(가운데가 0, 단위 1/16칸)
    b=Body(51); n=9
    for i in range(n): a=math.pi*((i+.5)/n-.5)+(0 if 쪽>0 else math.pi); L=math.pi*r/n+r*.04; k=r*.2*두; b.box((math.cos(a)*r,math.sin(a)*r,0),(k,L,k),c if i%2 else mix(c,1.12),'빛',(0,0,math.degrees(a)))
    return b
def 찌():
    b=Body(52); b.box((0,1.2,0),(3.2,3,3.2),'f4f0e6','나무'); b.box((0,3.6,0),(3.2,2.2,3.2),'d8453a','나무'); b.box((0,6,0),(1,3.4,1),'d8453a','나무'); b.box((0,.35,0),(7,.4,7),'bfe3f2','빛'); return b
def 낙엽더미(k):
    b=Body(60+k); c=('c8642a','b5502a','d98a34','a8452a','c8742c')[k%5]; b.box((0,1.8,0),(15,3.6,13),c,'털'); b.box((0,4.2,0),(10,2.4,9),mix(c,1.1),'털'); b.box((.8,5.8,-.3),(5.4,1.4,5),mix(c,1.2),'털'); rng=np.random.default_rng(k)
    for _ in range(14): a=rng.random()*6.28; q=rng.random()*7+1.5; b.box((math.cos(a)*q,max(.4,5.6-q*.62),math.sin(a)*q),(3,.5,2.2),('e8a33a','d9582a','f0c04a')[rng.integers(3)],'',(rng.integers(-25,25),int(rng.integers(0,180)),0))
    return b
def 북버섯(k):
    b=Body(70+k); c=('d8453a','e8a33a','7a5fb0','3f8fb0')[k]; b.box((0,2.6+k*.5,0),(3.4,5.2+k,3.4),'efe6d4','나무'); y=5.6+k; b.box((0,y,0),(12-k,2.6,12-k),c,'털'); b.box((0,y+1.9,0),(8.6-k,1.8,8.6-k),mix(c,1.1),'털'); [b.box((x,y+.4,z),(2,1.6,2),'fbf6ea','털') for x,z in((5.4-k/2,2),(-5.2+k/2,-2.4),(1.6,5.4-k/2))]; return b
def 울림돌(k):
    b=Body(80+k); c=('c8742c','b5502a','d9a04a','8f4a34')[k]; h=7+k*2.4; b.box((0,h/2,0),(8.4,h,7.4),c,'돌',(0,k*23,0)); b.box((0,h+.6,0),(6,1.4,5.4),mix(c,1.15),'돌',(0,k*23,0)); b.box((0,h*.55,0),(9,1.6,8),'5fb0a8','쇠',(0,k*23,0)); return b
def 솥(k):
    b=Body(90+k); c=('5a5652','b5623a','7f8a90','c89a5a')[k]; b.box((0,4,0),(9.6,7,9.6),c,'쇠' if k%2==0 else '돌'); b.box((0,7.9,0),(11-k*.6,1.2,11-k*.6),mix(c,1.2),'쇠' if k%2==0 else '돌'); b.box((0,8.3,0),(7,.8,7),mix(c,.45)); b.box((0,4,0),(10.6,1.4,10.6),mix(c,.8)); return b
def 탑(다):
    b=Body(95); [b.box((0,y,0),(w,h,w*.9),c,'돌',(0,a,0)) for y,w,h,c,a in((2.6,15,5.2,'85877e',8),(7.2,11.6,4.2,'99958c',-22),(11,8.6,3.6,'8f8d86',31))]; 다 and b.box((0,14.2,0),(5.8,3.2,5.2),'a8a59b','돌',(0,-12,0)); return b
W_=lambda B,b,p,yaw=0,sc=1.,dy=0:B.extend(b.world(p[0]+.5,p[1]+dy,p[2]+.5,yaw,sc))
빛색={5:'f4fbff',11:'d8f07a',21:'ff9a6a',27:'7cc7ea',34:'9be070'}
def 소품들(d,푼):
    t=d['퍼즐']; B=[]; n=d['번호']; foc=[]; b=d['곰자리']
    if t=='꽃' and not 푼:
        for i,p in enumerate(d['점']): W_(B,P.반짝(빛색[n],1 if n==27 else 0),p,20,.8 if i==0 else .6,1.)
        foc=d['점'][:2]
    if t=='졸졸' and not 푼: foc=[d['길'][0]]
    if t=='짚단': c=d['가운데']; [B.extend(prop(('b','hay_block',c[0]+2*j,c[1],c[2],1,0))) for j in(-1,0,1)]; foc=[c]
    if t=='고리':
        W_(B,P.그루터기(),d['그루터기']); 푼 or [W_(B,P.고리('fbfaf6'),p,p[3],1.5,1.35) for p in d['고리']]; foc=d['고리'][:2]
    if t=='풍덩' and not 푼: W_(B,P.고리('9fd6ea',물=1,두=2.6),d['고리'],0,1.25,.05); foc=[d['고리'],d['발판']]
    if t=='찌' and not 푼: W_(B,찌(),d['찌'],0,1.7,-.1 if n==7 else -.12); foc=[d['찌'],b]
    if t=='다른하나' and not 푼:
        for k,p in enumerate(d['가짜']):
            if p[0]==b[0] and p[2]==b[2]: continue
            if n==10: W_(B,낙엽더미(k),p,k*50)
        foc=d['가짜'] if n==10 else [b]+sorted((p for p in d['가짜'] if p!=b[:3]),key=lambda p:math.dist(p,b[:3]))[:2]
    if t=='맞춤':
        a=np.array(d['서는자리'],float)+(.5,1.62,.5); f=np.array(d['먼조각'],float)+(.5,1.3 if n==30 else 1.75,.5); u=(f-a)/np.linalg.norm(f-a); D2=np.linalg.norm(f-a); D1=np.linalg.norm(np.array(d['문'],float)[[0,2]]+.5-a[[0,2]]); q=a+u*D1; yaw=math.degrees(math.atan2(-(a[0]-f[0]),a[2]-f[2])); R1=.72 if n==30 else .85
        푼 or [B.extend(반고리('ffd66a',16,s).world(*p,-yaw if 0 else yaw,r)) for p,s,r in((q,1,R1),(f,-1,R1*D2/D1))]; foc=[q-.5]
    if t=='등불': [W_(B,P.등(푼 or k<1),p,0,1.3) for k,p in enumerate(d['등'])]; foc=d['등'][:2]
    if t=='따라': [W_(B,(북버섯 if n==17 else 울림돌 if n==20 else 솥)(k),p,0,1.25) for k,p in enumerate(d['북'])]; foc=d['북']
    if t=='무늬':
        for key in('본','판'):
            for j in range(9): q=d[key]; B+=prop(('b','orange_wool' if '010111010'[j]=='1' and(key=='본' or 푼) else 'cyan_wool' if n==19 else 'light_blue_wool',q[0]+.5+(j%3-1)*.6-.28,q[1]+.02,q[2]+.5+(j//3-1)*.6-.28,(.56,.07,.56),0))
        foc=[d['본'],d['판'],b]
    if t=='도토리': 푼 or W_(B,P.도토리(),d['시작'],0,1.,.4); W_(B,P.구멍(),d['구멍']); foc=[d['시작'],d['구멍']]
    if t=='돌': W_(B,탑(푼),d['가운데'],0,1.5); 푼 or W_(B,P.돌(2),d['돌'],20); foc=[d['가운데'],d['돌']]
    if t in('톡','살금'): foc=[b]
    return B,foc
숨는={'톡','살금','다른하나'}
def 시작곰(d): t=d['퍼즐']; return '숨' if t in 숨는 else '앉' if t=='찌' else '서' if t=='졸졸' else None
보기다시={5,7,10,11,21,23,29,33,34,36}; 멀리={36:(8,24,22),7:(1.6,3.4,2.2),23:(3,8,5)}   # 거리 범위와 알맞은 거리
def one(n):
    d=A_[str(n)]; x,y,z,yaw=d['곰자리']; v=d['보기']; L=[p[:3] for k in d if k not in('깊이','물') for p in([d[k]] if isinstance(d[k],list) and len(d[k])>=3 and not isinstance(d[k][0],(list,str)) else d[k] if isinstance(d[k],list) and d[k] and isinstance(d[k][0],list) else [])]
    M=34; lo=np.min(L,0)-M; hi=np.max(L,0)+M; X0,X1,Z0,Z1=int(lo[0]),int(hi[0]),int(lo[2]),int(hi[2]); O=(X0,-64,Z0); V=rdw(X0,X1,Z0,Z1,-64,int(hi[1])+10); bio=바이옴판(O,V.shape); out_=[]; f=곰들[d['곰']]
    from 공용 import TT; V=V.copy(); B,foc=소품들(d,False); s=시작곰(d); 공기=[i for i in np.unique(V) if TT['air'][i]][0]; 걷음=set(); 몸체=[(x,y,z)]
    for k_ in d:
        if k_ in('깊이','물','보기','서는자리','길','고리','먼조각','문'): continue
        q_=d[k_]; 몸체+=[p[:3] for p in([q_] if isinstance(q_,list) and len(q_)>=3 and isinstance(q_[0],(int,float)) else q_ if isinstance(q_,list) and q_ and isinstance(q_[0],list) else [])]
    넓=0 if d['퍼즐'] in('톡','살금') else 1
    for p in 몸체:
        for dx in range(-넓,넓+1):
            for dz in range(-넓,넓+1):
                for dy in(-1,0,1,2):
                    i_=(int(p[1])+dy+64,int(p[2])+dz-Z0,int(p[0])+dx-X0)
                    if 0<=i_[1]<V.shape[1] and 0<=i_[2]<V.shape[2] and TT['plant'][V[i_]] and not TT['air'][V[i_]]: V[i_]=공기; 걷음.add(i_)
    풀=lambda p:(lambda k:TT['plant'][V[k]] and not TT['air'][V[k]])((int(math.floor(p[1]))+64,int(math.floor(p[2]))-Z0,int(math.floor(p[0]))-X0)); 막=lambda p:(lambda k:not(TT['air'][V[k]] or TT['plant'][V[k]]))((int(math.floor(p[1]))+64,int(math.floor(p[2]))-Z0,int(math.floor(p[0]))-X0))
    if n in 보기다시:
        F_=[np.array(p[:3],float)+(.5,h,.5) for p in(foc[:1] if n in(7,23,36) else foc) for h in((.1,.3) if n in(7,23,36) else (.25,.6) if d['퍼즐']!='꽃' else (1.2,1.5))]; 가까,멀,좋=멀리.get(n,(3.2,10,5.5)); 폭=int(멀); C_=np.mean(F_,0); bv=None
        for vx in range(int(C_[0])-폭,int(C_[0])+폭+1,1+(폭>12)):
            for vz in range(int(C_[2])-폭,int(C_[2])+폭+1,1+(폭>12)):
                for vy in range(int(C_[1])-3,int(C_[1])+5):
                    E_=np.array((vx+.5,vy+1.62,vz+.5)); r_=math.hypot(E_[0]-C_[0],E_[2]-C_[2])
                    if not 가까<r_<멀 or 막((vx+.5,vy+.5,vz+.5)) or 막((vx+.5,vy+1.5,vz+.5)) or not 막((vx+.5,vy-.5,vz+.5)) or (n!=10 and ('leaves' in str(N.io.REG.names[V[vy+63,vz-Z0,vx-X0]]) or vy>C_[1]+2.5)) or (n==29 and min(math.hypot(E_[0]-f_[0],E_[2]-f_[2]) for f_ in F_)<2.6): continue
                    보=0
                    for f_ in F_:
                        T_=[E_+(f_-E_)*u for u in np.linspace(.03,.93,26)]; 보+=(0 if any(막(t) for t in T_) else 1-.12*min(6,sum(풀(t) for t in T_)))
                    w0=(C_-E_)/np.linalg.norm(C_-E_); an_=max(math.degrees(math.acos(min(1,(f_-E_)@w0/np.linalg.norm(f_-E_)))) for f_ in F_); sc=보/len(F_)-.03*abs(r_-좋)-.02*max(0,an_-26)-.25*(풀(E_)+풀(E_-(0,1,0)))+.03*(E_[1]-C_[1])
                    if bv is None or sc>bv[0]: bv=(sc,(vx,vy,vz),round(보/len(F_),2))
        v=(4342,33,865) if n==7 else bv[1]; print(f'[{n} 보기 {v} 보임 {bv[2]}]',end=' ',flush=True)
    if s: p=d['길'][0] if d['퍼즐']=='졸졸' else (x,y,z); W_(B,f(포즈=s),p,yaw if d['퍼즐']!='졸졸' else 40)
    c=np.mean([np.array(p[:3],float) for p in foc],0)+(.5,-.9 if n==7 else .7,.5); e=np.array(v,float)+(.5,1.62,.5); D=np.linalg.norm(c-e); u0=(c-e)/D; an=max(math.degrees(math.acos(min(1,((w:=np.array(p[:3],float)+(.5,.7,.5)-e)@u0)/np.linalg.norm(w)))) for p in foc); fv=38 if d['퍼즐']=='맞춤' else 92 if n==36 else min(80,max(44,2*an+18)); G=lambda e,c,fv,B:그림(V,O,tuple(e-(.5,0,.5)),tuple(c-(.5,0,.5)),fv,(W0,H0),2,bio,sun=(-.45,.62,.6),몸=B); out_.append(G(e,c,fv,B))
    B,_=소품들(d,True); best=None; from 공용 import TT; 풀벌=lambda m,q:.3*sum(풀(m+(q-m)*u) for u in np.linspace(.3,1.05,9)); so=lambda p:(lambda k:0<=k[0]<V.shape[0] and not(TT['air'][V[k]] or TT['plant'][V[k]]))((int(math.floor(p[1]))+64,int(math.floor(p[2]))-Z0,int(math.floor(p[0]))-X0))
    for a in range(0,360,12):
        t=math.radians(a); q=np.array((x+.5+math.sin(t)*4.6,y+1.95,z+.5+math.cos(t)*4.6)); m=np.array((x+.5,y+.8,z+.5)); clear=sum(not so(k_+(q-k_)*u) for k_ in(m,m-(0,.55,0),m+(.4*math.cos(t),-.4,-.4*math.sin(t)),m-(.4*math.cos(t),.4,-.4*math.sin(t))) for u in np.linspace(.12,1.1,18))*.5; w=np.array(v,float)+.5-m; k=clear-.9*(1-((q-m)@w)/np.linalg.norm(q-m)/max(1,np.linalg.norm(w)))-(1.2 if 110<a<250 else 0)-풀벌(m,q)
        if best is None or k>best[0]: best=(k,q,m)
    _,q,m=best; yw=math.degrees(math.atan2(-(q[0]-m[0]),q[2]-m[2])); W_(B,f(포즈='서'),(x,y,z),yw-14); out_.append(G(q,m,58,B))
    F=ImageFont.truetype('malgunbd.ttf',20); I=Image.new('RGB',(W0*2+6,H0),(255,255,255)); [(ImageDraw.Draw(i).text((10,6),t,font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(20,20,20)),I.paste(i,(j*(W0+6),0))) for j,(i,t) in enumerate(zip(out_,('찾아왔을 때','풀고 나면')))]; I.save(f"{out}/{n:02d}_{d['이름'].replace(' ','')}.jpg",quality=89); return f'{n}(풀 {len(걷음)})'
if __name__=='__main__':
    os.makedirs(out,exist_ok=True); ks=[int(a) for a in sys.argv[2:]] or [int(k) for k in A_]
    with Pool(5) as p:
        for n in p.imap_unordered(one,ks,1): print(n,end=' ',flush=True)
