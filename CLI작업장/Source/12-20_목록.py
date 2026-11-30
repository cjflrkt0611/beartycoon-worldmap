# -*- coding: utf-8 -*-
"""12-20 목록(읽기만): 경로의 규칙 미달 칸 묶음(폭<5, 머리<4, 블록빛<8), 채광창(동굴 안 하늘빛 들어오는 곳), 사다리·덩굴·기포 기둥 줄, 문턱.
사용: 12-20_목록.py C1 1J"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import importlib.util
sp = importlib.util.spec_from_file_location('w', str(Path(__file__).resolve().parent/'12-20_걷기.py')); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
ED = W.ED
name, tag = sys.argv[1], sys.argv[2]
Z = np.load(ED/f'판독_{name}.npz'); V = Z['V']; keys = [str(k) for k in Z['keys']]; box = [int(v) for v in Z['box']]
x0, z0, x1, z1, y0, y1 = box
T = W.tables(keys); B = np.array(T['b'])
L = np.load(ED/f'{name}_빛.npz'); SK = L['SK']; BL = L['BL']
cells = json.load(open(ED/f'{name}_경로칸_M{tag}.json', encoding='utf8'))
out = collections.OrderedDict()
def clusters(pred, label):
    idx = [i for i, c in enumerate(cells) if c['t'] == 0 and pred(c)]
    groups = []
    for i in idx:
        if groups and i-groups[-1][-1] <= 4: groups[-1].append(i)
        else: groups.append([i])
    res = []
    for gp in groups:
        cs = [cells[i] for i in gp]
        res.append(dict(칸=len(cs), 처음=[cs[0]['x'], cs[0]['y'], cs[0]['z']], 끝=[cs[-1]['x'], cs[-1]['y'], cs[-1]['z']],
                        값최소=min(c[label] for c in cs), 경로순번=[gp[0], gp[-1]]))
    return res
out['폭5미만'] = clusters(lambda c: c['w'] is not None and c['w'] < 5, 'w')
out['머리4미만'] = clusters(lambda c: c['head'] < 4, 'head')
out['블록빛8미만'] = clusters(lambda c: c['bl'] < 8 and c['sk'] < 8, 'bl')
# 사다리·덩굴 줄(같은 x,z 세로로 이어진 것)
cl = T['climb'][V]
lab, n = nd.label(cl, structure=np.array([[[0, 0, 0], [0, 1, 0], [0, 0, 0]], [[0, 0, 0], [0, 1, 0], [0, 0, 0]], [[0, 0, 0], [0, 1, 0], [0, 0, 0]]]))
cols = []
for s in nd.find_objects(lab):
    if s is None: continue
    ys = s[0]; zz = s[1].start; xx = s[2].start
    ln = ys.stop-ys.start
    if ln >= 4:
        cols.append(dict(xz=[xx+x0, zz+z0], Y=[ys.start+y0, ys.stop-1+y0], 길이=ln, 재료=str(B[V[ys.start, zz, xx]])))
cols.sort(key=lambda d: -d['길이'])
# 같은 자리 이웃 줄 묶기(덩굴 벽은 여러 줄)
out['오르는줄_4칸이상'] = len(cols)
used = []
for c in cols:
    for u in used:
        if abs(u['xz'][0]-c['xz'][0]) <= 3 and abs(u['xz'][1]-c['xz'][1]) <= 3 and not (c['Y'][1] < u['Y'][0]-3 or c['Y'][0] > u['Y'][1]+3):
            u['줄'] += 1; u['Y'] = [min(u['Y'][0], c['Y'][0]), max(u['Y'][1], c['Y'][1])]; u['재료'].add(c['재료']); break
    else:
        used.append(dict(xz=c['xz'], Y=list(c['Y']), 줄=1, 재료={c['재료']}))
for u in used: u['재료'] = sorted(u['재료'])
out['오르는곳'] = [u for u in used if u['Y'][1]-u['Y'][0] >= 5]
# 기포 기둥
bub = T['bub'][V]; lab, n = nd.label(bub)
bb = []
for i, s in enumerate(nd.find_objects(lab)):
    m = lab[s] == i+1
    bb.append(dict(X=[s[2].start+x0, s[2].stop-1+x0], Z=[s[1].start+z0, s[1].stop-1+z0], Y=[s[0].start+y0, s[0].stop-1+y0], 칸=int(m.sum())))
out['기포기둥'] = [b for b in bb if b['칸'] >= 8]
# 채광창: 하늘이 곧게 보이지 않는 동굴 공기인데 하늘빛 ≥10, Y 95–200
air = np.isin(B[V], ['air', 'cave_air'])
op = ~W.tables(keys)['nocol'][V]
NY = V.shape[0]
topop = np.where(op.any(0), NY-1-np.argmax(op[::-1], 0), -1)
covered = np.arange(NY)[:, None, None] < topop[None]
win = air & covered & (SK >= 10)
win[:95-y0] = False; win[200-y0:] = False
lab, n = nd.label(win)
ws = []
for i, s in enumerate(nd.find_objects(lab)):
    m = lab[s] == i+1; k = int(m.sum())
    if k >= 15:
        zz, xx = np.nonzero(m.any(0)); yy = np.nonzero(m.any((1, 2)))[0]
        ws.append(dict(칸=k, 가운데=[int(xx.mean()+s[2].start+x0), int(yy.mean()+s[0].start+y0), int(zz.mean()+s[1].start+z0)], Y=[int(yy.min()+s[0].start+y0), int(yy.max()+s[0].start+y0)]))
out['채광창_후보'] = sorted(ws, key=lambda d: -d['칸'])[:12]
json.dump(out, open(ED/f'{name}_목록_M{tag}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=0)[:9000])
