"""자리.py → 자리.json: y를 정본 땅에서 읽어 채우고, 설 수 있는지·걸어 닿는지·평평한지 모두 검사(읽기만)"""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H+'/../37-1'); sys.path[:0]=[H]
from 읽기 import *; from 자리 import 자리; import json; from multiprocessing import Pool; import scipy.ndimage as ND
def 하나(a):
    i,s=a; s=dict(s); out=[]; E=[]
    if s['퍼즐']=='꽃' and s['꽃']=='물길': x0,x1,z0,z1=s['둘레']
    else:
        pts=[p for k in('곰자리','보기','돌','그루터기','가운데','받는곳','물건','본','판') if k in s for p in[s[k]]]+[p for k in('길','등','꽃') for p in s.get(k,[])]+(s['고리'] if s['퍼즐']=='고리' else [s['고리']] if '고리' in s else [])+([(s['밭'][0],0,s['밭'][2]),(s['밭'][1],0,s['밭'][3])] if '밭' in s else [])
        x0,x1,z0,z1=int(min(p[0] for p in pts))-14,int(max(p[0] for p in pts))+15,int(min(p[2] for p in pts))-14,int(max(p[2] for p in pts))+15
    e=45 if '등' in s else 10; G=땅(x0-e,x1+e,z0-e,z1+e,60,150); ox,oy,oz=G.o
    def Y(p,n,need=True):
        x,y,z=p[:3]; c=[int(k+oy) for k in np.where(G.W[:,int(math.floor(z))-oz,int(math.floor(x))-ox]&G.fre[:,int(math.floor(z))-oz,int(math.floor(x))-ox])[0]]; q=G.V[:,int(math.floor(z))-oz,int(math.floor(x))-ox]
        if not c: E.append((n,p,'설 수 없음',[(k+oy,G.nm[b]) for k,b in enumerate(q) if G.nm[b] not in('air','cave_air')][-4:])); return p
        if y is None: y=max(c)
        elif y not in c: E.append((n,p,'높이 다름',c))
        k=y-oy; 
        if not(G.fre[k,int(math.floor(z))-oz,int(math.floor(x))-ox] and G.fre[k+1,int(math.floor(z))-oz,int(math.floor(x))-ox]): E.append((n,p,'머리 막힘'))
        return (x,y,z,*p[3:])
    if s['퍼즐']=='꽃' and s['꽃']=='물길':   # 밀밭 물길 가: 물 옆에 서는 칸을 9~14칸씩 내려가며 이음
        wat=G.nm[G.V]=='water'; near=np.zeros_like(wat); d=ND.binary_dilation(wat,np.ones((3,3,3))); near=d|np.roll(d,1,0); print('밀밭 물',int(wat.sum()),'걷는 칸',int(G.W.sum())); C=np.argwhere(G.W&G.fre&near); C=[c for c in C if x0<=c[2]+ox<=x1 and z0<=c[1]+oz<=z1 and G.fre[c[0]+1,c[1],c[2]]]; best=None; rng=np.random.default_rng(3); C=np.array(C)
        for _ in range(400):
            P=[C[rng.integers(len(C))]]
            while len(P)<5:
                q=C[[8<=np.hypot(*(c[1:]-P[-1][1:]))<=15 and 0<=P[-1][0]-c[0]<=4 and all(np.hypot(*(c[1:]-p[1:]))>=7 for p in P) for c in C]]
                if not len(q): break
                P.append(q[rng.integers(len(q))])
            if len(P)==5: best=P; break
        s['꽃']=[(float(p[2]+ox)+.5,int(p[0]+oy),float(p[1]+oz)+.5,'물방울') for p in best]; l=best[-1]; q=[c for c in C if 1.8<np.hypot(*(c[1:]-l[1:]))<4 and c[0]==l[0]] or [l]; c=q[0]; a_=math.degrees(math.atan2(-(l[2]-c[2]),l[1]-c[1])); s['곰자리']=(float(c[2]+ox)+.5,int(c[0]+oy),float(c[1]+oz)+.5,round(a_)); f0=best[0]; q=[c for c in np.argwhere(G.W&G.fre) if 2.5<np.hypot(*(c[1:]-f0[1:]))<5 and abs(c[0]-f0[0])<=1 and G.fre[c[0]+1,c[1],c[2]]]; c=q[0]; s['보기']=(float(c[2]+ox)+.5,int(c[0]+oy),float(c[1]+oz)+.5)
    for k in('곰자리','보기','돌','그루터기','가운데','받는곳','물건','본','판'):
        if k in s: s[k]=Y(s[k],k)
    for k in('길','등','꽃'):
        if k in s: s[k]=[Y(p,k) for p in s[k]]
    if s['퍼즐']=='고리':
        s['고리']=[Y(p,'고리') for p in s['고리']]; P=[s['그루터기'],*s['고리']]   # 고리는 달려오는 쪽을 봄
        s['고리']=[(*b[:3],round(math.degrees(math.atan2(-(b[0]-a[0]),b[2]-a[2])))) for a,b in zip(P,P[1:])]
        for a,b in zip(P,P[1:]):   # 사이 길이 트였나
            for t in np.linspace(0,1,30): x,z=a[0]+(b[0]-a[0])*t,a[2]+(b[2]-a[2])*t; Y((x,None,z),'고리 사이')
        for p in s['고리']:
            for dy in(1,2): 
                if not G.fre[p[1]-oy+dy,int(p[2])-oz-1:int(p[2])-oz+2,int(p[0])-ox-1:int(p[0])-ox+2].all(): E.append(('고리 둘레 막힘',p,dy))
    if s['퍼즐']=='풍덩':
        x,_,z=s['고리']; q=[G.nm[b] for b in G.V[85-oy:94-oy,int(z)-oz,int(x)-ox]]; out.append(('물',q))
        if q[4]!='water' or q[5]!='air': E.append(('물 자리',q))
    if s['퍼즐']=='도토리':
        a0,a1,b0,b1,y=s['밭']
        for x in range(int(a0),int(np.ceil(a1))):
            for z in range(int(b0),int(np.ceil(b1))):
                if not(G.W[y-oy,z-oz,x-ox] and G.fre[y-oy,z-oz,x-ox]): E.append(('밭',x,z,G.nm[G.V[y-oy,z-oz,x-ox]]))
    if s['퍼즐']=='돌':
        for k in range(8): x,z=s['가운데'][0]+2.35*math.cos(k*math.pi/4),s['가운데'][2]+2.35*math.sin(k*math.pi/4); Y((x,s['가운데'][1],z),'원')
    if s['퍼즐']=='짚단':
        for dx in(-2.5,-2,0,2,2.5):
            for dz in(-1.1,0,1.1,2): x,y,z=s['가운데']; Y((x+dx,y,z+dz),'짚단 자리')
    if s['퍼즐']=='무늬':
        for k in('본','판'):
            for u in(-1,0,1):
                for v in(-1,0,1): x,y,z=s[k]; Y((x+u*.6,y,z+v*.6),k+' 칸')
    if s['퍼즐']=='졸졸':
        for a,b in zip(s['길'],s['길'][1:]):
            for t in np.linspace(0,1,25): Y((a[0]+(b[0]-a[0])*t,None,a[2]+(b[2]-a[2])*t),'길 사이')
    return i,s,out,E
if __name__=='__main__':
    with Pool(6) as p: R=p.map(하나,자리.items(),chunksize=1)
    n=0
    for i,s,o,E in R: print(i,s['곰'],s['퍼즐'],s['곳'],'곰',s['곰자리'],'보기',s['보기'],*o); n+=len(E); [print('   ★',e) for e in E[:5]]
    fix=lambda v:[fix(q) for q in v] if isinstance(v,(list,tuple)) else v
    json.dump({i:{k:fix(v) for k,v in s.items()} for i,s,_,_ in R},open(H+'/자리.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=0); print('걸린 것',n)
