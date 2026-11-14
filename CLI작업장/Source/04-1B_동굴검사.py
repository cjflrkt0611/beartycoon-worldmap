"""04-1B 동굴 검사(설계 편집 목록 또는 저장된 작업장 월드): 물·기포·낙하 기둥·두께·빛·걷기 시간·모양.
실행: python -I Source/04-1B_동굴검사.py 동굴1|동굴2 [world]   (world = 저장 후 작업장 월드에서 다시 읽음)"""
import sys, json, time, math
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_lib import *
from b41_check import *
from b41_restore import ground

name = sys.argv[1]; WORLD = 'world' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
meta = json.loads((ED/f'04-1B_{name}_meta.json').read_text(encoding='utf8'))
e, old, Z = load_edits(ED/f'04-1B_편집_{name}.npz')
x0, z0, x1, z1, y0, y1 = map(int, Z['box'])
V0 = load_box(x0, z0, x1, z1, y0, y1)
if WORLD:
    clear_cache = __import__('b41_vol').clear_cache; clear_cache()
    V = load_box(x0, z0, x1, z1, y0, y1, src=REGION)
    d = V != V0
    yy, zz, xx = np.nonzero(d)
    E = {(int(a), int(b_), int(c)): int(v) for a, b_, c, v in e}
    mism = sum(1 for y, z, x in zip(yy, zz, xx) if E.get((int(x+x0), int(y+y0), int(z+z0))) != int(V[y, z, x]))
    miss = len(E)-int(d.sum())
    log('저장 대조: 바뀐 칸', int(d.sum()), '편집 목록', len(E), '불일치', mism)
else:
    V = V0.copy(); V[e[:, 1]-y0, e[:, 2]-z0, e[:, 0]-x0] = e[:, 3]
    mism = None
origin = (x0, y0, z0)
class _B: pass
bb = _B(); bb.V = V0; bb.y0 = y0; bb.ny = V0.shape[0]
g0 = ground(type('B', (), dict(V=V0, y0=y0, ny=V0.shape[0]))())
P = props()
R = dict(이름=name, 저장대조_불일치=mism)
carved = np.unpackbits(np.load(ED/f'04-1B_{name}_carved.npy'))[:V.size].reshape(V.shape).astype(bool)
cave = nd.binary_dilation(carved, iterations=1)
Yg = (np.arange(V.shape[0])+y0)[:, None, None]
region = cave & (Yg <= g0[None]-1)
# 물
spill = np.zeros(V.shape, bool)
R['물'] = water_checks(V, origin)
log('물', R['물'])
# 새 물이 동굴 안에만: 바뀐 칸 중 물 칸이 carved(+1) 밖이면 실패
chg = V != V0
R['물_동굴밖새물'] = int((chg & P['water'][V] & ~cave).sum())
R['바깥물_변경'] = int((chg & P['water'][V0]).sum())
# 기포 기둥
bub = meta['bubble']
R['기포'] = bubble_check(V, origin, [tuple(c) for c in bub['cells']], bub['y0'], bub['y1'])
log('기포', R['기포'])
# 낙하 기둥
if 'crack' in meta:
    col = [(int(x+x0), int(z+z0)) for z, x in meta['crack']['col']]
    R['균열낙하기둥'] = column_clear(V, origin, col, 79, 205)
if 'drop' in meta:
    R['수직굴'] = column_clear(V, origin, [tuple(c) for c in meta['drop']['col']], meta['drop']['y0'], meta['drop']['y1'])
log('낙하', R.get('균열낙하기둥'), R.get('수직굴'))
# 뛰어내리는 자리: 아래 수직으로 빈칸 후 물(깊이)
jr = {}
for k, js in meta['jumps'].items():
    res = []
    for (x, z, qx, qz) in js:
        y = max(yy_ for (xx_, yy_, zz_, _) in meta['walk'] if xx_ == x and zz_ == z) if any(w[0] == x and w[2] == z for w in meta['walk']) else None
        if y is None: res.append('길칸없음'); continue
        yy_ = y
        while yy_ > y0 and P['air'][V[yy_-y0, qz-z0, qx-x0]]: yy_ -= 1
        depth = 0; y2 = yy_
        while P['water'][V[y2-y0, qz-z0, qx-x0]]: depth += 1; y2 -= 1
        res.append(dict(자리=(qx, y, qz), 낙하=y-yy_, 물깊이=depth))
    jr[k] = res
