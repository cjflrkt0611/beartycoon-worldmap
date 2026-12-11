"""16-0 설계시안 15번 다음 단계: 늪 남동 평지 '물 위 장대 마을' 칸 설계 시안(읽기만, 세계 쓰기 0).
판독_늪.npz 위에 물길·웅덩이·장대 집·널판 길·물레방아·나루를 블록 단위로 계산 → 설계_늪장대마을.npz/json, 위·눈높이 그림."""
import sys, json, math, collections
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
import v0_눈높이 as V
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 17); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(C.HERE/'판독_늪.npz'); X0, Z0 = [int(v) for v in d['box'][:2]]
HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); VY = d['vy'].astype(np.int32); RGB = d['rgb']
WET = WY > HG
WL = 66                                   # 늪 물 맨 위 블록 Y(설정집 Y67 표기 = 물 블록 Y66)
A, B, Cx, E = 1980, 4800, 2250, 5110      # 마을 상자
rng = np.random.default_rng(1666)
def g(x, z): return int(HG[z-Z0, x-X0])
# ---------------- 물길·웅덩이
def chan(pts, w0, w1, seed):
    P = np.array(pts, float); L = []
    for k in range(len(P)-1):
        n = int(np.hypot(*(P[k+1]-P[k]))); L += [P[k]+(P[k+1]-P[k])*t/n for t in range(n)]
    L = nd.gaussian_filter1d(np.array(L), 5, axis=0, mode='nearest')
    wn = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(len(L)), 9); wn /= wn.std()+1e-9
    wid = np.linspace(w0, w1, len(L))+0.9*wn
    m = np.zeros(HG.shape, bool)
    for (x, z), w in zip(L, wid):
        r = max(1.5, w/2); i, j = int(z-Z0), int(x-X0); ri = int(r)+1
        zz, xx = np.mgrid[i-ri:i+ri+1, j-ri:j+ri+1]; ok = (zz-i-0.5)**2+(xx-j-0.5)**2 <= r*r
        m[zz[ok], xx[ok]] = True
    return m, L
C1, L1 = chan([(2003, 4808), (2012, 4845), (2036, 4882), (2068, 4904), (2104, 4924), (2132, 4940)], 9, 11, 1)
C2, L2 = chan([(2150, 4955), (2172, 4978), (2186, 4998), (2190, 5022)], 9, 7, 2)
C3, L3 = chan([(2128, 4960), (2108, 4985), (2088, 5012), (2074, 5052)], 10, 7, 3)
th = np.linspace(0, 2*np.pi, 40, endpoint=False); rr = 1+0.18*nd.gaussian_filter1d(rng.standard_normal(40), 2, mode='wrap')
POND = np.zeros(HG.shape, bool)
zz, xx = np.mgrid[0:HG.shape[0], 0:HG.shape[1]]
pa = np.degrees(np.arctan2((zz+Z0-4952)/30.0, (xx+X0-2142)/44.0)) % 360
pr = np.hypot((zz+Z0-4952)/30.0, (xx+X0-2142)/44.0)
POND = pr <= np.interp(pa, np.degrees(th), rr, period=360)
CH = C1 | C2 | C3 | POND
for (hx, hz, hw, hl) in [(2050, 4876, 9, 8), (2104, 4950, 8, 9), (2184, 4958, 7, 9), (2201, 4997, 9, 7), (2131, 4992, 7, 7), (2096, 5030, 8, 10), (2162, 5033, 6, 8)]:
    ea = np.degrees(np.arctan2((zz+Z0-hz)/(hl/2+3.5), (xx+X0-hx)/(hw/2+3.5))) % 360
    er = np.hypot((zz+Z0-hz)/(hl/2+3.5), (xx+X0-hx)/(hw/2+3.5))
    rq = 1+0.2*nd.gaussian_filter1d(rng.standard_normal(24), 1.5, mode='wrap')
    CH |= er <= np.interp(ea, np.linspace(0, 360, 24, endpoint=False), rq, period=360)
