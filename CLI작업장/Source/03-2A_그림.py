"""03-2A 그림(읽기만): Preview/03-2A_W마스크_전체.png, 03-2A_현재비율_W*.png, 03-2A_근접_01–10_*.png"""
from pathlib import Path
import json, numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'
d = np.load(ED/'03-2A_판독.npz'); g = d['g'].astype(np.float32); fl = d['fl']; top = d['top']
M = np.load(ED/'03-2A_측정.npz'); p = M['p'].astype(np.float32); zone = M['zone']; fcls = M['fcls']; vcov = M['vcov']; own = M['own']; pair = M['pair']
D = np.load(ED/'03-2A_진단.npz'); jmap = D['jmap']; smap = D['smap']; wmap = D['wmap']; lines = D['lines']; core = D['core31']; chg9 = D['chg9']
T = np.load(ED/'03-2A_나무.npz'); TC = np.load(ED/'03-2A_나무분류.npz')
S = np.load(ED/'03-2A_설계.npz'); newc = S['newcls']; chg = S['chg']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
MEAS = json.loads((QA/'03-2A_측정.json').read_text(encoding='utf8'))
water = fl > g
try: FONT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 18); FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 14); FB = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 22)
except Exception: FONT = FS = FB = ImageFont.load_default()
def shade(h):
    gz, gx = np.gradient(h)
    return np.clip(0.85-0.06*gx-0.08*gz, 0.45, 1.25)
WCOL = {1: (230, 120, 60), 2: (200, 90, 150), 3: (120, 170, 230), 4: (150, 200, 90), 5: (60, 190, 190), 6: (230, 200, 70), 7: (90, 150, 90), 8: (210, 150, 90), 9: (80, 130, 200), 10: (100, 110, 170), 11: (175, 175, 175)}
RN = {1: '화산', 2: '엘프', 3: '황혼', 4: '툰드라', 5: '바람', 6: '로비', 7: '사막', 12: '쌍둥이산·늪', 20: '섬', 21: '섬', 22: '섬', 23: '섬'}
# ---------- 1. 전체 W 마스크 ----------
s = 4
h4 = g[::s, ::s]; sh = shade(h4)
rgb = np.full(h4.shape+(3,), 0, np.float32)
base = np.clip((h4-40)/200, 0, 1)
rgb[:] = (np.stack([90+120*base, 100+110*base, 90+110*base], -1))
w4 = wz[::s, ::s]; o4 = own[::s, ::s]; wat = water[::s, ::s]
for w, c in WCOL.items():
    m = w4 == w; rgb[m] = rgb[m]*0.35+np.array(c)*0.65
rgb[o4 > 0] = rgb[o4 > 0]*0.55+np.array([245, 245, 240])*0.45
rgb *= sh[..., None]
rgb[wat] = [45, 85, 150]
un = (~wat) & (o4 == 0) & (w4 == 0)
rgb[ndi.binary_dilation(un, iterations=1)] = [255, 0, 0]
edge = (o4 != np.roll(o4, 1, 0)) | (o4 != np.roll(o4, 1, 1))
rgb[edge & ((o4 > 0) | (np.roll(o4, 1, 0) > 0))] = [20, 20, 20]
im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); dr = ImageDraw.Draw(im)
for w in range(1, 12):
    zz, xx = np.nonzero(w4 == w)
    if len(zz) == 0: continue
    lab, n = ndi.label(w4 == w); sz = np.bincount(lab.ravel())[1:]; k = np.argmax(sz)+1
    cz, cx = ndi.center_of_mass(lab == k)
    dr.text((cx-12, cz-10), f'W{w}', fill=(0, 0, 0), font=FB, stroke_width=3, stroke_fill=(255, 255, 255))
for r, nm in RN.items():
    m = o4 == r
    if m.sum() < 500 or r >= 21: continue
    cz, cx = ndi.center_of_mass(m)
    dr.text((cx-20, cz-10), nm if r < 20 else '네 섬', fill=(30, 30, 30), font=FONT, stroke_width=2, stroke_fill=(255, 255, 255))
