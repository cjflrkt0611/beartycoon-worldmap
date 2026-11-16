"""06-7 출구 → 다리·이웃 고원 시야(읽기만, 저장 월드): 출구 눈높이에서 다리 상판 열(실제 맨 위 Y)·이웃 고원 윗면 점까지 직선이 지형/나무에 막히는지.
→ QA/06-7_다리시야.json
실행: python -I Source/06-7_다리시야.py"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache
QA = WS/'QA'; REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
CFG = {'1': dict(bridge=(4658, 1891, 4731, 1898), nbr=(4740, 1820, 4900, 1980), nbr_name='중앙 고원 서쪽 가장자리'),
       '2': dict(bridge=(5273, 1940, 5284, 2097), nbr=(4950, 1720, 5140, 1900), nbr_name='중앙 고원 남동쪽 가장자리')}
OUT = {}
for p, C in CFG.items():
    J = json.loads((QA/f'06-7_동굴{p}_검사_저장후.json').read_text(encoding='utf8'))
    J0 = json.loads((QA/f'06-7_동굴{p}_검사_저장후.json').read_text(encoding='utf8'))
    res = {}
    for tag, ex in (('전(06-5 출구)', J['정상점']['전']), ('후(06-7 출구)', J['정상점']['후'])):
        eye = np.array([ex[0]+0.5, ex[1]+1.62, ex[2]+0.5])
        bx0, bz0, bx1, bz1 = C['bridge']; nx0, nz0, nx1, nz1 = C['nbr']
        X0 = min(ex[0], bx0, nx0)-2; Z0 = min(ex[2], bz0, nz0)-2; X1 = max(ex[0], bx1, nx1)+3; Z1 = max(ex[2], bz1, nz1)+3
        V = load_box(X0, Z0, X1, Z1, 150, 262, src=WS/'백업/06-7' if tag.startswith('전') else REGION, fallback=REGION); clear_cache()
        P = props()
        terr = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]; tree = P['leaf'][V] | P['log'][V]
        art = P['art'][V]
        # 다리 상판 점: 상자 안 인공 블록 열의 맨 위
        tg = []
        cols = art[:, bz0-Z0:bz1-Z0, bx0-X0:bx1-X0].any(0)
        zz, xx = np.nonzero(cols)
        for z, x in list(zip(zz, xx))[::5]:
            y = int(np.nonzero(art[:, z+bz0-Z0, x+bx0-X0])[0].max())+150
            tg.append(('다리', x+bx0, y+1, z+bz0))
        g = np.where(terr.any(0), V.shape[0]-1-np.argmax(terr[::-1], 0)+150, 0)
        sub = g[nz0-Z0:nz1-Z0, nx0-X0:nx1-X0]
        zz, xx = np.nonzero(sub >= 225)
        for z, x in list(zip(zz, xx))[::97]:
            tg.append(('이웃고원', x+nx0, int(sub[z, x])+1, z+nz0))
        cnt = {}
        for kind, x, y, z in tg:
            tgt = np.array([x+0.5, y+0.5, z+0.5])
            n = int(np.linalg.norm(tgt-eye)*3)
            ht = ha = False
            for t in np.linspace(0.01, 0.995, n):
                pt = eye+(tgt-eye)*t
                ix, iy, iz = int(math.floor(pt[0]))-X0, int(math.floor(pt[1]))-150, int(math.floor(pt[2]))-Z0
                if not (0 <= iy < V.shape[0]): continue
                if terr[iy, iz, ix] or (art[iy, iz, ix] and t < 0.97 and kind == '이웃고원'): ht = ha = True; break
                if tree[iy, iz, ix]: ha = True
            c = cnt.setdefault(kind, dict(점=0, 지형만_보임=0, 나무까지_보임=0))
            c['점'] += 1; c['지형만_보임'] += (not ht); c['나무까지_보임'] += (not ha)
        res[tag] = dict(눈높이=[round(float(v), 1) for v in eye], **cnt)
    OUT[p] = dict(이웃고원=C['nbr_name'], **res)
    print(p, OUT[p])
(QA/'06-7_다리시야.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
