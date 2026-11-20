"""모든 마을 건축물 공통 규칙(설계도·확인용 세계를 만들 때 build2.py·make_showcase2.py 가 마지막에 적용).

11/20 사용자: "모든 마을의 건축물을 통틀어 건물 1개당 굴뚝 0–1개 규칙. 발전소, 요리(식당) 등의 컨셉 건물은 여러 개 해도 좋아."
- 굴뚝 = 지붕 위로 솟은 돌·벽돌 기둥 꼭대기의 모닥불(연기 신호든 아니든), 또는 그 밑이 건초인 연기 모닥불.
  2칸 안에 붙은 꼭대기는 한 굴뚝(큰 원통 굴뚝)으로 셈.
- 여러 개 허용: 이름에 발전소·요리·식당·취사·공양간·부엌·주조·대장간·제련이 들어간 건물(뜨거운 불을 쓰는 곳).
- 그 밖의 건물은 가장 높은 굴뚝 하나만 남기고, 나머지는 꼭대기부터 아래로 걷어 냄:
  기둥만 홀로 선 칸은 지우고, 지붕·바닥·벽 속을 지나는 칸은 둘레 블록(가장 흔한 것)으로 메워 구멍이 남지 않게 함.
"""
from collections import Counter
from kit2 import name_of

MANY = ('발전소', '요리', '식당', '취사', '공양간', '부엌', '주조', '대장간', '제련')
CHIMM = ('cobble', 'stone', 'brick', 'tuff', 'deepslate', 'andesite', 'sandstone', 'terracotta', 'copper', 'blackstone',
         'mud', 'hay_block', 'basalt', 'granite', 'diorite', 'calcite')
DIR4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _mat(s):
    n = name_of(s)
    return any(t in n for t in CHIMM) and not n.endswith(('_slab', '_stairs', '_wall', '_pane', '_bars'))


def chimney_tops(b):
    tops = []
    for (x, y, z), s in b.b.items():
        if name_of(s) != 'campfire':
            continue
        below = b.b.get((x, y - 1, z))
        below2 = b.b.get((x, y - 2, z))
        if below is None or not _mat(below) or below2 is None or not _mat(below2):
            continue
        free = sum((x + dx, y - 1, z + dz) not in b.b for dx, dz in DIR4)
        if name_of(below) != 'hay_block' and free < 3:
            continue                                          # 바닥·벽 위 화로는 굴뚝 아님
        if any((x, yy, z) in b.b for yy in range(y + 1, y + 6)):
            continue                                          # 위가 막힘 = 실내 화덕
        yy = y - 1                                            # 기둥을 따라 내려가 지붕·벽에 박히는지(굴뚝) 땅까지 홀로 서는지(화로 기둥)
        embedded = False
        while yy >= 0 and (x, yy, z) in b.b:
            if sum((x + dx, yy, z + dz) in b.b for dx, dz in DIR4) >= 2:
                embedded = True
                break
            yy -= 1
        if not embedded:
            continue
        tops.append((x, y, z))
    groups = []
    for p in sorted(tops, key=lambda p: -p[1]):
        if not any(abs(p[0] - q[0]) <= 2 and abs(p[2] - q[2]) <= 2 for q in groups):
            groups.append(p)
    return groups


