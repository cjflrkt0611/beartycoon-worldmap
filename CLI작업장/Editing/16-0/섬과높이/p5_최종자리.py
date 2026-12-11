# 안별 최종 자리(섬마다 dx, dz, 회전)를 정해 최종자리.json 으로 둔다(계산만).
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
src = (HERE/'p1_서쪽배치계산.py').read_text(encoding='utf8').split('out = dict(GAP=GAP')[0]
ns = {'__file__': str(HERE/'p1_서쪽배치계산.py'), '__name__': 'p1x'}
exec(compile(src, 'p1', 'exec'), ns)
P = ns['P']; IS = ns['IS']; evaluate = ns['evaluate']; best_x_nocarve = ns['best_x_nocarve']; best_inside = ns['best_inside']
def pick(cands, key): return sorted([c for c in cands if c], key=key)[0]
def to_move(name, r):
    cx, cz = P.center(IS[name]); return dict(섬=name, dx=int(round(r['cx']-cx)), dz=int(round(r['cz']-cz)), 회전=r['k']*90, k=r['k'], 중심=[r['cx'], r['cz']], x범위=r['x범위'], z범위=r['z범위'],
                                            깎을땅칸=r['깎을땅칸'], 깎을받침칸=r['깎을받침칸'], 맵밖칸=r['맵밖칸'], 본토까지=r['본토까지'])
OUT = {}
# 안1: 해안 그대로(깎기 0), 경계 넓힘 — 멜레멜레 중심 z 2870±90, 아칼라는 그 남쪽 몸통 사이 90–130
M = pick([best_x_nocarve('멜레멜레', k, cz) for k in range(4) for cz in range(2780, 2961, 30)], lambda r: (r['맵밖칸'], abs(r['cz']-2870)))
Ac = []
for k in range(4):
    for cz in range(3300, 3781, 20):
        r = best_x_nocarve('아칼라', k, cz)
        if r and 90 <= r['z범위'][0]-M['z범위'][1] <= 130: Ac.append(r)
A = pick(Ac, lambda r: r['맵밖칸'])
OUT['안1'] = [to_move('멜레멜레', M), to_move('아칼라', A)]
# 안2: 경계 그대로(x ≥ 24), 해안 깎기 — 깎을 땅 최소
M2 = pick([best_inside('멜레멜레', k, cz, 24) for k in range(4) for cz in range(2780, 2961, 30)], lambda r: (r['보호침범칸'], r['깎을땅칸']))
Ac = []
for k in range(4):
    for cz in range(3300, 3781, 20):
        r = best_inside('아칼라', k, cz, 24)
        if 90 <= r['z범위'][0]-M2['z범위'][1] <= 400: Ac.append(r)
A2 = pick(Ac, lambda r: (r['보호침범칸'], r['깎을땅칸']))
OUT['안2'] = [to_move('멜레멜레', M2), to_move('아칼라', A2)]
# 안3: 경계 256칸(x ≥ −160, 경계와 96칸 띄움) + 해안 조금 깎기
M3 = pick([best_inside('멜레멜레', k, cz, -160) for k in range(4) for cz in range(2780, 2961, 30)], lambda r: (r['보호침범칸'], r['깎을땅칸']))
Ac = []
for k in range(4):
    for cz in range(3300, 3781, 20):
        r = best_inside('아칼라', k, cz, -160)
        if 90 <= r['z범위'][0]-M3['z범위'][1] <= 400: Ac.append(r)
A3 = pick(Ac, lambda r: (r['보호침범칸'], r['깎을땅칸'], r['cz']))
OUT['안3'] = [to_move('멜레멜레', M3), to_move('아칼라', A3)]
# 안4(참고): 경계·해안 그대로, 깎기 0 — 멜레멜레는 들어가는 가장 북쪽, 아칼라는 그 남쪽
M4 = None
for cz in range(2800, 5000, 20):
    c = [best_inside('멜레멜레', k, cz, 24) for k in range(4)]; c = [r for r in c if r['깎을받침칸'] == 0]
    if c: M4 = sorted(c, key=lambda r: r['cx'])[0]; break
A4 = None
for cz in range(M4['z범위'][1]+200, 5400, 20):
    c = [best_inside('아칼라', k, cz, 24) for k in range(4)]; c = [r for r in c if r['깎을받침칸'] == 0 and r['z범위'][0]-M4['z범위'][1] >= 90]
    if c: A4 = sorted(c, key=lambda r: r['cx'])[0]; break
OUT['안4'] = [to_move('멜레멜레', M4), to_move('아칼라', A4)]
# (가) 쌍둥이: p4 결과
tw = json.load(open(HERE/'쌍둥이배치_계산.json', encoding='utf8'))
def tw_moves(r):
    return [dict(섬='버려진', dx=r['버려진']['dx'], dz=r['버려진']['dz'], 회전=r['버려진']['k']*90, k=r['버려진']['k']),
            dict(섬='포니', dx=r['포니']['dx'], dz=r['포니']['dz'], 회전=r['포니']['k']*90, k=r['포니']['k']), dict(땅사이최소=r['땅사이최소'], 해협해안길이=r['해협해안길이'], 겹침=r['겹침'])]
for t in ('T1', 'T2', 'T3'): OUT[t] = tw_moves(tw[t][0])
json.dump(OUT, open(HERE/'최종자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k, v in OUT.items(): print(k, json.dumps(v, ensure_ascii=False))
