"""16-0 설계시안: 정본 판독(읽기만) → 판독_<이름>.npz
python -I -X utf8 c1_판독.py <이름> x0 z0 x1 z1"""
import sys, time, subprocess
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있어 읽지 않음')
name = sys.argv[1]; x0, z0, x1, z1 = [int(v) for v in sys.argv[2:6]]
t0 = time.time()
o = C.read_area(x0, z0, x1, z1, log=lambda *a: print(f'[{time.time()-t0:5.0f}s]', *a, flush=True))
np.savez_compressed(C.HERE/f'판독_{name}.npz', box=np.array([x0, z0, x1, z1]), names=np.array(C.io.REG.names), keys=np.array(C.io.REG.keys), **o)
print('끝', name, f'{time.time()-t0:.0f}s')
