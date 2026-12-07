"""15-0 7번 멜레멜레 2차(12/07, 독립 검토 2-1·2-2 + 사용자 결정 B1 "뜬 판은 걷음"): 1차(15-0_멜레흙벽.py)를 버리고 백업(멜레_전)에서 다시 만듦.
1차는 처마처럼 협곡 위로 튀어나온 대지 흙판 밑을 채워 세로벽·밀폐 굴을 남겼다. 2차는:
① 처마 흙판 걷기: 열 맨 위 흙·잔디 덩이 밑에 빈칸이 있으면(처마) 그 덩이(와 위 풀)를 걷음. 인공 블록이 있는 열은 건넘.
② 걷고 난 뒤 드러난 흙·잔디 옆면과 그 밑 흙 3칸을 같은 Y의 둘레 테라코타 띠 색으로(대지 윗면 잔디는 그대로).
③ 메우기 없음 → 새 세로벽·굴 없음. 정본(1차 결과)과 다른 칸만 씀 = 1차 채움은 걷히고 백업으로 돌아감.
실행: python -I -X utf8 CLI작업장/Source/15-0_멜레흙판.py [plan|write]"""
import sys, json, subprocess, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
BX = (2900, 4930, 3250, 5050); BK = WS/'백업/15-0/멜레_전/region'
V0, (X0, Z0) = L.read_box(*BX); V, _ = L.read_box(*BX, base=BK); VB = V.copy()
N = io.REG.names; nm = [n.split('[')[0].split(':')[-1] for n in N]
lut = lambda f: np.array([bool(f(n)) for n in nm])
TER = lut(lambda n: n.endswith('terracotta') and 'glazed' not in n)
dirt = lut(lambda n: n in ('dirt', 'coarse_dirt', 'grass_block', 'rooted_dirt', 'podzol'))
air = lut(lambda n: n in ('air', 'cave_air'))
plant = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'dead_bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'wildflowers', 'dandelion', 'poppy', 'short_dry_grass', 'tall_dry_grass') or n.endswith(('tulip', '_sapling')))
nat = dirt | TER | lut(lambda n: n in ('stone', 'andesite', 'gravel', 'sand', 'red_sand', 'tuff', 'clay', 'water', 'moss_block', 'cobblestone', 'mossy_cobblestone', 'diorite', 'granite') or n.endswith(('_leaves', '_log', '_wood')))
ARTc = (~(nat | air | plant))[V]; ARTc[:64 + 60] = False
artcol = nd.binary_dilation(ARTc.any(0), iterations=2)
SZ, SX = V.shape[1:]
# 띠 색: Y별 둘레 자연 테라코타 최빈값
TV = TER[V]; band = {}
for y in range(64 + 55, 64 + 125):
    ids, c = np.unique(V[y][TV[y]], return_counts=True)
    band[y] = int(ids[np.argmax(c)]) if len(ids) else io.REG.get('terracotta')
bandf = lambda y: band.get(y, io.REG.get('terracotta'))
# ① 처마 흙판 (동쪽 옛 흙벽 자리는 흙 밑 돌·이끼 처마도 같이)
EAST = np.zeros((SZ, SX), bool); EAST[4966 - Z0:4990 - Z0, 3200 - X0:3220 - X0] = True
rockish = lut(lambda n: n in ('stone', 'andesite', 'moss_block'))
OV = np.zeros((SZ, SX), bool)
for z in range(SZ):
    for x in range(SX):
        if artcol[z, x]: continue
        col = V[:, z, x]
        nz_ = np.nonzero(~(air[col] | plant[col]))[0]
        if not len(nz_): continue
        y = nz_.max()
        if not dirt[col[y]]: continue
        run = (dirt | rockish) if EAST[z, x] else dirt
        y1 = y
        while y1 > 64 + 60 and run[col[y1 - 1]]: y1 -= 1
        if air[col[y1 - 1]] or (EAST[z, x] and y <= 64 + 91 and y1 >= 64 + 82):  # 흙 덩이 밑이 빈칸 → 처마 / 동쪽 벼랑 중턱 흙 턱
            for yy in range(y1, y + 3):
                if run[col[yy]] or plant[col[yy]]: col[yy] = io.AIR
            OV[z, x] = True; st['처마열'] += 1; st['처마칸'] += int(y - y1 + 1)
# 걷은 열이 둘레보다 3칸↑ 파인 홈이면 둘레 둘째로 낮은 높이까지 띠 색으로 메움(1칸 홈·외기둥 방지)
def topY(col):
    nz_ = np.nonzero(~(air[col] | plant[col]))[0]; return int(nz_.max()) if len(nz_) else 0
for _ in range(3):
    for z, x in zip(*np.nonzero(OV)):
        if not (0 < z < SZ - 1 and 0 < x < SX - 1): continue
        h = topY(V[:, z, x]); nb = sorted(topY(V[:, z + dz, x + dx]) for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)))
        tgt = nb[1]
        if tgt - h >= 3:
            for yy in range(h + 1, tgt + 1):
                if air[V[yy, z, x]] or plant[V[yy, z, x]]: V[yy, z, x] = bandf(yy)
            st['홈메움열'] += 1
