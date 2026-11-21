"""특수 건축물 오브제 — 건물과 따로 놓는 설계도(11/21 사용자 "오브제는 건물에 붙이지 말고 따로 분류해서 준비,
추후 건물을 놓으면서 오브제를 같이 둘지 아예 놓지 않을지 고를 수 있게").

모양은 emblems.py 그대로(받침 + 조형물). 두 크기:
- 큰 것(scale 2, 높이 약 22): 1.5배로 키운 특수 건축물 옆
- 작은 것(scale 1, 높이 약 11): 원래 크기 건물·좁은 골목
앞(조형물이 보는 쪽) = 남쪽(+Z). 붙여 넣는 기준점 = 받침 바닥 가운데(밑면 y=0 이 땅 위 첫 칸).
"""
from kit2 import Build
import emblems

KEYS = {'대장간': 'smithy', '연금술': 'alchemy', '요리': 'kitchen', '상점': 'shop', '무역': 'trade'}
DESC = {'대장간': '모루 + 망치 + 달군 쇳덩이', '연금술': '보라 물약 병', '요리': '김 나는 무쇠 솥 + 국자',
        '상점': '보따리(돈 자루)', '무역': '금 천칭 저울'}


def _make(role, scale):
    def fn():
        b = Build(f'오브제 {role} ({"큰" if scale == 2 else "작은"})', 1)
        cells = emblems.cells(role, scale=scale)
        us = [c[0] for c in cells]; vs = [c[2] for c in cells]
        cu = (min(us) + max(us)) // 2; cv = (min(vs) + max(vs)) // 2
        for (u, y, v, s) in cells:
            b.set(u - cu, y, v - cv, s)
        return b
    return fn


DESIGNS = []
for role, k in KEYS.items():
    DESIGNS.append((f'emblem_{k}', f'오브제 {role}(큰) · {DESC[role]}', _make(role, 2)))
    DESIGNS.append((f'emblem_{k}_small', f'오브제 {role}(작은) · {DESC[role]}', _make(role, 1)))
