# -*- coding: utf-8 -*-
"""16-0 평야 13절: 새 판독(판독_1212d.npz)으로 남은 평야를 다시 재고 들마다 범위·잠금 마스크를 만든다(세계 읽기 없음, 설치 기록은 사본의 command_storage.dat).
python -I -X utf8 e1_잠금.py <사본 폴더> → 잠금3_<들>.npz, 잠금3_수치.json, Preview/16-0/평야_13절_범위.png"""
import json, glob, os, re, sys, gzip
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; E16 = HERE.parent; ED = E16.parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source')); PV = WS/'Preview/16-0'
import b31_io as io
d = np.load(HERE/'판독_1212d.npz'); G, GB, BL, W, TR, HOL, ART, BI = [d[k] for k in ('G', 'GB', 'BL', 'W', 'TR', 'HOL', 'ART', 'BI')]; NM = [str(n) for n in d['names']]; BN = [str(n) for n in d['bnames']]
S = 6000; wet = (W > -999) & (W >= G); land = (G > -999) & ~wet
# ---- 평야 다시 재기(a1_조사와 같은 기준, 4칸 표본)
q4 = (slice(0, S, 4), slice(0, S, 4)); g4 = G[q4].astype(np.float32); l4 = land[q4]; ix = nd.distance_transform_edt(~l4, return_distances=False, return_indices=True); gl = g4[ix[0], ix[1]]
m1 = nd.uniform_filter(gl, 16); STD = np.sqrt(np.maximum(nd.uniform_filter(gl*gl, 16)-m1*m1, 0)); gz, gx = np.gradient(nd.uniform_filter(gl, 3)); SL = np.hypot(gx, gz)/4
RK = {'stone', 'andesite', 'gravel', 'cobblestone', 'mossy_cobblestone', 'tuff', 'granite', 'diorite', 'calcite', 'deepslate', 'basalt', 'smooth_basalt', 'blackstone', 'coarse_dirt'}
uf = lambda a: nd.uniform_filter(a.astype(np.float32), 16); rock = np.isin(GB[q4], [i for i, n in enumerate(NM) if n in RK])
PL = l4 & (STD <= 2.5) & (SL < 0.2) & (GB[q4] == NM.index('grass_block')) & ~TR[q4] & (uf(TR[q4]) < 0.08) & (uf(rock) < 0.1) & (uf(~l4) < 0.1)
LAB = nd.label(nd.binary_opening((uf(PL) >= 0.55) & l4, np.ones((3, 3), bool)))[0]; print('평야 비율', round(float(PL.sum()/l4.sum()), 3), '(12/11: 0.228)')
OLD = np.load(HERE/'조사.npz')['LAB']
def old(z, x, r=40):
    c = np.bincount(OLD[max(z//4-r, 0):z//4+r, max(x//4-r, 0):x//4+r].ravel()); c[0] = 0; return OLD == c.argmax()
NEWB = LAB > 0; zz4, xx4 = np.mgrid[0:S:4, 0:S:4]; b1 = old(2950, 2341) & (zz4 < 3520)
FLD = {'2': old(2582, 5123), '3': old(1388, 436), '5': old(957, 1734), '6': old(424, 1681), '1': b1, '7': old(2437, 3625), '8': old(2322, 1720)}
# ---- 잠금
USED = np.zeros((S, S), bool); SOFT = USED.copy(); rep = {}; rx = re.compile(r'"x":\s*(-?\d+),\s*"y":\s*-?\d+,\s*"z":\s*(-?\d+)')
NOTW = ('고원밑C_', '고원밑D_칸', '평야시안_A', '평야시안_B', '평야시안_C', '맞춤전', '검토전', '이끼전', '바꿀칸_가운데들길')
def put(nm, x, z, soft=False):
    k = (x >= 0) & (x < S) & (z >= 0) & (z < S); x, z = x[k], z[k]; (SOFT if soft else USED)[z, x] = True; rep[nm] = int(len(np.unique(z.astype(np.int64)*S+x)))
for p in sorted(glob.glob(str(E16/'**'/'*칸*'), recursive=True)):
    b = os.path.basename(p); par = os.path.basename(os.path.dirname(p))
    if not b.endswith(('.json', '.npz')) or '서버' in p or any(t in b for t in NOTW) or b in ('길칸.npz', '길지우기_칸_자리.json') or b.startswith('길칸_') or '바이옴' in b: continue
    if par == '평야' and not (b in ('칸_1c.npz', '칸_4.npz', '평야시안_합친_칸.json')): continue
    soft = par == '평야' or b in ('들보정_칸.json', '진흙줄_칸.json')
    if b.endswith('.npz'):
        z = np.load(p, allow_pickle=True)
        if 'x' in z.files: put(b, z['x'].astype(int), z['z'].astype(int), soft)
        elif 'E' in z.files: put(b, z['E'][:, 0], z['E'][:, 2])
    else:
        v = np.array([(int(m.group(1)), int(m.group(2))) for m in rx.finditer(open(p, encoding='utf8').read())])
        if len(v): put(b, v[:, 0], v[:, 1], soft)
for t in ('빈1_2판', '빈2_2판'):
    z = np.load(ED/f'15-2/지형2/{t}/설계.npz'); o = z['origin']; m = (z['NEW'] != z['G']) | (z['WLV'] > -900); a, c = np.nonzero(m); put(t, c+o[0], a+o[1])
for p in (ED/'15-2/망루/plan_망루_4.json',):
    v = np.array([(int(m.group(1)), int(m.group(2))) for m in rx.finditer(open(p, encoding='utf8').read())]); len(v) and put(p.name, v[:, 0], v[:, 1])
BOX = np.zeros((S, S), bool); _, root = io.parse(gzip.decompress((Path(sys.argv[1])/'command_storage.dat').read_bytes())); nb = 0; boxes = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    b = [io.gint(e['box'][1], k) for k in ('x1', 'z1', 'x2', 'z2')]; nb += 1; x0, x1, z0, z1 = min(b[0], b[2]), max(b[0], b[2]), min(b[1], b[3]), max(b[1], b[3]); boxes.append([x0, z0, x1, z1]); BOX[max(z0-8, 0):z1+9, max(x0-8, 0):x1+9] = True
json.dump(boxes, open(HERE/'설치상자_1212d.json', 'w'))
SPOT = np.zeros((S, S), bool); Z, X = np.ogrid[0:S, 0:S]
def disc(x, z, r): a, b, c, e = max(z-r, 0), z+r+1, max(x-r, 0), x+r+1; SPOT[a:b, c:e] |= ((Z[a:b]-z)**2+(X[:, c:e]-x)**2 <= r*r)
for e in json.load(open(ED/'15-0/가운데들_자리2.json', encoding='utf8')): disc(e['x'], e['z'], int(e['반지름'])+12)
for x, z, r in ((4314, 1977, 70), (5350, 2252, 70), (1141, 830, 60), (1006, 1432, 60), (1962, 2172, 75), (1858, 2443, 50), (2315, 2678, 50), (1724, 2107, 50), (2198, 2189, 70), (3372, 2299, 35)): disc(x, z, r)   # 폭포 동굴 입구 둘, 화산 동굴 입구 둘, 망루, 흔적 틈 셋, 옮긴 구릉·바위
SPOT[3070:3161, 4704:4776] = True; SPOT[2681:2769, 2118:2215] = True; SPOT[2791:2855, 1271:1351] = True                    # 던전 2호 자리, 1호, 엘프 폭포
q = np.load(E16/'길지우기/구분.npz'); ROAD = (q['C'] > 0) | np.isin(GB, [i for i, n in enumerate(NM) if n == 'dirt_path']); VM = q['VM'] > 0; del q
for t in 'ABC':
    z = np.load(E16/f'화산/길칸_{t}.npz'); o = z['origin']; a, c = np.nonzero(z['ROAD'] | z['DPKEEP']); k = (a+o[1] < S) & (c+o[0] < S); ROAD[a[k]+o[1], c[k]+o[0]] = True
GG = np.where(G > -999, G, 60); rg = nd.maximum_filter(GG, 5)-nd.minimum_filter(GG, 5); _l, _ = nd.label((rg >= 8) & ~TR, np.ones((3, 3))); _z = np.bincount(_l.ravel()); CLIFF = nd.binary_dilation((_z >= 40)[_l] & (_l > 0), iterations=12); del _l, rg   # 벼랑과 둘레 12칸
HIGH = G >= 130
HARD = wet | TR | ROAD | VM | BOX | (USED & ~SOFT) | SPOT | HOL | ART | CLIFF | HIGH; out = {}; big = np.zeros(S*S//16, bool).reshape(S//4, S//4)
for nm, M in FLD.items():
    M = M & NEWB; _l, _n = nd.label(M); _c = np.bincount(_l.ravel()); M &= (_c >= 250)[_l]; big |= M
    zz, xx = np.nonzero(M); P = 72; z0, z1, x0, x1 = max(zz.min()*4-P, 0), min(zz.max()*4+4+P, S), max(xx.min()*4-P, 0), min(xx.max()*4+4+P, S); w = (slice(z0, z1), slice(x0, x1)); Mf = np.kron(M, np.ones((4, 4), bool))[w]
    top = np.bincount(GB[w][Mf & (GB[w] >= 0)], minlength=len(NM)); bi = np.bincount(BI[w][Mf].astype(int)+1, minlength=len(BN)+1)
    out[nm] = dict(범위=[int(x0), int(z0), int(x1)-1, int(z1)-1], 덩어리칸=int(Mf.sum()), 잠긴칸={k: int((v[w] & Mf).sum()) for k, v in dict(나무=TR, 길=ROAD, 마을=VM, 설치8=BOX, 쓴칸=USED, 앞들=SOFT, 자리=SPOT, 땅밑빈=HOL, 인공=ART, 벼랑=CLIFF).items()}, 땅Y=[int(np.percentile(G[w][Mf], p)) for p in (1, 50, 99)],
                   윗면={NM[i]: int(top[i]) for i in np.argsort(-top)[:14] if top[i]}, 바이옴={BN[i-1]: int(bi[i]) for i in np.argsort(-bi)[:6] if i and bi[i]})
    np.savez_compressed(HERE/f'잠금3_{nm}.npz', M=Mf, G=G[w], W=W[w], TR=TR[w], GB=GB[w], BL=BL[w], BI=BI[w], HARD=HARD[w], SOFT=SOFT[w], names=np.array(NM), bnames=np.array(BN), origin=np.array([x0, z0])); print(nm, json.dumps(out[nm], ensure_ascii=False))
json.dump(dict(설치상자=nb, 평야비율=float(PL.sum()/l4.sum()), 들=out, 쓴칸=rep), open(HERE/'잠금3_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE/'벼랑자리.npz', SPOT=SPOT, CLIFF=CLIFF)
gz, gx = np.gradient(gl); sh = np.clip(.85+(-gx*.5+gz*.3)*.06, .45, 1.2); im = np.zeros(g4.shape+(3,)); im[:] = (.52, .66, .40); im[rock] = (.55, .55, .55); im[np.isin(GB[q4], [i for i, n in enumerate(NM) if 'sand' in n or 'terracotta' in n])] = (.85, .75, .5); im *= sh[..., None]; im[TR[q4]] = (.2, .4, .18); im[~l4] = (.4, .58, .88)
im[big] = im[big]*.45+np.array([1, .85, .1])*.55
for m, c in ((USED, (.9, .2, .2)), (SOFT, (.95, .5, .9)), (ROAD, (.4, .2, .05)), (VM, (.3, .3, .9)), (BOX | SPOT, (.8, 0, .8)), (CLIFF, (.1, .1, .1))): m = m[q4]; im[m] = im[m]*.6+np.array(c)*.4
im = Image.fromarray((np.clip(im, 0, 1)*255).astype(np.uint8)); dr = ImageDraw.Draw(im); F = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 26)
for nm, v in out.items(): a = v['범위']; dr.rectangle([a[0]//4, a[1]//4, a[2]//4, a[3]//4], outline='red', width=2); dr.text((a[0]//4+6, a[1]//4+4), nm, fill='red', font=F)
im.save(PV/'평야_13절_범위.png')
