r"""16-0 던전길찾기 7호 판독(읽기만): 정본 r.5.8·r.6.8 을 기준월드에 복사, 상자를 판독.npz·names.json 으로.
python -I -X utf8 판독7.py   (게임이 켜져 있으면 멈춤)"""
import sys, json, shutil, hashlib, subprocess
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
D = HERE / '기준월드'
for sub in ('region', 'entities'):
    (D / sub).mkdir(parents=True, exist_ok=True)
    for r in ('5.8', '6.8'):
        f = L.AW / 'dimensions/minecraft/overworld' / sub / f'r.{r}.mca'
        if f.exists(): shutil.copyfile(f, D / sub / f.name); print(sub, f.name, hashlib.sha256(f.read_bytes()).hexdigest()[:16])
V, (X0, Z0) = L.read_box(3000, 4276, 3095, 4370, base=D / 'region'); print('상자', X0, Z0, V.shape)
np.savez_compressed(HERE / '판독.npz', V=V, X0=X0, Z0=Z0)
json.dump([str(k) for k in io.REG.keys], open(HERE / 'names.json', 'w', encoding='utf8'))
print('끝')
