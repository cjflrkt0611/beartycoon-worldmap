"""16-0 쌍둥이정리 1번 그림(읽기만): 위에서 본 전/후, 눈높이 전/후, 300칸 밖 실루엣 전/후. 높이 지도 근사(나무 없음).
python -I -X utf8 t2_동사면그림.py → Preview/16-0/쌍둥이정리_동사면_{위,눈높이,실루엣}.png"""
import sys, json
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'길정리'))
import vis
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')
t = np.load(HERE/'t1_높이.npz'); H = t['H'].astype(float); HA = t['HA'].astype(float); X0, Z0 = [int(v) for v in t['origin']]; TOPN = t['TOPN']; KEEP = t['KEEP']
SZ, SX = H.shape
CT = np.array([vis.color(n) for n in TOPN.ravel()], np.float32).reshape(SZ, SX, 3)
WATER = np.load(HERE/'t0_동사면.npz')['water']
def colr(Hm):
    C = CT*vis.shade(Hm)[..., None]; C[WATER] = (63, 118, 228); return C
def top(Hm, box, k, lab):
    x0, z0, x1, z1 = box; sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    C = colr(Hm)[sl].copy(); Hc = np.floor(Hm[sl]/8)
    e = np.zeros(Hc.shape, bool); e[1:, :] |= Hc[1:, :] != Hc[:-1, :]; e[:, 1:] |= Hc[:, 1:] != Hc[:, :-1]; C[e] *= 0.55
    im = Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)).resize(((x1-x0)*k, (z1-z0)*k), Image.NEAREST); d = ImageDraw.Draw(im)
    d.text((6, 4), lab, fill='white', font=vis.FB, stroke_width=2, stroke_fill='black')
    for x in range((x0//50+1)*50, x1, 50): d.text(((x-x0)*k+2, 26), str(x), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
    for z in range((z0//50+1)*50, z1, 50): d.text((4, (z-z0)*k-7), str(z), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
    return im
box = (1800, 3580, 2045, 3995)
a_ = top(H, box, 2, '전'); b_ = top(HA, box, 2, '후')
# 차이 지도
sl = (slice(box[1]-Z0, box[3]-Z0), slice(box[0]-X0, box[2]-X0)); dd = (HA-H)[sl]
dc = np.zeros(dd.shape+(3,), np.float32); dc[:] = 235
dc[dd > 0] = np.stack([255-dd[dd > 0]*8, 255-dd[dd > 0]*14, 255-dd[dd > 0]*14], 1).clip(60, 255) if (dd > 0).any() else 0
dc[dd < 0] = np.stack([255+dd[dd < 0]*16, 255+dd[dd < 0]*10, np.full((dd < 0).sum(), 255.)], 1).clip(60, 255) if (dd < 0).any() else 0
dc[KEEP[sl]] = (205, 205, 160)
c_ = Image.fromarray(dc.astype(np.uint8)).resize(a_.size, Image.NEAREST); ImageDraw.Draw(c_).text((6, 4), '차이(빨강 올림·파랑 깎음, 노랑 지킴)', fill='black', font=vis.FS)
W_ = a_.width; out = Image.new('RGB', (W_*3+20, a_.height+40), 'white'); out.paste(a_, (0, 40)); out.paste(b_, (W_+10, 40)); out.paste(c_, (2*W_+20, 40))
ImageDraw.Draw(out).text((6, 8), '쌍둥이 동봉 동쪽 사면 — 위에서(검은 선 = 8칸 등고선, 정상 1838,3787은 그림 왼쪽 위)', fill='black', font=vis.FS)
out.save(PV/'쌍둥이정리_동사면_위.png')
# 눈높이(사면 발치에서 위쪽 서쪽을 봄) 두 자리
ims = []
for (ex, ez, yaw, lab) in ((2060, 3790, 200, '동쪽 들 (2060,3790)에서 서남서'), (2000, 3600, 131, '북동 들 (2000,3600)에서 남서쪽 정상')):
    row = []
    for Hm, t_ in ((H, '전'), (HA, '후')):
        im = vis.eye(Hm, colr(Hm), X0, Z0, ex, ez, 1.7, yaw, W=760, Hs=380, fov=75, far=300, pitch=0.3)
        ImageDraw.Draw(im).text((6, 4), f'{t_} — {lab}', fill='white', font=vis.FS, stroke_width=2, stroke_fill='black'); row.append(im)
    r_ = Image.new('RGB', (760*2+10, 380), 'white'); r_.paste(row[0], (0, 0)); r_.paste(row[1], (770, 0)); ims.append(r_)
out = Image.new('RGB', (ims[0].width, sum(i.height+8 for i in ims)+30), 'white'); y = 30
for i in ims: out.paste(i, (0, y)); y += i.height+8
ImageDraw.Draw(out).text((6, 6), '쌍둥이 동사면 눈높이 전/후 (눈 1.7칸, 높이 지도 근사 · 나무 없음)', fill='black', font=vis.FS)
out.save(PV/'쌍둥이정리_동사면_눈높이.png')
# 300칸 밖 실루엣: 판독3 지면 높이(넓은 범위)에 바꿈량을 얹음
P = np.load(HERE/'판독3.npz'); OX, OZ = [int(v) for v in P['origin']]
bx0, bz0, bx1, bz1 = 1450, 3350, 2400, 4250
G = P['G'][bz0-OZ:bz1-OZ, bx0-OX:bx1-OX].astype(float); gn = P['gnames']; GB = P['GB'][bz0-OZ:bz1-OZ, bx0-OX:bx1-OX]; Wt = P['W'][bz0-OZ:bz1-OZ, bx0-OX:bx1-OX]
GC = np.array([vis.color(n) for n in gn]+[(0, 0, 0)], np.float32)[np.where(GB >= 0, GB, len(gn))]
GA = G.copy(); GA[Z0-bz0:Z0-bz0+SZ, X0-bx0:X0-bx0+SX] += (HA-H)
wet = Wt > G
ims = []
for (ex, ez, yaw, lab) in ((2170, 3800, 180, '동쪽 330칸 (2170,3800)에서 서쪽'), (2090, 3560, 138, '북동 340칸 (2090,3560)에서 남서쪽'), (2080, 4020, 225, '남동 335칸 (2080,4020)에서 북서쪽')):
    row = []
    for Gm, t_ in ((G, '전'), (GA, '후')):
        C = GC*vis.shade(Gm)[..., None]; C[wet] = (63, 118, 228)
        Hs_ = np.where(wet, Wt, Gm)
        im = vis.eye(Hs_, C, bx0, bz0, ex, ez, 6, yaw, W=760, Hs=420, fov=50, far=700, pitch=0.55)
        ImageDraw.Draw(im).text((6, 4), f'{t_} — {lab}', fill='white', font=vis.FS, stroke_width=2, stroke_fill='black'); row.append(im)
    r_ = Image.new('RGB', (760*2+10, 420), 'white'); r_.paste(row[0], (0, 0)); r_.paste(row[1], (770, 0)); ims.append(r_)
out = Image.new('RGB', (ims[0].width, sum(i.height+8 for i in ims)+30), 'white'); y = 30
for i in ims: out.paste(i, (0, y)); y += i.height+8
ImageDraw.Draw(out).text((6, 6), '쌍둥이 산 300칸 밖 실루엣 전/후 (눈 지면+6칸, 시야 50°)', fill='black', font=vis.FS)
out.save(PV/'쌍둥이정리_동사면_실루엣.png')
print('저장')
