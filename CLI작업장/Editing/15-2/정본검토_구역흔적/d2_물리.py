"""정본검토 3: 쓴 칸 둘레 뜬 블록·외톨이, 받침 없는 덩어리, 물·용암 (지금 정본, 읽기만).
쓴 칸 = 구역 목록 ∪ 흔적 목록. 둘레 = 쓴 칸과 6이웃."""
import collections, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc import *
from scipy import ndimage as nd
Z = zone(); T = trace()
W = {}
for c in Z: W[(c['x'], c['y'], c['z'])] = 'Z'
for c in T: W[(c['x'], c['y'], c['z'])] = 'T:'+c['왜']
raws = {}
vc = {}
def vol(cx, cz, base=CUR):
    k = (cx, cz, str(base))
    if k not in vc:
        fn = base/f'r.{cx >> 5}.{cz >> 5}.mca'
        if fn not in raws: raws[fn] = fn.read_bytes() if fn.exists() else None
        r = raws[fn]; v = None
        if r is not None:
            p = io.payload(r, (cz & 31)*32+(cx & 31))
            if p: v = io.chunk_volume(io.parse(p)[1]).astype(np.int32)
        vc[k] = v
    return vc[k]
def at(x, y, z, base=CUR):
    v = vol(x >> 4, z >> 4, base)
    if v is None or not -64 <= y < 320: return io.AIR
    return int(v[y+64, z & 15, x & 15])
nm = lambda i: io.REG.names[i]
SOIL = set('grass_block dirt coarse_dirt podzol rooted_dirt mud moss_block pale_moss_block farmland mycelium dirt_path muddy_mangrove_roots'.split())
DRYOK = SOIL | set('sand red_sand suspicious_sand terracotta'.split())
GRAV = lambda n: n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or n.endswith('concrete_powder')
DOUBLE = {'tall_grass', 'large_fern', 'sunflower', 'lilac', 'rose_bush', 'peony', 'pitcher_plant'}
cnt = collections.Counter(); ex = collections.defaultdict(list)
def note(tag, item, n=400):
    cnt[tag] += 1
    if len(ex[tag]) < n: ex[tag].append(item)
check = set()
for (x, y, z) in W:
    for d in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        check.add((x+d[0], y+d[1], z+d[2]))
