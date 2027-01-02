"""될것 → 퍼즐·곰 짝짓기(이웃끼리 안 겹치게, 땅에 어울리게, 고르게) → 자리.json(57번부터). python 짓기.py <모두 몇 마리>"""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H0,H0+'/../49-0']
from 자리만들기 import *; from 말 import 말 as 대사; import collections; H=H0; 모두=int(sys.argv[1]); from 있는것 import 있는
A=json.load(open(H+'/본/될것_0.json',encoding='utf8')); 닻들=json.load(open(H+'/본/닻.json',encoding='utf8')); G0=[(v['곰자리'],v['퍼즐'],v['곰']) for v in 있는().values()]; S_=json.load(open(H+'/../43-0/본/끌림_있는것.json',encoding='utf8')); 뺄=set(json.load(open(H+'/본/뺄것.json',encoding='utf8'))) if os.path.exists(H+'/본/뺄것.json') else set()   # "닻번호:퍼즐"
땅곰들=('눈뭉치곰','잿불곰','모래곰','항아리곰','낙엽곰','버섯곰','연잎곰','바람개비곰','소라곰','꽃잎곰','톱니곰','홀씨곰')
어울림={'드르렁들판':'홀씨곰 밀짚곰 보따리곰 뭉게곰 도토리곰 우비곰 항아리곰 꽃잎곰 헝겊곰 찹쌀곰','화끈화끈마운틴':'잿불곰 톱니곰 조약곰 찹쌀곰 등불곰 항아리곰 소라곰','꾸벅나른숲':'버섯곰 꾸벅곰 도토리곰 등불곰 헝겊곰 조약곰','바스락노을숲':'낙엽곰 도토리곰 보따리곰 헝겊곰 꾸벅곰 버섯곰','겨울잠설원':'눈뭉치곰 찹쌀곰 조약곰 뭉게곰 등불곰','둥실구름고원':'바람개비곰 뭉게곰 홀씨곰 보따리곰','텁터비사막':'모래곰 항아리곰 보따리곰 헝겊곰 톱니곰 밀짚곰 우비곰','쌍둥이 산':'조약곰 바람개비곰','그믐달 늪지대':'연잎곰 우비곰 등불곰 버섯곰 꾸벅곰','녹슨파도섬':'톱니곰 소라곰','참방대는물가':'소라곰 우비곰 뭉게곰 꽃잎곰','울긋불긋협곡':'톱니곰 조약곰','살랑꽃 화원':'꽃잎곰 밀짚곰 홀씨곰'}; 어울림={k:v.split() for k,v in 어울림.items()}
변장곰={'드르렁들판':'홀씨곰 항아리곰 조약곰 꽃잎곰','화끈화끈마운틴':'잿불곰 조약곰 항아리곰','꾸벅나른숲':'버섯곰 조약곰','바스락노을숲':'낙엽곰 버섯곰','겨울잠설원':'눈뭉치곰','둥실구름고원':'바람개비곰 홀씨곰 조약곰','텁터비사막':'모래곰 항아리곰','쌍둥이 산':'조약곰','그믐달 늪지대':'버섯곰 조약곰 연잎곰','녹슨파도섬':'톱니곰','참방대는물가':'소라곰 꽃잎곰','울긋불긋협곡':'톱니곰 조약곰','살랑꽃 화원':'꽃잎곰 홀씨곰'}; 변장곰={k:v.split() for k,v in 변장곰.items()}
풀땅={'드르렁들판','꾸벅나른숲','바스락노을숲','그믐달 늪지대','참방대는물가','살랑꽃 화원'}
import glob; 글자=''.join(open(f,encoding='utf8',errors='ignore').read() for f in glob.glob(H+'/../39-0/*.json')+glob.glob(H+'/../37-1/*자리*.json')); 사람=np.array([(float(a),float(c)) for a,b,c in re.findall(r'\[\s*(-?\d+\.?\d*),\s*(-?\d+\.?\d*),\s*(-?\d+\.?\d*)',글자) if 0<float(a)<6000 and 0<float(c)<6000])
def 사람곁(q): L=[q['곰자리'],q['보기']]+[p for k in('점','길','등','북','더미','고리') for p in(q.get(k) or []) if isinstance(p,list)]; return min(np.hypot(사람[:,0]-p[0],사람[:,1]-p[2]).min() for p in L)<32   # 우리 사람 둘레는 비움
_bi=np.load(H+'/../44-0/본/_바이옴칸.npy',mmap_mode='r'); _bn=np.load(H+'/../44-0/본/_바이옴이름.npy')
def 바다(k): p=A[k]['될']['연잎']['더미'][0]; return p[1]<=-17 and A[k]['지역']!='그믐달 늪지대'
def 더미꼴(v):
    r=v['지역']; u=dict(v['둘']); 잎=sum(q for n,q in u.items() if 'leaves' in n); return {'텁터비사막':'sandp','겨울잠설원':'snowp','화끈화끈마운틴':'ashp' if 잎<400 else 'leaf'}.get(r,'leaf' if 잎>250 else None)