dr.rectangle((0, 0, 1500, 64), fill=(255, 255, 255))
dr.text((10, 4), '03-2A 접경 W1–W11 마스크 (1단계 npz, W07 실측 위에 표시) · 1px = 4블록 · 북쪽 위', fill=(0, 0, 0), font=FONT)
dr.text((10, 32), '흰 덧칠 = 지역 본체(owner, 섬은 W07 실제 위치로 보정) · 검은 선 = 지역 경계 · 빨강 = 미지정 육지 · 파랑 = 물', fill=(0, 0, 0), font=FS)
im.save(PV/'03-2A_W마스크_전체.png')
# ---------- 2. W별 현재 비율 지도 ----------
FC = {1: (95, 160, 70), 2: (185, 150, 95), 3: (140, 135, 140)}
FCOL = {1: {1: (90, 160, 60), 2: (190, 175, 150), 3: (70, 65, 75)}, 2: {1: (200, 120, 50), 2: (140, 110, 80), 3: (235, 240, 250)}, 3: {1: (245, 248, 255), 2: (130, 130, 135), 3: (100, 170, 70)},
        4: {1: (100, 175, 70), 2: (170, 140, 100), 3: (120, 120, 125)}, 6: {1: (100, 170, 70), 2: (190, 100, 70), 3: (230, 210, 150)}, 7: {1: (70, 140, 60), 2: (120, 140, 80), 3: (90, 70, 60)},
        8: {1: (100, 170, 70), 2: (130, 125, 120), 3: (215, 150, 90)}, 5: {1: (100, 170, 70), 2: (190, 185, 160), 3: (120, 120, 125)}}
TCOL = {1: (255, 255, 0), 2: (255, 255, 255), 3: (255, 40, 40)}
def wpanel(w, cls_map, title, path_out, show_trees=True, chgmask=None):
    zz, xx = np.nonzero(wz == w)
    x0, x1, z0, z1 = xx.min()-20, xx.max()+20, zz.min()-20, zz.max()+20
    x0 = max(0, x0); z0 = max(0, z0); x1 = min(5999, x1); z1 = min(5999, z1)
    sc = max(1, int(np.ceil(max(x1-x0, z1-z0)/1100)))
    sub = np.s_[z0:z1:sc, x0:x1:sc]
    h = g[sub]; shd = shade(h)
    m = wz[sub] == w
    rgb = np.stack([h*0+200]*3, -1).astype(np.float32)*0.6
    c = cls_map[sub]
    for k, col in FCOL[w].items(): rgb[m & (c == k)] = col
    rgb[m & (c == 0)] = (60, 60, 60)
    rgb[~m] = rgb[~m]*0.5+60
    rgb *= shd[..., None]; rgb[water[sub]] = (45, 85, 150)
    zm = zone[sub]
    e = ((zm != np.roll(zm, 1, 0)) | (zm != np.roll(zm, 1, 1))) & m
    rgb[e] = (0, 0, 0)
    if chgmask is not None:
        cm = chgmask[sub] & m
        rgb[cm] = rgb[cm]*0.6+np.array([255, 0, 255])*0.4
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); dr = ImageDraw.Draw(im)
    if show_trees and f'w{w}' in TC.files:
        tv = TC[f'w{w}']; tx, tz = T['x'], T['z']
        sel = (wz[tz, tx] == w)
        for x_, z_, k in zip(tx[sel], tz[sel], tv[sel]):
            if k == 0: continue
            px, pz = (x_-x0)//sc, (z_-z0)//sc
            dr.ellipse((px-2, pz-2, px+2, pz+2), fill=TCOL[int(k)], outline=(0, 0, 0))
    W_, H_ = im.size
    canvas = Image.new('RGB', (max(W_, 1250), H_+150), (255, 255, 255)); canvas.paste(im, (0, 150)); dr = ImageDraw.Draw(canvas)
    dr.text((10, 4), title, fill=(0, 0, 0), font=FB)
    return canvas, dr, sc, (x0, z0)