CH &= ~WET | (WY == WL)                    # 늪 물에 이어지는 곳은 그대로 물
CH &= (xx+X0 >= A) & (xx+X0 < Cx) & (zz+Z0 >= B) & (zz+Z0 < E)
# 물 둘레 둑: 물길 밖 이웃 땅 윗면이 66 이상이어야 물이 새지 않음
ring = nd.binary_dilation(CH, iterations=1) & ~CH
leak = ring & ~WET & (HG < WL)
print('물 샐 자리(둑 66 미만)', int(leak.sum()))
BED = np.where(POND, WL-3, WL-2)           # 바닥: 웅덩이 Y63, 물길 Y64
NH = HG.copy(); NWY = WY.copy()
NH[CH] = np.minimum(HG[CH], BED[CH]); NWY[CH] = WL
# ---------------- 블록 재질과 색
MAT = {'장대': ('spruce_log', (98, 72, 44)), '바닥판': ('spruce_planks', (125, 92, 56)), '벽': ('dark_oak_planks', (72, 48, 26)),
       '벽2': ('mud_bricks', (140, 106, 82)), '기둥': ('stripped_spruce_log', (118, 86, 54)), '지붕': ('deepslate_tiles', (62, 62, 68)),
       '지붕2': ('dark_oak_planks', (58, 40, 22)), '지붕3': ('moss_block', (88, 110, 48)), '널판길': ('spruce_slab', (132, 98, 60)), '난간': ('spruce_fence', (110, 80, 50)),
       '등': ('lantern', (245, 205, 110)), '물레': ('spruce_planks', (150, 112, 70)), '창': ('glass_pane', (170, 200, 215)), '나루': ('oak_planks', (160, 130, 80))}
VOX = {}; VM = {}
def put(x, y, z, k):
    VOX[(x, y, z)] = MAT[k][1]; VM[(x, y, z)] = k
def ground_top(x, z):
    i, j = z-Z0, x-X0
    return int(NH[i, j]) if not CH[i, j] and not WET[i, j] else int(NH[i, j])
