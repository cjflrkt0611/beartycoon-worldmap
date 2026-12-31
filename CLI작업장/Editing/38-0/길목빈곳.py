"""예상 동선 위에서 볼거리 사이 빈 구간과 채우는 데 필요한 개수. 큰길 = 흐름이 있는 칸을 이은 뼈대"""
import numpy as np,scipy.ndimage as ND,sys,json; z=np.load('동선.npz'); f=z['flow']; w=z['w']; b=np.load('_빈맵.npz',allow_pickle=True)
D=b['D']   # 16칸 눈금마다 가장 가까운 볼거리까지 거리(칸)
from scipy.spatial import cKDTree; G=lambda xy:D[xy[:,1]//16,xy[:,0]//16]; land=w<.5
for thr in(2.0,3.5,5.0):
    m=(f>=thr)&land; q=np.argwhere(m); xy=q[:,::-1]*8+4; d=G(xy); s=ND.binary_dilation(m,iterations=2); from_=s.sum()
    # 뼈대 길이: 넓이를 폭으로 나눈 어림 대신 굵힌 띠를 얇게
    def thin(a):
        a=a.copy()
        for _ in range(30):
            c0=a.sum()
            for k in(np.array([[0,0,0],[-1,1,-1],[1,1,1]]),np.array([[-1,0,0],[1,1,0],[-1,1,-1]])):
                for r in range(4): a&=~ND.binary_hit_or_miss(a,np.rot90(k,r)==1,np.rot90(k,r)==0)
            if a.sum()==c0: break
        return a
    t=thin(ND.binary_closing(s,iterations=2)); tq=np.argwhere(t); L=len(tq)*8*1.15; txy=tq[:,::-1]*8+4; d=G(txy); print('흐름≥',thr,'큰길 길이',round(L/1000,1),'km','볼거리 48칸 안',round((d<48).mean(),2),'112칸 넘게 떨어짐',round((d>112).mean(),2),'가운데 거리',int(np.median(d)))
    # 큰길을 따라 224칸(달려서 40초)에 하나씩: 이미 볼거리 112칸 안인 곳은 빼고 욕심쟁이로 덮기
    U=txy[(d>112)].astype(float); n=0; C=[]
    while len(U): 
        tr=cKDTree(U); c=[len(k) for k in tr.query_ball_point(U,112)]; i=int(np.argmax(c)); C.append((int(U[i][0]),int(U[i][1]),c[i])); U=U[np.hypot(*(U-U[i]).T)>112]
    big=[c for c in C if c[2]>=5]; print('   덮는 데 필요한 자리',len(C),'그중 길이 40칸 넘게 덮는 자리',len(big))
    if thr==3.5: json.dump(big,open('길목빈곳.json','w')); print(big[:12])
