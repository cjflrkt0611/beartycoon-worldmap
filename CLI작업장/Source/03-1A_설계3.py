"""03-1A 3차 수정 설계: 능선 마루 → 골짜기 깎기 → 노이즈 → 해안 띠(2.7, 해안에서 175 안) → 함정 골·구덩이 메우기.
월드는 열지 않는다. 판독 자료(Editing/03-1A_*.npy, 03-1A_현황.npz)와 참고/ 사본만 읽는다.
출력: Editing/03-1A_설계높이.npy (핵심+확장 전체, int16 [2048,6000]), Editing/03-1A_설계높이_핵심.npy,
      Editing/03-1A_보존마스크3.npz, Editing/03-1A_설계수치.json, Editing/03-1A_설계높이_2차.npy(비교용 2차 결과 사본)
실행: python -I Source/03-1A_설계3.py   (그림·동선은 03-1A_검수3.py)
"""
from pathlib import Path
import json, heapq, shutil
import numpy as np
from scipy import ndimage as ndi

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; RF = WS/'참고'
z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(np.int32); cls = z['cls']; sea = z['sea']; lava = z['lava']
fl = z['fluid'].astype(np.int32); wet = fl > g0
dsea = z['dsea'].astype(float)
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
land = ~sea
OUT = {}
if not (ED/'03-1A_설계높이_2차.npy').exists():
    shutil.copy(ED/'03-1A_설계높이.npy', ED/'03-1A_설계높이_2차.npy')

# ======================= 보존 마스크 (2차 + 참고 자료 대조 보정) =======================
P = {}
names2 = ['화산 원뿔(Y≥90)+24', '용암·미니화산+16', '황혼 운석호(수면Y72)+32', '기타 내륙수(하천·습지)+16', '황혼 사당·충돌구 인공부+32',
          '툰드라 성채 부지+24', '얼음 칼날(얼음, Y≥120)+12', '바람 고원 정상(Y≥222)+8', '3차 산맥 능선띠 ±60', '인공 재질(길·다리·패드 등)+4']
for i, n in enumerate(names2):
    P[n] = z[f'mask_{i}'].copy()
def disk(m_x, m_z, r):
    return (XX-m_x)**2+(ZZ-m_z)**2 <= r*r
def dil(m, r):
    return ndi.distance_transform_edt(~m) <= r
# (1) 거대 얼음 칼날 8개: 밑동 점 기준, 기울어 뻗는 수평 거리(길이·cos 기울기)+폭+12 원판. 방향을 몰라 원판으로 둔다.
blades = json.load(open(RF/'거대얼음칼날.json', encoding='utf8'))
bm = np.zeros((H, W), bool); blade_rows = []
for b in blades:
    x, y, zc = b.get('ground') or b.get('A')
    tilt = b.get('tilt', 0)
    r = int(b['length']*np.cos(np.radians(tilt)) + b['width'] + 12) if tilt else int(b['length']*0.8 + b['width'] + 12)
    if b['kind'].startswith('기준'):          # 통로형: A→B 선분 ±폭+12
        bx, by, bz = b['B']
        t = np.clip(((XX-x)*(bx-x)+(ZZ-zc)*(bz-zc))/((bx-x)**2+(bz-zc)**2), 0, 1)
        m = np.hypot(XX-(x+t*(bx-x)), ZZ-(zc+t*(bz-zc))) <= b['width']+12
    else:
        m = disk(x, zc, r)
    blade_rows.append(dict(밑동=[x, y, zc], 반경=r, 기존마스크포함=bool(P['얼음 칼날(얼음, Y≥120)+12'][zc, x] or z['preserve'][zc, x]),
                           새로추가칸=int((m & ~z['preserve']).sum())))
    bm |= m
P['거대 얼음 칼날 8개(참고 json) 원판'] = bm
# (2) 3차 보행 트랙(연결고원·W고원상부·쉼터) +4
tm = np.zeros((H, W), bool); track_rows = {}
for f in ['track_연결고원.json', 'track_W고원상부.json', 'track_연결고원_쉼터.json']:
    a = np.array(json.load(open(RF/f, encoding='utf8'))); a = a[a[:, 1] < H]
    tm[a[:, 1], a[:, 0]] = True
    track_rows[f] = dict(점=len(a), X=[int(a[:, 0].min()), int(a[:, 0].max())], Z=[int(a[:, 1].min()), int(a[:, 1].max())],
                         기존마스크안비율=round(float(z['preserve'][a[:, 1], a[:, 0]].mean()), 3))
