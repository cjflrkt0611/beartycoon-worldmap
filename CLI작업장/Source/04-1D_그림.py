"""04-1D 그림(저장된 작업장 월드를 다시 읽어 실제 블록으로). Preview/04-1D_*.png
- 옆모습: 새 C 다리 · 다리 5 · 다리 3 같은 축척, 04-1C 활 모양 다리 옆모습 회색 겹침
- 평면: 새 다리(위에서, 직선), 없앤 두 다리 자리(04-1B 직선·04-1C 활 모양)
- 눈높이 3장(서끝, 가장 낮은 점, 옆에서 곡선) + 남쪽 공중 전체 1장
r.9.3·r.10.3·r.10.4 만 읽는다(0018 리전 읽지 않음). 실행: python -I Source/04-1D_그림.py"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
import b41_vol
from b41_render import render, label, grid, topview, F
ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'
SKIP = {'r.1.4.mca', 'r.2.4.mca', 'r.3.4.mca', 'r.3.5.mca', 'r.7.2.mca', 'r.7.3.mca', 'r.8.3.mca', 'r.9.5.mca', 'r.10.5.mca'}
_raw0 = b41_vol.raw_of
def _guard(d, rn):
    if rn in SKIP: raise SystemExit(f'금지 리전 {rn} 읽기 시도 — 중단')
    return _raw0(d, rn)
b41_vol.raw_of = _guard
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
M = json.loads((ED/'04-1D_다리_meta.json').read_text(encoding='utf8'))
MC = json.loads((ED/'04-1C_다리_meta.json').read_text(encoding='utf8'))
DJ = json.loads((QA/'04-1D_검사.json').read_text(encoding='utf8'))
CJ = json.loads((QA/'04-1C_검사.json').read_text(encoding='utf8'))
ZC, XA, XB, N, EXT = M['ZC'], M['XA'], M['XB'], M['N'], M['EXT']

def deck_top_at(V, y0, x, z, x0, z0):
    col = V[:, z-z0, x-x0]
    for y in range(V.shape[0]-1, -1, -1):
        n = REG.names[col[y]]
        if n in ('spruce_planks', 'spruce_slab', 'spruce_stairs'):
            return y+y0+(0.5 if n == 'spruce_slab' else 1.0)
    return None
def prof_line(x0, z0, x1, z1, y0, y1, axis, at):
    V = b41_vol.load_box(x0, z0, x1, z1, y0, y1, src=REGION, fallback=None)
    out = []
    rng = range(z0, z1) if axis == 'z' else range(x0, x1)
    for k in rng:
        best = None
        for a in at:
            t = deck_top_at(V, y0, a if axis == 'z' else k, k if axis == 'z' else a, x0, z0)
            if t is not None: best = t if best is None else max(best, t)
        if best is not None: out.append(best)
    return out
# ---------------------------------------------------------------- 옆모습
p5 = prof_line(4626, 1590, 4642, 1890, 190, 252, 'z', [4636, 4631])
p3 = prof_line(5270, 1900, 5286, 2110, 190, 252, 'z', [5278])
bx = json.loads((QA/'04-1D_설계.json').read_text(encoding='utf8'))['상자']
VC = b41_vol.load_box(*bx, src=REGION, fallback=None)
newp = [(x-(XA-EXT), deck_top_at(VC, bx[4], x, ZC, bx[0], bx[1])) for x in range(XA-EXT, XB+EXT)]   # s'=0 이 땅 위 첫 칸
bowp = [(s+2, t) for s, x, z, t in CJ['옆모습']['칸별윗면']]    # 04-1C 활 모양(가운데로 걷는 칸, 같은 기준 s+2)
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
    for i, v in enumerate(vals): out += [(s0+i*ds, v), (s0+(i+1)*ds, v)]
    return out
def stepify(pts):
    out = []
    for s, t in pts: out += [(s, t), (s+1, t)]
    return out
L = max(len(p5), len(p3), 115)
lowv = min(t for _, t in newp); lows = [s for s, t in newp if t == lowv]
OM = DJ['옆모습']
pan = [side_panel([(stepify(bowp), (175, 175, 175), 3), (stepify(newp), (200, 40, 30), 3)],
                  f'새 C 다리(빨강, 동서 직선 {N}칸 + 땅 위 양 끝 {EXT}칸) · 없앤 04-1C 활 모양(회색, 가운데 칸 {len(bowp)}개) — 가로 1칸=5px, 세로 1칸=10px(세로 2배 과장)', L,
                  notes=[((lows[0]+lows[-1]+1)/2, lowv, f'가장 낮은 점 Y{lowv:g} (길이 {OM["가장낮은점"]["가운데비율"]*100:.0f}%)'), (EXT, newp[EXT][1], f'서끝 Y{newp[EXT][1]:g}'),
                         (EXT+N, newp[EXT+N-1][1], f'동끝 Y{newp[EXT+N-1][1]:g}')]),
       side_panel([(steps(p5), (60, 90, 170), 3)], f'다리 5(북쪽 토막 → 쉼터 → 남쪽 토막, {len(p5)}칸) — 같은 축척', L),
       side_panel([(steps(p3), (40, 140, 80), 3)], f'다리 3(중앙 → SE, 쉼터 포함 {len(p3)}칸) — 같은 축척', L)]
grid(pan, 1).save(PV/'04-1D_옆모습_비교.png'); log('옆모습')
# ---------------------------------------------------------------- 평면
x0, z0 = bx[0], bx[1]
K = 6
tv = topview(VC, (bx[0], bx[4], bx[1]), K)
dr = ImageDraw.Draw(tv)
def T(x, z): return ((x-x0)*K, (z-z0)*K)
dr.rectangle([T(4683, 1932), T(4730, 1939)], outline=(235, 235, 235), width=2)
dr.text(T(4686, 1940), '없앤 04-1B 직선 C 다리 자리(되돌림)', fill=(255, 255, 255), font=F(14))
cl = np.array(MC['cl'])
pts = [T(x, z) for s, x, z in cl if 0 <= s <= MC['N']]
for i in range(0, len(pts)-1, 2): dr.line([pts[i], pts[i+1]], fill=(200, 200, 200), width=2)
dr.text((pts[len(pts)//2][0]+10, pts[len(pts)//2][1]), '없앤 04-1C 활 모양 자리(점선)', fill=(230, 230, 230), font=F(14))
dr.rectangle([T(XA-EXT, ZC-3), T(XB+EXT, ZC+4)], outline=(255, 210, 0), width=2)
dr.line([T(XA-EXT, ZC+0.5), T(XB+EXT, ZC+0.5)], fill=(255, 60, 40), width=2)
for x in range(XA, XB+1, 10):
    dr.line([T(x, ZC+0.5-0.6), T(x, ZC+0.5+0.6)], fill=(255, 255, 255), width=2); dr.text((T(x, ZC+4.5)[0]-6, T(x, ZC+4.5)[1]), f'{x-XA}', fill=(255, 255, 255), font=F(12))
for (x, t) in ((XA, '서착지'), (XB, '동착지')):
    c = T(x, ZC+0.5); dr.ellipse([c[0]-7, c[1]-7, c[0]+7, c[1]+7], outline=(255, 255, 0), width=3); dr.text((c[0]-40, c[1]-34), f'{t} ({x},{ZC})', fill=(255, 255, 0), font=F(15))
PJ = DJ['평면']
label(tv, f"C 다리 위에서: 동서 축 직선 {N}칸(땅 위 포함 {N+2*EXT}), 상판 Z{ZC-3}–{ZC+3}, 중심선 벗어난 칸 {PJ['중심선에서벗어난칸']}, 띠 밖 새 가문비 칸 {PJ['띠밖새가문비칸']} — 숫자=서착지부터 칸").save(PV/'04-1D_평면.png'); log('평면')
# ---------------------------------------------------------------- 눈높이 3 + 공중 1
BB = (4610, 1830, 4800, 2010, 150, 262)
VB = b41_vol.load_box(*BB, src=REGION, fallback=None)
def eye(cam, look, title, sub=None, fov=78):
    return label(render(VB, (BB[0], BB[4], BB[1]), cam, look, W=660, H=390, fov=fov, maxd=200, step=0.3), title, sub)
def topat(x): return deck_top_at(VC, bx[4], int(x), ZC, bx[0], bx[1])
lo_x = XA+int(round((lows[0]+lows[-1])/2))-EXT
TP = DJ['tp']; side = TP['옆에서 곡선 보기']
ims = [eye((XA-EXT-4.5, M['Tw']+3.0, ZC+0.5), (XA+N*0.5, topat(XA+N*0.5)+1.0, ZC+0.5), '① 서끝(고원①) 땅 위에서 다리를 바라봄(동쪽)', f'눈 ({XA-EXT-5}, {M["Tw"]+3:.0f}, {ZC}) 눈높이보다 1.4칸 위(울타리 가림 피함)', fov=72),
       eye((lo_x+0.5, topat(lo_x)+3.0, ZC+0.5), (XB, M['Te']+1, ZC+0.5), '② 가장 낮은 점에서 동끝 쪽(오르막 곡선)', f'눈 ({lo_x}, {topat(lo_x)+3:.1f}, {ZC}) 눈높이보다 1.4칸 위', fov=72),
       eye((side[0]+0.5, side[1]+1.62, side[2]+0.5), (XA+N*0.45, 225, ZC+0.5), '③ 옆(중앙 고원 서쪽 가장자리, /tp 4)에서 북서쪽으로 본 처진 곡선', f'눈 ({side[0]}, {side[1]+1.6:.0f}, {side[2]}) 눈높이', fov=70),
       eye((XA+N*0.5, 252, 1962), (XA+N*0.5, 222, ZC+0.5), '④ 남쪽 공중에서 본 전체(그림용, 설 수 없음)', f'눈 ({XA+N*0.5:.0f}, 252, 1962)', fov=80)]
grid(ims, 2).save(PV/'04-1D_눈높이.png'); log('눈높이')
