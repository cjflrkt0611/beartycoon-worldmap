"""16-0 마을길 그림용: 게임 jar(26.2)의 블록 그림을 읽어(읽기만) 눈높이 그림에 입힌다.
tex_table(names, tint) → (TOP[n,16,16,3], SIDE[n,16,16,3]) / eye_tex(...) → PIL 그림"""
import os, io as _io, zipfile
import numpy as np
from PIL import Image
JAR = os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')
_Z = None; _C = {}
def _png(nm):
    global _Z
    if nm in _C: return _C[nm]
    if _Z is None: _Z = zipfile.ZipFile(JAR)
    p = f'assets/minecraft/textures/block/{nm}.png'
    try: im = Image.open(_io.BytesIO(_Z.read(p))).convert('RGBA')
    except KeyError: _C[nm] = None; return None
    a = np.asarray(im, np.float32)[:16, :16]
    rgb = a[..., :3]; al = a[..., 3:4]/255
    rgb = rgb*al+np.array([0, 0, 0], np.float32)*(1-al)
    _C[nm] = rgb; return rgb
# 블록 이름 → (윗면 그림, 옆면 그림, 물들임)
MAP = {'grass_block': ('grass_block_top', 'grass_block_side', 'grass'), 'dirt_path': ('dirt_path_top', 'dirt_path_side', None),
       'podzol': ('podzol_top', 'podzol_side', None), 'sandstone': ('sandstone_top', 'sandstone', None), 'smooth_sandstone': ('sandstone_top', 'sandstone_top', None),
       'red_sandstone': ('red_sandstone_top', 'red_sandstone', None), 'smooth_red_sandstone': ('red_sandstone_top', 'red_sandstone_top', None),
       'mycelium': ('mycelium_top', 'mycelium_side', None), 'snow_block': ('snow', 'snow', None), 'smooth_stone': ('smooth_stone', 'smooth_stone_slab_side', None),
       'water': ('water_still', 'water_still', 'water'), 'chiseled_sandstone': ('sandstone_top', 'chiseled_sandstone', None)}
def _names_for(n):
    if n in MAP: return MAP[n]
    base = n
    for suf in ('_slab', '_stairs', '_wall'):
        if base.endswith(suf): base = base[:-len(suf)]; break
    if base in MAP: return MAP[base]
    if base.endswith('_brick'): base = base+'s'
    if base.endswith(('_log', '_stem')): return (base+'_top', base, None)
    if base.endswith('_wood'): return (base[:-5]+'_log', base[:-5]+'_log', None)
    if base.endswith('_leaves'): return (base, base, 'leaf')
    if base == 'smooth_sandstone': return MAP['smooth_sandstone']
    return (base, base, None)
def tex_table(names, colors, grass=(124, 189, 107), leaf=(90, 140, 60), water=(60, 100, 210)):
    n = len(names); TOP = np.zeros((n+1, 16, 16, 3), np.float32); SIDE = np.zeros((n+1, 16, 16, 3), np.float32)
    for i, nm in enumerate(names):
        t, s, ti = _names_for(nm)
        a, b = _png(t), _png(s)
        if a is None: a = np.ones((16, 16, 3), np.float32)*np.array(colors[i], np.float32)*(0.92+0.16*np.random.default_rng(i).random((16, 16, 1)))
        if b is None: b = a
        if ti == 'grass':
            a = a/255*np.array(grass, np.float32)*1.0
            if nm == 'grass_block':
                ov = _png('grass_block_side_overlay')
                if ov is not None:
                    m = ov.sum(-1, keepdims=True) > 30; b = np.where(m, ov/255*np.array(grass, np.float32), b)
        elif ti == 'leaf': a = a/255*np.array(leaf, np.float32)*1.3; b = a
        elif ti == 'water': a = a/255*np.array(water, np.float32)*1.6; b = a
        TOP[i], SIDE[i] = a, b
    TOP[n] = SIDE[n] = 120
    return TOP, SIDE