if 'drops' in meta:
    jr = {}
    for k, v in meta['drops'].items():
        res = []
        for (x, z) in v['칸']:
            y = v['위']+1; yy_ = y
            while yy_ > y0 and P['air'][V[yy_-y0, z-z0, x-x0]]: yy_ -= 1
            depth = 0; y2 = yy_
            while P['water'][V[y2-y0, z-z0, x-x0]]: depth += 1; y2 -= 1
            res.append(dict(자리=(x, y, z), 낙하=y-yy_, 물깊이=depth))
        jr[k] = res
R['뛰어내리기'] = jr
log('뛰어내리기', jr)
# 두께
openings = np.zeros(V.shape, bool)
for mk in meta['marks']:
    if mk[0] in ('입구', '창', '구멍'):
        x, y, z = mk[1], mk[2], mk[3]
        r_ = 14 if mk[0] in ('입구', '창') else 6
        openings[max(y-y0-6, 0):y-y0+8, max(z-z0-r_, 0):z-z0+r_+1, max(x-x0-r_, 0):x-x0+r_+1] = True
if 'crack' in meta:
    for z, x in meta['crack']['col']: openings[200-y0:, z, x] = True
R['두께'] = thickness(V, origin, g0, cave, openings)
log('두께', R['두께'])
# 빛
R['빛'], Lt = light_check(V, region)
log('빛', R['빛'])
# 걷기 시간
mx, my, mz = meta['mouth']
starts = [(mx-4, my, mz), (mx-6, my, mz), (mx, my, mz)]
goals = [tuple(meta['summit_goal'])]
T = {}
for sp, nm_ in ((4.3, '걷기'), (5.6, '달리기')):
    out, _ = walk_graph(V, y0, [(x-x0, y, z-z0) for x, y, z in starts], [(x-x0, y, z-z0) for x, y, z in goals], speed=sp)
    T[nm_] = {('정상' if k == 0 else str(k)): v['시간'] for k, v in out.items()}
    if out: T[nm_+'_경로점수'] = len(out[0]['점'])
    if nm_ == '걷기' and out: path = out[0]['점']
# 기포 없이(걷는 길만)
Vn = V.copy()
for (x, z) in bub['cells']:
    Vn[bub['y0']+1-y0:bub['y1']+1-y0, z-z0, x-x0] = S('water', level='0')
for sp, nm_ in ((4.3, '걷는길만_걷기'), (5.6, '걷는길만_달리기')):
    P = props()
    out, _ = walk_graph(Vn, y0, [(x-x0, y, z-z0) for x, y, z in starts], [(x-x0, y, z-z0) for x, y, z in goals], speed=sp)
    T[nm_] = {('정상' if k == 0 else str(k)): v['시간'] for k, v in out.items()}
R['시간'] = T
log('시간', T)
# 하강(정상 → 입구): 뛰어내리기 포함(물로 떨어짐 허용)
out, _ = walk_graph(V, y0, [(x-x0, y, z-z0) for x, y, z in goals], [(x-x0, y, z-z0) for x, y, z in starts], speed=5.6, max_drop=3)
R['하강_달리기'] = {('입구' if k == 0 else str(k)): v['시간'] for k, v in out.items()}
log('하강', R['하강_달리기'])
# 모양: 홀/방 수평 단면
air = carved & ~P['solid'][V]
R['단면모양'] = hall_shapes(air, origin, meta.get('shape_ys', []))
log('모양', R['단면모양'])
if 'path' in dir():
    np.save(ED/f'04-1B_{name}_경로.npy', np.array(path))
(QA/f'04-1B_{name}_검사{"_저장후" if WORLD else ""}.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