def _remove_chimney(b, top):
    x, y, z = top
    # 큰 원통 굴뚝이면 꼭대기 둘레(반지름 2) 기둥들을 함께
    cols = [(x + dx, z + dz) for dx in range(-2, 3) for dz in range(-2, 3)
            if (x + dx, y - 1, z + dz) in b.b and _mat(b.b[(x + dx, y - 1, z + dz)])] or [(x, z)]
    b.b.pop((x, y, z), None)
    for (cx, cz) in cols:
        for (dx, dz) in ((0, 0),):
            yy = y + 2
            while yy > y - 1 and (cx, yy, cz) not in b.b:
                yy -= 1
            while yy >= 0:
                p = (cx, yy, cz)
                s = b.b.get(p)
                if s is None:
                    break
                if not _mat(s) and name_of(s) != 'campfire':
                    break
                nb = [b.b.get((cx + ax, yy, cz + az)) for ax, az in DIR4]
                solid = [n for n in nb if n is not None and (cx, cz) not in [(c[0], c[1]) for c in []]]
                others = [n for (ax, az), n in zip(DIR4, nb) if n is not None and (cx + ax, cz + az) not in cols]
                if len(others) >= 2:                               # 지붕·바닥·벽 속: 마주 보는 이웃이 같으면 그 블록, 아니면 가장 흔한 둘레 블록
                    pick = None
                    for (ax, az) in ((1, 0), (0, 1)):
                        u, v = b.b.get((cx + ax, yy, cz + az)), b.b.get((cx - ax, yy, cz - az))
                        if u is not None and u == v and (cx + ax, cz + az) not in cols:
                            pick = u
                    b.b[p] = pick or Counter(others).most_common(1)[0][0]
                else:
                    b.b.pop(p)                                     # 홀로 선 기둥: 지움
                yy -= 1


def chimney_rule(b, title):
    tops = chimney_tops(b)
    if len(tops) <= 1 or any(k in (title or '') for k in MANY):
        return 0
    for t in tops[1:]:
        _remove_chimney(b, t)
    from leakcheck import repair_half_gaps
    repair_half_gaps(b)                                   # 걷은 자리 반 칸 틈은 안쪽을 같은 재질로
    return len(tops) - 1


# ---------------- 광원 규칙(11/20 사용자 "경유지 빼고 모든 건축물 모든 층에 광원, 이미 있으면 더 넣지 말 것") ----------------
WAY_KEYS = ('way2_', 'waystone_', 'shrine_', 'watchtower_', 'brokenbridge_', 'sluice_')
LIGHTS = ('lantern', 'torch', 'glowstone', 'shroomlight', 'campfire', 'candle', 'copper_bulb', 'froglight', 'redstone_lamp',
          'end_rod', 'beacon', 'lava', 'magma_block', 'glow_lichen', 'respawn_anchor', 'sea_pickle')
PASS = ('_carpet', 'ladder', 'vine', 'rail', 'button', 'pressure_plate', 'snow[', 'banner', 'sign', 'flower', 'potted', 'grass',
        'fern', 'bush', 'cobweb', 'chain', 'tripwire', 'lever', 'torch', 'candle', 'lantern', 'water', 'rod')


def _is_light(s):
    n = name_of(s)
    if n in ('light', 'fire', 'soul_fire'):
        return True
    return any(t in n for t in LIGHTS) and 'lit=false' not in s


def floors(b):
    """지붕 덮인 바깥 아닌 '설 수 있는 빈칸'을 같은 높이끼리 이어 묶은 층(방) 목록."""
    occ = {p for p, s in b.b.items() if not any(t in s for t in PASS)}
    cols = {}
    for (x, y, z) in occ:
        cols.setdefault((x, z), []).append(y)
    top = {k: max(v) for k, v in cols.items()}
    for k in cols:
        cols[k].sort()
    import bisect
    cand = set()
    for (x, y, z) in occ:
        c = (x, y + 1, z)
        if c in occ or (x, y + 2, z) in occ:
            continue
        ys = cols[(x, z)]
        i = bisect.bisect_right(ys, y + 1)
        if i >= len(ys) or ys[i] - (y + 1) > 14:
            continue                                      # 위가 안 덮임
        if any(y + 1 > top.get((x + a, z + c2), -99) for a in range(-2, 3) for c2 in range(-2, 3)):
            continue                                      # 2칸 안에 하늘(처마 밑·바깥)
        cand.add(c)
    seen = set(); out = []
    for c in cand:
        if c in seen:
            continue
        stack = [c]; seen.add(c); comp = []
        while stack:
            p = stack.pop(); comp.append(p)
            x, y, z = p
            for dx, dz in DIR4:
                n = (x + dx, y, z + dz)
                if n in cand and n not in seen:
                    seen.add(n); stack.append(n)
        if len(comp) >= 4:
            out.append(comp)
    return out, occ, cols