P['3차 보행 트랙(참고 json)+4'] = dil(tm, 4)
# (3) 3차 산맥 능선: 참고 02R3_QA자료.zip 산맥.json spine은 (4555,370)→…→끝 패드 (4752,1262)에서 끝난다.
#     2차 R3는 다리 남단 (4752,1355)까지 늘려 ±60을 잡았다 → 다리 남쪽(NW 벽 앞 Z1300–1415)까지 띠가 덮여 그 앞 올림을 눌렀다.
#     spine 기준(끝 패드까지)으로 띠를 다시 잡고, 다리는 NW다리.json(X4752 Z1270–1349 폭7) + 인공 재질 마스크로 지킨다.
import zipfile
_zf = zipfile.ZipFile(RF/'02R3_QA자료.zip')
_sp = [n for n in _zf.namelist() if n.encode('cp437').decode('utf8', 'ignore').startswith('산맥')]
SPINE = [(p[0], p[1]) for p in json.loads(_zf.read(_sp[0]).decode('utf8'))['spine']]
_win = (slice(200, 1500), slice(4400, 4950))
_r3 = np.full((H, W), 1e9)
_X, _Z = XX[_win].astype(float), ZZ[_win].astype(float)
for (x1, z1), (x2, z2) in zip(SPINE[:-1], SPINE[1:]):
    vx, vz = x2-x1, z2-z1; t = np.clip(((_X-x1)*vx+(_Z-z1)*vz)/(vx*vx+vz*vz), 0, 1)
    _r3[_win] = np.minimum(_r3[_win], np.hypot(_X-(x1+t*vx), _Z-(z1+t*vz)))
band_ref = _r3 <= 60
OUT['3차능선띠_대조'] = dict(참고spine=SPINE, 이차칸수=int(P['3차 산맥 능선띠 ±60'].sum()), 보정칸수=int(band_ref.sum()),
                         이차에만있던칸=int((P['3차 산맥 능선띠 ±60'] & ~band_ref).sum()), 보정에만있는칸=int((band_ref & ~P['3차 산맥 능선띠 ±60']).sum()))
P['3차 산맥 능선띠 ±60'] = band_ref
P['NW 다리(참고 json) ±(폭/2+6)'] = (np.abs(XX-4752) <= 3+6) & (ZZ >= 1270-6) & (ZZ <= 1349+6)
# (4) C1 접촉부 고원 벽면: 정상(Y≥222)이 아닌 벽면 칸(Y<222)은 C1 접촉 상자 안에서만 마스크에서 풀어 '올림만' 허용한다.
#     풀지 않으면 어깨와 벽 사이에 폭 2, 깊이 50+ 틈(함정 골)이 남는다. 정상면(Y≥222)은 그대로 보존.
CONTACT = ((XX >= 4774) & (XX <= 4836) & (ZZ >= 1434) & (ZZ <= 1520)) | ((XX >= 5274) & (XX <= 5336) & (ZZ >= 1404) & (ZZ <= 1490))
freed = P['바람 고원 정상(Y≥222)+8'] & CONTACT & (g0 < 222)
P['바람 고원 정상(Y≥222)+8'] = P['바람 고원 정상(Y≥222)+8'] & ~freed
OUT['C1접촉_벽면_올림허용칸'] = int(freed.sum())
pres = np.zeros((H, W), bool)
for m in P.values():
    pres |= m
pres |= sea
PLAT = P['바람 고원 정상(Y≥222)+8']
own = np.load(RF/'01_owner_W05.npz')['mask'][:H, :W]
OUT['보존마스크_대조'] = dict(칼날=blade_rows, 트랙=track_rows,
                         칸수={k: int(m.sum()) for k, m in P.items()})

# ======================= 노이즈 =======================
rng = np.random.default_rng(3103)
def vnoise(wl):
    gh, gw = H//wl+3, W//wl+3
    base = rng.standard_normal((gh, gw))
    zz = ndi.zoom(base, wl, order=3)[:H, :W]
    return zz/np.abs(zz).max()
n24, n48, n96, n160, n320 = vnoise(24), vnoise(48), vnoise(96), vnoise(160), vnoise(320)
wx, wz = vnoise(140), vnoise(140)

# ======================= 능선 함수 =======================
def make_prof(cw, segs):
    """마루 둥글기 cw(블록) + 구간별 (길이, 경사 1:s). 반환 drop(r)."""
    s0 = segs[0][1]
    def f(r):
        out = np.where(r < cw, r*r/(2*cw*s0), cw/(2*s0))
        acc_r = cw; acc_d = 0.0
        rr = np.maximum(r-cw, 0)
        for L, s in segs:
            take = np.clip(rr-(acc_r-cw), 0, L)
            out = out + take/s
            acc_r += L
        return out
    return f
