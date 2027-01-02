"""중력 방식 고른 배치: 땅마다 '당기는 힘'(보이는 구경거리 + 다닐 길 + 이미 있는 곰돌이)을 더해, 가장 약한 땅에 하나씩 놓기를 되풀이. 정본·자리.json 은 안 바꿈.
python 끌림배치.py <모두 몇 마리> [저장 이름] → 본/끌림닻_<수>.json, 통계 한 줄, 지도"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../43-0',H+'/../38-0']
from 끌림 import *; H=os.path.dirname(os.path.abspath(__file__)); N=int(sys.argv[1]); J=lambda p:json.load(open(f'{H}/../{p}/자리.json',encoding='utf8'))
from 있는것 import 있는,언덕; B0=[(v['곰자리'][0],v['곰자리'][2]) for v in 있는().values()]; 못=json.load(open(H+'/본/못쓸닻.json')) if os.path.exists(H+'/본/못쓸닻.json') else []; S=np.load(H+'/본/가파름.npy'); b=np.load(H+'/본/발길.npz'); q=(Q[:,1]//4,Q[:,0]//4); dR,dV=b['dR'][q],b['dV'][q]; z=np.load(H+'/../43-0/본/끌림.npz'); sec=z['sec'].sum(1)   # 눈에 들어오는 구경거리 방향 수(0~8)
# 당기는 힘: 구경거리는 가까울수록·여러 쪽에서 보일수록, 길은 곁일수록
힘0=1.1*np.exp(-(dV/90)**2)+.12*np.minimum(sec,4)+.7*np.exp(-(dR/70)**2)
바=(fl>g)[2::4,2::4]; lb,_=ND.label(바); c=np.bincount(lb.ravel()); c[0]=0; dE=ND.distance_transform_edt(np.pad(~(c[lb]>20000),1))[1:-1,1:-1][q]*4; 섬=np.isin(RQ,(10,11,12,13)); 힘0+=np.where(섬,.5,1.5)*np.exp(-(dE/np.where(섬,40,110))**2)   # 바닷가 보정: 바다 쪽에는 당기는 것이 없어 가장자리로만 몰리는 것을 막음
땅=len(Q)*576/1e6; 간=math.sqrt(1e6*땅/N); 드=np.ones(len(Q)); 드[(RQ==5)|(RQ==6)]=1.35; 드[(RQ==7)&(np.hypot(Q[:,0]-4990,Q[:,1]-3480)<760)]=1.35; 드[np.isin(RQ,(10,11,12,13))]=.8   # 설원·고원·사막 안쪽은 드물게, 작은 섬은 조금 촘촘히
s=S[Q[:,1],Q[:,0]]; ok=((s<=4)|((RQ==13)&(s<=5)))&(RQ!=0)&(dV>30)&(dR>24)&~np.any([np.hypot(Q[:,0]-a,Q[:,1]-b_)<60 for a,b_ in 못]+[np.zeros(len(Q),bool)],0); r=간*드; 곰=lambda x,y:2.4*np.exp(-(np.hypot(Q[:,0]-x,Q[:,1]-y)/(r*.72))**2); 힘=힘0.copy()
for x,y in B0: 힘+=곰(x,y)
C=[]; 막=np.zeros(len(Q),bool); T=cKDTree(B0); 막|=T.query(Q)[0]<r*.6; rng=np.random.default_rng(3); 흔=rng.random(len(Q))*.06
while len(C)<N-len(B0):
    v=np.where(ok&~막,힘+흔,1e9); k=int(v.argmin())
    if v[k]>1e8: break
    C.append((int(Q[k,0]),int(Q[k,1]),int(RQ[k]),float(dR[k]),float(dV[k]))); 힘+=곰(*Q[k]); 막|=np.hypot(Q[:,0]-Q[k,0],Q[:,1]-Q[k,1])<r*.6
A=np.array(B0+[c[:2] for c in C],float); TA=cKDTree(A); nn=TA.query(A,2)[0][:,1]; gd=TA.query(Q)[0]; 새=np.array([c[3:5] for c in C]); w=lambda a:[int(v) for v in np.percentile(a,(5,25,50,75,95,100))]
print(f'{N}마리: 놓음 {len(A)} 땅 {땅:.1f}km² → 1km²에 {len(A)/땅:.1f} (젤다 14.5의 {len(A)/땅/14.5:.0%}) | 곰끼리 {w(nn)} | 땅에서 가장 가까운 곰 {w(gd)} | 새 자리 길 {np.median(새[:,0]):.0f} 볼것 {np.median(새[:,1]):.0f} 둘 다 50칸 넘음 {((새>50).all(1)).mean():.0%} | 바닷가 60칸 안 {np.mean([dE[TQ.query(c[:2])[1]]<60 for c in C]):.0%}(땅 {np.mean(dE<60):.0%}) | 지역',{이름[i]:f'{sum(c[2]==i for c in C)+sum(int(R[int(y)//4,int(x)//4])==i for x,y in B0)}({(sum(c[2]==i for c in C)+sum(int(R[int(y)//4,int(x)//4])==i for x,y in B0))/max(.01,(RQ==i).sum()*576e-6):.0f})' for i in range(14)})
json.dump([dict(x=c[0],z=c[1],지역=이름[c[2]],r=float(간),길=c[3],볼것=c[4]) for c in C],open(f'{H}/본/끌림닻_{N}.json','w',encoding='utf8'),ensure_ascii=False)
from PIL import Image,ImageDraw,ImageFont; Image.MAX_IMAGE_PIXELS=None; n=1000; I=Image.open(H+'/../../../output/월드맵_전체지도/전체지도_20270101.png').convert('RGB').resize((n,n),Image.LANCZOS); d=ImageDraw.Draw(I); k=n/6000
for i,(x,y) in enumerate(A): c=(60,100,215) if i<len(언덕()) else (225,110,25) if i<len(B0) else (190,30,140); d.ellipse((x*k-6,y*k-6,x*k+6,y*k+6),fill=c,outline=(255,255,255),width=2)
F=lambda a:ImageFont.truetype('malgunbd.ttf',a); d.rectangle((6,n-78,470,n-6),fill=(250,250,250)); d.text((16,n-75),f'모두 {len(A)}마리',font=F(28),fill=(20,20,20)); d.text((16,n-38),f'젤다 밀도의 {len(A)/땅/14.5:.0%} · 이웃 사이 가운데 값 {np.median(nn):.0f}칸',font=F(19),fill=(20,20,20)); I.save(f'{H}/본/끌림지도_{N}.png')