HOUSES = [  # 이름, 가운데 x, z, 폭(x), 길이(z), 바닥 Y, 층 높이, 지붕, 벽
    ('필사 공방(장로 집, 2층)', 2163, 4914, 13, 11, 74, 8, '지붕', '벽'),
    ('물레방아 집', 2050, 4876, 9, 8, 72, 4, '지붕2', '벽2'),
    ('웅덩이 서쪽 집', 2104, 4950, 8, 9, 72, 4, '지붕', '벽'),
    ('웅덩이 동쪽 집', 2184, 4958, 7, 9, 73, 4, '지붕3', '벽2'),
    ('동쪽 물길 집', 2201, 4997, 9, 7, 71, 5, '지붕2', '벽'),
    ('두 물길 사이 집', 2131, 4992, 7, 7, 72, 4, '지붕', '벽2'),
    ('남서 물길 집', 2096, 5030, 8, 10, 73, 5, '지붕3', '벽'),
    ('그물 창고', 2162, 5033, 6, 8, 72, 4, '지붕2', '벽2'),
]
hinfo = []
for (nm, hx, hz, w, l, F, hgt, roof, wall) in HOUSES:
    x0, z0 = hx-w//2, hz-l//2; x1, z1 = x0+w-1, z0+l-1
    lows = []
    # 장대: 모서리 + 3–4칸마다, 땅(물이면 바닥)부터 바닥판 밑까지
    xs = sorted(set([x0, x1]+list(range(x0+3, x1-1, 4)))); zs = sorted(set([z0, z1]+list(range(z0+3, z1-1, 4))))
    for x in xs:
        for z in zs:
            if x not in (x0, x1) and z not in (z0, z1): continue
            gt = ground_top(x, z); lows.append(gt)
            for y in range(gt+1, F): put(x, y, z, '장대')
    for x in range(x0, x1+1):
        for z in range(z0, z1+1): put(x, F, z, '바닥판')
    for y in range(F+1, F+hgt+1):
        for x in range(x0, x1+1):
            for z in (z0, z1): put(x, y, z, '기둥' if x in (x0, x1) else wall)
        for z in range(z0, z1+1):
            for x in (x0, x1): put(x, y, z, '기둥' if z in (z0, z1) else wall)
    # 창(층마다 2–3칸 위, 벽 가운데쯤) — 대칭 피하려고 한쪽만 하나 더
    for y in range(F+2, F+hgt, 4):
        for x in (x0+2, x1-2 if w > 7 else x0+3):
            put(x, y, z1, '창')
        put(x0, y, z0+2, '창')
    # 문: 북쪽 벽 가운데에서 한 칸 옆
    dx_ = hx-1 if (hx+hz) % 2 else hx+1
    for y in (F+1, F+2): VOX.pop((dx_, y, z0), None); VM.pop((dx_, y, z0), None)
    # 박공 지붕: 긴 축 따라 용마루, 처마 1칸
    along_x = w >= l
    half = (l if along_x else w)//2+1
    for s in range(half+1):
        y = F+hgt+1+s
        if along_x:
            for x in range(x0-1, x1+2):
                for z in (z0-1+s, z1+1-s):
                    if z0-1+s <= z1+1-s: put(x, y, z, roof)
        else:
            for z in range(z0-1, z1+2):
                for x in (x0-1+s, x1+1-s):
                    if x0-1+s <= x1+1-s: put(x, y, z, roof)
    # 박공 벽 막기
    for s in range(half):
        y = F+hgt+1+s
        if along_x:
            for z in range(z0+s, z1-s+1):
                for x in (x0, x1): put(x, y, z, wall)
        else:
            for x in range(x0+s, x1-s+1):
                for z in (z0, z1): put(x, y, z, wall)
    hinfo.append(dict(이름=nm, 가운데=[hx, hz], 크기=f'{w}×{l}', 바닥Y=F, 벽높이=hgt, 지붕맨위Y=F+hgt+half+1,
                      장대높이=f'{F-max(lows)-1}–{F-min(lows)-1}', 물위=bool(CH[hz-Z0, hx-X0]), 문=[dx_, z0]))
