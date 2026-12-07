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
WAY_KEYS = ('way2_', 'waystone_', 'shrine_', 'watchtower_', 'brokenbridge_', 'sluice_', 'kd_', 'maya_great')   # kd_ = 10-2 옛 왕국 흔적(경유지), maya_great = 바람신 대신전(속 빈 석축 기단)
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
            _drop_none(src)
            chimney_rule(src, getattr(src, 'name', ''))
            _drop_none(src)
            symmetry_rule(src)
            stair_rule(src)                    # 시가지 배치 샘플은 자리(필지)가 정해져 있어 증축·오브제는 개별 설계도에만
            window_rule(src, getattr(src, 'name', ''), '')     # 09-1 창 다시 내기(건물마다)
            passage_rule(src)
            done_ids.add(id(src))
        return orig(dst, src, *a, **k)
    mod.paste = p
    return orig


# ---------------------------------------------------------------------
# 특수 건축물 오브제(11/21 2차: "특수 건축물마다 한 가지 오브제를 입구나 지붕에, 보자마자 특징이 떠오르게")
# 입구 옆 돌 받침 위 큰 조형물(emblems.py): 대장간 모루+망치, 연금술 물약 병, 요리 김 나는 솥, 상점 에메랄드 돈 자루,
# 무역 금 천칭. 문 양옆 벽 깃발 색: 상점 노랑·대장간 빨강·연금술 보라·요리 주황·무역 연두.
# ---------------------------------------------------------------------
ROLE_WORDS = [('연금술', ('연금술', '약초 연구소', '증류 연구소')),
              ('대장간', ('대장간',)),
              ('요리', ('식당', '취사장', '공양간', '요리장', '— 요리', '— 가마솥 요리')),
              ('상점', ('상점', '가게', '시장 회랑', '아케이드', '빵집', '판매대'))]