# 처마를 걷은 뒤 홀로 남은 작은 흙 조각(6칸 미만 덩이로 공중)도 걷음
D3 = dirt[V]; lab, n = nd.label(D3, structure=np.ones((3, 3, 3)))
sup = np.zeros(n + 1, bool)
below_solid = ~(air | plant | dirt)[np.roll(V, 1, 0)]
sup[np.unique(lab[D3 & below_solid])] = True
fl = D3 & ~sup[lab] & (lab > 0)
V[fl] = io.AIR; st['뜬흙조각칸'] = int(fl.sum())
# ② 드러난 흙 옆면 → 띠 색 (처마 둘레 12칸 + 옛 흙벽 자리)
R = nd.binary_dilation(OV, iterations=12) & ~artcol
R |= EAST & ~artcol
A = air[V] | plant[V]; D = dirt[V]
ex = np.zeros_like(D)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): ex |= D & np.roll(A, sh, axis=ax)
ex &= R[None]
for y, z, x in zip(*np.nonzero(ex)):
    V[y, z, x] = bandf(y); st['옆면흙→띠'] += 1
    for yy in range(y - 1, y - 4, -1):
        if dirt[V[yy, z, x]]: V[yy, z, x] = bandf(yy)
# 맨 위가 흙(잔디 아님)으로 드러난 칸 → 띠
for z, x in zip(*np.nonzero(R)):
    col = V[:, z, x]; nz_ = np.nonzero(~(air[col] | plant[col]))[0]
    if len(nz_) and nm[col[nz_.max()]] in ('dirt', 'coarse_dirt'): col[nz_.max()] = bandf(nz_.max()); st['윗면흙→띠'] += 1
st['백업대비바뀐칸'] = int((V != VB).sum()); st['정본대비바뀐칸'] = int((V != V0).sum())
st['인공칸변경'] = int(((V != VB) & ARTc).sum())
# 검사: 드러난 흙, 밀폐 빈칸, 새 세로벽
A = air[V] | plant[V]; D = dirt[V]; ex = np.zeros_like(D)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): ex |= D & np.roll(A, sh, axis=ax)
st['R안_드러난흙칸_후'] = int((ex & R[None]).sum())
def topH(VV):
    s = ~(air | plant)[VV]; return VV.shape[0] - 1 - np.argmax(s[::-1], 0)
dd = lambda A_: np.maximum.reduce([np.abs(A_ - np.roll(A_, s_, a_)) for a_ in (0, 1) for s_ in (1, -1)])
HB, HN = topH(VB).astype(int), topH(V).astype(int)
st['새8칸↑세로면열'] = int(((dd(HN) >= 8) & (dd(HB) < 8) & ~artcol).sum())
np.savez_compressed(WS/'Editing/15-0/멜레흙판_후.npz', OV=OV, R=R, HB=HB, HN=HN, origin=(X0, Z0))
# 그림: 남북 단면 5장(위 전 = 백업, 가운데 1차 = 정본 지금, 아래 2차)
def c_(n):
    if n in ('air', 'cave_air'): return (225, 235, 245)
    if n == 'water': return (50, 90, 200)
    if n in ('dirt', 'coarse_dirt', 'rooted_dirt'): return (120, 85, 55)
    if n == 'grass_block': return (80, 160, 60)
    if n.endswith('terracotta'): return (190, 100, 60) if n == 'terracotta' else (200, 130, 80)
    if n.endswith('leaves'): return (40, 110, 40)
    if n in ('stone', 'andesite', 'gravel', 'tuff'): return (130, 130, 130)
    if n in ('sand', 'red_sand'): return (220, 190, 120)
    if plant_n(n): return (225, 235, 245)
    return (255, 0, 255)
plant_n = lambda n: n in ('short_grass', 'tall_grass', 'fern', 'bush', 'leaf_litter', 'dandelion', 'poppy')
nm2 = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
pal = np.array([c_(n) for n in nm2], np.uint8)
rows = []
for VV in (VB, V0, V):
    ims = []
    for x in (2950, 2970, 2990, 3010, 3210):
        ims.append(pal[VV[64 + 64:64 + 110, :, x - X0][::-1]]); ims.append(np.zeros((46, 3, 3), np.uint8))
    rows.append(np.concatenate(ims, 1)); rows.append(np.zeros((3, rows[-1].shape[1], 3), np.uint8))
im = np.concatenate(rows, 0)
Image.fromarray(im).resize((im.shape[1] * 3, im.shape[0] * 3), Image.NEAREST).save(WS/'Preview/15-0/멜레흙판_단면_전_1차_2차.png')
sp = importlib.util.spec_from_file_location('og', WS/'Source/15-0_옆그림.py'); og = importlib.util.module_from_spec(sp); sp.loader.exec_module(og)
ims = [og.side(VV, io.REG.names, X0, Z0, 2930, 3040, 4960, 5045, 64, 110) for VV in (VB, V)]
im = np.concatenate([ims[0], np.zeros((4, ims[0].shape[1], 3), np.uint8), ims[1]], 0)
Image.fromarray(im).resize((im.shape[1] * 5, im.shape[0] * 5), Image.NEAREST).save(WS/'Preview/15-0/멜레흙판_북쪽옆_전후.png')
if MODE == 'write': st['쓴청크'] = L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(json.dumps(st, ensure_ascii=False))
json.dump(st, open(WS/f'QA/15-0/멜레흙판{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
