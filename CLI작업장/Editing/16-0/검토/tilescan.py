"""타일(128칸) 판독: 2D 지도(땅 높이·윗 블록·물·용암) + 3D 검사(물-용암 맞닿음, 뜬 덩어리, 받침 없는 풀·자갈).
stage: 'now' 또는 태그 이름(그 태그 쓰기 전). 읽기만."""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from common import *

GRAV = ('gravel', 'sand', 'red_sand', 'suspicious_sand', 'suspicious_gravel')
def tables():
    n = len(io.REG.names); N = io.REG.names; P = io.REG.props
    air = np.array([N[i] in AIRS for i in range(n)])
    plant = np.array([N[i] in PLANTS for i in range(n)])
    water = np.array([N[i] in ('water', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') or P[i].get('waterlogged') == 'true' for i in range(n)])
    lava = np.array([N[i] == 'lava' for i in range(n)])
    leaves = np.array([N[i].endswith('_leaves') for i in range(n)])
    logs = np.array([N[i].endswith('_log') or N[i].endswith('_wood') or N[i].endswith('_stem') for i in range(n)])
    grav = np.array([N[i] in GRAV for i in range(n)])
    return air, plant, water, lava, leaves, logs, grav

def scan(args):
    stage, tx, tz, changed = args          # changed: (k,3) array x,y,z or None
    M = 16
    x0, z0 = tx*128, tz*128
    V, (X0, Z0) = state_box(stage, x0-M, z0-M, x0+127+M, z0+127+M)
    air, plant, water, lava, leaves, logs, grav = tables()
    # 크기가 바뀌었을 수 있으니(새 블록 등록) 표를 V 최대값까지 늘림
    nmax = int(V.max())+1
    if nmax > len(air):
        air, plant, water, lava, leaves, logs, grav = tables()
    sx, sz = x0-X0, z0-Z0
    core = (slice(None), slice(sz, sz+128), slice(sx, sx+128))
    A = air[V]; Pl = plant[V]; Wt = water[V]; Lv = lava[V]; Lf = leaves[V]; Lg = logs[V]
    ground = ~(A | Pl | Wt | Lv | Lf | Lg)
    # 땅 높이(잎·원목·풀·물 뺀 맨 위)
    g = ground[core]; has = g.any(0)
    H = np.where(has, 383-np.argmax(g[::-1], 0)-64, -999).astype(np.int16)
    zz, xx = np.indices(H.shape)
    TOP = np.where(has, V[core][np.clip(H+64, 0, 383), zz, xx], 0).astype(np.int32)
    # 물·용암
    w = Wt[core]; WC = w.sum(0).astype(np.int16)
    WT = np.where(w.any(0), 383-np.argmax(w[::-1], 0)-64, -999).astype(np.int16)
    l = Lv[core]; LC = l.sum(0).astype(np.int16)
    # 맨 위 비공기 칸(풀 포함) 높이
    na = ~A[core]
    S = np.where(na.any(0), 383-np.argmax(na[::-1], 0)-64, -999).astype(np.int16)
    STOP = np.where(na.any(0), V[core][np.clip(S+64, 0, 383), zz, xx], 0).astype(np.int32)
    out = dict(H=H, TOP=TOP, WC=WC, WT=WT, LC=LC, S=S, STOP=STOP)
    # 물-용암 맞닿음(코어 안 물 칸 기준)
    wl = []
    W3 = Wt; L3 = Lv
    adj = np.zeros_like(W3)
    for ax in (0, 1, 2):
        for s in (1, -1):
            adj |= np.roll(L3, s, axis=ax)
    hit = W3 & adj
    hit[:, :sz, :] = False; hit[:, sz+128:, :] = False; hit[:, :, :sx] = False; hit[:, :, sx+128:] = False
    for y_, z_, x_ in zip(*np.nonzero(hit)):
        wl.append((int(X0+x_), int(y_-64), int(Z0+z_)))
    out['wl'] = wl
    # 바뀐 칸 둘레만: 뜬 덩어리·받침 없는 풀·자갈
    fl = []; up = []; ug = []
    if changed is not None and len(changed):
        ch = np.zeros(V.shape, bool)
        cx_ = changed[:, 0]-X0; cy_ = changed[:, 1]+64; cz_ = changed[:, 2]-Z0
        ok = (cx_ >= 0) & (cx_ < V.shape[2]) & (cz_ >= 0) & (cz_ < V.shape[1])
        ch[cy_[ok], cz_[ok], cx_[ok]] = True
        chd = nd.binary_dilation(ch, iterations=1)
        solid = ~(A | Wt | Lv)               # 풀·잎 포함 모든 고체
        lab, n = nd.label(solid)
        if n:
            touch = np.zeros(n+1, bool)
            touch[np.unique(lab[0])] = True                         # 맨 아래층
            for sl in (lab[:, 0, :], lab[:, -1, :], lab[:, :, 0], lab[:, :, -1]): touch[np.unique(sl)] = True
            size = np.bincount(lab.ravel(), minlength=n+1)
            cand = np.unique(lab[chd & solid])
            for c in cand:
                if c == 0 or touch[c]: continue
                m = lab == c
                yy, zz2, xx2 = np.nonzero(m)
                # 코어 안 덩어리만
                if not ((zz2.min() >= sz) and (zz2.min() < sz+128) and (xx2.min() >= sx) and (xx2.min() < sx+128)): continue
                names = np.unique(V[m])
                fl.append(dict(칸=int(size[c]), x=(int(X0+xx2.min()), int(X0+xx2.max())), y=(int(yy.min()-64), int(yy.max()-64)), z=(int(Z0+zz2.min()), int(Z0+zz2.max())),
                               블록=[io.REG.keys[i].split('[')[0][10:] for i in names][:6]))
        below = np.roll(V, 1, axis=0)       # below[y] = V[y-1]
        bad_base = air[below] | water[below] | lava[below] | plant[below]
        Pk = io.REG.props
        nkeys = len(io.REG.keys)
        upper = np.array([Pk[i].get('half') == 'upper' for i in range(nkeys)]); lower = np.array([Pk[i].get('half') == 'lower' for i in range(nkeys)])
        base = np.array([io.REG.names[i] for i in range(nkeys)])
        above = np.roll(V, -1, axis=0)
        ok_up = upper[V] & lower[below] & (base[V] == base[below])
        bad_lo = lower[V] & ~(upper[above] & (base[V] == base[above]))
        bp = ((Pl & bad_base & ~ok_up) | (bad_lo & Pl)) & chd; bp[0] = False
        bg = grav[V] & (air[below] | water[below] | lava[below] | plant[below]) & chd; bg[0] = False
        for arr, lst in ((bp, up), (bg, ug)):
            m = arr.copy(); m[:, :sz, :] = False; m[:, sz+128:, :] = False; m[:, :, :sx] = False; m[:, :, sx+128:] = False
            for y_, z_, x_ in zip(*np.nonzero(m)):
                lst.append((int(X0+x_), int(y_-64), int(Z0+z_), io.REG.keys[V[y_, z_, x_]].split('[')[0][10:], io.REG.keys[V[y_-1, z_, x_]].split('[')[0][10:]))
    out['floating'] = fl; out['unsup_plant'] = up; out['unsup_grav'] = ug
    out['keys'] = list(io.REG.keys)
    out['tx'] = tx; out['tz'] = tz; out['stage'] = stage
    return out
