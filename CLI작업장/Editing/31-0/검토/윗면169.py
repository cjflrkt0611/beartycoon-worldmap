"""y 160~169 에서 지운 잎이 y170 위 나무에 이어져 있었는지(상자 천장에 잘린 거짓 판정?)"""
import sys,json; sys.path.insert(0,'../../26-0'); from 공통 import *
BK=WS/'백업/15-1/31-0_뜬것_전/region'; d=np.load('../합_뜬것.npz'); c=d['c']; S=np.ones((3,3,3),bool)
q=c[(c[:,1]>=150)&(c[:,0]>=600)&(c[:,0]<1420)&(c[:,2]>=2500)&(c[:,2]<3240)]; print('y150 이상 지운 칸(숲 상자)',len(q),'y=169',(q[:,1]==169).sum())
for nm,(x0,x1,z0,z1) in dict(서쪽=(770,850,2595,2690),북쪽=(995,1055,2515,2580)).items():
    V=C.load_box(BK,x0,x1,z0,z1,60,319); N=np.array(io.REG.names); T=C.tables(); so=~(T['air'][V]|T['fluid'][V]|T['plant'][V]); l,n=ndi.label(so,S); an=np.zeros(n+1,bool); an[np.unique(l[0])]=1
    for e in(l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    an[0]=0; m=[tuple(p) for p in c.tolist() if x0<=p[0]<x1 and z0<=p[2]<z1 and p[1]>=100]; w=[p for p in m if an[l[p[1]-60,p[2]-z0,p[0]-x0]]]; top=np.flatnonzero(so.any((1,2)))[-1]+60
    # 잎→줄기 걸음(면 이웃), 지우기 전
    lf=np.append([a.endswith('_leaves') for a in N],False)[V]; wd=np.append([a.endswith(('_log','_wood')) for a in N],False)[V]; dst=np.full(V.shape,99,int); r=wd.copy()
    for i in range(1,8): 
        z=ndi.binary_dilation(r)&lf&(dst==99); dst[z]=i; r|=z
    print(nm,'지운 칸',len(m),'땅에 이어져 있던 칸',len(w),'상자 꼭대기 y',top,'줄기까지 걸음',sorted(dst[p[1]-60,p[2]-z0,p[0]-x0] for p in m)); 
    for p in m[:60]:
        X,Y,Z=p[0]-x0,p[1]-60,p[2]-z0; print(p,N[V[Y,Z,X]],'위',N[V[Y+1,Z,X]],'이어짐',bool(an[l[Y,Z,X]]),end=' ; ')
    print()