PROF_MAIN = make_prof(10, [(100, 1.25), (110, 1.6), (1e9, 2.2)])      # E1 주능선: 위쪽 가파르고 아래로 완만(오목 단면)
PROF_NARROW = make_prof(12, [(75, 1.12), (70, 1.9), (1e9, 3.2)])      # C1: 마루 폭 수십, 양옆 급
PROF_SPUR = make_prof(7, [(80, 1.35), (120, 1.9), (1e9, 3.2)])        # 지릉
PROF_HILL = make_prof(14, [(60, 1.5), (100, 2.4), (1e9, 3.6)])        # 확장층 구릉

def segfield(pts, X, Z):
    """폴리라인까지 거리 r, 마루 높이 yc (제어점 사이 smoothstep → 봉우리·안부가 둥글다)"""
    rbest = np.full(X.shape, 1e9); yc = np.zeros(X.shape)
    for (x1, z1, y1), (x2, z2, y2) in zip(pts[:-1], pts[1:]):
        vx, vz = x2-x1, z2-z1; L2 = vx*vx+vz*vz
        t = np.clip(((X-x1)*vx+(Z-z1)*vz)/L2, 0, 1)
        r = np.hypot(X-(x1+t*vx), Z-(z1+t*vz))
        y = y1+(y2-y1)*(t*t*(3-2*t))
        sel = r < rbest
        rbest = np.where(sel, r, rbest); yc = np.where(sel, y, yc)
    return rbest, yc

def ridge_field(ridges, box, warp=16, north_k=1.0):
    zs, xs = box
    X, Z = XX[zs, xs].astype(float), ZZ[zs, xs].astype(float)
    Xw = X + warp*wx[zs, xs]; Zw = Z + warp*wz[zs, xs]
    kvar = 1.0 + 0.22*n160[zs, xs]                       # 구간별 사면 폭 변화
    out = np.full(X.shape, -1e9)
    for item in ridges:
        pts, prof = item[:2]
        sk, nk = (item[2] if len(item) > 2 else (1.0, 1.0))    # 남쪽·북쪽 사면 배율(클수록 가파름)
        r, yc = segfield(pts, Xw, Zw)
        # 능선 아래(남쪽)인지: 같은 X에서 가장 가까운 마루점의 Z보다 큰가 (능선이 대체로 동서 방향)
        zc_ = np.interp(Xw, [p[0] for p in pts], [p[1] for p in pts]) if pts[0][0] < pts[-1][0] else Zw*0
        side = np.where(Zw > zc_, sk, nk)
        out = np.maximum(out, yc-prof(r*side/kvar))
    return out

def valley_cut(h, valleys, box):
    """골짜기: 바닥선 f(t) + U 단면(바닥 폭 wf, 옆 1:sv). 머리(높은 쪽)는 V, 아래로 갈수록 U로 넓어진다."""
    zs, xs = box
    X, Z = XX[zs, xs].astype(float), ZZ[zs, xs].astype(float)
    Xw = X + 8*wx[zs, xs]; Zw = Z + 8*wz[zs, xs]
    for v in valleys:
        pts, wf_head, wf_mouth, sv = v[:4]
        reach = v[4] if len(v) > 4 else 70                  # 골 영향 반경(바닥 가장자리에서). 그 밖은 깎지 않는다
        maxcut = v[5] if len(v) > 5 else 1e9                # 최대 깎는 깊이(수로형 골: 사면을 무너뜨리지 않게)
        r, f = segfield([(x, zc, y) for x, zc, y in pts], Xw, Zw)
        # 머리→어귀 진행도: 바닥 높이로 근사 (높을수록 머리)
        fy = np.array([p[2] for p in pts]); pr = np.clip((fy.max()-f)/max(fy.max()-fy.min(), 1), 0, 1)
        wf = wf_head + (wf_mouth-wf_head)*pr
        u = np.where(r < wf, 3.0*(r/np.maximum(wf, 1))**2, 3.0+(r-wf)/sv)
        u = u + np.clip((r-wf)/25, 0, 1)*(6*n48[zs, xs]+5*n96[zs, xs]+2*n24[zs, xs])   # 골 옆 사면이 평면이 되지 않게
        w = np.clip(1-(r-wf-reach*0.6)/(reach*0.4), 0, 1); w = w*w*(3-2*w)
        # 어귀(마지막 점) 너머는 깎지 않는다: 끝점 둘레 원뿔 구덩이 방지. 15블록에 걸쳐 0으로
        (x1, z1, _), (x2, z2, _) = pts[-2], pts[-1]
        vx, vz = x2-x1, z2-z1; L = np.hypot(vx, vz)
        over = ((Xw-x1)*vx+(Zw-z1)*vz)/(L*L) - 1.0
        w = w*np.clip(1-over*L/15.0, 0, 1)
        h = h - np.minimum(w*np.maximum(h-(f+u), 0), maxcut)
    return h

