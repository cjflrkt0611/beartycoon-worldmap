"""16-0 나무섬흙 14: 쌍둥이 산 형태 고침 시안 그림(높이 지도만 바꾼 비교 그림, 칸 설계 아님·세계 쓰기 0).
A 동봉 동쪽 원뿔 사면에 갈래 능선·골 / B 보스 해자 바깥 물가를 불규칙 원으로 / C 사토리 선반 가장자리·초지 작은 기복.
python -I -X utf8 f1_쌍둥이형태시안.py → Preview/16-0/나무섬흙_쌍둥이_형태시안_*.png, f1_수치.json"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); HERE = Path(__file__).parent
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
rng = np.random.default_rng(1615)
d = np.load(HERE/'d1_쌍둥이.npz'); H = d['H'].astype(float); W = d['water']; WH = d['WH'].astype(float); X0, Z0 = [int(v) for v in d['origin']]; PATHM = d['path']; TREE = d['tree']
TOPN = np.vectorize(lambda k: k.split('[')[0].split(':')[-1])(d['TOP'])
SZ, SX = H.shape; zz, xx = np.indices(H.shape); WX, WZ = xx+X0, zz+Z0
def col(Hm, Wm):
    gz, gx = np.gradient(Hm); sl = np.hypot(gx, gz)
    C = np.zeros(Hm.shape+(3,)); C[:] = (0.40, 0.60, 0.28)
    rock = np.isin(TOPN, ['stone', 'andesite', 'tuff', 'cobblestone', 'gravel', 'mossy_cobblestone', 'diorite', 'calcite'])
    C[rock | (sl > 1.6)] = (0.53, 0.53, 0.52); C[TOPN == 'dirt_path'] = (0.58, 0.47, 0.28)
    C[np.isin(TOPN, ['stone_bricks', 'smooth_stone', 'chiseled_stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'])] = (0.45, 0.45, 0.47)
    C[TREE & (sl < 1.6)] = (0.22, 0.42, 0.18)
    lam = np.clip(0.85+(-gx*0.6+gz*0.35)*0.10, 0.45, 1.3); C *= lam[..., None]
    C[Wm] = (0.22, 0.42, 0.80)
    return np.clip(C, 0, 1)
def render(Hm, C, ex, ey, ez, yaw, pitch, W_=820, Hs=460, fov=62, far=900):
    sky = np.array([0.74, 0.85, 0.96]); img = np.ones((Hs, W_, 3))*sky; ybuf = np.full(W_, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W_)); ang = np.radians(yaw)+rel; f = (W_/2)/np.tan(np.radians(fov/2)); hz = Hs/2+f*np.tan(np.radians(pitch))
    for dist in np.arange(2, far, 0.8):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        xi = np.clip((xs-X0).astype(int), 0, SX-1); zi = np.clip((zs-Z0).astype(int), 0, SZ-1)
        inb = (xs >= X0) & (xs < X0+SX) & (zs >= Z0) & (zs < Z0+SZ)
        h = Hm[zi, xi]; sy = (hz-(h-ey)*f/(dist*np.cos(rel))).astype(int)
        fog = min(dist/far, 1)*0.45
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            top = max(sy[i], 0); img[top:ybuf[i], i] = C[zi[i], xi[i]]*(1-fog)+sky*fog; ybuf[i] = top
    return Image.fromarray((img*255).astype(np.uint8))
def smooth_noise(scale, amp):
    n = rng.normal(0, 1, (SZ//scale+3, SX//scale+3)); n = nd.zoom(n, scale, order=3)[:SZ, :SX]; return n/n.std()*amp
res = {}
# ---------- A 동봉 동쪽 사면
pk = (1838, 3787); r = np.hypot(WX-pk[0], WZ-pk[1]); a = np.degrees(np.arctan2(WZ-pk[1], WX-pk[0]))
zone = (r > 48) & (r < 190) & (np.abs(((a+180) % 360)-180) < 85)
keep = W | nd.binary_dilation(PATHM, iterations=4) | ((WX > 1822) & (WX < 1985) & (WZ > 3808) & (WZ < 3922)) | nd.binary_dilation(np.isin(TOPN, ['stone_bricks', 'mud_brick_slab', 'spruce_stairs']), iterations=6)
fall = np.clip((r-48)/18, 0, 1)*np.clip((190-r)/15, 0, 1)*np.clip((85-np.abs(((a+180) % 360)-180))/20, 0, 1)
fall = nd.gaussian_filter(fall*zone*(~keep), 3)
D = np.zeros_like(H)
for ang_, amp, wid in ((-52+rng.normal(0, 6), 15, 11), (14+rng.normal(0, 6), 11, 8), (58+rng.normal(0, 6), 17, 12)):   # 갈래 능선(같은 간격 아님)
    d_ang = np.radians(((a-ang_+180) % 360)-180); off = r*np.sin(d_ang); along = r*np.cos(d_ang)
    D += amp*np.exp(-(off/wid)**2)*np.clip((along-45)/40, 0, 1)*np.clip((195-along)/35, 0, 1)
for ang_, amp, wid in ((-20+rng.normal(0, 5), -10, 7), (36+rng.normal(0, 5), -9, 6)):    # 골
    d_ang = np.radians(((a-ang_+180) % 360)-180); off = r*np.sin(d_ang); along = r*np.cos(d_ang)
    D += amp*np.exp(-(off/wid)**2)*np.clip((along-55)/40, 0, 1)*np.clip((170-along)/50, 0, 1)
D += smooth_noise(24, 2.0)
HA = H+np.round(D*fall)
chg = np.abs(HA-H) >= 1
res['A_동봉사면'] = dict(바뀐열=int(chg.sum()), 올림최대=int((HA-H).max()), 깎음최대=int((H-HA).max()), 정상변화=int(abs(HA[pk[1]-Z0, pk[0]-X0]-H[pk[1]-Z0, pk[0]-X0])))
# ---------- B 보스 해자 바깥 물가
bc = (1768, 3852); rb = np.hypot(WX-bc[0], WZ-bc[1]); ab = np.degrees(np.arctan2(WZ-bc[1], WX-bc[0])) % 360
ring = W & (rb > 40) & (rb < 62)
th = np.radians(ab); noise_r = 3.5*np.sin(2*th+0.7)+2.5*np.sin(3*th+2.1)+1.5*np.sin(5*th+0.3)
outer_new = 54+np.clip(noise_r+2.0, 0, 9)          # 넓히기만(물길 끊김 없음)
WB = W.copy(); HB = H.copy()
lvl = int(np.median(WH[ring])) if ring.any() else 66
ent = (np.abs(ab-270) < 12) | (np.abs(ab-90) < 12) | (np.abs(ab-180) < 25)      # 북·남 물길, 서쪽 들머리
grow = (rb > 50) & (rb < outer_new) & ~W & ~ent & ~nd.binary_dilation(PATHM, iterations=3) & nd.binary_dilation(ring, iterations=10)
WB[grow] = True; HB[grow] = lvl-1
shrink = np.zeros_like(W)
res['B_해자'] = dict(지금_바깥반지름_변동='±2', 시안_바깥반지름=f'{outer_new[ring].min():.0f}–{outer_new[ring].max():.0f}', 넓힘열=int(grow.sum()), 좁힘열=0)
# ---------- C 사토리 선반
shelf = (WX > 1828) & (WX < 1980) & (WZ > 3812) & (WZ < 3920) & (H >= 133) & (H <= 140) & ~W
dw = nd.distance_transform_edt(~W)
mound = smooth_noise(14, 1.0); mound = np.clip(mound, 0, None)
mz = shelf & (dw > 6) & ~nd.binary_dilation(TREE, iterations=2)
HC = H.copy(); HC[mz] += np.round(np.clip(mound[mz], 0, 2.2))
# 가장자리: 선반 바깥 1–6칸을 불규칙하게 깎거나 높임(곧은 타원 테두리 깨기)
edge = nd.binary_dilation(shelf, iterations=6) & ~shelf & ~W
en = smooth_noise(10, 2.5)
HC[edge] += np.round(np.clip(en[edge], -3, 3))
res['C_선반'] = dict(기복열=int((HC != H)[mz].sum()), 가장자리열=int((HC != H)[edge].sum()))
json.dump(res, open(HERE/'f1_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(res)
# ---------- 그림
def topim(Hm, Wm, box, k=3):
    x0, z0, x1, z1 = box; C = col(Hm, Wm)[z0-Z0:z1-Z0, x0-X0:x1-X0]
    Hc = Hm[z0-Z0:z1-Z0, x0-X0:x1-X0]//8; e = np.zeros(Hc.shape, bool); e[1:, :] |= Hc[1:, :] != Hc[:-1, :]; e[:, 1:] |= Hc[:, 1:] != Hc[:, :-1]
    C[e] *= 0.6
    return Image.fromarray((C*255).astype(np.uint8)).resize(((x1-x0)*k, (z1-z0)*k), Image.NEAREST)
for key, Hn, Wn, box, title, eye in (('A', HA, W, (1830, 3600, 2030, 3960), 'A. 동봉 동쪽 원뿔 사면에 갈래 능선 3·골 2 (정상·선반·둘레 길 그대로)', ((2260, 150, 3790), 180, -1)),
                                      ('B', HB, WB, (1690, 3770, 1850, 3935), 'B. 보스 해자 바깥 물가를 군데군데 넓혀 불규칙 원으로(룬 바닥·다리 그대로, 바깥 암벽 밑동을 깎음)', ((1768, 215, 3985), 270, -48)),
                                      ('C', HC, W, (1820, 3800, 1990, 3925), 'C. 사토리 선반 초지 작은 기복 + 타원 가장자리 깨기(연못·분기점 그대로)', ((1990, 150, 3950), 222, -14))):
    k = 3 if box[2]-box[0] <= 200 else 2
    a_ = topim(H, W, box, k); b_ = topim(Hn, Wn, box, k)
    (ex, ey, ez), yaw, pitch = eye
    ea = render(H, col(H, W), ex, ey, ez, yaw, pitch); eb = render(Hn, col(Hn, Wn), ex, ey, ez, yaw, pitch)
    wtot = max(a_.width*2+20, 1660); im = Image.new('RGB', (wtot, a_.height+40+ea.height+50), 'white'); dr = ImageDraw.Draw(im)
    im.paste(a_, (0, 40)); im.paste(b_, (a_.width+20, 40)); dr.text((5, 8), title+' — 왼쪽 지금, 오른쪽 시안(위에서, 검은 선 = 8칸 등고선)', fill='black', font=FB)
    y2 = a_.height+50; im.paste(ea, (0, y2+25)); im.paste(eb, (840, y2+25))
    dr.text((5, y2), f'{"공중" if ey > 120 and key == "B" else "눈높이"} 지금 (눈 {ex},{ey},{ez} 방향 {yaw}°)', fill='black', font=FS); dr.text((845, y2), ('공중' if key == 'B' else '눈높이')+' 시안(높이 지도 근사, 나무 없음)', fill='darkred', font=FS)
    im.save(WS/f'Preview/16-0/나무섬흙_쌍둥이_형태시안_{key}.png')
print('저장')
