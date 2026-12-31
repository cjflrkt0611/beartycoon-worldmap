"""실제 정본 땅에 숨은 친구를 세워 본 그림(읽기만). python 장면.py <저장>"""
import sys,os; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__))),os.getcwd()]
from multiprocessing import Pool; from 사람그림 import *; from 친구 import *
from 곰돌이 import *
S=[('부서진 수레 옆 — 1 보따리곰',(3831,2932),보따리곰,'숨',7,2.4,-35),
('쓰러진 통나무 위 — 4 도토리곰',(3968,3120),도토리곰,'앉',7,2.2,40),
('양치기 돌우리 안 — 2 꾸벅곰',(4224,3086),잠꾸러기,'숨',6,5,-50),
('나루 끝 — 8 우비곰',(3941,2952),우비곰,'앉',6.5,2.4,-70),
('돌탑 사이 — 3 조약곰',(4163,2966),조약돌곰,'숨',7,2.6,30),
('마을 광장 — 9 밀짚곰',(3136,3134),밀짚곰,"서",6.5,2.4,20)]
def one(a):
    t,(x,z),곰F,포,D,up,ang=a; V=rdw(x-40,x+40,z-40,z+40,-64,140); V0=np.array(V); y=None
    A=np.isin(V0,[i for i,n in enumerate(io.REG.names) if str(n).split('[')[0].split(':')[-1] in('air','cave_air','short_grass','tall_grass','light')]); best=None
    for r in range(0,5):   # 가까운 설 자리: 밑이 단단하고 위 두 칸이 빈 곳
        for dx in range(-r,r+1):
            for dz in range(-r,r+1):
                if max(abs(dx),abs(dz))!=r: continue
                c=A[:,40+dz,40+dx]; k=np.nonzero(~c)[0].max()
                nm=str(io.REG.names[V0[k,40+dz,40+dx]]).split('[')[0].split(':')[-1]
                if best is None and (nm in('grass_block','sand','dirt','coarse_dirt','podzol','gravel','stone_bricks','andesite','cobblestone') or nm.endswith(('_log','_wood','_planks','bricks'))): best=(x+dx,k-64+1,z+dz)
        if best: break
    if '통나무' in t:   # 옆으로 누운 줄기 윗면 가운데 가장 높은 곳
        T=[(k-63,dx,dz) for dx in range(-7,8) for dz in range(-7,8) for k in[np.nonzero(~A[:,40+dz,40+dx])[0].max()] if str(io.REG.names[V0[k,40+dz,40+dx]]).split('[')[0].endswith(('_log','_wood'))]; ys=sorted(q[0] for q in T); m=ys[-1]; q=min((q for q in T if q[0]==m),key=lambda q:abs(q[1])+abs(q[2])); best=(x+q[1],q[0],z+q[2]); print('줄기',ys)
    X,Y,Z=best; b=곰F(포즈=포); C=[]
    for a2 in range(0,360,15):   # 눈에서 곰까지 막힌 것 없는 방향 가운데 처음 각도에 가까운 넷
        tt=np.radians(ang+a2); ok=all(A[int(np.floor(Y+.6+(up-.6)*f))+64,int(np.floor(Z+.5+np.cos(tt)*D*f))-z+40,int(np.floor(X+.5+np.sin(tt)*D*f))-x+40] for f in np.linspace(.2,1.15,24)); ok and C.append((min(a2,360-a2),ang+a2))
    best4=[]
    for _,g in sorted(C)[:4]:
        im=그림(t,V,x,z,X,Y,Z,b,g,D,up); q=np.asarray(im).astype(int); best4.append((int(((q[...,0]>q[...,1]+60)&(q[...,2]>q[...,1]+60)).sum()),g,im))
    c=min(best4,key=lambda q:q[0]//400); print(t,best,'각도',c[1],'빈 모형',c[0]); return c[2]
def 그림(t,V,x,z,X,Y,Z,b,ang,D,up):
    th=np.radians(ang); e=(X+.5+np.sin(th)*D,Y+up,Z+.5+np.cos(th)*D); yaw=-np.degrees(np.arctan2(e[0]-X-.5,e[2]-Z-.5))
    return draw(V,(x-40,-64,z-40),b.world(X+.5,Y,Z+.5,yaw+14,1.),e,(X+.5,Y+.6,Z+.5),58,(740,470),title=t,feet=[(X+.5,Y,Z+.5,.5)],ss=1)
if __name__=='__main__':   # 장면.py <저장> [다시 그릴 번호…]: 번호를 주면 그 칸만 새로
    N=[int(a) for a in sys.argv[2:]] or list(range(len(S))); I=Image.open(sys.argv[1]).convert('RGB') if sys.argv[2:] else Image.new('RGB',(1490,1430),(246,246,240))
    with Pool(4) as p: R=p.map(one,[S[i] for i in N],chunksize=1)
    [I.paste(m,((i%2)*750,(i//2)*480)) for i,m in zip(N,R)]; I.save(sys.argv[1],quality=93)
