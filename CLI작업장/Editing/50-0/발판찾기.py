"""풍덩 자리마다: 걸어 오를 수 있는 발판과 그 밑 물(2칸 넘게 깊음)을 둘레에서 찾음(읽기만). python 발판찾기.py <번호…>"""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H0,H0+'/../48-0']
from 자리잡기 import *; import json; H=H0; A=json.load(open(H+'/자리.json',encoding='utf8')); R_=64
for i in sys.argv[1:]:
    s=A[i]; x,y,z=(int(v) for v in s['보기'][:3]); x0,x1,z0,z1=max(0,x-R_),min(6000,x+R_),max(0,z-R_),min(6000,z+R_); y0,y1=max(-64,y-36),y+36; V=rdw(x0,x1,z0,z1,y0,y1); nm=[str(n).split(':')[-1] for n in io.REG.names]
    ok=np.array([bool(TT['air'][k] or TT['plant'][k]) or n in('light','snow','leaf_litter','moss_carpet') for k,n in enumerate(nm)]); 물=np.array([n=='water' for n in nm]); 나쁜=np.array([n=='lava' or n.endswith(('_fence','_wall','_leaves')) for n in nm])
    F=ok[V]; w=물[V]; W=F.copy(); W[:-1]&=F[1:]; W[1:]&=~F[:-1]&~나쁜[V[:-1]]; W[0]=False; W[1:]&=~w[:-1]; st=np.zeros((3,3,3),bool); st[:,1,1]=[0,1,0]; st[:,0,1]=st[:,2,1]=st[:,1,0]=st[:,1,2]=True; L,n=ND.label(W,st); b=L[max(0,y-y0-1):y-y0+2,z-z0-1:z-z0+2,x-x0-1:x-x0+2].ravel(); c=np.bincount(L.ravel()); m=max(set(b.tolist())-{0},key=lambda k:c[k])
    G=(L==m); print(i,s['지역'],'보기',s['보기'],'고리',s['고리'],'발판',s['발판'],'발판 밑',[nm[V[int(s['발판'][1])-y0-d,int(s['발판'][2])-z0,int(s['발판'][0])-x0]] for d in(1,2)])
    면=w[1:-2]&w[:-3]&F[2:-1]&F[3:]; 면=ND.minimum_filter(면.astype(np.int8),(1,3,3),mode='constant')>0; o=[]
    for k,a,b_ in np.argwhere(면):
        Y=k+2   # 물 바로 위 칸(창 안)
        for da in range(-4,5):
            for db in range(-4,5):
                r=math.hypot(da,db)
                if not 2.2<=r<=4.4 or not(0<=a+da<G.shape[1] and 0<=b_+db<G.shape[2]): continue
                for up in range(2,12):
                    if Y+up<G.shape[0] and G[Y+up,a+da,b_+db] and r<=2.1+math.sqrt(up)*1.45 and F[Y+up:Y+up+2,a:a+da+(1 if da>=0 else -1):(1 if da>=0 else -1),:][:, :, b_].all(): o.append((abs(up-5)*.3+abs(r-3)*.3+.03*math.hypot(a+z0-s['고리'][2],b_+x0-s['고리'][0]),(int(b_+x0),int(Y+y0),int(a+z0)),(int(b_+db+x0),int(Y+up+y0),int(a+da+z0))))
    o.sort(); print('   후보',len(o),o[:3])
