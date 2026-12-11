"""16-0 쌍둥이정리 1번: 동봉 동쪽 사면 판독(읽기만). 지금 정본의 지면 높이·윗면·나무·벚꽃·물·길·인공 블록·설치 상자를 읽어 t0_동사면.npz 로.
python -I -X utf8 t0_동사면판독.py"""
import sys, json, gzip, collections, subprocess
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(HERE.parent/'길정리'))
import b94_lib as L, b31_io as io
import scanlib as S
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
x0, z0, x1, z1 = 1540, 3540, 2079, 4079          # d1_쌍둥이판독 과 같은 상자(시안 격자와 맞춤)
V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
N, pl, tr, fl, lava, wat, nat, log_, dp = S._tabs()
names = np.array(io.REG.names)
solid = ~pl[V] & ~tr[V] & ~fl[V]
H = 383-np.argmax(solid[::-1], 0); H[~solid.any(0)] = -1
zz, xx = np.indices(H.shape)
TOP = V[np.clip(H, 0, 383), zz, xx]
yy = np.arange(384)[:, None, None]
above = yy > H[None]
water = (wat[V] & above).any(0) | wat[TOP]
cher = np.array([n.startswith('cherry_') or n == 'pink_petals' for n in N])
cherry = cher[V].any(0)
treecol = (tr[V] & above).any(0) & ~cherry
art = (~nat[V] & solid & (yy >= H[None]-2) & (yy <= H[None]+8)).any(0)
# 지면 위 단단한 것(덮인 열·처마)
over = (solid & (yy > H[None]+0)).any(0)    # H 가 맨 위 단단한 블록이라 항상 False — 자리 표시용
pathlike = np.isin(names[TOP], ['dirt_path', 'cobblestone', 'mossy_cobblestone', 'gravel', 'cobblestone_slab', 'mossy_cobblestone_slab', 'andesite_slab', 'mud_brick_slab'])
# 흙길 큰무리(정본에 씀)의 돌길 칸
Q = np.load(WS/'Editing/16-0/길정리/바뀐칸_큰무리10.npz')
stonepath = np.zeros(H.shape, bool)
for x, z in zip(Q['x'].tolist(), Q['z'].tolist()):
    if X0 <= x < X0+H.shape[1] and Z0 <= z < Z0+H.shape[0]: stonepath[z-Z0, x-X0] = True
# 설치 상자
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
inst = np.zeros(H.shape, bool); boxes = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')]
    ax0, ax1, az0, az1 = min(b[0], b[3]), max(b[0], b[3]), min(b[2], b[5]), max(b[2], b[5])
    if ax1 < X0 or ax0 >= X0+H.shape[1] or az1 < Z0 or az0 >= Z0+H.shape[0]: continue
    boxes.append([ax0, az0, ax1, az1, min(b[1], b[4]), max(b[1], b[4])])
    inst[max(0, az0-Z0):az1-Z0+1, max(0, ax0-X0):ax1-X0+1] = True
c = collections.Counter(names[TOP[(np.hypot(xx+X0-1838, zz+Z0-3787) < 190) & (xx+X0 > 1860)]].tolist())
print('동쪽 윗면', c.most_common(15))
print('나무 열', int(treecol.sum()), '벚꽃 열', int(cherry.sum()), '설치 상자', boxes)
np.savez_compressed(HERE/'t0_동사면.npz', H=(H-64).astype(np.int16), TOPN=names[TOP], water=water, cherry=cherry, tree=treecol, art=art,
                    path=(dp[TOP] | stonepath), stonepath=stonepath, inst=inst, origin=np.array([X0, Z0]))
json.dump(dict(설치상자=boxes, 윗면=c.most_common(30)), open(HERE/'t0_동사면.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
