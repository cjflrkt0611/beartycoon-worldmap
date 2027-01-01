"""자리끼리·언덕 24마리·우리 사람과의 간격, 이웃 퍼즐 겹침, 가는 자리 나무 밑, 정본 엔티티 겹침(읽기만)"""
import json,os,sys,math,collections,re,glob,struct; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../../Source']; from 곳 import 곳,비움; import b31_io as io
A=json.load(open(H+'/본/자리.json',encoding='utf8')); B=json.load(open(H+'/../40-1/자리.json',encoding='utf8')); P={('새',int(k)):(v['곰자리'],v['퍼즐'],v['곰']) for k,v in A.items()}; P.update({('언덕',int(k)):(v['곰자리'],v['퍼즐'],v['곰']) for k,v in B.items()})
D=lambda a,b:math.hypot(a[0]-b[0],a[2]-b[2]); N=[]
for k,(p,t,g) in P.items():
    if k[0]=='새': q=sorted((D(p,w[0]),m,w[1]) for m,w in P.items() if m!=k); N.append((q[0][0],k[1],q[0][1:])); [print('이웃 같은 퍼즐',k[1],m,round(d),t) for d,m,t2 in q[:2] if t2==t and d<700]
N.sort(); print('가장 가까운 이웃',[(round(a),b,c) for a,b,c in N[:6]],'가운데 값',round(N[len(N)//2][0])); print('퍼즐',collections.Counter(v['퍼즐'] for v in A.values())); print('곰',len({v['곰'] for v in A.values()}),collections.Counter(v['곰'] for v in A.values()).most_common(9))
L=collections.defaultdict(list)
for k,v in A.items():
    for key,p in v.items():
        if isinstance(p,list) and p and isinstance(p[0],(int,float)) and len(p)>=3 and key not in('보기','깊이','물'): L[k].append(p[:3])
        elif isinstance(p,list) and p and isinstance(p[0],list): L[k]+= [q[:3] for q in p]
W=os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\entities'); hit=collections.Counter(); 본=0
for k,ps in L.items():
    for rx,rz in {(int(p[0]+a)>>9,int(p[2]+b)>>9) for p in ps for a in(-12,12) for b in(-12,12)}:
        f=f'{W}/r.{rx}.{rz}.mca'
        if not os.path.exists(f) or not os.path.getsize(f): continue
        raw=open(f,'rb').read()
        want={((int(p[2]+b)>>4)&31)*32+((int(p[0]+a)>>4)&31) for p in ps for a in(-12,0,12) for b in(-12,0,12) if int(p[0]+a)>>9==rx and int(p[2]+b)>>9==rz}
        for i in want:
            q=io.payload(raw,i)
            if not q: continue
            for e in io.parse(q)[1].get('Entities',(9,(10,[])))[1][1]:
                c=[struct.unpack('>d',v)[0] for v in e['Pos'][1][1]]; 본+=1
                if min(math.dist(c,p) for p in ps)<6: hit[k,e['id'][1]]+=1
print('둘레 엔티티',본,'6칸 안',dict(hit))
txt=''.join(open(f,encoding='utf8',errors='ignore').read() for f in glob.glob(H+'/../39-0/*.json')+glob.glob(H+'/../37-1/*자리*.json')); pts=[tuple(map(float,m)) for m in re.findall(r'\[\s*(-?\d+\.?\d*),\s*(-?\d+\.?\d*),\s*(-?\d+\.?\d*)',txt)]; pts=[p for p in pts if 0<p[0]<6000 and 0<p[2]<6000]
print('사람 자리',len(pts),'가장 가까운',sorted((round(min(D(p,q) for q in pts)),k) for k,ps in L.items() for p in ps)[:5] if pts else '')
g=collections.Counter((int(v[0][0])//1000,int(v[0][2])//1000) for v in P.values()); print('천 칸 격자(북→남)'); [print(' '.join(f'{g[x,z]:>2}' for x in range(6))) for z in range(6)]
