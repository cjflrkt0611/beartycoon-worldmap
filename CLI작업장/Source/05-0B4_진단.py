"""05-0B4 설계 진단(읽기만): 설계 결과의 날씨 불일치·높이 눈·곧은 경계를 종류별로 나눠 센다 → QA/05-0B4_진단.json, Preview/05-0B4_진단_*.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b50_검사 as K
Z = np.load(ED/'05-0B4_설계.npz'); J = json.loads((ED/'05-0B4_설계.json').read_text(encoding='utf8'))
w = J['창']; WX0, WZ0, WX1, WZ1 = w['x0'], w['z0'], w['x1'], w['z1']; HH, WW = WZ1-WZ0, WX1-WX0; HC, WC = HH//4, WW//4
BNL = J['BIONAMES']; fin = Z['FIN'].astype(int); cur = Z['CUR'].astype(int)
S, names, bn = load_read('05-0B4_전'); sl = (slice(WZ0, WZ1), slice(WX0, WX1))
g = S['g'][sl].astype(int); fl = S['fl'][sl].astype(int); land = (g > -64) & (fl <= g)
landc = land.reshape(HC, 4, WC, 4).mean((1, 3)) > 0.3
gmx = g.reshape(HC, 4, WC, 4).max((1, 3))
SC = Z['SNOWCELL']; ALc = Z['ALLOW'].reshape(HC, 4, WC, 4).all((1, 3)); CHB = Z['CHB']; BIOFIX = Z['BIOFIX']; ZMc = Z['ZM'][2::4, 2::4] & ALc
EDc = Z['EDIT'].reshape(HC, 4, WC, 4).any((1, 3)); LKc = ~Z['EDIT'].reshape(HC, 4, WC, 4).any((1, 3))
WL = weather_lut(BNL); sn = WL[fin, np.clip(gmx+1, -64, 320)+64]
CL = np.array([(lambda b: b is not None and b['기온'] <= 0.3 and bool(b['강수']))(BINFO.get(n)) for n in BNL])
RM = region_map()[0][sl][2::4, 2::4]
bad1 = ~SC & landc & (sn == 2) & ALc; bad2 = SC & landc & (sn == 1) & ALc; cold = ~SC & landc & CL[fin] & ALc
out = {}
def split(m):
    return dict(합=int(m.sum()), 설산03_1눈바이옴칸=int((m & BIOFIX).sum()), 칠한칸=int((m & CHB & ~BIOFIX).sum()), 여유띠=int((m & ~ZMc & ~BIOFIX).sum()),
                묶음칸중안칠함=int((m & ZMc & ~CHB & ~BIOFIX).sum()), 편집칸없음=int((m & LKc).sum()),
                지역={RNAME.get(int(k), str(k)): int((m & (RM == k)).sum()) for k in np.unique(RM[m])},
                바이옴={BNL[k]: int((m & (fin == k)).sum()) for k in np.unique(fin[m])})
out['눈없는땅인데눈(그높이)'] = split(bad1); out['눈바닥인데비'] = split(bad2); out['눈없는땅_추운바이옴(3차원기준)'] = split(cold)
n0, l0, _ = K.biome_lines(fin, ALc, 16, 0); n1, l1, _ = K.biome_lines(fin, ALc, 32, 1)
out['곧은경계'] = [dict(l, x=l['x']*4+WX0, z=l['z']*4+WZ0, x1=l['x1']*4+WX0, z1=l['z1']*4+WZ0, 바이옴=[BNL[fin[l['z'], l['x']]]]) for l in (l0+l1)]
from b21보정_직선 import straight_new
wc = (~land).reshape(HC, 4, WC, 4).mean((1, 3))
n0, l0, _ = straight_new(cur, fin, ALc, L=16, tol=0); n1, l1, _ = straight_new(cur, fin, ALc, L=32, tol=1)
def cls_line(l):
    x, z = l['x'], l['z']; x2, z2 = (x-1, z) if l['축'] == '세로' else (x, z-1)
    sh = (wc[z, x] > 0.5) != (wc[z2, x2] > 0.5)
    return dict(l, x=x*4+WX0, z=z*4+WZ0, 양쪽=[BNL[fin[z, x]], BNL[fin[z2, x2]]], 해안선=bool(sh), 물쪽=bool(wc[z, x] > 0.5 and wc[z2, x2] > 0.5),
                설산고정접함=bool(BIOFIX[z, x] or BIOFIX[z2, x2]), 눈경계=bool(SC[z, x] != SC[z2, x2]))
out['새곧은경계'] = dict(정확16=n0, 칸32=n1, 목록=[cls_line(l) for l in (l0+l1)])
(QA/'05-0B4_진단.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(out, ensure_ascii=False)[:5000])
from PIL import Image
im = np.zeros((HC, WC, 3), np.uint8); im[landc] = (60, 60, 60); im[SC & landc] = (200, 200, 210); im[BIOFIX] = im[BIOFIX]//2 + np.array([60, 0, 0], np.uint8)
im[cold & CHB] = (255, 0, 0); im[cold & ~ZMc] = (255, 160, 0); im[cold & BIOFIX] = (255, 0, 255); im[cold & ZMc & ~CHB & ~BIOFIX] = (0, 255, 0); im[bad2] = (0, 120, 255)
Image.fromarray(im).resize((WC*2, HC*2), Image.Resampling.NEAREST).save(PV/'05-0B4_진단_날씨.png')
