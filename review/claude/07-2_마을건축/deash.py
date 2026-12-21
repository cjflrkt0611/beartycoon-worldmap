"""22-1(12/21 사용자 "화산 재부터"): 화산 건물의 재(콘크리트 가루·자갈)를 떨어지지 않는 재료로.
콘크리트 가루는 밑이 비면 떨어지고 물에 닿으면 굳어, 세계의 화산 폐허에서 재가 사라지거나 색이 바뀜.
설계도를 다 만든 뒤 마지막에 바꿔 무작위 순서(다른 블록 배치)는 그대로 둔다.
재료는 건물 안 상대 자리(맨 작은 모서리 기준)로 정해, 세계 고침(CLI작업장/Editing/22-1/재바꿈.py)과 칸마다 같다."""
import random

DARK = {'smooth_basalt': 2, 'gray_concrete': 1, 'tuff': 1}           # 진한 재(회색 가루)
LIGHT = {'andesite': 2, 'dead_tube_coral_block': 1, 'light_gray_concrete': 1}   # 옅은 재(밝은 회색 가루)
GRAV = {'tuff': 2, 'andesite': 1}                                       # 자갈
MAP = {'gray_concrete_powder': DARK, 'light_gray_concrete_powder': LIGHT, 'gravel': GRAV}


def pick(name, x, y, z):
    m = MAP[name]
    r = random.Random(x * 73856093 ^ y * 19349663 ^ z * 83492791).random() * sum(m.values())
    for k, w in m.items():
        r -= w
        if r < 0:
            return k
    return k


def apply(cells):
    """cells: {(x,y,z): 상태} → 바꾼 칸 수. 좌표는 맨 작은 모서리를 0으로 놓고 셈."""
    if not cells:
        return 0
    mx = min(p[0] for p in cells); my = min(p[1] for p in cells); mz = min(p[2] for p in cells)
    n = 0
    for (x, y, z), s in list(cells.items()):
        nm = s.split('[')[0].replace('minecraft:', '')
        if nm in MAP:
            cells[(x, y, z)] = pick(nm, x - mx, y - my, z - mz); n += 1
    return n
