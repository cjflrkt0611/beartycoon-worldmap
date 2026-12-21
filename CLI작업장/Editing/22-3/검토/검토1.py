"""22-3 독립 검토 1(읽기만): 이름·속성 유효성, 백업 대 지금 세계 차이, 블록 엔티티, 성질 변화.
python -X utf8 검토1.py > 검토1_출력.txt"""
import sys, json, zipfile, os, collections, re
from pathlib import Path
WS = Path(__file__).resolve().parents[3] / 'CLI작업장' if False else Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sys.path.insert(0, str(WS / 'Source'))
import numpy as np, b31_io as io, b94_lib as L

JAR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
Z = zipfile.ZipFile(JAR)
BS = {}
for n in Z.namelist():
    if n.startswith('assets/minecraft/blockstates/') and n.endswith('.json'):
        BS[n.split('/')[-1][:-5]] = json.loads(Z.read(n))


def props_of(name):
    """blockstates json 에서 보이는 속성 이름→값 집합."""
    d = BS[name]; P = collections.defaultdict(set)
    if 'variants' in d:
        for k in d['variants']:
            if not k: continue
            for kv in k.split(','):
                a, b = kv.split('='); P[a].add(b)
    for part in d.get('multipart', []):
        w = part.get('when')
        if not w: continue
        ws = w.get('OR') or w.get('AND') or [w]
        for c in ws:
            for a, b in c.items():
                for v in str(b).split('|'): P[a].add(v)
    return P


V = json.load(open(WS / 'QA/22-3/변형.json', encoding='utf8'))
print('변형 칸', len(V))
# 1. 이름·속성
bad = collections.Counter(); pairs = collections.Counter()
def split(s):
    n = s.split('[')[0].split(':')[-1]; pr = {}
    if '[' in s:
        for kv in s[s.index('[') + 1:-1].split(','):
            a, b = kv.split('='); pr[a] = b
    return n, pr
for e in V:
    n0, p0 = split(e['전']); n1, p1 = split(e['후'])
    pairs[(n0, n1)] += 1
    if n1 not in BS: bad[('이름없음', n1)] += 1; continue
    P = props_of(n1); P0 = props_of(n0) if n0 in BS else {}
    for a, b in p1.items():
        if a in P:
            if b not in P[a]: bad[('값', n1, a, b)] += 1
        elif a in ('waterlogged', 'powered') :
            # 그림에 안 쓰이는 속성: 전 블록과 같은 열쇠 구성이면 통과
            pass
        else:
            bad[('속성', n1, a)] += 1
    # 전 블록의 그림 속성 열쇠와 후의 그림 속성 열쇠가 같은지
    if set(P) != set(P0): bad[('열쇠다름', n0, n1, tuple(sorted(set(P) ^ set(P0))))] += 1
print('\n[1] 바뀐 재료 쌍', len(pairs))
for (a, b), c in sorted(pairs.items(), key=lambda t: -t[1]): print(f'  {a} -> {b}: {c}')
print('[1] 이름·속성 문제', dict(bad) if bad else '없음')

