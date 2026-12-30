"""던2속·던8뒷벽·검토 고침을 쓴 뒤: python 다시재기속.py <목록 이름> <그림 가져올 시안 코드 또는 -> — 정본 = 백업 + 목록인지 상자 안에서 다시 셈"""
from 틀 import *
n=sys.argv[1]; z=np.load(f'합_{n}.npz'); c=z['c']; lo,hi=c.min(0)-12,c.max(0)+13; b=tuple(map(int,(lo[0],hi[0],lo[2],hi[2],lo[1],hi[1]))); O=(b[0],b[4],b[2]); A=rdw(*b)
import tempfile,shutil; t=Path(tempfile.mkdtemp(dir='.')); W=Path(CC.C.AR) if hasattr(CC.C,'AR') else None; bk=Path(f'../../백업/15-1/36-1_{n}_전/region')
need={(x>>9,q>>9) for x in(b[0],b[1]) for q in(b[2],b[3])}; have={tuple(map(int,f.stem.split('.')[1:])) for f in bk.glob('*.mca')}
for r in need-have: shutil.copy2(Path(__import__('os').path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))/f'r.{r[0]}.{r[1]}.mca',t)
[shutil.copy2(f,t) for f in bk.glob('*.mca')]; B=CC.C.load_box(t,*b)[:A.shape[0],:A.shape[1],:A.shape[2]]; shutil.rmtree(t)
m=np.zeros(A.shape,bool); m[c[:,1]-O[1],c[:,2]-O[2],c[:,0]-O[0]]=True; d=A!=B; print(n,'백업에 없어 정본에서 채운 리전',sorted(need-have),'| 다른 칸',int(d.sum()),'목록',len(c),'목록 밖',int((d&~m).sum()),'목록인데 그대로',int((m&~d).sum()),'뜬 것',len(뜬것(A,B,O)))
