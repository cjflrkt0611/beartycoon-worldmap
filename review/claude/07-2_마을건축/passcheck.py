"""통행 검사·보수(11/21 사용자 "모든 건물의 입구와 사다리를 통한 통행을 방해하고 있지 않은지 검토·수정").

- 문: entrycheck.door_issues(문 앞뒤 두 칸 높이·발밑·바깥에서 걸어서 닿는지)
- 사다리: 사다리 줄마다
  ① 타는 칸: 사다리 칸 위로 이어지는 칸이 사다리이거나 지나갈 수 있어야 함
  ② 꼭대기: 꼭대기 위 두 칸으로 올라 나가거나, 꼭대기 높이 옆 칸으로 내려설 수 있어야 함
  ③ 바닥: 맨 아래 사다리 앞(사다리가 보는 쪽) 두 칸이 비어 들어갈 수 있어야 함
fix_passage(b): 막은 블록이 장식(등·사슬·가구·화분·꽃·통·상자·반블록 소품 등)이면 치우고, 구조(벽·바닥)면
  문 앞뒤·사다리 위 구멍만큼만 비움(사다리 위 바닥은 한 칸 구멍). 반환: (고친 수, 남은 문제 목록)
"""
from collections import deque
from entrycheck import door_issues, passable, D4, nm, _bounds

DECOR = ('lantern', 'chain', 'candle', 'torch', 'flower_pot', 'potted', 'barrel', 'chest', 'crafting_table', 'furnace', 'smoker',
         'blast_furnace', 'cauldron', 'brewing_stand', 'lectern', 'loom', 'composter', 'bed', 'hay_block', 'decorated_pot',
         'bookshelf', 'anvil', 'grindstone', 'stonecutter', 'smithing_table', 'cartography_table', 'fletching_table', 'bell',
         'campfire', 'fence', 'pressure_plate', 'carpet', 'cobweb', 'sea_pickle', 'skull', 'head', 'cake', 'jukebox', 'note_block',
         'beehive', 'azalea', 'moss_carpet', 'leaves', 'vine', 'lily_pad', 'end_rod', 'iron_bars', 'amethyst_cluster')
FACING_IN = {'north': (0, 1), 'south': (0, -1), 'east': (-1, 0), 'west': (1, 0)}     # 사다리가 붙은 벽 쪽(사다리 facing 반대)


def ladders(blocks):
    cols = {}
    for (x, y, z), s in blocks.items():
        if s is not None and nm(s) == 'ladder':
            f = s.split('facing=')[1].split(',')[0].split(']')[0] if 'facing=' in s else 'north'
            cols.setdefault((x, z, f), []).append(y)
    out = []
    for (x, z, f), ys in cols.items():
        ys.sort()
        run = [ys[0]]
        for y in ys[1:]:
            if y == run[-1] + 1:
                run.append(y)
            else:
                out.append((x, z, f, run)); run = [y]
        out.append((x, z, f, run))
    return out


def stand(blocks, x, y, z):
    """발·머리 칸이 비고 발밑이 막힘. y=0 이고 밑이 비면 월드 땅 위로 봄."""
    if not (passable(blocks.get((x, y, z))) and passable(blocks.get((x, y + 1, z)))):
        return False
    below = blocks.get((x, y - 1, z))
    return (y == 0 and below is None) or not passable(below)


def walk_reach(blocks):
    """바깥 땅에서 걸어서(한 칸 오르내림) + 사다리를 타고 닿는 칸."""
    x0, x1, y0, y1, z0, z1 = _bounds(blocks)
    lad = {p for p, s in blocks.items() if nm(s) == 'ladder'}
    seen = set(); q = deque()
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            q.append((x, 0, z))
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            q.append((x, 0, z))
    while q:
        c = q.popleft()
        if c in seen:
            continue
        x, y, z = c
        if not (x0 <= x <= x1 and z0 <= z <= z1 and y0 <= y <= y1):
            continue
        on_ladder = c in lad
        if not (stand(blocks, x, y, z) or (on_ladder and passable(blocks.get((x, y + 1, z))) or on_ladder)):
            continue
        seen.add(c)
        for dx, dz in D4.values():
            for dy in (0, 1, -1):
                n = (x + dx, y + dy, z + dz)
                if dy == 1 and not passable(blocks.get((x, y + 2, z))):
                    continue
                q.append(n)
        if on_ladder or (x, y + 1, z) in lad:                # 사다리 타고 오르내림
            q.append((x, y + 1, z)); q.append((x, y - 1, z))
        if (x, y - 1, z) in lad:
            q.append((x, y - 1, z))
    return seen


