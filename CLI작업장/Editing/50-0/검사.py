"""새 자리: 간격, 이미 있는 엔티티·우리 사람·던전·구조물과의 거리, 소품 칸이 비어 있음, 걷을 풀 → 본/걷을풀.json(25번부터). 읽기만"""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H0+'/../48-0',H0+'/../../Source']
from 자리잡기 import *; H=H0; import glob,re,struct,collections; import b31_io as bio; sys.path.insert(0,H0); from 있는것 import 언덕
J=lambda p:json.load(open(f'{H}/../{p}/자리.json',encoding='utf8')); A={**J('49-0'),**J('50-0')}; 옛=언덕(); D=lambda a,b:math.hypot(a[0]-b[0],a[2]-b[2])
def 점들(s):   # (자리, 걷을 둘레)
    K=s['퍼즐']; w=0 if K in('변장','살금') else 1; L=[(s['곰자리'][:3],w)]
    for k in('돌','그루터기','가운데','본','판'): k in s and L.append((s[k][:3],1))
    if K=='짚단': c=s['가운데']; L+=[((c[0]+u,c[1],c[2]),1) for u in(-2,2)]
    for k in('등','북','꽃') : L+=[(p[:3],1) for p in s.get(k,[])]
    if K=='다른하나' and s['모형']!='lily': L+=[(p[:3],1) for p in s['더미']]
    if K=='도토리': y=s['곰자리'][1]; L+=[((s[k][0],y,s[k][1]),1) for k in('시작','구멍')]
    return L
def 하나(a):
    i,s=a; E=[]; L=점들(s); xs=[p[0][0] for p in L]; zs=[p[0][2] for p in L]; ys=[p[0][1] for p in L]; x0,x1,z0,z1=int(min(xs))-3,int(max(xs))+4,int(min(zs))-3,int(max(zs))+4; y0=int(min(ys))-4; V=rdw(x0,x1,z0,z1,y0,int(max(ys))+6); nm=[str(n).split(':')[-1] for n in io.REG.names]; 걷=set()
    at=lambda x,y,z:int(V[y-y0,z-z0,x-x0])
    for (x,y,z),w in L:
        X,Y,Z=math.floor(x),math.floor(y+.55) if y%1>.4 and y%1<.6 else round(y) if abs(y-round(y))<.2 else math.floor(y),math.floor(z)
        for dy in(0,1):
            b=at(X,Y+dy,Z)
            if not(TT['air'][b] or TT['plant'][b] or nm[b] in('light','snow','moss_carpet','pale_moss_carpet','leaf_litter','water','snow')): E.append(('막힘',(X,Y+dy,Z),nm[b]))
        b=at(X,Y-1,Z); nm[b]!='snow' and (TT['air'][b] or TT['plant'][b]) and E.append(('밑이 빔',(X,Y-1,Z),nm[b]))
        for dx in range(-w,w+1):
            for dz in range(-w,w+1):
                for dy in(-1,0,1,2):
                    b=at(X+dx,Y+dy,Z+dz)
                    if TT['plant'][b] and not TT['air'][b] and nm[b] not in('vine','mangrove_roots','leaf_litter','snow','moss_carpet','pale_moss_carpet'): 걷.add((X+dx,Y+dy,Z+dz,nm[b]))
    if s['퍼즐']=='맞춤':   # 서는 자리에서 두 조각 테두리를 볼 때 가리는 풀도 걷음, 다른 블록이 가리면 알림
        a=s['서는자리']; e=np.array((a[0],a[1]+1.62,a[2])); C=[np.array(q[:3]) for q in s['조각']]; u=C[1]-e; n=np.array((-u[2],0,u[0]))/math.hypot(u[0],u[2]); lo=np.floor(np.minimum(e,C[1]-s['조각'][1][4]-1)).astype(int); hi=np.ceil(np.maximum(e,C[1]+s['조각'][1][4]+1)).astype(int)+1; W=rdw(lo[0],hi[0],lo[2],hi[2],lo[1],hi[1]); nm=[str(q).split(':')[-1] for q in io.REG.names]
        for c_,q in zip(C,s['조각']):
            for t in range(32):
                P=c_+q[4]*(n*math.cos(t*math.pi/16)+np.array((0,math.sin(t*math.pi/16),0))); L_=np.linalg.norm(P-e)
                for d in np.arange(.3,L_-.1,.1):
                    X,Y,Z=(int(v) for v in np.floor(e+(P-e)/L_*d)); k=int(W[Y-lo[1],Z-lo[2],X-lo[0]])
                    if TT['air'][k] or nm[k] in('light','leaf_litter','snow','moss_carpet','pale_moss_carpet','lily_pad','seagrass'): continue
                    if TT['plant'][k] and nm[k]!='vine': 걷.add((X,Y,Z,nm[k]))
                    else: E.append(('고리 가림',(X,Y,Z),nm[k])); break
    return i,E,sorted(걷)