def smin(a, b, k=10.0):
    hh = np.clip(0.5+0.5*(b-a)/k, 0, 1)
    return b*(1-hh)+a*hh-k*hh*(1-hh)

def coast_band(d, wb=25, whb=150, env=1.0):
    """설정집 2.7: 모래사장 wb(63→67), 해안 구릉대 whb(67→83). 그 안쪽은 '절벽 방지'용 1:env 포락선만(능선 상한 아님)."""
    t = np.clip((d-(wb+whb))/40, 0, 1)
    dw = d + t*(22*n96+10*n48)                            # 포락선 굴곡 → 해안 평행 직선 띠 방지
    c = np.where(d < wb, 63+4*d/wb, 67+16*np.clip((d-wb)/whb, 0, 1))
    return np.where(dw > wb+whb, 83+(dw-(wb+whb))/env, c)

# ======================= 핵심층 설계 =======================
# 주능선 E1 (3차 산맥 동사면 고개 → 서리봉 → 안부 → 백설봉(주봉) → 안부 → 빙등봉 → 북동 꼬리)
E1 = [(4846, 1068, 214), (4900, 1062, 232), (4948, 1060, 247), (5012, 1078, 214), (5092, 1092, 268),
      (5166, 1108, 212), (5232, 1124, 238), (5292, 1080, 200), (5338, 1010, 164), (5372, 940, 122), (5395, 880, 92)]
# 북사면 지릉(해안 쪽, 간격·길이 불규칙)
SPN = [[(4948, 1060, 240), (4968, 960, 186), (4985, 860, 132), (4992, 790, 96)],
       [(5092, 1092, 260), (5110, 990, 196), (5128, 900, 140), (5148, 830, 100)],
       [(5040, 1082, 214), (5050, 1010, 170), (5040, 950, 128)],
       [(5232, 1124, 230), (5246, 1040, 182), (5262, 975, 132)]]
# 남사면 지릉(분지 쪽): 백설봉 남릉 = 분지에서 오르는 등산로 능선
SPS = [[(5092, 1092, 262), (5086, 1170, 190), (5078, 1235, 118), (5070, 1268, 86), (5066, 1284, 76)],
       [(4948, 1060, 238), (4932, 1140, 168), (4920, 1210, 110), (4914, 1262, 84), (4912, 1284, 76)],
       [(5232, 1124, 228), (5250, 1190, 160), (5260, 1235, 104), (5266, 1262, 76)]]
# C1: NW 동쪽 벽 어깨 → C1 서봉 → 안부 → C1 동봉 → NE 서쪽 벽 어깨 (끝점은 벽 안쪽까지: 마스크 안이라 변경 없음)
C1 = [(4770, 1475, 216), (4808, 1470, 216), (4870, 1442, 226), (4955, 1408, 206), (5030, 1394, 190),
      (5108, 1402, 220), (5200, 1428, 205), (5300, 1452, 214), (5345, 1460, 214)]
# C1 북쪽 짧은 지릉(분지로)
SPC = [[(4870, 1442, 220), (4880, 1370, 150), (4888, 1320, 100), (4892, 1292, 78)],
       [(5108, 1402, 214), (5118, 1340, 150), (5124, 1302, 100), (5127, 1280, 77)],
       [(4955, 1412, 204), (4962, 1355, 150), (4966, 1318, 106), (4968, 1290, 78)],
       [(5200, 1428, 200), (5212, 1365, 146), (5220, 1322, 104), (5224, 1288, 77)],
       [(5030, 1396, 186), (5030, 1350, 140), (5032, 1315, 100)],
       # NW 동쪽 벽을 따라 북쪽으로 내려가는 어깨 지릉: 벽 밑을 골이 아니라 턱으로 받는다(2차 Z1420 함정 골 자리)
       [(4808, 1470, 218), (4800, 1435, 200), (4795, 1405, 176), (4792, 1385, 150)]]