def ladder_issues(blocks):
    bad = []
    for (x, z, f, run) in ladders(blocks):
        if len(run) < 2:
            continue
        top, bot = run[-1], run[0]
        # ② 꼭대기 나가기
        up_ok = passable(blocks.get((x, top + 1, z))) and passable(blocks.get((x, top + 2, z)))
        side_ok = any(stand(blocks, x + dx, top + 1, z + dz) or stand(blocks, x + dx, top, z + dz) for dx, dz in D4.values())
        if not (up_ok or side_ok):
            bad.append(((x, top, z), '사다리 꼭대기 나갈 곳 없음', (x, top + 1, z), blocks.get((x, top + 1, z))))
        # ③ 바닥 들어가기
        fx, fz = D4[f]
        if not (stand(blocks, x + fx, bot, z + fz) or stand(blocks, x, bot, z) or
                any(stand(blocks, x + dx, bot, z + dz) for dx, dz in D4.values())):
            bad.append(((x, bot, z), '사다리 아래 들어갈 곳 없음', (x + fx, bot, z + fz), blocks.get((x + fx, bot, z + fz))))
        # ① 머리 공간: 사다리 칸 바로 앞(사다리가 보는 쪽)은 비어 있어야 몸이 붙음 — 사다리 칸 자체가 오를 길
        for y in run:
            q = (x, y + 1, z)
            if y != top and not passable(blocks.get(q)) and nm(blocks.get(q, '')) != 'ladder':
                bad.append(((x, y, z), '사다리 위 막힘', q, blocks.get(q)))
    return bad


def trapdoor_issues(blocks):
    """문 앞뒤 칸(문 높이 + 문 위 한 칸)에 걸린 뚜껑문(덧문·다락문)은 열려 있어도 문을 가림(11/21 "다락문이 문을 막는 경우")."""
    from entrycheck import doors
    bad = []
    for (x, y, z, f) in doors(blocks):
        dx, dz = D4[f]
        for k in (1, -1):
            for yy in (y, y + 1, y + 2):
                q = (x + dx * k, yy, z + dz * k)
                if 'trapdoor' in blocks.get(q, ''):
                    bad.append(((x, y, z), '문 앞 뚜껑문', q, blocks[q]))
    return bad


def _is_decor(s):
    return s is not None and any(t in s for t in DECOR)


def fix_passage(b, rounds=3):
    fixed = 0
    for _ in range(rounds):
        reach = walk_reach(b.b)
        issues = door_issues(b.b, reach) + ladder_issues(b.b) + trapdoor_issues(b.b)
        if not issues:
            return fixed, []
        changed = 0
        for (where, what, cell, s) in issues:
            if '뚜껑문' in what:
                b.b.pop(cell, None); changed += 1
            elif '막힘' in what:
                if cell in b.b:
                    b.b.pop(cell); changed += 1           # 문 앞뒤·사다리 위: 장식이든 구조든 그 칸만 비움
            elif '꼭대기' in what:
                x, y, z = cell
                for yy in (y, y + 1):
                    if (x, yy, z) in b.b and nm(b.b[(x, yy, z)]) != 'ladder':
                        b.b.pop((x, yy, z)); changed += 1  # 위층 바닥에 한 칸 구멍
            elif '윗쪽 반' in what:
                x, y, z = where
                low = b.b.get((x, y, z), '')
                if 'half=lower' in low:
                    b.b[(x, y + 1, z)] = low.replace('half=lower', 'half=upper'); changed += 1
            elif '발밑 빔' in what:
                x, y, z = cell
                b.b[(x, y, z)] = 'stone_bricks'; changed += 1
            elif '아래 들어갈 곳' in what:
                x, y, z = cell
                for yy in (y, y + 1):
                    if (x, yy, z) in b.b and (_is_decor(b.b[(x, yy, z)]) or True):
                        b.b.pop((x, yy, z)); changed += 1
        fixed += changed
        if not changed:
            break
    reach = walk_reach(b.b)
    return fixed, door_issues(b.b, reach) + ladder_issues(b.b) + trapdoor_issues(b.b)
