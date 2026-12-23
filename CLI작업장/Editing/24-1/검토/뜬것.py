import sys,pathlib,collections; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent))
from 입구쓰기 import *
C=importlib.import_module('12-13_공통')
for k,(sx,sy,sz,p) in SITE.items():
    N=48; bx=(sx-N,sx+N+1,sz-N,sz+N+1,sy-30,sy+50); B=C.load_box(L.AR,*bx).copy(); nmB=np.array(io.REG.names); A=C.load_box(pathlib.Path('백업/15-1/24-1_사당입구_전/region').resolve(),*bx).copy(); nm=np.array(io.REG.names)
    np.savez_compressed(pathlib.Path(sys.argv[1])/f'b{k}.npz',A=nm[A].astype('U28'),B=nm[B].astype('U28'))
    na=np.array([not (C.AIRF(n) or C.PLANT(n) or C.FLUID(n)) for n in nm]); pl=np.array([C.PLANT(n) for n in nm]); air=np.array([C.AIRF(n) for n in nm]); d=A!=B
    fs=[]
    for V in(A,B):
        lb,n=ND.label(na[V]); big=np.bincount(lb.ravel()); big[0]=0; fs.append((lb!=big.argmax())&(lb>0))
    w=lambda q:(int(q[2])-N,int(q[0])-30,int(q[1])-N)
    new=fs[1]&~fs[0]; print(k,'새로 뜬 칸',int(new.sum()),[(w(q),str(nm[B[tuple(q)]]),'전',str(nm[A[tuple(q)]]),'바뀜' if d[tuple(q)] else '그대로') for q in np.argwhere(new)][:40])
    P=lambda V:pl[V][1:]&~(na[V][:-1]|pl[V][:-1]); q_=P(B)&~P(A); print(' 새 받침 없는 풀',int(q_.sum()),[w(q+[1,0,0]) for q in np.argwhere(q_)][:30])
    u=d[1:]&na[B][1:]&air[B][:-1]; print(' 낮은 밑허공',[(w(q+[1,0,0]),str(nm[B[tuple(q+[1,0,0])]])) for q in np.argwhere(u) if q[0]-29<=4])
    dt=np.isin(nm[B],('dirt',))&d; ex=np.zeros_like(dt); 
    for ax,s in((1,1),(1,-1),(2,1),(2,-1)): ex|=np.roll(air[B]|pl[B],s,ax)
    print(' 드러난 새 흙 옆면',int((dt&ex).sum()),[w(q) for q in np.argwhere(dt&ex)][:25])
    # 지면 그림(숫자)
    g=np.isin(nm[B],('grass_block','dirt','coarse_dirt','stone','andesite','gravel','diorite','granite','tuff')); 