def 되나(k,v,p): return f'{k}:{p}' not in 뺄 and not 사람곁(v['될'][p]) and not(p=='짚단' and v['지역'] not in 풀땅) and not(p=='다른하나' and not 더미꼴(v)) and not(p=='따라' and False)
될={k:[p for p in v['될'] if 되나(k,v,p)] for k,v in A.items()}; 목표=dict(풍덩=14,찌=14,연잎=10,변장=15,살금=12,꽃=13,졸졸=11,고리=12,등불=11,짚단=9,무늬=11,도토리=11,돌=11,따라=12,맞춤=11,다른하나=11)
ks=[k for k in 될 if 될[k]]; P={k:(A[k]['x'],0,A[k]['z']) for k in ks}; D=lambda a,b:math.hypot(a[0]-b[0],a[2]-b[2])
while len(ks)>모두-len(G0):   # 남는 것은 이웃과 가장 가까운(지역 간격에 비해), 되는 퍼즐이 적은 자리부터 뺌
    드묾={'겨울잠설원':1.6,'둥실구름고원':1.6,'텁터비사막':1.4}; f=lambda k:min([D(P[k],P[o]) for o in ks if o!=k]+[D(P[k],g[0]) for g in G0])/드묾.get(A[k]['지역'],1)+8*min(8,len(될[k]))+.3*min(닻들[int(k)]['길'],200)+.3*min(닻들[int(k)]['볼것'],160)+(60 if A[k]['지역'] in('쌍둥이 산','녹슨파도섬','울긋불긋협곡','살랑꽃 화원') else 0); ks.remove(min(ks,key=f))
print('자리',len(ks),'모두',len(ks)+len(G0)); rng=np.random.default_rng(5); 이웃={k:[(o,D(P[k],P[o])) for o in ks if o!=k and D(P[k],P[o])<620] for k in ks}; 옛={k:[(g[1],g[2],D(P[k],g[0])) for g in G0 if D(P[k],g[0])<620] for k in ks}; 같=lambda a,b:a==b or {a,b}=={'변장','톡'} or {a,b}=={'다른하나','연잎'}
def 값(k,p): return sum((1-d/620)*3*같(p,고[o]) for o,d in 이웃[k])+sum((1-d/620)*3*같(p,q) for q,_,d in 옛[k])
고={k:될[k][int(rng.integers(len(될[k])))] for k in ks}; n=collections.Counter(고.values())
for 바퀴 in range(60):
    바뀜=0
    for k in rng.permutation(ks):
        a=고[k]; n[a]-=1; b=min(될[k],key=lambda p:값(k,p)+4*(n[p]+1)/목표[p]+.001*rng.random()); n[b]+=1; 고[k]=b; 바뀜+=a!=b
    if not 바뀜: break
