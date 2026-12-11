"""16-0 화산 지형 고침 설계(읽기만, 사용자 10번 뒷부분 '지형 재검토 후 조정').
물 걷은 초지 자리 6곳(3·4·5·9·15·26)의 둘레 바닥: 물 홈을 둘러싼 자갈·돌 바닥이 둥근 네모·곧은 띠 윤곽으로 남아 있음(QUALITY_BAR B1, 평지 한 재질 큰 판).
→ 높이는 그대로 두고 윗면 재질만: 바닥 가장자리를 들쭉날쭉하게 풀로 덮고(안쪽 거리 2–7칸, 잡음), 큰 판 안에 풀 섬, 바깥 풀밭에 돌 드문드문.
새 풀 위 풀·고사리는 둘레 덮개 비율대로. 물 설계·길 설계 칸, 건물·레일·나무 열은 건드리지 않음.
출력: 지형설계.npz/json"""
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L, CAT
rows = {r['id']: r for r in json.load(open(hc.HERE/'물무리_분류.json', encoding='utf8'))}
lab_all = np.load(hc.HERE/'물무리_lab.npy')
BX, BZ = hc.BX0, hc.BZ0
busy = set()
for nm in ('물설계', '길설계_B'):
    p = np.load(hc.HERE/f'{nm}.npz'); busy |= set(zip(p['X'].tolist(), p['Z'].tolist()))
FLOOR = {'gravel', 'stone', 'andesite', 'tuff', 'coarse_dirt', 'diorite', 'granite'}
SITES = [3, 4, 5, 9, 15, 26]
out = collections.OrderedDict(); stats = []
def setk(V, RX, RZ, x, y, z, key):
    b = io.REG.keys[V[y+64, z-RZ, x-RX]]
    if b == key: return
    out[(x, y, z)] = (out[(x, y, z)][0] if (x, y, z) in out else b, key)
    nm_ = key.split('[')[0].replace('minecraft:', ''); pr = {}
    if '[' in key: pr = dict(q.split('=') for q in key[key.index('[')+1:-1].split(','))
    V[y+64, z-RZ, x-RX] = io.REG.get(nm_, **pr)
