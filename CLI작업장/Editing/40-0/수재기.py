"""숨은 친구를 몇 마리 둘지: 뭍에 고루 흩었을 때 간격, 예상 길에서 곁을 지나는 수(읽기만)"""
import os,sys; os.chdir(os.path.dirname(os.path.abspath(__file__))); import numpy as np; from scipy.spatial import cKDTree
z=np.load('../38-0/동선.npz'); w,f=z['w'],z['flow']; land=np.argwhere(w<.5)[:,::-1]*8+4.; hot=np.argwhere((f>=3.5)&(w<.5))[:,::-1]*8+4.; warm=np.argwhere((f>=.5)&(w<.5))[:,::-1]*8+4.
print('걸을 수 있는 뭍',round(len(land)*64/1e6,1),'km² 큰길 칸',len(hot),'덜 붐비는 길 칸',len(warm)); rng=np.random.default_rng(3)
def spread(N):
    P=land[rng.choice(len(land),1)]; d=np.hypot(*(land-P[0]).T); o=[P[0]]
    C=land[rng.choice(len(land),9000,replace=False)]; d=np.hypot(*(C-o[0]).T)
    while len(o)<N: i=int((d*rng.uniform(.6,1,len(C))).argmax()); o.append(C[i]); d=np.minimum(d,np.hypot(*(C-C[i]).T))
    return np.array(o)
for N in(110,165,220,330,440,900):
    o=spread(N); T=cKDTree(o); nn=T.query(o,k=2)[0][:,1]; a=T.query(land)[0]
    print(N,'마리: 1km²에',round(N/(len(land)*64/1e6),1),'| 이웃 사이',int(np.median(nn)),'칸(달려서',round(np.median(nn)/5.6),'초) | 아무 데서나 가장 가까운 것',int(np.median(a)),'칸, 90%',int(np.percentile(a,90)),'| 큰길 32칸 안',int((cKDTree(hot).query(o)[0]<32).sum()))
