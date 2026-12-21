"""22-2 소품 독립 검토 1: 세계 읽기만. 마을마다 소품 둘레를 읽어 문제 칸을 뽑는다."""
import sys, json, math, collections
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io, scan151
QA = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\22-2')
OUT = Path(__file__).parent
VILS = ['로비', '사막', '바람천막', '바람유목', '스팀', '설원']
WOOD = {'로비': 'oak', '사막': 'acacia', '바람천막': 'spruce', '바람유목': 'spruce', '스팀': 'dark_oak', '설원': 'spruce'}
WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'bamboo', 'crimson', 'warped', 'pale_oak')
PATHN = ('dirt_path', 'cobblestone', 'mossy_cobblestone', 'cobblestone_slab', 'mossy_cobblestone_slab', 'andesite_slab', 'stone_brick_slab', 'cut_red_sandstone',
         'smooth_sandstone', 'polished_basalt', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'polished_andesite', 'bricks', 'mud_bricks', 'gravel', 'packed_mud', 'coarse_dirt')
nm = lambda s: s.split('[')[0].split(':')[-1]
def props(s):
    if '[' not in s: return {}
    return dict(p.split('=') for p in s.split('[')[1].rstrip(']').split(','))
def norm(s):
    s = s if s.startswith('minecraft:') else 'minecraft:' + s
    return nm(s) + str(sorted(props(s).items()))

