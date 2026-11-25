"""09-4c: 세계 두 건물 = 설계도를 '돌린 상태'로 대조(facing·덩굴/얇은 블록 면·axis 모두 돌려서 비교). 읽기만.
실행: python -I -X utf8 rotcmp.py"""
import sys, json, struct, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], 'none']
import check_schem as C
io, L, K2 = C.io, C.L, C.K2
DV = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
INV = {v: k for k, v in DV.items()}
def rdir(d, R, m): return INV[C.T(*DV[d], R, m)]
def rprops(p, R, m):
    q = dict(p)
    if p.get('facing') in DV: q['facing'] = rdir(p['facing'], R, m)
    if any(d in p for d in DV):
        for d in DV: q.pop(d, None)
        for d in DV:
            if d in p: q[rdir(d, R, m)] = p[d]
    if p.get('axis') in ('x', 'z') and R % 2 == 1: q['axis'] = 'z' if p['axis'] == 'x' else 'x'
    return q
out = {}
w0 = json.load(open(C.QA/'두건물_대조.json', encoding='utf8'))
for stem in ('bt_way2_w13_stone_circle', 'bt_way2_w9_ruin_arch'):
    w = w0[stem]; A = w['기준']; R = w['돌림']; m = w['뒤집기']; bx = w['상자']
    rr, O, (W2, H2, L2) = C.loadp(C.SCH/f'{stem}.schem')
    off = struct.unpack('>3i', rr['Offset'][1]); ax, ay, az = -off[0], -off[1], L2 - 1
    V, (X0, Z0) = L.read_box(bx['x1'] - 2, bx['z1'] - 2, bx['x2'] + 2, bx['z2'] + 2)
    n = same = 0; diff = collections.Counter(); ex = []
    for ly in range(H2):
        for lz in range(L2):
            for lx in range(W2):
                nm0, p = K2.parse_key(O[ly, lz, lx]); s = K2.short(nm0)
                if ly < ay and s in C.AIRS: continue
                dx, dz = C.T(lx - ax, lz - az, R, m); x, y, z = A[0] + dx, A[1] + ly - ay, A[2] + dz
                gid = int(V[y + 64, z - Z0, x - X0]); gn = io.REG.names[gid]
                if s in C.AIRS and gn in C.AIRS: continue
                n += 1
                if s != gn: diff[f'블록 {s}→{gn}'] += 1; ex.append([x, y, z, s, K2.short(io.REG.keys[gid])]); continue
                want = io.REG.get(nm0, **rprops(p, R, m))
                if want == gid: same += 1
                else: diff[f'상태 {s}'] += 1; ex.append([x, y, z, K2.mk(s, rprops(p, R, m)), K2.short(io.REG.keys[gid])])
    out[stem] = dict(돌림=R, 뒤집기=m, 대조칸=n, 같음=same, 다름=dict(diff), 다른예=ex[:40])
    print(stem, '돌림', R, '대조', n, '같음', same, dict(diff), ex[:5])
json.dump(out, open(C.QA/'두건물_돌린상태대조.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
