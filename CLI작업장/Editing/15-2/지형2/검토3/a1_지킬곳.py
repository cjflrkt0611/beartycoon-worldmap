"""독립 검토 a1: 지킬 곳 변경(물·길 9×9·인공 9×9·설치상자 +4·구멍 속) 직접 재기. 읽기만."""
import os, sys, json, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
out = {}
SRC = np.load(os.path.join(WS, 'Editing', '15-2', '길지도.npz'))['SRC']
boxes = json.load(open(os.path.join(WS, 'Editing', '15-2', '나무2', '설치상자_지금.json'), encoding='utf8'))
for r in ('빈1', '빈2'):
    d = np.load(os.path.join(UP, r, '판독.npz')); s = np.load(os.path.join(UP, r, '설계.npz'))
    print(r, '판독 키', list(d.keys()), '설계 키', list(s.keys()))
    G = s['G'].astype(int); NEW = s['NEW'].astype(int); WLV = s['WLV']; RK = s['ROCKM']; PROT = s['PROT']
    BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = G.shape
    assert (d['G'] == G).all()
    WAT, ART, TREE = d['WAT'], d['ART'], d['TREE']
    ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]
    ROAD = SRC[BZ0:BZ0+SZ, BX0:BX0+SX] > 0
    BOX = np.zeros(G.shape, bool); nb = 0; bl = []
    for b in boxes:
        x1, z1, x2, z2 = b['box'][:4]
        m = (XX >= min(x1, x2)-4) & (XX <= max(x1, x2)+4) & (ZZ >= min(z1, z2)-4) & (ZZ <= max(z1, z2)+4)
        if m.any(): BOX |= m; nb += 1; bl.append(b.get('name', b.get('이름', str(b)[:60])))
    CHG = (NEW != G) | (WLV > -999)
    o = dict(크기=[SX, SZ], 원점=[BX0, BZ0], 바뀐열=int(CHG.sum()), 설치상자수=nb, 설치상자=bl)
    o['물'] = int((CHG & WAT).sum())
    o['물_13x13'] = int((CHG & nd.binary_dilation(WAT, np.ones((13, 13), bool))).sum())
    o['길'] = int((CHG & ROAD).sum()); o['길_9x9'] = int((CHG & nd.binary_dilation(ROAD, np.ones((9, 9), bool))).sum())
    o['인공'] = int((CHG & ART).sum()); o['인공_9x9'] = int((CHG & nd.binary_dilation(ART, np.ones((9, 9), bool))).sum())
    o['설치상자+4'] = int((CHG & BOX).sum())
    o['PROT안_바뀜'] = int((CHG & PROT).sum())
    # 지킬 곳에서 몇 칸 떨어진 곳부터 바뀌나(길·인공 기준), 바뀐 양 분포
    for nm_, M in (('길', ROAD), ('인공', ART), ('물', WAT)):
        if M.any():
            dist = nd.distance_transform_edt(~M)
            dd = dist[CHG]; o[nm_+'_가장가까운변경거리'] = round(float(dd.min()), 1) if dd.size else None
            for k in (6, 8, 10, 15):
                o[f'{nm_}_{k}칸안_바뀐열'] = int((CHG & (dist <= k)).sum())
                o[f'{nm_}_{k}칸안_최대변화'] = int(np.abs(NEW-G)[dist <= k].max())
    # 구멍(빈1): 중심 3230,2324 둘레 70칸 안에서 둘레 중앙값보다 20칸↑ 낮은 덩어리
    if r == '빈1':
        near = np.hypot(XX-3230, ZZ-2324) < 70
        med = nd.median_filter(G, 61); lab, n = nd.label(near & (G < med-20))
        hid = lab[2324-BZ0, 3230-BX0]; HOLE = lab == hid
        rr = np.hypot(XX-3230, ZZ-2324)
        o['구멍칸'] = int(HOLE.sum()); o['구멍_반지름최대'] = round(float(rr[HOLE].max()), 1)
        o['구멍속_바뀜'] = int((CHG & HOLE).sum())
        for R_ in (30, 40, 50, 60, 70, 80, 90, 100):
            o[f'구멍중심_{R_}칸안_바뀐열'] = int((CHG & (rr < R_)).sum())
        o['구멍중심에서_가장가까운변경'] = round(float(rr[CHG].min()), 1)
        # 테두리 높이(구멍 바로 바깥 1-3칸)
        ring = nd.binary_dilation(HOLE, iterations=3) & ~HOLE
        o['테두리높이_분포'] = {int(k): int(v) for k, v in zip(*np.unique(G[ring], return_counts=True))}
    out[r] = o
    print(json.dumps(o, ensure_ascii=False))
json.dump(out, open(os.path.join(HERE, 'a1_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
