"""2호·5호 길찾기형 칸 목록 만들기(정본은 읽기만). python -I -X utf8 칸만들기.py 2|5
→ 던전길찾기/<N>/칸_<N>.json  [{"x","y","z","전","후"}]  (전 = 지금 정본 블록 상태)"""
import sys, json, os, re; from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
N = int(sys.argv[1]); OUT = HERE.parent/str(N)
FN = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_dungeon\data\bt_dungeon\function'))
want = {}          # (x,y,z) -> 후 (문자열) 또는 함수(전 → 후)
def setopen(s): return re.sub(r'open=false', 'open=true', s)
def setlit(s): return re.sub(r'lit=false', 'lit=true', s)
AIR = 'minecraft:air'
if N == 2:
    box = (4398, 3620, 4478, 3706)
    # 회전 다리 → 늘 열린 十자: 남북 팔(동서 팔은 지금 놓여 있음)
    for l in (FN/'d2/br_ns.mcfunction').read_text(encoding='utf8').splitlines():
        p = l.split()
        if p and p[0] == 'setblock' and p[4] != 'minecraft:air': want[(int(p[1]), int(p[2]), int(p[3]))] = p[4]
    # 다리 단추 여덟, 피스톤 복도 단추 둘 → 걷음
    for b in [(4437, 1, 3660), (4439, 1, 3660), (4438, 1, 3659), (4438, 1, 3661), (4427, 1, 3660), (4436, 1, 3649), (4436, 1, 3671), (4449, 1, 3658), (4463, 1, 3642), (4463, 1, 3628)]:
        want[b] = AIR
    # 피스톤 복도 판 → 걷음
    for x in range(4463, 4468):
        for z in range(3630, 3640): want[(x, 0, z)] = ('plate', AIR)
    # 끝 문(판 길)·관리인 문(열쇠) → 늘 열림
    for p in [(4465, 0, 3629), (4465, 1, 3629), (4461, 0, 3627), (4461, 1, 3627)]: want[p] = setopen
    # 저울 바닥·모래시계 마개 → 늘 열린 구멍
    for x in range(4470, 4473):
        for z in range(3680, 3683):
            for y in range(5, 10): want[(x, y, z)] = AIR
    for x in range(4407, 4410):
        for z in range(3679, 3682):
            for y in (-2, -1): want[(x, y, z)] = AIR
else:
    box = (2864, 1294, 2940, 1380)
    # 문 넷 → 늘 열림
    for p in [(2911, 15, 1332), (2911, 16, 1332), (2889, 3, 1366), (2889, 4, 1366), (2934, 3, 1362), (2934, 4, 1362), (2903, -9, 1360), (2903, -8, 1360)]: want[p] = setopen
    # 메아리 홀 단추 둘, 전구 단추 아홉 + 처음 모양 단추, 문 옆 안쪽 단추 넷 → 걷음(열린 철문 옆 단추는 누르면 문을 닫으므로)
    for b in [(2899, 16, 1319), (2900, 16, 1331)] + [(x, y, 1318) for x in (2925, 2926, 2927) for y in (16, 17, 18)] + [(2928, 16, 1320), (2910, 16, 1333), (2888, 4, 1365), (2933, 4, 1361), (2902, -8, 1361)]:
        want[b] = AIR
    # 전구(전구판 아홉, 메아리 등 둘, 문 위 표시 둘, 봉인 둘, 악보 밑 일곱) → 늘 켜짐(밝기)
    bulbs = [(x, y, 1317) for x in (2918, 2920, 2922) for y in (16, 18, 20)] + [(2912, 18, 1322), (2912, 18, 1328), (2889, 5, 1366), (2934, 5, 1362), (2901, -6, 1360), (2905, -6, 1360)] + [(2875, 3, z) for z in (1356, 1358, 1360, 1362, 1364, 1366, 1368)]
    for b in bulbs: want[b] = setlit
V, (ox, oz) = L.read_box(*box); K = io.REG.keys
def cur(p): return K[V[p[1]+64, p[2]-oz, p[0]-ox]]
out = []; miss = []
for p, w in sorted(want.items()):
    s = cur(p)
    if isinstance(w, tuple):                     # 그 블록일 때만
        if 'pressure_plate' not in s: continue
        w = w[1]
    t = w(s) if callable(w) else w
    if callable(w) and t == s and ('open=true' not in t and 'lit=true' not in t): miss.append((p, s))
    if N == 2 and isinstance(want[p], str) and want[p] == AIR and p[1] == 1 and 'button' not in s: miss.append((p, s))
    if N == 5 and want[p] == AIR and 'button' not in s: miss.append((p, s))
    if t != s: out.append(dict(x=p[0], y=p[1], z=p[2], 전=s, 후=t))
json.dump(out, open(OUT/f'칸_{N}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
from collections import Counter
print('칸', len(out), '이상', miss[:20])
print(Counter((c['전'].split('[')[0], c['후'].split('[')[0]) for c in out))
