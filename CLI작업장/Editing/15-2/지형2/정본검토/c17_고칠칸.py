"""15-2 엘프 고리 정본 검토 17 (읽기만): 새로 공중에 뜬 잎 무리·뜬 돌의 칸 목록을 정확히 뽑아 고칠칸.json 으로(세계 쓰기 없음)."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
H = Path(__file__).parent
src = open(H/'c2_타일검사.py', encoding='utf8').read()
exec(src.split("R = collections.Counter()")[0])
C2 = json.load(open(H/'c2_결과.json', encoding='utf8'))
cells = []
done = set()
for e in C2['예']['airb']:
    tz, tx = e['z']//T*T, e['x']//T*T
    if (tz, tx) in done: continue
    done.add((tz, tx))
    x0, z0, x1, z1 = tx-M, tz-M, tx+T+M-1, tz+T+M-1
    Va, (X0, Z0) = L.read_box(x0, z0, x1, z1, base=BK); Vb, _ = L.read_box(x0, z0, x1, z1); lu = luts()
    Zn, Xn = Va.shape[1:]
    core = np.zeros((Zn, Xn), bool); core[tz-Z0:tz-Z0+T, tx-X0:tx-X0+T] = True
    dn = np.zeros((Zn, Xn), np.int32); gz0, gx0 = Z0-RZ0, X0-RX0
    sz_, sx_ = slice(max(gz0, 0), gz0+Zn), slice(max(gx0, 0), gx0+Xn)
    dn[max(-gz0, 0):max(-gz0, 0)+DN[sz_, sx_].shape[0], max(-gx0, 0):max(-gx0, 0)+DN[sz_, sx_].shape[1]] = DN[sz_, sx_]
    zone = nd.binary_dilation(dn > 0, np.ones((17, 17), bool)) & core
    A = analyze(Va, lu, zone); B = analyze(Vb, lu, zone)
    nb = B['airb'] & ~A['airb']; labs = np.unique(B['lab'][nb]); labs = labs[labs > 0]
    for l_ in labs:
        yy, zz, xx = np.nonzero(B['lab'] == l_)
        for y, z, x in zip(yy, zz, xx):
            cells.append(dict(x=int(x+X0), y=int(y+Y0), z=int(z+Z0), 지금=io.REG.keys[Vb[y+Y0+64, z, x]], 전=io.REG.keys[Va[y+Y0+64, z, x]], 무리=f'{tx},{tz}#{int(l_)}'))
V, (X0, Z0) = L.read_box(1241, 2782, 1241, 2782)
cells.append(dict(x=1241, y=141, z=2782, 지금=io.REG.keys[V[141+64, 2782-Z0, 1241-X0]], 무리='뜬돌'))
json.dump(dict(설명='새로 공중에 뜬 잎(땅·줄기에 닿지 않음)과 뜬 돌 1칸. 지금 블록이 같은지 확인한 뒤 공기로.', 칸=cells), open(H/'고칠칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(cells)); [print(c) for c in cells]
