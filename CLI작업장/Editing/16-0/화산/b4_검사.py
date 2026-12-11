"""설계 목록을 메모리에서 얹어 검사(세계 읽기만): 남은 물, 새 뜬 블록(26방, 풀·눈 받침 제외), 받침 없는 풀, 물·용암 맞닿음,
새 1칸 구덩이(이웃 넷보다 2칸↑ 낮음, 균열 칸 제외), 용암 담김. 인자: 설계이름(+로 여러 개)"""
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc, ap
from hc import io, L, CAT
names = sys.argv[1].split('+')
cells = ap.load(names); T = ap.tiles(cells)
import numpy as _np
CX = _np.array([c[0] for c in cells]); CY = _np.array([c[1] for c in cells]); CZ = _np.array([c[2] for c in cells]); CA = [v[1] for v in cells.values()]
res = collections.Counter(); where = collections.defaultdict(list)
for (tx, tz), lst in sorted(T.items()):
    xs = [c[0] for c in lst]; zs = [c[2] for c in lst]
    m = 6
    x0, x1, z0, z1 = min(xs)-m, max(xs)+m, min(zs)-m, max(zs)+m
    V, (RX, RZ) = L.read_box(x0, z0, x1, z1); V0 = V.copy()
    sel = _np.nonzero((CX >= RX) & (CX < RX+V.shape[2]) & (CZ >= RZ) & (CZ < RZ+V.shape[1]))[0]
    for i in sel: V[CY[i]+64, CZ[i]-RZ, CX[i]-RX] = ap.parse_key(CA[i])
    CAT.refresh()
    ch = V != V0
    touched = nd.binary_dilation(ch, structure=np.ones((3, 3, 3)), iterations=2)
    # 1) 뜬 블록: 단단한 것(풀·눈·공기·물 제외)을 26방으로 묶어, 상자 바닥/옆에 안 닿는 무리 중 바뀐 칸 둘레에 있는 것
    solid = ~(CAT.air[V] | CAT.plant[V] | CAT.fluid[V])
    lab, n = nd.label(solid, structure=np.ones((3, 3, 3)))
    edge = set(np.unique(np.concatenate([lab[0].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()])))
    solid0 = ~(CAT.air[V0] | CAT.plant[V0] | CAT.fluid[V0]); lab0, n0 = nd.label(solid0, structure=np.ones((3, 3, 3)))
    edge0 = set(np.unique(np.concatenate([lab0[0].ravel(), lab0[:, 0].ravel(), lab0[:, -1].ravel(), lab0[:, :, 0].ravel(), lab0[:, :, -1].ravel()])))
    fl = solid & ~np.isin(lab, list(edge)) & touched
    fl0 = solid0 & ~np.isin(lab0, list(edge0)) & touched
    res['뜬 칸(후)'] += int(fl.sum()); res['뜬 칸(전, 같은 둘레)'] += int(fl0.sum())
    for y, z, x in list(zip(*np.nonzero(fl & ~fl0)))[:5]: where['새로 뜸'].append((int(x+RX), int(y-64), int(z+RZ)))
    # 2) 받침 없는 풀·눈(밑이 공기·물·풀)
    pl = CAT.plant[V] & touched
    below = np.roll(V, 1, axis=0)
    bad = pl & (CAT.air[below] | CAT.fluid[below] | CAT.plant[below]) & ~np.isin(np.array(io.REG.names)[below], ['tall_dry_grass'])
    names_ = np.array(io.REG.names)
    upper = np.array([p.get('half') == 'upper' for p in io.REG.props])
    bad &= ~upper[V]
    res['받침 없는 풀'] += int(bad.sum())
    for y, z, x in list(zip(*np.nonzero(bad)))[:5]: where['받침 없는 풀'].append((int(x+RX), int(y-64), int(z+RZ)))
    # 3) 물·용암 맞닿음(6방)
    w = CAT.water[V]; lv = CAT.lava[V]
    nb = np.zeros_like(w)
    for ax in (0, 1, 2):
        for s in (1, -1): nb |= np.roll(lv, s, axis=ax)
    res['물-용암 맞닿음'] += int((w & nb & touched).sum())
    for y, z, x in list(zip(*np.nonzero(w & nb & touched)))[:5]: where['물-용암'].append((int(x+RX), int(y-64), int(z+RZ)))
    # 4) 용암 샘: 용암 칸 옆·밑이 공기
    leak = np.zeros_like(lv)
    for ax, ss in ((0, (-1,)), (1, (1, -1)), (2, (1, -1))):
        for s in ss: leak |= np.roll(lv, s, axis=ax) & (CAT.air[V] | CAT.plant[V])
    lv0 = CAT.lava[V0]; leak0 = np.zeros_like(lv0)
    for ax, ss in ((0, (-1,)), (1, (1, -1)), (2, (1, -1))):
        for s_ in ss: leak0 |= np.roll(lv0, s_, axis=ax) & (CAT.air[V0] | CAT.plant[V0])
    res['용암 옆 빈칸(바뀐 둘레)'] += int((leak & touched).sum()); res['용암 옆 빈칸(전, 같은 둘레)'] += int((leak0 & touched).sum())
    newleak = leak & touched & ~leak0
    res['새 용암 옆 빈칸'] += int(newleak.sum())
    for y, z, x in list(zip(*np.nonzero(newleak)))[:8]: where['새 용암 옆 빈칸'].append((int(x+RX), int(y-64), int(z+RZ)))
    # 5) 1칸 구덩이: 열 겉높이
    vis = ~(CAT.air[V] | CAT.plant[V]); t = hc.top_index(vis).astype(float)
    chc = ch.any(0)
    nbmin = np.minimum.reduce([np.roll(t, 1, 0), np.roll(t, -1, 0), np.roll(t, 1, 1), np.roll(t, -1, 1)])
    pit = (nbmin - t >= 2) & chc
    pit[[0, -1], :] = False; pit[:, [0, -1]] = False
    res['구덩이 열(이웃 넷보다 2↑ 낮음)'] += int(pit.sum())
    # 6) 남은 물(바뀐 열 안)
    res['바뀐 열 안 남은 물'] += int((CAT.water[V] & ch.any(0)[None]).sum())
print(json.dumps(dict(설계=names, 검사=dict(res), 자리=dict(where)), ensure_ascii=False, indent=0))
json.dump(dict(설계=names, 검사=dict(res), 자리=dict(where)), open(hc.HERE/f'검사_{"+".join(names)}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
