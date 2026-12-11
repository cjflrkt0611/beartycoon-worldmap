"""16-0 설계시안 15번: 늪지대·마술학원 밋밋함 재기(읽기만). 판독_늪.npz, 비교 판독_가운데들.npz.
64칸 타일마다: 땅 높낮이(5–95%), 안쪽 물 비율, 나무, 인공 무리(구조물) 거리, 시선 끄는 것(둘레보다 8칸↑ 솟은 것) 거리.
밋밋 타일(늪 기준) = 땅 높낮이 6 이하 & 나무 10% 미만 & 구조물·솟은 것에서 160칸 넘게."""
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
def load(nm):
    d = np.load(C.HERE/f'판독_{nm}.npz'); return d, [int(v) for v in d['box']]
def measure(nm, region_box, T=64):
    d, (X0, Z0, X1, Z1) = load(nm)
    HG = d['hg'].astype(np.float32); WY = d['wy'].astype(np.float32); VY = d['vy'].astype(np.float32)
    WET = WY > HG; ART = d['art']; TREE = d['tree']
    # 바다 = 맵 가장자리(상자 가장자리)와 이어진 물 중 수면 Y62 이하
    sea0 = WET & (WY <= 62); lab, n = nd.label(sea0)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    SEA = np.isin(lab, list(edge))
    a, b, c, e = region_box
    REG = np.zeros_like(WET); REG[b-Z0:e-Z0, a-X0:c-X0] = True; REG &= ~SEA
    LAND = REG & ~WET; IW = REG & WET
    # 인공 무리(구조물): 인공 칸 30↑ 무리
    al, an = nd.label(nd.binary_dilation(ART & REG, iterations=3)); sz = nd.sum(ART, al, range(1, an+1))
    BIG = np.isin(al, 1+np.nonzero(sz >= 30)[0])
    # 솟은 것: 보이는 맨 위가 둘레 64칸 중앙값보다 8칸↑
    base = nd.median_filter(np.where(REG, VY, np.nan_to_num(VY)), size=(33, 33)) if False else nd.uniform_filter(np.where(REG, HG, 70), 65)
    TALL = REG & (VY-base >= 8)
    near_feat = nd.distance_transform_edt(~(BIG | TALL))
    ny, nx = (e-b)//T, (c-a)//T; rows = []
    dull = np.zeros((ny, nx), bool); valid = np.zeros((ny, nx), bool); R = np.zeros((ny, nx)); WR = np.zeros((ny, nx))
    for i in range(ny):
        for j in range(nx):
            sl = (slice(b-Z0+i*T, b-Z0+(i+1)*T), slice(a-X0+j*T, a-X0+(j+1)*T))
            reg = REG[sl]
            if reg.mean() < 0.5: continue
            valid[i, j] = True
            land = LAND[sl]; h = HG[sl][land]
            R[i, j] = (np.percentile(h, 95)-np.percentile(h, 5)) if land.sum() > 50 else 0
            WR[i, j] = IW[sl].sum()/max(reg.sum(), 1)
            dull[i, j] = (R[i, j] <= 6) & (TREE[sl][reg].mean() < 0.10) & (near_feat[sl].min() > 160)
    lh = HG[LAND]
    out = dict(범위=region_box, 땅칸=int(LAND.sum()), 안쪽물칸=int(IW.sum()), 물대땅=f'{IW.sum()/(IW.sum()+LAND.sum())*100:.0f} : {LAND.sum()/(IW.sum()+LAND.sum())*100:.0f}',
               땅높이_5_50_95=[int(np.percentile(lh, 5)), int(np.percentile(lh, 50)), int(np.percentile(lh, 95))], 땅높이표준편차=round(float(lh.std()), 1),
               타일높낮이_중앙=float(np.median(R[valid])), 타일수=int(valid.sum()), 밋밋타일=int(dull.sum()), 밋밋비율=round(float(dull.sum()/valid.sum()), 2),
               나무덮임=round(float(TREE[REG].mean()), 3), 구조물무리=int((sz >= 30).sum()), 솟은것칸=int(TALL.sum()),
               거의평지비율=round(float((np.hypot(*np.gradient(nd.uniform_filter(HG, 5)))[LAND] < 0.2).mean()), 2))
    return out, dict(d=d, box=(X0, Z0, X1, Z1), REG=REG, SEA=SEA, IW=IW, LAND=LAND, BIG=BIG, TALL=TALL, dull=dull, valid=valid, R=R, WR=WR, T=T, rb=region_box)
