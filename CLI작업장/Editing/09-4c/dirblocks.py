"""09-4c: 두 건물 설계도의 방향 있는 블록(facing·덩굴 면·axis) 수와, 세계에 놓인 상태가 돌림을 반영했는지 보기.
판정: 덩굴은 붙은 면 쪽 이웃이 꽉 찬 블록인지(설계도 그대로 면 vs 돌린 면). 실행: python -I -X utf8 dirblocks.py"""
import sys, json, struct, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], 'none']
import check_schem as C
io, L, K2 = C.io, C.L, C.K2
DV = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
INV = {v: k for k, v in DV.items()}
out = {}
for stem in ('bt_way2_w13_stone_circle', 'bt_way2_w9_ruin_arch'):
    w = json.load(open(C.QA/'두건물_대조.json', encoding='utf8'))[stem]
    rr, O, (W2, H2, L2) = C.loadp(C.SCH/f'{stem}.schem')
    cnt = collections.Counter()
    for k in O.reshape(-1).tolist():
        n, p = K2.parse_key(k)
        if any(t in p for t in ('facing', 'axis', 'north', 'rotation')) and K2.short(n) not in C.AIRS:
            if K2.short(n).endswith(('_wall', '_fence', '_pane', 'iron_bars')): continue
            cnt[K2.short(n) + ':' + ','.join(sorted(set(p) & {'facing', 'axis', 'north', 'south', 'east', 'west', 'rotation'}))] += 1
    # 세계의 계단: 높은 쪽(facing) 이웃이 꽉 찬지 — 설계도 facing 그대로 vs 돌린 facing
    off = struct.unpack('>3i', rr['Offset'][1]); ax, ay, az = -off[0], -off[1], L2 - 1
    A = w['기준']; R = w['돌림']; m = w['뒤집기']; bx = w['상자']
    V, (X0, Z0) = L.read_box(bx['x1'] - 3, bx['z1'] - 3, bx['x2'] + 3, bx['z2'] + 3)
    solid = lambda x, y, z: io.REG.names[int(V[y + 64, z - Z0, x - X0])] not in ('air', 'cave_air', 'short_grass', 'tall_grass', 'vine', 'moss_carpet', 'water')
    st = collections.Counter(); bad = []
    for ly in range(H2):
        for lz in range(L2):
            for lx in range(W2):
                n, p = K2.parse_key(O[ly, lz, lx]); s = K2.short(n)
                if not (s.endswith('_stairs') and 'facing' in p): continue
                dx, dz = C.T(lx - ax, lz - az, R, m); x, y, z = A[0] + dx, A[1] + ly - ay, A[2] + dz
                gk = io.REG.keys[int(V[y + 64, z - Z0, x - X0])]
                wf = K2.parse_key(gk)[1].get('facing')
                rf = INV[C.T(*DV[p['facing']], R, m)]
                st[f'세계facing=설계도:{wf == p["facing"]} 세계facing=돌린것:{wf == rf}'] += 1
                if wf != rf: bad.append([x, y, z, wf, rf])
    vine = collections.Counter(); vbad = []
    for ly in range(H2):
        for lz in range(L2):
            for lx in range(W2):
                if K2.short(K2.parse_key(O[ly, lz, lx])[0]) != 'vine': continue
                dx, dz = C.T(lx - ax, lz - az, R, m); x, y, z = A[0] + dx, A[1] + ly - ay, A[2] + dz
                n2, p2 = K2.parse_key(io.REG.keys[int(V[y + 64, z - Z0, x - X0])])
                if K2.short(n2) != 'vine': vine['세계에 덩굴 없음'] += 1; continue
                faces = [f for f in DV if p2.get(f) == 'true']
                ok = [f for f in faces if solid(x + DV[f][0], y, z + DV[f][1])]
                vine['전체'] += 1
                if not ok and not (p2.get('up') == 'true' and solid(x, y + 1, z)):
                    vine['붙은 면 뒤가 모두 빈칸'] += 1; vbad.append([x, y, z, ','.join(faces)])
    thin = collections.Counter()
    for k in O.reshape(-1).tolist():
        n, p = K2.parse_key(k); s = K2.short(n)
        if K2.THIN(s):
            thin['전체'] += 1
            if p.get('north') != p.get('south') or p.get('east') != p.get('west'): thin['이음_비대칭(돌리면 바뀜)'] += 1
    out[stem] = dict(세계덩굴=dict(vine), 세계덩굴_뜬것=vbad, 얇은블록=dict(thin), 돌림=R, 방향블록=dict(cnt), 계단판정=dict(st), 계단_돌림안됨=bad)
    print(stem, out[stem])
json.dump(out, open(C.QA/'두건물_방향블록.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
