"""16-0 쌍둥이정리 2·3번 그림(읽기만). python -I -X utf8 w1_그림.py
→ Preview/16-0/쌍둥이정리_흙길조각_{위,눈높이}.png, 쌍둥이정리_균열15_{위,눈높이}.png"""
import sys, json
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'길정리'))
import vis
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')
P = np.load(HERE/'판독3.npz'); OX, OZ = [int(v) for v in P['origin']]; gn = list(P['gnames']); G = P['G']; GB = P['GB']; W = P['W']; TRm = P['TR']
CTAB = np.array([vis.color(n) for n in gn]+[(0, 0, 0)], np.float32)
def crop(x0, z0, x1, z1):
    sl = (slice(z0-OZ, z1-OZ), slice(x0-OX, x1-OX)); return G[sl].astype(float), GB[sl].copy(), W[sl], TRm[sl]
def colr(Gm, GBm, Wm, TRc):
    C = CTAB[np.where(GBm >= 0, GBm, len(gn))]*vis.shade(Gm)[..., None]
    C = np.where(TRc[..., None], C*0.7+np.array([40, 90, 40])*0.3, C)
    wet = Wm > Gm; C[wet] = (63, 118, 228); return C
def gid(n):
    if n not in gn: gn.append(n); globals()['CTAB'] = np.array([vis.color(m) for m in gn]+[(0, 0, 0)], np.float32)
    return gn.index(n)
def label(im, t):
    ImageDraw.Draw(im).text((5, 3), t, fill='white', font=vis.FS, stroke_width=2, stroke_fill='black'); return im
# ---------------- 2번 흙길 조각
cells = json.load(open(HERE/'흙길조각_칸.json', encoding='utf8'))['칸']
u = json.load(open(HERE/'u1_수치.json', encoding='utf8'))
spots = [(1970, 3898, '바꿈: 쌍둥이 남동 (1970,3898) 23칸 사이 이음, 둘레 잔디 0.27'), (1800, 3779, '바꿈: 쌍둥이 동쪽 (1800,3779) 21칸 한쪽 끝, 0.10'), (2168, 1425, '바꿈: (2168,1425) 19칸 한쪽 끝, 0.25'), (2835, 1374, '바꿈: (2835,1374) 16칸 사이 이음, 0.31')]
spots.append((3142, 1673, '남김: (3142,1673) 26칸, 둘레 잔디 0.42 (바꾸면 길이 끊겨 보임)'))
tops = {}
for c in cells:
    tops.setdefault((c['x'], c['z']), []).append(c)
rows = []; k = 6; R = 40
for (cx, cz, t) in spots:
    x0, z0, x1, z1 = cx-R, cz-R, cx+R, cz+R
    Gm, GBm, Wm, TRc = crop(x0, z0, x1, z1); GA = GBm.copy()
    for (x, z), cl in tops.items():
        if x0 <= x < x1 and z0 <= z < z1:
            top = max(cl, key=lambda c: c['y']); n = top['후'].split('[')[0][10:]
            if n != 'air': GA[z-z0, x-x0] = gid(n)
            else:
                lo = [c for c in cl if c['후'] != 'minecraft:air']
                if lo: GA[z-z0, x-x0] = gid(max(lo, key=lambda c: c['y'])['후'].split('[')[0][10:])
    a = Image.fromarray(np.clip(colr(Gm, GBm, Wm, TRc), 0, 255).astype(np.uint8)).resize((2*R*k, 2*R*k), Image.NEAREST)
    b = Image.fromarray(np.clip(colr(Gm, GA, Wm, TRc), 0, 255).astype(np.uint8)).resize((2*R*k, 2*R*k), Image.NEAREST)
    label(a, '전 — '+t); label(b, '후')
    r_ = Image.new('RGB', (a.width*2+10, a.height), 'white'); r_.paste(a, (0, 0)); r_.paste(b, (a.width+10, 0)); rows.append(r_)
out = Image.new('RGB', (rows[0].width, sum(r.height+8 for r in rows)+30), 'white'); y = 30
for r_ in rows: out.paste(r_, (0, y)); y += r_.height+8
ImageDraw.Draw(out).text((6, 6), '흙길 조각 → 둘레 맨땅 재질, 위에서 전/후 (주황 = 흙길, 80×80칸, 1칸 = 6픽셀)', fill='black', font=vis.FS)
out.save(PV/'쌍둥이정리_흙길조각_위.png')
# 눈높이 두 곳
ims = []
for (ex, ez, yaw, t, cx, cz, eh, pt) in ((1955, 3955, 285, '쌍둥이 남동 (1955,3955) 눈 8칸에서 북북동', 1970, 3898, 8, -0.3), (1800, 3800, 268, '쌍둥이 동쪽 (1800,3800) 눈 3칸에서 북쪽', 1800, 3779, 3, -0.22), (2150, 1440, 330, '(2150,1440) 눈 10칸에서 북동', 2168, 1425, 10, -0.4)):
    x0, z0, x1, z1 = cx-90, cz-90, cx+90, cz+90
    Gm, GBm, Wm, TRc = crop(x0, z0, x1, z1); GA = GBm.copy()
    for (x, z), cl in tops.items():
        if x0 <= x < x1 and z0 <= z < z1:
            lo = [c for c in cl if c['후'] != 'minecraft:air']
            if lo: GA[z-z0, x-x0] = gid(max(lo, key=lambda c: c['y'])['후'].split('[')[0][10:])
    row = []
    for GBx, lab in ((GBm, '전'), (GA, '후')):
        im = vis.eye(Gm, colr(Gm, GBx, Wm, TRc), x0, z0, ex, ez, eh, yaw, W=700, Hs=330, fov=70, far=85, pitch=pt)
        row.append(label(im, f'{lab} — {t}'))
    r_ = Image.new('RGB', (1410, 330), 'white'); r_.paste(row[0], (0, 0)); r_.paste(row[1], (710, 0)); ims.append(r_)
