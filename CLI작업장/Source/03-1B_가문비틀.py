"""툰드라(owner 4)의 기존 가문비 나무를 찾아 틀(상대 좌표 블록 목록)로 저장한다. 월드는 읽기만 한다.
출력: Editing/03-1B_가문비틀.json
실행: python -I Source/03-1B_가문비틀.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b31_io import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
own = np.load(WS/'참고/01_owner_W05.npz')['mask']
found = []
for rz in (1, 2, 3):
    for rx in (6, 7, 8):
        raw = (REGION/f'r.{rx}.{rz}.mca').read_bytes()
        for i in range(0, 1024, 3):
            b = payload(raw, i)
            if b is None: continue
            _, root = parse(b)
            cx, cz = gint(root, 'xPos'), gint(root, 'zPos')
            if own[cz*16+8, cx*16+8] != 4: continue
            v = chunk_volume(root)
            names = np.array(REG.names, dtype=object)
            logm = np.vectorize(lambda n: n == 'spruce_log')(names)[v]
            leafm = np.vectorize(lambda n: n == 'spruce_leaves')(names)[v]
            # 줄기 밑동: 통나무 아래가 통나무·잎이 아닌 칸
            for lz in range(3, 13):
                for lx in range(3, 13):
                    col = logm[:, lz, lx]
                    ys = np.nonzero(col)[0]
                    if len(ys) < 5: continue
                    y0 = ys.min()
                    if logm[y0-1, lz, lx] or leafm[y0-1, lz, lx]: continue
                    if logm[:, lz-3:lz+4, lx-3:lx+4].sum() != len(ys): continue   # 이웃 줄기 없음(한 그루)
                    sub = (logm | leafm)[y0:y0+40, lz-3:lz+4, lx-3:lx+4]
                    lab, n = ndi.label(sub, structure=np.ones((3, 3, 3)))
                    k = lab[0, 3, 3]
                    comp = lab == k
                    # 틀이 7x7 상자 가장자리에 닿으면(잘림) 버린다
                    if comp[:, 0, :].any() or comp[:, -1, :].any() or comp[:, :, 0].any() or comp[:, :, -1].any(): continue
                    blocks = []
                    for (yy, zz, xx) in zip(*np.nonzero(comp)):
                        blocks.append([int(xx-3), int(yy), int(zz-3), REG.keys[int(v[y0+yy, lz-3+zz, lx-3+xx])]])
                    nleaf = sum('leaves' in b_[3] for b_ in blocks)
                    if nleaf < 20: continue
                    found.append(dict(위치=[cx*16+lx, int(y0-64), cz*16+lz], 줄기=int(len(ys)), 잎=nleaf, 블록=blocks))
        if len(found) >= 40: break
    if len(found) >= 40: break
found.sort(key=lambda t: t['줄기'])
pick = [found[int(q*(len(found)-1))] for q in (0.1, 0.35, 0.6, 0.85)] if len(found) >= 4 else found
(WS/'Editing/03-1B_가문비틀.json').write_text(json.dumps(dict(찾은수=len(found), 틀=pick), ensure_ascii=False), encoding='utf8')
print('찾음', len(found), '틀', [(t['위치'], t['줄기'], t['잎']) for t in pick])
