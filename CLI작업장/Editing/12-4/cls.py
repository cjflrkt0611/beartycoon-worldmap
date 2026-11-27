"""검사: 바뀐 칸이 해당 건물 상자(box)·둘레 정리 범위(ex) 안인지 가름"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from collections import Counter
old = json.load(open(E / '기록_전.json', encoding='utf8')); new = json.load(open(E / '기록_후.json', encoding='utf8'))
T = [('풍차1(2888,176,3199)', old[7]), ('풍차2(3705,169,3287)', old[16]), ('길드 회관', old[4]), ('우물', old[19]), ('발전소 옛 자리', old[27]), ('발전소 새 자리', new[-1])]
rep = {}; tot_out = 0
def inb(b, x, y, z, m=0): return (x >= b['x1'] - m) & (x <= b['x2'] + m) & (y >= b['y1'] - m) & (y <= b['y2'] + m) & (z >= b['z1'] - m) & (z <= b['z2'] + m)
for f in sorted(E.glob('바뀐칸_r.*.npz')):
    D = np.load(f, allow_pickle=True); x, y, z, a, b = D['x'], D['y'], D['z'], D['전'], D['후']; left = np.ones(len(x), bool); r = {}
    for nm_, e in T:
        mb = inb(e['box'], x, y, z); me = inb(e['ex'], x, y, z) & ~mb
        if mb.any() or me.any(): r[nm_] = dict(상자안=int((mb & left).sum()), 상자밖_ex안=int((me & left).sum()))
        left &= ~(mb | me)
    r['어느 상자·ex에도 안 듦'] = int(left.sum()); tot_out += int(left.sum())
    if left.any(): r['밖_예'] = [(int(x[i]), int(y[i]), int(z[i]), a[i][10:], b[i][10:]) for i in np.nonzero(left)[0][:20]]
    be = json.loads(str(D['블록엔티티_후'])); be0 = json.loads(str(D['블록엔티티_전']))
    r['블록엔티티'] = {k: ((be0[k] or {}).get('id'), (be[k] or {}).get('id')) for k in be}
    rep[f.stem] = r; print(f.stem, json.dumps(r, ensure_ascii=False))
print('상자·ex 밖 바뀐 칸 합', tot_out)
json.dump(rep, open(Q / '바뀐칸_상자분류.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
