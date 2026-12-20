"""기운 줄기 거르기: 원목 밑면 높이와 틈 깊이를 각각 평면으로 맞춤. 밑면이 0.5칸/칸 넘게 한 방향으로 올라가고(설명률 0.72↑), 틈도 같은 쪽으로 0.45칸/칸 넘게 깊어지고, 끝이 더 높이 이어지면(오름 0.28↑) 기운 줄기."""
import json, collections; from pathlib import Path; import numpy as np
Q = Path(__file__).resolve().parents[2]/'QA/20-0'; M = json.load(open(Q/'메울무리.json', encoding='utf8')); cnt = collections.Counter(); keep = []; out = []
for m in M:
    D = collections.Counter((c[0], c[2]) for c in m['칸'])
    if len(D) < 4: out.append(m); m['까닭'] = '메울 열 4 미만'; continue
    top = {}
    for x, y, z, *_ in m['칸']: top[(x, z)] = max(top.get((x, z), -99), y+1)
    P = np.array([(x, z, 1) for x, z in D], float); P[:, :2] -= P[:, :2].mean(0); d = np.array(list(D.values()), float); t = np.array([top[k] for k in D], float)
    k = np.linalg.lstsq(P, d, rcond=None)[0]; q = np.linalg.lstsq(P, t, rcond=None)[0]; r2 = 1-((t-P@q)**2).sum()/max(((t-t.mean())**2).sum(), 1e-9); sy = float(np.hypot(*q[:2])); same = float(k[:2]@q[:2])/max(sy, 1e-9); m['기울기'] = round(sy, 2); m['설명률'] = round(float(r2), 2); m['깊어짐'] = round(same, 2)
    if sy >= .5 and r2 >= .72 and same >= .45 and m['오름'] >= .28: m['까닭'] = '기운 줄기'; out.append(m)
    else: keep.append(m)
F = {}
for m in keep:
    for x, y, z, a, b in m['칸']: F[(x, y, z)] = dict(x=x, y=y, z=z, 전=a, 후=b)
json.dump(list(F.values()), open(Q/'고칠_뻗은뿌리.json', 'w', encoding='utf8'), ensure_ascii=False); json.dump(dict(뺌=out, 메움=keep), open(Q/'메울무리_나눔.json', 'w', encoding='utf8'), ensure_ascii=False)
print('메움', len(keep), '무리', len({tuple(m['나무']) for m in keep}), '나무', len(F), '칸 | 뺌', collections.Counter(m['까닭'] for m in out), sum(len(m['칸']) for m in out), '칸')
for n in ('533', '545', '747', '877', '826', '1015', '1233', '2393', '5501', '4129', '983', '2343'):
    for m in M:
        if abs(np.mean([c[0] for c in m['칸']])-int(n)) < 1.2: print(n, m['오름'], m.get('기울기'), m.get('설명률'), m.get('까닭', '메움'))
