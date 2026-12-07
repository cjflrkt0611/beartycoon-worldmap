"""15-0 툰드라 잊혀진 성 걷기(12/07 사용자 "툰드라 지역에 임시로 설치되어 있는 잊혀진 성을 전부 제거").
대상: 툰드라 성채 자리(x4319–4533, z532–664, 꼭대기 Y189) 성벽·모서리 탑·안채 전부(돌벽돌·응회암 벽돌·광택 안산암·조약돌·가문비 목재 등).
방법: 인공 블록이 있는 열 + 그 안쪽(성 안뜰)을 발자국으로 잡고, 바깥 자연 땅 높이로 매끈하게 이어(라플라스 보간 + 약한 잡음) 다시 채운다.
 발자국 안: 인공 블록 전부 공기로 → 새 땅 높이까지 바깥과 같은 층(맨 위 = 바깥 다수 지면, 그 아래 흙 3칸, 그 아래 돌)으로 채움 → 바깥처럼 눈 층.
실행: python -I CLI작업장/Source/15-0_툰드라성걷기.py plan|write → QA/15-0/툰드라성걷기.json, 백업 백업/15-0/툰드라성_전"""
import sys, json, shutil, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
BX0, BZ0, BX1, BZ1 = 4260, 480, 4600, 720
V, (X0, Z0) = L.read_box(BX0, BZ0, BX1, BZ1); V0 = V.copy(); N = io.REG.names
nm = [n.split('[')[0].split(':')[-1] for n in N]
ARTW = ('brick', 'planks', 'stairs', 'slab', 'polished_', 'cobblestone', 'chiseled', 'lantern', 'fence', 'door', '_wall', 'glass', 'chain', 'torch', 'campfire',
        'barrel', 'chest', 'stripped_', 'carpet', 'wool', 'bed', 'banner', 'trapdoor', 'ladder', 'bars', 'pane', 'button', 'lever', 'pressure', 'sign', 'cauldron',
        'anvil', 'table', 'furnace', 'bookshelf', 'hay', 'pot', 'candle', 'bell', 'scaffold', 'lectern', 'smoker', 'composter')
ART = np.array([any(w in n for w in ARTW) and n != 'bedrock' and not n.endswith(('_leaves',)) for n in nm])
NATTUFF = None
AIR = np.array([n in ('air', 'cave_air') for n in nm]); SNOWL = np.array([n == 'snow' for n in nm])
PLANT = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'dead_bush', 'sweet_berry_bush') or n.endswith(('_leaves', 'flower', 'tulip')) for n in nm])
# 바깥 자연에도 응회암이 있으면 인공에서 뺌
a = ART[V]; a[:124] = False; colart = a.any(0)
foot = nd.binary_fill_holes(nd.binary_closing(nd.binary_dilation(colart, iterations=2), iterations=6))
lab, n = nd.label(foot); sizes = nd.sum(foot, lab, range(1, n + 1))
foot = lab == (1 + int(np.argmax(sizes)))                                 # 가장 큰 덩어리 = 성
oz, ox = Z0, X0
zi, xi = np.nonzero(foot); print('성 발자국', int(foot.sum()), '열, x', xi.min() + ox, xi.max() + ox, 'z', zi.min() + oz, zi.max() + oz)
others = colart & ~nd.binary_dilation(foot, iterations=3); print('발자국 밖 인공 열(그대로 둠)', int(others.sum()))
solid = ~AIR[V] & ~SNOWL[V] & ~PLANT[V] & ~ART[V]
Y = V.shape[0]
top = np.where(solid.any(0), Y - 1 - np.argmax(solid[::-1], 0), 0).astype(float)
ring = nd.binary_dilation(foot, iterations=12) & ~nd.binary_dilation(foot, iterations=3)
# 라플라스 보간(바깥 고정)
Hn = top.copy(); fixed = ~nd.binary_dilation(foot, iterations=3)
inner = ~fixed
Hn[inner] = np.median(top[ring])
for _ in range(1500):
    Hs = 0.25 * (np.roll(Hn, 1, 0) + np.roll(Hn, -1, 0) + np.roll(Hn, 1, 1) + np.roll(Hn, -1, 1))
    Hn[inner] = Hs[inner]
rng = np.random.default_rng(1507)
nz = nd.gaussian_filter(rng.standard_normal(Hn.shape), 5); nz /= nz.std() + 1e-9
Hnew = np.where(inner, np.round(Hn + 0.8 * nz * nd.gaussian_filter(inner.astype(float), 3)), top).astype(int)
# 바깥 층 구성(맨 위 이름 다수, 눈 층 비율)
tops = collections.Counter(); snowfrac = 0; cnt = 0
for z, x in zip(*np.nonzero(ring)):
    t = int(top[z, x]); tops[nm[V[t, z, x]]] += 1; cnt += 1; snowfrac += SNOWL[V[t + 1, z, x]] if t + 1 < Y else 0
topname = tops.most_common(1)[0][0]; snowfrac /= max(cnt, 1)
print('바깥 맨 위', tops.most_common(4), '눈 층 비율', round(snowfrac, 2))
def bid(n):
    if n == 'grass_block': return io.REG.get(n, snowy='true')
    if n == 'snow': return io.REG.get(n, layers='1')
    return io.REG.get(n)
TOPB = bid(topname); DIRT = bid('dirt'); STONE = bid('stone'); AIRB = bid('air'); SNOWB = bid('snow')
under = 'dirt' if topname in ('grass_block', 'snow_block', 'podzol', 'coarse_dirt') else topname
UND = bid(under)
ch = 0; removed = 0
for z, x in zip(*np.nonzero(inner)):
    col = V[:, z, x]; h = int(Hnew[z, x])
    removed += int(ART[col].sum())
    for y in range(Y):
        if y > h: want = AIRB
        elif y == h: want = TOPB
        elif y >= h - 3: want = UND
        else:
            if AIR[col[y]] or ART[col[y]]: want = STONE
            else: continue
        if col[y] != want: col[y] = want; ch += 1
    if h + 1 < Y and rng.random() < snowfrac: col[h + 1] = SNOWB
# 발자국 밖에 걸친 인공 블록(성 일부인데 둘레 3칸 밖) 확인용
left = int(ART[V][:, foot].sum())
D = V != V0
st = dict(발자국_열=int(foot.sum()), 다듬은_열=int(inner.sum()), 걷은_인공블록=removed, 바뀐칸=int(D.sum()), 성안_남은_인공=left,
          높이_전_최고=int(np.where(colart, (Y - 1 - np.argmax((~AIR[V0])[::-1], 0)), 0).max() - 64), 새땅_범위=[int(Hnew[inner].min() - 64), int(Hnew[inner].max() - 64)],
          맨위=topname, 눈층비율=round(float(snowfrac), 2), 변경리전=sorted({f'r.{(x + ox) >> 9}.{(z + oz) >> 9}.mca' for z, x in zip(*np.nonzero(D.any(0)))}))
print(json.dumps(st, ensure_ascii=False))
(WS/'QA/15-0').mkdir(parents=True, exist_ok=True)
json.dump(st, open(WS/'QA/15-0/툰드라성걷기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(WS/'Editing/15-0/툰드라성_계획.npz', before=top - 64, after=Hnew - 64, foot=foot, inner=inner, origin=np.array([ox, oz]))
if MODE == 'write':
    bk = WS/'백업/15-0/툰드라성_전/region'; bk.mkdir(parents=True, exist_ok=True)
    for r in st['변경리전']:
        if not (bk/r).exists(): shutil.copy2(L.AR/r, bk/r)
    L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
    print('씀', st['변경리전'])