# ---------------- 널판 길(폭 2, 땅 위 +3 이상, 최소 Y71) + 받침 장대 + 난간 일부 + 등
WALKS = [
    ('북쪽 들머리(늪 둑) → 물레방아 집', [(2008, 4866), (2026, 4871), (2041, 4872)]),
    ('물레방아 집 → 필사 공방', [(2056, 4871), (2085, 4884), (2116, 4900), (2140, 4906), (2157, 4908)]),
    ('필사 공방 → 웅덩이 동쪽 집', [(2170, 4920), (2178, 4936), (2183, 4953)]),
    ('웅덩이 동쪽 집 → 동쪽 물길 집', [(2186, 4964), (2195, 4980), (2199, 4993)]),
    ('필사 공방 → 웅덩이 서쪽 집(웅덩이 북쪽 둘러)', [(2152, 4912), (2128, 4926), (2110, 4938), (2104, 4945)]),
    ('웅덩이 서쪽 집 → 두 물길 사이 집', [(2108, 4955), (2120, 4972), (2129, 4988)]),
    ('두 물길 사이 집 → 그물 창고', [(2134, 4996), (2146, 5012), (2160, 5029)]),
    ('두 물길 사이 집 → 남서 물길 집', [(2127, 4997), (2112, 5012), (2099, 5025)]),
    ('남서 물길 집 → 남쪽 바닷가 들머리', [(2097, 5035), (2108, 5060), (2120, 5082)]),
]
winfo = []; deck = {}
for wi, (nm, pts) in enumerate(WALKS):
    P = np.array(pts, float); L = []
    for k in range(len(P)-1):
        n = max(1, int(np.hypot(*(P[k+1]-P[k]))*2)); L += [P[k]+(P[k+1]-P[k])*t/n for t in range(n)]
    L.append(P[-1]); L = nd.gaussian_filter1d(np.array(L), 3, axis=0, mode='nearest')
    T_ = np.gradient(nd.gaussian_filter1d(L, 6, axis=0), axis=0); T_ /= np.hypot(T_[:, 0], T_[:, 1])[:, None]+1e-9
    Nn = np.stack([-T_[:, 1], T_[:, 0]], 1); n_ = len(L)
    wv = nd.gaussian_filter1d(np.random.default_rng(900+wi).standard_normal(n_), 14); wv /= wv.std()+1e-9
    ramp = np.clip(np.minimum(np.arange(n_), n_-1-np.arange(n_))/14, 0, 1)
    L = L+Nn*(2.6*wv*ramp)[:, None]          # 널판 길도 곧게 뻗지 않게 옆으로 흔듦
    cells = []
    for x, z in L:
        for ox in (0, 1):
            c = (int(round(x))+ox, int(round(z)))
            if c not in cells: cells.append(c)
    ys = []
    for (x, z) in cells:
        gt = ground_top(x, z); y = max(71, gt+2) if CH[z-Z0, x-X0] or WET[z-Z0, x-X0] else max(gt+1, 69)
        ys.append(y)
    ys = np.round(nd.uniform_filter1d(np.array(ys, float), 7)).astype(int)
    over = 0
    for k, ((x, z), y) in enumerate(zip(cells, ys)):
        if (x, y, z) in VOX: continue
        deck[(x, z)] = y; put(x, y, z, '널판길')
        gt = ground_top(x, z)
        if CH[z-Z0, x-X0] or WET[z-Z0, x-X0]: over += 1
        if k % 8 == 0:
            for yy in range(gt+1, y): put(x, yy, z, '장대')
            if k % 16 == 0 and y-gt >= 2: put(x, y+1, z, '난간'); put(x, y+2, z, '등')
    winfo.append(dict(이름=nm, 칸=len(cells), 높이=[int(ys.min()), int(ys.max())], 물위칸=over))
# ---------------- 물레방아(물길 1 위, 지름 7, 물길을 가로지르는 바퀴) + 나루
wx_, wz_ = 2045, 4890; wy_ = WL+1
for t in np.linspace(0, 2*np.pi, 44, endpoint=False):
    for rr_ in (3.0, 3.5):
        put(wx_, int(round(wy_+rr_*math.sin(t))), int(round(wz_+rr_*math.cos(t))), '물레')
for k in range(4):
    t = k*math.pi/4
    for s in np.linspace(-3, 3, 13): put(wx_, int(round(wy_+s*math.sin(t))), int(round(wz_+s*math.cos(t))), '물레')
for x in range(wx_-2, wx_+3): put(x, wy_, wz_, '기둥')
for x in range(2152, 2162):
    for z in range(4944, 4949): put(x, WL+1, z, '나루')
for x in (2152, 2161):
    for z in (4944, 4948):
        for y in range(WL-2, WL+1): put(x, y, z, '장대')
# ---------------- 수치
cnt = collections.Counter(MAT[k][0] for k in VM.values())
dig = int((CH & ~WET).sum()); water_new = int((CH & ~WET).sum())
box = (xx+X0 >= A) & (xx+X0 < Cx) & (zz+Z0 >= B) & (zz+Z0 < E) & ~(WET & (WY < WL))
wr0 = float((WET & box).sum()/box.sum()); wr1 = float(((WET | CH) & box).sum()/box.sum())
out = dict(자리=[A, B, Cx, E], 물높이=WL, 물길=dict(새물칸=water_new, 물샐자리=int(leak.sum()), 물대땅_전=round(wr0, 2), 물대땅_후=round(wr1, 2),
           바닥='물길 Y64(수심 2), 웅덩이 Y63(수심 3)'),
           집=hinfo, 널판길=winfo, 블록수=dict(cnt), 블록합=int(sum(cnt.values())),
           물레방아=[wx_, wy_, wz_], 나루=[2152, WL+1, 4944, 2161, 4948])
