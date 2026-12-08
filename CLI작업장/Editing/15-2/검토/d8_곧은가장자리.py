"""15-2 독립검토 8: 길 가장자리 곧은 줄(읽기만). 전 = 길 칸 중 윗면이 풀 틈(전 grass_block→흙길)이 아닌 칸, 후 = 흙길 칸 전부.
가로·세로 가장자리 연속 길이 ≥ 10 인 줄을 센다(그밖 지역만)."""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
D = np.load(WS/'Editing/15-2/길지도.npz'); SRC = D['SRC'] > 0; BIO = D['BIO']; TOWN = D['TOWN']
BN = json.load(open(WS/'QA/15-2/길재질조사.json', encoding='utf8'))['바이옴이름']
FX = json.load(open(WS/'Editing/15-2/고침_흙길.json', encoding='utf8'))['칸']
P = np.zeros_like(SRC); GAP = np.zeros_like(SRC); DES = np.zeros_like(SRC)
for c in FX:
    a = c['후'].split('[')[0][10:]; b = c['전'].split('[')[0][10:]
    if a in ('dirt_path', 'mud_brick_slab', 'dirt'): P[c['z'], c['x']] = True
    if a == 'dirt_path' and b == 'grass_block': GAP[c['z'], c['x']] = True
# 이미 흙길이었던 칸(목록에 없음)도 길: SRC 중 사막·툰드라 아닌 칸
SNOWB = [i for i, n in enumerate(BN) if n.split(':')[1] in ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'frozen_river')]
DESB = [i for i, n in enumerate(BN) if n.split(':')[1] == 'desert']
PL = SRC & ~np.isin(BIO, SNOWB+DESB)
after = PL; before = PL & ~GAP
OTH = SRC & ~PL   # 사막·툰드라 길 칸: 그 쪽 경계는 가장자리로 안 봄
def mk(M):
    sh = lambda A, k, ax: np.roll(A, k, ax)
    return {'북': M & ~sh(M, 1, 0) & ~sh(OTH, 1, 0), '남': M & ~sh(M, -1, 0) & ~sh(OTH, -1, 0), '서': M & ~sh(M, 1, 1) & ~sh(OTH, 1, 1), '동': M & ~sh(M, -1, 1) & ~sh(OTH, -1, 1)}
def runs(M, L=10):
    out = []
    E = mk(M)
    for name, A in (('북', E['북']), ('남', E['남']), ('서', E['서'].T), ('동', E['동'].T)):
        for r in range(A.shape[0]):
            row = A[r]
            if not row.any(): continue
            d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
            st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
            for s, e in zip(st, en):
                if e-s >= L:
                    if name in ('북', '남'): out.append((int(e-s), name, int(s), int(r), int(e-1), int(r)))
                    else: out.append((int(e-s), name, int(r), int(s), int(r), int(e-1)))
    return sorted(out, reverse=True)
ra, rb = runs(after), runs(before)
hist = lambda R: dict(collections.Counter(min(t[0]//10*10, 50) for t in R))
bset = {t[1:] for t in rb}
# 후 줄이 전에도 있었는지(같은 줄의 80% 이상이 전에도 가장자리였는지)
EA, EB = mk(after), mk(before)
top = []
for L_, nm, x0, z0, x1, z1 in ra:
    eb = EB[nm][z0:z1+1, x0:x1+1].sum()
    gaps_near = GAP[max(z0-2, 0):z1+3, max(x0-2, 0):x1+3].sum()
    top.append(dict(길이=L_, 쪽=nm, x0=x0, z0=z0, x1=x1, z1=z1, 전에도가장자리=int(eb), 둘레풀틈메움=int(gaps_near), 마을=int(TOWN[z0, x0])))
new = [t for t in top if t['전에도가장자리'] < .5*t['길이']]
res = dict(줄수_후=len(ra), 줄수_전=len(rb), 길이분포_후=hist(ra), 길이분포_전=hist(rb), 새로생긴줄=len(new), 새줄_상위=new[:30], 후_상위=top[:30])
json.dump(res, open(Path(__file__).with_name('d8_곧은가장자리.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print({k: v for k, v in res.items() if '상위' not in k}); [print(t) for t in new[:25]]
# 위치 참고: 로비·마을 중심
for k in (1,):
    zz, xx = np.nonzero(D['SRC'] == k); print('로비 길 중심', int(xx.mean()), int(zz.mean()))
for k in (1, 2, 3):
    zz, xx = np.nonzero(TOWN == k); print('TOWN', k, len(zz), int(xx.mean()) if len(zz) else None, int(zz.mean()) if len(zz) else None)
sw = [i for i, n in enumerate(BN) if 'swamp' in n]; zz, xx = np.nonzero(SRC & np.isin(BIO, sw)); print('늪 길', len(zz), int(xx.min()), int(xx.max()), int(zz.min()), int(zz.max()))
