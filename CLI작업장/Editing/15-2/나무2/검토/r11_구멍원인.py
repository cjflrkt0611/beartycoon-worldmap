"""독립 검토 11: 12/08 심은 나무(남기는 것) 설계 칸을 목록이 원목·잎 아닌 것으로 바꾸는 칸(구멍) — 목록별 수, 나무별, 원인(12/08 계획 '후'와 지금이 다름 등).
목록 '전' = 지금 정본(r1에서 불일치 0 확인)이므로 세계를 다시 읽지 않음. 세계 쓰기 0.  python -I -X utf8 r11_구멍원인.py"""
import os, json, glob, collections, importlib.util
import numpy as np
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토'); TD = os.path.join(H, '..', '나무')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io = S.io
S.load_lib()
PL = json.load(open(os.path.join(H, '심은나무.json'), encoding='utf8'))
KEEP = [('엘프', p) for p in PL['엘프'] if p['t'] not in S.BANT] + [('황혼', p) for p in PL['황혼']]
LS = {'A': {(c['x'], c['y'], c['z']): c for c in json.load(open(os.path.join(H, 'plan_엘프가는나무빼기.json'), encoding='utf8'))['칸']},
      'C': {(c['x'], c['y'], c['z']): c for c in json.load(open(os.path.join(H, 'plan_황혼가문비.json'), encoding='utf8'))['칸']}}
K = S.luts()
def tl(s): i = S.pkey(s); K = S.luts(); return bool(K['LOG'][i] or K['LF'][i])
holes = collections.defaultdict(list)
for reg, p in KEEP:
    d = S.LIB[p['t']]; vx, vz, vb = S.variant(p['t'], p['rot'] // 90)
    for a, b, c, bb in zip(vx + p['x'], d['y'] + p['y'], vz + p['z'], vb):
        k = (int(a), int(b), int(c)); des = io.REG.keys[int(bb)]
        if not tl(des): continue
        for nm, D in LS.items():
            e = D.get(k)
            if e and e['전'] == des and not tl(e['후']):
                holes[(nm, p['t'], p['x'], p['z'])].append(dict(칸=k, 전=e['전'], 후=e['후'], 왜=e['왜'][:40]))
res = collections.OrderedDict()
for nm in LS:
    hs = {k: v for k, v in holes.items() if k[0] == nm}
    res[f'{nm}_구멍칸'] = sum(len(v) for v in hs.values()); res[f'{nm}_구멍난그루'] = len(hs)
    res[f'{nm}_구멍왜'] = dict(collections.Counter(h['왜'][:14] for v in hs.values() for h in v))
    res[f'{nm}_구멍설계'] = dict(collections.Counter(k[1] for k in hs))
    res[f'{nm}_구멍블록'] = dict(collections.Counter(h['전'].split('[')[0] for v in hs.values() for h in v))
    res[f'{nm}_구멍큰그루'] = sorted([(k[1], k[2], k[3], len(v)) for k, v in hs.items()], key=lambda r: -r[3])[:10]
# 원인: 12/08 계획에서 그 칸 '후'
want = {h['칸']: k for k, v in holes.items() for h in v}
plan = {}
for f in sorted(glob.glob(os.path.join(TD, 'plan_황혼_[0-9]*.json'))) + sorted(glob.glob(os.path.join(TD, 'plan_엘프_[0-9]*.json'))):
    for c in json.load(open(f, encoding='utf8'))['칸']:
        k = (c['x'], c['y'], c['z'])
        if k in want: plan[k] = c
cause = collections.Counter(); ex = []
for k, key in want.items():
    nm = key[0]; e = LS[nm][k]; pl = plan.get(k)
    if pl is None: why = '12/08계획에 그 칸 없음'
    elif pl['후'] == e['전']: why = '12/08계획후=지금(→ 심은 칸인데 지움)'
    else: why = '12/08계획후≠지금'
    cause[(nm, why)] += 1
    if len(ex) < 8: ex.append(dict(칸=k, 나무=key[1:], 지금=e['전'], 계획후=pl['후'] if pl else None, 계획왜=pl['왜'][:40] if pl else None))
res['원인'] = {f'{a}|{b}': v for (a, b), v in cause.items()}; res['원인예'] = ex
json.dump(res, open(os.path.join(OUT, 'r11_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str)[:7000])