json.dump(out, open(C.HERE/'설계_늪장대마을.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(C.HERE/'설계_늪장대마을.npz', CH=CH, NH=NH, origin=np.array([X0, Z0]),
                    vox=np.array([[x, y, z] for (x, y, z) in VM.keys()], np.int32), voxk=np.array(list(VM.values())))
print(json.dumps({k: v for k, v in out.items() if k not in ('집', '널판길')}, ensure_ascii=False))
for h in hinfo: print(h)
for w in winfo: print(w)
# ---------------- 위 그림
k = 3; a0, b0, a1, b1 = A, B, Cx, E
base = C.shade_rgb(RGB, VY).astype(np.float32)
sub = base[b0-Z0:b1-Z0, a0-X0:a1-X0].copy()
sub[CH[b0-Z0:b1-Z0, a0-X0:a1-X0]] = (55, 95, 190)
topc = {}
for (x, y, z), c in VOX.items():
    if a0 <= x < a1 and b0 <= z < b1 and ((x, z) not in topc or y > topc[(x, z)][0]): topc[(x, z)] = (y, c)
for (x, z), (y, c) in topc.items(): sub[z-b0, x-a0] = c
im = Image.fromarray(np.clip(sub, 0, 255).astype(np.uint8)).resize(((a1-a0)*k, (b1-b0)*k), Image.NEAREST)
pad = 40; can = Image.new('RGB', (im.size[0]+pad+330, im.size[1]+pad+10), 'white'); can.paste(im, (pad, pad)); dr = ImageDraw.Draw(can)
P = lambda x, z: (pad+(x-a0)*k, pad+(z-b0)*k)
for x in range((a0//50+1)*50, a1, 50): dr.line([P(x, b0)[0], pad-6, P(x, b0)[0], pad], fill='black'); dr.text((P(x, b0)[0]-14, 4), str(x), fill='black', font=FS)
for z in range((b0//50+1)*50, b1, 50): dr.line([pad-6, P(a0, z)[1], pad, P(a0, z)[1]], fill='black'); dr.text((0, P(a0, z)[1]-18), str(z), fill='black', font=FS)
for i, h in enumerate(hinfo):
    p = P(*h['가운데']); dr.ellipse([p[0]-11, p[1]-11, p[0]+11, p[1]+11], fill='white', outline='black'); dr.text((p[0]-5, p[1]-10), str(i+1), fill='black', font=FB)
dr.text(P(2047, 4897), '물레방아', fill='white', font=FS); dr.text(P(2150, 4950), '나루', fill='white', font=FS)
dr.text(P(1992, 4852), '북쪽 들머리', fill='black', font=FS); dr.text(P(2112, 5084), '남쪽 들머리', fill='black', font=FS)
p = P(2000, 4806); dr.line([p[0]+60, p[1]+40, p[0], p[1]], fill='red', width=3); dr.text((p[0]+4, p[1]+4), '↖ 학원(약 400칸)', fill='red', font=FB)
tx = im.size[0]+pad+10; ty = pad
dr.text((tx, ty), '물 위 장대 마을 칸 설계 시안', fill='black', font=FB); ty += 28
for i, h in enumerate(hinfo):
    dr.text((tx, ty), f"{i+1} {h['이름']}", fill='black', font=FS); ty += 17
    dr.text((tx+14, ty), f"{h['크기']}, 바닥 Y{h['바닥Y']}, 장대 {h['장대높이']}칸{', 물 위' if h['물위'] else ''}", fill=(80, 80, 80), font=FS); ty += 21
ty += 8
for t in [f"물길 3줄 + 나루 웅덩이: 새 물 {water_new:,}칸", f"물 Y{WL}(늪과 같음), 물길 수심 2·웅덩이 3", f"물 샐 자리(둑 66 미만) {int(leak.sum())}",
          f"마을 상자 물:땅 {wr0*100:.0f}:{100-wr0*100:.0f} → {wr1*100:.0f}:{100-wr1*100:.0f}", f"널판 길 9줄, 폭 2, Y69–{max(w['높이'][1] for w in winfo)}",
          f"블록 합 {sum(cnt.values()):,}(장대·집·길·물레·나루)", '재질: 가문비 장대·바닥, 짙은 참나무·진흙 벽돌 벽,', '심층암 타일·짙은 참나무·이끼 지붕(자작 없음)']:
    dr.text((tx, ty), t, fill='black', font=FS); ty += 19
can.save(C.PV/'설계시안_늪장대마을_위.png'); print('위 그림', can.size)
# ---------------- 눈높이 그림 3장
HR = np.where(CH | WET, NH, np.maximum(NH, VY)); WT = np.where(CH | WET, np.where(CH, WL, WY), -999)
RG = RGB.copy(); RG[CH] = (55, 95, 190)
views = [((2004, 67+1.62, 4838), 58, -3, '북쪽 늪 둑에서 남동쪽: 물 건너 장대 마을', 'tp 2004 67 4838'),
         ((2128, 72+1.62, 4925), 210, -1, '필사 공방 앞 널판 길에서 북서쪽: 물 건너 학원', 'tp 2140 72 4904'),
         ((2128, 66+1.62, 5100), 262, -3, '남쪽 바닷가 들머리에서 북쪽: 물길과 남서 물길 집', 'tp 2122 66 5088')]
ims = []
for cam, yaw, pit, ttl, tp in views:
    if '널판' in ttl:                        # 널판 길 위에 섬: 가장 가까운 널판 칸
        kx, kz = min(deck, key=lambda c: (c[0]-cam[0])**2+(c[1]-cam[2])**2); cam = (kx, 0, kz); gy = deck[(kx, kz)]
    else:
        gy = int(HR[int(cam[2])-Z0, int(cam[0])-X0])
    cam = (cam[0]+0.5, gy+1+1.62, cam[2]+0.5)
    im0 = V.render(HR, RGB, np.where(WET, WY, -999), (X0, Z0), cam, yaw, pit, None, size=(760, 430), R=430, fog=650)
    im1 = V.render(HR, RG, WT, (X0, Z0), cam, yaw, pit, VOX, size=(760, 430), R=430, fog=650)
    row = Image.new('RGB', (1540, 462), 'white'); row.paste(im0, (0, 30)); row.paste(im1, (780, 30)); dr = ImageDraw.Draw(row)
    f3 = ((yaw-90+180) % 360)-180
    dr.text((4, 6), f'지금 — {ttl}', fill='black', font=FS); dr.text((784, 6), f'시안 — /{tp.split()[0]} @s {gy+1} '.replace('@s', '@s '+' '.join(tp.split()[1:2]))+'', fill=(150, 0, 0), font=FS)
    dr.rectangle([784, 4, 1540, 26], fill='white'); dr.text((784, 6), f'시안 — /tp @s {int(cam[0])} {gy+1} {int(cam[2])}  F3 yaw {f3:.0f}°', fill=(150, 0, 0), font=FS)
    ims.append(row)
can = Image.new('RGB', (1540, 462*len(ims)), 'white')
for i, r_ in enumerate(ims): can.paste(r_, (0, 462*i))
can.save(C.PV/'설계시안_늪장대마을_눈높이.png'); print('눈높이 그림')