# 동해안 낮은 구릉(NE 고원 북동 → 동해안)
EH = [(5578, 1345, 132), (5610, 1270, 126), (5635, 1200, 106), (5655, 1140, 88)]
# 골짜기: (바닥선[(X,Z,Y)], 머리 바닥폭, 어귀 바닥폭, 옆경사 1:sv)
VAL = [([(4905, 1010, 176), (4910, 900, 124), (4905, 790, 88), (4895, 690, 72)], 2, 14, 1.15),          # 서곡: 3차–서리봉 사이
       ([(5030, 1030, 186), (5048, 930, 130), (5065, 820, 86), (5070, 700, 70)], 3, 22, 1.2),           # 중곡(깊음)
       ([(5170, 1055, 196), (5190, 960, 140), (5210, 860, 96), (5225, 760, 72)], 2, 18, 1.2),           # 동곡
       ([(5300, 1050, 150), (5318, 960, 104), (5330, 880, 80)], 2, 10, 1.3),                           # 빙등봉 동쪽 얕은 골
       # 분지 배수 골(다리 골짜기 → 분지 → 북동 해안). 바닥 80→64. 좁은 수로만 깎는다(양옆 사면은 능선 단면이 만든다)
       ([(4860, 1300, 80), (4925, 1282, 79), (4980, 1262, 78), (5040, 1280, 78), (5095, 1258, 77), (5150, 1276, 77),
         (5210, 1250, 76), (5270, 1262, 76), (5330, 1226, 75), (5380, 1195, 74),
         (5465, 1085, 71), (5530, 975, 67), (5585, 905, 64)], 14, 26, 1.5, 85, 40),
       # 고원 사이 남쪽 띠(C1 남사면 발치 ↔ CENTRAL 북벽): 가운데가 높고 동서로 내려가는 골
       ([(5000, 1556, 118), (4905, 1552, 98), (4826, 1545, 82)], 4, 12, 1.3, 50),
       ([(5010, 1556, 118), (5150, 1560, 100), (5276, 1556, 84)], 4, 12, 1.3, 50),
       # C1 남사면 골
       ([(4940, 1432, 186), (4930, 1495, 138), (4922, 1540, 104)], 2, 8, 1.15, 55),
       ([(5170, 1440, 186), (5190, 1500, 138), (5205, 1548, 104)], 2, 8, 1.15, 55),
       # 분지 남쪽 작은 골(C1 북사면). 끝점은 배수 골 바닥(Y77–78)보다 낮게 그 안까지 뻗어 원뿔 구덩이가 생기지 않게 한다
       ([(4920, 1425, 196), (4925, 1360, 132), (4930, 1300, 92), (4935, 1272, 76)], 2, 9, 1.25),
       ([(4985, 1405, 178), (4990, 1340, 120), (4995, 1290, 84), (4998, 1268, 76)], 2, 10, 1.25),
       ([(5060, 1400, 186), (5062, 1340, 130), (5066, 1290, 86), (5068, 1262, 75)], 2, 9, 1.25),
       ([(5160, 1415, 196), (5175, 1345, 130), (5185, 1290, 86), (5188, 1262, 75)], 2, 10, 1.25),
       ([(5236, 1438, 196), (5245, 1370, 134), (5258, 1300, 90), (5262, 1262, 74)], 2, 9, 1.25),
       # E1 남사면 골(분지로)
       ([(5010, 1100, 196), (5005, 1180, 130), (5000, 1250, 86), (4998, 1275, 76)], 2, 12, 1.25),
       ([(5170, 1130, 200), (5175, 1200, 136), (5185, 1250, 88), (5188, 1272, 75)], 2, 12, 1.25),
       ([(4895, 1095, 180), (4890, 1170, 128), (4885, 1240, 92), (4880, 1290, 78)], 2, 10, 1.25),
       ([(5300, 1110, 178), (5320, 1170, 120), (5335, 1220, 82), (5345, 1240, 73)], 2, 10, 1.25)]
BRIDGE = [(4752, 1262, 0), (4752, 1355, 0)]