for sid in SITES:
    r = rows[sid]; m = 40
    x0, z0, x1, z1 = r['x0']-m, r['z0']-m, r['x1']+m, r['z1']+m
    V, (RX, RZ) = L.read_box(x0, z0, x1, z1); CAT.refresh()
    names = np.array(io.REG.names)
    ny, nz_, nx = V.shape
    vis = CAT.natural[V]; t = hc.top_index(vis)                     # 자연 윗면
    zz, xx = np.mgrid[0:nz_, 0:nx]
    top = V[np.maximum(t, 0), zz, xx]; topn = names[top]
    above = V[np.minimum(t+1, ny-1), zz, xx]
    # 지킬 열: 인공물·나무·물·용암이 윗면 근처, 물·길 설계 칸
    near = np.zeros((nz_, nx), bool)
    for dy in range(-2, 7):
        b = V[np.clip(t+dy, 0, ny-1), zz, xx]
        near |= CAT.art[b] | CAT.tree[b] | CAT.fluid[b]
    W = np.zeros((nz_, nx), bool)
    for (x, z) in busy:
        if RX <= x < RX+nx and RZ <= z < RZ+nz_: W[z-RZ, x-RX] = True
    keep = near | nd.binary_dilation(W, iterations=1) | (t < 0)
    floor = np.isin(topn, list(FLOOR)) & ~keep
    grass = (topn == 'grass_block')
    # 물 자리 열(원래 물 무리)
    lab = lab_all[RZ-BZ:RZ-BZ+nz_, RX-BX:RX-BX+nx] == sid
    seedm = nd.binary_dilation(lab, iterations=4)
    fl_lab, n = nd.label(floor | lab, structure=np.ones((3, 3)))
    ids = set(np.unique(fl_lab[seedm & (floor | lab)])) - {0}
    basin = np.isin(fl_lab, list(ids)) & floor
    # 알갱이처럼 흩어진 재 퇴적 고리(설계된 약화 미니화산)는 빼고, 덩어리 바닥만
    solidf = nd.binary_opening(floor, np.ones((5, 5)))
    sl_lab, _ = nd.label(solidf, structure=np.ones((3, 3)))
    ids2 = set(np.unique(sl_lab[nd.binary_dilation(lab, iterations=6) & solidf])) - {0}
    basin = np.isin(sl_lab, list(ids2)) & basin
    if basin.sum() < 40: stats.append(dict(id=sid, 바닥=int(basin.sum()), 처리='작아서 둠')); continue
    rng = np.random.default_rng(1700+sid)
    def nz(sig): a = nd.gaussian_filter(rng.standard_normal((nz_, nx)), sig); return (a-a.min())/(a.max()-a.min()+1e-9)
    din = nd.distance_transform_edt(basin | lab)
    n1, n2, n3 = nz(3.0), nz(5.0), rng.random((nz_, nx))
    to_grass = basin & (din <= 1+2.6*n1)
    dout = nd.distance_transform_edt(~(basin | lab))
    main_floor = collections.Counter(topn[basin].tolist()).most_common(1)[0][0]
    to_rock = grass & ~keep & (dout <= 3) & (dout > 0) & (n3 < 0.06) & (n1 > 0.6)
    # 둘레 풀 덮개 비율·종류
    ring = grass & (dout > 4) & (dout <= 12)
    pa = names[above[ring]]; cover = float(np.isin(pa, ['short_grass', 'fern', 'tall_grass', 'large_fern', 'short_dry_grass', 'bush']).mean()) if ring.any() else 0.2
    cnt = collections.Counter([p for p in pa.tolist() if p in ('short_grass', 'fern', 'short_dry_grass', 'bush')])
    kinds = [k for k, _ in cnt.most_common(3)] or ['short_grass']; wts = np.array([cnt[k] for k in kinds], float)+1; wts /= wts.sum()
    ng = 0; nr = 0; npl = 0
    for i, j in zip(*np.nonzero(to_grass)):
        x, z, y = j+RX, i+RZ, int(t[i, j])-64
        setk(V, RX, RZ, x, y, z, 'minecraft:grass_block[snowy=false]'); ng += 1
        if CAT.air[above[i, j]] and rng.random() < cover:
            k = kinds[rng.choice(len(kinds), p=wts)]
            setk(V, RX, RZ, x, y+1, z, 'minecraft:'+k); npl += 1
    for i, j in zip(*np.nonzero(to_rock)):
        x, z, y = j+RX, i+RZ, int(t[i, j])-64
        if CAT.plant[above[i, j]]: setk(V, RX, RZ, x, y+1, z, 'minecraft:air')
        setk(V, RX, RZ, x, y, z, 'minecraft:'+main_floor); nr += 1
    stats.append(dict(id=sid, 자리=[r['cx'], r['cz']], 바닥=int(basin.sum()), 주재질=main_floor, 풀로=ng, 풀덮개=npl, 돌로=nr, 덮개율=round(cover, 2)))
    print(stats[-1], flush=True)
items = [(k, v) for k, v in out.items() if v[0] != v[1]]
kl = sorted({v[0] for k, v in items} | {v[1] for k, v in items}); ki = {k: i for i, k in enumerate(kl)}
np.savez_compressed(hc.HERE/'지형설계.npz', X=np.array([k[0] for k, v in items], np.int32), Y=np.array([k[1] for k, v in items], np.int32),
                    Z=np.array([k[2] for k, v in items], np.int32), B=np.array([ki[v[0]] for k, v in items], np.int32), A=np.array([ki[v[1]] for k, v in items], np.int32))
ch = collections.Counter((v[0].split('[')[0].replace('minecraft:', ''), v[1].split('[')[0].replace('minecraft:', '')) for k, v in items)
json.dump(dict(칸=len(items), 자리=stats, 바뀜=[(f'{a}→{b}', n) for (a, b), n in ch.most_common(20)], 열쇠=kl), open(hc.HERE/'지형설계.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('칸', len(items), ch.most_common(10))
