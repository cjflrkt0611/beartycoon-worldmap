"""12-3 시안 검사: building-qa 스킬의 check09·climbcheck + 12-0 덧검사(ref_12-0 사본) + 사다리 길이·꼭대기 걷기·반복 겹침·대표 건물 배율.
python -I -X utf8 chk.py  → 검사.json, 검사표.md(이 폴더)"""
import sys, os, json, pickle, glob, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'ref_12-0'))
from common import *  # noqa
import check09, climbcheck, passcheck as PC, entrycheck  # noqa
import work, work2  # noqa  (12-0 검사 스크립트 사본)
import sim as b1  # noqa  (12-0 b1.py 의 겹침 식)

KEYS = [('az_alchemy_v2', 'bt_az_alchemy_시안'), ('az_shop_obs_v2', 'bt_az_shop_obsidian_시안'), ('aka_beacon', 'bt_aka_beacon_시안'),
        ('vol_stack', 'bt_vol_stack_시안')]
TOP = {'aka_beacon': (4, -7, 42), 'vol_stack': (2, -4, 72)}                   # 꼭대기 마루 칸 (x, z, 발 높이×2)


def hm_of(B):
    hm = {}
    for (x, y, z), s in B.items():
        if y >= 0 and ((x, z) not in hm or y > hm[(x, z)]):
            hm[(x, z)] = y
    xs = [p[0] for p in hm]; zs = [p[1] for p in hm]
    return [[x - min(xs), z - min(zs), h] for (x, z), h in hm.items()], max(xs) - min(xs) + 1, max(zs) - min(zs) + 1, max(hm.values()) + 1


res = {}
for key, fname in KEYS:
    B = schemlib.read_schem(os.path.join(HERE, 'schem', fname + '.schem'))    # 저장한 설계도를 다시 읽어 검사
    snap = pickle.load(open(os.path.join(HERE, 'snap', key + '.pkl'), 'rb'))
    r = {'설계도와 스냅숏 같음': B == {k: schemlib.bare(v) for k, v in snap['b'].items()}}
    c = check09.check(dict(B), key)
    r['check09'] = c
    cr = climbcheck.report(B)
    r['오르기'] = {k: (len(v) if isinstance(v, list) else v) for k, v in cr.items()}
    r['오르기예'] = {k: v[:3] for k, v in cr.items() if isinstance(v, list) and v}
    ymax = max(p[1] for p in B)
    j, two, up = work.door_extra(B, ymax)
    r['문 앞뒤 둘째 칸 막힘'] = two; r['위층 바깥문 발판 없음'] = up
    r['바깥문 점프 없이 못 닿음'] = work2.door_jump(B)
    r['사다리 위치'] = work.ladder_extra(B)
    low, high, nroom, cells = work.room_heights(B)
    r['층고 3 미만'] = low; r['층고 7 초과'] = high; r['방 수'] = nroom
    r['계단 위치'] = work.stair_extra(B, cells)
    runs = [len(run) for (_, _, _, run) in PC.ladders(B)]
    r['사다리 가장 긴 줄'] = max(runs) if runs else 0
    R = work2.nojump_reach(B)
    W = PC.walk_reach(B)
    r['점프 없이 닿는 가장 높은 발 높이'] = max(h for (_, _, h) in R) / 2
    r['한 칸 점프로 닿는 가장 높은 발 높이'] = max(y for (_, y, _) in W)
    if key in TOP:
        r['꼭대기 마루에 점프 없이 닿음'] = TOP[key] in R
    r['문 수'] = len(entrycheck.doors(B))
    hm, wx, wz, h = hm_of(B)
    r['크기(동서·남북·높이)'] = [wx, wz, h]; r['블록'] = len(B)
    r['_hm'] = hm
    res[key] = r

# ② 반복 겹침: 12-0 과 같은 식(b1.sim) 으로 아즈텍 기존 건물과 비교
az_keys = sorted(os.path.basename(p)[:-6] for p in glob.glob(os.path.join(ED, '10-1', 'schem', 'bt_az_*.schem')))
AZ = {k: hm_of(load(k)) for k in az_keys}
for key in ('az_alchemy_v2', 'az_shop_obs_v2'):
    out = []
    for k, (hm, wx, wz, h) in AZ.items():
        iou, m, t = b1.sim(res[key]['_hm'], hm)
        out.append((round(iou, 2), round(m, 2), k, [wx, wz, h]))
    out.sort(reverse=True)
    res[key]['기존 아즈텍과 바닥 겹침 상위'] = out[:5]
iou, m, t = b1.sim(res['az_alchemy_v2']['_hm'], res['az_shop_obs_v2']['_hm'])
res['az_alchemy_v2']['시안 둘 사이 겹침'] = [round(iou, 2), round(m, 2)]
old = {}
ks = ['bt_az_alchemy', 'bt_az_house_m', 'bt_az_shop_obsidian']
for i, a in enumerate(ks):
    for c in ks[i + 1:]:
        iou, m, t = b1.sim(AZ[a][0], AZ[c][0])
        old[a + ' ↔ ' + c] = [round(iou, 2), round(m, 2)]
res['기존 3채 서로 겹침(다시 잼)'] = old

# ③ 대표 건물 배율: 마을 기존 건물 높이·폭 중간값과 비교(12-0 식: 1.7배↑ = 대표 후보)
for key, pat in (('aka_beacon', 'bt_aka_*'), ('vol_stack', 'bt_vol_v*')):
    hs, ws, names = [], [], []
    for p in sorted(glob.glob(os.path.join(SCH, pat + '.schem'))):
        k = os.path.basename(p)[:-6]
        hm, wx, wz, h = hm_of(load(k))
        hs.append(h); ws.append(max(wx, wz)); names.append((k, h, max(wx, wz)))
    r = res[key]
    h = r['크기(동서·남북·높이)'][2]
    r['마을 기존 건물(높이·폭)'] = names
    r['높이 ÷ 기존 중간값'] = round(h / statistics.median(hs), 2)
    r['높이 ÷ 기존 최고'] = round(h / max(hs), 2)
for r in res.values():
    if isinstance(r, dict):
        r.pop('_hm', None)
json.dump(res, open(os.path.join(HERE, '검사.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
for k, r in res.items():
    print('=====', k)
    print(json.dumps(r, ensure_ascii=False, default=str)[:2600])
