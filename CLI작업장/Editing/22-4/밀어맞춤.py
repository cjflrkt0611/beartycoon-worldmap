"""옛 판 상자 안에서 지금 설계도를 4방향·자리 밀어 가며 가장 잘 맞는 일치율(읽기만)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[1]
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0'))
import numpy as np, b94_lib as L, b31_io as io
import 건물대조 as G
info = json.load(open(HERE/'옛판.json', encoding='utf8')); E = G.log_entries(); keys = io.REG.keys
NM = np.array([k.split('[')[0] for k in keys] + [''] * 10)
out = {}
for i, r in info.items():
    d = E[int(i)]; item = sorted(G.BYLABEL[d['label']], key=lambda p: p['n'] != d.get('n'))[0]; S = G.load_struct(item)
    sol = [(c, s.split('[')[0]) for c, s in S.items() if not s.endswith(':air') and 'structure_void' not in s]
    W, Lz = item['W'], item['L']; x1, y1, z1, x2, y2, z2 = r['상자']
    M = 48; V, (ox, oz) = L.read_box(x1 - M, z1 - M, x2 + M, z2 + M); best = (0,)
    smp = sol[::2]; names = sorted({s for _, s in smp}); nid = {n: j for j, n in enumerate(names)}
    NM = np.array([q.split("[")[0] for q in io.REG.keys]); lut = np.full(len(NM), -1); [lut.__setitem__(q, nid[n]) for q, n in enumerate(NM) if n in nid]
    Vn = lut[V]; want = np.array([nid[s] for _, s in smp])
    for k in range(4):
        P = np.array([G.rot(c, k, W, Lz) for c, _ in smp])
        for dy in range(-4, 5):
            for dx in range(-14, 15):
                for dz in range(-14, 15):
                    wy = y1 + dy + P[:, 1] + 64; wz = z1 + dz + P[:, 2] - oz; wx = x1 + dx + P[:, 0] - ox
                    ok = (wy >= 0) & (wy < 384)
                    hit = int((Vn[np.clip(wy, 0, 383), wz, wx] == want)[ok].sum())
                    if hit > best[0]: best = (hit, k, dx, dy, dz)
    out[i] = dict(이름=r['이름'], 일치율=round(best[0] / len(smp), 3), 방향=best[1], 밀기=best[2:])
    print(i, out[i])
json.dump(out, open(HERE/'밀어맞춤.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