def light_rule(b, key=''):
    if key.startswith(WAY_KEYS):
        return 0
    comps, occ, cols = floors(b)
    lights = [p for p, s in b.b.items() if _is_light(s)]
    lcol = {}
    for (x, y, z) in lights:
        lcol.setdefault((x, z), []).append(y)
    import bisect
    added = 0
    for comp in comps:
        y = comp[0][1]
        has = False
        for (x, _, z) in comp:
            for a in (-1, 0, 1):
                for c2 in (-1, 0, 1):
                    for ly in lcol.get((x + a, z + c2), ()):
                        if y - 1 <= ly <= y + 8:
                            has = True
                            break
                    if has:
                        break
                if has:
                    break
            if has:
                break
        if has:
            continue                                      # 이미 광원 있음 → 더 넣지 않음
        n = max(1, len(comp) // 90)                       # 넓은 방은 90칸마다 하나
        comp.sort()
        picks = []
        cx = sum(p[0] for p in comp) / len(comp); cz = sum(p[2] for p in comp) / len(comp)
        if n == 1:
            picks = [min(comp, key=lambda p: (p[0] - cx) ** 2 + (p[2] - cz) ** 2)]
        else:
            step = max(1, len(comp) // n)
            picks = comp[step // 2::step][:n]
        for (x, _, z) in picks:
            ys = cols.get((x, z), [])
            i = bisect.bisect_right(ys, y)
            ceil = ys[i] if i < len(ys) else None
            if ceil is not None and ceil - y >= 3 and (x, ceil - 1, z) not in b.b:
                ly = max(y + 2, min(ceil - 1, y + 5))             # 천장이 높으면 사슬로 늘어뜨려 바닥 위 5칸에
                if all((x, yy, z) not in b.b for yy in range(ly, ceil)):
                    for yy in range(ly + 1, ceil):
                        b.b[(x, yy, z)] = 'iron_chain[axis=y,waterlogged=false]'
                    b.b[(x, ly, z)] = 'lantern[hanging=true,waterlogged=false]'
                else:
                    b.b[(x, ceil - 1, z)] = 'lantern[hanging=true,waterlogged=false]'
            else:                                         # 천장 낮음: 벽 가까운 바닥에
                best = max(comp, key=lambda p: sum((p[0] + a, y, p[2] + c2) in occ for a, c2 in DIR4) * 100
                           - (p[0] - x) ** 2 - (p[2] - z) ** 2)
                if best not in b.b:
                    b.b[best] = 'lantern[hanging=false,waterlogged=false]'
            added += 1
    return added


LAYOUT_KEYS = ('town', 'ranch')                           # 여러 건물을 늘어놓은 배치 샘플: 굴뚝은 건물마다(per_building_chimneys)


def per_building_chimneys(mod):
    """배치 샘플을 만들 때 mod.paste 를 감싸, 붙이는 건물마다 굴뚝 규칙을 건다(건물 이름으로 허용 여부 판단)."""
    orig = mod.paste
    done_ids = set()

    def p(dst, src, *a, **k):
        if id(src) not in done_ids and len(src.b) > 200:
            chimney_rule(src, getattr(src, 'name', ''))
            done_ids.add(id(src))
        return orig(dst, src, *a, **k)
    mod.paste = p
    return orig


def apply_rules(b, title='', key=''):
    layout = any(k in key for k in LAYOUT_KEYS)
    r = {'굴뚝 걷음': 0 if layout else chimney_rule(b, title or getattr(b, 'name', ''))}
    r['광원 추가'] = light_rule(b, key)
    return r
