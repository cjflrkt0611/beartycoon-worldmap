import sys, json, pathlib; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from 걷기7길 import Wd, S
ENT = (3051, 33, 4311)
P = {'숨은 창고 상자': (3065, 16, 4358), '열쇠 방 상자': (3010, 6, 4333), '화물 창고 상자': (3062, 6, 4323), '금고 앞방 상자': (3029, -5, 4318), '금고 상자': (3035, -5, 4338), '가라앉은 배 상자': (3077, -5, 4317),
     '망루 표지': (3084, 13, 4291), '창고 종점 선로': (3068, 6, 4307), '수레 승강장': (3015, 12, 4300), '붉은 통': (3080, 6, 4315), '돌음 계단 레버': (3046, 14, 4316), '부두 표지': (3066, 7, 4334)}
for tag, ua in (('정본 지금', False), ('바꾼 뒤', True)):
    w = Wd(ua); seen = w.walk(ENT); r = {}
    for n, (x, y, z) in P.items():
        r[n] = any((x + dx, y + dy, z + dz) in seen for dx in range(-2, 3) for dz in range(-2, 3) for dy in (-2, -1, 0, 1))
    print(tag, r)