out = Image.new('RGB', (1410, sum(i.height+8 for i in ims)+30), 'white'); y = 30
for i in ims: out.paste(i, (0, y)); y += i.height+8
ImageDraw.Draw(out).text((6, 6), '흙길 조각 낮은 눈높이 전/후 (눈 3–10칸에서 길 쪽을 내려다봄, 높이 지도 근사, 나무 칸은 초록 섞음)', fill='black', font=vis.FS)
out.save(PV/'쌍둥이정리_흙길조각_눈높이.png')
# ---------------- 3번 15번 균열
v = np.load(HERE/'v1_균열15.npz'); ox0, oz0 = [int(a) for a in v['origin']]; Hn = v['Hn'].astype(float); Hnew = v['Hnew'].astype(float); SZ, SX = Hn.shape
tn0 = v['topn']; tn1 = v['topn_new']; CR0 = v['CR0']; CRn = v['crack']
x0, z0, x1, z1 = ox0-40, oz0-15, ox0+SX+40, oz0+SZ+15
Gm, GBm, Wm, TRc = crop(x0, z0, x1, z1); Gm0 = Gm.copy(); GA = Gm.copy(); GB0 = GBm.copy(); GB1 = GBm.copy()
sz_ = (slice(oz0-z0, oz0-z0+SZ), slice(ox0-x0, ox0-x0+SX))
Gm0[sz_] = Hn; GA[sz_] = Hnew
GB0[sz_] = np.vectorize(gid)(tn0); GB1[sz_] = np.vectorize(gid)(tn1)
def topc(Gx, GBx, mark):
    C = colr(Gx, GBx, Wm, TRc); dz = Gx < 62; C[sz_][dz[sz_]] *= 1
    im = Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)).resize(((x1-x0)*5, (z1-z0)*5), Image.NEAREST); d = ImageDraw.Draw(im)
    for zt in range((z0//25+1)*25, z1, 25): d.text((3, (zt-z0)*5-7), str(zt), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
    for xt in range((x0//25+1)*25, x1, 25): d.text(((xt-x0)*5+2, 20), str(xt), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
    return im
a = label(topc(Gm0, GB0, CR0), '전'); b = label(topc(GA, GB1, CRn), '후')
# 가운데선 표시용 작은 지도
m = np.zeros((z1-z0, x1-x0, 3), np.uint8)+235; m[sz_][CR0 & ~CRn] = (150, 150, 230); m[sz_][CRn & ~CR0] = (220, 90, 60); m[sz_][CR0 & CRn] = (90, 90, 90)
c_ = label(Image.fromarray(m).resize(a.size, Image.NEAREST), '')
ImageDraw.Draw(c_).text((5, 3), '파랑 = 메우는 옛 균열, 빨강 = 새로 파는 곳, 회색 = 겹침', fill='black', font=vis.FS)
out = Image.new('RGB', (a.width*3+20, a.height+34), 'white'); out.paste(a, (0, 34)); out.paste(b, (a.width+10, 34)); out.paste(c_, (2*a.width+20, 34))
ImageDraw.Draw(out).text((6, 6), '화산 15번 홈(마른 균열) 굽히기 — 위에서 전/후 (1칸 = 5픽셀, 검은빛 = 현무암·흑암 균열)', fill='black', font=vis.FS)
out.save(PV/'쌍둥이정리_균열15_위.png')
ims = []
for (ex, ez, yaw, t, eh, pt) in ((282, 1203, 268, '남쪽 끝 (282,1203) 눈 10칸에서 북쪽, 균열을 따라', 10, -0.3), (300, 1128, 150, '동쪽 (300,1128) 눈 6칸에서 서남서', 6, -0.25)):
    row = []
    for Gx, GBx, lab in ((Gm0, GB0, '전'), (GA, GB1, '후')):
        im = vis.eye(Gx, colr(Gx, GBx, Wm, TRc), x0, z0, ex, ez, eh, yaw, W=700, Hs=330, fov=70, far=130, pitch=pt)
        row.append(label(im, f'{lab} — {t}'))
    r_ = Image.new('RGB', (1410, 330), 'white'); r_.paste(row[0], (0, 0)); r_.paste(row[1], (710, 0)); ims.append(r_)
out = Image.new('RGB', (1410, sum(i.height+8 for i in ims)+30), 'white'); y = 30
for i in ims: out.paste(i, (0, y)); y += i.height+8
ImageDraw.Draw(out).text((6, 6), '화산 15번 균열 낮은 눈높이 전/후 (눈 6–10칸에서 내려다봄, 높이 지도 근사)', fill='black', font=vis.FS)
out.save(PV/'쌍둥이정리_균열15_눈높이.png')
print('저장')
