"""D1 다리 설치 보정 2(12/07): 옛 남쪽 다리 동쪽 머리 둔덕(x4128–4185, z2753–2768, 흙 Y68→81, 위에 사암 반블록 계단) 걷기.
옛 다리를 걷자 서쪽 면이 12칸 흙 벽으로 드러남 → 남북 이웃 땅(z2751, z2771) 높이를 이어 깎고, 윗면은 이웃 재질(자갈·테라코타·모래).
양쪽 끝 3칸은 원래 땅과 섞음. 실행: python -I -X utf8 Source/15-0_D1다리보정2.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
V, (X0, Z0) = L.read_box(4120, 2745, 4195, 2780); V0 = V.copy(); N = [n.split('[')[0] for n in io.REG.names]
SOFT = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'dead_bush', 'short_dry_grass', 'tall_dry_grass')
SURF = ('sandstone_slab', 'cut_sandstone', 'smooth_sandstone_slab')
AIR = io.REG.get('air')
def top(i, j, skip_slab=True):
    for y in range(64 + 100, 0, -1):
        b = N[V[y, i, j]]
        if b in SOFT or (skip_slab and b.endswith('_slab')): continue
        return y
st = collections.Counter(); prof = {}
for x in range(4128, 4186):
    j = x - X0; iN, iS = 2751 - Z0, 2771 - Z0
    gN, gS = top(iN, j), top(iS, j); tS = V[gS, iS, j]
    for z in range(2753, 2770):
        i = z - Z0; f = (z - 2751) / 20; tgt = int(round(gN + (gS - gN) * f))
        cur = top(i, j)
        if cur <= tgt + 1: continue
        for y in range(tgt + 1, 64 + 100):
            if N[V[y, i, j]] not in ('air', 'cave_air'): V[y, i, j] = AIR; st['걷은칸'] += 1
        V[tgt, i, j] = tS if (N[tS] in ('gravel', 'sand', 'coarse_dirt', 'grass_block') or N[tS].endswith('terracotta')) else io.REG.get('gravel')
        st['깎은열'] += 1; prof[(x, z)] = (cur - 64, tgt - 64)
print(dict(st), '예', list(prof.items())[:6])
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
json.dump(dict(st), open(WS/f'QA/15-0/D1다리보정2_{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False)