print('볼 칸', len(check), flush=True)
done = 0
for (x, y, z) in sorted(check, key=lambda k: (k[0] >> 4, k[2] >> 4)):
    done += 1
    if done % 50000 == 0:
        print(done, dict(cnt), flush=True)
        if len(vc) > 600: vc.clear()
    b = at(x, y, z); n = nm(b)
    if n in C.AIRS: continue
    below = at(x, y-1, z); bn = nm(below); kb = kinds()[below]
    k = kinds()[b]; src = W.get((x, y, z), '둘레')
    def rec():
        e = B0 if (B0/f'r.{x >> 9}.{z >> 9}.mca').exists() else B2
        e0, e1 = at(x, y, z, e), at(x, y-1, z, e)
        return dict(x=x, y=y, z=z, 블록=io.REG.keys[b], 밑=io.REG.keys[below], 출처=src[:20], 이전부터_같음=(e0 == b and e1 == below), 이전=io.REG.keys[e0], 이전밑=io.REG.keys[e1])
    key = 'tall_dry_grass' if n == 'tall_dry_grass' else n
    if n in DOUBLE:
        half = io.REG.props[b].get('half')
        if half == 'upper':
            if bn != n: note('두 칸 식물 윗반쪽만', rec())
            continue
        up = at(x, y+1, z)
        if nm(up) != n: note('두 칸 식물 아랫반쪽만', rec())
        if bn not in (DRYOK if 'dry' in n else SOIL): note('식물 받침 없음/맞지 않음', rec())
        continue
    if n in ('short_dry_grass', 'dead_bush'):
        if bn not in DRYOK: note('식물 받침 없음/맞지 않음', rec())
        continue
    if n in ('moss_carpet', 'pale_moss_carpet', 'snow') or n.endswith('_carpet'):
        if kb in (0, 1) or (kb == 2 and bn not in ('snow',)): note('덮개(카펫) 공중·식물 위', rec())
        continue
    if k == 2:      # 그 밖 덮개 식물(꽃·풀)
        if n in ('vine', 'glow_lichen', 'pale_hanging_moss', 'hanging_roots', 'cave_vines', 'cave_vines_plant', 'spore_blossom', 'cocoa', 'sculk_vein', 'weeping_vines'): continue
        if n in ('lily_pad',): continue
        if n in ('cactus', 'sugar_cane', 'bamboo') and bn == n: continue
        if bn not in SOIL: note('식물 받침 없음/맞지 않음', rec())
        continue
    if GRAV(n) and kb in (0, 1, 2): note('떨어질 블록(자갈·모래·가루) 밑이 빔', rec())
    if n == 'lantern' and io.REG.props[b].get('hanging') == 'false' and kb in (0, 1, 2): note('랜턴 받침 없음', rec())
    if src != '둘레' and k >= 3:
        nb = [at(x+a, y+bb, z+cc) for a, bb, cc in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        if all(kinds()[q] in (0, 1, 2) for q in nb): note('외톨이(6이웃 모두 공기·식물·물)', rec())
    # 틈 가장자리: 나무 줄기·블록 바로 밑을 파낸 칸
    if (x, y-1, z) in W and W[(x, y-1, z)].startswith('T:틈') and kb == 0 and k >= 3 and src == '둘레':
        note('파낸 칸 바로 위에 남은 블록(돌출·처마)', rec(), 20)
print('칸 검사 끝', dict(cnt), flush=True)
# ---- 받침 없는 덩어리: 흔적·틈 자리 상자에서 6연결 덩어리가 상자 면에 닿지 않으면 뜬 것
sp = spots(); boxes = []
for s in sp['흔적']: boxes.append(('흔적%d %s' % (s['번호'], s['종류']), s['x']-12, s['z']-12, s['x']+12, s['z']+12, s['땅']-8, s['땅']+14))
tcar = collections.defaultdict(list)
for c in T:
    if c['왜'].startswith('틈'): tcar[c['왜'].split()[0]].append((c['x'], c['y'], c['z']))
for t, cl in tcar.items():
    a = np.array(cl); boxes.append((t, a[:, 0].min()-8, a[:, 2].min()-8, a[:, 0].max()+8, a[:, 2].max()+8, a[:, 1].min()-4, a[:, 1].max()+16))
flo = []
vc.clear()
for name, x0, z0, x1, z1, y0, y1 in boxes:
    x0, z0, x1, z1, y0, y1 = map(int, (x0, z0, x1, z1, y0, y1))
    A = np.zeros((y1-y0+1, z1-z0+1, x1-x0+1), np.int32)
    for yy in range(y0, y1+1):
        pass
    for cz in range(z0 >> 4, (z1 >> 4)+1):
        for cx in range(x0 >> 4, (x1 >> 4)+1):
            v = vol(cx, cz)
            if v is None: continue
            xa, xb = max(x0, cx*16), min(x1, cx*16+15); za, zb = max(z0, cz*16), min(z1, cz*16+15)
            A[:, za-z0:zb-z0+1, xa-x0:xb-x0+1] = v[y0+64:y1+65, za-cz*16:zb-cz*16+1, xa-cx*16:xb-cx*16+1]
    K = kinds()[A]; solid = K >= 3
    lab, nl = nd.label(solid)
    edge = set(np.unique(np.concatenate([lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()])))
    for l in range(1, nl+1):
        if l in edge: continue
        pts = np.argwhere(lab == l); wr = sum(1 for p in pts if (x0+p[2], y0+p[0], z0+p[1]) in W)
        p = pts[0]; names_ = collections.Counter(io.REG.names[A[tuple(q)]] for q in pts)
        under = [kinds()[A[q[0]-1, q[1], q[2]]] if q[0] > 0 else -1 for q in pts]
        flo.append(dict(자리=name, 칸수=len(pts), 쓴칸=wr, 예=(x0+int(p[2]), y0+int(p[0]), z0+int(p[1])), 블록=dict(names_.most_common(4)), 밑이물=sum(1 for u in under if u == 1)))
    # 물·용암
    if name.startswith('틈'):
        car = np.zeros(A.shape, bool)
        for (x, y, z) in tcar[name]:
            car[y-y0, z-z0, x-x0] = True
        flu = np.isin(A, [i for i, n in enumerate(io.REG.names) if n in ('water', 'lava', 'bubble_column')]) | \
              np.array([io.REG.props[i].get('waterlogged') == 'true' for i in range(len(io.REG.names))])[A]
        near = nd.binary_dilation(car, iterations=1); near3 = nd.binary_dilation(car, iterations=3)
        cnt[name+' 물·용암 파낸 칸 안'] += int((flu & car).sum()); cnt[name+' 물·용암 파낸 칸에 닿음'] += int((flu & near & ~car).sum())
        cnt[name+' 물·용암 3칸 안'] += int((flu & near3 & ~car).sum()); cnt[name+' 물·용암 상자 안 전체'] += int(flu.sum())
        cnt[name+' 파낸 칸'] += int(car.sum())
res = dict(통계=dict(cnt), 뜬덩어리=flo, 예=dict(ex))
dump(res, 'd2_물리.json')
print(json.dumps(res['통계'], ensure_ascii=False, indent=1)); print(json.dumps(flo, ensure_ascii=False)[:4000])
for k, v in ex.items(): print(k, v[:5])
