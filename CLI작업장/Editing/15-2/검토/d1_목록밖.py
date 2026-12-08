"""15-2 독립검토 1: 가장 이른 백업 vs 정본(읽기만). 목록(흙길→엘프다리A→레아→도적) 합친 기대값과 비교."""
import sys, json, collections, struct
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
E = {}; FIRST = {}
def add(cells, tag):
    for c in cells:
        k = (c['x'], c['y'], c['z'])
        if k not in FIRST: FIRST[k] = (c['전'], tag)
        E[k] = (c['후'], tag)
add(json.load(open(WS/'Editing/15-2/고침_흙길.json', encoding='utf8'))['칸'], '흙길')
add(json.load(open(WS/'Editing/15-1/엘프다리/plan_1_A.json', encoding='utf8')), '엘프')
add(json.load(open(WS/'Editing/15-2/고침_레아자작.json', encoding='utf8'))['칸'], '레아')
add([dict(x=x, y=70, z=z, 전='?', 후='minecraft:air') for x, z in [(5518, 3444), (5519, 3444), (5519, 3445)]], '도적')
add([dict(x=x, y=69, z=z, 전='minecraft:air', 후='?상자') for x, z in [(5518, 3444), (5519, 3444), (5519, 3445)]], '도적')
B = WS/'백업/15-2'
regs = {}
for d in ['도적상자_전', '레아자작_전', '엘프다리A_전', '흙길_전']:  # 뒤가 이른 것 → 덮어씀
    for f in (B/d/'region').glob('*.mca'): regs[f.name] = f
out = collections.Counter(); extra = []; wrong = []; seen = set(); bediff = []
for fn, bf in sorted(regs.items()):
    ra = bf.read_bytes(); rb = (L.AR/fn).read_bytes(); rx, rz = map(int, fn.split('.')[1:3])
    for i in range(1024):
        pa, pb = io.payload(ra, i), io.payload(rb, i)
        if pa == pb: continue
        if not pa or not pb: out['청크 있음/없음 다름'] += 1; continue
        na, A = io.parse(pa); nb, Bv = io.parse(pb)
        va, vb = io.chunk_volume(A), io.chunk_volume(Bv)
        cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16
        out['다른 청크'] += 1
        for a, z, x in np.argwhere(va != vb):
            k = (X+int(x), int(a)-64, Z+int(z)); seen.add(k)
            ka, kb = io.REG.keys[va[a, z, x]], io.REG.keys[vb[a, z, x]]
            if k not in E: extra.append(dict(x=k[0], y=k[1], z=k[2], 전=ka, 후=kb)); continue
            exp, tag = E[k]
            if exp == '?상자': ok = kb.split('[')[0] in ('minecraft:chest', 'minecraft:barrel')
            else: ok = exp == kb
            if not ok: wrong.append(dict(x=k[0], y=k[1], z=k[2], 기대=exp, 실제=kb, tag=tag))
            fe = FIRST[k][0]
            if fe not in ('?',) and fe != ka: out['목록 전 ≠ 백업 '+FIRST[k][1]] += 1
        def bes(r):
            return sorted((io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'), e['id'][1]) for e in r.get('block_entities', (9, (0, [])))[1][1])
        ba, bb = bes(A), bes(Bv)
        if ba != bb: bediff.append(dict(청크=(X, Z), 전만=[b for b in ba if b not in bb], 후만=[b for b in bb if b not in ba]))
    print(fn, dict(out), len(extra), len(wrong), flush=True)
nochg = [k for k, (exp, tag) in E.items() if k not in seen]
# 목록에 있지만 안 바뀐 칸: 전=후 인 경우(겹친 항목) 제외
nc = []
for k in nochg:
    fe = FIRST[k][0]; exp = E[k][0]
    if fe == exp: continue
    nc.append(dict(x=k[0], y=k[1], z=k[2], 기대=exp, tag=E[k][1]))
res = dict(통계=dict(out), 목록칸=len(E), 바뀐칸=len(seen), 목록밖변경=len(extra), 목록밖_표본=extra[:50], 기대와다름=len(wrong), 기대와다름_표본=wrong[:50], 목록인데안바뀜=len(nc), 안바뀜_표본=nc[:30], 블록엔티티변화=bediff)
json.dump(res, open(Path(__file__).with_name('d1_목록밖.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print({k: v for k, v in res.items() if not k.endswith('표본') and k != '블록엔티티변화'}); print(bediff[:10])