def eye_tex(top, tid, sid, TOP, SIDE, x0, z0, cam, yaw, pitch=-8, W=900, H=460, fov=75, maxd=260, canopy=None, leaf_id=None):
    """top: 칸 윗면 Y(블록 윗면 = top+1), tid/sid: 윗면·옆면 블록 번호. cam=(x,y,z), yaw 0=남(+z) 90=서 180=북 270=동.
    canopy=(밑,꼭대기) 잎 덩어리(leaf_id 그림)."""
    Hm, Wm = top.shape
    yr, pr = np.radians(yaw), np.radians(pitch)
    fwd = np.array([-np.sin(yr)*np.cos(pr), np.sin(pr), np.cos(yr)*np.cos(pr)])
    right = np.array([-np.cos(yr), 0, -np.sin(yr)]); up = np.cross(right, fwd)
    f = (W/2)/np.tan(np.radians(fov/2))
    u = (np.arange(W)-W/2+.5)/f; v = -(np.arange(H)-H/2+.5)/f
    D = fwd[None, None]+u[None, :, None]*right[None, None]+v[:, None, None]*up[None, None]
    D /= np.linalg.norm(D, axis=2, keepdims=True); D = D.reshape(-1, 3).astype(np.float32)
    n = len(D); col = np.zeros((n, 3), np.float32); done = np.zeros(n, bool)
    tp = top.astype(np.float32)+1
    cam = np.array(cam, np.float32); t = 0.3
    fogc = np.array([196, 212, 232], np.float32)
    prevy = np.full(n, 1e9, np.float32)
    while t < maxd and not done.all():
        idx = np.nonzero(~done)[0]
        P = cam[None]+D[idx]*t
        fx = np.floor(P[:, 0]); fz = np.floor(P[:, 2])
        xi = fx.astype(np.int32)-x0; zi = fz.astype(np.int32)-z0
        ok = (xi >= 0) & (xi < Wm) & (zi >= 0) & (zi < Hm)
        xs, zs = np.clip(xi, 0, Wm-1), np.clip(zi, 0, Hm-1); py = P[:, 1]
        tv = tp[zs, xs]
        hg = ok & (py <= tv)
        dx = P[:, 0]-fx; dz = P[:, 2]-fz
        side = (tv-py) > 0.18
        ty = np.clip(((tv-py) % 1.0)*16, 0, 15.99).astype(np.int32)
        uu = np.clip(dx*16, 0, 15.99).astype(np.int32); vv = np.clip(dz*16, 0, 15.99).astype(np.int32)
        edge_x = np.minimum(dx, 1-dx) < np.minimum(dz, 1-dz)          # 옆면이 x면(동서)인지
        us = np.where(edge_x, vv, uu)
        ct = TOP[tid[zs, xs], vv, uu]
        cs = SIDE[sid[zs, xs], ty, us]*np.where(edge_x, 0.72, 0.84)[:, None]
        c = np.where(side[:, None], cs, ct)
        if canopy is not None:
            cb, ctop = canopy
            hc = ok & ~hg & (py >= cb[zs, xs]) & (py <= ctop[zs, xs]+1)
            lc = TOP[leaf_id, vv, uu]*0.85
            c = np.where(hc[:, None], lc, c); hg = hg | hc
        if hg.any():
            fog = min(1.0, t/maxd)**1.6*0.8
            col[idx[hg]] = c[hg]*(1-fog)+fogc*fog; done[idx[hg]] = True
        t += 0.05 if t < 6 else (0.1 if t < 16 else (0.25 if t < 50 else (0.5 if t < 120 else 1.0)))
    img = col.reshape(H, W, 3); m = ~done.reshape(H, W)
    sk = np.linspace(0, 1, H)[:, None, None]; skc = np.array([120, 170, 230])*(1-sk)+np.array([210, 225, 240])*sk
    img[m] = np.broadcast_to(skc, (H, W, 3))[m]
    return Image.fromarray(np.uint8(np.clip(img, 0, 255)))
