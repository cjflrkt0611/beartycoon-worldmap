"""03-2B2 그림(읽기만). 전 = B2 적용 전 작업장(03-2B1보정_저장후판독), 후 = 03-2B2 재판독.
1) 위에서 본 전후 재질 지도: W1, W4, W7, W11 서부 짝 → Preview/03-2B2_전후_*.png (도메인 테두리 분홍)
2) 전후 확대 타일(자기 검사): 유형별 범위를 600×400블록으로 나눠 바닥 변경 100열·바이옴 변경 2,000열·수관 변경 300열 이상인 칸만, 1블록 = 2픽셀,
   위 = 전, 아래 = 후, 수관 반투명 35%, 줄기 점 → Preview/03-2B2_타일_<유형>_X####_Z####.png, 묶음 보기 Preview/03-2B2_타일묶음_##.png(1블록 = 1픽셀)
3) 플레이어 눈높이 전후: 각 W(W1·W4·W7·W11 로비–늪)의 예고대 시작·혼합대 중앙·진입대 끝 → Preview/03-2B2_눈높이_*.png
좌표: QA/03-2B2_그림좌표.json
실행: python -I Source/03-2B2_그림.py"""
import sys, json, importlib.util
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
from b22_접경 import *
spec = importlib.util.spec_from_file_location('fig1', WS/'Source/03-2B1보정_그림.py')
src = (WS/'Source/03-2B1보정_그림.py').read_text(encoding='utf8')
# B1 보정 그림 스크립트의 색표·렌더 함수만 가져온다(그 스크립트의 실행부는 쓰지 않음)
head = src[src.index('FONT = '):src.index('def load(')]+src[src.index('BASE = {'):src.index('TILES = []')]
ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'; ROOT = WS.parent
from PIL import ImageFont
M = np.load(ED/'03-2A_측정.npz'); p0 = M['p'].astype(np.float32); pair = M['pair']; own = M['own']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
DOM = domains(wz, pair); ANY = DOM['VE'] | DOM['LE'] | DOM['ES'] | DOM['LS']
pc = p_common(p0, wz, pair)
H, W = p0.shape
exec(head)
FOL.update({'swamp': (85, 105, 50), 'cherry_grove': (230, 160, 190)}); GRS.update({'swamp': (100, 120, 60)})
BASE.update({'dark_oak_leaves': (60, 100, 40)})
def load(npz, nfile, bfile):
    D = np.load(ED/npz); n = json.loads((ED/nfile).read_text(encoding='utf8')); b = json.loads((ED/bfile).read_text(encoding='utf8'))
    return dict(g=D['g'].astype(np.int32), gid=D['gid'], cov=D['cov'], top=D['top'].astype(np.int32), tid=D['tid'], bio=D['bio'], fl=D['fl'], names=n, bnames=b)
S0 = load('03-2B1보정_저장후판독.npz', '03-2B1보정_저장후_블록이름.json', '03-2B1보정_저장후_바이옴이름.json')
S1 = load('03-2B2_저장후판독.npz', '03-2B2_저장후_블록이름.json', '03-2B2_저장후_바이옴이름.json')
CH = np.load(ED/'03-2B2_검수.npz'); chg = CH['chg_floor']; chgB = CH['dbio']; chgT = CH['dtop']
for _f in list(PV.glob('03-2B2_타일*.png'))+list(PV.glob('03-2B2_눈높이_*.png'))+list(PV.glob('03-2B2_전후_*.png')): _f.unlink()
# ---------------- 1) 전후 재질 지도 ----------------
MAPS = {'W1': ((80, 420, 2080, 3010), 'VE'), 'W4': ((1720, 2440, 2530, 3150), 'LE'), 'W7': ((240, 2640, 1960, 4960), 'ES'), 'W11서부': ((80, 420, 2870, 4960), None)}
for nm, (box, t) in MAPS.items():
    st = 1 if (box[2]-box[0]) <= 900 else (2 if (box[2]-box[0]) <= 2100 else 3)
    ol = DOM[t] if t else ((wz == 11) & np.isin(pair, (102, 212, 612)))
    a = topdown(S0, box, st, ol); b = topdown(S1, box, st, ol)
    pair_img(a, b, f'{nm} 전(B2 적용 전)', f'{nm} 후(B2)', f'X{box[0]}–{box[2]} Z{box[1]}–{box[3]}  1픽셀={st}블록  분홍=도메인 테두리').save(PV/f'03-2B2_전후_{nm}.png')
print('지도')
# ---------------- 2) 타일 ----------------
TILES = []
RNG = {'VE': (80, 420, 2080, 3020), 'LE': (1720, 2440, 2530, 3150), 'ES': (240, 2640, 1960, 4960), 'LS': (1860, 2730, 2870, 4250)}
done = set()
for t, (bx0, bz0, bx1, bz1) in RNG.items():
    for z0 in range(bz0, bz1, 400):
        for x0 in range(bx0, bx1, 600):
            box = (x0, z0, min(x0+600, bx1, W), min(z0+400, bz1, H))
            sl = np.s_[box[1]:box[3], box[0]:box[2]]
            nf = int((chg[sl] & DOM[t][sl]).sum()); nb = int((chgB[sl] & DOM[t][sl]).sum()); nt = int((chgT[sl] & DOM[t][sl]).sum())
            if nf < 100 and nb < 2000 and nt < 300: continue
            TILES.append((t, box, nf, nb, nt))
