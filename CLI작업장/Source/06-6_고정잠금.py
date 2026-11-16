"""06-6 고정 잠금(읽기만 → Editing/06-6_고정잠금.npz, Preview/06-6_조사_잠금.png). 창 X2048–6144 Z0–4096, 배열 [z, x-2048].
지역(편집·통계 범위, 백업 리전 안만):
 - 툰드라 = X≥3500 & Z<1300 (03-1 북부 설산 포함) + X3500–4250 Z1300–1536
 - 바람   = X≥4250 & Z1300–2600
 - 로비   = r.4–7 × r.4–7 중 X<3950 & Z2300–3950
KEEP(2D 높이 변경 0):
 - 백업 밖 리전, 월드 경계 6000 밖
 - 길 노면(dirt_path·사암 길)+3, 인공 블록(건물·다리·쉼터·장식)+6, 가로 통나무·큰 버섯+2, 뼈(화석)+6
 - 처마 덩어리(지면 아래 빈칸, 150칸↑)+8
 - 물: 내륙 물(호수·강·폭포)+6, 바다는 높이 대상 아님(땅만 편집)
 - 툰드라 구조물: 성채 상자 X4330–4520 Z540–650, 06-3 T7 구조물 막대(얼음 조각·돌벽돌)+6, 얼음 블록 열(칼날·빙벽·얼음 호수)+12
 - 03-1: 정상 (4827,920) 반지름 24, 끝 패드·NW 다리 상자 X4690–4820 Z1230–1370, 등산로·샛길 좌표+6, 전망 턱 10, 은신 동굴 칸+8, 얼음 호수 22, 삼거리 8, 돌무더기 4, 빙벽 10
 - 바람: 고원 6몸체(Y≥175 큰 덩어리)+6 은 2D 사면 다듬기에서 빼고 3D 면 다듬기(적용 단계)에서만 다룸. 진입로·공사 흔적(b23 wind_entry_lock 16)
 - 로비: 스폰 광장 (3076,3214) 48, 연못 (3339,3170) 40, 진입로 6곳 16 (05-0B3 랜드마크)
 - 시험 구역(05-0A2·A3 지면 설계 구역)
SOFT(다시 크게 바꾸지 않음, 사면 진폭 ×0.35, 절벽 휨 없음): 06-3 T6 산맥 동면 X4640–5160 Z290–1240, T11 X4930–4980 Z2295–2340, 동굴① 고원 북서 모서리 X4300–4420 Z1840–1960
실행: python -I Source/06-6_고정잠금.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; sys.path.insert(0, str(WS/'Source'))
X0, Z0 = 2048, 0
A = np.load(ED/'06-6_전판독.npz'); NM = json.loads((ED/'06-6_전이름.json').read_text(encoding='utf8'))
L = np.load(ED/'06-6_잠금.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
H, W = g.shape
water = (fl > g) & ~A['flv']; land = ~water & (g > -64)
gname = np.array(NM['블록'])[A['gid']]
XX, ZZ = np.meshgrid(np.arange(X0, X0+W), np.arange(Z0, Z0+H))
def box(x0, z0, x1, z1): return (XX >= x0) & (XX < x1) & (ZZ >= z0) & (ZZ < z1)
def circ(x, z, r): return np.hypot(XX-x, ZZ-z) <= r
def dil(m, r): return nd.distance_transform_edt(~m) <= r if m.any() else m.copy()
LIST = {}
BJ = json.loads((QA/'06-6_백업.json').read_text(encoding='utf8'))['리전']
INBK = np.zeros((H, W), bool)
for rn in BJ:
    _, rx, rz, _ = rn.split('.'); rx, rz = int(rx), int(rz)
    INBK |= box(rx*512, rz*512, rx*512+512, rz*512+512)
NOBK = ~INBK | (XX >= 6000) | (ZZ >= 6000)
# 지역
TUN = (box(3500, 0, 6000, 1300) | box(3500, 1300, 4250, 1536)) & INBK
WIND = box(4250, 1300, 6000, 2600) & INBK & ~TUN
LOB = box(2048, 2300, 3950, 3950) & INBK
REGION = np.zeros((H, W), np.uint8); REGION[TUN] = 1; REGION[WIND] = 2; REGION[LOB] = 3
# 공통
road = (gname == 'dirt_path') | np.isin(gname, ['smooth_sandstone', 'cut_sandstone'])
ROAD3 = dil(road, 3)
ART6 = dil(L['art'] & ~(gname == 'dirt_path'), 6)
FEAT2 = dil(L['hlog'] | L['mush'], 2)
BONE6 = dil(L['bone'], 6)
gt = L['gapTop'].astype(np.int32)
oh = (gt > -64) & (g-gt >= 2) & (g-gt <= 80) & land
lab, n = nd.label(oh); sz = np.bincount(lab.ravel()); sz[0] = 0
OHK = nd.binary_fill_holes(dil(np.isin(lab, np.nonzero(sz >= 150)[0]), 8))
lab, n = nd.label(water); sz = np.bincount(lab.ravel())
edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
OCEAN = np.isin(lab, [i for i in range(1, n+1) if sz[i] > 200000 or i in edge])
INLAND = water & ~OCEAN
INL6 = dil(INLAND, 6)
WAT6 = dil(water, 6)                        # 수면 둘레 6칸(바다 포함) — 물가 높이 변경 0
# 툰드라 구조물
STRUCT = box(4330, 540, 4520, 650)
T7 = json.loads((QA/'06-3_T7조사.json').read_text(encoding='utf8'))
for d in T7:
    if d['처마비율'] >= 0.5 or d['자연재질비율'] < 0.5:
        x0, z0, x1, z1 = d['상자']; STRUCT |= box(x0, z0, x1, z1) & (g > -64)
STRUCT = dil(STRUCT, 6)
ICE12 = dil(np.isin(gname, ['ice', 'packed_ice', 'blue_ice']) & land, 12)
# 03-1
E = json.loads((ED/'03-1A_탐험_9차.json').read_text(encoding='utf8'))
R31 = circ(4827, 920, 24) | box(4690, 1230, 4820, 1370)
routes = np.zeros((H, W), bool)
for k in ('주등산로', '샛길1', '샛길2'):
    for p in E[k].get('좌표', []):
        x, z = int(p[0]), int(p[1])
        if 0 <= x-X0 < W and 0 <= z-Z0 < H: routes[z-Z0, x-X0] = True
ROUTE6 = dil(routes | (road & TUN), 6)
for t in E['전망턱']: R31 |= circ(*t['중심'], 10)
cav = np.zeros((H, W), bool)
for x, z in E['은신동굴']['칸']: cav[z-Z0, x-X0] = True
R31 |= dil(cav, 8) | circ(*E['얼음호수']['중심'], 22) | circ(E['삼거리']['X'], E['삼거리']['Z'], 8)
for t in E['돌무더기']: R31 |= circ(t['자리'][0], t['자리'][1], 4)
for t in E['빙벽']: R31 |= circ(*t['중심'], 10)
# 바람 고원 몸체
wb = box(4250, 1300, 6000, 2600)
hi = (g >= 175) & wb & land & ~dil(L['art'], 2)          # 다리(인공 블록)로 이어진 것을 끊음
lab, n = nd.label(hi); sz = np.bincount(lab.ravel()); sz[0] = 0
bodies = [i for i in range(1, n+1) if sz[i] >= 3000]
BODY = np.isin(lab, bodies)
BODYL = np.zeros((H, W), np.uint8)
for k, i in enumerate(bodies, 1): BODYL[lab == i] = k
PLAT6 = dil(BODY, 6)
LIST['바람고원몸체'] = [dict(번호=k, 칸=int(sz[i]), 꼭대기=int(g[lab == i].max()), 중심=[int(XX[lab == i].mean()), int(ZZ[lab == i].mean())]) for k, i in enumerate(bodies, 1)]
spec = __import__('importlib.util').util.spec_from_file_location('b23', WS/'Source/b23_접경.py'); b23 = __import__('importlib.util').util.module_from_spec(spec); spec.loader.exec_module(b23)
E16full, _ = b23.wind_entry_lock(ED)
E16 = np.zeros((H, W), bool); E16[:, :min(W, 6000-X0)] = E16full[:H, X0:min(6000, X0+W)]
# 로비 랜드마크
LMK = circ(3076, 3214, 48) | circ(3339, 3170, 40)
for (x, z) in ((2156, 3456), (2316, 3423), (2596, 3306), (3804, 2535), (3795, 2617), (3529, 2903)): LMK |= circ(x, z, 16)
# 시험 구역
TZ = np.zeros((H, W), bool)
for tag in ('05-0A2', '05-0A3'):
    try:
        J_ = json.loads((ED/f'{tag}_지면설계.json').read_text(encoding='utf8')); Z_ = np.load(ED/f'{tag}_지면설계.npz')
    except FileNotFoundError: continue
    for k, zi in J_['구역'].items():
        if f'{k}|ZM' not in Z_.files: continue
        x0, z0 = zi['x0'], zi['z0']
        zm = Z_[f'{k}|ZM'] | (Z_[f'{k}|NT'] >= 0) | (Z_[f'{k}|NC'] >= 0)
        if f'{k}|EDIT' in Z_.files: zm |= Z_[f'{k}|EDIT']
        h, w = zm.shape; zz0, xx0 = z0-Z0, x0-X0
        za, zb = max(zz0, 0), min(zz0+h, H); xa, xb = max(xx0, 0), min(xx0+w, W)
        if za < zb and xa < xb: TZ[za:zb, xa:xb] |= zm[za-zz0:zb-zz0, xa-xx0:xb-xx0]
# SOFT: 06-3에서 실제로 고친 T6 칸(06-3 설계 ITEM 2 산맥 동면·3 북동)+8, T11 상자, 동굴① 고원 북서 모서리 상자
D3 = np.load(ED/'06-3_설계.npz'); it3 = D3['ITEM']; m3 = D3['MOD']
t6 = np.zeros((H, W), bool)
sub = (m3 & np.isin(it3, [2, 3]))[:H, :]
t6[:, 3072-X0:3072-X0+sub.shape[1]] = sub[:, :W-(3072-X0)]
SOFT = dil(t6, 8) | box(4930, 2295, 4980, 2340) | box(4300, 1840, 4420, 1960)
LIST['SOFT_T6칸'] = int(t6.sum())
KEEP = NOBK | ROAD3 | ART6 | FEAT2 | BONE6 | OHK | INL6 | WAT6 | STRUCT | ICE12 | R31 | ROUTE6 | PLAT6 | E16 | LMK | TZ | ~(TUN | WIND | LOB)
np.savez_compressed(ED/'06-6_고정잠금.npz', KEEP=KEEP, NOBK=NOBK, ROAD=road, ROAD3=ROAD3, ART6=ART6, FEAT2=FEAT2, BONE6=BONE6, OHK=OHK, INLAND=INLAND, OCEAN=OCEAN,
                    INL6=INL6, WAT6=WAT6, STRUCT=STRUCT, ICE12=ICE12, R31=R31, ROUTE6=ROUTE6, ROUTES=routes, BODY=BODY, BODYL=BODYL, PLAT6=PLAT6, E16=E16, LMK=LMK, TZ=TZ,
                    SOFT=SOFT, REGION=REGION)
cnt = {k: int(v.sum()) for k, v in dict(KEEP=KEEP, NOBK=NOBK, ROAD3=ROAD3, ART6=ART6, OHK=OHK, INL6=INL6, WAT6=WAT6, STRUCT=STRUCT, ICE12=ICE12, R31=R31, ROUTE6=ROUTE6,
                                         BODY=BODY, PLAT6=PLAT6, E16=E16, LMK=LMK, TZ=TZ, SOFT=SOFT, TUN=TUN, WIND=WIND, LOB=LOB).items()}
cnt['편집가능_툰드라'] = int((TUN & ~KEEP & land).sum()); cnt['편집가능_바람'] = int((WIND & ~KEEP & land).sum()); cnt['편집가능_로비'] = int((LOB & ~KEEP & land).sum())
LIST['칸수'] = cnt
(QA/'06-6_잠금.json').write_text(json.dumps(LIST, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(LIST, ensure_ascii=False))
from PIL import Image
im = np.zeros((H, W, 3), np.uint8); t = np.clip((g-40)/200, 0, 1); im[...] = (t*180)[..., None].astype(np.uint8)
for m, c in ((NOBK, (60, 60, 60)), (R31 | ROUTE6, (255, 90, 90)), (PLAT6, (200, 120, 255)), (OHK, (0, 255, 255)), (STRUCT | ICE12, (255, 0, 255)), (ART6, (255, 0, 0)),
             (ROAD3, (255, 255, 255)), (INL6, (0, 100, 255)), (E16, (255, 160, 0)), (LMK | TZ, (0, 255, 0)), (SOFT, (255, 255, 0))):
    im[m] = (im[m]*0.3+np.array(c)*0.7).astype(np.uint8)
Image.fromarray(im[::4, ::4]).save(WS/'Preview/06-6_조사_잠금.png')
