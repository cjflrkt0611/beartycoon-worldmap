"""12-8 검사: 바뀐 칸 분류·새 판 대조·구리 블록·기록·통행(걷기+사다리 탐색)·뜬 블록"""
import sys, os, hashlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
import cmpw
from collections import Counter, deque
from scipy import ndimage as nd
old = json.load(open(E / '기록_전.json', encoding='utf8')); new = logof(); rep = {}
ka = [json.dumps(e, sort_keys=True, ensure_ascii=False) for e in old]; kb = [json.dumps(e, sort_keys=True, ensure_ascii=False) for e in new]
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:16]
rep['기록'] = dict(전=len(old), 후=len(new), 내용같음=ka == kb, storage파일같음=h(BK / 'data/bt_place/command_storage.dat') == h(WD / 'data/bt_place/command_storage.dat'),
                 scoreboard파일같음=(h(BK / 'data/scoreboard.dat') == h(WD / 'data/scoreboard.dat')) if (BK / 'data/scoreboard.dat').exists() else '파일 없음')
print('기록', rep['기록'], sorted(p.name for p in (WD / 'data').iterdir())[:12])
T = [('길드 회관', old[4], 0), ('우물', old[19], 1), ('발전소 서(2984)', old[26], 0), ('발전소 동(3169)', old[27], 0), ('발전소 가운데(3087)', old[31], 0)]
def inb(b, x, y, z): return (x >= b['x1']) & (x <= b['x2']) & (y >= b['y1']) & (y <= b['y2']) & (z >= b['z1']) & (z <= b['z2'])
tot_out = 0; cls = {}
for f in sorted(E.glob('바뀐칸_r.*.npz')):
    D = np.load(f, allow_pickle=True); x, y, z, a, b = D['x'], D['y'], D['z'], D['전'], D['후']; left = np.ones(len(x), bool); r = {}
    for nm_, e, _ in T:
        mb = inb(e['box'], x, y, z) & left
        if mb.any():
            pairs = [str(p).replace('minecraft:', '') + ' → ' + str(q).replace('minecraft:', '') for p, q in zip(a[mb], b[mb])]
            r[nm_] = dict(칸=int(mb.sum()), 전후=Counter(pairs).most_common(40))
        left &= ~mb
    r['상자 밖'] = int(left.sum()); tot_out += int(left.sum())
    if left.any(): r['밖_예'] = [(int(x[i]), int(y[i]), int(z[i]), str(a[i]), str(b[i])) for i in np.nonzero(left)[0][:20]]
    r['블록엔티티차이'] = len(json.loads(str(D['블록엔티티_후'])))
    cls[f.stem] = r
    for k, v in r.items():
        if isinstance(v, dict):
            print(f.stem, k, v['칸'], '칸')
            for s, c in v['전후']: print('     ', c, s[:210])
        else: print(f.stem, k, v)
rep['바뀐칸'] = cls; rep['상자 밖 합'] = tot_out
W = World(WD); WB = World(BK)
for nm_, e, gd in T:
    res, P, K, A = cmpw.cmp(W, e['n'], e['r'], e['gm'], e['x'], e['y'], e['z'], gd, 10); noprop = np.array(['[' not in k for k in K]); ds = (A != K) & (base(A) == base(K)) & ~noprop
    cu = np.array(['waxed_weathered_copper' == k.split('[')[0][10:] for k in K])
    r = dict(칸=res['칸'], 이름다름=res['이름다름'], 이름다름_예=res['이름다름_예'], 상태다름=int(ds.sum()), 상태다름_예=Counter((A[ds] + ' → ' + K[ds]).tolist()).most_common(6))
    B0 = world_keys(WB, P)
    if cu.any(): r['구리블록 자리'] = dict(설계=int(cu.sum()), 전_공기=int((base(B0[cu]) == 'minecraft:air').sum()), 후_구리=int((base(A[cu]) == 'minecraft:waxed_weathered_copper').sum()))
    bars = np.array(['copper_bars' in k for k in K])
    if bars.any(): r['구리 창살'] = dict(설계=int(bars.sum()), 전_설계와다름=int((B0[bars] != K[bars]).sum()), 후_설계와다름=int((A[bars] != K[bars]).sum()))
    b = e['box']; V = W.box(b['x1'] - 2, b['y1'] - 2, b['z1'] - 2, b['x2'] + 2, b['y2'] + 2, b['z2'] + 2); nmv = names()[V]
    occ = ~np.isin(nmv, ['air', 'cave_air', 'water']); lab, n = nd.label(occ, structure=np.ones((3, 3, 3)))
    edge = set(np.unique(np.r_[lab[0].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]).tolist()); r['뜬 덩어리'] = sum(1 for j in range(1, n + 1) if j not in edge)
    rep[nm_] = r; print('##', nm_, {k: v for k, v in r.items() if k != '상태다름_예'})
    for s, c in r['상태다름_예']: print('    s', c, s.replace('minecraft:', '')[:200])
# 회관 통행: 걷기(한 칸 오르기, 세 칸까지 내려서기) + 사다리 탐색
e = old[4]; b = e['box']; x1, y1, z1, x2, y2, z2 = b['x1'] - 6, b['y1'] - 2, b['z1'] - 6, b['x2'] + 6, b['y2'] + 2, b['z2'] + 6
V = W.box(x1, y1, z1, x2, y2, z2); keys = np.array(io.REG.keys, object)[V]; nmv = names()[V]
def cls_pass(n, k):
    if n in ('air', 'cave_air', 'ladder', 'short_grass', 'fern', 'lever') or 'carpet' in n or 'torch' in n or n.endswith(('_door', '_sign', '_button', '_pressure_plate', '_banner')) or 'fence_gate' in n: return True
    if 'trapdoor' in n: return 'open=true' in k
    return False