ROLE_MARK = {'상점': ('yellow', 'barrel[facing=up,open=true]'),
             '대장간': ('red', 'anvil[facing=north]'),
             '연금술': ('purple', 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]'),
             '요리': ('orange', 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'),
             '무역': ('lime', 'barrel[facing=up,open=false]')}
EMBLEM_ATTACH = False      # 11/21 사용자 "오브제는 건물에 붙이지 말고 따로": 오브제는 emblem_set.py 설계도로 따로(설치 때 고름)
DOOR_SIGN = False          # 11/21 사용자 "간판은 폐기"
DOOR_BANNERS = False       # 11/21 사용자 "깃발도 빼줘"(문 양옆 역할 색 깃발)
EMBLEM_MODE = 'front'      # 'front' = 입구를 바라보고 오른쪽 건물 앞, 'roof' = 지붕 위(11/21 사용자 예시 두 가지)
ROT = {(0, 1): 0, (-1, 0): 4, (0, -1): 8, (1, 0): 12}


def special_of(title):
    """제목 '— 역할' 로 특수 건축물(무역·상점·대장간·연금술·요리) 판정."""
    if not title or '—' not in title:
        return None
    t = title.split('—', 1)[1]
    if '무역' in t:
        return '무역'
    return role_of(title)


def name_role(name):
    """시가지 배치용 건물 이름으로 역할(교역관 = 무역)."""
    if any(w in (name or '') for w in ('교역관', '교역소', '거래소')):
        return '무역'
    return role_of(name)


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
    role = special_of(title) if title else name_role(getattr(b, 'name', ''))
    if not role or getattr(b, '_emblem', False):
        return None
    b._emblem = True
    color, item = ROLE_MARK[role]
    B = b.b
    reach = PC.walk_reach(B)
    xs = [p[0] for p in B]; zs = [p[2] for p in B]
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    foot = {(x, z) for (x, y, z), v in B.items() if y >= 1 and not passable(v)}
    # 기준점: 바깥에서 닿는 문 앞(가장 낮은 문) → 없으면 역할 블록 옆 바깥 칸 → 없으면 건물 가운데에서 가장 먼 쪽 땅
    anchors = []
    # 바깥 칸 = 문을 모두 닫았다고 보고(벽 취급) 바깥 땅에서 걸어서 닿는 칸 → 문 한쪽이 바깥이면 바깥 문
    outdoor = PC.walk_reach({p_: ('stone' if v is not None and '_door' in v else v) for p_, v in B.items()})
    for (x, y, z, f) in doors(B):
        dx, dz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[f]
        for k in (1, -1):
            q = (x + dx * k, y, z + dz * k)
            if q in outdoor:
                anchors.append((y, q, (dx * k, dz * k), (x, y, z)))
    anchors_from_door = bool(anchors)
    if not anchors:                                    # 문 없는 열린 건물: 입구 위 매단 간판 밑을 입구로
        for (x, y, z), v in B.items():
            if v is not None and 'hanging_sign' in v:
                gy = y
                while gy > 0 and not PC.stand(B, x, gy, z):
                    gy -= 1
                if (x, gy, z) in reach or gy == 0:
                    dx_, dz_ = x - cx, z - cz
                    o_ = ((1 if dx_ > 0 else -1), 0) if abs(dx_) > abs(dz_) else (0, (1 if dz_ > 0 else -1))
                    anchors.append((gy, (x, gy, z), o_, None))
    if not anchors:
        words = ROLE_MARK[role][1].split('[')[0], 'anvil', 'brewing_stand', 'cauldron', 'smoker', 'campfire', 'barrel', 'furnace'
        for (x, y, z), v in B.items():
            if v is not None and any(w in v for w in words):
                for (dx, dz) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    q = (x + dx, y, z + dz)
                    if q in reach:
                        anchors.append((y, q, (dx, dz), None))
    if not anchors:                                    # 문·역할 블록이 없으면 벽 앞 땅 칸 중 가장 낮고 면 가운데에 가까운 곳
        ymin = min((y for (x, y, z) in reach), default=0)
        for (x, y, z) in reach:
            if y > ymin + 1:
                continue
            for (dx, dz) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                if (x - dx, z - dz) in foot and (x, z) not in foot:
                    anchors.append((y, (x, y, z), (dx, dz), None))
        anchors.sort(key=lambda a: (a[0], min(abs(a[1][0] - cx), abs(a[1][2] - cz))))
        anchors = anchors[:1]
    if not anchors:
        print('  표식 못 세움(입구 못 찾음)', getattr(b, 'name', ''))
        return None
    from_door = anchors_from_door
    # 가장 낮은 문 중 면 가운데(정문)에 가까운 문
    anchors.sort(key=lambda a: (a[0], min(abs(a[1][0] - cx), abs(a[1][2] - cz))))
    _, (ax, ay, az), (ox, oz), main_door = anchors[0]
    if from_door:                                                       # 입구 1개(11/21): 정문만 두고 바깥 문은 벽으로
        n_before = len(reach)
        for (_, _, _, dp) in anchors[1:]:
            if dp is None or dp == main_door or dp not in B:
                continue
            x, y, z = dp
            for (sx, sz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                w_ = B.get((x + sx, y, z + sz))
                if w_ and not passable(w_) and 'glass' not in w_ and '_door' not in w_ and 'stairs' not in w_:
                    break
            else:
                w_ = 'stone_bricks'
            w_up = B.get((x + sx, y + 1, z + sz)) or w_
            if passable(w_up) or 'glass' in w_up or '_door' in w_up:
                w_up = w_
            keep_lo, keep_up = B[(x, y, z)], B.get((x, y + 1, z))
            B[(x, y, z)] = w_; B[(x, y + 1, z)] = w_up
            r2 = PC.walk_reach(B)                                       # 11/25: 막으면 안쪽 방·위층으로 가는 길이 끊기는 문은 남김
            if len(r2) < len(reach) - 2:
                B[(x, y, z)] = keep_lo; B[(x, y + 1, z)] = keep_up
            else:
                reach = r2
        reach = PC.walk_reach(B)
        if len(reach) < n_before * 0.85:
            print('  입구 1개로 줄여 닿는 칸 줄어듦', getattr(b, 'name', ''), n_before, '→', len(reach))
    lane = {(ax + ox * t, az + oz * t) for t in range(-1, 5)}          # 문 앞 길(비워 둠)
    lane |= {(x + oz * w, z + ox * w) for (x, z) in list(lane) for w in (-1, 1)}
    import emblems
    shape = emblems.cells(role)
    lx, lz = oz, ox                                                    # 옆(면을 따라) 방향
    umax = max(abs(c[0]) for c in shape)
    base_uv = {(c[0], c[2]) for c in shape if c[1] == 0}
    if DOOR_SIGN:
        door_sign(B, role, main_door, (ox, oz), anchors[0][1])
    if not EMBLEM_ATTACH:                                              # 오브제는 따로(emblem_set.py), 건물에는 입구 1개·문 옆 깃발만
        _door_banners(B, from_door, ax, ay, az, ox, oz, color)
        return role
    if EMBLEM_MODE == 'roof':
        done_ = _roof_emblem(B, shape, base_uv, ax, az, ox, oz, lx, lz, foot)
        if done_:
            _door_banners(B, from_door, ax, ay, az, ox, oz, color)
            return role
    best = None
    x0b, x1b, z0b, z1b = min(xs), max(xs), min(zs), max(zs)
    cands = set(p_ for p_ in reach if abs(p_[1] - ay) <= 2)
    for x in range(ax - 30, ax + 31):                                 # 건물 밖 맨땅(y=0)도 후보
        for z in range(az - 30, az + 31):
            if not (x0b <= x <= x1b and z0b <= z <= z1b):
                cands.add((x, 0, z))
    for (x, y, z) in cands:
        if (x, z) in foot:
            continue
        dist = max(abs(x - ax), abs(z - az))
        if not 3 <= dist <= 30:
            continue
        cl = []
        ok = True
        for (u, yy, v, st_) in shape:
            q = (x + u * lx + v * ox, y + yy, z + u * lz + v * oz)
            if q in B or (q[0], q[2]) in lane:
                ok = False; break
            cl.append((q, st_))
        if not ok:
            continue
        if not all(PC.stand(B, x + u * lx + v * ox, y, z + u * lz + v * oz) for (u, v) in base_uv):
            continue
        out = (x - ax) * ox + (z - az) * oz
        right = (x - ax) * oz - (z - az) * ox                            # 입구를 바라볼 때 오른쪽(+)
        if right < umax + 2 or out < -1:
            continue
        score = abs(right - (umax + 3)) * 2 + abs(out - 3) + abs(y - ay) + max(0, dist - umax - 8) * 2
        if best is None or score < best[0]:
            best = (score, x, y, z, cl)
    if best is None:
        print('  오브제 못 세움(자리 없음)', getattr(b, 'name', ''), (ax, ay, az), (ox, oz))
        return None
    _, px, py, pz, cl = best
    for (x, y, z), st_ in cl:
        B[(x, y, z)] = st_
    _door_banners(B, from_door, ax, ay, az, ox, oz, color)
    return role


SIGN_TEXT = {'대장간': ['⚒', '대장간', '수리·제작'], '연금술': ['⚗', '연금술', '연구소'], '요리': ['♨', '요리', '식당'],
             '상점': ['◆', '상점', '잡화'], '무역': ['⚖', '교역소', '사고팔기']}


def door_sign(B, role, main_door, o, anchor):
    """정문 위 매단 간판(11/21 사용자 "정문 위 매단 간판"): 문 위 벽에서 밖으로 2칸 나온 통나무 들보 끝에 매단 간판
    (역할 기호 + 이름 + 한 줄 설명, 앞뒤 같은 글, 빛나는 글씨), 들보 밑 등불. 문 없는 열린 건물은 입구 위 기존 매단 간판에 글만 넣음."""
    from entrycheck import passable
    text = '{T=' + '|'.join(SIGN_TEXT[role]) + '}'
    ox, oz = o
    if main_door is None:
        for p_, v in list(B.items()):
            if v is not None and 'hanging_sign' in v and '{T=' not in v and abs(p_[0] - anchor[0]) + abs(p_[2] - anchor[2]) <= 2:
                B[p_] = v + text
                return True
        main_door = (anchor[0] - ox, anchor[1], anchor[2] - oz)      # 문 없는 입구: 입구 칸 바로 안쪽 벽 위에 매단다
    x, y, z = main_door
    rot = {(0, 1): 0, (-1, 0): 4, (0, -1): 8, (1, 0): 12}[(ox, oz)]
    ax_ = 'z' if oz else 'x'
    for dy in (3, 2, 4):
        wall = B.get((x, y + dy, z))
        b1, b2, sg = (x + ox, y + dy, z + oz), (x + 2 * ox, y + dy, z + 2 * oz), (x + 2 * ox, y + dy - 1, z + 2 * oz)
        if wall is None or passable(wall) or 'glass' in wall:
            continue
        if any(c in B for c in (b1, b2, sg)):
            continue
        B[b1] = f'stripped_dark_oak_log[axis={ax_}]'
        B[b2] = f'stripped_dark_oak_log[axis={ax_}]'
        B[sg] = f'oak_hanging_sign[attached=false,rotation={rot},waterlogged=false]' + text
        lt = (x + ox, y + dy - 1, z + oz)
        if lt not in B and dy >= 3:
            B[lt] = 'lantern[hanging=true,waterlogged=false]'
        return True
    return sign_post(B, anchor, o, rot, text)


def sign_post(B, anchor, o, rot, text):
    """문 위에 매달 벽이 없으면(열린 노점·회랑): 입구 왼쪽에 기둥 + 팔 + 매단 간판(오브제는 오른쪽)."""
    import passcheck as PC
    ax, ay, az = anchor
    ox, oz = o
    lx, lz = -oz, ox                                                   # 입구를 바라볼 때 왼쪽
    for k in (2, 3, 4, 5, 6, 7, 8, -2, -3, -4):                         # 왼쪽 먼저, 안 되면 오른쪽(오브제 너머)
        for out in (0, 1, 2, -1, 3, 4):
            px, pz = ax + lx * k + ox * out, az + lz * k + oz * out
            for py in (ay, ay - 1, ay + 1, 0):
                cells = [(px, py + h, pz) for h in range(0, 5)]
                arm = (px - lx, py + 4, pz - lz)
                sg = (px - lx, py + 3, pz - lz)
                if any(c in B for c in cells + [arm, sg]) or not PC.stand(B, px, py, pz):
                    continue
                ax_ = 'x' if lx else 'z'
                for c in cells:
                    B[c] = 'stripped_dark_oak_log[axis=y]'
                B[arm] = f'stripped_dark_oak_log[axis={ax_}]'
                B[sg] = f'oak_hanging_sign[attached=false,rotation={rot},waterlogged=false]' + text
                B[(px, py + 5, pz)] = 'lantern[hanging=false,waterlogged=false]'
                return True
    return False


def _door_banners(B, from_door, ax, ay, az, ox, oz, color):
    """문 양옆 벽 깃발(역할 색, 문 위 높이, 벽이 꽉 찬 곳만) — 기준점이 문일 때."""
    from entrycheck import passable
    if not from_door or not DOOR_BANNERS:
        return
    f = {(0, 1): 'south', (0, -1): 'north', (1, 0): 'east', (-1, 0): 'west'}[(ox, oz)]
    for w in (-1, 1):
        q = (ax + oz * w * 2, ay + 2, az + ox * w * 2)
        wall = (q[0] - ox, q[1], q[2] - oz)
        if q not in B and wall in B and not passable(B[wall]) and 'glass' not in B[wall] and 'stairs' not in B[wall]:
            B[q] = f'{color}_wall_banner[facing={f}]'


def _roof_emblem(B, shape, base_uv, ax, az, ox, oz, lx, lz, foot):
    """지붕 위 오브제: 정문에서 안쪽으로 들어간 지붕 마루(가장 높은 곳) 위에 받침째 올리고, 받침 밑을 지붕까지 돌로 채움."""
    tops = {}
    for (x, y, z), v in B.items():
        if y > tops.get((x, z), -99):
            tops[(x, z)] = y
    best = None
    for k in range(2, 30):
        for lat in range(-6, 7):
            x = ax - ox * k + lx * lat; z = az - oz * k + lz * lat
            cols = [(x + u * lx + v * ox, z + u * lz + v * oz) for (u, v) in base_uv]
            if not all(c in foot for c in cols):
                continue
            tv = [tops.get(c, -99) for c in cols]
            if max(tv) - min(tv) > 4:                                    # 받침이 지붕 마루를 타고 앉게(높이 차 4칸까지만 돌로 받침)
                continue
            base = max(tv) + 1
            if any((x + u * lx + v * ox, base + yy, z + u * lz + v * oz) in B for (u, yy, v, st_) in shape):
                continue
            score = -base + abs(lat) * 0.5 + k * 0.15
            if best is None or score < best[0]:
                best = (score, x, base, z, cols)
    if best is None:
        return False
    _, x, base, z, cols = best
    for c in cols:                                                       # 받침 밑을 지붕까지 채움
        for yy in range(tops.get(c, base) + 1, base):
            B[(c[0], yy, c[1])] = 'stone_bricks'
    for (u, yy, v, st_) in shape:
        B[(x + u * lx + v * ox, base + yy, z + u * lz + v * oz)] = st_
    return True



def symmetry_rule(b):
    """대칭 면이면 창·문도 대칭으로(11/21 사용자 "대칭 구조물은 창·문 대칭"). 반환: 고친 수."""
    import symcheck
    return symcheck.fix_symmetry(b)[0]


def stair_rule(b):
    """건물 안 윗층 길: 아래층 큰 오르막은 계단, 다락·좁은 위층은 사다리(11/21 사용자 "사다리와 계단을 적절히 섞어서")."""
    import stairmix
    return stairmix.mix(b)


def passage_rule(b):
    """문 앞뒤·사다리 위아래 통행 보수(11/21 사용자 "입구와 사다리를 통한 통행을 방해하지 않게"). 광원·굴뚝 규칙 뒤에 건다."""
    import passcheck
    fixed, left = passcheck.fix_passage(b)
    if left:
        print('  통행 남음', getattr(b, 'name', ''), [(w[1], w[0]) for w in left[:3]], len(left))
    return fixed


def window_rule(b, title='', key=''):
    """09-1(11/22 사용자 "창이 있어야 할 곳엔 없고 없어야 할 곳에 있음, 원형 구조물 창 오류, 스팀 톱니바퀴 없음"):
    windowplan.plan 으로 창을 걷고 다시 낸다. 스팀 묶음은 창을 걷은 뒤 톱니바퀴(steamgear)를 먼저 붙여 창이 톱니 뒤로 나지 않게."""
    import windowplan
    import steamgear
    pre = (lambda bb: steamgear.decorate(bb, key, title)) if steamgear.is_steam(key) else None
    r = windowplan.plan(b, title, key, pre_place=pre)
    return {k: v for k, v in r.items() if k in ('앞단계', '메움', '새 창 칸', '창', '보충', '창 없는 방(9칸↑)', '건너뜀')}


def _drop_none(b):
    for k_ in [k_ for k_, v in b.b.items() if v is None]:   # 빈칸(None)으로 지운 자리는 그냥 공기
        del b.b[k_]


def apply_rules(b, title='', key=''):
    if key.startswith('emblem_'):                         # 따로 놓는 오브제 설계도는 규칙 없이 그대로
        _drop_none(b)
        return {}
    layout = key.endswith('_town') or 'ranch' in key or key.startswith('maya_sky_temple')      # 09-1: 'townhouse'(집)가 배치로 잘못 잡히던 것 고침
    _drop_none(b)
    r = {}
    if not layout and special_of(title):
        import enlarge
        r['증축'] = enlarge.enlarge(b)                     # 특수 건축물 2배(11/21)
    r['굴뚝 걷음'] = 0 if layout else chimney_rule(b, title or getattr(b, 'name', ''))
    _drop_none(b)
    if not layout:
        r['대칭 창·문'] = symmetry_rule(b)
        r['역할 표식'] = role_rule(b, title)
        r['계단·사다리'] = stair_rule(b)
    _drop_none(b)
    if not layout and not key.startswith('cen_'):        # 15-0: 가운데 들 소재(뼈·석상·기계)는 건물이 아니라 창을 내지 않음
        r['창·톱니'] = window_rule(b, title, key)          # 09-1: 창을 걷고 규칙으로 다시 냄(스팀은 톱니바퀴 먼저)
    _drop_none(b)
    r['광원 추가'] = light_rule(b, key)
    if not layout:
        r['통행 보수'] = passage_rule(b)
    import climbcheck                                     # 11/25 사용자 "위층까지 막힘 없이 올라갈 수 있게"(시가지 배치 포함)
    r['갇힌 사다리 문'] = climbcheck.open_pockets(b)
    if len(b.b) <= 120000:
        r['계단 꼭대기 비움'] = climbcheck.fix_stair_tops(b)
    return r
