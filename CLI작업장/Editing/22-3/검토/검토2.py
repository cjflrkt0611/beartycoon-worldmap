"""22-3 독립 검토 2(읽기만): 건물별 남은 옛 재료(섞임), 같은 건물끼리 차이, 다른 건물 상자와 겹침.
python -X utf8 검토2.py > 검토2_출력.txt"""
import sys, json, collections, math
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sys.path.insert(0, str(WS / 'Source')); sys.path.insert(0, str(WS / 'Editing/22-0'))
import b31_io as io, b94_lib as L
import 건물대조 as G
D = json.load(open(WS / 'Editing/22-3/건물칸.json', encoding='utf8'))
V = json.load(open(WS / 'QA/22-3/변형.json', encoding='utf8'))
S = json.load(open(WS / 'QA/22-3/변형_요약.json', encoding='utf8'))
NEW = {(e['x'], e['y'], e['z']): e['후'] for e in V}
nm = lambda s: s.split('[')[0].split(':')[-1]
cellof = {}
for k, r in D.items():
    for x, y, z, s in r['칸']:
        cellof.setdefault((x, y, z), []).append(k)
# 변형 칸이 어느 건물에 속하는지(겹침)
multi = [p for p in NEW if len(cellof.get(p, [])) != 1]
print('변형 칸 중 건물칸에 없거나 둘 이상 건물에 속함', len(multi), multi[:10])

# 건물별 재료 표(지금 상태)
mat = {}
for k, r in D.items():
    c = collections.Counter()
    for x, y, z, s in r['칸']: c[nm(NEW.get((x, y, z), s))] += 1
    mat[k] = c
FAM = {
    'dark_oak': lambda n: 'dark_oak' in n, 'cobblestone': lambda n: 'cobblestone' in n, 'deepslate_tile': lambda n: 'deepslate_tile' in n,
    'bricks(붉은)': lambda n: n in ('bricks', 'brick_stairs', 'brick_slab', 'brick_wall'), 'red_천': lambda n: n.startswith('red_'), 'black_천': lambda n: n.startswith('black_'),
    'copper_안바뀜': lambda n: ('copper' in n or 'lightning_rod' in n) and not any(t in n for t in ('exposed', 'weathered', 'oxidized')),
}
CHECK = {'22': ['bricks(붉은)', 'copper_안바뀜'], '26': ['cobblestone', 'copper_안바뀜'], '128': ['bricks(붉은)', 'copper_안바뀜'],
         '120': ['bricks(붉은)', 'copper_안바뀜'], '121': ['copper_안바뀜'], '122': ['copper_안바뀜'], '123': ['dark_oak', 'copper_안바뀜'], '134': ['bricks(붉은)', 'copper_안바뀜'],
         '135': ['dark_oak', 'copper_안바뀜'], '138': ['dark_oak', 'copper_안바뀜'], '139': ['dark_oak', 'deepslate_tile', 'copper_안바뀜']}
for k in ('62', '63', '64', '65', '66'): CHECK[k] = ['dark_oak', 'red_천']
for k in ('156', '157', '159', '160', '161'): CHECK[k] = ['dark_oak', 'red_천', 'black_천']
CHECK['158'] = ['dark_oak', 'red_천', 'black_천']
print('\n[4] 건물별 남은 옛 재료(바꾼 계열인데 안 바뀐 것)')
for k, fams in CHECK.items():
    left = {f: {n: c for n, c in mat[k].items() if FAM[f](n)} for f in fams}
    left = {f: v for f, v in left.items() if v}
    print(f'  {k} {D[k]["이름"]} ({S[k]["변형"]}) @{D[k]["상자"][:3]}: {left if left else "없음"}')
print('\n[4] 건물별 재료 상위(지금)')
for k in D:
    print(f'  {k} {D[k]["이름"]} {S.get(k, {}).get("변형")}: {mat[k].most_common(12)}')
# 남은 옛 재료 칸 좌표 예시
print('\n[4] 남은 옛 재료 칸 예시')
for k, fams in CHECK.items():
    ex = collections.defaultdict(list)
    for x, y, z, s in D[k]['칸']:
        n = nm(NEW.get((x, y, z), s))
        for f in fams:
            if FAM[f](n) and f != 'copper_안바뀜': ex[(f, n)].append((x, y, z))
    for (f, n), ps in ex.items(): print(f'  {k} {n} {len(ps)}칸 예 {ps[:4]}')

# 5. 같은 건물끼리 차이
print('\n[5] 같은 이름 건물 쌍: 거리, 같은 상대 자리 칸 중 재료 다른 비율')
by = collections.defaultdict(list)
for k, r in D.items(): by[r['이름']].append(k)
def rel(k):
    r = D[k]; x0, y0, z0 = r['상자'][:3]
    return {(x - x0, y - y0, z - z0): nm(NEW.get((x, y, z), s)) for x, y, z, s in r['칸']}, r['돌림']
for lab, ks in by.items():
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a, b = ks[i], ks[j]
            pa, pb = D[a]['상자'], D[b]['상자']
            d = math.hypot(pa[0] - pb[0], pa[2] - pb[2])
            ra, ka = rel(a); rb, kb = rel(b)
            if ka != kb or not (set(ra) & set(rb)):
                # 돌림 다르면 재료 분포로 비교
                ca, cb = mat[a], mat[b]
                tot = sum(ca.values()) + sum(cb.values()); same = sum(min(ca[n], cb[n]) for n in ca) * 2
                print(f'  {lab} {a}-{b} 거리 {d:.0f} 돌림 {ka}/{kb} 분포겹침 {same / tot:.0%}')
                continue
            com = set(ra) & set(rb); diff = sum(ra[p] != rb[p] for p in com)
            print(f'  {lab} {a}-{b} 거리 {d:.0f} 공통칸 {len(com)} 재료다름 {diff / len(com):.0%}')

# 6. 다른 설치 건물 상자와 겹침
print('\n[6] 변형 칸이 다른 설치 기록 상자 안에 있는지')
ents = G.log_entries(); hits = collections.Counter(); mine = {}
for i, d in enumerate(ents):
    if not d.get('box'): continue
    b = d['box']
    mine[i] = (d.get('label'), min(b['x1'], b['x2']), max(b['x1'], b['x2']), min(b['y1'], b['y2']), max(b['y1'], b['y2']), min(b['z1'], b['z2']), max(b['z1'], b['z2']))
own = {}
for k, r in D.items():
    for x, y, z, s in r['칸']: own[(x, y, z)] = int(k)
for p in NEW:
    x, y, z = p
    for i, (lab, a, b, c, d2, e, f) in mine.items():
        if i == own[p]: continue
        if a <= x <= b and e <= z <= f and c - 2 <= y <= d2 + 2: hits[(own[p], i, lab)] += 1
print(' ', dict(hits) if hits else '없음')
