"""03-2A 구성 조사(읽기만): W별·지역별 나무 종류와 바닥 재질 원자료 분포 → 3분류 규칙을 정하는 근거.
출력: QA/03-2A_구성조사.json
"""
from pathlib import Path
import json, numpy as np
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; QA = WS/'QA'
d = np.load(ED/'03-2A_판독.npz'); g = d['g']; gid = d['gid']; cov = d['cov']; fl = d['fl']; bio = d['bio']
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
bnames = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8'))
t = np.load(ED/'03-2A_나무.npz')
own = np.load(ROOT/'통합월드_W07/Editing/01_owner_W05.npz')['mask']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
land = fl <= g
# 바닥 키: 지반 블록, 지반 위가 눈층이면 snow_layer
snowcov = np.array([n == 'snow' for n in names]); litter = np.array([n == 'leaf_litter' for n in names])
fkey = gid.astype(np.int32).copy()
SN = len(names); LT = SN+1
fkey[snowcov[cov]] = SN; fkey[litter[cov]] = LT
fn = names+['눈층(snow)', '낙엽(leaf_litter)']
out = {}
def summarize(sel, nm):
    tsel = sel[t['z'], t['x']]
    keys = [f"{names[t['log'][i]]}|{names[t['leaf'][i]] if t['leaf'][i] >= 0 else '수관없음'}|{bnames[t['bio'][i]]}" for i in np.nonzero(tsel)[0]]
    v, c = np.unique(keys, return_counts=True); o = np.argsort(-c)[:16]
    m = sel & land
    fv, fc = np.unique(fkey[m], return_counts=True); fo = np.argsort(-fc)[:18]
    bv, bc = np.unique(bio[m], return_counts=True); bo = np.argsort(-bc)[:10]
    tot = int(m.sum())
    out[nm] = dict(육지열=tot, 그루=int(tsel.sum()), 천칸당=round(tsel.sum()/max(tot, 1)*1000, 2),
                   나무={v[i]: int(c[i]) for i in o},
                   바닥={fn[fv[i]]: round(fc[i]/tot*100, 1) for i in fo},
                   바이옴={bnames[bv[i]]: round(bc[i]/tot*100, 1) for i in bo})
for i in range(1, 12): summarize(wz == i, f'W{i}')
for r, nm in {1: '화산', 2: '엘프', 3: '황혼', 4: '툰드라', 5: '바람', 6: '로비', 7: '사막', 12: '쌍둥이산·늪'}.items():
    summarize(own == r, nm)
(QA/'03-2A_구성조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for k, v in out.items():
    print('==', k, v['육지열'], '그루', v['그루'], v['천칸당'])
    print('  나무', list(v['나무'].items())[:8])
    print('  바닥', list(v['바닥'].items())[:12])
    print('  바이옴', list(v['바이옴'].items())[:6])