def core_design():
    box = (slice(650, 1720), slice(4650, 5900))
    rid = [(E1, PROF_MAIN, (1.15, 1.0)), (C1, PROF_NARROW, (1.0, 1.25)), (EH, PROF_HILL)] + [(s, PROF_SPUR) for s in SPN+SPS+SPC]
    f = np.full((H, W), -1e9)
    f[box] = ridge_field(rid, box, warp=14)
    # 노이즈: 고도가 높을수록 크게(낮은 자락에도 최소 35%). 능형(ridged) 잔골 무늬 + 중규모 기복
    amp = np.where(f > 72, np.maximum(np.clip((f-85)/90, 0, 1), 0.35), 0)
    rid_t = 1-2*np.abs(n48)                                 # 잔 지릉/잔골(파장 48 능형)
    f = f + amp*(4*rid_t + 1.5*n24 + 4*n48 + 7*n96 + 4*n320)
    f[box] = valley_cut(f[box], VAL, box)
    want = smin(f, coast_band(dsea), 8)
    # 가중: 3차 산맥 띠 동쪽만, 남쪽 고원 사이 골(Z1560+)은 0으로, 다리 골짜기 열기
    wz_ = np.clip((1640-ZZ)/80, 0, 1)
    corez = ((XX >= 4700) & (ZZ < 1720))*wz_
    bd = np.full((H, W), 1e9); r_, _ = segfield(BRIDGE, XX[box].astype(float), ZZ[box].astype(float)); bd[box] = r_
    wb_ = np.clip((bd-30)/200, 0, 1); wb_ = wb_*wb_*(3-2*wb_)
    zf = np.clip((1400-ZZ)/45, 0, 1)                        # 다리 골짜기(Z≤1360)만, NW 벽 어깨(Z≥1400)는 영향 없음
    wb_ = 1-(1-wb_)*zf
    return want, corez*wb_

# ======================= 확장층 설계 =======================
# 화산 북쪽: 낮은 설산 구릉 주능선(봉우리 5, 안부 사이) + 북쪽 지릉 + 사이 골
S0W = [(380, 612, 80), (545, 585, 104), (680, 590, 90), (820, 545, 126), (905, 520, 112), (965, 512, 142),
       (1060, 540, 110), (1180, 560, 128), (1300, 572, 150), (1420, 545, 116), (1530, 490, 104), (1620, 440, 82)]
S0W_SP = [[(965, 512, 136), (950, 430, 110), (930, 360, 86)], [(1300, 572, 144), (1290, 470, 112), (1282, 380, 88)],
          [(820, 545, 120), (800, 470, 96), (780, 410, 80)], [(1180, 560, 124), (1205, 470, 98)]]
S0W_VAL = [([(880, 535, 104), (870, 450, 84), (860, 370, 70)], 2, 10, 1.4),
           ([(1110, 548, 104), (1105, 470, 84), (1100, 440, 76)], 2, 8, 1.4),
           ([(1365, 560, 112), (1385, 470, 88), (1395, 400, 74)], 2, 12, 1.4),
           ([(740, 575, 86), (735, 500, 74)], 2, 8, 1.5)]

def ext_design(g):
    box = (slice(250, 900), slice(250, 1800))
    f = np.full((H, W), -1e9)
    f[box] = ridge_field([(S0W, PROF_HILL)] + [(s, PROF_SPUR) for s in S0W_SP], box, warp=14)
    amp = np.where(f > 66, np.maximum(np.clip((f-72)/50, 0, 1), 0.7), 0)
    f = f + amp*(3.5*(1-2*np.abs(n48)) + 3*n24 + 4*n48 + 6*n96)
    f[box] = valley_cut(f[box], S0W_VAL, box)
    wantw = smin(f, coast_band(dsea), 8)
    dvol = np.where((XX < 2000) & land, np.maximum(wantw-g, 0), 0)
    # 황혼 북쪽 만 해안: 깎기만. 상한 = 2.7 축소 단면 + 해안에 직각인 지릉·골 굴곡(가장 가까운 해안 점에서 뽑은 노이즈)
    _, (iz, ix) = ndi.distance_transform_edt(land, return_indices=True)
    corr = (0.65*n48[iz, ix] + 0.35*n96[iz, ix])            # 해안을 따라 변하고, 해안에 직각 방향으로는 일정 → 지릉·골
    corr = np.sign(corr)*np.abs(corr)**0.7
    d = dsea
    capt = np.where(d < 20, 63+4*d/20, 67+16*np.clip((d-20)/100, 0, 1))
    capt = np.where(d > 120, 83+(d-120)/2.0, capt)
    capt = capt + np.clip((d-20)/80, 0, 1)*14*corr + np.clip((d-6)/30, 0, 1)*(3.5*n24+5*n48)
    wx_t = np.clip((XX-2050)/80, 0, 1)*np.clip((3450-XX)/80, 0, 1)
    nz = np.clip((1000-ZZ)/150, 0, 1)*np.clip((320-dsea)/80, 0, 1)*land
    dlow = np.minimum(capt-g, 0)*wx_t*nz
    return dvol, dlow