곰수=collections.Counter(g[2] for g in G0); 새수=collections.Counter(); 곰_={}
def 후보(k): r=A[k]['지역']; p=고[k]; return 변장곰[r] if p=='변장' else (['소라곰','우비곰']+어울림[r] if 바다(k) else ['연잎곰','우비곰']) if p=='연잎' else 어울림[r]
for 바퀴 in range(30):
    for k in rng.permutation(ks):
        if k in 곰_: 새수[곰_[k]]-=1
        b=min(후보(k),key=lambda g:sum((1-d/620)*3*(곰_.get(o)==g) for o,d in 이웃[k])+sum((1-d/620)*3*(q==g) for _,q,d in 옛[k])+(9 if 새수[g]>=10 else 0)+.45*(새수[g]+.5*곰수[g])); 곰_[k]=b; 새수[b]+=1
바꿈=json.load(open(H+'/본/바꿈.json',encoding='utf8')) if os.path.exists(H+'/본/바꿈.json') else {}; [고.__setitem__(k,p) for k,p in 바꿈.items()]   # 살펴본 뒤 그 자리만 다른 퍼즐로(나머지 자리는 그대로)
print('퍼즐',n.most_common()); print('곰',len(새수),새수.most_common()); assert max(새수.values())<=10,새수.most_common(3)
print('이웃 같은 퍼즐',sum(같(고[k],고[min(이웃[k],key=lambda a:a[1])[0]]) for k in ks if 이웃[k]),'이웃 같은 곰',sum(곰_[k]==곰_[min(이웃[k],key=lambda a:a[1])[0]] for k in ks if 이웃[k]))
def 지을(k):
    v=A[k]; p=고[k]; q=v['될'][p]; s=dict(곰=곰_[k],퍼즐='다른하나' if p=='연잎' else p,닻=k,지역=v['지역'],곰자리=한(q['곰자리']),보기=한(q['보기'])); r=v['지역']; u=dict(v['둘']); 가까=min(S_,key=lambda a:math.hypot(a[0]-v['x'],a[1]-v['z'])); d=math.hypot(가까[0]-v['x'],가까[1]-v['z']); s['곳']=f"{r}, {가까[2]} 곁" if d<130 else r
    if p=='짚단': s['가운데']=한(q['가운데'])
    if p=='고리': s['그루터기']=한(q['그루터기']); s['고리']=[한(a) for a in q['고리']]; s['시간']=(q['시간']//20+1)*20
    if p=='풍덩': s['고리']=한(q['고리'])[:3]; s['발판']=한(q['발판'])
    if p=='꽃': w={'겨울잠설원':'눈송이','그믐달 늪지대':'반딧불','화끈화끈마운틴':'새싹','꾸벅나른숲':'반딧불','살랑꽃 화원':'꽃잎','드르렁들판':'꽃잎','바스락노을숲':'반짝','참방대는물가':'물방울'}.get(r,'반짝'); s['꽃']=[(*한(a)[:3],w) for a in q['점']]
    if p=='졸졸': s['길']=[한(a) for a in q['길']]
    if p=='찌': w=q['찌']; s['찌']=(w[0]+.5,w[1]-.11,w[2]+.5); s['키']=1.; s['앉는곳']=한(q['앉는곳'])
    if p in('다른하나','연잎'): s['더미']=[(*한(a)[:3],j*50) for j,a in enumerate(q['더미'])]; s['모형']=('weed' if 바다(k) else 'lily') if p=='연잎' else 더미꼴(v)
    # 겹쳐 보기: 눈·양탄자 위면 실제 눈높이로 다시 맞춤
    if p=='맞춤': a=한(q['서는자리']); N,F=q['조각']; e=np.array((a[0],a[1]+1.62,a[2])); d0=np.array(F[:3])-e; l=np.linalg.norm(d0); D1=np.linalg.norm(np.array(N[:3])-(q['서는자리'][0]+.5,q['서는자리'][1]+1.62,q['서는자리'][2]+.5)); N=[*map(float,e+d0/l*D1),0,N[4]]; F=[*F[:4],float(N[4]*l/D1)]; y=math.degrees(math.atan2(-(a[0]-F[0]),a[2]-F[2])); s['서는자리']=a; s['조각']=[(*c[:3],y,c[4]) for c in(N,F)]; s['보기']=s['곰자리'][:3]
    if p=='등불': s['등']=[한(a) for a in q['등']]; s['시간']=q['시간']
    if p=='따라':
        s['북']=[한(a) for a in q['북']]; t='shroom' if r in('꾸벅나른숲','그믐달 늪지대','바스락노을숲') else 'pot' if r in('드르렁들판','살랑꽃 화원','참방대는물가') else 'chime'; s['모형']=t; s['악기']=dict(shroom='xylophone',chime='chime',pot='cow_bell')[t]
    if p=='무늬': s['본']=한(q['본']); s['판']=한(q['판']); r in('텁터비사막','바스락노을숲','울긋불긋협곡') and s.update(색='cyan_wool')
    if p=='살금':   # 시험에서 걸어갈 세 자리의 실제 땅 높이
        b,w=s['곰자리'],s['보기']; d=math.hypot(w[0]-b[0],w[2]-b[2]); s['땅']=[]
        for t in(8,3.5,1.8):
            x,z=math.floor(b[0]+(w[0]-b[0])/d*t),math.floor(b[2]+(w[2]-b[2])/d*t); y0=math.floor(b[1]); V=rdw(x,x+1,z,z+1,y0-3,y0+5)[:,0,0]; 빈=[bool(TT['air'][c] or TT['plant'][c]) for c in V]; s['땅'].append(한((x,next(y0-3+j for j in(3,4,2,5,1) if 빈[j] and 빈[j+1] and not 빈[j-1]),z))[1])
    if p=='도토리': a,h=한(q['시작']),한(q['구멍']); s['시작']=(a[0],a[2]); s['구멍']=(h[0],h[2]); m=q['밭']; s['밭']=(float(m[0]),m[1],float(m[2]),m[3],m[4]); s['헛']=90 if m[1]-m[0]>m[3]-m[2] else 180   # 시험에서 밖으로 굴릴 쪽
    if p=='돌': s['가운데']=한(q['가운데']); s['돌']=한(q['돌']); s['꼴']='탑'
    return s
순=sorted(ks,key=lambda k:(list(어울림).index(A[k]['지역']),A[k]['z']//400,A[k]['x'])); cn=collections.Counter(); R={}
for i,k in enumerate(순,57): s=지을(k); s['첫'],s['또']=대사[s['곰']][cn[s['곰']]]; cn[s['곰']]+=1; R[i]=s
손=json.load(open(H+'/본/손질.json',encoding='utf8')) if os.path.exists(H+'/본/손질.json') else dict(자리={},말={})   # 살펴본 뒤 손질: 몇 번을 다른 닻으로(고원 위), 땅과 어긋난 말
if 손['자리']: A.update(json.load(open(H+'/본/될것_손질.json',encoding='utf8')))
for i,(k,p,g,첫,또) in 손['자리'].items(): 고[k]=p; 곰_[k]=g; R[int(i)]={**지을(k),'첫':첫,'또':또}
for i,(첫,또) in 손['말'].items(): R[int(i)].update(첫=첫,또=또)
for i,v in 손.get('헛',{}).items(): R[int(i)]['헛']=v   # 시험에서 밖으로 굴릴 쪽(턱이 없는 쪽)
fix=lambda v:[fix(q) for q in v] if isinstance(v,(list,tuple)) else v.item() if isinstance(v,np.generic) else v
json.dump({i:{k:fix(v) for k,v in s.items()} for i,s in R.items()},open(H+'/자리.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=0)
모=[g[0] for g in G0]+[s['곰자리'] for s in R.values()]; nn=sorted(min(D(a,b) for j,b in enumerate(모) if j!=i) for i,a in enumerate(모)); print('가장 가까운 이웃: 최소',round(nn[0]),'가운데',round(nn[len(nn)//2]),'최대',round(nn[-1])); print('지역',collections.Counter(s['지역'] for s in R.values()))
