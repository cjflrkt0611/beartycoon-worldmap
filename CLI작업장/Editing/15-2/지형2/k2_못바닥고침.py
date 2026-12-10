# 빈1 못 바닥: 물 밑에 잠긴 돌 칸(바위 무더기)을 진흙으로. 물 위로 나온 바위는 그대로.
# 사용: python -I -X utf8 k2_못바닥고침.py 보기|쓰기
import sys, json, time, shutil, subprocess, collections
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
import b31_io as io
MODE = sys.argv[1]
HERE = Path(__file__).parent
s = np.load(HERE/'빈1_2판'/'설계.npz'); NEW = s['NEW'].astype(int); WLV = s['WLV']; BX0, BZ0 = [int(v) for v in s['origin']]
P = WLV > -999
zz, xx = np.nonzero(P)
x0, x1, z0, z1 = BX0+xx.min()-2, BX0+xx.max()+2, BZ0+zz.min()-2, BZ0+zz.max()+2
ROCKS = ('stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'tuff')
def nm_(i): return io.REG.names[i].split('[')[0]
def fix(V, RX0, RZ0):
    MU = io.REG.get('minecraft:mud'); c = collections.Counter(); pts = []
    for z, x in zip(zz, xx):
        X, Z = BX0+x, BZ0+z; nw = NEW[z, x]; lv = int(WLV[z, x])
        if nw >= lv: continue                         # 물 위로 나온 바위
        b = V[nw+64, Z-RZ0, X-RX0]
        if nm_(b) in ROCKS and nm_(V[nw+65, Z-RZ0, X-RX0]) == 'water':
            c[nm_(b)] += 1; V[nw+64, Z-RZ0, X-RX0] = MU; pts.append((int(X), int(Z)))
    return c, pts
V, (RX0, RZ0) = L.read_box(x0, z0, x1, z1); V0 = V.copy()
c, pts = fix(V, RX0, RZ0)
print('바꿀 칸', dict(c), len(pts), pts[:6])
if MODE != '쓰기': sys.exit(0)
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
LOCK = ROOT/'handoff/교신/세계잠금.md'; tag = '가운데빈1_못바닥'
if any('BearTycoon_W07_건축배치' in l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and '세계 |' not in l): sys.exit('다른 잠금 줄이 있어 쓰지 않음')
regs = sorted({(x >> 9, z >> 9) for x in (x0, x1) for z in (z0, z1)})
bk = WS/f'백업/15-2/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
for a, b in regs:
    f_ = L.AR/f'r.{a}.{b}.mca'
    if f_.exists() and not (bk/f_.name).exists(): shutil.copy2(f_, bk/f_.name)
if len(list(bk.glob('*.mca'))) < len(regs): sys.exit('백업 개수 부족')
LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | Max 15-2 | {time.strftime("%m-%d %H:%M")} | {tag} |\n', encoding='utf8')
try:
    L.write_box(V, V0, (RX0, RZ0), log=lambda *a: None)
    V2, _ = L.read_box(x0, z0, x1, z1); bad = int((V2 != V).sum())
finally:
    LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {tag} |' not in l)+'\n', encoding='utf8')
res = dict(바꾼칸=dict(c), 칸수=len(pts), 다시읽기불일치=bad, 백업=str(bk), 리전=[f'r.{a}.{b}.mca' for a, b in regs])
json.dump(res, open(WS/'QA/15-2'/(tag+'_write.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(res)
