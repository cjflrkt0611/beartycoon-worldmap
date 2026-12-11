"""화산 남은 물 무리 + 온천 물 보존."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from common import *
D = np.load(HERE/'v1_판독.npz'); OX, OZ = int(D['OX']), int(D['OZ'])
HS = ED/'화산'
B = np.load(HS/'화산경계.npy'); LAB = np.load(HS/'물무리_lab.npy')       # z128..2111, x192..2047
cls = {g['id']: g['분류'] for g in json.load(open(HS/'물무리_분류.json', encoding='utf8'))}
grp = {g['id']: g for g in json.load(open(HS/'물무리_분류.json', encoding='utf8'))}
NZ, NX = D['WC_now'].shape
BB = np.zeros((NZ, NX), bool); LL = np.zeros((NZ, NX), np.int32)
BB[0:1984, 64:64+1856] = B; LL[0:1984, 64:64+1856] = LAB
vb = json.load(open(HS/'건물_화산.json', encoding='utf8'))
BLD = np.zeros((NZ, NX), bool)
for e in vb: BLD[e[3]-OZ:e[5]-OZ+1, e[2]-OX:e[4]-OX+1] = True
print('분류 종류', collections.Counter(cls.values()))
out = {}
for s in ('pre', 'now'):
    W = D[f'WC_{s}'] > 0
    lab, n = nd.label(W, np.ones((3, 3)))
    idx = np.arange(1, n+1)
    rows = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        m = lab[sl] == i
        inb = BB[sl][m].mean()
        if inb == 0: continue
        ids = LL[sl][m]; ids = ids[ids > 0]
        gid = int(np.bincount(ids).argmax()) if len(ids) else 0
        wc = int(D[f'WC_{s}'][sl][m].sum())
        inbld = BLD[sl][m].mean()
        rows.append(dict(무리=gid, 분류=cls.get(gid, '분류 없음'), 열=int(m.sum()), 물칸=wc, 경계안=round(float(inb), 2), 건물상자안=round(float(inbld), 2),
                         x=(int(sl[1].start+OX), int(sl[1].stop-1+OX)), z=(int(sl[0].start+OZ), int(sl[0].stop-1+OZ))))
    out[s] = rows
    c = collections.Counter(r['분류'] for r in rows)
    print(s, '경계에 걸친 물 무리', len(rows), dict(c), '물칸', sum(r['물칸'] for r in rows))
# 남김 분류가 아닌 것
keep = ('온천(남김)', '바다(뺌)', '경계 밖(남김)')
print('--- 지금 남은 물 중 남김 분류 아닌 것')
for r in sorted(out['now'], key=lambda r: -r['물칸']):
    if r['분류'] in keep: continue
    print(r)
# 온천 무리 물칸 전후
print('--- 무리별 물칸 전 → 후 (lab 열 기준)')
for gid in sorted(grp):
    m = LL == gid
    a = int(D['WC_pre'][m].sum()); b = int(D['WC_now'][m].sum())
    print(gid, grp[gid]['분류'], a, '->', b, grp[gid]['x0'], grp[gid]['z0'])
json.dump(out, open(HERE/'v2_물.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