for t, box, nf, nb, nt in TILES:
    a = label(tile_img(S0, box), f'전 X{box[0]}–{box[2]} Z{box[1]}–{box[3]}  1블록=2픽셀  [{t}]')
    b = label(tile_img(S1, box), f'후(B2)  바닥 {nf}열 · 바이옴 {nb}열 · 수관 {nt}열')
    c = Image.new('RGB', (a.width, a.height+b.height+8), (20, 20, 20)); c.paste(a, (0, 0)); c.paste(b, (0, a.height+8))
    c.save(PV/f'03-2B2_타일_{t}_X{box[0]:04d}_Z{box[1]:04d}.png')
# 묶음 보기(1블록 = 1픽셀, 4장씩)
for k in range(0, len(TILES), 4):
    grp = TILES[k:k+4]; cells = []
    for t, box, nf, nb, nt in grp:
        a = tile_img(S0, box).resize((box[2]-box[0], box[3]-box[1]), Image.NEAREST); b = tile_img(S1, box).resize((box[2]-box[0], box[3]-box[1]), Image.NEAREST)
        c = Image.new('RGB', (600, 812), (20, 20, 20)); c.paste(a, (0, 0)); c.paste(b, (0, 406))
        d = ImageDraw.Draw(c); d.text((4, 2), f'{t} X{box[0]} Z{box[1]} 전', font=FONTS, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((4, 408), f'후 바닥{nf} 바이옴{nb} 수관{nt}', font=FONTS, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        cells.append(c)
    sheet = Image.new('RGB', (1208, 1632), (40, 40, 40))
    for i, c in enumerate(cells): sheet.paste(c, ((i % 2)*608, (i//2)*820))
    sheet.save(PV/f'03-2B2_타일묶음_{k//4+1:02d}.png')
print('타일', len(TILES))
# ---------------- 3) 눈높이 ----------------
Zd = np.load(ED/'03-2B2_설계.npz'); locked = Zd['locked']
water = S1['fl'] > S1['g']
gz_, gx_ = np.gradient(ndi.gaussian_filter(pc, 8))
VIEWS = []
EYE = {'W1': ('VE', DOM['VE'] & (wz == 1)), 'W4': ('LE', DOM['LE']), 'W7': ('ES', DOM['ES'] & (wz == 7)), 'W11로비늪': ('LS', DOM['LS'])}
SPOT = (('예고대시작', 0.0, 0.12), ('혼합대중앙', 0.42, 0.58), ('진입대끝', 0.88, 1.0))
chg_all = chg | chgB | chgT
cs = ndi.uniform_filter(chg_all.astype(np.float32), 61)
CANOPY = (S1['top'] > S1['g']+1) | (S0['top'] > S0['g']+1)
clear6 = ndi.distance_transform_edt(~CANOPY) > 6          # 카메라 바로 앞을 나무가 가리지 않게(1차 W7 예고대 그림)
for wn, (t, dom) in EYE.items():
    for sn, lo, hi in SPOT:
        for ext, er in ((0.0, 6), (0.1, 2), (0.2, 1)):      # W4 예고대처럼 좁은 띠는 범위를 넓혀 다시 찾는다
            lo_, hi_ = max(lo-ext, 0), min(hi+ext, 1)
            cand = dom & (pc >= lo_) & (pc <= hi_) & ~water & ~ndi.binary_dilation(water, iterations=4) & (S1['top'] <= S1['g']+1)
            cand &= ndi.binary_erosion(dom, iterations=er) & clear6
            zz, xx = np.nonzero(cand[::4, ::4]); zz *= 4; xx *= 4
            if len(zz): break
        if not len(zz): continue
        # 앞쪽(B 방향) 120블록 지점의 변경 밀도가 큰 곳
        dx_, dz_ = gx_[zz, xx], gz_[zz, xx]; nn = np.hypot(dx_, dz_)+1e-9; dx_, dz_ = dx_/nn, dz_/nn
        if sn == '진입대끝': dx_, dz_ = -dx_, -dz_          # 진입대 끝에서는 지나온 쪽(A)을 돌아본다
        fx = np.clip((xx+dx_*120).astype(int), 0, W-1); fz = np.clip((zz+dz_*120).astype(int), 0, H-1)
        sc = cs[fz, fx]+0.3*cs[zz, xx]
        i = int(np.argmax(sc)); x, z = int(xx[i]), int(zz[i]); lx, lz = float(dx_[i]), float(dz_[i])
        yaw = int(round((np.degrees(np.arctan2(-lx, lz))) % 360))
        cy = float(max(S1['g'][z, x], S0['g'][z, x]))+1.62+3
        a = render_eye(S0, (x, z, cy), (lx, lz)); b = render_eye(S1, (x, z, cy), (lx, lz))
        fn = f'03-2B2_눈높이_{wn}_{sn}.png'
        pair_img(a, b, f'{wn} {sn} 전', f'{wn} {sn} 후(B2)', f'/tp @s {x} {int(S1["g"][z, x])+1} {z} {yaw} 0  (그림은 눈높이+3)').save(PV/fn)
        VIEWS.append(dict(그림=fn, 접경=wn, 지점=sn, x=x, y=int(S1['g'][z, x])+1, z=z, yaw=yaw, p=round(float(pc[z, x]), 2)))
        print(fn, x, z, yaw)
(QA/'03-2B2_그림좌표.json').write_text(json.dumps(dict(타일=[dict(유형=t, 상자=b, 바닥변경=nf, 바이옴변경=nb, 수관변경=nt) for t, b, nf, nb, nt in TILES], 눈높이=VIEWS), ensure_ascii=False, indent=1, default=int), encoding='utf8')
print('끝')
