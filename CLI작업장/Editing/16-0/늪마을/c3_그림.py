"""16-0 늪마을 그림(읽기만): 위 전/후, 눈높이 전/후 2곳, 집마다 4면(장대·물 바닥 포함). → CLI작업장/Preview/16-0/늪마을_*.png"""
import sys, json, pickle, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import m0_공통 as M
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C0      # 블록 색(읽기만)
import v0_눈높이 as V     # 눈높이 그리개(읽기만)
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-2_마을건축')
import render09, schemlib  # noqa: E402
import b1_집  # noqa: E402,F401
W = M.World(); P = pickle.load(open(HERE/'늪마을_새블록.pkl', 'rb')); D = json.load(open(HERE/'늪마을_칸.json', encoding='utf8'))
NEW, PART, HOUSES, house_box = P['NEW'], P['PART'], P['HOUSES'], P['house_box']
PV = M.PV; FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 17); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
col = lambda n: tuple(int(v) for v in C0.color(n))
schemlib.COL.update({'leaf_litter': (150, 110, 60), 'fern': (85, 140, 55), 'short_grass': (105, 168, 62), 'bush': (80, 130, 50), 'large_fern': (85, 140, 55),
                     'firefly_bush': (80, 130, 50), 'lily_pad': (40, 130, 40), 'gravel': (130, 125, 120), 'clay': (160, 166, 178), 'dirt': (120, 86, 58),
                     'coarse_dirt': (110, 80, 56), 'stone': (125, 125, 125), 'andesite': (136, 136, 136), 'tuff': (108, 109, 102), 'mud': (60, 57, 61)})
# ---------------------------------------------------------------- 위 전/후
a0, b0, a1, b1 = 1830, 4080, 2130, 4400; k = 3
v = W.v[:, b0-W.Z0:b1-W.Z0, a0-W.X0:a1-W.X0]
vis = ~W.isair[v]; ny = v.shape[0]
ti = ny-1-np.argmax(vis[::-1], 0); zi, xi = np.indices(ti.shape)
topn = np.array(W.names, dtype=object)[v[ti, zi, xi]]
topy = ti+W.Y0
shade = lambda y: np.clip(0.75+(y-66)*0.03, 0.6, 1.25)
img0 = np.array([[col(n) for n in row] for row in topn], np.float32)*shade(topy)[..., None]
img1 = img0.copy(); top1 = topy.copy()
for (x, y, z), s in NEW.items():
    if not (a0 <= x < a1 and b0 <= z < b1): continue
    i, j = z-b0, x-a0
    n = M.nm(s)
    if n == 'air':
        if y == top1[i, j]:                                              # 걷은 풀: 그 밑 땅 색
            yy = y-1
            while yy > W.Y0 and W.isair[W.i(x, yy, z)]: yy -= 1
            nn = NEW.get((x, yy, z)); img1[i, j] = np.array(col(M.nm(nn) if nn else W.name(x, yy, z)))*shade(yy); top1[i, j] = yy
        continue
    if y >= top1[i, j]:
        img1[i, j] = np.array(col(n))*shade(y); top1[i, j] = y
