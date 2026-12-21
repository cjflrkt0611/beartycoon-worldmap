"""22-0 산장 독립검토 1: 백업 대 정본 비교, 이름, 블록엔티티, 덮어쓴 나무·인공 (읽기만)"""
import sys, json, zipfile, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151 as S
QA = WS/'QA/22-0'; BK = WS/'백업/15-1/22-0_설산산장_전/region'
X0, Z0, X1, Z1 = 3680, 300, 3839, 447
V, o = L.read_box(X0, Z0, X1, Z1); B, o2 = L.read_box(X0, Z0, X1, Z1, base=BK)
np.save(Path(__file__).parent/'_V.npy', V); np.save(Path(__file__).parent/'_B.npy', B)
K = io.REG.keys; T = S.tables()
exp = {}
for f in ['산장', '고침1_침대비움', '고침2_침대사슬']:
    for e in json.load(open(QA/(f+'.json'), encoding='utf8')):
        k = (e['x'], e['y'], e['z'])
        if k not in exp: exp[k] = [e['전'], e['후']]
        else: exp[k][1] = e['후']
json.dump({f'{k[0]},{k[1]},{k[2]}': v for k, v in exp.items()}, open(Path(__file__).parent/'_exp.json', 'w', encoding='utf8'))
D = np.argwhere(V != B); out = {}
outside = []; mism = []; before_mism = []
for y, z, x in D:
    k = (int(x+o[0]), int(y-64), int(z+o[1]))
    if k not in exp: outside.append((k, K[B[y, z, x]], K[V[y, z, x]]))
for k, (b, a) in exp.items():
    x, y, z = k; cur = K[V[y+64, z-o[1], x-o[0]]]; old = K[B[y+64, z-o[1], x-o[0]]]
    if cur != a: mism.append((k, a, cur))
    if old != b: before_mism.append((k, b, old))
out['바뀐칸_실측'] = len(D); out['목록칸'] = len(exp); out['목록밖변경'] = len(outside); out['목록밖_예'] = outside[:30]
out['목록후와다름'] = len(mism); out['목록후와다름_예'] = mism[:30]; out['목록전과백업다름'] = len(before_mism); out['전다름_예'] = before_mism[:10]
out['목록중_무변경'] = sum(1 for k, (b, a) in exp.items() if b == a)
# 이름
jar = Path(L.AW).parents[1]/'versions/26.2/26.2.jar'
with zipfile.ZipFile(jar) as zf:
    bs = {Path(n).stem for n in zf.namelist() if n.startswith('assets/minecraft/blockstates/') and n.endswith('.json')}
used = collections.Counter(K[V[y, z, x]] for y, z, x in D)
names = collections.Counter(k.split('[')[0].split(':')[1] for k in used.elements())
out['새이름_종류'] = dict(names.most_common())
out['26.2에없는이름'] = [n for n in names if n not in bs]
# 덮어쓴 나무·인공
ow = collections.Counter(); owx = []
for y, z, x in D:
    b = B[y, z, x]
    if T['tree'][b] or T['art'][b]:
        ow[K[b]] += 1; owx.append((int(x+o[0]), int(y-64), int(z+o[1]), K[b], K[V[y, z, x]]))
out['덮어쓴_나무인공'] = dict(ow); out['덮어쓴_예'] = owx[:40]
# 블록 엔티티
need = ('chest', 'barrel', 'smoker', 'bell', 'beehive', 'campfire', 'furnace', 'bed', 'sign', 'lectern', 'brewing', 'bee_nest', 'decorated_pot', 'shelf', 'banner', 'skull', 'head')
def bes(base):
    r = {}
    raw = (Path(base)/'r.7.0.mca').read_bytes()
    for cz in range(Z0//16, Z1//16+1):
        for cx in range(X0//16, X1//16+1):
            p = io.payload(raw, (cz % 32)*32 + cx % 32)
            if not p: continue
            root = io.parse(p)[1]
            if 'block_entities' in root:
                for e in root['block_entities'][1][1]:
                    r[(io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'))] = e['id'][1]
    return r
BEc = bes(L.AR)
miss = []; have = collections.Counter()
for y, z, x in D:
    k = (int(x+o[0]), int(y-64), int(z+o[1])); n = K[V[y, z, x]].split('[')[0].split(':')[1]
    if any(t in n for t in need) and not n.endswith(('_slab', '_stairs', 'smooth_stone', 'carpet')) and n not in ('chiseled_bookshelf',):
        if k in BEc: have[n] += 1
        else: miss.append((k, n))
out['블록엔티티_있음'] = dict(have); out['블록엔티티_없음'] = miss
# 변경 칸 중 BE 있는데 블록과 안맞는 것
bad = []
for k, i in BEc.items():
    x, y, z = k
    if not (X0 <= x <= X1 and Z0 <= z <= Z1): continue
    if k in exp:
        n = K[V[y+64, z-o[1], x-o[0]]].split('[')[0].split(':')[1]
        idn = i.split(':')[-1]
        ok = idn == n or (idn == 'bed' and n.endswith('_bed')) or (idn == 'campfire' and 'campfire' in n) or (idn == 'sign' and 'sign' in n) or (idn == 'skull' and ('skull' in n or 'head' in n)) or (idn=='banner' and 'banner' in n)
        if not ok: bad.append((k, i, n))
out['블록엔티티_블록불일치'] = bad
# 침대 짝
beds = []
for k, (b, a) in exp.items():
    x, y, z = k; key = K[V[y+64, z-o[1], x-o[0]]]
    if key.split('[')[0].endswith('_bed'):
        p = io.REG.props[io.REG.idx[key]]; d = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[p['facing']]
        s = 1 if p['part'] == 'foot' else -1
        nk = K[V[y+64, z+s*d[1]-o[1], x+s*d[0]-o[0]]]
        if not nk.split('[')[0].endswith('_bed') or io.REG.props[io.REG.idx[nk]].get('part') == p['part']: beds.append((k, key, nk))
        else: beds.append(('ok', k))
out['침대'] = beds
json.dump(out, open(Path(__file__).parent/'c1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(out, ensure_ascii=False, default=str)[:6000])
