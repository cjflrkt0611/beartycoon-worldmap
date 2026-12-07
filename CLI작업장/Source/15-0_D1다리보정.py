"""D1 다리 설치 보정(12/07): 옛 남쪽 다리 자리(z2759–2766, 새 다리 밖)에 되살린 땅 윗면을 남쪽 이웃(z2768) (범위 z2759–2769. 1차는 z2768이 옛 다리 그늘 맨흙이라 흙 띠가 됨 → z2772 기준, 그 칸 재질이 자갈·모래·거친 흙·점토·테라코타일 때만, 아니면 잔디)(자갈 물가가 잔디 띠로 끊기지 않게).
실행: python -I -X utf8 Source/15-0_D1다리보정.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
V, (X0, Z0) = L.read_box(3860, 2740, 4140, 2775); V0 = V.copy(); N = [n.split('[')[0] for n in io.REG.names]
SOFT = ('air', 'cave_air', 'short_grass', 'tall_grass', 'water', 'fern', 'seagrass', 'tall_seagrass')
def top(i, j):
    for y in range(64 + 100, 0, -1):
        if N[V[y, i, j]] not in SOFT: return y
st = collections.Counter()
for x in range(3870, 4136):
    j = x - X0; iS = 2772 - Z0; ys = top(iS, j); ref = V[ys, iS, j]
    if N[ref] not in ('gravel', 'sand', 'coarse_dirt', 'clay') and not N[ref].endswith('terracotta'): ref = io.REG.get('grass_block', snowy='false')
    for z in range(2759, 2770):
        i = z - Z0; y = top(i, j)
        if N[V[y, i, j]] in ('grass_block', 'dirt', 'gravel') and V[y, i, j] != ref and y >= 64 + 62:
            V[y, i, j] = ref; st[N[ref]] += 1
            if N[V[y + 1, i, j]] in ('short_grass', 'tall_grass', 'fern'): V[y + 1, i, j] = io.REG.get('air')
print(dict(st))
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
json.dump(dict(st), open(WS/f'QA/15-0/D1다리보정_{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False)
