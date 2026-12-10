"""15-2 엘프 가지 정본 검토 9 (읽기만): 새로 땅에 묻힌 나무 칸(자연 지면 맨 위보다 아래 원목·잎) 중 겉으로 드러난(6방향에 공기·풀) 칸 전/후, 자리 예."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent
src = open(HERE/'k2_타일검사.py', encoding='utf8').read()
exec(src.split("def analyze")[0])
R = collections.Counter(); EX = []
for (tz, tx) in tiles:
    x0, z0, x1, z1 = tx-2, tz-2, tx+T+1, tz+T+1
    Va, (X0, Z0) = L.read_box(x0, z0, x1, z1, base=BK); Vb, _ = L.read_box(x0, z0, x1, z1); lu = luts()
    core = np.zeros(Va.shape[1:], bool); core[tz-Z0:tz-Z0+T, tx-X0:tx-X0+T] = True
    out = {}
    for tag, V in (('전', Va), ('후', Vb)):
        tr = lu['part'][V] | lu['log'][V]; nat = lu['nat'][V]; top = 383-np.argmax(nat[::-1], 0)
        yy = np.arange(384)[:, None, None]
        bur = tr & (yy < top[None]) & core[None]
        opn = lu['air'][V] | lu['plant'][V]
        ex = np.zeros(V.shape, bool)
        ex[1:] |= opn[:-1]; ex[:-1] |= opn[1:]; ex[:, 1:] |= opn[:, :-1]; ex[:, :-1] |= opn[:, 1:]; ex[:, :, 1:] |= opn[:, :, :-1]; ex[:, :, :-1] |= opn[:, :, 1:]
        out[tag] = (bur, bur & ex)
    nb = out['후'][0] & ~out['전'][0]; ne = out['후'][1] & ~out['전'][0]
    R['묻힘_새'] += int(nb.sum()); R['그중_드러남'] += int(ne.sum())
    for y, z, x in zip(*np.nonzero(ne)):
        if len(EX) < 40: EX.append(dict(x=int(x+X0), y=int(y-64), z=int(z+Z0), 블록=io.REG.names[Vb[y, z, x]]))
print(dict(R)); print(EX)
json.dump(dict(수치=dict(R), 예=EX), open(HERE/'k9_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