# 2. 백업 대 지금
B = WS / '백업/15-1/22-3_반복_전/region'
want = {(e['x'], e['y'], e['z']): e for e in V}
seen = set(); outside = []; wrong = []
be_missing = []; be_added = []; be_changed = []; banner_diff = []
for f in sorted(B.glob('r.*.mca')):
    rx, rz = map(int, f.name.split('.')[1:3])
    braw = f.read_bytes(); raw = (L.AR / f.name).read_bytes()
    for i in range(1024):
        pb = io.payload(braw, i); pc = io.payload(raw, i)
        if pb is None and pc is None: continue
        if (pb is None) != (pc is None): print('청크 있음/없음 다름', f.name, i); continue
        rb = io.parse(pb)[1]; rc = io.parse(pc)[1]
        vb = io.chunk_volume(rb); vc = io.chunk_volume(rc)
        cx = rx * 512 + (i % 32) * 16; cz = rz * 512 + (i // 32) * 16
        d = np.argwhere(vb != vc)
        for y, z, x in d:
            p = (cx + int(x), int(y) - 64, cz + int(z))
            s0 = io.REG.keys[vb[y, z, x]]; s1 = io.REG.keys[vc[y, z, x]]
            if p in want:
                seen.add(p)
                if want[p]['전'] != s0 or want[p]['후'] != s1: wrong.append((p, want[p]['전'], s0, want[p]['후'], s1))
            else: outside.append((p, s0, s1))
        def bes(r):
            out = {}
            if 'block_entities' not in r: return out
            for b in r['block_entities'][1][1]:
                out[(io.gint(b, 'x'), io.gint(b, 'y'), io.gint(b, 'z'))] = b
            return out
        Bb = bes(rb); Bc = bes(rc)
        for p in Bb.keys() - Bc.keys(): be_missing.append((p, Bb[p]['id'][1]))
        for p in Bc.keys() - Bb.keys(): be_added.append((p, Bc[p]['id'][1]))
        for p in Bb.keys() & Bc.keys():
            if io.serialize('', Bb[p]) != io.serialize('', Bc[p]):
                be_changed.append((p, Bb[p]['id'][1], sorted(set(Bb[p]) ^ set(Bc[p])), [k for k in Bb[p] if k in Bc[p] and io.serialize('', {k: Bb[p][k]}) != io.serialize('', {k: Bc[p][k]})]))
print('\n[2] 목록 칸 중 실제 바뀐 칸', len(seen), '/', len(want))
miss = [p for p in want if p not in seen]
print('[2] 목록에 있는데 세계가 그대로인 칸', len(miss), miss[:10])
print('[2] 목록과 전·후가 다른 칸', len(wrong), wrong[:10])
print('[2] 목록 밖 변경', len(outside))
for t in outside[:40]: print('   ', t)
print('[2] 블록 엔티티 사라짐', len(be_missing), be_missing[:20])
print('[2] 블록 엔티티 새로 생김', len(be_added), be_added[:20])
print('[2] 블록 엔티티 내용 바뀜', len(be_changed))
for t in be_changed[:40]: print('   ', t)
# 깃발: 바뀐 깃발 칸에 블록 엔티티가 있고 무늬가 백업과 같은지는 위 be_changed 로 판정
ban = [p for p, e in want.items() if 'banner' in e['전']]
print('[2] 색 바뀐 깃발 칸', len(ban))

# 3. 성질 변화
GRAV = ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel', 'anvil', 'chipped_anvil', 'damaged_anvil', 'pointed_dripstone', 'scaffolding', 'dragon_egg')
grav = [e for e in V if split(e['후'])[0] in GRAV or split(e['후'])[0].endswith('concrete_powder')]
print('\n[3] 떨어지는 블록으로 바뀐 칸', len(grav))
LIGHT = ('torch', 'lantern', 'glowstone', 'sea_lantern', 'shroomlight', 'froglight', 'campfire', 'bulb', 'end_rod', 'candle', 'jack_o_lantern', 'magma', 'redstone_lamp', 'beacon', 'fire', 'light')
lt = collections.Counter((split(e['전'])[0], split(e['후'])[0]) for e in V if any(t in e['전'] or t in e['후'] for t in LIGHT))
print('[3] 빛 관련 블록 바뀜', dict(lt))
FL = ('planks', 'log', 'wood', 'wool', 'carpet', 'fence', 'stairs', 'slab', 'leaves', 'banner', 'door', 'trapdoor', 'bookshelf', 'hay')
WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'bamboo')
def flam(n):
    if any(w in n for w in ('wool', 'carpet', 'hay_block', 'bookshelf', 'banner', 'leaves')): return True
    if 'crimson' in n or 'warped' in n: return False
    return any(n.startswith(w + '_') or n.startswith('stripped_' + w + '_') for w in WOODS) and not n.endswith(('_door', '_trapdoor', '_sign', 'button', 'pressure_plate'))
newfl = collections.Counter((split(e['전'])[0], split(e['후'])[0]) for e in V if flam(split(e['후'])[0]) and not flam(split(e['전'])[0]))
print('[3] 안 타던 재료가 타는 재료로', dict(newfl))
# 불·용암·모닥불 근처 (타는 재료 바뀐 칸 기준 반경 2~3)
ex = collections.defaultdict(list)
for e in V: ex[(e['x'] >> 4, e['z'] >> 4)].append(e)
HOT = ('fire', 'soul_fire', 'lava', 'campfire', 'soul_campfire', 'magma_block')
hot = collections.Counter(); hotlist = []
for (cx, cz), es in ex.items():
    Vv, (ox, oz) = L.read_box(cx * 16 - 4, cz * 16 - 4, cx * 16 + 19, cz * 16 + 19)
    names = np.array(io.REG.names, dtype=object)
    for e in es:
        n1 = split(e['후'])[0]
        if not flam(n1): continue
        x, y, z = e['x'] - ox, e['y'] + 64, e['z'] - oz
        blk = Vv[max(0, y - 2):y + 4, z - 3:z + 4, x - 3:x + 4]
        nm = set(names[np.unique(blk)]) if blk.size else set()
        h = nm & set(HOT)
        if h:
            for t in h: hot[t] += 1
            hotlist.append(((e['x'], e['y'], e['z']), n1, sorted(h)))
print('[3] 타는 재료(바뀐 칸) 3칸 안에 불·용암·모닥불', dict(hot), len(hotlist))
for t in hotlist[:30]: print('   ', t)
# 산화: 밀랍 안 칠한 구리
cu = collections.Counter()
for e in V:
    n1 = split(e['후'])[0]
    if ('copper' in n1 or 'lightning_rod' in n1):
        cu['밀랍' if n1.startswith('waxed_') else '안칠함'] += 1
print('[3] 바뀐 구리 칸 밀랍 여부', dict(cu))
json.dump(dict(outside=outside[:2000], wrong=wrong, be_missing=be_missing, hot=hotlist), open(Path(__file__).parent / '검토1.json', 'w', encoding='utf8'), ensure_ascii=False, default=str)
