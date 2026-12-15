# 16-0 섬과높이: 섬 하나를 블록·블록 엔티티·엔티티·바이옴까지 통째로 옮긴다(평행 이동 + 90° 단위 회전).
# 12/14 섬되돌림: 12/11에 옮긴 섬을 옮기기 전 자리로(역변환). 사용: python -I -X utf8 apply_섬되돌림.py 보기|쓰기 <섬> [--세계 <overworld 폴더>]
# 원본 도구 ../섬과높이/apply_섬옮기기.py 를 복사해 높이 기준(−48)·역변환·인공물 다시 판독만 바꿈
#   섬: 버려진 | 아칼라 | 포니 | 멜레멜레 | 부유기지   (dx,dz = 섬 가운데가 움직일 칸 수, 회전 = 위에서 보아 시계 방향)
#   보기: 계획을 계산해 계획_<태그>.json/.bin 으로 두고 칸 수·리전·겹침·해안 충돌·설치 기록 어긋남을 보인다(세계 쓰기 0).
#   쓰기: 보기에서 둔 계획대로 쓴다. 칸마다 '전 블록'과 지금 블록을 대조해 다르면 건너뛰고 센다. (주 세션이 사용자 확인 뒤 돌림)
#   --세계: 시험용 사본 overworld 폴더(region·entities 가 든 곳). 주면 잠금 줄은 쓰지 않고 백업은 사본 옆에 둔다.
# 하는 일: ① 옮김 마스크 = 섬 몸통(Y46 받침) 6칸 넓힘 + 몸통 40칸 안의 인공 블록(부두 등) ② 도착 칸은 출발 칸 기둥 전체(Y−64..319)를 회전한 블록으로
#   ③ 비게 된 칸은 둘레 바닥 높이에서 매끈하게 이어 채운 바다(모래·자갈 바닥, 물 Y62까지) ④ 도착 둘레 24칸은 바다 바닥만 도착 섬 가장자리 바닥과 잇는다
#   ⑤ 바이옴 4×4×4 칸도 같이 옮김(이동량은 칸 맞춤으로 4칸 단위 반올림), 빈 칸은 둘레 바다 바이옴 ⑥ 블록 엔티티·엔티티 좌표·방향 바꿈
#   ⑦ 높이 지도는 WORLD_SURFACE 만 다시 계산, 빛은 지워서 게임이 다시 계산(b94_lib.write_box 와 같음). POI 파일은 손대지 않음(게임이 청크를 읽을 때 맞춰 봄).
import sys, os, json, time, shutil, subprocess, struct, zlib, base64, collections, copy
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
SRCD = HERE.parent/'섬과높이'
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(SRCD)); sys.path.insert(0, str(WS/'Editing'/'12-2'))
import b31_io as io
import importlib; P = importlib.import_module('p0_공통')
from c12 import kind_of
# ---------------------------------------------------------------- 인자
argv = [a for a in sys.argv[1:]]
WORLD = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld')); TEST = False
if '--세계' in argv:
    i = argv.index('--세계'); WORLD = Path(argv[i+1]); TEST = True; del argv[i:i+2]
MODE, NAME = argv[0], argv[1]; DX = DZ = ROT = 0
assert MODE in ('보기', '쓰기'), MODE
TAG = f'16-0_섬되돌림_{NAME}'+('_시험' if TEST else '')
PLAN_J = HERE/f'계획_{TAG}.json'; PLAN_B = HERE/f'계획_{TAG}.bin'
REGD, ENTD = WORLD/'region', WORLD/'entities'
MARG, ATTACH, RB = 6, 40, 24
DY = 48                                    # 12/14 맵 48칸 낮춤
SEA = 62-DY                                # 물 맨 위 블록 Y
DIRS = ['north', 'east', 'south', 'west']
def log(*a): print(*a, flush=True)
# ---------------------------------------------------------------- 블록 상태 회전
def rd(d, k): return DIRS[(DIRS.index(d)+k) % 4] if d in DIRS else d
def rot_props(props, k):
    if k == 0: return dict(props)
    p = dict(props); out = {}
    for key, v in p.items():
        if key in DIRS: out[rd(key, k)] = v; continue
        if key == 'facing': out[key] = rd(v, k); continue
        if key == 'axis' and k % 2 == 1: out[key] = {'x': 'z', 'z': 'x'}.get(v, v); continue
        if key == 'rotation' and v.isdigit(): out[key] = str((int(v)+4*k) % 16); continue
        if key == 'orientation': out[key] = '_'.join(rd(t, k) for t in v.split('_')); continue
        if key == 'shape' and v in ('north_south', 'east_west'):
            out[key] = v if k % 2 == 0 else {'north_south': 'east_west', 'east_west': 'north_south'}[v]; continue
        if key == 'shape' and v.startswith('ascending_'): out[key] = 'ascending_'+rd(v[10:], k); continue
        if key == 'shape' and v in ('south_east', 'south_west', 'north_west', 'north_east'):
            a, b = [rd(t, k) for t in v.split('_')]
            ns = a if a in ('north', 'south') else b; ew = b if ns == a else a
            out[key] = ns+'_'+ew; continue
        out[key] = v
    return out
_RL = {}
def rot_lut(k):
    """전역 블록 번호 → 회전한 번호(지금까지 등록된 번호 전부, 회전하며 새로 생긴 번호까지)"""
    lut = _RL.get(k, [])
    if len(lut) < len(io.REG.keys):
        out = list(lut); i = len(out)
        while i < len(io.REG.keys):
            name = io.REG.keys[i].split('[')[0]; pr = io.REG.props[i]
            out.append(io.REG.get(name, **rot_props(pr, k)) if (k and pr) else i); i += 1
        _RL[k] = np.array(out, np.int32)
    return _RL[k]
