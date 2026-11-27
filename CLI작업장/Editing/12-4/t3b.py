"""3-나. 인공 청크 묶음(설치 기록 ex 밖) 목록"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from scipy import ndimage as nd
from collections import Counter
R = json.load(open(E / '3_인공청크.json', encoding='utf8')); log = json.load(open(E / '기록_전.json', encoding='utf8'))
WEAK = lambda n: n in ('bedrock', 'moss_carpet', 'cut_sandstone', 'cobblestone', 'mossy_cobblestone', 'cut_red_sandstone', 'pale_moss_carpet', 'polished_andesite_NO') or n.endswith('_ore') or n == 'raw_copper_block' or 'infested' in n
ch = {}
for v in R.values():
    for c in v:
        d = {k: n for k, n in c[5].items() if not WEAK(k)}
        if sum(d.values()) >= 4: ch[(c[0], c[1])] = [c[0], c[1], sum(d.values()), c[3], c[4], d]
print('인공 블록 청크', len(ch)); tot = Counter()
for c in ch.values(): tot.update(c[5])
print('전체 상위', tot.most_common(40))
O = 64; G = np.zeros((512, 512), bool); cnt = np.zeros((512, 512), np.int64)
for (cx, cz), c in ch.items(): G[cz + O, cx + O] = True; cnt[cz + O, cx + O] = c[2]
inlog = np.zeros_like(G)
for e in log:
    q = e['ex']; inlog[(q['z1'] >> 4) + O:(q['z2'] >> 4) + 1 + O, (q['x1'] >> 4) + O:(q['x2'] >> 4) + 1 + O] = True
lab, n = nd.label(G, structure=np.ones((3, 3)))
out = []
for j in range(1, n + 1):
    zz, xx = np.nonzero(lab == j); c = Counter(); y1, y2 = 999, -999
    for z, x in zip(zz, xx):
        k = ch[(x - O, z - O)]; c.update(k[5]); y1 = min(y1, k[3]); y2 = max(y2, k[4])
    out.append(dict(x1=(int(xx.min()) - O) * 16, z1=(int(zz.min()) - O) * 16, x2=(int(xx.max()) - O) * 16 + 15, z2=(int(zz.max()) - O) * 16 + 15, y1=y1, y2=y2, 청크=len(zz), 칸=sum(c.values()), 기록겹침=int(inlog[zz, xx].sum()), 블록=c.most_common(6)))
out.sort(key=lambda d: -d['칸'])
json.dump(out, open(E / '3_인공묶음.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('묶음', len(out), '기록 ex와 안 겹치는 묶음', sum(1 for d in out if not d['기록겹침']))
for d in out[:70]: print(d['x1'], d['z1'], d['x2'], d['z2'], 'y', d['y1'], d['y2'], '청크', d['청크'], '칸', d['칸'], '기록', d['기록겹침'], [(a[:28], b) for a, b in d['블록'][:5]])
sz = Counter(min(d['칸'] // 10 * 10, 500) for d in out); print('칸 수 분포(10칸 단위)', sorted(sz.items())[:60])
