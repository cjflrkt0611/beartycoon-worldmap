r"""16-0 던전길찾기 판독(읽기만): 정본 리전을 <N>/기준월드 에 복사하고 상자를 읽어 <N>/판독.npz(V), <N>/names.json.
python -I -X utf8 판독.py <N>   (게임이 켜져 있으면 멈춤)"""
import sys, json, shutil, hashlib, subprocess
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; WS = HERE.parents[2]; sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
N = sys.argv[1]
BOX = {'1': ((3616, 2420, 3735, 2559), ('7.4',)), '6': ((496, 2688, 607, 2791), ('0.5', '1.5'))}[N]
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
D = HERE / N / '기준월드'
for sub in ('region', 'entities'):
    (D / sub).mkdir(parents=True, exist_ok=True)
    for r in BOX[1]:
        f = L.AW / 'dimensions/minecraft/overworld' / sub / f'r.{r}.mca'
        if f.exists(): shutil.copyfile(f, D / sub / f.name); print(sub, f.name, hashlib.sha256(f.read_bytes()).hexdigest()[:16])
V, (X0, Z0) = L.read_box(*BOX[0], base=D / 'region'); print('상자', X0, Z0, V.shape)
np.savez_compressed(HERE / N / '판독.npz', V=V, X0=X0, Z0=Z0)
json.dump([str(k) for k in io.REG.keys], open(HERE / N / 'names.json', 'w', encoding='utf8'))
print('끝')
