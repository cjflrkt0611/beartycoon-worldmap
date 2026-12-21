import sys
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
pts = [(3109,90,3217),(3110,90,3216),(3109,90,3221),(3110,90,3222),(3114,90,3212),(3115,90,3211),(3115,90,3227),(3114,90,3226),(3109,91,3219),(3117,91,3211),(3117,91,3227),(3109,89,3217),(3110,89,3216)]
for b in (None, WS/'백업/15-1/22-6_물_전/region'):
    V,(ox,oz)=L.read_box(3100,3200,3140,3240,base=b); K=io.REG.keys
    print('지금' if b is None else '백업')
    for x,y,z in pts: print(' ',(x,y,z), K[V[y+64,z-oz,x-ox]][10:], '| 아래', K[V[y+63,z-oz,x-ox]][10:])
