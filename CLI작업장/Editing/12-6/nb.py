import sys, importlib.util
sys.dont_write_bytecode = True
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
C.DST = C.ROOT / '월드/정본작업본_12-6/region'
for src in (True, False):
    B = C.Box(1730, 3780, 1756, 3802, 200, 262, src=src).analyze()
    print('전' if src else '후', '서는 높이(지면+1), x1730..1755')
    for z in range(3782, 3800):
        print(z, ' '.join(f'{int(v)+1 - 200:2d}' for v in B.g[z - 3780]))
