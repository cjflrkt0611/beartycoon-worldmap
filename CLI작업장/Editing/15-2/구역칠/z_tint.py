"""바이옴 풀·잎 색을 입힌 그림 도구(읽기만). 색 값은 바닐라 바이옴 색과 황혼 데이터팩 json 값을 근사한 것."""
import numpy as np
from scipy import ndimage as nd
from PIL import Image
import sys
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b70_render as R
def hx(s): s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
BC = {  # 풀, 잎
    'plains': ('91BD59', '77AB2F'), 'sunflower_plains': ('91BD59', '77AB2F'), 'forest': ('79C05A', '59AE30'), 'flower_forest': ('79C05A', '59AE30'),
    'dark_forest': ('507A32', '59AE30'), 'river': ('8EB971', '71A74D'), 'ocean': ('8EB971', '71A74D'), 'swamp': ('6A7039', '6A7039'),
    'meadow': ('83BB6D', '63A948'), 'pale_garden': ('778272', '878D76'), 'windswept_hills': ('8AB689', '6DA36B'), 'taiga': ('86B783', '68A464'),
    'savanna': ('BFB755', 'AEA42A'), 'amber': ('ac9957', 'e8ae43'), 'copper': ('a48a4c', 'c15d32'), 'maple': ('a68d54', 'de792c'),
    'old_lakebed': ('bc9c55', 'ce9148'), 'olive': ('95975a', '9b993d'), 'russet': ('8d844d', 'a54836'),
}
DEF = ('91BD59', '77AB2F')
def tint_maps(bio_names_grid, blur=2.0):
    """4×4 바이옴 이름 격자 → 칸 단위 풀·잎 색(H*4, W*4, 3), 경계는 게임 섞기처럼 흐리게"""
    gr = np.array([[hx(BC.get(n, DEF)[0]) for n in row] for row in bio_names_grid], np.float32)
    fo = np.array([[hx(BC.get(n, DEF)[1]) for n in row] for row in bio_names_grid], np.float32)
    gr = np.repeat(np.repeat(gr, 4, 0), 4, 1); fo = np.repeat(np.repeat(fo, 4, 0), 4, 1)
    for a in (gr, fo):
        for c in range(3): a[..., c] = nd.gaussian_filter(a[..., c], blur * 2)
    return gr, fo
COLX = {'short_dry_grass': (196, 176, 108), 'tall_dry_grass': (200, 178, 110), 'dead_bush': (130, 95, 50), 'dandelion': (235, 205, 40), 'poppy': (200, 35, 30),
        'red_tulip': (205, 45, 40), 'orange_tulip': (230, 125, 35), 'wildflowers': (235, 195, 60), 'cornflower': (70, 95, 205), 'pale_moss_block': (160, 165, 150),
        'oxeye_daisy': (235, 235, 225), 'azure_bluet': (225, 230, 235), 'pink_tulip': (235, 160, 190), 'white_tulip': (235, 235, 235), 'allium': (170, 100, 200)}
SMALL = {'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'dandelion', 'poppy', 'red_tulip', 'orange_tulip', 'wildflowers', 'cornflower', 'oxeye_daisy',
         'azure_bluet', 'pink_tulip', 'white_tulip', 'allium', 'lily_of_the_valley', 'blue_orchid'}