# ---------------------------------------------------------------- 좌표 변환
IS = P.isl_masks()
assert NAME in IS, ('섬 이름', NAME, list(IS))
# 이미 옮긴 섬은 지금 자리로 마스크를 옮겨 둔다(쓰기가 끝날 때마다 적용 목록에 한 줄씩 붙음)
APPLIED_F = (WORLD.parent/'섬옮기기_적용목록.json') if TEST else (WS/'QA'/'16-0'/'섬과높이_적용목록.json')
APPLIED = json.load(open(APPLIED_F, encoding='utf8')) if APPLIED_F.exists() else []
MINE = [a for a in APPLIED if a['섬'] == NAME]
if len(MINE) != 1: sys.exit(f'{NAME}: 옮긴 기록이 하나가 아님 {MINE}')
_a = MINE[0]
# 되돌림 = 12/11 옮기기의 역변환
if _a['k'] == 0: K, TX, TZ = 0, -_a['tx'], -_a['tz']
elif _a['k'] == 1: K, TX, TZ = 3, -_a['tz'], _a['tx']
elif _a['k'] == 3: K, TX, TZ = 1, _a['tz'], -_a['tx']
else: K, TX, TZ = 2, _a['tx'], _a['tz']
for a in APPLIED:
    o = IS.get(a['섬'])
    if o is None: continue
    zz_, xx_ = np.nonzero(o['mask']); X_, Z_ = P.fwd(a['k'], a['tx'], a['tz'], xx_+o['x0'], zz_+o['z0']); X_ = np.asarray(X_); Z_ = np.asarray(Z_)
    x0_, z0_ = int(X_.min()), int(Z_.min()); m_ = np.zeros((int(Z_.max())-z0_+1, int(X_.max())-x0_+1), bool); m_[Z_-z0_, X_-x0_] = True
    IS[a['섬']] = dict(mask=m_, x0=x0_, z0=z0_)
ISL = IS[NAME]; CX, CZ = P.center(ISL)
def fwd(x, z): return P.fwd(K, TX, TZ, x, z)
def inv(x, z): return P.inv(K, TX, TZ, x, z)
def fwd_pt(x, z):
    """연속 좌표(엔티티 Pos)"""
    if K == 0: return x+TX, z+TZ
    if K == 1: return TX+1-z, x+TZ
    if K == 2: return TX+1-x, TZ+1-z
    return z+TX, TZ+1-x
def rot_vec(x, z):
    if K == 0: return x, z
    if K == 1: return -z, x
    if K == 2: return -x, -z
    return z, -x
# ---------------------------------------------------------------- 마스크(격자)
m0 = ISL['mask']; zz, xx = np.nonzero(m0); SXs, SZs = xx+ISL['x0'], zz+ISL['z0']     # 몸통 칸(세계)
# 몸통 40칸 안의 인공 블록(부두·부표 등)
bx0, bz0 = SXs.min()-ATTACH-MARG-4, SZs.min()-ATTACH-MARG-4; bx1, bz1 = SXs.max()+ATTACH+MARG+5, SZs.max()+ATTACH+MARG+5
body = np.zeros((bz1-bz0, bx1-bx0), bool); body[SZs-bz0, SXs-bx0] = True
from c12 import is_art as _is_art
art = np.zeros((bz1-bz0, bx1-bx0), bool); _AL = np.zeros(0, bool)
for _cx in range(bx0 >> 4, (bx1-1 >> 4)+1):
    for _cz in range(bz0 >> 4, (bz1-1 >> 4)+1):
        _p = REGD/f'r.{_cx >> 5}.{_cz >> 5}.mca'
        if not _p.exists(): continue
        _pl = io.payload(_p.read_bytes(), (_cz & 31)*32+(_cx & 31))
        if not _pl: continue
        _v = io.chunk_volume(io.parse(_pl)[1])
        if len(_AL) < len(io.REG.names): _AL = np.array([_is_art(n) for n in io.REG.names])
        _m = _AL[_v[64+40-DY:]].any(0)
        for _lz in range(16):
            for _lx in range(16):
                X_, Z_ = _cx*16+_lx-bx0, _cz*16+_lz-bz0
                if 0 <= X_ < art.shape[1] and 0 <= Z_ < art.shape[0]: art[Z_, X_] = _m[_lz, _lx]
others = np.zeros_like(body)
for nm, o in IS.items():
    if nm == NAME: continue
    oz, ox = np.nonzero(o['mask']); X_, Z_ = ox+o['x0']-bx0, oz+o['z0']-bz0; ok = (X_ >= 0) & (X_ < body.shape[1]) & (Z_ >= 0) & (Z_ < body.shape[0])
    others[Z_[ok], X_[ok]] = True
