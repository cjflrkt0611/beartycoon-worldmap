"""04-1B 진입로 복구 도구: B3 되돌림, 인공 블록 제거, B1 몸체 메움, 절벽면 거칠게(돌출·홈·층), 속 굴 메움, 발치 낙석 산록, 재질.
모두 Box(메모리)만 고친다."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from b41_lib import *

ED = WS/'Editing'; QA = WS/'QA'
OX, OZ = 4104, 1054
WIND = WS.parent/'바람마을/BearTycoon_B3_Wind/WorldPainter'
_A = {}
def arrays():
    if not _A:
        A = np.load(ED/'04-1A_복구.npz'); D = np.load(ED/'04-1A_판독.npz')
        _A['g_after'] = A['g_after'].astype(np.int32); _A['b3'] = D['b3_g'].astype(np.int32); _A['ws'] = D['ws_g'].astype(np.int32)
        _A['b1'] = np.load(WIND/'b1_terrain_data.npz')['height'].astype(np.int32)
        _A['gap'] = A['gap']
    return _A

def crop2(a, box, fill=0):
    """1792 격자(OX,OZ) 2D 배열 → 상자 (nz, nx)"""
    out = np.full((box.nz, box.nx), fill, a.dtype)
    z0, x0 = box.z0-OZ, box.x0-OX
    zs0, xs0 = max(z0, 0), max(x0, 0); zs1, xs1 = min(z0+box.nz, a.shape[0]), min(x0+box.nx, a.shape[1])
    out[zs0-z0:zs1-z0, xs0-x0:xs1-x0] = a[zs0:zs1, xs0:xs1]
    return out

def rect(box, x0, z0, x1, z1):
    m = np.zeros((box.nz, box.nx), bool)
    m[max(z0-box.z0, 0):max(z1-box.z0+1, 0), max(x0-box.x0, 0):max(x1-box.x0+1, 0)] = True
    return m

def ground(box, V=None):
    """열마다 맨 위 지형 칸 Y(식물·인공 블록 제외, 물은 지형 아님). 없으면 y0-1"""
    V = box.V if V is None else V
    P = props()
    terr = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
    any_ = terr.any(0)
    top = box.ny-1-np.argmax(terr[::-1], axis=0)
    return np.where(any_, top+box.y0, box.y0-1)

# ---------------------------------------------------------------- 인공 블록 제거
ART_NAMES = ('spruce_planks', 'spruce_slab', 'spruce_fence', 'spruce_stairs', 'ladder', 'dark_oak_planks', 'dark_oak_fence', 'stone_brick_stairs',
             'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'stripped_spruce_log', 'tuff_bricks', 'dark_oak_log', 'spruce_log', 'oak_fence',
             'cobblestone_wall', 'stone_brick_wall', 'stone_brick_slab', 'torch', 'wall_torch', 'lantern')
def remove_art(box, m2, ymin=-64, ymax=400, names=ART_NAMES, tag=9):
    nm = np.array(REG.names, dtype=object)
    isart = np.array([n in names for n in REG.names])
    Y = box.Y[:, None, None]
    sel = isart[box.V] & m2[None] & (Y >= ymin) & (Y <= ymax)
    box.V[sel] = AIR; box.tag[sel] = tag
    return int(sel.sum())

# ---------------------------------------------------------------- B3 되돌림
def revert_b3(box, m2, ylo=60, tag=9):
    """m2 열의 블록을 B3 원본(같은 자리)으로. 식물·인공 블록은 공기로. 반환: 바뀐 칸 수"""
    B = load_box(box.x0, box.z0, box.x1, box.z1, box.y0, box.y1, src=B3REG, fallback=None, off=B3OFF)
    P = props()
    B = np.where(P['plant'][B] | P['art'][B], AIR, B)
    Y = box.Y[:, None, None]
    sel = m2[None] & (Y >= ylo) & (box.V != B)
    # 지금 칸의 식물은 지형이 바뀌는 열에서만 정리(공기로) — B 쪽 값이 공기면 그대로 공기
    box.V[sel] = B[sel]; box.tag[sel] = tag
    return int(sel.sum())

# ---------------------------------------------------------------- 절벽면 노이즈(돌출·홈·층)
def cliff_offset(box, seed, amp=1.0):
    """여러 크기(16·6·2) + 세로 주름 + 비스듬한 층(띠가 같은 Y가 되지 않게 기울임) → (ny,nz,nx) 오프셋"""
    X, Y, Z = box.X, box.Y, box.Z
    o = 2.4*noise3(X, Y, Z, 30, seed+7, sy=40)+3.0*noise3(X, Y, Z, 16, seed, sy=22)+1.6*noise3(X, Y, Z, 6, seed+1, sy=14)+0.7*noise3(X, Y, Z, 2.2, seed+2, sy=2.2)
    warp = 7*noise2(X, Z, 45, seed+3)[None]+3*noise2(X, Z, 13, seed+4)[None]
    yy = Y[:, None, None]+warp
    period = 9+3*noise2(X, Z, 60, seed+5)[None]
    ph = (yy/period) % 1.0
    strata = 1.6*np.clip((ph-0.72)/0.28, 0, 1)-0.5          # 층 끝에서 1–2칸 튀어나온 턱(비스듬)
    gate = noise2(X, Z, 24, seed+6)[None] > -0.25           # 층 턱이 끊기게
    return amp*(o+strata*gate)

def roughen(box, zone, seed, amp=1.0, add_ok=None, cut_ok=None, tag=9, stone=None):
    """zone(3D) 안에서 고체 경계를 노이즈만큼 밀고 당긴다. add_ok/cut_ok: 2D 열 허용."""
    P = props()
    sol = P['solid'][box.V] & ~P['plant'][box.V]
    D = nd.distance_transform_edt(sol)-nd.distance_transform_edt(~sol)
    off = cliff_offset(box, seed, amp)
    new = (D+off) > 0.0
    z = zone & (np.abs(D) <= 5.5)
    if add_ok is not None: z_add = z & add_ok[None]
    else: z_add = z
    if cut_ok is not None: z_cut = z & cut_ok[None]
    else: z_cut = z
    add = z_add & new & ~sol & ~P['water'][box.V]
    cut = z_cut & ~new & sol
    st = stone if stone is not None else S('stone')
    box.V[add] = st; box.tag[add] = tag
    box.V[cut] = AIR; box.tag[cut] = tag
    # 떠 있는 작은 조각 지우기(zone 안 고체 덩어리 중 큰 덩어리와 안 붙은 것)
    sol2 = P['solid'][box.V]
    lab, n = nd.label(sol2 & zone)
    if n:
        sizes = nd.sum(np.ones_like(lab), lab, np.arange(1, n+1))
        touch = nd.binary_dilation(sol2 & ~zone) & zone
        tl = np.unique(lab[touch & (lab > 0)])
        keep = np.zeros(n+1, bool); keep[tl] = True
        fl = (lab > 0) & ~keep[lab]
        box.V[fl] = AIR; box.tag[fl] = tag
    return int(add.sum()), int(cut.sum())

# ---------------------------------------------------------------- 재질(절벽면 띠, 위는 흙·풀)
def paint(box, chg, seed, donor_top=None, grass_min=None):
    """chg(3D): 새로 생긴 고체 칸. 바깥에 드러난 면은 돌·안산암·응회암 비스듬한 띠, 꼭대기는 donor_top(풀·흙), 속은 돌.
    grass_min(2D): 이 높이 이상 윗면만 풀(절벽 중간 작은 턱은 바위)"""
    P = props()
    sol = P['solid'][box.V]
    air = ~sol
    exp = np.zeros_like(sol)
    for ax in (1, 2):
        for sh in (1, -1): exp |= np.roll(air, sh, ax)
    up_air = np.zeros_like(sol); up_air[:-1] = air[1:]
    X, Y, Z = box.X, box.Y, box.Z
    warp = 6*noise2(X, Z, 50, seed+11)[None]
    yy = Y[:, None, None]+warp
    band = np.floor(yy/5.0).astype(int)
    h = (band*2654435761+seed) & 255
    face = np.full(sol.shape, S('stone'), np.int32)
    face = np.where(h < 70, S('andesite'), face)
    face = np.where((h >= 70) & (h < 92), S('tuff'), face)
    rough = noise3(X, Y, Z, 3, seed+12) > 0.55
    face = np.where(rough, S('cobblestone'), face)
    m = chg & sol & exp & ~up_air
    box.V[m] = face[m]
    if donor_top is not None:
        # 위가 공기인 새 칸 = 풀, 그 아래 3칸 = 흙
        top = chg & sol & up_air
        if grass_min is not None:
            rocky = top & (Y[:, None, None] < grass_min[None])
            box.V[rocky] = np.where(rough[rocky], S('cobblestone'), face[rocky])
            top &= ~rocky
        box.V[top] = donor_top[0]
        for k in (1, 2, 3):
            t2 = np.zeros_like(top); t2[:-k] = top[k:]
            mm = t2 & chg & sol & ~exp
            box.V[mm] = donor_top[1]
    else:
        top = chg & sol & up_air
        box.V[top] = np.where(rough[top], S('cobblestone'), face[top])

# ---------------------------------------------------------------- 발치 낙석 산록
def talus(box, face2d, allow2d, seed, rmax=11, tag=9):
    """face2d: 절벽(새로 메운 몸체) 2D 마스크. 바깥 allow2d 열에 반지름 rmax 안에서 비탈 산록을 쌓는다."""
    mats = [S('gravel'), S('cobblestone'), S('andesite'), S('stone'), S('mossy_cobblestone'), S('coarse_dirt')]
    P = props()
    g = ground(box)
    X, Z = box.X, box.Z
    d = nd.distance_transform_edt(~face2d)
    R = 4+(rmax-4)*(0.5+0.5*noise2(X, Z, 19, seed))
    hgt = np.clip((R-d)*0.75, 0, None)+1.2*noise2(X, Z, 4, seed+1)*(d < R)
    hgt = np.where(allow2d & ~face2d & (d >= 1), np.floor(hgt), 0).astype(int)
    mats = [S('gravel'), S('cobblestone'), S('andesite'), S('stone'), S('mossy_cobblestone'), S('coarse_dirt')]
    n1 = noise2(X, Z, 5, seed+2); n2 = noise2(X, Z, 2.5, seed+3)
    pick = np.clip(((n1*0.5+0.5)*4+(n2 > 0.4)*1.5).astype(int), 0, 5)
    wat = P['water'][box.V]
    cnt = 0
    zz, xx = np.nonzero(hgt > 0)
    for z, x in zip(zz, xx):
        gy = g[z, x]-box.y0
        if gy < 0 or wat[max(gy, 0):gy+2, z, x].any(): continue
        col = box.V[gy+1:gy+1+hgt[z, x], z, x]
        if (P['log'][col]).any() or (P['art'][col]).any(): continue
        if box.V[gy, z, x] in (S('dirt_path'),): continue
        for k in range(1, hgt[z, x]+1):
            c = box.V[gy+k, z, x]
            if not (P['air'][c] or P['plant'][c]): break
            box.V[gy+k, z, x] = mats[pick[z, x]] if k == hgt[z, x] else (S('stone') if k < hgt[z, x]-1 else mats[(pick[z, x]+1) % 4])
            box.tag[gy+k, z, x] = tag; cnt += 1
        # 맨 위 칸 바로 위 풀(두 칸 식물) 정리
        t = gy+hgt[z, x]+1
        if t < box.ny and P['plant'][box.V[t, z, x]] and not P['log'][box.V[t, z, x]]: box.V[t, z, x] = AIR
    # 굴러떨어진 큰 바위(2–3칸 덩어리)
    rng = np.random.default_rng(seed)
    cand = np.argwhere((d > 2) & (d < R) & allow2d & ~face2d)
    for i in rng.choice(len(cand), min(len(cand)//160, 60), replace=False) if len(cand) else []:
        z, x = cand[i]; gy = g[z, x]-box.y0
        r = rng.uniform(1.0, 1.8)
        for dz in range(-2, 3):
            for dx in range(-2, 3):
                for dy in range(0, 3):
                    if dx*dx+dz*dz+(dy*1.4)**2 <= r*r and 0 <= z+dz < box.nz and 0 <= x+dx < box.nx:
                        gy2 = g[z+dz, x+dx]-box.y0+1+dy
                        if 0 <= gy2 < box.ny and P['air'][box.V[gy2, z+dz, x+dx]]:
                            box.V[gy2, z+dz, x+dx] = S('mossy_cobblestone') if rng.random() < 0.3 else S('stone'); box.tag[gy2, z+dz, x+dx] = tag; cnt += 1
    return cnt

# ---------------------------------------------------------------- B1 몸체 메움 (E4·E5)
def fill_body(box, fill2d, target2d, seed, tag=9):
    """fill2d 열을 target2d 높이까지 메운다(식물·나무는 메움 높이 위 30칸까지 지움). 반환: 새 고체 칸 수"""
    P = props()
    g = ground(box)
    Y = box.Y[:, None, None]
    # 열 안 나무(줄기·잎) 정리: 메울 열에서 지금 지면 위
    plant = (P['plant'][box.V] | P['log'][box.V] | P['leaf'][box.V]) & fill2d[None] & (Y > g[None]) & (Y <= target2d[None]+30)
    box.V[plant] = AIR
    sel = fill2d[None] & (Y <= target2d[None]) & ~P['solid'][box.V]
    box.V[sel] = S('stone'); box.tag[sel] = tag
    return int(sel.sum())

def fill_galleries(box, region2d, ymin, tag=9):
    """region2d 열 안 닫힌 빈칸 덩어리(상자 가장자리·하늘과 안 닿음)를 돌로 메움(물 칸 제외)."""
    P = props()
    emp = ~P['solid'][box.V] & ~P['water'][box.V]
    lab, n = nd.label(emp)
    if n == 0: return 0
    border = np.zeros(n+1, bool)
    for sl in (lab[0], lab[-1], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]):
        border[np.unique(sl)] = True
    Y = box.Y[:, None, None]
    inreg = region2d[None] & (Y >= ymin)
    cnt_in = nd.sum(inreg, lab, np.arange(1, n+1)); cnt = nd.sum(np.ones_like(inreg), lab, np.arange(1, n+1))
    ok = np.zeros(n+1, bool); ok[1:] = (cnt_in >= 0.6*cnt) & (cnt_in > 0)
    ok &= ~border
    m = ok[lab] & (lab > 0)
    box.V[m] = S('stone'); box.tag[m] = tag
    return int(m.sum())

def donor_top_blocks(box, fill2d):
    """메운 열 꼭대기 재질: 둘레 성한 열에서 가장 흔한 (맨 위, 그 아래) 조합"""
    from collections import Counter
    g = ground(box)
    ring = nd.binary_dilation(fill2d, iterations=6) & ~nd.binary_dilation(fill2d, iterations=1)
    c = Counter()
    for z, x in np.argwhere(ring)[::7]:
        gy = g[z, x]-box.y0
        if 1 <= gy < box.ny: c[(int(box.V[gy, z, x]), int(box.V[gy-1, z, x]))] += 1
    for (a, b), _ in c.most_common():
        if REG.names[a] in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite') and REG.names[b] in ('dirt', 'stone', 'andesite', 'coarse_dirt'):
            return a, b
    return S('grass_block', snowy='false'), S('dirt')
