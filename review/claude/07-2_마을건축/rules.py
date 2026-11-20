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


def apply_rules(b, title=''):
    return {'굴뚝 걷음': chimney_rule(b, title or getattr(b, 'name', ''))}