near = nd.distance_transform_edt(~body) <= ATTACH
attach = art & near & ~nd.binary_dilation(others, iterations=8)
MVl = nd.binary_dilation(body, iterations=MARG) | nd.binary_dilation(attach, iterations=2)
MVl &= ~nd.binary_dilation(others, iterations=4)
mz, mx = np.nonzero(MVl); MVX, MVZ = (mx+bx0).astype(np.int64), (mz+bz0).astype(np.int64)
DVX, DVZ = fwd(MVX, MVZ); DVX = np.asarray(DVX, np.int64); DVZ = np.asarray(DVZ, np.int64)
# 하나로 묶은 격자
GX0 = int(min(MVX.min(), DVX.min())-RB-24)//16*16; GZ0 = int(min(MVZ.min(), DVZ.min())-RB-24)//16*16
GX1 = (int(max(MVX.max(), DVX.max())+RB+24)//16+1)*16; GZ1 = (int(max(MVZ.max(), DVZ.max())+RB+24)//16+1)*16
GW, GH = GX1-GX0, GZ1-GZ0
MV = np.zeros((GH, GW), bool); MV[MVZ-GZ0, MVX-GX0] = True
MVd = np.zeros((GH, GW), bool); MVd[DVZ-GZ0, DVX-GX0] = True
V = MV & ~MVd
distD, idxD = nd.distance_transform_edt(~MVd, return_indices=True)
RING0 = (distD > 0) & (distD <= RB) & ~V
log('옮김 칸(열)', int(MV.sum()), '도착 칸', int(MVd.sum()), '비는 칸', int(V.sum()), '둘레 고리 후보', int(RING0.sum()), '격자', (GX0, GZ0, GX1, GZ1))
# ---------------------------------------------------------------- 청크 읽기
def chunk_set(mask):
    z_, x_ = np.nonzero(mask); return set(zip(((x_+GX0) >> 4).tolist(), ((z_+GZ0) >> 4).tolist()))
CH_SRC = chunk_set(MV); CH_ALL = CH_SRC | chunk_set(MVd) | chunk_set(RING0)
_raw = {}
def region_raw(kind, rx, rz):
    key = (kind, rx, rz)
    if key not in _raw:
        p = (REGD if kind == 'region' else ENTD)/f'r.{rx}.{rz}.mca'
        _raw[key] = p.read_bytes() if p.exists() and p.stat().st_size >= 8192 else None
    return _raw[key]
def read_chunk(cx, cz, kind='region'):
    raw = region_raw(kind, cx >> 5, cz >> 5)
    if raw is None: return None
    pl = io.payload(raw, (cz & 31)*32+(cx & 31))
    return io.parse(pl) if pl else None
KIND = np.zeros(0, np.int8)
def kinds():
    global KIND
    if len(KIND) < len(io.REG.names): KIND = np.array([kind_of(n) for n in io.REG.names], np.int8)
    return KIND
# 열 정보(격자): 지반 Y, 지반 블록, 물 위인지, 인공 블록
GND = np.full((GH, GW), -64, np.int16); GID = np.zeros((GH, GW), np.int32); WET = np.zeros((GH, GW), bool); ART = np.zeros((GH, GW), bool)
HAVE = np.zeros((GH, GW), bool)                   # 청크가 있는 칸
SRC_VOL, SRC_BIO, SRC_BE, SRC_EN = {}, {}, {}, {}
yy = np.arange(384)[:, None, None]
from c12 import is_art
ARTL = np.zeros(0, bool)
t0 = time.time()
for cx, cz in sorted(CH_ALL):
    c = read_chunk(cx, cz)
    if c is None: continue
    root = c[1]; v = io.chunk_volume(root); kd = kinds()[v]
    sol = kd == 3
    g = np.where(sol.any(0), 383-np.argmax(sol[::-1], 0), 0)
    if len(ARTL) < len(io.REG.names): ARTL = np.array([is_art(n) for n in io.REG.names])
    gs =(slice(cz*16-GZ0, cz*16-GZ0+16), slice(cx*16-GX0, cx*16-GX0+16))
    GND[gs] = g-64; GID[gs] = np.take_along_axis(v, g[None], 0)[0]
    WET[gs] = (np.take_along_axis(kd, np.clip(g+1, 0, 383)[None], 0)[0] == 2)
    ART[gs] = (ARTL[v] & (yy > 64+40-DY)).any(0)
    HAVE[gs] = True
    if (cx, cz) in CH_SRC:
        SRC_VOL[(cx, cz)] = v.astype(np.int32); SRC_BIO[(cx, cz)] = io.chunk_biomes(root)
        SRC_BE[(cx, cz)] = [e for e in root.get('block_entities', (9, (10, [])))[1][1]]
        e = read_chunk(cx, cz, 'entities'); SRC_EN[(cx, cz)] = e[1].get('Entities', (9, (10, [])))[1][1] if e else []
log('청크 읽기', len(CH_ALL), '개', round(time.time()-t0, 1), '초, 없는 청크', len(CH_ALL)-int(len({(x, z) for x, z in CH_ALL if read_chunk(x, z) is not None})))
# ---------------------------------------------------------------- 도착 뒤 바닥 높이
HA = GND.astype(np.float32).copy()                # 결과 바닥 높이(물 아래 지반)
dz_, dx_ =np.nonzero(MVd); src_x, src_z = inv(dx_+GX0, dz_+GZ0); src_x = np.asarray(src_x, np.int64); src_z = np.asarray(src_z, np.int64)
HSRC = GND[src_z-GZ0, src_x-GX0]; ASRC = ART[src_z-GZ0, src_x-GX0]
# 도착 칸이 다른 섬의 받침(지금 바닥이 더 높음)이고 옮겨 오는 기둥이 그냥 바다 바닥이면 → 기존 기둥을 남긴다(받침끼리 만나면 높은 쪽)
KEEPD = np.zeros_like(MVd)
kp = HAVE[dz_, dx_] & ~MV[dz_, dx_] & (GND[dz_, dx_] > HSRC) & (HSRC <= 58-DY) & ~ASRC
KEEPD[dz_[kp], dx_[kp]] = True
HA[dz_, dx_] = np.where(kp, GND[dz_, dx_], HSRC)
# 청크가 없는 칸(맵 밖 등): 도착 가장자리 바닥에서 40칸에 걸쳐 바닥 Y32 쪽으로 내려가는 바다
NOCH = ~HAVE & ~MVd
if NOCH.any():
    eh = HA[idxD[0], idxD[1]]; ww = np.clip(distD/40, 0, 1); ww = ww*ww*(3-2*ww)
    nz = nd.gaussian_filter(np.random.default_rng(16).standard_normal((GH, GW)), 8); nz *= 2/max(float(nz.std()), 1e-6)
    HA[NOCH] = np.minimum(eh[NOCH]*(1-ww[NOCH])+(32-DY)*ww[NOCH]+nz[NOCH], SEA-4)
# 둘레 고리: 바다(지반 위가 물, 지반 ≤ 55, 인공 없음)만 도착 가장자리 바닥과 잇는다
edgeH = HA[idxD[0], idxD[1]]
RING = RING0 & WET & (GND <= 55-DY) & ~ART & HAVE
w = np.clip(1-distD/RB, 0, 1); w = w*w*(3-2*w)
HA[RING] = GND[RING]+(edgeH[RING]-GND[RING])*w[RING]
# 비는 칸: 둘레(비지 않는 칸) 바닥에서 매끈하게 채움
if V.any():
    vz, vx = np.nonzero(V); z0_, z1_ = max(vz.min()-4, 0), min(vz.max()+5, GH); x0_, x1_ = max(vx.min()-4, 0), min(vx.max()+5, GW)
    Vs = V[z0_:z1_, x0_:x1_]; Hs = HA[z0_:z1_, x0_:x1_].copy()
    _, ii = nd.distance_transform_edt(Vs, return_indices=True); Hs[Vs] = Hs[ii[0], ii[1]][Vs]
    for it in range(600):
        avg = (np.roll(Hs, 1, 0)+np.roll(Hs, -1, 0)+np.roll(Hs, 1, 1)+np.roll(Hs, -1, 1))/4
        Hs[Vs] = avg[Vs]
    rng = np.random.default_rng(1600+K)
    noise = nd.gaussian_filter(rng.standard_normal(Hs.shape), 6); noise *= 1.6/max(noise.std(), 1e-6)
    Hs[Vs] = np.minimum(Hs[Vs]+noise[Vs], SEA-4)
    HA[z0_:z1_, x0_:x1_][Vs] = Hs[Vs]
HAi = np.round(HA).astype(np.int16)
# 바닥 재질: 옮기기 전 둘레 바다 바닥에서 가장 흔한 것 둘(물 밑, 섬 밖 8–40칸)
ringS = nd.binary_dilation(MV, iterations=40) & ~nd.binary_dilation(MV, iterations=8) & WET & HAVE & ~MVd
cnt = collections.Counter(io.REG.names[i] for i in GID[ringS].tolist())
floor_names = [n for n, _ in cnt.most_common(6) if kind_of(n) == 3 and n not in ('stone', 'deepslate')][:2] or ['sand']
FLOOR = [io.REG.get(n) for n in floor_names]
WATER = io.REG.get('water', level=0); AIR = io.AIR; STONE = io.REG.get('stone'); BEDROCK = io.REG.get('bedrock'); DEEPSLATE = io.REG.get('deepslate', axis='y')
fl_noise = nd.gaussian_filter(np.random.default_rng(7).standard_normal((GH, GW)), 5); fl_noise /= max(float(fl_noise.std()), 1e-6)
log('바닥 재질', floor_names)
# 바이옴: 비는 칸에 쓸 바다 바이옴(옮기기 전 둘레에서 가장 흔한 바다 바이옴)
bio_cnt = collections.Counter()
for cx, cz in sorted(chunk_set(ringS))[:4000]:
    c = read_chunk(cx, cz)
    if c is None: continue
    b = io.chunk_biomes(c[1])[4]                       # Y0–15 구역(바다 속)
    for v_ in b.tolist(): bio_cnt[io.BIO.names[v_]] += 1
oc = [n for n, _ in bio_cnt.most_common() if 'ocean' in n]
OCEAN_B = io.BIO.get(oc[0] if oc else 'minecraft:warm_ocean')
log('비는 칸 바이옴', io.BIO.names[OCEAN_B])
# ---------------------------------------------------------------- 청크별 새 내용
def chunk_after(cx, cz, root):
    """root=None 이면 새 청크. 반환 (전 부피, 뒤 부피, 전 바이옴, 뒤 바이옴)"""
    global ARTL
    if len(ARTL) < len(io.REG.names): ARTL = np.array([is_art(n) for n in io.REG.names])
    if root is not None: before = io.chunk_volume(root).astype(np.int32); bb = io.chunk_biomes(root)
    else: before = np.full((384, 16, 16), AIR, np.int32); bb = np.full((24, 64), OCEAN_B, np.int32)
    after = before.copy(); ba = bb.copy()
    gs = (slice(cz*16-GZ0, cz*16-GZ0+16), slice(cx*16-GX0, cx*16-GX0+16))
    mvd = MVd[gs] & ~KEEPD[gs]; vv = V[gs]; rg = RING[gs]; h = HAi[gs]
    lut = rot_lut(K)
    # 새 청크: 도착 칸이 아닌 기둥은 바다 기둥(기반암 −64, 심층암 ~Y0, 돌, 바닥 재질 4층, 물 Y62까지)
    if root is None:
        nz_, nx_ = np.nonzero(~mvd)
        for j in range(len(nz_)):
            hh = int(h[nz_[j], nx_[j]])+64; col = np.full(384, AIR, np.int32)
            col[0] = BEDROCK; col[1:64] = DEEPSLATE; col[64:hh-3] = STONE; col[hh-3:SEA+65] = WATER
            fz, fx = cz*16+nz_[j]-GZ0, cx*16+nx_[j]-GX0
            col[hh-3:hh+1] = FLOOR[0] if (len(FLOOR) == 1 or fl_noise[fz, fx] < 0.35) else FLOOR[1]
            after[:, nz_[j], nx_[j]] = col
    # 도착
    if mvd.any():
        lz, lx = np.nonzero(mvd); X = lx+cx*16; Z = lz+cz*16
        sxx, szz = inv(X, Z); sxx = np.asarray(sxx, np.int64); szz = np.asarray(szz, np.int64)
        got = np.zeros(len(lz), bool); cols = np.zeros((384, len(lz)), np.int32)
        for j in range(len(lz)):
            sv = SRC_VOL.get((int(sxx[j]) >> 4, int(szz[j]) >> 4))
            if sv is None: continue
            cols[:, j] = sv[:, szz[j] & 15, sxx[j] & 15]; got[j] = True
        lut = rot_lut(K)
        after[:, lz[got], lx[got]] = lut[cols[:, got]]
    # 비는 칸
    if vv.any():
        lz, lx = np.nonzero(vv)
        for j in range(len(lz)):
            col = after[:, lz[j], lx[j]]; hh = int(h[lz[j], lx[j]])+64
            kd = kinds()[col]
            nat = (kd == 3) & ~ARTL[col]
            new = np.where(nat, col, STONE); new[hh-3:] = WATER; new[SEA+64+1:] = AIR
            fz, fx = cz*16+lz[j]-GZ0, cx*16+lx[j]-GX0
            mat = FLOOR[0] if (len(FLOOR) == 1 or fl_noise[fz, fx] < 0.35) else FLOOR[1]
            new[hh-3:hh+1] = mat
            after[:, lz[j], lx[j]] = new
    # 둘레 고리(바닥만)
    if rg.any():
        lz, lx = np.nonzero(rg)
        for j in range(len(lz)):
            col = after[:, lz[j], lx[j]]; g0 = int(GND[cz*16+lz[j]-GZ0, cx*16+lx[j]-GX0])+64; hn = int(h[lz[j], lx[j]])+64
            if hn == g0: continue
            top = col[g0]
            if hn > g0: col[g0+1:hn+1] = top
            else: col[hn+1:g0+1] = WATER; col[hn] = top
            after[:, lz[j], lx[j]] = col
    # 바이옴(4×4 칸): 도착 칸이 절반 넘으면 옮긴 바이옴, 비는 칸이 절반 넘으면 바다 바이옴
    for bz in range(4):
        for bx in range(4):
            cell = (slice(bz*4, bz*4+4), slice(bx*4, bx*4+4))
            if mvd[cell].sum() >= 8:
                X, Z = cx*16+bx*4, cz*16+bz*4
                sxx, szz = inv(np.array([X]), np.array([Z])); sxx, szz = int(np.asarray(sxx)[0]), int(np.asarray(szz)[0])
                sb = SRC_BIO.get((sxx >> 4, szz >> 4))
                if sb is not None:
                    sbx, sbz = (sxx & 15) >> 2, (szz & 15) >> 2
                    for y in range(24): ba[y, (np.arange(4)*16)+bz*4+bx] = sb[y, (np.arange(4)*16)+sbz*4+sbx]
            elif vv[cell].sum() >= 8:
                for y in range(24): ba[y, (np.arange(4)*16)+bz*4+bx] = OCEAN_B
    return before, after, bb, ba
# ---------------------------------------------------------------- 블록 엔티티·엔티티
def ival(c, k): return io.gint(c, k)
def put_int(c, k, v): c[k] = (3, struct.pack('>i', int(v)))
def be_move(e):
    e = copy.deepcopy(e); x, y, z = ival(e, 'x'), ival(e, 'y'), ival(e, 'z')
    X, Z = fwd(np.array([x]), np.array([z])); put_int(e, 'x', int(np.asarray(X)[0])); put_int(e, 'z', int(np.asarray(Z)[0]))
    return e
POSKEYS = ('block_pos', 'home_pos', 'sleeping_pos', 'leash', 'anchor_pos', 'bound_pos', 'patrol_target', 'wander_target', 'hive_pos', 'flower_pos', 'TreasurePos', 'beam_target', 'Leash')
def ent_move(e, warn):
    e = copy.deepcopy(e)
    t, (et, pos) = e['Pos']; x, y, z = [struct.unpack('>d', p)[0] for p in pos]
    nx, nz = fwd_pt(x, z); e['Pos'] = (9, (6, [struct.pack('>d', nx), struct.pack('>d', y), struct.pack('>d', nz)]))
    if 'Motion' in e:
        mx, my, mz = [struct.unpack('>d', p)[0] for p in e['Motion'][1][1]]; a, b = rot_vec(mx, mz)
        e['Motion'] = (9, (6, [struct.pack('>d', a), struct.pack('>d', my), struct.pack('>d', b)]))
    if 'Rotation' in e and K:
        yaw, pit = [struct.unpack('>f', p)[0] for p in e['Rotation'][1][1]]
        e['Rotation'] = (9, (5, [struct.pack('>f', (yaw+90*K) % 360), struct.pack('>f', pit)]))
    for fk in ('Facing',):
        if fk in e and e[fk][0] == 1:
            f = struct.unpack('>b', e[fk][1])[0]
            if 2 <= f <= 5 and K: f = {2: 'north', 3: 'south', 4: 'west', 5: 'east'}[f]; f = {'north': 2, 'south': 3, 'west': 4, 'east': 5}[rd(f, K)]
            e[fk] = (1, struct.pack('>b', f))
    if 'facing' in e and e['facing'][0] == 1 and K:
        f = struct.unpack('>b', e['facing'][1])[0]; e['facing'] = (1, struct.pack('>b', (f+K) % 4))
    for pk in POSKEYS:
        if pk in e:
            t, v = e[pk]
            if t == 11 and len(v) == 12:
                a, b_, c = struct.unpack('>3i', v); X, Z = fwd(np.array([a]), np.array([c])); e[pk] = (11, struct.pack('>3i', int(np.asarray(X)[0]), b_, int(np.asarray(Z)[0])))
            elif t == 10 and all(q in v for q in ('X', 'Y', 'Z')):
                X, Z = fwd(np.array([io.gint(v, 'X')]), np.array([io.gint(v, 'Z')])); v = dict(v); put_int(v, 'X', int(np.asarray(X)[0])); put_int(v, 'Z', int(np.asarray(Z)[0])); e[pk] = (10, v)
    # 모르는 좌표 꼴 경고
    def scan(c, path):
        for k_, (t, v) in c.items():
            if k_ in POSKEYS or k_ in ('Pos', 'Motion', 'Rotation', 'UUID'): continue
            if t == 11 and len(v) == 12: warn.append(path+k_)
            elif t == 10: scan(v, path+k_+'.')
    scan(e, ''); return e
def eid(e): return e['UUID'][1] if 'UUID' in e else None
def efloor(e):
    x, y, z = [struct.unpack('>d', p)[0] for p in e['Pos'][1][1]]; return int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
# ================================================================== 보기: 계획 만들기
def make_plan():
    t0 = time.time(); warn = []
    # 옮길 블록 엔티티·엔티티
    be_new = collections.defaultdict(list); n_be = 0
    for (cx, cz), lst in SRC_BE.items():
        for e in lst:
            x, z = ival(e, 'x'), ival(e, 'z')
            if MV[z-GZ0, x-GX0]:
                e2 = be_move(e); X, Z = ival(e2, 'x'), ival(e2, 'z'); be_new[(X >> 4, Z >> 4)].append(base64.b64encode(io.serialize('', e2)).decode()); n_be += 1
    en_move, en_new = [], collections.defaultdict(list); en_ids = collections.Counter()
    for (cx, cz), lst in SRC_EN.items():
        for e in lst:
            x, y, z = efloor(e)
            if GZ0 <= z < GZ1 and GX0 <= x < GX1 and MV[z-GZ0, x-GX0]:
                e2 = ent_move(e, warn); X, _, Z = efloor(e2)
                en_move.append(base64.b64encode(eid(e)).decode()); en_new[(X >> 4, Z >> 4)].append(base64.b64encode(io.serialize('', e2)).decode()); en_ids[e['id'][1]] += 1
    # 도착 자리에 이미 있는 엔티티(섬 밖 것) → 묻히면 뺄 목록
    buried = []; moved_set = set(en_move)
    # 청크별 계획
    index = []; blob = open(PLAN_B, 'wb'); off = 0; nchg = 0; new_chunks = []; changed_cols = 0
    for cx, cz in sorted(CH_ALL):
        c = read_chunk(cx, cz); root = c[1] if c else None
        bef, aft, bb, ba = chunk_after(cx, cz, root)
        dmask = bef != aft; bchg = bb != ba
        if not dmask.any() and not bchg.any() and not be_new.get((cx, cz)): continue
        if root is None: new_chunks.append((cx, cz))
        nchg += int(dmask.sum()); changed_cols += int(dmask.any(0).sum())
        rec = {'c': [cx, cz], 'new': root is None}
        for nm_, arr in (('bef', bef), ('aft', aft), ('bb', bb), ('ba', ba)):
            b = zlib.compress(arr.astype(np.int32).tobytes(), 6); blob.write(b); rec[nm_] = [off, len(b)]; off += len(b)
        index.append(rec)
        # 묻힐 엔티티
        e = read_chunk(cx, cz, 'entities')
        if e and MVd[cz*16-GZ0:cz*16-GZ0+16, cx*16-GX0:cx*16-GX0+16].any():
            for en in e[1].get('Entities', (9, (10, [])))[1][1]:
                u = base64.b64encode(eid(en)).decode() if eid(en) else None
                if u in moved_set: continue
                x, y, z = efloor(en)
                if not (cx*16 <= x < cx*16+16 and cz*16 <= z < cz*16+16): continue
                if MVd[z-GZ0, x-GX0] and kinds()[aft[min(max(y+64, 0), 383), z & 15, x & 15]] == 3: buried.append([u, en['id'][1], x, y, z])
    blob.close()
    keys = list(io.REG.keys); bnames = list(io.BIO.names)
    # ---- 검사
    land_hit = MVd & HAVE & (GND >= 50-DY) & ~MV          # 원래 섬이 아닌 땅·받침 위에 놓임
    others_hit = 0
    for nm, o in IS.items():
        if nm == NAME: continue
        oz, ox = np.nonzero(o['mask']); X_, Z_ = ox+o['x0']-GX0, oz+o['z0']-GZ0; ok = (X_ >= 0) & (X_ < GW) & (Z_ >= 0) & (Z_ < GH)
        others_hit += int(MVd[Z_[ok], X_[ok]].sum())
    art_hit = MVd & ART & ~MV & HAVE
    dz_, dx_ = np.nonzero(MVd); WX, WZ = dx_+GX0, dz_+GZ0
    outside = int(((WX < 0) | (WX >= 6000) | (WZ < 0) | (WZ >= 6000)).sum())
    no_chunk = int((MVd & ~HAVE).sum())
    # 맵 밖 땅(옛 바닐라): 도착 둘레 64칸 안, 맵 밖, 지반 ≥ 63, 도착 칸이 아님
    nearD = (distD <= 64) & ~MVd & HAVE & (GND >= 63-DY)
    gz, gx = np.nonzero(nearD); vanilla = int(((gx+GX0 < 0) | (gz+GZ0 < 0) | (gx+GX0 >= 6000) | (gz+GZ0 >= 6000)).sum())
    near_land = int(((distD <= 64) & ~MVd & HAVE & (GND >= 63-DY) & ~MV).sum())
    # 설치 기록 어긋남
    recs = json.load(open(SRCD/'설치기록_섬해역.json', encoding='utf8'))['섬기록']
    rec_out = []
    for e in recs:
        b = e['box']; mx_, mz_ = (b['x1']+b['x2'])//2, (b['z1']+b['z2'])//2
        if GX0 <= mx_ < GX1 and GZ0 <= mz_ < GZ1 and MV[mz_-GZ0, mx_-GX0]:
            xs_ = [b['x1'], b['x2']]; zs_ = [b['z1'], b['z2']]
            X, Z = fwd(np.array(xs_+xs_[::-1]), np.array(zs_+zs_)); X = np.asarray(X); Z = np.asarray(Z)
            nb = [int(X.min()), int(Z.min()), int(X.max()), int(Z.max())]
            rec_out.append(dict(번호=e['i'], 이름=e['label'], 설계도=e['n'], 회전=e.get('r'), 옛상자=[b['x1'], b['z1'], b['x2'], b['z2'], b['y1'], b['y2']], 새상자=nb+[b['y1'], b['y2']], 되돌리기번호=e.get('u')))
    regs = sorted({f'r.{c[0] >> 5}.{c[1] >> 5}.mca' for c in [r['c'] for r in index]})
    eregs = sorted({f'r.{cx >> 5}.{cz >> 5}.mca' for (cx, cz) in list(SRC_EN.keys())+list(en_new.keys())})
    zl, xl = np.nonzero(MVd);
    summary = dict(태그=TAG, 섬=NAME, 요청=dict(dx=DX, dz=DZ, 회전=ROT), 실제변환=dict(k=K, tx=TX, tz=TZ, 섬가운데_전=[round(CX), round(CZ)], 섬가운데_후=[int(round(v)) for v in fwd_pt(CX, CZ)]),
                   옮김열=int(MV.sum()), 도착열=int(MVd.sum()), 비는열=int(V.sum()), 둘레바닥고친열=int((RING & (HAi != GND)).sum()),
                   바뀌는칸=nchg, 바뀌는열=changed_cols, 바뀌는청크=len(index), 새로만들청크=len(new_chunks), 리전=regs, 엔티티리전=eregs,
                   도착범위=dict(x=[int(xl.min()+GX0), int(xl.max()+GX0)], z=[int(zl.min()+GZ0), int(zl.max()+GZ0)]),
                   블록엔티티=n_be, 엔티티=dict(en_ids), 엔티티좌표경고=sorted(set(warn)), 묻힐엔티티=buried,
                   검사=dict(받침끼리만나_기존기둥남김열=int(KEEPD.sum()), 기존땅받침위에놓임열=int(land_hit.sum()), 다른섬몸통과겹침열=others_hit, 다른인공물위열=int(art_hit.sum()), 맵밖열=outside, 청크없는열=no_chunk,
                           도착64칸안_본토땅열=near_land, 도착64칸안_맵밖옛땅열=vanilla),
                   바닥재질=floor_names, 비는칸바이옴=io.BIO.names[OCEAN_B], 설치기록어긋남=rec_out, 계산초=round(time.time()-t0, 1))
    plan = dict(summary=summary, keys=keys, biomes=bnames, index=index, be_new={f'{a},{b}': v for (a, b), v in be_new.items()},
                en_move=en_move, en_new={f'{a},{b}': v for (a, b), v in en_new.items()}, buried=[b[0] for b in buried if b[0]], src_chunks=[list(c) for c in sorted(SRC_EN.keys())])
    json.dump(plan, open(PLAN_J, 'w', encoding='utf8'), ensure_ascii=False)
    json.dump(summary, open(HERE/f'보기_{TAG}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    return summary
# ================================================================== 쓰기
def write_region_any(path, raw, patches, template_ok=True):
    """patches: {i: NBT 바이트}. 원래 없던 청크·파일도 만든다. 임시 파일로 쓰고 다시 읽어 확인."""
    data = bytearray(8192); data[4096:8192] = (raw[4096:8192] if raw else bytes(4096))
    for i in range(1024):
        oldloc = int.from_bytes(raw[i*4:i*4+4], 'big') if raw else 0
        if i in patches:
            comp = zlib.compress(patches[i], 6); rec = struct.pack('>IB', 1+len(comp), 2)+comp; rec += bytes(-len(rec) % 4096)
        elif oldloc:
            start = (oldloc >> 8)*4096; rec = raw[start:start+(oldloc & 255)*4096]
        else: continue
        assert len(rec)//4096 < 256
        data[i*4:i*4+4] = struct.pack('>I', (len(data)//4096 << 8)+len(rec)//4096); data.extend(rec)
    tmp = path.with_suffix('.b31tmp'); tmp.write_bytes(bytes(data)); check = tmp.read_bytes()
    for i in range(1024):
        if i in patches: assert io.payload(check, i) == patches[i], ('검증 실패', path.name, i)
        elif raw and int.from_bytes(raw[i*4:i*4+4], 'big'): assert io.payload(check, i) == io.payload(raw, i), ('원본 청크 불일치', path.name, i)
    tmp.replace(path)
def apply_plan():
    plan = json.load(open(PLAN_J, encoding='utf8')); S = plan['summary']
    keymap = np.array([io.REG.get(k.split('[')[0], **(dict(kv.split('=') for kv in k[k.index('[')+1:-1].split(',')) if '[' in k else {})) for k in plan['keys']], np.int32)
    bmap = np.array([io.BIO.get(b) for b in plan['biomes']], np.int32)
    blob = PLAN_B.read_bytes()
    def arr(rec, nm, shape):
        o, n = rec[nm]; a = np.frombuffer(zlib.decompress(blob[o:o+n]), np.int32).reshape(shape)
        return (keymap if nm in ('bef', 'aft') else bmap)[a]
    if not TEST:
        if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
        LOCK = ROOT/'handoff/교신/세계잠금.md'
        if any('BearTycoon_W07_건축배치' in l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and '세계 |' not in l): sys.exit('다른 잠금 줄이 있어 쓰지 않음')
        bk = WS/f'백업/16-0/{TAG}_전'
    else:
        bk = WORLD.parent/f'백업_{TAG}_전'
    regs = sorted({(r['c'][0] >> 5, r['c'][1] >> 5) for r in plan['index']})
    eregs = sorted({(int(a) >> 5, int(b) >> 5) for a, b in plan['src_chunks']} | {(int(k.split(',')[0]) >> 5, int(k.split(',')[1]) >> 5) for k in plan['en_new']})
    made = []
    for kind, lst in (('region', regs), ('entities', eregs)):
        d = bk/kind; d.mkdir(parents=True, exist_ok=True)
        for rx, rz in lst:
            f_ = (REGD if kind == 'region' else ENTD)/f'r.{rx}.{rz}.mca'
            if f_.exists() and not (d/f_.name).exists(): shutil.copy2(f_, d/f_.name)
            if not f_.exists(): made.append(f'{kind}/{f_.name}')
    if not TEST:
        LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | 16-0 섬되돌림 | {time.strftime("%m-%d %H:%M")} | {TAG} |\n', encoding='utf8')
    stat = collections.Counter()
    try:
        template = None
        byreg = collections.defaultdict(list)
        for r in plan['index']: byreg[(r['c'][0] >> 5, r['c'][1] >> 5)].append(r)
        written = {}                                    # (cx,cz) → 쓴 뒤 부피(대조용)·건너뛴 칸
        be_new = {tuple(int(v) for v in k.split(',')): v for k, v in plan['be_new'].items()}
        for (rx, rz), lst in sorted(byreg.items()):
            f_ = REGD/f'r.{rx}.{rz}.mca'; raw = f_.read_bytes() if f_.exists() and f_.stat().st_size >= 8192 else None
            patches = {}
            for r in lst:
                cx, cz = r['c']; i = (cz & 31)*32+(cx & 31)
                pl = io.payload(raw, i) if raw else None
                bef, aft = arr(r, 'bef', (384, 16, 16)), arr(r, 'aft', (384, 16, 16)); bb, ba = arr(r, 'bb', (24, 64)), arr(r, 'ba', (24, 64))
                if pl:
                    name, root = io.parse(pl); cur = io.chunk_volume(root)
                else:
                    if template is None:
                        tp = next(io.payload(region_raw('region', a, b), (z_ & 31)*32+(x_ & 31)) for (a, b), l2 in byreg.items() for rr in l2 for x_, z_ in [rr['c']] if region_raw('region', a, b) and io.payload(region_raw('region', a, b), (z_ & 31)*32+(x_ & 31)))
                        template = tp
                    name, root = io.parse(template); root = copy.deepcopy(root)
                    root['xPos'] = (3, struct.pack('>i', cx)); root['zPos'] = (3, struct.pack('>i', cz))
                    for kk in ('block_entities', 'block_ticks', 'fluid_ticks'):
                        if kk in root: root[kk] = (9, (10, []))
                    if 'structures' in root: root['structures'] = (10, {'starts': (10, {}), 'References': (10, {})})
                    for kk in ('PostProcessing', 'blending_data', 'below_zero_retrogen', 'UpgradeData', 'CarvingMask'): root.pop(kk, None)
                    if 'InhabitedTime' in root: root['InhabitedTime'] = (4, struct.pack('>q', 0))
                    cur = io.chunk_volume(root)
                    for s in root['sections'][1][1]:
                        n = struct.unpack('>b', s['Y'][1])[0]+4
                        if 0 <= n < 24: s['block_states'] = (10, io.pack_states(np.full(4096, io.AIR, np.int32)))
                    cur = np.full((384, 16, 16), io.AIR, np.int32); stat['새 청크'] += 1
                if root.get('Status', (8, ''))[1] != 'minecraft:full':     # 덜 만들어진(proto) 청크면 게임이 바닐라 지형을 마저 만든다
                    root['Status'] = (8, 'minecraft:full'); stat['덜 생성된 청크(full 로 바꿈)'] += 1
                want = aft != bef
                skip = want & (cur != bef)
                new = np.where(want & ~skip, aft, cur)
                stat['계획칸'] += int(want.sum()); stat['건너뜀(전 블록 다름)'] += int(skip.sum())
                d_ = new != cur
                for tag in ('fluid_ticks', 'block_ticks'):
                    if tag in root:
                        et, a_ = root[tag][1]; root[tag] = (9, (et, [e for e in a_ if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
                bel = root.get('block_entities', (9, (10, [])))[1][1]
                keep = [e for e in bel if not (d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16] or want[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16] and not skip[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16])]
                stat['지운 블록엔티티'] += len(bel)-len(keep)
                for b64 in be_new.get((cx, cz), []):
                    _, e = io.parse(base64.b64decode(b64)); x, y, z = io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')
                    if skip[y+64, z & 15, x & 15]: stat['못 옮긴 블록엔티티(칸 건너뜀)'] += 1; continue
                    keep = [q for q in keep if (io.gint(q, 'x'), io.gint(q, 'y'), io.gint(q, 'z')) != (x, y, z)]
                    keep.append(e); stat['옮긴 블록엔티티'] += 1
                root['block_entities'] = (9, (10, keep))
                if d_.any() or pl is None:
                    io.store_volume(root, new.astype(np.int32), cur if pl else np.full_like(cur, -1))
                cb = io.chunk_biomes(root); cbase = cb if pl else bb
                bwant = ba != bb; bskip = bwant & (cbase != bb)
                nb = np.where(bwant & ~bskip, ba, cbase); stat['바이옴 건너뜀'] += int(bskip.sum())
                if (nb != cb).any(): io.store_biomes(root, nb, cb)
                kd = kinds()[new]; na = new != io.AIR
                t_ = 384-np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
                hms = root.setdefault('Heightmaps', (10, {}))[1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
                for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
                for s in root['sections'][1][1]:
                    for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
                root['isLightOn'] = (1, b'\x00')
                patches[i] = io.serialize(name, root); written[(cx, cz)] = (new, want & ~skip, aft)
            write_region_any(f_, raw, patches); stat['쓴 리전'] += 1; stat['쓴 청크'] += len(patches)
            _raw.pop(('region', rx, rz), None)
        # 엔티티
        moved = set(plan['en_move']); buried = set(plan['buried'])
        en_new = {tuple(int(v) for v in k.split(',')): v for k, v in plan['en_new'].items()}
        echunks = {tuple(c) for c in plan['src_chunks']} | set(en_new.keys()) | {tuple(r['c']) for r in plan['index']}
        byer = collections.defaultdict(list)
        for cx, cz in echunks: byer[(cx >> 5, cz >> 5)].append((cx, cz))
        found = set(); dv = None
        for (rx, rz), lst in sorted(byer.items()):
            f_ = ENTD/f'r.{rx}.{rz}.mca'; raw = f_.read_bytes() if f_.exists() and f_.stat().st_size >= 8192 else None
            patches = {}
            for cx, cz in lst:
                i = (cz & 31)*32+(cx & 31); pl = io.payload(raw, i) if raw else None
                if pl: name, root = io.parse(pl); dv = dv or root.get('DataVersion')
                else: name, root = '', {'DataVersion': dv or (3, struct.pack('>i', 4903)), 'Position': (11, struct.pack('>2i', cx, cz)), 'Entities': (9, (10, []))}
                ents = root.get('Entities', (9, (10, [])))[1][1]; keep = []
                for e in ents:
                    u = base64.b64encode(eid(e)).decode() if eid(e) else None
                    if u in moved: found.add(u); stat['옮긴 엔티티(뺌)'] += 1; continue
                    if u in buried: stat['묻혀서 뺀 엔티티'] += 1; continue
                    keep.append(e)
                for b64 in en_new.get((cx, cz), []):
                    _, e = io.parse(base64.b64decode(b64)); keep.append(e); stat['옮긴 엔티티(넣음)'] += 1
                if len(keep) != len(ents) or en_new.get((cx, cz)):
                    root['Entities'] = (9, (10, keep)); patches[i] = io.serialize(name, root)
            if patches: write_region_any(f_, raw, patches); stat['쓴 엔티티 리전'] += 1
        stat['계획에 있었으나 없던 엔티티'] = len(moved-found)
        # 다시 읽어 대조
        bad = 0
        for (cx, cz), (new, did, aft) in written.items():
            c = read_chunk(cx, cz); v = io.chunk_volume(c[1]); bad += int((v[did] != aft[did]).sum())
        stat['다시읽기불일치'] = bad
    finally:
        if not TEST:
            LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {TAG} |' not in l)+'\n', encoding='utf8')
    res = dict(태그=TAG, 계획요약=S, 결과=dict(stat), 백업=str(bk), 새로만든파일=made)
    out = (WS/'QA/16-0') if not TEST else HERE
    out.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out/f'{TAG}_write.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    if stat['다시읽기불일치'] == 0:
        # 되돌렸으니 옮긴 기록에서 뺌(섬 마스크가 다시 원래 자리를 가리키게), 되돌림 기록은 따로
        ap = json.load(open(APPLIED_F, encoding='utf8'))
        ap = [a for a in ap if a['섬'] != NAME]; json.dump(ap, open(APPLIED_F, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        RF = APPLIED_F.parent/'섬되돌림_기록.json'; rl = json.load(open(RF, encoding='utf8')) if RF.exists() else []
        rl.append(dict(섬=NAME, 되돌린옮기기=_a, k=K, tx=TX, tz=TZ, 태그=TAG, 시각=time.strftime('%Y-%m-%d %H:%M'), 건너뜀=stat['건너뜀(전 블록 다름)']))
        json.dump(rl, open(RF, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    return res
if __name__ == '__main__':
    if MODE == '보기':
        s = make_plan()
        for k, v in s.items(): log(k, ':', json.dumps(v, ensure_ascii=False)[:600])
    else:
        # 쓰기 직전에 지금 세계로 계획을 다시 만든다(앞 보기 뒤 세계가 바뀌었으면 수가 달라짐 → 알림)
        old = json.load(open(HERE/f'보기_{TAG}.json', encoding='utf8')) if (HERE/f'보기_{TAG}.json').exists() else None
        s = make_plan()
        if old is None: log('알림: 앞서 돌린 보기가 없음. 지금 계획으로 씀')
        elif (old['바뀌는칸'], old['바뀌는청크']) != (s['바뀌는칸'], s['바뀌는청크']):
            log('알림: 보기 때와 계획이 다름', (old['바뀌는칸'], old['바뀌는청크']), '→', (s['바뀌는칸'], s['바뀌는청크']))
        r = apply_plan(); log(json.dumps(r['결과'], ensure_ascii=False))