def topimg(img, title, labels):
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(((a1-a0)*k, (b1-b0)*k), Image.NEAREST)
    pad = 36; can = Image.new('RGB', (im.size[0]+pad+10, im.size[1]+pad+30), 'white'); can.paste(im, (pad, pad+20)); dr = ImageDraw.Draw(can)
    dr.text((pad, 2), title, fill='black', font=FB)
    Pp = lambda x, z: (pad+(x-a0)*k, pad+20+(z-b0)*k)
    for x in range((a0//50+1)*50, a1, 50): dr.line([Pp(x, b0)[0], pad+14, Pp(x, b0)[0], pad+20], fill='black'); dr.text((Pp(x, b0)[0]-14, pad+20+(b1-b0)*k+4), str(x), fill='black', font=FS)
    for z in range((b0//50+1)*50, b1, 50): dr.line([pad-6, Pp(a0, z)[1], pad, Pp(a0, z)[1]], fill='black'); dr.text((0, Pp(a0, z)[1]-8), str(z), fill='black', font=FS)
    if labels:
        for hi, H in HOUSES.items():
            bx = house_box[hi]; p = Pp((bx[0]+bx[2])/2, (bx[1]+bx[3])/2)
            dr.ellipse([p[0]-11, p[1]-11, p[0]+11, p[1]+11], fill='white', outline='black'); dr.text((p[0]-5, p[1]-11), str(hi), fill='black', font=FB)
        for (x, z, t) in ((1880, 4128, '들머리 1'), (1876, 4196, '들머리 2'), (1838, 4300, '들머리 3'), (2063, 4216, '나루')):
            dr.text(Pp(x, z), t, fill='black', font=FB)
    return can
c0 = topimg(img0, '늪 장대 마을 — 지금(정본 12/11 판독)', False); c1 = topimg(img1, '늪 장대 마을 — 설계 뒤(번호 = 집)', True)
can = Image.new('RGB', (c0.size[0]*2+10, c0.size[1]), 'white'); can.paste(c0, (0, 0)); can.paste(c1, (c0.size[0]+10, 0)); can.save(PV/'늪마을_위_전후.png')
# 확대(북쪽·남쪽 반)
for nm_, (x0_, z0_, x1_, z1_) in (('북', (1960, 4100, 2115, 4225)), ('남', (1960, 4220, 2115, 4350))):
    s_ = 5; sub0 = img0[z0_-b0:z1_-b0, x0_-a0:x1_-a0]; sub1 = img1[z0_-b0:z1_-b0, x0_-a0:x1_-a0]
    ims = [Image.fromarray(np.clip(sb, 0, 255).astype(np.uint8)).resize(((x1_-x0_)*s_, (z1_-z0_)*s_), Image.NEAREST) for sb in (sub0, sub1)]
    cc = Image.new('RGB', (ims[0].size[0]*2+10, ims[0].size[1]+26), 'white'); cc.paste(ims[0], (0, 26)); cc.paste(ims[1], (ims[0].size[0]+10, 26))
    dr = ImageDraw.Draw(cc); dr.text((4, 2), f'지금 x{x0_}–{x1_} z{z0_}–{z1_}', fill='black', font=FB); dr.text((ims[0].size[0]+14, 2), '설계 뒤', fill='black', font=FB)
    for hi in HOUSES:
        bx = house_box[hi]; cx_, cz_ = (bx[0]+bx[2])/2, (bx[1]+bx[3])/2
        if x0_ <= cx_ < x1_ and z0_ <= cz_ < z1_:
            p = (ims[0].size[0]+10+(cx_-x0_)*s_, 26+(cz_-z0_)*s_); dr.ellipse([p[0]-12, p[1]-12, p[0]+12, p[1]+12], fill='white', outline='black'); dr.text((p[0]-5, p[1]-11), str(hi), fill='black', font=FB)
    cc.save(PV/f'늪마을_위_전후_{nm_}확대.png')
print('위 그림')
# ---------------------------------------------------------------- 눈높이
HR = W.hg.astype(np.int32); WT = np.where(W.wet, W.wy, -999).astype(np.int32)
zi, xi = np.indices(HR.shape)
tn = np.array(W.names, dtype=object)[W.v[np.clip(HR-W.Y0, 0, W.v.shape[0]-1), zi, xi]]
RGB = np.array([[col(n) for n in row] for row in tn], np.uint8)
# 먼 학원까지 보이게 넓은 판독(높이 지도만, 읽기만)
O2 = (1580, 4060)
import subprocess
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임 켜짐')
wide = C0.read_area(O2[0], O2[1], 2200, 4700, log=lambda *a: None)
hg2 = wide['hg'].astype(np.int32); WT2 = wide['wy'].astype(np.int32); wet2 = WT2 > hg2; WT2[~wet2] = -999; RGB2 = wide['rgb'].copy()
HR2 = np.where(wet2, hg2, np.maximum(hg2, wide['vy'].astype(np.int32)))   # 땅 위 건물·나무도 기둥으로(2판 그림과 같은 방식)
HR2[HR2 == -999] = 0
VX0 = {}
for (x, y, z), s in NEW.items():
    n = M.nm(s)
    if n == 'air': continue
    VX0[(x, y, z)] = col(n) if 'glass' not in n else (150, 200, 230)
def eye(cam_xz, yaw, ttl, fname, pitch=-3, on_deck=True, R=320, fog=520):
    x, z = cam_xz
    if on_deck:
        dk = P['deck']; kx, kz = min(dk, key=lambda c: (c[0]-x)**2+(c[1]-z)**2); h = dk[(kx, kz)][0]; x, z = kx, kz; feet = h/2
    else:
        feet = W.ground(x, z)+1
    cam = (x+0.5, feet+1.62, z+0.5)
    VX = {q: c for q, c in VX0.items() if not (abs(q[0]+0.5-cam[0]) < 2 and abs(q[2]+0.5-cam[2]) < 2 and q[1] >= cam[1]-1.7)}
    im0 = V.render(HR2, RGB2, WT2, (O2[0], O2[1]), cam, yaw, pitch, None, size=(900, 500), R=R, fog=fog)
    im1 = V.render(HR2, RGB2, WT2, (O2[0], O2[1]), cam, yaw, pitch, VX, size=(900, 500), R=R, fog=fog)
    row = Image.new('RGB', (1820, 540), 'white'); row.paste(im0, (0, 36)); row.paste(im1, (920, 36)); dr = ImageDraw.Draw(row)
    f3 = ((yaw-90+180) % 360)-180
    dr.text((4, 4), f'지금 — {ttl}', fill='black', font=FB)
    dr.text((924, 4), f'설계 뒤 — /tp @s {x} {math.floor(feet+0.01)} {z}  F3 yaw {f3:.0f}°', fill=(150, 0, 0), font=FB)
    row.save(PV/fname); return dict(그림=fname, tp=f'/tp @s {x} {math.floor(feet+0.01)} {z}', F3=round(f3), 발높이=feet)
views = [eye((1904, 4135), 14, '북쪽 곧은길 들머리 1(흙길 위)에서 동남동: 널판 길 1·필사 공방·북쪽 물가 집', '늪마을_눈높이_들머리1.png', on_deck=False),
         eye((2034, 4294), 123, '섬 서쪽 널판 길(길 8, 물 위)에서 남서: 학원 쪽 물굽이 집(7) 너머 학원', '늪마을_눈높이_섬서쪽.png', R=470, fog=700),
         eye((2091, 4283), 247, '섬 남쪽 널판 길(길 7)에서 북북서: 섬 북쪽 집(5)·나루 집(4)·멀리 언덕 위 필사 공방(1)', '늪마을_눈높이_섬위.png')]
print('눈높이', views)
# ---------------------------------------------------------------- 집마다 4면(장대·사다리·나루·닿는 널판 + 물 바닥 땅, 물은 그리지 않음)
facepics = []
for hi, H in HOUSES.items():
    bx = house_box[hi]; X0_, Z0_, X1_, Z1_ = bx[0]-3, bx[1]-3, bx[2]+3, bx[3]+3
    if hi == 4: X1_ = 2061
    B = {}
    for (x, y, z), s in NEW.items():
        if X0_ <= x <= X1_ and Z0_ <= z <= Z1_ and M.nm(s) != 'air':
            pt = PART.get((x, y, z), '')
            if pt.startswith(f'집{hi}') or pt.startswith('나루') or '널판길' in pt:
                B[(x-bx[0], y-63, z-bx[1])] = s
    for x in range(X0_, X1_+1):
        for z in range(Z0_, Z1_+1):
            g = W.ground(x, z); B.setdefault((x-bx[0], g-63, z-bx[1]), W.name(x, g, z))
    fn = f'늪마을_집{hi}_4면.png'
    render09.elev_sheet(B, str(PV/fn), f"늪 {hi}. {[h for h in D['집'] if h['번호'] == hi][0]['이름']} — 장대·사다리 포함, 물(윗면 Y66)은 빼고 그림, 맨 밑 = 물 바닥·땅", s=11)
    facepics.append(fn)
print('4면', facepics)
json.dump(dict(눈높이=views, 위=['늪마을_위_전후.png', '늪마을_위_전후_북확대.png', '늪마을_위_전후_남확대.png'], 집=facepics), open(HERE/'그림목록.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
