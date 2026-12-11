"""16-0 늪마을 1: 정본 판독(읽기만). 상자 x1820..2139, z4070..4409, y40..135 블록을 판독_늪마을.npz(블록 상태 글자 목록 + 번호 배열)로.
게임(javaw)이 켜져 있으면 읽지 않는다."""
import sys, subprocess, time
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
import b94_lib as L
HERE = Path(__file__).parent
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있어 읽지 않음')
X0, Z0, X1, Z1 = 1820, 4070, 2139, 4409
Y0, Y1 = 40, 135
t = time.time()
V, (OX, OZ) = L.read_box(X0, Z0, X1, Z1)
V = V[Y0+64:Y1+65, Z0-OZ:Z1-OZ+1, X0-OX:X1-OX+1]
u, inv = np.unique(V, return_inverse=True)
keys = np.array([io.REG.keys[i] for i in u])
np.savez_compressed(HERE/'판독_늪마을.npz', v=inv.reshape(V.shape).astype(np.uint16), keys=keys, box=np.array([X0, Z0, X1, Z1, Y0, Y1]),
                    when=np.array(time.strftime('%Y-%m-%d %H:%M')))
print('판독', V.shape, '블록 종류', len(keys), f'{time.time()-t:.0f}s')
