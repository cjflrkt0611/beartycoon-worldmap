"""독립 검토 3: C(황혼 가문비)에서 '잎·원목 바꾸기' 칸이 어느 심은 나무(설계 번호·모양)에 들었는지, 나무 모양이 어떻게 되는지,
jungle_leaves 24칸의 둘레. 세계 쓰기 0. → r3_결과.json
python -I -X utf8 r3_황혼바꾼나무.py"""
import sys, os, json, re, collections, importlib.util, time
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
C = json.load(open(os.path.join(H, 'plan_황혼가문비.json'), encoding='utf8'))['칸']
sw = [c for c in C if c['왜'].startswith('황혼 가문비 → 심은')]
dl = [c for c in C if c['왜'] == '황혼 가문비 나무 지움']
S.load_lib()
PL = json.load(open(os.path.join(H, '심은나무.json'), encoding='utf8'))['황혼']
enc = lambda x, y, z: (np.asarray(x, np.int64) * 8192 + np.asarray(z, np.int64)) * 512 + (np.asarray(y, np.int64) + 64)
swc = enc([c['x'] for c in sw], [c['y'] for c in sw], [c['z'] for c in sw])
swmap = {int(k): c for k, c in zip(swc, sw)}
dlc = enc([c['x'] for c in dl], [c['y'] for c in dl], [c['z'] for c in dl])
sx = np.array([c['x'] for c in sw]); sz = np.array([c['z'] for c in sw])
res = collections.OrderedDict(); per = []
K = S.luts()
for p in PL:
    if len(sx) == 0: break
    if np.min(np.abs(sx - p['x']) + np.abs(sz - p['z'])) > 50: continue
    d = S.LIB[p['t']]; vx, vz, vb = S.variant(p['t'], p['rot'] // 90)
    X, Y, Z = vx + p['x'], d['y'] + p['y'], vz + p['z']
    cc = enc(X, Y, Z); m = np.isin(cc, swc); md = np.isin(cc, dlc)
    if not m.any() and not md.any(): continue
    N = io.REG.names
    vb = np.asarray(vb)
    spr = np.array(['spruce' in N[b] for b in vb]); tl = K['LOG'][vb] | K['LF'][vb]
    newn = collections.Counter(swmap[int(k)]['후'].split('[')[0].split(':')[1] for k in cc[m])
    other_leaf = collections.Counter(N[b] for b in vb if K['LF'][b] and 'spruce' not in N[b])
    r = S.CSVR.get(p['t'], {})
    per.append(dict(t=p['t'], x=p['x'], z=p['z'], 모양=r.get('모양'), 계열=r.get('계열'), 설계칸=int(tl.sum()), 설계가문비칸=int((spr & tl).sum()),
                    바뀐칸=int(m.sum()), 지운칸=int(md.sum()), 바뀐것=dict(newn), 설계의다른잎=dict(other_leaf.most_common(3))))
res['바꾼칸합'] = len(sw); res['바꾼칸_나무에서찾음'] = sum(q['바뀐칸'] for q in per); res['지움칸이_심은나무설계안'] = sum(q['지운칸'] for q in per)
res['바뀐그루'] = sum(1 for q in per if q['바뀐칸'])
res['바뀐그루_모양'] = dict(collections.Counter(q['모양'] for q in per if q['바뀐칸']))
res['바뀐그루_계열'] = dict(collections.Counter(q['계열'] for q in per if q['바뀐칸']))
res['바뀐그루_설계번호'] = dict(collections.Counter(q['t'] for q in per if q['바뀐칸']).most_common(20))
# 설계 전체가 가문비(다른 잎 없음)인 나무 = 가문비 모양 그대로 잎만 참나무
allspr = [q for q in per if q['바뀐칸'] and not q['설계의다른잎']]
res['가문비만으로된설계_바뀐그루'] = len(allspr); res['그예'] = allspr[:8]
mix = [q for q in per if q['바뀐칸'] and q['설계의다른잎']]
res['섞인설계_바뀐그루'] = len(mix)
# 섞인 설계에서 바꾼 잎 종류 = 설계의 다른 잎 중 가장 많은 것과 같은지
same = sum(1 for q in mix if q['바뀐것'] and max(q['바뀐것'], key=q['바뀐것'].get).replace('_leaves', '') in [k.replace('_leaves', '') for k in q['설계의다른잎']])
res['섞인설계_바꾼잎이_설계다른잎과같음'] = same
res['지움칸이든_심은나무'] = [q for q in per if q['지운칸']][:10]
# jungle_leaves 24칸 둘레
jg = [c for c in sw if 'jungle_leaves' in c['후']]
jt = collections.Counter()
for c in jg:
    hit = [q for q in per if q['바뀐것'].get('jungle_leaves')]
res['jungle잎_그루'] = [dict((k, q[k]) for k in ('t', 'x', 'z', '모양', '계열', '바뀐것', '설계의다른잎')) for q in per if q['바뀐것'].get('jungle_leaves')]
res['jungle잎_칸예'] = [(c['x'], c['y'], c['z']) for c in jg[:6]]
# jungle 칸 둘레(정본, 반지름 4) 잎 구성
if jg:
    xs = [c['x'] for c in jg]; zs = [c['z'] for c in jg]
    V, (OX, OZ) = L.read_box(min(xs) - 8, min(zs) - 8, max(xs) + 8, max(zs) + 8)
    N = io.REG.names; K = S.luts()
    out = []
    for c in jg[:24]:
        y, z, x = c['y'] + 64, c['z'] - OZ, c['x'] - OX
        sub = V[y - 4:y + 5, z - 4:z + 5, x - 4:x + 5].ravel()
        out.append(((c['x'], c['y'], c['z']), dict(collections.Counter(N[v] for v in sub if K['LF'][v] or K['LOG'][v]).most_common(4))))
    res['jungle칸_둘레9칸_구성(정본)'] = out[:8]
json.dump(dict(res=res, per=per), open(os.path.join(OUT, 'r3_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str)[:8000])