PASSM = np.zeros(V.shape, bool)
for idx in np.ndindex(V.shape): PASSM[idx] = cls_pass(nmv[idx], keys[idx])
LAD = nmv == 'ladder'; SOLID = ~PASSM & ~np.isin(nmv, ['water', 'lava'])
H, L_, W_ = V.shape
def ok(y, z, x): return 0 < y < H - 1 and 0 <= z < L_ and 0 <= x < W_
def stand(y, z, x): return ok(y, z, x) and PASSM[y, z, x] and PASSM[y + 1, z, x] and (SOLID[y - 1, z, x] or LAD[y, z, x])
start = (205 - y1, 3231 - z1, 3246 - x1); assert stand(*start), '시작 자리(동쪽 문 밖)에 설 수 없음'
seen = {start}; dq = deque([start])
while dq:
    y, z, x = dq.popleft(); nb = []
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for dy in (0, 1, -1, -2, -3):
            c = (y + dy, z + dz, x + dx)
            if dy == 1 and not (ok(y + 2, z, x) and PASSM[y + 2, z, x]): continue
            if dy < 0 and not all(ok(y + 1 + t, z + dz, x + dx) and PASSM[y + 1 + t, z + dz, x + dx] for t in range(dy, 1)): continue
            if stand(*c): nb.append(c); break
    if LAD[y, z, x]:
        for dy in (1, -1):
            c = (y + dy, z, x)
            if ok(*c) and PASSM[c] and PASSM[c[0] + 1, z, x] and (LAD[c] or (dy == 1 and True) or stand(*c)):
                # 사다리 위로 한 칸 더(꼭대기에서 옆 바닥으로 내려서려면 발이 사다리 꼭대기 위 칸까지 올라가야 함)
                nb.append(c)
    elif ok(y - 1, z, x) and LAD[y - 1, z, x]:
        nb.append((y - 1, z, x))
    for c in nb:
        if c not in seen: seen.add(c); dq.append(c)
R = np.array(sorted(seen)); ry = R[:, 0] + y1; rx = R[:, 2] + x1; rz = R[:, 1] + z1
inbox = (rx >= b['x1']) & (rx <= b['x2']) & (rz >= b['z1']) & (rz <= b['z2']); onfloor = np.array([bool(SOLID[c[0] - 1, c[1], c[2]]) for c in R])
fl_ = Counter(ry[inbox & onfloor].tolist()); print('회관: 동쪽 문 밖에서 닿는 칸', len(R), '| 상자 안 바닥 위(발 높이: 칸 수)', sorted(fl_.items()))
# 설 수 있는데 안 닿는 바닥(상자 안)
allstand = [(yy, zz, xx) for yy in range(1, H - 1) for zz in range(L_) for xx in range(W_) if b['x1'] <= xx + x1 <= b['x2'] and b['z1'] <= zz + z1 <= b['z2'] and SOLID[yy - 1, zz, xx] and PASSM[yy, zz, xx] and PASSM[yy + 1, zz, xx]]
un = Counter(yy + y1 for (yy, zz, xx) in allstand if (yy, zz, xx) not in seen); print('  상자 안 설 수 있는데 안 닿는 칸(발 높이: 칸 수)', sorted(un.items()))
DIR = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}; dres = []
for yy, zz, xx in np.argwhere(np.ones(V.shape, bool)):
    n = nmv[yy, zz, xx]
    if not n.endswith('_door') or 'trapdoor' in n or 'half=lower' not in keys[yy, zz, xx]: continue
    x, y, z = int(xx + x1), int(yy + y1), int(zz + z1); dx, dz = DIR[re.search(r'facing=(\w+)', keys[yy, zz, xx]).group(1)]; sides = []
    for s in (1, -1):
        c = (yy, zz + s * dz, xx + s * dx); sides.append(dict(자리=(x + s * dx, y, z + s * dz), 설수있음=bool(stand(*c)), 닿음=c in seen))
    dres.append(dict(문=(x, y, z), 양쪽=sides)); print('  문', (x, y, z), [(s['자리'], '설 수 있음' if s['설수있음'] else '못 섬', '닿음' if s['닿음'] else '안 닿음') for s in sides])
cols = {}
for yy, zz, xx in np.argwhere(LAD): cols.setdefault((int(xx + x1), int(zz + z1)), []).append(int(yy + y1))
lres = []
for (x, z), ys in sorted(cols.items()):
    ys.sort(); top = ys[-1]
    off = [(int(c[2] + x1), int(c[0] + y1), int(c[1] + z1)) for c in seen if abs(c[2] + x1 - x) + abs(c[1] + z1 - z) == 1 and c[0] + y1 >= top and SOLID[c[0] - 1, c[1], c[2]]]
    lres.append(dict(사다리_x=x, z=z, y범위=(ys[0], top), 칸=len(ys), 이어짐=(top - ys[0] + 1 == len(ys)), 꼭대기_닿음=((top - y1, z - z1, x - x1) in seen), 꼭대기에서_내려선_바닥=sorted(off)[:3])); print('  사다리', lres[-1])
rep['회관 통행'] = dict(닿는칸=len(R), 바닥높이별=sorted(fl_.items()), 안닿는바닥=sorted(un.items()), 문=dres, 사다리=lres)
json.dump(rep, open(Q / '검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