for w in (1, 2, 3, 4, 6, 7, 8):
    r = MEAS[str(w)]
    canvas, dr, sc, _ = wpanel(w, fcls, f"W{w} {r['이름']} — 현재 바닥(색)·나무(점)  [{r['A']} 쪽 = 예고대 → {r['B']} 쪽 = 진입대]", None)
    y = 36
    dr.text((10, y), f"바닥: {FCOL[w] and ''}", fill=(0, 0, 0), font=FS)
    xx_ = 60
    for k, nm in zip((1, 2, 3), r['바닥요소']):
        dr.rectangle((xx_, y+2, xx_+16, y+16), fill=FCOL[w][k], outline=(0, 0, 0)); dr.text((xx_+20, y), nm, fill=(0, 0, 0), font=FS); xx_ += 30+len(nm)*14
    if r['식생방식'] == '나무 그루':
        xx_ += 20; dr.text((xx_, y), '나무:', fill=(0, 0, 0), font=FS); xx_ += 40
        for k, nm in zip((1, 2, 3), r['식생요소']):
            dr.ellipse((xx_, y+3, xx_+12, y+15), fill=TCOL[k], outline=(0, 0, 0)); dr.text((xx_+16, y), nm, fill=(0, 0, 0), font=FS); xx_ += 26+len(nm)*14
    y += 26
    for zn, v in r['구간'].items():
        fb = '·'.join(f'{a:.0f}' for a in v['바닥']); ft = '·'.join(str(a) for a in v['바닥목표'])
        vb = '·'.join(f'{a:.0f}' for a in v['식생']); vt = '·'.join(str(a) for a in v['식생목표'])
        bad = any(abs(x) > 8 for x in v['바닥차']+v['식생차'])
        dr.text((10, y), f"{zn}: 바닥 {fb} (목표 {ft})   식생 {vb} (목표 {vt}, 분모 {v['식생분모']})  {'← 목표 ±8%p 밖' if bad else ''}", fill=(180, 0, 0) if bad else (0, 0, 0), font=FS); y += 22
    dr.text((10, y), f"검은 선 = 구간 경계(p 0.3 / 0.7) · 축척 1px = {sc}블록 · 북쪽 위 · 회색 = 길·구조물(분모 제외)", fill=(60, 60, 60), font=FS)
    canvas.save(PV/f'03-2A_현재비율_W{w}.png')
