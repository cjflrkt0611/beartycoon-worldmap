"""12-21 비탈의 1칸 요철 좁혀 메우기 공통: 12-15 공통(12-13 검사 코드)을 새 출발점·작업본·폴더로 돌린다.
출발점(읽기만) = 정본 백업 20261130_1502. 쓰는 곳 = 월드\\정본작업본_12-21\\region, Editing\\12-21, Preview\\12-21."""
import sys, importlib.util, pathlib, json, collections, time, os
sys.dont_write_bytecode = True
import numpy as np
from scipy import ndimage as ndi
HERE = pathlib.Path(__file__).parent
_s = importlib.util.spec_from_file_location('k15', str(HERE / '12-15_공통.py')); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K)
C, F, io = K.C, K.F, K.io
ROOT = K.ROOT
BASE_W = ROOT / 'output/월드정본/BearTycoon_W07_건축배치_정본_20261130_1502'
BASE = BASE_W / 'dimensions/minecraft/overworld/region'
DST = ROOT / 'CLI작업장/월드/정본작업본_12-21/region'
ED = ROOT / 'CLI작업장/Editing/12-21'; PV = ROOT / 'CLI작업장/Preview/12-21'; QA = ROOT / 'CLI작업장/QA'
for p in (DST, ED, PV): p.mkdir(parents=True, exist_ok=True)
K.BASE_W = BASE_W; K.BASE = BASE; K.DST = DST; K.ED = ED; K.PV = PV
C.CANON = BASE_W; C.REGDIR = BASE; C.ED = ED; F.ED = ED
F.C.CANON = BASE_W; F.C.REGDIR = BASE; F.C.ED = ED       # 12-13 찾기 모듈은 공통을 따로 불러 씀
W = 6144; N = 6000
EXCL_CHUNKS = K.EXCL_CHUNKS                      # 12-15 의 M4 망루 자리(지금은 건물 상자에도 들어 있음)
CAVE_BOXES = [(4290, 4330, 1955, 1990, '유성의 폭포 동굴 ① 입구'), (5320, 5360, 2240, 2270, '유성의 폭포 동굴 ② 입구')]   # x0,x1,z0,z1 (Y 범위와 관계없이 열 통째 잠금)
LANDMARK = K.LANDMARK
scan, mosaic, region_path = K.scan, K.mosaic, K.region_path
P = K.P
S8 = np.ones((3, 3), bool)
BAN = ('coarse_dirt', 'andesite')
ZONES5 = ['바람 고원', '북부 툰드라', '로비', '중앙 들판', '황혼의 숲']


def zone_map(step=8):
    """가장 가까운 지역 중심(12-13 과 같은 어림)을 8칸 해상도로"""
    k = list(F.SEEDS); zz, xx = np.mgrid[0:W:step, 0:W:step]
    d = np.stack([np.hypot(xx - F.SEEDS[n][0], zz - F.SEEDS[n][1]) for n in k]); a = np.argmin(d, 0).astype(np.int8)
    return np.repeat(np.repeat(a, step, 0), step, 1), k


def locks(M, H, valid, fluidcol):
    """잠금 열(변경 0): 맵 밖, 인공+2(길 노면 포함), 건물 상자+16, 제외 청크, 랜드마크, 동굴 입구 상자, 나무 열+1,
    유체 둘레(8방 1칸), 동굴 위(cav≥4)·뜬 땅(gap>0), 절벽(8방 이웃 높이차 4↑ 칸과 그 옆 2칸).
    반환: dict(이름 → bool 지도), 합친 lock"""
    L = {}
    L['맵 밖'] = ~valid
    L['인공+2'] = ndi.binary_dilation(M['art'], iterations=2)
    b = np.zeros((W, W), bool)
    for (x0, x1, z0, z1) in C.boxes(): b[max(0, z0 - 16):z1 + 17, max(0, x0 - 16):x1 + 17] = True
    for (x0, x1, z0, z1) in EXCL_CHUNKS: b[z0:z1 + 1, x0:x1 + 1] = True
    L['건물 상자+16·제외 청크'] = b
    lm = np.zeros((W, W), bool)
    for (x0, x1, z0, z1, _) in LANDMARK: lm[z0:z1 + 1, x0:x1 + 1] = True
    L['랜드마크'] = lm
    cv = np.zeros((W, W), bool)
    for (x0, x1, z0, z1, _) in CAVE_BOXES: cv[z0:z1 + 1, x0:x1 + 1] = True
    L['유성의 폭포 동굴 입구'] = cv
    L['나무 열+1'] = ndi.binary_dilation(M['tree'], S8)
    L['유체+1'] = ndi.binary_dilation(M['fln'] | fluidcol, S8)
    L['동굴 위·뜬 땅'] = (M['cav'] >= 4) | (M['gap'] > 0)
    Hi = H.astype(np.int16)
    mx = ndi.maximum_filter(Hi, size=3); mn = ndi.minimum_filter(Hi, size=3)
    cliff = ((mx - Hi) >= 4) | ((Hi - mn) >= 4)
    L['절벽(높이차4↑)+2'] = ndi.binary_dilation(cliff, iterations=2)
    lock = np.zeros((W, W), bool)
    for v in L.values(): lock |= v
    return L, lock


def iso(t):
    """8방에 같은 값이 하나도 없는 칸"""
    s = np.zeros(t.shape, bool)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dz or dx: s |= np.roll(np.roll(t, dz, 0), dx, 1) == t
    return ~s


def rough64(H, valid):
    """거칠기 = |높이 − 3칸 평균| (64칸 창 평균은 따로)"""
    Hf = H.astype(np.float32)
    r = np.abs(Hf - ndi.uniform_filter(Hf, 3)); r[~valid] = 0
    return r


def prog(n, N_, msg):
    p = ROOT / 'CLI작업장/산출물/12-21_진행.md'
    old = p.read_text(encoding='utf8').splitlines()[1:] if p.exists() else []
    p.write_text('\n'.join([f'진행: {n}/{N_}'] + old + [time.strftime('- %m-%d %H:%M ') + msg]) + '\n', encoding='utf8')
