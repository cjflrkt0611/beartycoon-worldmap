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
            role_rule(src)
            passage_rule(src)
            done_ids.add(id(src))
        return orig(dst, src, *a, **k)
    mod.paste = p
    return orig


# ---------------------------------------------------------------------
# 역할 건물 표식(11/21 사용자 "상점·대장간·연금술 연구소·요리 공간을 유저가 잘 찾아 알아볼 수 있게")
# 마을마다 건축 양식은 달라도 표식은 하나로: 입구 옆 깃대(울타리 4칸 + 역할 색 깃발) + 팔에 매단 등불
# + 깃대 발치 역할 블록. 색: 상점 노랑·대장간 빨강·연금술 보라·요리 주황.
# ---------------------------------------------------------------------
ROLE_WORDS = [('연금술', ('연금술', '약초 연구소', '증류 연구소')),
              ('대장간', ('대장간',)),
              ('요리', ('식당', '취사장', '공양간', '요리장', '— 요리', '— 가마솥 요리')),
              ('상점', ('상점', '가게', '시장 회랑', '아케이드', '빵집', '판매대'))]
ROLE_MARK = {'상점': ('yellow', 'barrel[facing=up,open=true]'),
             '대장간': ('red', 'anvil[facing=north]'),
             '연금술': ('purple', 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]'),
             '요리': ('orange', 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')}
ROT = {(0, 1): 0, (-1, 0): 4, (0, -1): 8, (1, 0): 12}


def role_of(text):
    """제목에 '— 역할'이 있으면 그것만 본다(무역·여관 등은 표식 없음). 없으면 이름 낱말(시가지 배치용 건물 이름)."""
    text = text or ''
    if '—' in text:
        text = '— ' + text.split('—', 1)[1].strip()
        if '무역' in text:
            return None
    for role, words in ROLE_WORDS:
        if any(w in text for w in words):
            return role
    return None


def role_rule(b, title=''):
    """역할 건물이면 입구 옆에 표식을 세운다. 반환: 역할 이름(세웠을 때) 또는 None."""
    import passcheck as PC
    from entrycheck import doors, passable
    # 제목이 있으면 '— 역할' 이 붙은 마을 기능 건물만(집 안 '미끼 가게' 등은 제외), 제목 없으면(시가지 배치) 건물 이름으로
    role = role_of(title) if title else role_of(getattr(b, 'name', ''))
    if title and '—' not in title:
        role = None
    if not role or any(v.startswith(ROLE_MARK[role][0] + '_banner[rotation') and b.b.get((x, y - 1, z), '').startswith('spruce_fence')
                       for (x, y, z), v in b.b.items()):
        return None
    color, item = ROLE_MARK[role]
    B = b.b
    reach = PC.walk_reach(B)
    xs = [p[0] for p in B]; zs = [p[2] for p in B]
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    foot = {(x, z) for (x, y, z), v in B.items() if y >= 1 and not passable(v)}
    # 기준점: 바깥에서 닿는 문 앞(가장 낮은 문) → 없으면 역할 블록 옆 바깥 칸 → 없으면 건물 가운데에서 가장 먼 쪽 땅
    anchors = []
    for (x, y, z, f) in doors(B):
        dx, dz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[f]
        for k in (1, -1):
            q = (x + dx * k, y, z + dz * k)
            if q in reach and (q[0], q[2]) not in foot:
                anchors.append((y, q, (dx * k, dz * k)))
    anchors_from_door = bool(anchors)
    if not anchors:
        words = ROLE_MARK[role][1].split('[')[0], 'anvil', 'brewing_stand', 'cauldron', 'smoker', 'campfire', 'barrel', 'furnace'
        for (x, y, z), v in B.items():
            if any(w in v for w in words):
                for (dx, dz) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    q = (x + dx, y, z + dz)
                    if q in reach:
                        anchors.append((y, q, (dx, dz)))
    if not anchors:                                    # 문·역할 블록이 없으면 벽 앞 땅 칸 중 가장 낮고 면 가운데에 가까운 곳
        ymin = min((y for (x, y, z) in reach), default=0)
        for (x, y, z) in reach:
            if y > ymin + 1:
                continue
            for (dx, dz) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                if (x - dx, z - dz) in foot and (x, z) not in foot:
                    anchors.append((y, (x, y, z), (dx, dz)))
        anchors.sort(key=lambda a: (a[0], min(abs(a[1][0] - cx), abs(a[1][2] - cz))))
        anchors = anchors[:1]
    if not anchors:
        print('  표식 못 세움(입구 못 찾음)', getattr(b, 'name', ''))
        return None
    from_door = anchors_from_door
    anchors.sort(key=lambda a: (a[0], -abs(a[1][0] - cx) - abs(a[1][2] - cz)))
    _, (ax, ay, az), (ox, oz) = anchors[0]
    lane = {(ax + ox * t, az + oz * t) for t in range(-1, 5)}          # 문 앞 길(비워 둠)
    lane |= {(x + oz * w, z + ox * w) for (x, z) in list(lane) for w in (-1, 1)}
    best = None
    for (x, y, z) in reach:
        if abs(y - ay) > 2 or (x, z) in lane or (x, z) in foot:
            continue
        dist = max(abs(x - ax), abs(z - az))
        if not 2 <= dist <= 9:
            continue
        if any((x, yy, z) in B for yy in range(y, y + 8)) or not PC.stand(B, x, y, z):
            continue
        out = (x - ax) * ox + (z - az) * oz                              # 문 앞쪽으로 나온 정도
        side = abs((x - ax) * oz) + abs((z - az) * ox)                  # 옆으로 비킨 정도
        score = abs(side - 3) * 2 + abs(out - 1) + abs(y - ay) * 3 + max(0, dist - 6) * 2
        if best is None or score < best[0]:
            best = (score, x, y, z)
    if best is None:
        print('  표식 못 세움(깃대 자리 없음)', getattr(b, 'name', ''), (ax, ay, az), (ox, oz))
        return None
    _, px, py, pz = best
    def fence(**on):
        d = {k: 'true' if on.get(k) else 'false' for k in ('east', 'north', 'south', 'west')}
        return 'spruce_fence[east={east},north={north},south={south},waterlogged=false,west={west}]'.format(**d)
    for yy in range(py, py + 6):                                       # 깃대 6칸(깃발 끝 약 8.5칸 높이 — 지붕 사이로 보이게)
        B[(px, yy, pz)] = fence()
    B[(px, py + 6, pz)] = f'{color}_banner[rotation={ROT[(ox, oz)]}]'
    # 팔 + 매단 등불(문 쪽으로), 발치 역할 블록(반대쪽)
    sx, sz = (1 if ax > px else -1, 0) if oz else (0, 1 if az > pz else -1)
    arm = (px + sx, py + 4, pz + sz)
    if arm not in B and (px + sx, py + 3, pz + sz) not in B:
        dn = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
        B[(px, py + 4, pz)] = fence(**{dn[(sx, sz)]: True})
        B[arm] = fence(**{dn[(-sx, -sz)]: True}); B[(px + sx, py + 3, pz + sz)] = 'lantern[hanging=true,waterlogged=false]'
    base = (px - sx, py, pz - sz)
    below = B.get((base[0], py - 1, base[2]))
    if base not in B and (base[0], base[2]) not in lane and ((py == 0 and below is None) or not passable(below)):
        B[base] = item
    # 문 양옆 벽 깃발(문 위 높이, 벽이 꽉 찬 곳만) — 기준점이 문일 때
    if from_door:
        f = {(0, 1): 'south', (0, -1): 'north', (1, 0): 'east', (-1, 0): 'west'}[(ox, oz)]
        for w in (-1, 1):
            q = (ax + oz * w * 2, ay + 2, az + ox * w * 2)
            wall = (q[0] - ox, q[1], q[2] - oz)
            if q not in B and wall in B and not passable(B[wall]) and 'glass' not in B[wall] and 'stairs' not in B[wall]:
                B[q] = f'{color}_wall_banner[facing={f}]'
    return role



def passage_rule(b):
    """문 앞뒤·사다리 위아래 통행 보수(11/21 사용자 "입구와 사다리를 통한 통행을 방해하지 않게"). 광원·굴뚝 규칙 뒤에 건다."""
    import passcheck
    fixed, left = passcheck.fix_passage(b)
    if left:
        print('  통행 남음', getattr(b, 'name', ''), [(w[1], w[0]) for w in left[:3]], len(left))
    return fixed


def apply_rules(b, title='', key=''):
    layout = any(k in key for k in LAYOUT_KEYS)
    r = {'굴뚝 걷음': 0 if layout else chimney_rule(b, title or getattr(b, 'name', ''))}
    if not layout:
        r['역할 표식'] = role_rule(b, title)
    r['광원 추가'] = light_rule(b, key)
    if not layout:
        r['통행 보수'] = passage_rule(b)
    return r
