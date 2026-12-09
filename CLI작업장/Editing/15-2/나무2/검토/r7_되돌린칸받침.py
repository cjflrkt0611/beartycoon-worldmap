"""독립 검토 7: 세 목록의 '후'가 받침이 필요한 블록(풀·꽃·눈 층·카펫·묘목 등)이거나 잔디인 칸 — 얹은 뒤 밑이 공기/물이 아닌지.
'후' 이름 분포도 셈. 세계 쓰기 0. python -I -X utf8 r7_되돌린칸받침.py"""
import os, json, glob, collections, importlib.util
import numpy as np
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
def load(fs):
    out = []
    for f in fs: out += json.load(open(f, encoding='utf8'))['칸']
    return out
LS = [('A', load([os.path.join(H, 'plan_엘프가는나무빼기.json')])), ('B', load(sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))))),
      ('C', load([os.path.join(H, 'plan_황혼가문비.json')]))]
res = collections.OrderedDict()
allc = {}
for nm, cs in LS:
    res[f'{nm}_후_이름'] = dict(collections.Counter(c['후'].split('[')[0].split(':')[1] for c in cs).most_common(15))
    for c in cs: allc[(c['x'], c['y'], c['z'])] = c['후']
K = S.luts()
need = []
for nm, cs in LS:
    for c in cs:
        n = c['후'].split('[')[0].split(':')[1]
        i = S.pkey(c['후']); K = S.luts()
        if K['SOFT'][i] and n not in ('glow_lichen', 'hanging_roots', 'pale_hanging_moss', 'spore_blossom', 'vine'): need.append((nm, c))
print('받침 필요한 후 칸', len(need), flush=True)
byw = collections.defaultdict(list)
for nm, c in need: byw[(c['x'] // 256, c['z'] // 256)].append((nm, c))
bad = collections.Counter(); ex = []
for (wx, wz), cs in byw.items():
    V, (OX, OZ) = L.read_box(wx * 256, wz * 256, wx * 256 + 255, wz * 256 + 255)
    for nm, c in cs:
        k = (c['x'], c['y'] - 1, c['z'])
        below = allc.get(k) or io.REG.keys[int(V[c['y'] - 1 + 64, c['z'] - OZ, c['x'] - OX])]
        bn = below.split('[')[0].split(':')[1]
        ok = not (bn in ('air', 'cave_air', 'water') or bn.endswith('_leaves'))
        upper = c['후'].endswith('half=upper]') or 'half=upper' in c['후']
        if upper: ok = True
        if not ok:
            bad[nm] += 1
            if len(ex) < 10: ex.append((nm, c['x'], c['y'], c['z'], c['후'].split('[')[0], bn))
        else: bad[nm + '_ok'] += 1
res['받침필요_후'] = dict(bad); res['받침없음_예'] = ex
json.dump(res, open(os.path.join(OUT, 'r7_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
