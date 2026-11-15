"""05-0B1b 검수(읽기만). 전 = Editing/05-0B1b_전판독(= 백업), 후 = Editing/05-0B1b_적용후판독(저장 월드 재판독) + 저장 리전의 3차원 바이옴.
출력: QA/05-0B1b_검수.json. 실행: python -I Source/05-0B1b_검수.py"""
import sys, json, hashlib, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b50_검사 as K
import b5a2_측정 as MS
from b21보정_직선 import straight_new
from b31_io import payload, parse, chunk_biomes, BIO as BREG
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/05-0B1b'
J = json.loads((ED/'05-0B1b_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B1b_설계.npz')
w = J['창']; WX0, WZ0, WX1, WZ1 = w['x0'], w['z0'], w['x1'], w['z1']; HH, WW = WZ1-WZ0, WX1-WX0; HC, WC = HH//4, WW//4
sl = (slice(WZ0, WZ1), slice(WX0, WX1))
A, na, ba = load_read('05-0B1b_전'); B, nb, bb = load_read('05-0B1b_적용후')
NA = np.array(na, dtype=object); NB = np.array(nb, dtype=object); BA = np.array(ba, dtype=object); BB = np.array(bb, dtype=object)
o = {}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# 1 리전
BJ = json.loads((QA/'05-0B1b_백업.json').read_text(encoding='utf8'))
t_start = time.mktime(time.strptime(BJ['시각'], '%Y-%m-%d %H:%M:%S'))
chg_r = [p.name for p in REGION.glob('*.mca') if p.name != 'r.9.3.mca' and p.stat().st_mtime >= t_start]
o['시작뒤_바뀐리전'] = sorted(chg_r)
o['백업대비'] = {r: dict(같음=sha(REGION/r) == sha(BK/r), 저장=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/r).stat().st_mtime))) for r in ('r.3.7.mca', 'r.4.7.mca')}
o['백업해시_시작과같음'] = all(sha(BK/r) == BJ['리전'][r]['지금'] for r in ('r.3.7.mca', 'r.4.7.mca'))
# 2 판독 비교(창)
g0 = A['g'][sl].astype(int); g1 = B['g'][sl].astype(int)
ga, gb = NA[A['gid'][sl]], NB[B['gid'][sl]]; ca, cb = NA[A['cov'][sl]], NB[B['cov'][sl]]
ta, tb = NA[A['tid'][sl]], NB[B['tid'][sl]]
bio0 = BA[A['bio'][sl]]; bio1 = BB[B['bio'][sl]]
ALLOW = Z['ALLOW']; LEFT37 = Z['LEFT37']; TGT37 = Z['TGT37']; PLATE = Z['PLATE']; LOCK = Z['LOCK']; EDIT = Z['EDIT']; LMK = Z['LMK']
zz_, xx_ = np.mgrid[WZ0:WZ1, WX0:WX1]
R37 = (xx_ >= 1536) & (xx_ < 2048) & (zz_ >= 3584) & (zz_ < 4096)
dg = ga != gb; dc = ca != cb; db = bio0 != bio1
def isw(a): return np.vectorize(lambda n: ('_log' in n or '_wood' in n or 'leaves' in n))(a)
tree0 = isw(ta) | isw(ca); tree1 = isw(tb) | isw(cb)
fl0 = A['fl'][sl].astype(int); fl1 = B['fl'][sl].astype(int)
o['지형높이_바뀜'] = int((g0 != g1).sum()); o['유체_바뀜'] = int(((fl0 != fl1) | (A['flv'][sl] != B['flv'][sl])).sum())
o['나무_바뀜'] = int((tree0 != tree1).sum() + ((tree0 & tree1) & ((A['top'][sl] != B['top'][sl]) | (ta != tb))).sum())
o['바뀐수'] = dict(바닥=int(dg.sum()), 덮개=int(dc.sum()), 바이옴열=int(db.sum()))
o['허용밖_블록'] = int(((dg | dc) & ~ALLOW).sum())
o['r37_남긴띠밖_블록'] = int(((dg | dc) & R37 & ~LEFT37).sum())
o['r37_남긴띠밖_바이옴열'] = int((db & R37 & ~LEFT37).sum())
o['r37_남긴띠밖_바이옴열_대상(windswept였던)열'] = int((db & R37 & ~LEFT37 & TGT37).sum())
o['r37_남긴띠밖_바이옴열_대상밖'] = int((db & R37 & ~LEFT37 & ~TGT37).sum())
o['허용·대상밖_바이옴열'] = int((db & ~ALLOW & ~TGT37).sum())
o['잠금칸_바닥·덮개'] = int(((dg | dc) & LOCK).sum()); o['랜드마크_바닥·덮개'] = int(((dg | dc) & LMK).sum())
water = fl0 > g0; dW = ndi.distance_transform_edt(~water)
o['물가12_바닥·덮개'] = int(((dg | dc) & (dW <= 12)).sum())
o['시험구역칸'] = int(Z['TZ'].sum())
o['설계밖_바닥'] = int((dg & (Z['NT'] < 0)).sum()); o['설계밖_덮개'] = int((dc & (Z['NC'] < 0) & ~((Z['NU'] >= 0))).sum())
# 3 눈 오는 바이옴: 저장 리전 3차원(표면 칸부터 Y319까지)
allnames = set()
def strip(n): return n.split(':', 1)[1] if n.startswith('minecraft:') else n
target = PLATE | ALLOW | TGT37
tc = target.reshape(HC, 4, WC, 4).any((1, 3))
r2 = (((xx_ >= 1536) & (xx_ < 2560) & (zz_ >= 3584) & (zz_ < 4096))).reshape(HC, 4, WC, 4).all((1, 3))
gmin_c = g1.reshape(HC, 4, WC, 4).min((1, 3))
CNT = dict(대상칸=0, 대상_눈칸=0, 두리전_표면위_눈칸=0, 대상_판칸_표면위_바이옴={})
snowy_hits = []
cache = {}
for rn in ('r.3.7', 'r.4.7'):
    rx, rz = map(int, rn.split('.')[1:3]); raw = (REGION/(rn+'.mca')).read_bytes()
    for i in range(1024):
        cx, cz = rx*32 + i % 32, rz*32 + i//32
        x0, z0 = cx*16, cz*16
        if x0 < WX0 or x0+16 > WX1 or z0 < WZ0 or z0+16 > WZ1: continue
        ci0, cj0 = (z0-WZ0)//4, (x0-WX0)//4
        pl = payload(raw, i)
        if pl is None: continue
        _, root = parse(pl); bc = chunk_biomes(root)
        for bz in range(4):
            for bx in range(4):
                ci, cj = ci0+bz, cj0+bx
                c0 = max(0, (int(gmin_c[ci, cj])+64)//4)
                ids = [bc[c//4, (c % 4)*16+bz*4+bx] for c in range(c0, 96)]
                nms = {strip(BREG.names[k]) for k in ids if k >= 0}
                cache[(ci, cj)] = nms; allnames |= nms
SNOWN = [n for n in sorted(allnames) if (weather_lut([n])[0] >= 2).any()]
for (ci, cj), nms in cache.items():
    sn = bool(nms & set(SNOWN))
    if r2[ci, cj] and sn: CNT['두리전_표면위_눈칸'] += 1
    if tc[ci, cj]:
        CNT['대상칸'] += 1
        if sn: CNT['대상_눈칸'] += 1; snowy_hits.append((cj*4+WX0, ci*4+WZ0, sorted(nms)))
CNT['눈바이옴_이름'] = SNOWN; CNT['눈칸_목록'] = snowy_hits[:10]
o['눈바이옴_3차원'] = CNT
# 판 칸 표면 바이옴 전후
def comp(a, m):
    v, c = np.unique(a[m], return_counts=True); return {k: int(n) for k, n in sorted(zip(v, c), key=lambda q: -q[1])}
o['판_표면바이옴'] = dict(전=comp(bio0, PLATE), 후=comp(bio1, PLATE))
o['허용_표면바이옴'] = dict(전=comp(bio0, ALLOW), 후=comp(bio1, ALLOW))
o['B1칸바이옴만_표면바이옴'] = dict(전=comp(bio0, TGT37), 후=comp(bio1, TGT37))
# 4 바이옴 자동 검사(창, 4칸 칸)
land = (g0 > -64) & ~water
landc = land.reshape(HC, 4, WC, 4).mean((1, 3)) > 0.3
allc = np.ones((HC, WC), bool)
names_c = sorted(set(bio0[2::4, 2::4].ravel()) | set(bio1[2::4, 2::4].ravel())); ix = {n: i for i, n in enumerate(names_c)}
c0b = np.vectorize(ix.get)(bio0[2::4, 2::4]); c1b = np.vectorize(ix.get)(bio1[2::4, 2::4])
n16, l16, _ = straight_new(c0b, c1b, allc, L=16, tol=0); n32, l32, _ = straight_new(c0b, c1b, allc, L=32, tol=1)
a16, al16, _ = K.biome_lines(c0b, allc, 16, 0); a32, al32, _ = K.biome_lines(c0b, allc, 32, 1)
b16, bl16, _ = K.biome_lines(c1b, allc, 16, 0); b32, bl32, _ = K.biome_lines(c1b, allc, 32, 1)
def L4(ls): return [dict(축=l['축'], 길이블록=l['길이']*4, x=l['x']*4+WX0, z=l['z']*4+WZ0, x1=l['x1']*4+WX0, z1=l['z1']*4+WZ0) for l in ls]
o['바이옴_곧은경계'] = dict(새것_정확16=n16, 새것_칸32=n32, 새것목록=L4(l16+l32)[:8], 전체_전=[a16, a32], 전체_후=[b16, b32], 전체후목록=L4(bl16+bl32)[:8])
i0 = K.biome_islands(c0b, allc); i1 = K.biome_islands(c1b, allc)
old = {(d['x'], d['z'], d['바이옴']) for d in i0}
inner = lambda d: 8 < d['x']//4 < WC-8 and 8 < d['z']//4 < HC-8
new_isl = [dict(d, 바이옴=names_c[d['바이옴']], x=d['x']+WX0, z=d['z']+WZ0) for d in i1 if (d['x'], d['z'], d['바이옴']) not in old]
o['바이옴_섬'] = dict(전=len(i0), 후=len(i1), 새섬=len(new_isl), 새섬목록=new_isl[:8], 새섬_창가장자리아님=len([d for d in i1 if (d['x'], d['z'], d['바이옴']) not in old and inner(d)]))
RM = region_map()[0][sl]
rbdb = np.zeros((HH, WW), bool); rbdb[:, 1:] |= RM[:, 1:] != RM[:, :-1]; rbdb[1:, :] |= RM[1:, :] != RM[:-1, :]
REFB = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbdb)}
def blk4(c): return np.repeat(np.repeat(c, 4, 0), 4, 1)
hc, _ = MS.concentric(blk4(c0b), blk4(c1b), land, REFB, masks=True)
o['바이옴_동심띠'] = [(h['기준'], h['거리'], h['길이'], h['x']+WX0, h['z']+WZ0) for h in hc]
# 5 재질 자동 검사(바뀐 칸)
PH = phys_lut(list(nb)); PHA = phys_lut(list(na))
pa = PHA[A['gid'][sl]].astype(int); pb = PH[B['gid'][sl]].astype(int)
path = ga == 'dirt_path'
msk = land & ~path & Z['ZM']
chg = (pa != pb) & msk
n0_, n1_, lst, _ = K.lines_all(pb, msk & ~ndi.binary_dilation(Z['MIX'] & chg, iterations=1), c0=pa)
o['재질_새곧은경계'] = [n0_, n1_]
o['재질_도형'] = len(K.blobs(np.where(chg, pb, 0), msk & chg))
o['재질_등고선띠'] = len(K.bands(np.where(chg, pb, 0), g1, msk & chg))
newc = chg & (pb != 1)
ns_, ni_, sl_ = K.specks(pb, msk & ~Z['MIX'], changed=newc)
o['재질_반점50미만·외딴600미만(새재질·섞임칸밖)'] = [ns_, ni_]
o['4칸격자비율'] = round(K.grid4(np.where(chg, pb, 0), msk & ndi.binary_dilation(chg, iterations=2), WX0, WZ0), 3)
# 강도
soil = np.isin(gb, ['grass_block', 'podzol', 'coarse_dirt', 'moss_block'])
PLANTS = set(sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('눈층', '선인장')), []))
def covr(c_, m): return round(100*float(np.isin(c_[m], list(PLANTS)).mean()), 1) if m.any() else None
o['덮개비율_묶음육지'] = dict(전=covr(ca, Z['ZM'] & land), 후=covr(cb, Z['ZM'] & land))
o['덮개비율_판육지'] = dict(전=covr(ca, PLATE & land), 후=covr(cb, PLATE & land))
o['통과'] = dict(리전=sorted(chg_r) == ['r.3.7.mca', 'r.4.7.mca'], 지형유체나무=o['지형높이_바뀜'] == 0 and o['유체_바뀜'] == 0 and o['나무_바뀜'] == 0,
                허용밖=o['허용밖_블록'] == 0 and o['허용·대상밖_바이옴열'] == 0, B1칸블록=o['r37_남긴띠밖_블록'] == 0, 잠금=o['잠금칸_바닥·덮개'] == 0 and o['물가12_바닥·덮개'] == 0,
                눈바이옴=CNT['대상_눈칸'] == 0, 바이옴곧은경계=n16 + n32 == 0, 바이옴동심띠=len(hc) == 0, 재질곧은경계=n0_ + n1_ == 0)
(QA/'05-0B1b_검수.json').write_text(json.dumps(o, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(json.dumps(o, ensure_ascii=False, indent=1, default=str))