R = {}
allrep = {}
for v in VILS:
    lst = json.load(open(QA/f'{v}.json', encoding='utf8'))
    sm = json.load(open(QA/f'{v}_요약.json', encoding='utf8'))
    xs = [e['x'] for e in lst]; zs = [e['z'] for e in lst]
    x0, z0, x1, z1 = min(xs) - 24, min(zs) - 24, max(xs) + 24, max(zs) + 24
    V, (ox, oz) = L.read_box(x0, z0, x1, z1); T = scan151.tables(); K = list(io.REG.keys)
    N = np.array([nm(s) for s in K] + [''] * (len(T['air']) - len(K)))
    def S(x, y, z): return K[V[y + 64, z - oz, x - ox]]
    def I(x, y, z): return V[y + 64, z - oz, x - ox]
    def soft(x, y, z):
        i = I(x, y, z); return bool(T['air'][i] or T['plant'][i] or T['fluid'][i] or K[i].startswith('minecraft:snow['))
    rep = collections.defaultdict(list)
    # A. 쓰인 값 일치
    mism = [e for e in lst if norm(S(e['x'], e['y'], e['z'])) != norm(e['후']) and not (nm(e['후']) == 'air' and T['air'][I(e['x'], e['y'], e['z'])])]
    rep['A_불일치'] = [(e['x'], e['y'], e['z'], e['후'], S(e['x'], e['y'], e['z'])) for e in mism[:20]]
    rep['A_불일치수'] = len(mism)
    placed = sm['놓음']
    # 칸을 소품에 나눔
    own = collections.defaultdict(list); trail = []
    for e in lst:
        best = min(placed, key=lambda p: (p['x'] - e['x']) ** 2 + (p['z'] - e['z']) ** 2) if placed else None
        d = math.hypot(best['x'] - e['x'], best['z'] - e['z']) if best else 99
        if d <= 8 and e['y'] >= best['y'] - 3: own[(best['소품'], best['x'], best['y'], best['z'])].append(e)
        else: trail.append(e)
    rep['소품밖칸'] = len(trail)
    for p in placed:
        key = (p['소품'], p['x'], p['y'], p['z']); cells = own[key]; y0 = p['y']
        body = [e for e in cells if nm(e['후']) != 'air' and e['y'] >= y0]
        under = [e for e in cells if nm(e['후']) != 'air' and e['y'] < y0]
        bset = {(e['x'], e['y'], e['z']) for e in body + under}
        cols = {(e['x'], e['z']) for e in body}
        tag = f"{p['소품']}@{p['x']},{p['y']},{p['z']}"
        # 1. 바닥 아래
        for e in body:
            if e['y'] == y0 or (e['x'], e['y'] - 1, e['z']) not in bset:
                if soft(e['x'], e['y'] - 1, e['z']) and (e['x'], e['y'] - 1, e['z']) not in bset:
                    rep['1_아래빔'].append((tag, e['x'], e['y'], e['z'], nm(e['후']), S(e['x'], e['y'] - 1, e['z'])))
        # 5. 떨어지는 블록
        for e in body + under:
            if scan151.FALL(nm(e['후'])) and soft(e['x'], e['y'] - 1, e['z']):
                rep['5_낙하'].append((tag, e['x'], e['y'], e['z'], nm(e['후'])))
        # 2. 문·계단·길: 둘레 2칸
        xs_ = [c[0] for c in cols]; zs_ = [c[1] for c in cols]
        for x in range(min(xs_) - 2, max(xs_) + 3):
            for z in range(min(zs_) - 2, max(zs_) + 3):
                for y in range(y0 - 2, y0 + 4):
                    if (x, y, z) in bset: continue
                    n = N[I(x, y, z)]
                    if n.endswith('_door') or n.endswith('_stairs') or n == 'ladder':
                        dmin = min(max(abs(x - a), abs(z - b)) for a, b in cols)
                        rep['2_문계단근처'].append((tag, x, y, z, S(x, y, z).replace('minecraft:', ''), dmin))
        for (x, z) in cols:
            n = N[I(x, y0 - 1, z)]
            if n in PATHN and (x, y0 - 1, z) not in bset: rep['2_길위'].append((tag, x, y0 - 1, z, n))
        # 3. 물·용암 옆
        for e in body + under:
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)):
                q = (e['x'] + dx, e['y'] + dy, e['z'] + dz)
                if q in bset: continue
                if T['fluid'][I(*q)]: rep['3_물옆'].append((tag, *q, S(*q)))
        water = [e for e in under if nm(e['후']) == 'water']
        for w in water:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (w['x'] + dx, w['y'], w['z'] + dz)
                if soft(*q) and not T['fluid'][I(*q)]: rep['3_물샘'].append((tag, *q, S(*q)))
            if soft(w['x'], w['y'] - 1, w['z']): rep['3_물샘'].append((tag, w['x'], w['y'] - 1, w['z'], 'below'))
        farm = [e for e in under if nm(e['후']) == 'farmland']
        for f in farm:
            ok = any(abs(f['x'] - w['x']) <= 4 and abs(f['z'] - w['z']) <= 4 and w['y'] in (f['y'], f['y'] + 1) for w in water)
            if not ok: rep['3_밭물멀다'].append((tag, f['x'], f['y'], f['z']))
            up = N[I(f['x'], f['y'] + 1, f['z'])]
            if up not in ('wheat', 'carrots', 'potatoes', 'beetroots', 'air'): rep['3_밭위'].append((tag, f['x'], f['y'] + 1, f['z'], up))
            if up == 'air': rep['3_밭위빔'].append((tag, f['x'], f['y'] + 1, f['z']))
            if not T['air'][I(f['x'], f['y'] + 1, f['z'])] and not up in ('wheat', 'carrots', 'potatoes'): pass
        # 4. 방향
        for e in body:
            n = nm(e['후']); pr = props(e['후'])
            if n == 'lantern' and pr.get('hanging') == 'false':
                b = S(e['x'], e['y'] - 1, e['z']); bp = props(b)
                bad = nm(b).endswith('_slab') and bp.get('type') == 'bottom'
                rep['4_등불받침'].append((tag, e['x'], e['y'], e['z'], b.replace('minecraft:', ''), '받침없음(아래 반블록)' if bad else 'ok'))
            if n == 'lantern' and pr.get('hanging') == 'true':
                rep['4_걸이등'].append((tag, e['x'], e['y'], e['z'], S(e['x'], e['y'] + 1, e['z'])))
            if n.endswith('_stairs'):
                rep['4_계단'].append((tag, e['x'], e['y'], e['z'], pr.get('facing'), p['돌림']))
            if n.endswith('_fence_gate'):
                rep['4_울타리문'].append((tag, e['x'], e['y'], e['z'], pr.get('facing'), p['돌림'],
                                     nm(S(e['x'] + 1, e['y'], e['z'])), nm(S(e['x'] - 1, e['y'], e['z'])), nm(S(e['x'], e['y'], e['z'] + 1)), nm(S(e['x'], e['y'], e['z'] - 1))))
            if n.endswith('_trapdoor'):
                rep['4_다락문'].append((tag, e['x'], e['y'], e['z'], pr.get('facing'), pr.get('open'), p['돌림']))
            if n in ('campfire',):
                rep['4_모닥불'].append((tag, e['x'], e['y'], e['z'], e['후'], S(e['x'], e['y'] + 1, e['z'])))
            # 7. 재질
            for w in WOODS:
                if n.startswith(w + '_') or n.startswith('stripped_' + w + '_'):
                    if w != WOOD[v] and not (w == 'oak' and n == 'oak_log'):
                        rep['7_재질'].append((tag, e['x'], e['y'], e['z'], n))
        # 7. 절벽·굴·덮개
        hs = []
        ring = set()
        for x in range(min(xs_) - 3, max(xs_) + 4):
            for z in range(min(zs_) - 3, max(zs_) + 4):
                if (x, z) in cols: continue
                col = V[:, z - oz, x - ox]
                sol = ~(T['air'] | T['plant'] | T['fluid'] | T['leaf'])[col]
                sol[:] = sol
                top = 383 - int(np.argmax(sol[::-1])) - 64
                hs.append(top)
                if T['fluid'][col[top + 1 + 64]] if top + 65 < 384 else False: ring.add((x, z, 'water'))
        drop = (y0 - 1) - min(hs); rise = max(hs) - (y0 - 1)
        cover = 0
        for (x, z) in cols:
            ytop = max(e['y'] for e in body if (e['x'], e['z']) == (x, z))
            col = V[ytop + 65:ytop + 65 + 40, z - oz, x - ox]
            if (~(T['air'] | T['plant'] | T['leaf'])[col]).any(): cover += 1
        rep['7_둘레'].append((tag, p['앵커'], 'drop', drop, 'rise', rise, '덮인열', cover, '/', len(cols), '물둘레', len(ring)))
    # 7. 소품 간 거리
    for i, a in enumerate(placed):
        for b in placed[i + 1:]:
            d = math.hypot(a['x'] - b['x'], a['z'] - b['z'])
            if d < 9: rep['7_가까움'].append((a['소품'], a['x'], a['z'], b['소품'], b['x'], b['z'], round(d, 1)))
    # 6. 오솔길
    if v == '설원':
        TR = ('coarse_dirt', 'dirt_path', 'podzol', 'packed_mud')
        tc = {(e['x'], e['z']): e['y'] for e in trail if nm(e['후']) in TR}
        rep['6_길칸'] = len(tc)
        seen = set(); comps = []
        for c in tc:
            if c in seen: continue
            st = [c]; seen.add(c); comp = []
            while st:
                a = st.pop(); comp.append(a)
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        q = (a[0] + dx, a[1] + dz)
                        if q in tc and q not in seen: seen.add(q); st.append(q)
            comps.append(comp)
        rep['6_덩이'] = sorted([len(c) for c in comps], reverse=True)
        # 덩이 사이 틈(눈 남긴 칸 포함해 두 칸 안이면 이어진 것으로)
        big = [c for c in comps if len(c) >= 5]
        rep['6_작은덩이'] = [(c[0], len(c)) for c in comps if len(c) < 5]
        dh = []
        for (x, z), y in tc.items():
            for dx, dz in ((1, 0), (0, 1)):
                q = (x + dx, z + dz)
                if q in tc and abs(tc[q] - y) > 1: dh.append((x, y, z, tc[q]))
        rep['6_높이차2이상'] = dh[:20]; rep['6_높이차2이상수'] = len(dh)
        snow = []; plant = []; tops = []
        for (x, z), y in tc.items():
            a = S(x, y + 1, z)
            if a.startswith('minecraft:snow['): snow.append((x, y + 1, z, a))
            elif T['plant'][I(x, y + 1, z)]: plant.append((x, y + 1, z, a))
            elif not T['air'][I(x, y + 1, z)]: tops.append((x, y + 1, z, a))
            if S(x, y, z) != 'minecraft:' + nm(S(x, y, z)) and nm(S(x, y, z)) not in TR: pass
        rep['6_위눈'] = snow[:20]; rep['6_위눈수'] = len(snow); rep['6_위풀'] = plant[:20]; rep['6_위풀수'] = len(plant); rep['6_위기타'] = tops[:20]
        # 눈 겹 뜸: 걷어낸 칸 둘레의 눈 겹 아래가 공기
        fl = []
        for (x, z), y in tc.items():
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for yy in range(y - 1, y + 4):
                        if S(x + dx, yy, z + dz).startswith('minecraft:snow[') and soft(x + dx, yy - 1, z + dz) and not S(x + dx, yy - 1, z + dz).startswith('minecraft:snow['):
                            fl.append((x + dx, yy, z + dz, S(x + dx, yy - 1, z + dz)))
        rep['6_눈뜸'] = sorted(set(fl))[:20]; rep['6_눈뜸수'] = len(set(fl))
        # 길 칸 위로 남은 키 큰 풀 윗동 / 2칸 위 칸
        half = []
        for e in trail:
            if nm(e['후']) == 'air':
                up = S(e['x'], e['y'] + 1, e['z'])
                if 'half=upper' in up: half.append((e['x'], e['y'] + 1, e['z'], up))
        rep['6_윗동남음'] = half
        # 다른 오솔길 재질 아닌 바뀐 칸
        rep['6_기타칸'] = collections.Counter(nm(e['후']) for e in trail if nm(e['후']) not in TR)
        # 끝점(문 앞)까지 닿는지
        ends = [(3744, 415), (3719, 414), (3770, 402), (3734, 376), (3792, 328)]
        rep['6_끝점거리'] = [(e_, round(min(math.hypot(e_[0] - a, e_[1] - b) for a, b in tc), 1)) for e_ in ends]
    allrep[v] = dict(rep)
    print(v, {k: (len(vv) if isinstance(vv, list) else vv) for k, vv in rep.items()})
json.dump(allrep, open(OUT/'검토1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0, default=str)
