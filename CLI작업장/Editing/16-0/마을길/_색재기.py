import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, tex as TX
sand = TX._png('sand').reshape(-1,3).mean(0)
for n in sys.argv[1:]:
    a = TX._png(n)
    if a is None: print(n, '없음'); continue
    m = a.reshape(-1,3).mean(0); sd = a.reshape(-1,3).std(0).mean()
    print(f'{n:28s} {m.round().astype(int)} 밝기{m.mean():5.0f} 모래와 차{np.abs(m-sand).sum():5.0f} 결{sd:4.1f}')
