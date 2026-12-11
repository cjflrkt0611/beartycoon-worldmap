"""학원 자리 찾기(읽기만): 넓은 판독에서 땅 위 인공 블록이 가장 높이 솟은 무리를 찾아 마을 집까지 거리를 잰다."""
import sys, json, pickle, subprocess
from pathlib import Path
import numpy as np
from scipy import ndimage
HERE = Path(__file__).parent
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C0
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임 켜짐')
O = (1500, 4060)
A = C0.read_area(O[0], O[1], 2300, 4900, log=lambda *a: None)
art = A['art'] & (np.maximum(A['vy'], A['hg']) >= 85)
lab, n = ndimage.label(ndimage.binary_dilation(art, iterations=3))
P = pickle.load(open(HERE/'늪마을_새블록.pkl', 'rb'))
out = []
for i in range(1, n+1):
    m = (lab == i) & art
    if m.sum() < 40: continue
    zz, xx = np.nonzero(m)
    top = int(A['vy'][m].max()); cx, cz = int(xx.mean())+O[0], int(zz.mean())+O[1]
    d = min(((cx-(b[0]+b[2])/2)**2+(cz-(b[1]+b[3])/2)**2)**.5 for b in P['house_box'].values())
    out.append(dict(가운데=(cx, cz), 범위=(int(xx.min())+O[0], int(zz.min())+O[1], int(xx.max())+O[0], int(zz.max())+O[1]), 칸=int(m.sum()), 맨위Y=top, 가장가까운집거리=round(d)))
out.sort(key=lambda r: -r['칸'])
for r in out[:8]: print(r)
json.dump(out[:8], open(HERE/'학원찾기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
