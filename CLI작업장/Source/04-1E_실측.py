"""04-1E 실측: 두 고원의 '바깥 공기까지 거리'(옛 동굴 칸은 바위로 본 3D 거리)와 지면, 2배 동굴 자리 여유를 잰다. 월드 쓰기 없음.
출력: Editing/04-1E_실측_{1,2}.npz (dout(uint8, y,z,x), g(지면), box), QA/04-1E_실측.json
실행: python -I Source/04-1E_실측.py"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_restore import *
BKE = WS/'백업/04-1E'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
OUT = {}
def old_cave_mask(b, part):
    e, old, Z = load_edits(ED/f'04-1B_편집_{part}.npz')
    tag = Z['tag']
    m = np.zeros(b.V.shape, bool)
    sel = tag != 9
    xs, ys, zs = e[sel, 0]-b.x0, e[sel, 1]-b.y0, e[sel, 2]-b.z0
    ok = (xs >= 0) & (xs < b.nx) & (ys >= 0) & (ys < b.ny) & (zs >= 0) & (zs < b.nz)
    m[ys[ok], zs[ok], xs[ok]] = True
    return m

for name, part, box in (('1', '동굴1', (4236, 1800, 4620, 2110, 64, 240)), ('2', '동굴2', (5230, 2040, 5620, 2330, 64, 240))):
    b = Box(name, *box, src=BKE)
    P = props()
    cave = old_cave_mask(b, part)
    sol = P['solid'][b.V] & ~P['plant'][b.V] | cave
    # 바깥 공기 = 고체 아닌 칸 중 상자 테두리·하늘에 닿는 덩어리
    emp = ~sol
    lab, n = nd.label(emp)
    border = set(np.unique(lab[-1]).tolist()) | set(np.unique(lab[:, 0]).tolist()) | set(np.unique(lab[:, -1]).tolist()) | set(np.unique(lab[:, :, 0]).tolist()) | set(np.unique(lab[:, :, -1]).tolist())
    border.discard(0)
    outside = np.isin(lab, list(border))
    dout = nd.distance_transform_edt(~outside)
    g = ground(b, np.where(cave, S('stone'), b.V))
    np.savez_compressed(ED/f'04-1E_실측_{name}.npz', dout=np.clip(dout, 0, 255).astype(np.uint8), g=g, box=np.array(box), cave=np.packbits(cave))
    # 층별 고원 단면 요약: dout>=8 영역의 경계 상자, 면적
    rows = {}
    for y in range(72, 232, 8):
        iy = y-b.y0
        m = dout[iy] >= 8
        if m.any():
            zz, xx = np.nonzero(m)
            rows[y] = dict(면적8=int(m.sum()), X=(int(xx.min()+b.x0), int(xx.max()+b.x0)), Z=(int(zz.min()+b.z0), int(zz.max()+b.z0)))
    OUT[name] = dict(상자=box, 층=rows, 옛동굴칸=int(cave.sum()), 지면최고=int(g.max()))
    log(name, OUT[name])
(QA/'04-1E_실측.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
