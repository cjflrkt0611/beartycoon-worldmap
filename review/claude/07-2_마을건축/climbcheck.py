"""위층 오르기 검사(11/25 사용자 "풍차·탑 등 1층 이상 계단·사다리가 쓰인 건축물은 전부 올라갈 수 있는지, 블록으로 막힌 곳 없게").

바깥 땅에서 걸어서(한 칸 오르내림 = 계단) + 사다리를 타고 닿는 칸(passcheck.walk_reach)으로
- 위층 방: windowplan 방(닫힌 안쪽, 같은 높이) 중 바닥 y≥2 이고 6칸↑·머리 높이 2↑ 인데 한 칸도 닿지 않는 방
- 사다리: 사다리 줄의 맨 아래 칸에 닿지 못함(올라갈 수 없음) / 맨 위에서 나갈 곳 없음(passcheck.ladder_issues)
- 계단: 계단 줄(위아래로 이어진 계단 블록)의 맨 위 발 칸에 닿지 못함
report(B) -> {'위층방': n, '못닿는방': [...], '사다리': [...], '계단': [...]}
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '07-1_경유구조물'))
from collections import deque
import passcheck as PC
from entrycheck import passable, nm


FURN = ('_bed', 'chest', 'barrel', 'crafting_table', 'bookshelf', 'furnace', 'smoker', 'anvil', 'lectern', 'loom', 'cartography',
        'smithing', 'brewing_stand', 'cauldron', '_carpet', 'potted_', 'composter', 'grindstone', 'stonecutter', 'bell', 'decorated_pot')


def stair_runs(B):
    """계단 블록을 위로 이어진 줄로(한 칸 오르면서 옆으로 1칸) 묶어, 줄마다 맨 위 계단 칸."""
    st = {p for p, s in B.items() if s and nm(s).endswith('_stairs') and 'half=top' not in s and p[1] >= 0}
    seen = set(); runs = []
    for p in sorted(st, key=lambda q: q[1]):
        if p in seen:
            continue
        comp = []; dq = deque([p]); seen.add(p)
        while dq:
            c = dq.popleft(); comp.append(c)
            x, y, z = c
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
                for dy in (1, -1, 0):
                    q = (x + dx, y + dy, z + dz)
                    if q in st and q not in seen and (dy != 0 or (dx, dz) != (0, 0)):
                        if dy == 0 and abs(dx) + abs(dz) == 1:
                            continue                                    # 같은 높이 옆 계단(넓은 계단)은 따로 묶지 않음
                        seen.add(q); dq.append(q)
        ys = [c[1] for c in comp]
        if max(ys) - min(ys) >= 2:
            runs.append(comp)
    return runs


def report(B, rooms_too=True):
    from schemlib import Build
    import windowplan as W
    reach = PC.walk_reach(B)
    b = Build('c', 1); b.b = B
    ctx = W.Ctx(b) if rooms_too else None
    rooms = [c for c in W._rooms(b, ctx) if len(c) >= 6] if rooms_too else []
    upper = []
    bad_rooms = []
    for comp in rooms:
        y = comp[0][1]
        if y < 2:
            continue
        if max(W._clear_h(B, x, y, z, cap=6) for (x, _, z) in comp) < 2:
            continue
        # 살림이 놓인 층만(사람이 쓰는 층): 침대·상자·통·작업대·책장·화로·모루·독서대·카펫·화분 등. 지붕 밑 빈 공간·조각 속 빈칸은 뺌
        furn = sum(1 for (x, _, z) in comp for yy in (y, y + 1)
                   if any(t in (B.get((x, yy, z)) or '') for t in FURN) and 'moss_carpet' not in (B.get((x, yy, z)) or ''))
        if furn == 0:
            continue
        upper.append(comp)
        if not any(c in reach for c in comp):
            bad_rooms.append((comp[len(comp) // 2], len(comp), furn))
    lad = []
    for (x, z, f, run) in PC.ladders(B):
        if len(run) < 2:
            continue
        bot = (x, run[0], z)
        if bot not in reach and not any((x, yy, z) in reach for yy in run):
            lad.append((bot, '사다리에 못 닿음'))
    for (where, what, cell, s) in PC.ladder_issues(B):
        lad.append((where, what))
    sta = []
    for comp in stair_runs(B):
        top = max(comp, key=lambda c: c[1])
        foot = (top[0], top[1] + 1, top[2])
        bottom = min(comp, key=lambda c: c[1])
        start_ok = any((bottom[0] + dx, bottom[1], bottom[2] + dz) in reach for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))             or (bottom[0], bottom[1] + 1, bottom[2]) in reach
        covered = sum(1 for c in comp if any(not passable(B.get((c[0], c[1] + k, c[2]))) for k in range(2, 9))) >= len(comp) / 2
        if not covered:
            continue                                                    # 하늘 아래 계단 줄 = 돔·지붕·피라미드 겉면 장식 계단(오르는 길 아님)
        ty = top[1]
        landing = sum(1 for dx in range(-3, 4) for dz in range(-3, 4)
                      if (B.get((top[0] + dx, ty, top[2] + dz)) or '').split('[')[0].endswith(('_planks', '_slab', 'bricks', 'stone', 'tiles'))
                      and 'stairs' not in (B.get((top[0] + dx, ty, top[2] + dz)) or '')
                      and passable(B.get((top[0] + dx, ty + 1, top[2] + dz))))
        if landing < 4:
            continue                                                    # 꼭대기에 내려설 바닥(층참)이 없는 장식 계단 단
        if start_ok and foot not in reach and not any((c[0], c[1] + 1, c[2]) in reach for c in comp if c[1] >= top[1] - 1):
            sta.append((top, '계단 꼭대기에 못 닿음', len(comp)))
    return {'위층방': len(upper), '못닿는방': bad_rooms, '사다리': lad, '계단': sta}


if __name__ == '__main__':
    import json, os, pickle, sys
    src, outp = sys.argv[1], sys.argv[2]
    only = set(sys.argv[3:])
    shard = None
    if only and next(iter(only)).startswith('shard='):
        shard = tuple(map(int, next(iter(only))[6:].split('/'))); only = set()
    res = {}
    fs = sorted(f for f in os.listdir(src) if f.endswith('.pkl'))
    for i, f in enumerate(fs):
        k = f[:-4]
        if (only and k not in only) or (shard and i % shard[1] != shard[0]):
            continue
        B = pickle.load(open(os.path.join(src, f), 'rb'))['b']
        try:
            r = report(B, rooms_too=len(B) <= 60000)
            if len(B) > 60000:
                r['큰배치'] = '방 검사 생략(사다리·계단만)'
        except Exception as e:
            r = {'오류': repr(e)}
        res[k] = r
        print(k, {a: (len(v) if isinstance(v, list) else v) for a, v in r.items()}, flush=True)
    json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)


def open_pockets(b, rounds=6):
    """11/25: 사다리가 문 없는 닫힌 칸에 갇혀 있으면(바깥·다른 방에서 못 닿음) 그 칸 둘레 벽 중 너머가 닿는 곳에 문을 낸다
    (벽 두께 1 = 문, 2–3 = 두 칸 높이 통로). 모서리 기둥·유리·문 자리는 피함. 반환: 낸 문 수."""
    from entrycheck import passable
    B = b.b
    made = 0
    D = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
    for _ in range(rounds):
        R = PC.walk_reach(B)
        target = None
        for (x, z, f, run) in PC.ladders(B):
            if any((x, y, z) in R for y in run):
                continue
            target = (x, run[0], z)
            break
        if not target:
            break
        x0, y, z0 = target
        pocket = {target}; dq = deque([target])
        while dq:
            c = dq.popleft()
            for dx, dz in D:
                q = (c[0] + dx, y, c[2] + dz)
                if q not in pocket and passable(B.get(q)) and passable(B.get((q[0], y + 1, q[2]))) and len(pocket) < 30000:
                    pocket.add(q); dq.append(q)
        best = None
        xs = [p[0] for p in B]; zs = [p[2] for p in B]
        cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2      # 11/26 B: 면 가운데 축
        for c in pocket:
            for (dx, dz), face in D.items():
                for t in (1, 2, 3):
                    ws = [(c[0] + dx * k, y, c[2] + dz * k) for k in range(1, t + 1)]
                    beyond = (c[0] + dx * (t + 1), y, c[2] + dz * (t + 1))
                    if any(w in pocket or passable(B.get(w)) for w in ws):
                        break
                    # 11/26 B: 원래 입구 바닥에 돌무더기 반블록이 놓여 머리가 막힌 경우 → 새 문 대신 그 반블록만 걷음
                    # (망루 B: rubble 반블록이 남쪽 입구를 막아 동쪽 벽에 비대칭 문이 뚫렸음)
                    w0 = ws[0]
                    s0 = B.get(w0) or ''
                    reopen = (t == 1 and s0.split('[')[0].endswith('_slab') and 'type=double' not in s0 and 'type=top' not in s0
                              and passable(B.get((w0[0], y + 1, w0[2]))) and beyond in R)
                    if reopen:
                        score = (0, 1, 0, 0, abs(c[0] - x0) + abs(c[2] - z0))
                        if best is None or score < best[0]:
                            best = (score, ws, face, t, True)
                        break
                    bad = False
                    for w in ws:
                        for yy in (y, y + 1):
                            s = B.get((w[0], yy, w[2])) or ''
                            if 'glass' in s or '_door' in s or 'ladder' in s or passable(s):
                                bad = True
                            for ax, az in D:                            # 사다리·덩굴이 기댄 벽은 뚫지 않음
                                if any(t in (B.get((w[0] + ax, yy, w[2] + az)) or '') for t in ('ladder', 'vine', 'torch')):
                                    bad = True
                        if y > 0 and passable(B.get((w[0], y - 1, w[2]))):
                            bad = True
                    if bad or beyond not in R:
                        continue
                    # 모서리가 아닌 곳(옆 벽이 이어짐) 우선, 얇은 벽 우선
                    sx, sz = abs(dz), abs(dx)
                    side = sum(not passable(B.get((ws[0][0] + sx * k, y, ws[0][2] + sz * k))) for k in (1, -1))
                    u, cu = (ws[0][2], cz) if dx else (ws[0][0], cx)
                    # 11/26 B: 대칭 면이면 가운데 축 문 우선(작은 건물만 — 큰 배치는 전체 축이 안쪽 방과 무관)
                    off_axis = 0 if (len(B) > 60000 or abs(u - cu) < 0.75) else 1
                    score = (1, t, off_axis, -side, abs(c[0] - x0) + abs(c[2] - z0))
                    if best is None or score < best[0]:
                        best = (score, ws, face, t, False)
                    break
        if not best:
            break
        _, ws, face, t, reopen = best
        if reopen:
            B.pop(ws[0], None)
            made += 1
            continue
        fdx, fdz = [k for k, v in D.items() if v == face][0]            # 문 앞뒤 발밑(땅 높이면 바닥 돌)
        for q in (ws[0][0] - fdx, ws[-1][0] + fdx), :
            pass
        for k in range(0, t + 2):
            q = (ws[0][0] + fdx * (k - 1), y - 1, ws[0][2] + fdz * (k - 1))
            if passable(B.get(q)):
                B[q] = 'stone_bricks'
        if t == 1:
            w = ws[0]
            B[w] = f'spruce_door[facing={face},half=lower,hinge=left,open=false,powered=false]'
            B[(w[0], y + 1, w[2])] = f'spruce_door[facing={face},half=upper,hinge=left,open=false,powered=false]'
        else:
            for w in ws:
                B.pop(w, None); B.pop((w[0], y + 1, w[2]), None)
        made += 1
    return made


def fix_stair_tops(b):
    """지붕 아래(실내) 계단 줄이 아래에서 닿는데 꼭대기 다음 칸이 막혀 있으면, 오르는 쪽 칸의 발·머리 두 칸을 비운다
    (유리·문은 건드리지 않음). 반환: 비운 칸 수."""
    from entrycheck import passable
    B = b.b
    n = 0
    r = report(B, rooms_too=False)
    F = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
    for (top, what, _) in r['계단']:
        x, y, z = top
        s = B.get(top) or ''
        f = s.split('facing=')[1].split(',')[0].split(']')[0] if 'facing=' in s else None
        if f not in F:
            continue
        dx, dz = F[f]
        for yy in (y + 1, y + 2, y + 3):                                # 꼭대기 계단 위 머리 공간
            c = (x, yy, z)
            if yy < y + 3 and c in B and not passable(B[c]) and 'glass' not in B[c] and '_door' not in B[c]:
                B.pop(c); n += 1
        for yy in (y + 1, y + 2):                                       # 오르는 쪽 다음 칸
            c = (x + dx, yy, z + dz)
            if c in B and not passable(B[c]) and 'glass' not in B[c] and '_door' not in B[c]:
                B.pop(c); n += 1
    return n