NOTINT_LEAF =('spruce', 'birch', 'cherry', 'azalea', 'pale_oak', 'mangrove')
GRASSPL = {'grass_block', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush'}
def classify(keys):
    """0 고정색, 1 풀색, 2 잎색"""
    out = []
    for k in keys:
        n = R.short(k)
        if n in GRASSPL: out.append(1)
        elif (n.endswith('_leaves') and not any(t in n for t in NOTINT_LEAF)) or n == 'vine': out.append(2)
        else: out.append(0)
    return np.array(out, np.int8)
def raycast_t(vol, keys, cam, yaw_deg, pitch_deg, W, H, fov, maxd, step, origin, gmap, fmap, morigin):
    """b70_render.raycast 와 같되 풀·잎 칸은 (x,z) 바이옴 색. gmap/fmap: [z,x,3], morigin=(mx0,mz0)"""
    L = R.lut(keys); air = np.array([R.short(k).endswith('air') for k in keys]); thin = R.is_thin(keys); cls = classify(keys)
    sn = [R.short(k) for k in keys]
    for i, n in enumerate(sn):
        if n in COLX: L[i] = COLX[n]
    small = np.array([n in SMALL for n in sn])
    X0, Y0, Z0 = origin; Yn, Zn, Xn = vol.shape; mx0, mz0 = morigin; MH, MW = gmap.shape[:2]
    yaw = np.radians(yaw_deg); pit = np.radians(pitch_deg)
    fwd = np.array([-np.sin(yaw) * np.cos(pit), -np.sin(pit), np.cos(yaw) * np.cos(pit)])
    right = np.array([-np.cos(yaw), 0, -np.sin(yaw)]); upv = np.cross(right, fwd)
    f = (W / 2) / np.tan(np.radians(fov / 2))
    u = (np.arange(W) - W / 2 + 0.5) / f; v = -(np.arange(H) - H / 2 + 0.5) / f
    dirs = fwd[None, None, :] + u[None, :, None] * right[None, None, :] + v[:, None, None] * upv[None, None, :]
    dirs /= np.linalg.norm(dirs, axis=2, keepdims=True); dirs = dirs.reshape(-1, 3)
    n = dirs.shape[0]; col = np.zeros((n, 3), np.float32); done = np.zeros(n, bool)
    p0 = np.array(cam, np.float64) - np.array([X0, Y0, Z0], np.float64)
    t = 0.5
    while t < maxd and not done.all():
        idx = np.nonzero(~done)[0]
        pts = p0[None, :] + dirs[idx] * t
        xi = np.floor(pts[:, 0]).astype(np.int64); yi = np.floor(pts[:, 1]).astype(np.int64); zi = np.floor(pts[:, 2]).astype(np.int64)
        ok = (xi >= 0) & (xi < Xn) & (yi >= 0) & (yi < Yn) & (zi >= 0) & (zi < Zn)
        b = np.zeros(len(idx), np.int64); b[ok] = vol[yi[ok], zi[ok], xi[ok]]
        hitm = ok & ~air[b]
        frp = pts - np.floor(pts)
        tuft = (frp[:, 1] < 0.6) & (np.abs(frp[:, 0] - 0.5) < 0.32) & (np.abs(frp[:, 2] - 0.5) < 0.32)
        hitm &= ~(small[b] & ~tuft)                                   # 꽃·마른 풀은 칸 가운데 낮은 다발로
        hitm &= ~(thin[b] & ~small[b] & (((xi + zi + yi) % 2) == 0))
        if hitm.any():
            hi = idx[hitm]; bb = b[hitm]
            fr = pts[hitm] - np.floor(pts[hitm]); d0 = np.minimum(fr, 1 - fr); ax = np.argmin(d0, 1)
            shade = np.where(ax == 1, 1.05, np.where(ax == 0, 0.82, 0.68))
            c = L[bb].copy()
            wx = xi[hitm] + X0 - mx0; wz = zi[hitm] + Z0 - mz0
            inm = (wx >= 0) & (wx < MW) & (wz >= 0) & (wz < MH)
            k = cls[bb]
            g_ = np.where(inm[:, None], gmap[np.clip(wz, 0, MH - 1), np.clip(wx, 0, MW - 1)], np.array(hx(DEF[0]), np.float32))
            f_ = np.where(inm[:, None], fmap[np.clip(wz, 0, MH - 1), np.clip(wx, 0, MW - 1)], np.array(hx(DEF[1]), np.float32))
            isg = (k == 1) & ((R.short_arr(keys)[bb] != 'grass_block') | (ax == 1))
            c[isg] = g_[isg] * 0.78
            sideg = (k == 1) & ~isg
            c[sideg] = c[sideg] * 0.5 + g_[sideg] * 0.78 * 0.5
            c[k == 2] = f_[k == 2] * 0.72
            c = c * shade[:, None]
            fog = np.clip(t / maxd, 0, 1) ** 1.2
            col[hi] = c * (1 - fog) + np.array([200, 214, 230]) * fog
            done[hi] = True
        t += step if t < 60 else (step * 2 if t < 200 else step * 4)
    img = col.reshape(H, W, 3)
    sk = np.linspace(0, 1, H)[:, None, None]
    skc = np.array([120, 170, 230]) * (1 - sk) + np.array([210, 225, 240]) * sk
    m = ~done.reshape(H, W); img[m] = np.broadcast_to(skc, (H, W, 3))[m]
    return Image.fromarray(np.uint8(np.clip(img, 0, 255)))
_SA = {}
def _short_arr(keys):
    k = id(keys)
    if k not in _SA or len(_SA[k]) != len(keys): _SA[k] = np.array([R.short(x) for x in keys])
    return _SA[k]
R.short_arr = _short_arr
