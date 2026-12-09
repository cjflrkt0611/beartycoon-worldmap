"""엘프 바깥 숲에서 '위로 길기만 한' 도감 나무 빼기 목록(세계 쓰기 0). python -I -X utf8 n2_엘프가는나무.py
대상 도감 번호 BAN(모양 '좁고 높은형'·'기둥형' 이고 키/폭 1.7 이상). 12/08 심은 기록(plan_엘프_*.json '왜')으로 그루별 칸을 찾는다.
- 지금 정본 칸이 심은 '후'와 같을 때만 '전'으로 되돌림(그 뒤 다른 고침이 바꾼 칸은 건드리지 않음).
- 남기는 이웃 나무 설계가 그 칸에 있으면 이웃 나무 블록으로(구멍 방지).
- 되돌릴 '전'이 두 칸 식물 반쪽이면 공기로(반쪽 식물 방지).
→ plan_엘프가는나무빼기.json, 빼는나무.json"""
import sys, os, json, re, glob, collections, importlib.util, time
import numpy as np
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'; H = os.path.dirname(os.path.abspath(__file__)); TD = os.path.join(H, '..', '나무')
sp = importlib.util.spec_from_file_location('s3', os.path.join(TD, 's3_배정.py')); S3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(S3)
io, L = S3.io, S3.L
BAN = {'t075', 't111', 't109', 't110', 't159', 't098', 't097', 't165', 't160', 't284'}
S3.load_lib()
P = json.load(open(os.path.join(H, '심은나무.json'), encoding='utf8'))['엘프']
key = lambda p: (p['t'], p['x'], p['z'])
rm = [p for p in P if p['t'] in BAN]; kp = [p for p in P if p['t'] not in BAN]
print('빼는 그루', len(rm), collections.Counter(p['t'] for p in rm))
rx = re.compile(r'심음 (t\d+) .*\((-?\d+),(-?\d+)\)')
rmset = {key(p) for p in rm}
cells = []
for f in sorted(glob.glob(os.path.join(TD, 'plan_엘프_[0-9]*.json'))):
    for c in json.load(open(f, encoding='utf-8'))['칸']:
        m = rx.match(c['왜'])
        if m and (m.group(1), int(m.group(2)), int(m.group(3))) in rmset: cells.append(c)
print('빼는 나무 칸(계획 기준)', len(cells), flush=True)
# 남기는 나무 설계 칸 사전(빼는 칸 둘레만)
need = {(c['x'], c['y'], c['z']) for c in cells}
xs = np.array([c['x'] for c in cells]); zs = np.array([c['z'] for c in cells])
keepb = {}
for p in kp:
    d = S3.LIB.get(p['t'])
    if d is None: continue
    if np.min(np.abs(xs - p['x']) + np.abs(zs - p['z'])) > 60: continue
    vx, vz, vb = S3.variant(p['t'], p['rot'] // 90)
    for a, b, c, bb in zip(vx + p['x'], d['y'] + p['y'], vz + p['z'], vb):
        k = (int(a), int(b), int(c))
        if k in need: keepb[k] = int(bb)
print('남기는 이웃 설계와 겹친 칸', len(keepb), flush=True)
# 지금 정본과 대조(창별로 읽기)
K = S3.luts()
byw = collections.defaultdict(list)
for c in cells: byw[(c['x'] // 256, c['z'] // 256)].append(c)
out = []; cnt = collections.Counter()
for (wx, wz), cs in sorted(byw.items()):
    V, (OX, OZ) = L.read_box(wx * 256, wz * 256, wx * 256 + 255, wz * 256 + 255)
    K = S3.luts()
    for c in cs:
        cur = io.REG.keys[V[c['y'] + 64, c['z'] - OZ, c['x'] - OX]]
        if cur != c['후']: cnt['지금이 다름(건드리지 않음)'] += 1; continue
        k = (c['x'], c['y'], c['z'])
        if k in keepb:
            new = io.REG.keys[keepb[k]]; cnt['이웃 나무 블록으로'] += 1; why = '가는 나무 뺌 → 이웃 나무'
        else:
            new = c['전']; gi = S3.pkey(new); K = S3.luts()
            if K['DBL'][gi]: new = 'minecraft:air'; cnt['두칸식물 반쪽→공기'] += 1
            else: cnt['전으로'] += 1
            why = '가는 나무 뺌'
        if new == cur: cnt['같음'] += 1; continue
        out.append(dict(x=c['x'], y=c['y'], z=c['z'], 전=cur, 후=new, 왜=why + ' ' + c['왜']))
json.dump({'칸': out}, open(os.path.join(H, 'plan_엘프가는나무빼기.json'), 'w', encoding='utf8'), ensure_ascii=False)
json.dump(rm, open(os.path.join(H, '빼는나무.json'), 'w', encoding='utf8'), ensure_ascii=False)
print(json.dumps(dict(빼는그루=len(rm), 목록칸=len(out), 셈=cnt), ensure_ascii=False))
