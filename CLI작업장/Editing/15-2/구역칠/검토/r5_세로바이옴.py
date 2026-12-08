"""바이옴 칠 뒤 남는 다른 바이옴 칸(세로 묶음)이 지면 높이에 걸리는지(읽기만). 바이옴칠 도구의 칠 규칙을 그대로 흉내 냄 → r5_세로바이옴.json"""
import sys, json, collections, importlib.util
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io, b94_lib as L
sp = importlib.util.spec_from_file_location('c121', str(SRC / '12-1_공통.py')); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
HERE = Path(__file__).parent; Z = HERE.parent
bl = json.load(open(Z / '바이옴_구역칠_7.json', encoding='utf8'))['칸']
CUSTOM = {'amber', 'copper', 'maple', 'old_lakebed', 'olive', 'russet'}
def bid(n): return io.BIO.get(('beartycoon:' if n in CUSTOM else 'minecraft:') + n)
by = collections.defaultdict(list)
for c in bl: by[(c['x'] >> 9, c['z'] >> 9)].append(c)
kc = np.zeros(0, np.int8)
def kinds():
    global kc
    n = len(io.REG.names)
    if len(kc) < n: kc = np.concatenate([kc, np.array([C.kind_of(x) for x in io.REG.names[len(kc):]], np.int8)])
    return kc
stat = collections.Counter(); ex = []; whatleft = collections.Counter(); air_only = 0
for (a, b), cl in sorted(by.items()):
    raw = (L.AR / f'r.{a}.{b}.mca').read_bytes(); cache = {}
    for c in cl:
        i = ((c['z'] & 511) >> 4) * 32 + ((c['x'] & 511) >> 4)
        if i not in cache:
            root = io.parse(io.payload(raw, i))[1]; v = io.chunk_volume(root); k = kinds()[v]
            sol = k >= 4; gi = 383 - np.argmax(sol[::-1], 0); gi[~sol.any(0)] = 0
            ne = k != 0; ti = 383 - np.argmax(ne[::-1], 0)
            cache[i] = (io.chunk_biomes(root), gi, ti)
        cb, gi, ti = cache[i]; bx, bz = (c['x'] & 15) >> 2, (c['z'] & 15) >> 2
        g4 = gi[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4]; t4 = ti[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4]
        y4s = max(0, (int(g4.min()) - 8) // 4)
        w0, w1 = bid(c['전']), bid(c['후'])
        stack = np.array([cb[y // 4, ((y % 4) << 4) | (bz << 2) | bx] for y in range(96)])
        after = stack.copy(); sel = np.arange(96) >= y4s; after[sel & (stack == w0)] = w1
        # 열마다 지면+1 높이 바이옴(풀 색), 나무·뼈 윗면 높이(잎 색)
        for col in range(16):
            gz, gx = col // 4, col % 4
            y = min(95, (int(g4[gz, gx]) + 1) // 4)
            stat['열'] += 1
            if after[y] != w1:
                stat['풀높이_안바뀐열'] += 1; whatleft[io.BIO.names[after[y]]] += 1
                if len(ex) < 12: ex.append([c['x'] + gx * 1, c['z'] + gz, int(g4[gz, gx]) - 64, c['전'], io.BIO.names[after[y]]])
            yt = min(95, (int(t4[gz, gx]) + 1) // 4)
            if after[yt] != w1: stat['윗면(잎)높이_안바뀐열'] += 1
        oth = (after != w1) & (np.arange(96) >= y4s)
        if oth.any():
            stat['칠범위안_다른칸남은_4x4'] += 1
json.dump(dict(통계=dict(stat), 남은바이옴=whatleft.most_common(), 예=ex), open(HERE / 'r5_세로바이옴.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(dict(stat), whatleft.most_common(), ex[:6])
