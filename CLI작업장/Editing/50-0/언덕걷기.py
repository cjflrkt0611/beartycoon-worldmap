"""언덕 24자리가 지금 정본에서 마을과 한 칸 턱으로 걸어 이어지는지(읽기만, 계단·반 칸 포함) → 본/언덕걷기.json"""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H0+'/../48-0']
from 자리잡기 import *; H=H0; x0,x1,z0,z1,y0,y1=2440,3780,2720,3760,58,152
if __name__=='__main__':
    V=rdw(x0,x1,z0,z1,y0,y1); nm=[str(n).split(':')[-1] for n in io.REG.names]; ok=np.array([bool(TT['air'][i] or TT['plant'][i]) or n in('light','ladder','vine','snow','leaf_litter','moss_carpet') or n.endswith(('_carpet','_door','_button','_sign','torch','_fence_gate','pressure_plate','rail')) for i,n in enumerate(nm)]); 나쁜=np.array([n in('water','lava') or n.endswith(('_fence','_wall','_leaves')) for n in nm]); F=ok[V]; W=F.copy(); W[:-1]&=F[1:]; W[1:]&=~F[:-1]&~나쁜[V[:-1]]; W[0]=False
    st=np.zeros((3,3,3),bool); st[:,1,1]=[0,1,0]; st[:,0,1]=st[:,2,1]=st[:,1,0]=st[:,1,2]=True; L,n=ND.label(W,st); c=np.bincount(L.ravel()); c[0]=0; 큰=int(c.argmax()); print('걷는 덩어리',n,'가장 큰',c[큰]); R={}
    for i,s in json.load(open(H+'/../40-1/자리.json',encoding='utf8')).items():
        r=[]
        for k in('곰자리','보기'):
            x,y,z=(math.floor(v) for v in s[k][:3]); w=L[max(0,y-y0-1):y-y0+2,z-z0-1:z-z0+2,x-x0-1:x-x0+2]; r.append(bool((w==큰).any()))
        R[i]=r
    json.dump(R,open(H+'/본/언덕걷기.json','w')); print({i:r for i,r in R.items()})
