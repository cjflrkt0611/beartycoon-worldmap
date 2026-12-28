"""맵 전체에서 사람 손 블록이 땅 위로 선 자리(열)를 리전마다 모음 → _네모/r.X.Z.npz.  네모찾기.py <나눔> <몫>"""
from 도구 import *; m,k=int(sys.argv[1]),int(sys.argv[2]); Path('_네모').mkdir(exist_ok=True)
L=[(rx,rz) for rz in range(12) for rx in range(12)][k::m]
for rx,rz in L:
    f=Path(f'_네모/r.{rx}.{rz}.npz')
    if f.exists(): continue
    if not (AR/f'r.{rx}.{rz}.mca').exists(): continue
    V=rdw(rx*512,rx*512+512,rz*512,rz*512+512,-60,215).astype(np.int32); a=TT['art'][V]; nm=np.array(io.REG.names+['?']).astype(str); br=np.array([any(s in q for s in('brick','polished','chiseled','quartz','pillar','cobblestone_wall','cut_','copper','prismarine')) and 'nether' not in q for q in nm]); s=br[V]
    h=V.shape[0]-1-np.argmax((a)[::-1],0); h[~a.any(0)]=-1; np.savez_compressed(f,n=a.sum(0).astype(np.int16),s=s.sum(0).astype(np.int16),top=(h-60).astype(np.int16)); del V,a,s
print('끝',k)
