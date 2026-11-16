"""06-6 조사(읽기만): 툰드라·바람·로비 전체를 06-0 규칙 6 검사 + 절벽·사면 지표로 훑어 목록(자리·길이·종류)을 만든다.
범위: 지역 안 땅에서 KEEP(구조물·길·물가·03-1 정상·경로·고원 몸체 등)을 뺀 곳. 고원 몸체 면은 따로(몸체 둘레 띠).
출력: QA/06-6_조사.json, Preview/06-6_조사_<지역>_음영.png, _경사.png(목록 표시)
인자: 전(기본) | 후 → 후 판독으로 같은 목록을 다시 셈(QA/06-6_조사_후.json)
실행: python -I Source/06-6_조사.py [전|후]"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b61 import straight_cliffs, stamp_edges
from b66 import region_metrics, step_periodicity, break_lines, rim_flat, cliff_mask, face_curvature, terrace_ratio
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
X0, Z0 = 2048, 0
tag = sys.argv[1] if len(sys.argv) > 1 else '전'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/f'06-6_{tag}판독.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
water = (fl > g) & ~A['flv']; land = ~water & (g > -64)
F = np.load(ED/'06-6_고정잠금.npz'); KEEP = F['KEEP']; REG = F['REGION']; BODY = F['BODY']
gs = np.where(land, g, np.minimum(g, 62))
NAMES = {1: '툰드라', 2: '바람', 3: '로비'}
OUT = dict(태그=tag, 지역={})
def hill(h):
    hs = nd.gaussian_filter(h.astype(np.float64), 0.7); gz, gx = np.gradient(hs)
    L = np.clip(0.55+(-gx*0.7-gz*0.7)/np.sqrt(1+gx*gx+gz*gz)*0.9, 0, 1)
    t = np.clip((h-40)/210, 0, 1)
    base = np.stack([60+150*t, 110+110*t, 60+160*t], -1)
    return np.clip(base*L[..., None]*1.25, 0, 255).astype(np.uint8)
from PIL import Image, ImageDraw
for k, nm in NAMES.items():
    m = REG == k
    zz, xx = np.nonzero(m)
    za, zb, xa, xb = zz.min(), zz.max()+1, xx.min(), xx.max()+1
    sl = (slice(za, zb), slice(xa, xb))
    h = gs[sl]; sel = m[sl] & land[sl] & ~KEEP[sl]
    ox, oz = xa+X0, za+Z0
    met = region_metrics(h, sel, ox, oz)
    cl16 = straight_cliffs(h, sel, 4, 16, X0=ox, Z0=oz)
    tiles, sp, sp4 = step_periodicity(h, sel, X0=ox, Z0=oz)
    bl, brm = break_lines(h, sel, 24, ox, oz)
    rf = rim_flat(h, sel, 16, ox, oz)
    # 같은 높이 띠 타일(128)
    hh = h.astype(np.float64); mx = nd.maximum_filter(hh, 5); mn = nd.minimum_filter(hh, 5)
    s8 = np.hypot(*np.gradient(nd.gaussian_filter(hh, 8))); so = (s8 >= 0.25) & sel; tt = (mx == mn) & so
    ter = []
    for tz in range(0, h.shape[0], 128):
        for tx in range(0, h.shape[1], 128):
            o = so[tz:tz+128, tx:tx+128].sum()
            if o < 1500: continue
            r = tt[tz:tz+128, tx:tx+128].sum()/o
            if r >= 0.15: ter.append(dict(자리=[int(tx+64+ox), int(tz+64+oz)], 띠비율=round(float(r), 3)))
    # 매끈한 절벽 면(절벽 덩어리 300칸↑, 곡률·방향분산 낮음)
    cm = cliff_mask(h) & sel
    lab, n = nd.label(nd.binary_closing(cm, iterations=1)); szs = np.bincount(lab.ravel()); szs[0] = 0
    faces = []
    for i in np.nonzero(szs >= 300)[0]:
        sub = lab == i
        zs_, xs_ = np.nonzero(sub)
        bb = (slice(max(0, zs_.min()-3), zs_.max()+4), slice(max(0, xs_.min()-3), xs_.max()+4))
        fc = face_curvature(h[bb], sub[bb])
        hr = int(h[bb][sub[bb]].max()-h[bb][sub[bb]].min())
        faces.append(dict(자리=[int(xs_.mean()+ox), int(zs_.mean()+oz)], 칸=int(szs[i]), 높이차=hr, 곡률=fc['곡률'], 방향분산=fc['방향분산']))
    faces.sort(key=lambda d: d['곡률'])
    smooth_faces = [f for f in faces if f['곡률'] < 0.12 and f['높이차'] >= 8]
    from b61 import find_cones, cone_metrics, mirror_score
    cs = [cone_metrics(h, x, z, R=110) for (x, z) in find_cones(h, sel, win=81, prom=18, R=110)]
    met['원뿔_엄격'] = sum(1 for c in cs if c['방사대칭지수'] >= 0.9 and c['방향경사_변동계수'] <= 0.25 and c['높이'] >= 8)
    mir = 0
    for z_ in range(0, h.shape[0]-128, 64):
        for x_ in range(0, h.shape[1]-128, 64):
            if sel[z_:z_+128, x_:x_+128].mean() < 0.6: continue
            hh_ = h[z_:z_+128, x_:x_+128]
            if hh_.max()-hh_.min() < 20: continue
            if max(mirror_score(hh_)) >= 0.85: mir += 1
    met['거울창'] = mir
    OUT['지역'][nm] = dict(범위=[int(ox), int(oz), int(xb+X0), int(zb+Z0)], 편집가능칸=int(sel.sum()), 지표=met,
                         목록=dict(곧은절벽16=[dict(길이=a, 종류=b, 자리=c) for a, b, c in cl16[:200]],
                                  같은높이윗선16=[dict(길이=a, 종류=b, 자리=c) for a, b, c in rf[:200]],
                                  꺾임선24=[dict(길이=a, 종류=b, 자리=c) for a, b, c in bl[:200]],
                                  계단띠타일=sorted(ter, key=lambda d: -d['띠비율'])[:200],
                                  단주기타일_04이상=[dict(자리=[a, b], 점수=c, 평균경사=d) for a, b, c, d in tiles if c >= 0.4][:300],
                                  매끈한절벽면=smooth_faces[:150], 절벽덩어리수=len(faces)),
                         목록수=dict(곧은절벽16=len(cl16), 같은높이윗선16=len(rf), 꺾임선24=len(bl), 계단띠타일=len(ter),
                                   단주기타일_04이상=sum(1 for t in tiles if t[2] >= 0.4), 단주기타일_전체=len(tiles), 매끈한절벽면=len(smooth_faces)))
    log(nm, OUT['지역'][nm]['목록수'], {k_: v for k_, v in met.items() if k_ != '경사'})
    if tag == '전':
        im = hill(h); im[~m[sl]] = (im[~m[sl]]*0.35).astype(np.uint8)
        Image.fromarray(im[::2, ::2]).save(PV/f'06-6_조사_{nm}_음영.png')
        s1 = np.hypot(*np.gradient(h.astype(np.float64)))
        sv = np.clip(s1/2.0, 0, 1)
        im2 = np.stack([255*sv, 255*(1-np.abs(sv-0.5)*2)*0.8, 255*(1-sv)], -1).astype(np.uint8)
        im2[~sel] = (im2[~sel]*0.3).astype(np.uint8)
        P = Image.fromarray(im2[::2, ::2]); d = ImageDraw.Draw(P)
        for a, b, (x, z) in cl16:
            d.ellipse([(x-ox)/2-4, (z-oz)/2-4, (x-ox)/2+4, (z-oz)/2+4], outline=(255, 0, 255), width=2)
        for a, b, (x, z) in rf:
            d.rectangle([(x-ox)/2-3, (z-oz)/2-3, (x-ox)/2+3, (z-oz)/2+3], outline=(255, 255, 255), width=1)
        for t in tiles:
            if t[2] >= 0.4: d.rectangle([(t[0]-ox)/2-16, (t[1]-oz)/2-16, (t[0]-ox)/2+16, (t[1]-oz)/2+16], outline=(255, 255, 0), width=1)
        P.save(PV/f'06-6_조사_{nm}_경사.png')
# 바람 고원 몸체 면(몸체 둘레 6칸 띠, 3D 면 다듬기 대상): 면 칸·면 높이
bd = nd.distance_transform_edt(~BODY)
ring = (bd > 0) & (bd <= 3) & land
OUT['바람고원면'] = dict(둘레칸=int(ring.sum()), 몸체수=int(F['BODYL'].max()))
(QA/(f'06-6_조사.json' if tag == '전' else '06-6_조사_후.json')).write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)), encoding='utf8')
log('끝')
