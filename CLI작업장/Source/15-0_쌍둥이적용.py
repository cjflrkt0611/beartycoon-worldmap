"""15-0 (12/07 사용자 그림 3·4, 시안 승인 "시안대로 적용"): 쌍둥이산 꼬리 걷기 + 산자락 경사·턱 다듬기를 블록으로 옮김.
입력: Editing/15-0/쌍둥이_Hn.npz(시안 높이 H→Hn), Editing/15-0/쌍둥이_조사.npz(실제 윗면 G·인공 열·줄기 열·물 열).
지킴: 인공 열(돌벽돌 바닥 등)·나무 줄기 열·물 열과 그 둘레 8칸에서 바뀜을 0으로 서서히 줄임, 상자 가장자리 12칸도 서서히 0.
열마다: 윗면을 d칸 올리거나 내림. 꼬리 열은 윗면 잔디·밑 흙 3칸, 그 밖은 원래 윗면 재질 유지(잔디류 밑은 흙, 바위 밑은 같은 바위).
윗면 위 풀·눈 등 얇은 것은 새 윗면 위로 옮김. 줄기·인공 블록을 만나면 그 자리에서 멈춤.
2차(독립 검토 1-1·1-2 보정): 백업(쌍둥이_전)을 바탕으로 다시 만들어 정본과 다른 칸만 씀.
 · 물(해자 등) 5칸 안은 바뀜 0, 5–15칸에서 서서히(해자 골짜기 벽 흙·새 단차 방지).
 · 원래 가파른 열(이웃차 3↑ 또는 기울기 0.6↑)은 꼬리라도 원래 바위 재질 유지(높이만 따름).
 · 높이가 그대로인 꼬리 열도 윗면 잔디·밑 3칸 흙(물 7칸 안·Y67 이하 둑/물가·지킴 둘레·가파른 열 제외).
실행: python -I -X utf8 CLI작업장/Source/15-0_쌍둥이적용.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
d = np.load(WS/'Editing/15-0/쌍둥이_Hn.npz', allow_pickle=True); q = np.load(WS/'Editing/15-0/쌍둥이_조사.npz')
H = d['H'].astype(int); Hn = d['Hn'].astype(int); TAIL = d['tail']; x0, z0 = [int(v) for v in d['origin']]
G = q['G'].astype(int); SZ, SX = H.shape
P = q['ART'] | nd.binary_dilation(q['LOG'], iterations=2) | q['WAT'] | (G < -100)
t = np.clip((nd.distance_transform_edt(~P) - 1) / 8.0, 0, 1)
zz, xx = np.mgrid[0:SZ, 0:SX]
t *= np.clip(np.minimum.reduce([zz, xx, SZ - 1 - zz, SX - 1 - xx]) / 12.0, 0, 1)
mW = np.load(WS/'Editing/15-0/쌍둥이_지도.npz', allow_pickle=True)['W']; distW = nd.distance_transform_edt(~mW)
t *= np.clip((distW - 5) / 10.0, 0, 1)
gy0, gx0 = np.gradient(nd.gaussian_filter(G.astype(float), 1.5))
dd4 = lambda A: np.maximum.reduce([np.abs(A - np.roll(A, s_, a_)) for a_ in (0, 1) for s_ in (1, -1)])
STEEP = ((dd4(G) >= 3) | (np.hypot(gx0, gy0) > 0.6)) & (distW <= 25)  # 해자 골짜기 벽만
BK = WS/'백업/15-0/쌍둥이_전/region'
D = np.round((Hn - H) * t).astype(int)
PAINT = TAIL & (D == 0) & ~STEEP & (distW > 7) & (H > 67) & ~nd.binary_dilation(P, iterations=2)
TAILG = TAIL & ~STEEP
OLD = np.load(WS/'Editing/15-0/쌍둥이_적용GT.npz')['D'] != 0
st['칠할꼬리열'] = int(PAINT.sum()); st['되돌아갈열(1차만 바뀜)'] = int((OLD & (D == 0)).sum())
st['시안바뀐열'] = int((Hn != H).sum()); st['적용바뀔열'] = int((D != 0).sum()); st['지킴으로0된열'] = int(((Hn != H) & (D == 0)).sum())
# 블록
R = io.REG
GRASS = R.get('grass_block', snowy='false'); DIRT = R.get('dirt'); STONE = R.get('stone'); AIR = io.AIR
SG = R.get('short_grass')
def luts():
    global nat, soil, grassy, air, thin, leaves
    N = R.names; nm = [n.split('[')[0].split(':')[-1] for n in N]
    lut = lambda f: np.array([bool(f(n)) for n in nm])
    NATN = ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'tuff', 'mud', 'moss_block', 'podzol', 'rooted_dirt', 'cobblestone', 'mossy_cobblestone', 'clay', 'sand', 'deepslate', 'calcite', 'packed_mud', 'snow_block', 'powder_snow')
    nat = lut(lambda n: n in NATN or n.endswith('_ore'))
    soil = lut(lambda n: n in ('grass_block', 'dirt', 'coarse_dirt', 'mud', 'moss_block', 'podzol', 'rooted_dirt', 'snow_block', 'powder_snow', 'clay', 'sand', 'packed_mud'))
    grassy = lut(lambda n: n in ('grass_block', 'moss_block', 'podzol', 'mud', 'snow_block'))
    air = lut(lambda n: n in ('air', 'cave_air'))
    thin = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'wildflowers', 'dandelion', 'poppy', 'snow', 'sweet_berry_bush', 'pink_petals', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'brown_mushroom', 'red_mushroom', 'dead_bush') or n.endswith(('tulip', '_sapling')))
    leaves = lut(lambda n: n.endswith('_leaves'))
rng = np.random.default_rng(97)
luts(); Gn = G.copy(); TOPN = np.zeros((SZ, SX), np.int32)
nch = 0
for tz in range(0, SZ, 256):
    for tx in range(0, SX, 256):
        sl = (slice(tz, min(tz + 256, SZ)), slice(tx, min(tx + 256, SX)))
        if not ((D[sl] != 0) | PAINT[sl] | OLD[sl]).any(): continue
        bx = (x0 + tx, z0 + tz, x0 + min(tx + 255, SX - 1), z0 + min(tz + 255, SZ - 1))
        V0, (X0, Z0) = L.read_box(*bx); VBk, _ = L.read_box(*bx, base=BK); luts()
        own = np.zeros(V0.shape[1:], bool); own[z0 + tz - Z0:z0 + sl[0].stop - Z0, x0 + tx - X0:x0 + sl[1].stop - X0] = True
        V = np.where(own[None], VBk, V0)  # 자기 열만 백업에서(겹치는 청크의 이웃 타일 열은 지금 정본 그대로)
        for zi, xi in zip(*np.nonzero(PAINT[sl])):
            Z, X = tz + zi, tx + xi; col = V[:, z0 + Z - Z0, x0 + X - X0]; y = 64 + int(G[Z, X])
            if not nat[col[y]] or grassy[col[y]] or soil[col[y]]: continue
            col[y] = GRASS
            for yy in range(y - 1, y - 4, -1):
                if nat[col[yy]]: col[yy] = DIRT
            if air[col[y + 1]] and rng.random() < 0.3: col[y + 1] = SG
            st['칠한꼬리열'] += 1
        for zi, xi in zip(*np.nonzero(D[sl] != 0)):
            Z, X = tz + zi, tx + xi
            dz = int(D[Z, X]); col = V[:, z0 + Z - Z0, x0 + X - X0]
            g = 64 + int(G[Z, X])
            if not nat[col[g]]: st['윗면안맞음건넘'] += 1; continue
            top = int(col[g])
            if TAILG[Z, X]: newtop, under = GRASS, DIRT; st['꼬리열'] += 1
            elif grassy[top] or soil[top]: newtop, under = top, DIRT
            else: newtop, under = top, top
            # 윗면 위 얇은 것(최대 2칸)
            stk = []
            for y in range(g + 1, g + 3):
                if thin[col[y]]: stk.append(int(col[y])); col[y] = AIR
                else: break
            if dz > 0:
                ny = g
                for y in range(g + 1, g + dz + 1):
                    if not (air[col[y]] or thin[col[y]] or leaves[col[y]]): break
                    ny = y
                for y in range(g, ny + 1):
                    col[y] = newtop if y == ny else (under if ny - y <= 3 else STONE)
                if ny > g: st['올린열'] += 1; st['올린칸'] += ny - g
            else:
                ny = g + dz
                for y in range(g, ny, -1):
                    if not nat[col[y]]: ny = y; break
                    col[y] = AIR
                col[ny] = newtop
                for y in range(ny - 1, ny - 4, -1):
                    if nat[col[y]] and (TAILG[Z, X] or grassy[top] or soil[top]): col[y] = under
                st['내린열'] += 1; st['내린칸'] += g - ny
            # 얇은 것 다시 얹기
            for i, b in enumerate(stk):
                if air[col[ny + 1 + i]]: col[ny + 1 + i] = b
            if TAILG[Z, X] and not stk and air[col[ny + 1]] and rng.random() < 0.3: col[ny + 1] = SG
            Gn[Z, X] = ny - 64; TOPN[Z, X] = col[ny]
        st['정본과다른칸'] += int((V != V0).sum())
        if MODE == 'write': nch += L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
        print('타일', x0 + tx, z0 + tz, flush=True)
st['쓴청크'] = nch
dd = lambda A: np.maximum(np.abs(np.diff(A, axis=0, append=A[-1:])), np.abs(np.diff(A, axis=1, append=A[:, -1:])))
ring = (nd.distance_transform_edt(~d['body']) <= 70) & ~d['river']
st['3칸이상단차_전'] = int(((dd(G) >= 3) & ring).sum()); st['3칸이상단차_후'] = int(((dd(Gn) >= 3) & ring).sum())
st['시안일치열'] = int(((Gn - G) == (Hn - H))[Hn != H].sum())
st['새3칸이상단차(원래없던곳)'] = int(((dd4(Gn) >= 3) & (dd4(G) < 3) & ring).sum())
np.savez_compressed(WS/f'Editing/15-0/쌍둥이_적용GT{"2" if MODE == "write" else "_시험"}.npz', G=G, Gn=Gn, D=D, origin=(x0, z0))
def shade(A):
    gy, gx = np.gradient(A.astype(float)); Lm = np.clip(0.6 - 0.35 * gx - 0.35 * gy, 0.1, 1)
    img = np.zeros(A.shape + (3,)); img[...] = (70, 150, 60); img = img * Lm[..., None]
    img[(A % 2 == 0) & (np.roll(A, 1, 1) != A)] *= 0.75
    return img.clip(0, 255).astype(np.uint8)
cz, cx = slice(3500 - z0, 4030 - z0), slice(1440 - x0, 2100 - x0)
a, b = shade(G)[cz, cx], shade(Gn)[cz, cx]
Image.fromarray(np.concatenate([a, np.zeros((a.shape[0], 8, 3), np.uint8), b], 1)).save(WS/'Preview/15-0/쌍둥이_적용2차_전후.png')
print(json.dumps(st, ensure_ascii=False))
json.dump(st, open(WS/f'QA/15-0/쌍둥이적용2차{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
