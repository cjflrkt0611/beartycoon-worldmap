"""04-1C 그림(저장된 작업장 월드를 다시 읽어 실제 블록으로). Preview/04-1C_*.png
- 옆모습: 새 C 다리 · 다리 5 · 다리 3 같은 축척, 옛 C 다리 직선 회색 겹침
- 평면: 새 다리(위에서), 옛 다리 자리, 착지점
- 눈높이: 서끝에서 바라봄 / 가장 낮은 점 / 동끝에서 내려다봄 / 옆에서 곡선
실행: python -I Source/04-1C_그림.py"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_render import render, label, grid, topview, F
ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
M = json.loads((ED/'04-1C_다리_meta.json').read_text(encoding='utf8'))
nm = np.array(REG.names, dtype=object)

# ---------------------------------------------------------------- 옆모습 자료
def deck_top_at(V, y0, x, z, x0, z0):
    col = V[:, z-z0, x-x0]
    for y in range(V.shape[0]-1, -1, -1):
        n = REG.names[col[y]]
        if n in ('spruce_planks', 'spruce_slab', 'spruce_stairs'):
            return y+y0+(0.5 if n == 'spruce_slab' else 1.0)
    return None
def prof_line(x0, z0, x1, z1, y0, y1, axis, at):
    V = load_box(x0, z0, x1, z1, y0, y1, src=REGION)
    out = []
    rng = range(z0, z1) if axis == 'z' else range(x0, x1)
    for k in rng:
        best = None
        for a in at:
            t = deck_top_at(V, y0, a if axis == 'z' else k, k if axis == 'z' else a, x0, z0)
            if t is not None: best = t if best is None else max(best, t)
        if best is not None: out.append(best)
    return out
p5 = prof_line(4626, 1590, 4642, 1890, 190, 252, 'z', [4636, 4631])     # 다리 5: 북쪽 토막 x4636 → 쉼터 → 남쪽 토막 x4631
p3 = prof_line(5270, 1900, 5286, 2110, 190, 252, 'z', [5278])
# 새 C: 중심선 0.25 간격 점의 칸 윗면(울타리 칸이면 건너뜀)
bx = json.loads((QA/'04-1C_설계.json').read_text(encoding='utf8'))['상자']
VC = load_box(*bx, src=REGION)
cl = np.array(M['cl'])        # s, x, z (20점마다=1칸)
newp = []
for s, x, z in cl:
    if s < -2 or s > M['N']+2: continue
    t = deck_top_at(VC, bx[4], int(math.floor(x)), int(math.floor(z)), bx[0], bx[1])
    newp.append((s, t))
D4B = json.loads((QA/'04-1B_설계_다리.json').read_text(encoding='utf8'))['C다리']
oldp = [D4B['서끝지면윗면']]+D4B['윗면']

def side_panel(series, title, L, ymin=205, ymax=246, sx=5, sy=10, notes=()):
    W = int(L*sx)+90; H = int((ymax-ymin)*sy)+50
    im = Image.new('RGB', (W, H), (250, 250, 247)); dr = ImageDraw.Draw(im)
    def P(s, y): return (60+s*sx, 30+(ymax-y)*sy)
    for y in range(ymin, ymax+1, 5):
        dr.line([P(0, y), P(L, y)], fill=(225, 225, 225)); dr.text((4, P(0, y)[1]-7), f'Y{y}', fill=(90, 90, 90), font=F(12))
    for s in range(0, int(L)+1, 20):
        dr.line([P(s, ymin), P(s, ymin+0.6)], fill=(90, 90, 90)); dr.text((P(s, ymin)[0]-6, P(s, ymin)[1]+2), f'{s}', fill=(90, 90, 90), font=F(11))
    for pts, colr, w in series:
        if len(pts) > 1: dr.line([P(s, y) for s, y in pts], fill=colr, width=w)
    for s, y, txt in notes:
        dr.ellipse([P(s, y)[0]-4, P(s, y)[1]-4, P(s, y)[0]+4, P(s, y)[1]+4], fill=(200, 30, 30)); dr.text((P(s, y)[0]+6, P(s, y)[1]+4), txt, fill=(150, 20, 20), font=F(12))
    return label(im, title, size=15)

def steps(vals, ds=1.0, s0=0.0):
    out = []
    for i, v in enumerate(vals):
        out += [(s0+i*ds, v), (s0+(i+1)*ds, v)]
    return out
L = max(len(p5), len(p3), 90)
newpts = []
for s, t in newp:
    if t is not None: newpts.append((s+2, t))
newstep = []
for i, (s, t) in enumerate(newpts):
    newstep += [(s-0.5, t), (s+0.5, t)]
oldstep = steps(oldp, 1.0, 2+0.0)
lowv = min(t for _, t in newpts); lows = [s for s, t in newpts if t == lowv]
DJ = json.loads((QA/'04-1C_검사.json').read_text(encoding='utf8')) if (QA/'04-1C_검사.json').exists() else {}
pan = [side_panel([(oldstep, (165, 165, 165), 3), (newstep, (200, 40, 30), 3)],
                  f'새 C 다리(빨강, 땅 위 2칸 포함 {len(newpts)}점) · 옛 C 다리(회색 직선 39칸) — 가로 1칸=5px, 세로 1칸=10px(세로 2배 과장)', L,
                  notes=[((lows[0]+lows[-1])/2, lowv, f'가장 낮은 점 Y{lowv:g}'), (2, newpts[0][1], f'서끝 Y{newpts[0][1]:g}'), (newpts[-1][0], newpts[-1][1], f'동끝 Y{newpts[-1][1]:g}')]),
       side_panel([(steps(p5), (60, 90, 170), 3)], f'다리 5(북쪽 토막 → 쉼터 → 남쪽 토막, {len(p5)}칸) — 같은 축척', L),
       side_panel([(steps(p3), (40, 140, 80), 3)], f'다리 3(중앙 → SE, 쉼터 포함 {len(p3)}칸) — 같은 축척', L)]
grid(pan, 1).save(PV/'04-1C_옆모습_비교.png'); log('옆모습')

# ---------------------------------------------------------------- 평면
x0, z0 = bx[0], bx[1]
tv = topview(VC, (bx[0], bx[4], bx[1]), 6)
dr = ImageDraw.Draw(tv)
def T(x, z): return ((x-x0)*6, (z-z0)*6)
# 옛 다리 자리
dr.rectangle([T(4687, 1932), T(4726, 1939)], outline=(230, 230, 230), width=2)
dr.text(T(4690, 1940), '옛 C 다리 자리(되돌림)', fill=(255, 255, 255), font=F(14))
pts = [T(x+0.0, z+0.0) for s, x, z in cl if 0 <= s <= M['N']]
dr.line(pts, fill=(255, 60, 40), width=2)
for (x, z), t in ((M['P0'], '서착지'), (M['P1'], '동착지')):
    c = T(x, z); dr.ellipse([c[0]-7, c[1]-7, c[0]+7, c[1]+7], outline=(255, 255, 0), width=3); dr.text((c[0]+9, c[1]-20), f'{t} ({x:.0f},{z:.0f})', fill=(255, 255, 0), font=F(15))
for s in range(0, int(M['N'])+1, 20):
    i = int(np.argmin(np.abs(cl[:, 0]-s))); c = T(cl[i, 1], cl[i, 2])
    dr.text((c[0]+6, c[1]+6), f'{s}', fill=(255, 255, 255), font=F(13))
D = json.loads((QA/'04-1C_설계.json').read_text(encoding='utf8'))
label(tv, f"C 다리 위에서: 길이 {D['평면']['길이']}칸, 최소 반지름 {D['평면']['최소반지름_중심선']}(안쪽 끝 {D['평면']['최소반지름_안쪽끝']}), 회전 {D['평면']['총회전각']}° — 숫자=다리 따라 칸").save(PV/'04-1C_평면.png'); log('평면')

# ---------------------------------------------------------------- 눈높이
BB = (4600, 1830, 4800, 2010, 150, 262)
VB = load_box(*BB, src=REGION)
def eye(cam, look, title, sub=None, fov=78):
    return label(render(VB, (BB[0], BB[4], BB[2-1+0] if False else BB[1]), cam, look, W=660, H=390, fov=fov, maxd=200, step=0.3), title, sub)
def clpt(s):
    i = int(np.argmin(np.abs(cl[:, 0]-s))); return cl[i, 1], cl[i, 2]
def topat(s):
    x, z = clpt(s); return deck_top_at(VC, bx[4], int(math.floor(x)), int(math.floor(z)), bx[0], bx[1])
N = M['N']
low_s = (lows[0]+lows[-1])/2-2
xl, zl = clpt(low_s)
xw, zw = clpt(-5); xe, ze = clpt(N+1.5)
SIDE = json.loads((ED/'04-1C_다리_meta.json').read_text(encoding='utf8')).get('side', [4684.5, 220, 1931.5])
ims = [eye((xw, M['Tw']+3.0, zw), (clpt(N*0.45)[0], topat(N*0.45)+1.5, clpt(N*0.45)[1]), '① 서끝(고원①) 땅 위에서 다리를 바라봄', f'눈 ({xw:.0f}, {M["Tw"]+3:.0f}, {zw:.0f}) 눈높이보다 1.4칸 위(울타리 가림 피함)', fov=72),
       eye((xl, topat(low_s)+3.0, zl), (clpt(N)[0], M['Te']+1, clpt(N)[1]), '② 가장 낮은 점에서 동끝 쪽(오르막 곡선)', f'눈 ({xl:.0f}, {topat(low_s)+3:.1f}, {zl:.0f}) 눈높이보다 1.4칸 위', fov=72),
       eye((xe, M['Te']+1.62, ze), (clpt(N*0.3)[0], topat(N*0.3), clpt(N*0.3)[1]), '③ 동끝(중앙 고원)에서 내려다봄', f'눈 ({xe:.0f}, {M["Te"]+1.6:.0f}, {ze:.0f})', fov=72),
       eye((4734.5, 243.6, 1898.5), (clpt(N*0.4)[0], 220, clpt(N*0.4)[1]), '④ 옆(중앙 고원 서쪽 가장자리, /tp 4)에서 본 곡선', '눈 (4734, 244, 1898)', fov=80),
       eye((4700, 250, 1965), (clpt(N*0.5)[0], 224, clpt(N*0.5)[1]), '⑤ 남쪽 공중에서 본 전체(그림용, 설 수 없음)', '눈 (4700, 250, 1965)', fov=80)]
grid(ims, 2).save(PV/'04-1C_눈높이.png'); log('눈높이')