o_swamp, S = measure('늪', (1100, 3980, 2460, 5240))
o_mid, _ = measure('가운데들', (1900, 1780, 3960, 2740))
print(json.dumps(dict(늪=o_swamp, 가운데들_빈1빈2쓴뒤=o_mid), ensure_ascii=False, indent=1))
# 구조물 무리 목록(늪)
d = S['d']; X0, Z0 = S['box'][:2]
al, an = nd.label(S['BIG']); objs = []
for k in nd.find_objects(al):
    zs, xs = k; objs.append(dict(x=int((xs.start+xs.stop)//2+X0), z=int((zs.start+zs.stop)//2+Z0), 폭=int(xs.stop-xs.start), 길이=int(zs.stop-zs.start)))
o_swamp['구조물무리_자리'] = objs
json.dump(dict(늪=o_swamp, 가운데들_빈1빈2쓴뒤=o_mid), open(C.HERE/'늪_재기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(objs)
# ---------------- 그림: 밋밋 타일·구조물·솟은 것
k = 0.55; a, b, c, e = S['rb']
img = C.shade_rgb(d['rgb'], d['vy'])[b-Z0:e-Z0, a-X0:c-X0].astype(np.float32)
T = S['T']; ny, nx = S['dull'].shape
ov = img.copy()
for i in range(ny):
    for j in range(nx):
        if S['dull'][i, j]: ov[i*T:(i+1)*T, j*T:(j+1)*T] = ov[i*T:(i+1)*T, j*T:(j+1)*T]*0.55+np.array([230, 60, 60])*0.45
ov[S['TALL'][b-Z0:e-Z0, a-X0:c-X0]] = (255, 230, 0)
im = Image.fromarray(ov.astype(np.uint8)).resize((int((c-a)*k), int((e-b)*k)), Image.LANCZOS)
pad = 36; can = Image.new('RGB', (im.size[0]+pad, im.size[1]+pad+80), 'white'); can.paste(im, (pad, pad)); dr = ImageDraw.Draw(can)
P = lambda x, z: (pad+(x-a)*k, pad+(z-b)*k)
for x in range((a//250+1)*250, c, 250): dr.text((P(x, b)[0]-14, 10), str(x), fill='black', font=FS)
for z in range((b//250+1)*250, e, 250): dr.text((0, P(a, z)[1]-8), str(z), fill='black', font=FS)
for ob in objs:
    p = P(ob['x'], ob['z']); dr.ellipse([p[0]-5, p[1]-5, p[0]+5, p[1]+5], outline='magenta', width=2)
dr.text((pad, im.size[1]+pad+6), f"빨강 칠 = 밋밋 타일(64칸, 땅 높낮이 6↓·나무 10%↓·구조물/솟은 것에서 160칸 넘게) {o_swamp['밋밋타일']}/{o_swamp['타일수']}, 노랑 = 둘레보다 8칸↑ 솟은 것, 분홍 원 = 구조물 무리", fill='black', font=FS)
dr.text((pad, im.size[1]+pad+28), f"물:땅 {o_swamp['물대땅']}(설정집 목표 45:55), 땅 높이 Y{o_swamp['땅높이_5_50_95']}(5·50·95%), 나무 덮임 {o_swamp['나무덮임']*100:.1f}%", fill='black', font=FS)
can.save(C.PV/'설계시안_늪_밋밋지도.png'); print('그림')
