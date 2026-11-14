"""03-2B3 그림(읽기만). 전 = B3 적용 전 작업장(03-2B2_저장후판독), 후 = 03-2B3 재판독. 렌더 함수·색표는 03-2B1보정_그림.py 것을 가져와 사막 색을 더했다.
1) 위에서 본 전후 재질 지도: W6(+W11 로비–사막), W8(+W11 바람–사막), W11 황혼–로비 → Preview/03-2B3_전후_*.png (도메인 테두리 분홍)
2) 전후 확대 타일(자기 검사): 유형별 범위를 600×400블록으로 나눠 바닥 변경 100열·바이옴 변경 2,000열·수관 변경 300열·식물 변경 60열 이상인 칸만, 1블록 = 2픽셀,
   위 = 전, 아래 = 후, 수관 반투명 35%, 줄기 점, 지표 식물 점(마른 풀 황토·푸른 풀 초록·선인장 진초록 큰 점) → Preview/03-2B3_타일_<유형>_X####_Z####.png,
   묶음 보기 Preview/03-2B3_타일묶음_##.png(1블록 = 1픽셀, 4장씩)
3) 플레이어 눈높이 전후: W6·W8·W11 황혼–로비의 예고대 시작·혼합대 중앙·진입대 끝 → Preview/03-2B3_눈높이_*.png
좌표: QA/03-2B3_그림좌표.json
실행: python -I Source/03-2B3_그림.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
from b23_접경 import *
src = (WS/'Source/03-2B1보정_그림.py').read_text(encoding='utf8')
head = src[src.index('FONT = '):src.index('def load(')]+src[src.index('BASE = {'):src.index('TILES = []')]
ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'; ROOT = WS.parent
M = np.load(ED/'03-2A_측정.npz'); p0 = M['p'].astype(np.float32); pair = M['pair']; own = M['own']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
DOM = domains(wz, pair); ANY = DOM['LD'] | DOM['WD'] | DOM['TL']
pc = p_common(p0, wz, pair)
H, W = p0.shape
exec(head)
FOL.update({'desert': (174, 164, 42), 'swamp': (85, 105, 50), 'beach': (120, 170, 60), 'cherry_grove': (230, 160, 190), 'old_lakebed': (110, 140, 60)})
GRS.update({'desert': (191, 183, 85), 'beach': (145, 189, 89), 'swamp': (100, 120, 60), 'old_lakebed': (130, 160, 80)})
BASE.update({'dark_oak_leaves': (60, 100, 40), 'red_sandstone': (186, 99, 29), 'smooth_sandstone': (223, 214, 170), 'cut_sandstone': (217, 206, 159),
             'red_terracotta': (143, 61, 46), 'brown_terracotta': (77, 51, 35), 'orange_terracotta': (161, 83, 37), 'light_gray_terracotta': (135, 107, 98),
             'white_terracotta': (209, 178, 161), 'yellow_terracotta': (186, 133, 35), 'cactus': (85, 127, 43), 'short_dry_grass': (190, 170, 100),
             'tall_dry_grass': (190, 170, 100), 'dead_bush': (130, 95, 50), 'stone_bricks': (122, 121, 122), 'mossy_stone_bricks': (115, 121, 105)})
def load(npz, nfile, bfile):
    D = np.load(ED/npz); n = json.loads((ED/nfile).read_text(encoding='utf8')); b = json.loads((ED/bfile).read_text(encoding='utf8'))
    return dict(g=D['g'].astype(np.int32), gid=D['gid'], cov=D['cov'], top=D['top'].astype(np.int32), tid=D['tid'], bio=D['bio'], fl=D['fl'], names=n, bnames=b)
S0 = load('03-2B2_저장후판독.npz', '03-2B2_저장후_블록이름.json', '03-2B2_저장후_바이옴이름.json')
S1 = load('03-2B3_저장후판독.npz', '03-2B3_저장후_블록이름.json', '03-2B3_저장후_바이옴이름.json')
CH = np.load(ED/'03-2B3_검수.npz'); chg = CH['chg_floor']; chgB = CH['dbio']; chgT = CH['dtop']
def covn(S): return np.array(S['names'], dtype=object)
chgP = np.zeros((H, W), bool)
_a = covn(S0)[S0['cov']]; _b = covn(S1)[S1['cov']]; chgP = (_a != _b); del _a, _b
for _f in list(PV.glob('03-2B3_타일*.png'))+list(PV.glob('03-2B3_눈높이_*.png'))+list(PV.glob('03-2B3_전후_*.png')): _f.unlink()
DRYS = set(DRY_N); GRNS = set(GREEN_N)
def tile_img2(S, box, alpha=0.35):
    """03-2B1보정 tile_img + 지표 식물 점(마른 풀·고사 관목 황토, 푸른 풀 초록, 선인장 진초록 3×3)"""
    x0, z0, x1, z1 = box; sl = np.s_[z0:z1, x0:x1]
    base, isleaf, isgrass, spr, birch, fol, grs, islog = color_tables(S)
    gid = S['gid'][sl].astype(np.int32); cov = S['cov'][sl].astype(np.int32); bio = S['bio'][sl].astype(np.int32); tid = S['tid'][sl].astype(np.int32)
    n = S['names']; snowc = n.index('snow') if 'snow' in n else -1; lit = n.index('leaf_litter') if 'leaf_litter' in n else -1
    col = base[gid].copy(); gg = isgrass[gid]; col[gg] = grs[bio[gg]]
    col[cov == snowc] = BASE['snow']; col[cov == lit] = col[cov == lit]*0.5+np.array(BASE['leaf_litter'])*0.5
    g = S['g'][sl].astype(np.float32)
    sh = np.clip(1+0.07*(np.roll(g, 1, 0)-g)+0.05*(np.roll(g, 1, 1)-g), 0.6, 1.3); col = col*sh[..., None]
    nm = np.array(n, dtype=object)
    dry = np.isin(nm, list(DRYS))[cov]; grn = np.isin(nm, list(GRNS))[cov]; cac = (nm == 'cactus')[cov]
    col[dry] = (205, 175, 95); col[grn] = col[grn]*0.6+np.array((40, 120, 30))*0.4
    lf = isleaf[tid] & (S['top'][sl] > S['g'][sl]+1)
    c2 = fol[bio]; c2[spr[tid]] = (55, 90, 65); c2[birch[tid]] = (120, 160, 70)
    col[lf] = col[lf]*(1-alpha)+c2[lf]*alpha
    col[islog[cov]] = (40, 28, 18)
    col[S['fl'][sl] > S['g'][sl]] = BASE['water']
    cc = ndi.binary_dilation(cac, iterations=1); col[cc] = (30, 90, 20)
    out = ~ANY[sl]; col[out] = col[out]*0.6+40
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize(((x1-x0)*2, (z1-z0)*2), Image.NEAREST)
def topdown2(S, box, step, outline=None):
    img = topdown(S, box, step, outline)
    return img
# ---------------- 1) 전후 재질 지도 ----------------
MAPS = {'W6': ((3160, 2320, 4840, 4260), 'LD'), 'W8': ((4100, 1700, 5920, 4200), 'WD'), 'W11황혼로비': ((2210, 1900, 3800, 2800), 'TL')}
for nm, (box, t) in MAPS.items():
    st = 1 if (box[2]-box[0]) <= 900 else (2 if (box[2]-box[0]) <= 2100 else 3)
    a = topdown(S0, box, st, DOM[t]); b = topdown(S1, box, st, DOM[t])
    pair_img(a, b, f'{nm} 전(B3 적용 전)', f'{nm} 후(B3)', f'X{box[0]}–{box[2]} Z{box[1]}–{box[3]}  1픽셀={st}블록  분홍=도메인 테두리(W11 짝 포함)').save(PV/f'03-2B3_전후_{nm}.png')
print('지도', flush=True)
# ---------------- 2) 타일 ----------------
TILES = []
RNG = {'LD': (3160, 2320, 4840, 4260), 'WD': (4100, 1700, 5920, 4200), 'TL': (2210, 1900, 3800, 2800)}
for t, (bx0, bz0, bx1, bz1) in RNG.items():
    for z0 in range(bz0, bz1, 400):
        for x0 in range(bx0, bx1, 600):
            box = (x0, z0, min(x0+600, bx1, W), min(z0+400, bz1, H))
            sl = np.s_[box[1]:box[3], box[0]:box[2]]
            nf = int((chg[sl] & DOM[t][sl]).sum()); nb = int((chgB[sl] & DOM[t][sl]).sum()); nt = int((chgT[sl] & DOM[t][sl]).sum()); npl = int((chgP[sl] & DOM[t][sl]).sum())
            if nf < 100 and nb < 2000 and nt < 300 and npl < 60: continue
            TILES.append((t, box, nf, nb, nt, npl))
for t, box, nf, nb, nt, npl in TILES:
    a = label(tile_img2(S0, box), f'전 X{box[0]}–{box[2]} Z{box[1]}–{box[3]}  1블록=2픽셀  [{t}]')
    b = label(tile_img2(S1, box), f'후(B3)  바닥 {nf}열 · 바이옴 {nb}열 · 수관 {nt}열 · 식물 {npl}칸')
    c = Image.new('RGB', (a.width, a.height+b.height+8), (20, 20, 20)); c.paste(a, (0, 0)); c.paste(b, (0, a.height+8))
    c.save(PV/f'03-2B3_타일_{t}_X{box[0]:04d}_Z{box[1]:04d}.png')
for k in range(0, len(TILES), 4):
    grp = TILES[k:k+4]; cells = []
    for t, box, nf, nb, nt, npl in grp:
        w_, h_ = box[2]-box[0], box[3]-box[1]
        a = tile_img2(S0, box).resize((w_, h_), Image.NEAREST); b = tile_img2(S1, box).resize((w_, h_), Image.NEAREST)
        c = Image.new('RGB', (600, 812), (20, 20, 20)); c.paste(a, (0, 0)); c.paste(b, (0, 406))
        d = ImageDraw.Draw(c); d.text((4, 2), f'{t} X{box[0]} Z{box[1]} 전', font=FONTS, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((4, 408), f'후 바닥{nf} 바이옴{nb} 수관{nt} 식물{npl}', font=FONTS, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        cells.append(c)
    sheet = Image.new('RGB', (1208, 1632), (40, 40, 40))
    for i, c in enumerate(cells): sheet.paste(c, ((i % 2)*608, (i//2)*820))
    sheet.save(PV/f'03-2B3_타일묶음_{k//4+1:02d}.png')
print('타일', len(TILES), flush=True)
# ---------------- 3) 눈높이 ----------------
water = S1['fl'] > S1['g']
gz_, gx_ = np.gradient(ndi.gaussian_filter(pc, 8))
VIEWS = []
EYE = {'W6': ('LD', DOM['LD'] & (wz == 6)), 'W8': ('WD', DOM['WD'] & (wz == 8)), 'W11황혼로비': ('TL', DOM['TL'])}
SPOT = (('예고대시작', 0.0, 0.12), ('혼합대중앙', 0.42, 0.58), ('진입대끝', 0.88, 1.0))
chg_all = chg | chgB | chgT | chgP
cs = ndi.uniform_filter(chg_all.astype(np.float32), 61)
CANOPY = (S1['top'] > S1['g']+1) | (S0['top'] > S0['g']+1)
clear6 = ndi.distance_transform_edt(~CANOPY) > 6
Zd = np.load(ED/'03-2B3_설계.npz'); ent = Zd['entry16']
for wn, (t, dom) in EYE.items():
    for sn, lo, hi in SPOT:
        for ext, er in ((0.0, 6), (0.1, 2), (0.2, 1)):
            lo_, hi_ = max(lo-ext, 0), min(hi+ext, 1)
            cand = dom & (pc >= lo_) & (pc <= hi_) & ~water & ~ndi.binary_dilation(water, iterations=4) & (S1['top'] <= S1['g']+1) & ~ent
            cand &= ndi.binary_erosion(dom, iterations=er) & clear6
            zz, xx = np.nonzero(cand[::4, ::4]); zz *= 4; xx *= 4
            if len(zz): break
        if not len(zz): continue
        dx_, dz_ = gx_[zz, xx], gz_[zz, xx]; nn = np.hypot(dx_, dz_)+1e-9; dx_, dz_ = dx_/nn, dz_/nn
        if sn == '진입대끝': dx_, dz_ = -dx_, -dz_
        fx = np.clip((xx+dx_*120).astype(int), 0, W-1); fz = np.clip((zz+dz_*120).astype(int), 0, H-1)
        sc = cs[fz, fx]+0.3*cs[zz, xx]
        i = int(np.argmax(sc)); x, z = int(xx[i]), int(zz[i]); lx, lz = float(dx_[i]), float(dz_[i])
        yaw = int(round((np.degrees(np.arctan2(-lx, lz))) % 360))
        cy = float(max(S1['g'][z, x], S0['g'][z, x]))+1.62+3
        a = render_eye(S0, (x, z, cy), (lx, lz)); b = render_eye(S1, (x, z, cy), (lx, lz))
        fn = f'03-2B3_눈높이_{wn}_{sn}.png'
        pair_img(a, b, f'{wn} {sn} 전', f'{wn} {sn} 후(B3)', f'/tp @s {x} {int(S1["g"][z, x])+1} {z} {yaw} 0  (그림은 눈높이+3)').save(PV/fn)
        VIEWS.append(dict(그림=fn, 접경=wn, 지점=sn, x=x, y=int(S1['g'][z, x])+1, z=z, yaw=yaw, p=round(float(pc[z, x]), 2)))
        print(fn, x, z, yaw, flush=True)
(QA/'03-2B3_그림좌표.json').write_text(json.dumps(dict(타일=[dict(유형=t, 상자=b, 바닥변경=nf, 바이옴변경=nb, 수관변경=nt, 식물변경=npl) for t, b, nf, nb, nt, npl in TILES], 눈높이=VIEWS),
                                         ensure_ascii=False, indent=1, default=int), encoding='utf8')
print('끝')
