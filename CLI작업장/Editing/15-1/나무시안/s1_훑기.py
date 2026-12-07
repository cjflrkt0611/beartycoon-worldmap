"""15-1 나무 시안 1단계: 후보 지역마다 정본(읽기만)을 읽어 128×128 창별 나무 수를 세고 시안 자리를 고른다.
실행: python -I -X utf8 s1_훑기.py [지역이름 ...]  → 훑기_<지역>.json"""
import sys, json, re
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
OUT = Path(__file__).resolve().parent
# 지역: 중심(x,z), 반경(읽을 반쪽 폭)
CAND = {
    '엘프숲': (1040, 2880, 240), '황혼숲': (2300, 1150, 260), '툰드라': (4150, 800, 340), '로비둘레': (3150, 3150, 340),
    '가운데들': (2700, 1700, 260), '쌍둥이늪': (1760, 4700, 240), '화산둘레': (1000, 1500, 560), '사막오아시스': (5170, 3040, 160),
    '아칼라': (3720, 4420, 180), '멜레멜레': (3830, 5080, 180), '버려진섬': (3260, 4480, 180), '늪넓게': (1750, 4400, 450), '엘프서쪽': (800, 2880, 200),
}
INST = []
for ln in open(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad\install.txt', encoding='utf-8'):
    p = ln.split()
    try: INST.append([int(v) for v in p[-6:-2]])
    except ValueError: pass
def kinds():
    N = io.REG.names
    log = np.array([(n.endswith('_log') or n.endswith('_wood') or n.endswith('_stem') or n.endswith('_hyphae')) and 'stripped' not in n for n in N])
    leaf = np.array([n.endswith('_leaves') for n in N])
    return log, leaf
if __name__ == '__main__':
    only = sys.argv[1:]
    for name, (cx, cz, r) in CAND.items():
        if only and name not in only: continue
        x0, z0, x1, z1 = cx-r, cz-r, cx+r-1, cz+r-1
        V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
        log, leaf = kinds()
        LG = log[V]; LF = leaf[V]
        lab, n = nd.label(LG, structure=np.ones((3, 3, 3)))
        sl = nd.find_objects(lab)
        trees = []; spec = {}
        for i, s in enumerate(sl):
            if s is None: continue
            ys, zs, xs = s
            m = lab[s] == i+1
            bid = V[s][m]; nm = io.REG.names[np.bincount(bid).argmax()]
            spec[nm] = spec.get(nm, 0)+1
            trees.append((xs.start+xs.stop)//2 + X0)
            trees[-1] = ((xs.start+xs.stop)//2+X0, (zs.start+zs.stop)//2+Z0, ys.stop-ys.start, nm)
        # 창별 나무 수(16칸 걸음), 설치 상자 겹침 제외
        res = []
        for wz in range(z0, z1-127, 16):
            for wx in range(x0, x1-127, 16):
                c = sum(1 for t in trees if wx <= t[0] < wx+128 and wz <= t[1] < wz+128)
                ov = sum(1 for b in INST if not (b[2] < wx or b[0] > wx+127 or b[3] < wz or b[1] > wz+127))
                res.append((c, ov, wx, wz))
        res.sort(reverse=True)
        top = [r_ for r_ in res if r_[1] == 0][:5]
        leafc = {}
        u, c = np.unique(V[LF], return_counts=True)
        for a, b in zip(u, c): leafc[io.REG.names[a]] = leafc.get(io.REG.names[a], 0)+int(b)
        info = dict(지역=name, 상자=[x0, z0, x1, z1], 줄기덩어리=len(trees), 줄기종류=spec, 잎종류=leafc, 좋은창=top, 겹치는창최대=res[:3])
        json.dump(info, open(OUT/f'훑기_{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(name, len(trees), spec, leafc, '창', top[:3], flush=True)
        del V, LG, LF, lab
