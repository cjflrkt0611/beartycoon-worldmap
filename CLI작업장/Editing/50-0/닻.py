"""새 곰돌이 닻: 건축물·구경거리가 없고 발길이 드문 땅부터(1/2 사용자), 벽 구실 하는 지형 위는 뺌(1/2 사용자). 설원·바람 고원·사막 안쪽은 드물게. → 본/닻.json. python 닻.py [간격]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../43-0',H+'/../38-0']
from 끌림 import *; H=os.path.dirname(os.path.abspath(__file__)); D0=float(sys.argv[1]) if len(sys.argv)>1 else 200
B=[(v['곰자리'][0],v['곰자리'][2]) for p in('40-1','49-0') for v in json.load(open(f'{H}/../{p}/자리.json',encoding='utf8')).values()]; TB=cKDTree(B); S=np.load(H+'/본/가파름.npy'); b=np.load(H+'/본/발길.npz'); q=(Q[:,1]//4,Q[:,0]//4); dR,dV=b['dR'][q],b['dV'][q]
사막안=np.hypot(Q[:,0]-4990,Q[:,1]-3480)<760; r=np.full(len(Q),D0); r[(RQ==5)|(RQ==6)]*=1.6; r[RQ==7]*=1.25; r[(RQ==7)&사막안]=D0*1.6; r[np.isin(RQ,(8,10,11,12,13))]*=.72
s=S[Q[:,1],Q[:,0]]; 편=(s<=4)|((RQ==13)&(s<=5)); 맛=1.0*np.minimum(dV,160)/160+1.2*np.minimum(dR,200)/200+np.random.default_rng(7).random(len(Q))*.25; C=[]; ok=(TB.query(Q)[0]>r*.9)&(RQ!=0)&편
for 적,넓 in((50,1.),(30,1.25),(16,1.5)):   # 먼저 확실히 빈 땅, 그다음 그래도 크게 빈 데만 조금 덜 빈 땅
    for k in np.argsort(-맛):
        if ok[k] and dV[k]>적 and dR[k]>적 and all(math.hypot(Q[k][0]-c[0],Q[k][1]-c[1])>max(r[k],c[2])*넓 for c in C): C.append((int(Q[k][0]),int(Q[k][1]),float(r[k]),int(RQ[k]),float(dR[k]),float(dV[k])))
    print('적어도',적,'칸 → 모두',len(C))
T=cKDTree(B+[c[:2] for c in C]); dd=T.query(Q)[0]
for i,n in enumerate(이름): m=RQ==i; m.any() and print(f'  {n:9s} 새 {sum(c[3]==i for c in C):3d} 가장 먼 {dd[m].max():.0f} 가운데 {np.median(dd[m]):.0f}')
json.dump([dict(x=c[0],z=c[1],지역=이름[c[3]],r=c[2],길=c[4],볼것=c[5]) for c in C],open(H+'/본/닻.json','w',encoding='utf8'),ensure_ascii=False)