# ======================= 마무리 =======================
def priority_fill(h, box, exits_extra):
    """구덩이 메우기(우선순위 범람). 창 가장자리·바다가 출구. 반환: 채운 높이(창)."""
    zs, xs = box
    a = h[zs, xs].astype(np.int32)
    hh, ww = a.shape
    filled = np.full(a.shape, 10**6, np.int32); done = np.zeros(a.shape, bool)
    seed = np.zeros(a.shape, bool); seed[0, :] = seed[-1, :] = seed[:, 0] = seed[:, -1] = True
    seed |= exits_extra[zs, xs]
    pq = [(int(a[i, j]), int(i), int(j)) for i, j in zip(*np.nonzero(seed))]
    heapq.heapify(pq)
    for v, i, j in pq:
        filled[i, j] = v
    while pq:
        v, i, j = heapq.heappop(pq)
        if done[i, j]:
            continue
        done[i, j] = True
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i+di, j+dj
            if 0 <= ni < hh and 0 <= nj < ww and not done[ni, nj]:
                nv = max(int(a[ni, nj]), v)
                if nv < filled[ni, nj]:
                    filled[ni, nj] = nv
                    heapq.heappush(pq, (nv, ni, nj))
    return filled

def escape(h, box, exits, climb=1):
    """걸어서 빠져나올 수 있는 칸: 이웃으로 오르기 ≤climb(내려가기는 제한 없음)만으로 바다·창 가장자리에 닿는 칸."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import breadth_first_order
    zs, xs = box
    a = h[zs, xs].astype(np.int32); hh, ww = a.shape; N = hh*ww
    idx = np.arange(N).reshape(hh, ww)
    src, dst = [], []
    for sl_a, sl_b in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sl_a, sl_b), (sl_b, sl_a)):
            ok = (a[q]-a[p]) <= climb                         # p → q 이동 가능
            # 역방향 그래프: q → p (출구에서 거꾸로 퍼짐)
            src.append(idx[q][ok]); dst.append(idx[p][ok])
    ex = np.zeros((hh, ww), bool); ex[0, :] = ex[-1, :] = ex[:, 0] = ex[:, -1] = True
    ex |= exits[zs, xs]
    src.append(np.full(int(ex.sum()), N)); dst.append(idx[ex])
    s = np.concatenate(src); d = np.concatenate(dst)
    G = coo_matrix((np.ones(len(s), np.int8), (s, d)), shape=(N+1, N+1)).tocsr()
    order = breadth_first_order(G, N, directed=True, return_predecessors=False)
    reach = np.zeros(N+1, bool); reach[order] = True
    return reach[:N].reshape(hh, ww)

def trap_slots(h, zone):
    """폭 8 미만·깊이 6 초과 골: 반경 4 원판 닫힘(closing) - 높이 > 6"""
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    c = ndi.grey_closing(h, footprint=fp)
    return (c-h > 6) & zone, c

def finish(g, d, boxes):
    h = g + d
    ch = np.abs(d) >= 0.5
    zone = ndi.binary_dilation(ch, iterations=4) & ~pres
    hr = np.round(h)
    lo_b = np.floor(np.minimum(h, g)); hi_b = np.ceil(np.maximum(h, g))
    for it in range(30):
        # (a) 단차 상한 3 (마스크 칸은 이웃 계산에서 뺌)
        lo = ndi.minimum_filter(np.where(pres, 1e4, hr), 3); hi = ndi.maximum_filter(np.where(pres, -1e4, hr), 3)
        hr = np.where(zone, np.clip(hr, hi-3, lo+3), hr)
        hr = np.clip(hr, lo_b, hi_b)                   # 현황과 설계값 사이에서만
    raise_ok = d >= 0
    # 현황부터 있던 좁은 틈(보존 구조물·고원 모서리 옆) 가운데 설계 변화가 작은 칸(<8)은 현황 그대로 둔다
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    pre_trap = ndi.binary_dilation((ndi.grey_closing(g, footprint=fp)-g > 6) & land, iterations=2)
    near_pres = ndi.distance_transform_edt(~(pres & ~PLAT & ~sea)) <= 3     # 고원 벽 말고 구조물(다리 기둥 등) 옆
    keep0 = pre_trap & ((ndi.maximum_filter(np.abs(d), 13) < 8) | near_pres) & ~CONTACT   # 둘레 변화가 작거나 보존 구조물 바로 옆
    ch = ch & ~keep0
    zone = ch & ~pres                                   # 메우기는 설계가 실제로 바꾸는 칸에서만
    for it in range(14):
        # (b) 함정 골 메우기(올림만): 좁고 깊은 골을 닫힘값-6까지 올린다 → 고원 벽 앞은 어깨가 된다
        tm, c = trap_slots(hr, zone & raise_ok & land)
        if not tm.any():
            break
        hr = np.where(tm, c-6, hr)
    # (c) 빠져나올 수 없는 구덩이 메우기(올림만, 설계 칸): 오르기 1 이하로 바다·창 밖에 못 가는 칸만 넘침 높이까지
    for box in boxes:
        for _ in range(3):
            ok = escape(hr, box, sea)
            zsub = (zone & land)[box]
            bad = ~ok & zsub
            if not bad.any():
                break
            fz = priority_fill(hr, box, sea)
            sub = hr[box]
            # 갇힌 칸과 그 둘레 2칸(같은 구덩이 벽)까지 넘침 높이로. 깎는 칸은 현황 높이를 넘지 않게(덜 깎기)
            badd = ndi.binary_dilation(bad, iterations=2) & zsub
            fzc = np.where(raise_ok[box], fz, np.minimum(fz, g[box]))
            hr[box] = np.where(badd & (fzc > sub), fzc, sub)
    for it in range(60):                                # 구덩이 메우기 뒤에 남은 좁은 골 한 번 더
        hr = np.where(pres, g, hr)                      # (설계로 바뀐 칸과 그 둘레 6칸, 올림만)
        z2 = (((hr != g) | ch) | (CONTACT & ndi.binary_dilation(ch, iterations=6))) & ~pres & land & raise_ok & ~keep0
        tm, c = trap_slots(hr, z2)
        if not tm.any():
            break
        hr = np.where(tm, c-6, hr)
    hr = np.where(zone & raise_ok, np.maximum(hr, g), hr)
    hr = np.where(zone & ~raise_ok, np.minimum(hr, g), hr)
    hr = np.where(pres | keep0, g, hr)
    return hr.astype(np.int16)

g = g0.astype(float)
want_c, wc = core_design()
import sys
if 'dbg' in sys.argv:
    for x, zc in [(4860, 1300), (4980, 1295), (5130, 1285), (5270, 1262), (5380, 1195), (5465, 1085), (5530, 975), (5585, 905),
                  (5050, 1250), (5050, 1200), (5000, 1350), (5092, 1092), (5030, 1394)]:
        print((x, zc), 'want', round(float(want_c[zc, x]), 1), 'w', round(float(wc[zc, x]), 2), 'g0', g0[zc, x], 'dsea', round(float(dsea[zc, x])))
    raise SystemExit
dc = np.where(land, np.maximum(want_c-g, 0), 0)*wc
# 마스크 완충: 마스크 밖 24블록에 걸쳐 0→1 (고원 정상은 완충 없이 → C1 어깨가 벽에 닿는다)
pres_ramp = pres & ~PLAT
wpres = np.clip(ndi.distance_transform_edt(~pres_ramp)/24.0, 0, 1)
wpres = wpres*wpres*(3-2*wpres)*(~PLAT)
dc = dc*wpres
dvol, dlow = ext_design(g)
dexp = (dvol+dlow)*wpres
BOX_C = (slice(600, 1760), slice(4600, 5950)); BOX_W = (slice(200, 950), slice(200, 1850)); BOX_T = (slice(350, 1100), slice(2000, 3500))
h_core = finish(g, dc, [BOX_C])
h_all = finish(g, dc+dexp, [BOX_C, BOX_W, BOX_T])
np.save(ED/'03-1A_설계높이.npy', h_all); np.save(ED/'03-1A_설계높이_핵심.npy', h_core)
np.savez_compressed(ED/'03-1A_보존마스크3.npz', preserve=pres, **{f'm{i}': m for i, m in enumerate(P.values())},
                    names=np.array(list(P.keys())))
OUT['능선제어점'] = dict(E1=E1, SPN=SPN, SPS=SPS, C1=C1, SPC=SPC, EH=EH, S0W=S0W, S0W_SP=S0W_SP)
OUT['골짜기'] = [v[0] for v in VAL] + [v[0] for v in S0W_VAL]
OUT['owner_대조'] = {
    '핵심층 변경칸 owner 분포': {int(k): int(v) for k, v in zip(*np.unique(own[h_core != g0], return_counts=True))},
    '확장층 변경칸 owner 분포': {int(k): int(v) for k, v in zip(*np.unique(own[(h_all != g0) & (h_core == g0)], return_counts=True))}}
(ED/'03-1A_설계수치_설계3.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
print(json.dumps(OUT['보존마스크_대조'], ensure_ascii=False, indent=1, default=int))
print(OUT['owner_대조'])
print('완료')
