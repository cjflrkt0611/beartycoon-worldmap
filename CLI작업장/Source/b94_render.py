"""09-4 그림 도구: 블록 배열(이름 문자열 [y,z,x])을 등각(아이소메트릭)으로 그린다. 블록 색은 26.2 게임 jar 의 텍스처 평균색.
render_iso(O, scale=4, view=0..3) → PIL.Image"""
import os, zipfile, io as _io, functools
from pathlib import Path
import numpy as np
from PIL import Image
JAR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
_z = None
def _zip():
    global _z
    if _z is None: _z = zipfile.ZipFile(JAR)
    return _z
FIX = {'grass_block': (95, 159, 53), 'oak_leaves': (60, 120, 40), 'birch_leaves': (110, 150, 70), 'spruce_leaves': (50, 85, 55), 'jungle_leaves': (55, 140, 35),
       'dark_oak_leaves': (50, 100, 30), 'acacia_leaves': (90, 130, 40), 'vine': (60, 120, 40), 'water': (50, 90, 200), 'short_grass': (95, 150, 60), 'tall_grass': (95, 150, 60),
       'fern': (80, 130, 60), 'lantern': (230, 180, 90), 'candle': (230, 220, 200), 'iron_chain': (70, 70, 80), 'moss_carpet': (90, 110, 45)}
def base_name(n):
    n = n.split('[')[0].replace('minecraft:', '')
    return n
@functools.lru_cache(None)
def color(name):
    n = base_name(name)
    if n in FIX: return FIX[n]
    cands = [n, n + '_top', n.replace('_slab', '').replace('_stairs', '').replace('_wall', '').replace('_fence', ''), ]
    m = n.replace('_slab', '').replace('_stairs', '').replace('_wall', '').replace('_fence_gate', '').replace('_fence', '')
    cands += [m + 's', m + '_planks', m.replace('brick', 'bricks'), m + '_block']
    if n.endswith('_log') or n.endswith('_wood'): cands = [n.replace('_wood', '_log'), n]
    if n.startswith('potted_'): cands = ['flower_pot']
    for c in cands:
        try:
            im = Image.open(_io.BytesIO(_zip().read(f'assets/minecraft/textures/block/{c}.png'))).convert('RGBA')
            a = np.asarray(im, np.float32)[:16, :16]
            w = a[..., 3] > 10
            if w.any(): return tuple(int(v) for v in a[..., :3][w].mean(0))
        except KeyError:
            continue
    return (160, 150, 130)
AIRS = ('air', 'cave_air', 'void_air', 'structure_void')
def render_iso(O, scale=4, view=0, bg=(245, 245, 245)):
    """O: object 배열 [y,z,x] 블록 이름. view: 0 = 남동에서, 1·2·3 = 90°씩 돌림"""
    O = np.rot90(O, k=view, axes=(1, 2))
    H, L, W = O.shape
    s = scale
    w_img = (W + L) * s * 2 + 4*s; h_img = (W + L) * s + H * s * 2 + 4*s
    img = Image.new('RGB', (w_img, h_img), bg); px = img.load()
    canvas = np.zeros((h_img, w_img, 3), np.uint8); canvas[:] = bg
    # 칸마다 위·왼쪽·오른쪽 면. 그리는 순서: 뒤(작은 x+z)에서 앞으로, 아래에서 위로
    names = np.vectorize(base_name, otypes=[object])(O)
    order = sorted(((x + z, y, z, x) for y in range(H) for z in range(L) for x in range(W) if names[y, z, x] not in AIRS))
    for _, y, z, x in order:
        c = np.array(color(O[y, z, x]), np.float32)
        nm = names[y, z, x]
        hh = 1.0
        if nm.endswith('_slab') and 'type=double' not in O[y, z, x]: hh = 0.5
        if nm.endswith(('_carpet',)) or nm == 'snow': hh = 0.15
        cx = (x - z) * 2 * s + (L) * 2 * s + 2*s
        cy = (x + z) * s + (H - y) * 2 * s + 2*s
        top_y = cy - int(2 * s * hh) + 2*s
        # 위 면(마름모)
        for dy in range(-s, s+1):
            half = 2 * s - abs(dy) * 2
            yy = top_y + dy - s
            if 0 <= yy < h_img: canvas[yy, max(cx - half, 0):min(cx + half, w_img)] = np.clip(c * 1.08, 0, 255)
        # 왼쪽·오른쪽 면
        for k in range(2 * s):
            for dy in range(int(2 * s * hh)):
                yl = top_y + dy + (k // 2)
                xl = cx - 2 * s + k; xr = cx + 2 * s - 1 - k
                if 0 <= yl < h_img:
                    if 0 <= xl < w_img: canvas[yl, xl] = np.clip(c * 0.82, 0, 255)
                    if 0 <= xr < w_img: canvas[yl, xr] = np.clip(c * 0.64, 0, 255)
    return Image.fromarray(canvas)
