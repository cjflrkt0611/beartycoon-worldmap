"""16-0 설계시안 4번 다시: 바람 고원 밑 새 아이디어 4안(버섯바위·채석장·지하 물길 뺌). 읽기만, 세계 쓰기 0.
안마다 그림 한 장 = 위에서 본 개념(왼쪽) + 눈높이 느낌(오른쪽, 개념 블록을 판독 지형 위에 얹어 그림)."""
import sys, math, textwrap
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
import v0_눈높이 as V
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(C.HERE/'판독_바람.npz'); X0, Z0 = [int(v) for v in d['box'][:2]]
HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); VY = d['vy'].astype(np.int32); RGB = d['rgb']; ART = d['art']
WET = WY > HG
HR = np.where(WET, HG, np.maximum(HG, VY)); WT = np.where(WET, WY, -999)
def g(x, z): return int(HG[int(z)-Z0, int(x)-X0])
def noise1(n, s, seed):
    v = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(n), s, mode='wrap'); return v/(v.std()+1e-9)
def field(shape, s, seed):
    v = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), s); return v/(v.std()+1e-9)

# ================= 안 A: 흙 탑 군락(흰개미 언덕 들)
def idea_A():
    V_ = {}; rng = np.random.default_rng(31)
    ART_d = nd.binary_dilation(ART, iterations=8)
    cen = []
    spec = [(22, 6.0)]*1+[(19, 5.5)]*2+[(13, 4.2)]*7+[(8, 3.0)]*12+[(5, 2.2)]*10
    for h, R in spec:
        for _ in range(400):
            # 무리 셋(크기 다르게)으로 모임: 중심점 셋 둘레에 흩음
            c0 = [(5470, 2480, 70), (5560, 2545, 45), (5395, 2555, 35)][rng.choice(3, p=[0.55, 0.28, 0.17])]
            x = c0[0]+rng.normal(0, c0[2]*0.6); z = c0[1]+rng.normal(0, c0[2]*0.45)
            if WET[int(z)-Z0, int(x)-X0] or ART_d[int(z)-Z0, int(x)-X0]: continue
            if all(math.hypot(x-a, z-b) > R+r+3 for a, b, r, _ in cen): break
        cen.append((x, z, R, h))
    for i, (x, z, R, h) in enumerate(cen):
        h = int(h*rng.uniform(0.85, 1.2)); g0 = g(x, z); lx, lz = rng.normal(0, 0.12, 2)
        an = noise1(24, 2, 100+i)
        for k in range(h+1):
            t = k/h; r = R*(1-t)**0.75+0.6
            cx, cz = x+lx*k, z+lz*k
            for xx in range(int(cx-r-2), int(cx+r+3)):
                for zz in range(int(cz-r-2), int(cz+r+3)):
                    a = (math.degrees(math.atan2(zz-cz, xx-cx)) % 360)/15
                    rr = r*(1+0.22*an[int(a) % 24])
                    if (xx+0.5-cx)**2+(zz+0.5-cz)**2 <= rr*rr:
                        gb = g(xx, zz)
                        for y in range(gb+1, g0+1+k): V_.setdefault((xx, y, zz), (0, 0, 0))
                        V_[(xx, g0+1+k, zz)] = [(128, 94, 66), (142, 107, 80), (110, 80, 58)][((g0+k)//3+i) % 3]
        for (x2, y2, z2), c in list(V_.items()):
            if c == (0, 0, 0): V_[(x2, y2, z2)] = (120, 88, 62)
        if h >= 12:  # 밑동 굴 입구 둘
            for s in (0, 1):
                ang = rng.uniform(0, 2*math.pi); ex, ez = int(x+math.cos(ang)*(R+0.3)), int(z+math.sin(ang)*(R+0.3))
                for dy in (1, 2):
                    for o in (0, 1): V_[(ex+o, g0+dy, ez)] = (28, 22, 18)
    info = dict(탑=len(cen), 큰탑=sum(1 for c in cen if c[3] >= 19), 블록=len(V_))
    return V_, info, [(x, z) for x, z, R, h in cen if h >= 13]

# ================= 안 B: 버려진 산울타리 미로 정원
def idea_B():
    V_ = {}; rng = np.random.default_rng(47)
    cx0, cz0, cs, nx, nz = 4672, 2192, 7, 22, 18
    seen = np.zeros((nz, nx), bool); walls = set()
    for i in range(nz+1):
        for j in range(nx): walls.add(('h', i, j))
    for i in range(nz):
        for j in range(nx+1): walls.add(('v', i, j))
    st = [(nz//2, nx//2)]; seen[st[0]] = True
    while st:
        i, j = st[-1]; nb = [(a, b) for a, b in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)) if 0 <= a < nz and 0 <= b < nx and not seen[a, b]]
        if not nb: st.pop(); continue
        a, b = nb[rng.integers(len(nb))]; seen[a, b] = True; st.append((a, b))
        if a != i: walls.discard(('h', max(a, i), j))
        else: walls.discard(('v', i, max(b, j)))
    for k in range(int(len(walls)*0.10)):       # 고리 몇 개(막다른 길만 있지 않게) + 무너진 곳
        w = list(walls)[rng.integers(len(walls))]
        if 0 < w[1] < (nz if w[0] == 'h' else nz-1) and 0 < w[2] < (nx-1 if w[0] == 'h' else nx): walls.discard(w)
    for gate in (('v', 3, 0), ('v', 13, nx), ('h', nz, 6)): walls.discard(gate)
    WX = field((nz*cs+40, nx*cs+40), 26, 5)*13.0; WZ = field((nz*cs+40, nx*cs+40), 26, 6)*13.0
    ca, sa = math.cos(math.radians(23)), math.sin(math.radians(23)); Wm, Hm = nx*cs/2, nz*cs/2
    bn = noise1(36, 2, 8)
    def warp(u, v):                          # 격자를 23° 돌리고 큰 물결로 휨 → 곧은 벽·네모 윤곽 없음
        iu, iv = int(min(max(v, 0), WX.shape[0]-1)), int(min(max(u, 0), WX.shape[1]-1))
        du, dv = u-Wm, v-Hm
        return cx0+Wm+du*ca-dv*sa+WX[iu, iv], cz0+Hm+du*sa+dv*ca+WZ[iu, iv]
    def inside(u, v):                        # 바깥 울타리는 들쭉날쭉 무너짐: 둥근 덩이 밖 벽은 뺌
        du, dv = (u-Wm)/Wm, (v-Hm)/Hm; a_ = (math.degrees(math.atan2(dv, du)) % 360)/10
        return math.hypot(du, dv) <= 1.05+0.13*bn[int(a_) % 36]
    pcx, pcz = warp(nx*cs/2, nz*cs/2)
    hcut = field((400, 400), 6, 9)
    for w in walls:
        if w[0] == 'h': a0, a1 = (w[2]*cs, w[1]*cs), ((w[2]+1)*cs, w[1]*cs)
        else: a0, a1 = (w[2]*cs, w[1]*cs), (w[2]*cs, (w[1]+1)*cs)
        if not inside((a0[0]+a1[0])/2, (a0[1]+a1[1])/2): continue
        for t in np.linspace(0, 1, cs*3):
            x, z = warp(a0[0]+(a1[0]-a0[0])*t, a0[1]+(a1[1]-a0[1])*t); xi, zi = int(round(x)), int(round(z))
            if math.hypot(xi-pcx, zi-pcz) < 11: continue
            hv = hcut[(zi-cz0+50) % 400, (xi-cx0+50) % 400]
            hh = 0 if hv < -1.3 else (1 if hv < -0.8 else 3)
            g0 = g(xi, zi)
            for y in range(g0+1, g0+1+hh): V_[(xi, y, zi)] = (52, 92, 38) if (xi*7+zi*3+y) % 5 else (74, 118, 50)
    # 가운데 무너진 정자(이끼 석재) + 마른 분수
    g0 = g(pcx, pcz)
    for xx in range(int(pcx)-5, int(pcx)+6):
        for zz in range(int(pcz)-5, int(pcz)+6): V_[(xx, g0+1, zz)] = (120, 125, 110)
    for (ox, oz) in ((-4, -4), (4, -4), (-4, 4), (4, 4), (0, -4), (-4, 0)):
        hh = 6 if (ox, oz) not in ((4, 4),) else 2
        for y in range(g0+2, g0+2+hh): V_[(int(pcx)+ox, y, int(pcz)+oz)] = (150, 152, 140)
    for xx in range(int(pcx)-5, int(pcx)+2):
        for zz in range(int(pcz)-5, int(pcz)+6): V_[(xx, g0+8, zz)] = (95, 110, 80)
    for xx in range(int(pcx)-1, int(pcx)+2):
        for zz in range(int(pcz)-1, int(pcz)+2): V_[(xx, g0+2, zz)] = (160, 160, 150)
    info = dict(방=nx*nz, 크기=f'약 {nx*cs}×{nz*cs}', 벽칸=len(walls), 블록=len(V_), 정자=[int(pcx), int(pcz)])
    return V_, info, [(pcx, pcz)]

# ================= 안 C: 흰 석회 계단 샘
def idea_C():
    V_ = {}; sx, sz = 5072, 2364
    GS = nd.gaussian_filter(np.where(HG < 120, HG, 88).astype(float), 8)
    base = 96; tier_h = 1
    tf = field((300, 300), 5, 12)
    for x in range(4950, 5200):
        for z in range(2320, 2500):
            if HG[z-Z0, x-X0] >= 120: continue
            s = math.hypot((x-sx)/1.35, z-sz)+3.0*tf[z-2320+50, x-4950+50]
            if s > 70: continue
            tier = int(s/7.8); g0 = g(x, z)
            T = int(round(GS[z-Z0, x-X0]+10*(1-tier/9.0)))   # 맨 끝 단이 둘레 땅과 만나게(벽 없이)
            if T <= g0: continue
            s2 = math.hypot((x+1-sx)/1.35, z+1-sz)+3.0*tf[z+1-2320+50, x+1-4950+50]
            rim = int(s2/7.8) != tier or (s % 7.8) > 6.6
            for y in range(g0+1, T): V_[(x, y, z)] = (214, 214, 206)
            if rim: V_[(x, T, z)] = (236, 236, 230)
            else: V_[(x, T-1, z)] = (214, 214, 206); V_[(x, T, z)] = (95, 190, 205)
    # 벼랑에서 나오는 샘 줄기(폭 2)
    for z in range(sz-6, sz+1):
        for x in (sx, sx+1):
            top = g(x, z)
            for y in range(int(GS[z-Z0, x-X0])+10, min(top, 132)): V_[(x, y, z)] = (110, 175, 220)
    info = dict(단=10, 맨위Y=max(y for (_, y, _), c in V_.items() if c != (110, 175, 220)), 블록=len(V_))
    return V_, info, [(sx, sz)]

# ================= 안 D: 거미줄 그늘 골
def idea_D():
    V_ = {}; rng = np.random.default_rng(77)
    x0, z0, x1, z1 = 4640, 1840, 4770, 1995
    floor = [(x, z) for x in range(x0, x1) for z in range(z0, z1) if HG[z-Z0, x-X0] < 125 and not WET[z-Z0, x-X0]]
    fl = set(floor); trees = []
    for _ in range(600):
        x, z = floor[rng.integers(len(floor))]
        if all(math.hypot(x-a, z-b) > 9 for a, b, _ in trees): trees.append((x, z, int(rng.integers(6, 13))))
        if len(trees) >= 16: break
    for x, z, h in trees:
        g0 = g(x, z)
        for y in range(g0+1, g0+1+h): V_[(x, y, z)] = (58, 44, 30)
        for _ in range(2):
            ang = rng.uniform(0, 2*math.pi); L_ = rng.integers(2, 5); y = g0+h-rng.integers(0, 3)
            for s in range(1, L_+1): V_[(int(x+math.cos(ang)*s), y+s//2, int(z+math.sin(ang)*s))] = (58, 44, 30)
    # 거미줄 가닥: 나무 끝 → 가까운 벼랑 벽(땅이 12칸↑ 높은 칸)
    for x, z, h in trees:
        g0 = g(x, z)
        for _ in range(3):
            for _ in range(60):
                ang = rng.uniform(0, 2*math.pi); dist = rng.uniform(6, 22)
                wx, wz = int(x+math.cos(ang)*dist), int(z+math.sin(ang)*dist)
                if HG[wz-Z0, wx-X0] > g0+12: break
            else: continue
            wy = g0+h+rng.integers(-2, 6)
            for t in np.linspace(0, 1, int(dist*1.6)):
                if rng.random() < 0.25: continue
                yy = int(round(g0+h-1+(wy-g0-h+1)*t-2.5*math.sin(math.pi*t)))
                px_, pz_ = int(round(x+(wx-x)*t)), int(round(z+(wz-z)*t))
                if HG[pz_-Z0, px_-X0] >= yy or HG[pz_-Z0, px_-X0] >= 175: break     # 벼랑 면에 닿으면 멈춤(돌 속·고원 윗면 칸에 넣지 않음)
                V_.setdefault((px_, yy, pz_), (232, 232, 236))
    # 알주머니(흰 덩이)와 막다른 굴 입구(북쪽 끝 벽 밑)
    for _ in range(9):
        x, z = floor[rng.integers(len(floor))]; g0 = g(x, z)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for dy in (1, 2):
                    if abs(dx)+abs(dz)+dy < 4: V_[(x+dx, g0+dy, z+dz)] = (240, 238, 228)
    gx, gz = 4718, 1930                     # 가장 좁은 곳 동쪽 벼랑 밑
    for dz in range(-2, 3):
        for dy in range(1, 6): V_[(gx+1, g(gx-2, gz)+dy, gz+dz)] = (18, 16, 16)
    info = dict(마른나무=len(trees), 블록=len(V_), 굴입구=[gx, g(gx, gz)+1, gz])
    return V_, info, [(gx, gz)]

IDEAS = [
 ('A', '흙 탑 군락 — 흰개미 언덕 들', idea_A, (5300, 2390, 5700, 2640), ((5318, 2560), 335, 2),
  ['자리: 고원 남쪽 들 띠 동쪽 x5330–5650 z2400–2620(Y72–85, 평지·풀, 고원 벼랑에서 150칸↑ 떨어짐).',
   '모양: 흙·진흙 탑 32개를 크기 다르게 세 무리로(높이 22 하나, 19 둘, 13 일곱, 8 열둘, 5 열). 밑이 넓고 위로 갈수록 가늘며 울퉁불퉁, 조금씩 기욺. 재질: 거친 흙·굳은 진흙·진흙 벽돌 줄(사막 테라코타·버섯바위와 다른 갈색 흙).',
   '탐험: 큰 탑 밑동마다 굴 입구 둘 → 땅속 굴이 탑끼리 이어지고, 가장 큰 탑 속 "여왕 방"에 보상. 겉은 탑 꼭대기에 올라 둘레를 내려다보는 자리.',
   '참고 원리: 젤다 야숨 "멀리서 보이는 실루엣 무리가 발길을 당김 → 가까이 가면 굴 입구가 보이며 정보가 단계적으로 드러남". 엘든 링 "지하로 이어지는 작은 던전 입구가 들판 지형 속에 숨어 있음".'],
 ),
 ('B', '버려진 산울타리 미로 정원', idea_B, (4600, 2120, 4900, 2380), ((4565, 2100), 39, -20),
  ['자리: 서·남 고원 사이 남쪽 골 x4670–4830 z2190–2320(Y70–90 완만한 풀밭). 내려다보는 자리 = 이미 갈 수 있는 서 고원 남동 끝 벼랑 위(새 길 없음).',
   '모양: 옛 고원 사람들이 가꾸던 산울타리 미로(약 154×126, 방 396). 벽 = 참나무·짙은 참나무 잎 3칸, 곳곳 무너져 1칸·0칸. 격자 미로를 23° 돌리고 큰 물결로 휘어 곧은 벽·네모 윤곽 없게, 바깥 울타리는 들쭉날쭉 무너져 들머리가 여럿. 가운데 이끼 석재 정자(지붕 반쯤 무너짐)·마른 분수.',
   '탐험: 고원 위에서 내려다보면 미로 길이 보임 → 기억해서 내려가 풂. 정자 밑 보상, 막다른 길 몇 곳에 작은 보상(빈 막다른 길 줄이기).',
   '참고 원리: 젤다 왕눈 "높은 곳에서 먼저 보고 기억한 다음 내려가서 푸는 구조". 엘든 링 "목표(정자 지붕)는 보이는데 가는 길이 바로 보이지 않아 돌아가게 함".'],
 ),
 ('C', '흰 석회 계단 샘', idea_C, (4950, 2300, 5200, 2500), ((5078, 2452), 266, 9),
  ['자리: 남 고원 남쪽 벼랑 발치 x5000–5150 z2340–2440(벼랑 발치 Y84–90). 벼랑에서 나오는 샘 줄기 하나(폭 2)가 흰 석회 계단을 타고 내려와 들로 퍼짐.',
   '모양: 방해석(석회) 계단 웅덩이 10단, 단마다 1칸씩 낮아지는 얕은 물웅덩이(수심 1)와 흰 테두리. 단 경계를 잡음으로 굽혀 동심 고리처럼 보이지 않게. 단 10, 맨 위는 벼랑 발치 땅 +10(약 Y104), 맨 끝 단은 둘레 땅과 같은 높이(벽 없음).',
   '탐험: 멀리서도 하얀 계단이 보이는 "쉼터·물 받는 곳". 맨 위 샘 뒤 벼랑 틈(얕은 굴 10칸, 고원 윗면과 안 이어짐)에 보상. 밤에는 웅덩이 가장자리 발광 이끼.',
   '참고 원리: 젤다 야숨 "색이 다른 땅이 멀리서 눈에 띄면 들르게 됨(색 대비 랜드마크)" + "쉼터는 길이 모이는 곳에". 엘든 링 "탐험 사이 숨 고르는 안전한 장소"의 구조만.'],
 ),
 ('D', '거미줄 그늘 골', idea_D, (4600, 1800, 4800, 2020), ((4705, 1899), 92, -38),
  ['자리: 서·중앙 고원 사이 좁은 골 x4650–4760 z1840–1990(폭 25–60, 바닥 Y84–108, 양쪽 벼랑 Y130↑, 하루 대부분 그늘). 위로 기존 다리가 지나감(쓰지 않음).',
   '모양: 마른 짙은 참나무 줄기 16그루, 나무 끝에서 벼랑으로 늘어진 거미줄 가닥, 벽 밑 흰 알주머니 9, 가장 좁은 곳 동쪽 벼랑 밑 막다른 굴 입구(4719,118,1930, 굴 30칸, 고원 윗면까지 100칸↑ 남김).',
   '탐험: 이미 있는 고원 사이 다리(Y222) 위나 골 어귀에서 흰 줄이 먼저 보여 "위험한 곳"을 알리고 들어갈지 고르게 함(다리에서 골로 내려가는 길은 만들지 않음, 골은 남·북 어귀로만 들어감). 굴 끝 고치 방에 큰 보상.',
   '참고 원리: 엘든 링 "위험 신호를 먼저 보여 주고 플레이어가 고르게 하는 곁가지 장소, 위험이 큰 만큼 보상도 큼". 젤다 "그늘·어둠으로 분위기를 바꿔 지역 경계를 느끼게 함".'],
 ),
]
outs = []
for key, title, fn, (a, b, c, e), (cxz, yaw, pit), notes in IDEAS:
    VX, info, marks = fn()
    k = 2 if (c-a) <= 260 else 1.6
    base = C.shade_rgb(RGB, VY)[b-Z0:e-Z0, a-X0:c-X0].astype(np.float32)
    topc = {}
    for (x, y, z), col in VX.items():
        if a <= x < c and b <= z < e and ((x, z) not in topc or y > topc[(x, z)][0]): topc[(x, z)] = (y, col)
    for (x, z), (y, col) in topc.items(): base[z-b, x-a] = col
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((int((c-a)*k), int((e-b)*k)), Image.NEAREST)
    cx, cz = cxz; gy = int(HR[cz-Z0, cx-X0]); ey = max(gy, int(HR[cz-Z0-3:cz-Z0+4, cx-X0-3:cx-X0+4].max()))
    if key == "D": ey = gy = 222   # 이미 있는 고원 사이 다리(Y222, z1893) 남쪽 난간에서 내려다본 눈(그리개가 다리 밑을 못 비워 몇 칸 남쪽에 둠)
    cam = (cx+0.5, ey+1+1.62, cz+0.5)      # 둘레 7×7에서 가장 높은 땅 위 눈높이(가까운 턱이 화면을 가리지 않게)
    ev = V.render(HR, RGB, WT, (X0, Z0), cam, yaw, pit, VX, size=(760, 470), R=330, fog=520)
    lines = [l for t in notes for l in textwrap.wrap(t, 98)]
    W_ = im.size[0]+40+780; H_ = max(im.size[1], 470)+70+20*len(lines)
    can = Image.new('RGB', (W_, H_), 'white'); can.paste(im, (40, 40)); can.paste(ev, (im.size[0]+60, 40)); dr = ImageDraw.Draw(can)
    P = lambda x, z: (40+(x-a)*k, 40+(z-b)*k)
    for x in range((a//50+1)*50, c, 50): dr.text((P(x, b)[0]-14, 20), str(x), fill='black', font=FS)
    for z in range((b//50+1)*50, e, 50): dr.text((0, P(a, z)[1]-8), str(z), fill='black', font=FS)
    p = P(cx, cz); dr.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill='yellow', outline='black')
    ang = math.radians(yaw); dr.line([p, (p[0]+40*math.cos(ang), p[1]+40*math.sin(ang))], fill='yellow', width=3)
    f3 = ((yaw-90+180) % 360)-180
    dr.text((10, 2), f'안 {key}  {title}', fill='black', font=FB)
    dr.text((im.size[0]+60, 18), f'눈높이 느낌(개념 블록) — /tp @s {cx} {gy+1} {cz}  F3 yaw {f3:.0f}°, 노란 점·화살표', fill=(150, 0, 0), font=FS)
    for i, t in enumerate(lines): dr.text((10, max(im.size[1], 470)+52+20*i), t, fill='black', font=FS)
    fn_ = C.PV/f'설계시안_바람밑새안_{key}.png'; can.save(fn_)
    outs.append(dict(안=key, 이름=title, 수치=info, 그림=str(fn_), tp=[cx, gy+1, cz], F3=round(f3)))
    print(key, title, info, 'tp', cx, gy+1, cz, 'F3', round(f3))
import json
json.dump(outs, open(C.HERE/'바람밑새안.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