# W5 노드
canvas, dr, sc, _ = wpanel(5, fcls, 'W5 로비·바람·툰드라 교차(노드) — 현재 바닥 (잔디 / 자갈 하안 / 암반)', None, show_trees=False)
v = MEAS['5']['구간']
dr.text((10, 40), ' · '.join(f"{k}: {'·'.join(f'{a:.0f}' for a in vv['바닥'])}" for k, vv in v.items())+'  (노드 중심 목표 35·30·35) — 03-3(발원 호수·하천)과 함께 처리 제안', fill=(180, 0, 0), font=FS)
canvas.save(PV/'03-2A_현재비율_W5.png')
# ---------- 3. 접경 10곳 근접 ----------
def auto_center(mask_w, extra=None):
    j = np.zeros((6000//64, 6000//64)); jj = jmap.astype(float)
    mw = mask_w[:6000//64*64, :6000//64*64].reshape(6000//64, 64, 6000//64, 64).mean((1, 3)) > 0.3
    sc_ = ndi.uniform_filter(jj*mw, 9)+0.02*ndi.uniform_filter(mw.astype(float), 9)
    if extra is not None: sc_ += extra
    z_, x_ = np.unravel_index(np.argmax(sc_), sc_.shape)
    return int(x_*64+32), int(z_*64+32)
INV = {'화산': 1, '엘프': 2, '황혼': 3, '툰드라': 4, '바람': 5, '로비': 6, '사막': 7}
CL = [('01', 'W1_화산엘프', wz == 1, None), ('02', 'W2_황혼툰드라', wz == 2, None), ('03', 'W3_툰드라남동_관문계단', None, (4662, 1296)), ('04', 'W4_로비엘프', wz == 4, None),
      ('05', 'W6_로비사막', wz == 6, None), ('06', 'W7_엘프늪', wz == 7, None), ('07', 'W8_바람사막', wz == 8, None), ('08', 'W11_화산황혼', pair == 103, None),
      ('09', 'W11_황혼로비', pair == 306, None), ('10', 'W11_설산남쪽_툰드라동쪽캔버스선', None, (4826, 1300))]
HALF = 320
info = []
for no, nm, mk, cen in CL:
    if cen is None: cen = auto_center(mk)
    cx, cz = cen
    x0, z0 = max(0, cx-HALF), max(0, cz-HALF); x1, z1 = min(6000, x0+2*HALF), min(6000, z0+2*HALF)
    sub = np.s_[z0:z1, x0:x1]
    h = g[sub]; shd = shade(h)
    w_here = np.bincount(wz[sub].ravel(), minlength=12); w_main = int(np.argmax(w_here[1:])+1)
    cm = FCOL.get(w_main, FCOL[5])
    rgb = np.full(h.shape+(3,), 150, np.float32)
    c = fcls[sub]
    for k, col in cm.items(): rgb[c == k] = col
    mwz = wz[sub] > 0
    rgb[~mwz] = rgb[~mwz]*0.5+np.array([235, 235, 230])*0.5
    rgb *= shd[..., None]; rgb[water[sub]] = (45, 85, 150)
    rgb[core[sub]] = rgb[core[sub]]*0.6+np.array([150, 220, 255])*0.4
    zm = zone[sub]; e = ((zm != np.roll(zm, 1, 0)) | (zm != np.roll(zm, 1, 1))) & mwz
    rgb[e] = (0, 0, 0)
    li = np.repeat(np.repeat(lines[z0 - z0 % 4:z1:4, x0 - x0 % 4:x1:4], 4, 0), 4, 1)[z0 % 4:z0 % 4+h.shape[0], x0 % 4:x0 % 4+h.shape[1]] if False else lines[sub]
    for bit, col in ((1, (255, 255, 255)), (2, (0, 255, 255)), (4, (255, 150, 0))):
        mm = ndi.binary_dilation((li & bit) > 0, iterations=2); rgb[mm] = col
    rgb[ndi.binary_dilation(smap[sub], iterations=1)] = (255, 0, 255)
    rgb[ndi.binary_dilation(wmap[sub], iterations=1)] = (255, 230, 0)
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); dr = ImageDraw.Draw(im)
    tx, tz = T['x'], T['z']
    sel = (tx >= x0) & (tx < x1) & (tz >= z0) & (tz < z1)
    tvm = TC[f'w{w_main}'] if f'w{w_main}' in TC.files else None
    for i in np.nonzero(sel)[0]:
        k = int(tvm[i]) if tvm is not None else 0
        px, pz = tx[i]-x0, tz[i]-z0
        dr.ellipse((px-2, pz-2, px+2, pz+2), fill=TCOL.get(k, (40, 40, 40)), outline=(0, 0, 0))
    # 급변 표본 칸
    for jz in range(z0//64, (z1-1)//64+1):
        for jx in range(x0//64, (x1-1)//64+1):
            if jz < jmap.shape[0] and jx < jmap.shape[1] and jmap[jz, jx]:
                dr.rectangle((jx*64-x0, jz*64-z0, jx*64-x0+63, jz*64-z0+63), outline=(255, 0, 0), width=2)
    nj = int(jmap[z0//64:(z1-1)//64+1, x0//64:(x1-1)//64+1].sum())
    canvas = Image.new('RGB', (2*HALF+420, 2*HALF+40), (255, 255, 255)); canvas.paste(im, (0, 40)); dr = ImageDraw.Draw(canvas)
    dr.text((8, 8), f'{no} {nm.replace("_", " ")} · 중심 ({cx}, {cz}) · 640×640블록, 1px=1블록, 북쪽 위', fill=(0, 0, 0), font=FONT)
    bz = MEAS[str(w_main)]["바닥요소"] if str(w_main) in MEAS and "바닥요소" in MEAS[str(w_main)] else ('W 기본색',)
    leg = [f'주 W = W{w_main}', f'빨간 칸: 64×64 급변(15%p 초과) {nj}칸', '분홍: 바닥 직선 경계(24칸+)', '노랑: 지형 직선 단(16칸+)', '하늘색 덧칠: 설산 핵심·보존',
           '흰 선: 바닥 전환선(50%)', '청록 선: 바이옴 전환선', '주황 선: 식생 전환선', '검정 선: 구간 경계 p0.3/0.7', '점: 나무 (노랑=A쪽, 흰=중간, 빨강=B쪽)',
           '바닥 색(첫째→셋째):'] + [f'  {k}' for k in bz] + ['연한 회색: W 밖(지역 본체·W11)']
    for i, t in enumerate(leg): dr.text((2*HALF+12, 50+i*24), t, fill=(0, 0, 0), font=FS)
    canvas.save(PV/f'03-2A_근접_{no}_{nm}.png')
    info.append(dict(번호=no, 이름=nm, 중심=[cx, cz], 주W=w_main, 급변칸=nj))
(QA/'03-2A_근접목록.json').write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding='utf8')
# ---------- 4. 설계 미리보기(바꿀 열) ----------
for w in (1, 3, 6):
    r = MEAS[str(w)]
    canvas, dr, sc, _ = wpanel(w, newc, f"W{w} {r['이름']} — 설계 후 바닥(시뮬레이션) · 분홍 덧칠 = 바뀌는 열", None, show_trees=False, chgmask=chg)
    canvas.save(PV/f'03-2A_설계미리보기_W{w}.png')
print(json.dumps(info, ensure_ascii=False))