if __name__=='__main__':
    with Pool(5) as p: R=p.map(하나,A.items(),chunksize=4)
    print('막히거나 밑이 빈 자리',sum(bool(e) for _,e,_ in R)); [print('  ',i,A[i]['퍼즐'],e[:3]) for i,e,_ in R if e]
    c=collections.Counter(q[3] for _,_,k in R for q in k); print('걷을 풀 25~56',sum(len(k) for i,_,k in R if int(i)<57),'57~',sum(len(k) for i,_,k in R if int(i)>56),c.most_common(30)); json.dump({i:k for i,_,k in R},open(H+'/본/걷을풀.json','w',encoding='utf8'),ensure_ascii=False)
    모={**옛,**A}; nn=sorted((round(min((D(v['곰자리'],w['곰자리']),j) for j,w in 모.items() if j!=i)[0]),i) for i,v in A.items()); print('이웃 가장 가까운',nn[:6],'가운데',nn[len(nn)//2][0],'가장 먼',nn[-1])
    W=os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\entities'); G=collections.defaultdict(list)
    for i,s in A.items():
        for p,_ in 점들(s): G[int(p[0])>>9,int(p[2])>>9].append((p,i))
    hit=collections.Counter(); 본=0
    for (rx,rz),L in G.items():
        f=f'{W}/r.{rx}.{rz}.mca'
        if not os.path.exists(f) or not os.path.getsize(f): continue
        raw=open(f,'rb').read()
        for c_ in {((int(p[2]+b)>>4)&31)*32+((int(p[0]+a)>>4)&31) for p,_ in L for a in(-6,6) for b in(-6,6) if int(p[0]+a)>>9==rx and int(p[2]+b)>>9==rz}:
            q=bio.payload(raw,c_)
            if not q: continue
            for e in bio.parse(q)[1].get('Entities',(9,(10,[])))[1][1]:
                c=[struct.unpack('>d',v)[0] for v in e['Pos'][1][1]]; 본+=1
                for p,i in L:
                    if math.dist(c,p)<5: hit[i,e['id'][1]]+=1
    print('둘레 엔티티',본,'5칸 안',dict(hit))
    txt=''.join(open(f,encoding='utf8',errors='ignore').read() for f in glob.glob(H+'/../39-0/*.json')+glob.glob(H+'/../37-1/*자리*.json')); pts=[tuple(map(float,m)) for m in re.findall(r'\[\s*(-?\d+\.?\d*),\s*(-?\d+\.?\d*),\s*(-?\d+\.?\d*)',txt)]; pts=[p for p in pts if 0<p[0]<6000 and 0<p[2]<6000]; print('사람 자리',len(pts),'가장 가까운',sorted((round(min(D(p,q) for q in pts)),i) for i,s in A.items() for p,_ in 점들(s)[:1])[:5])
