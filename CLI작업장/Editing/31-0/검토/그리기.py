"""그리기.py <이름> <x0,x1,z0,z1,y0,y1> <눈;볼곳;화각> ... [--전] : 정본(또는 백업)에서 바로 읽어 그림. 여러 장을 한 판으로"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0,os.path.join(H,'..','..',q)) for q in('26-0','28-0')]
from 그림도구 import *; import importlib.util
s_=importlib.util.spec_from_file_location('gt',os.path.join(H,'..','..','26-0','공통.py')); C0=importlib.util.module_from_spec(s_); s_.loader.exec_module(C0)
a=[q for q in sys.argv[1:] if not q.startswith('--')]; nm=a[0]; x0,x1,z0,z1,y0,y1=map(int,a[1].split(',')); D=Path(C0.L.AR)
if '--전' in sys.argv: D=C0.WS/'백업/15-1/31-0_뜬것_전/region'
if '--솎기전' in sys.argv: D=Path(H)/'../솎기전'
V=C0.C.load_box(D,x0,x1,z0,z1,y0,y1); S=Sc(V,(x0,y0,z0)); I=[]
for q in a[2:]:
    e,l,fv=q.split(';'); e,l=[tuple(map(float,w.split(','))) for w in(e,l)]; I.append(pic(S,e,l,float(fv),size=(760,470),title=f'{nm} 눈{tuple(int(v) for v in e)}→{tuple(int(v) for v in l)}'))
C0.grid_im(I,2 if len(I)>1 else 1).save(os.path.join(H,f'그림_{nm}.png'))
