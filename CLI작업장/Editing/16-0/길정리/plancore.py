"""16-0 길정리 계획 공용: 세계 상자 읽기(읽기만), 땅 윗면, 블록 키, 바뀐 칸 저장, 전후 그림.
바뀐 칸 파일(npz): x, y, z, before(키 문자열), after(키 문자열), part. 키 = 'minecraft:이름[속성=값,...]'(b31_io.REG.keys 형식)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(HERE))
import b94_lib as L
import b31_io as io
import scanlib as S
import vis
PREV = WS/'Preview'/'16-0'
SLABOF = {'stone': 'stone_slab', 'andesite': 'andesite_slab', 'diorite': 'diorite_slab', 'granite': 'granite_slab', 'tuff': 'tuff_slab', 'gravel': 'andesite_slab',
          'cobblestone': 'cobblestone_slab', 'mossy_cobblestone': 'mossy_cobblestone_slab', 'calcite': 'diorite_slab', 'deepslate': 'cobbled_deepslate_slab',
          'cobbled_deepslate': 'cobbled_deepslate_slab', 'blackstone': 'blackstone_slab', 'basalt': 'blackstone_slab', 'smooth_basalt': 'blackstone_slab',
          'sand': 'sandstone_slab', 'sandstone': 'sandstone_slab', 'red_sand': 'red_sandstone_slab', 'red_sandstone': 'red_sandstone_slab',
          'mud': 'mud_brick_slab', 'packed_mud': 'mud_brick_slab', 'clay': 'mud_brick_slab'}
SOIL = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'dirt_path', 'mycelium', 'moss_block'}
def ID(name, **p): return io.REG.get(name, **p)
def kid(key):
    if '[' in key:
        n, p = key[:-1].split('[', 1); props = dict(kv.split('=', 1) for kv in p.split(','))
    else: n, props = key, {}
    return io.REG.get(n, **props)
def nm(i): return io.REG.names[i]
def key(i): return io.REG.keys[i]
def read(x0, z0, x1, z1):
    V, o = L.read_box(x0, z0, x1, z1); return V, o
def tabs():
    N, pl, tr, fl, lava, wat, nat, log_, dp = S._tabs()
    return dict(pl=pl, tr=tr, fl=fl, wat=wat, nat=nat, log=log_, dp=dp)
def surface(V):
    """땅 윗면 y 번호(0..383, -1 없음)와 그 블록 번호. 풀·잎·원목·물은 땅이 아님(반블록은 땅)."""
    T = tabs(); solid = ~T['pl'][V] & ~T['tr'][V] & ~T['fl'][V]
    gy = 383-np.argmax(solid[::-1], 0); gy[~solid.any(0)] = -1
    top = np.take_along_axis(V, np.clip(gy, 0, 383)[None], 0)[0]
    return gy, top
def art_mask(V, gy):
    """윗면 −2..+6 에 자연이 아닌 단단한 블록(흙길 턱 반블록 mud_brick_slab 은 뺌)."""
    T = tabs(); N = io.REG.names
    slab = np.array([n == 'mud_brick_slab' for n in N]); solid = ~T['pl'] & ~T['tr'] & ~T['fl']
    bad = solid & ~T['nat'] & ~slab
    yy = np.arange(384)[:, None, None]
    return (bad[V] & (yy >= gy[None]-2) & (yy <= gy[None]+6)).any(0)
def trunk_mask(V, gy, up=4):
    T = tabs(); yy = np.arange(384)[:, None, None]
    return (T['log'][V] & (yy > gy[None]) & (yy <= gy[None]+up)).any(0)
def tree_mask(V, gy, up=40):
    T = tabs(); yy = np.arange(384)[:, None, None]
    return (T['tr'][V] & (yy > gy[None]) & (yy <= gy[None]+up)).any(0)
def water_mask(V, gy):
    T = tabs(); yy = np.arange(384)[:, None, None]
    return (T['wat'][V] & (yy > gy[None])).any(0) | T['wat'][np.take_along_axis(V, np.clip(gy, 0, 383)[None], 0)[0]]
def save_changes(V0, V, o, path, part):
    D = V != V0; y, z, x = np.nonzero(D)
    b = np.array([key(i) for i in V0[y, z, x]], dtype=object); a = np.array([key(i) for i in V[y, z, x]], dtype=object)
    np.savez_compressed(path, x=x+o[0], y=y-64, z=z+o[1], before=b.astype(str), after=a.astype(str), part=np.array(part))
    return len(x)
# ---------- 그림 ----------
def surf_color(V, gy, top, plants=True):
    """위에서 본 색: 윗면 블록 색 + 그림자, 윗면 위 풀은 살짝 초록, 물 파랑."""
    names = io.REG.names; tb = vis.table(names)
    G = gy.astype(np.float32)-64
    tb = tb.copy(); tb[ID('dirt_path')] = (236, 140, 40)
    for i, n in enumerate(io.REG.names):
        if n == 'mud_brick_slab': tb[i] = (196, 112, 52)
    col = tb[top].copy()*vis.shade(G)[..., None]
    T = tabs(); up = np.take_along_axis(V, np.clip(gy+1, 0, 383)[None], 0)[0]
    if plants:
        pm = T['pl'][up] & ~np.isin(up, [io.AIR]) & np.array([n not in ('air', 'cave_air', 'snow') for n in names])[up]
        col[pm] = col[pm]*0.75+np.array([70, 140, 50])*0.25
    wm = water_mask(V, gy); col[wm] = (63, 118, 228)
    return G, col
def top_pair(V0, V, o, x0, z0, x1, z1, k, title, mark=None):
    sl = (slice(z0-o[1], z1-o[1]), slice(x0-o[0], x1-o[0]))
    ims = []
    for VV, lab in ((V0, '전'), (V, '후')):
        gy, top = surface(VV[:, sl[0], sl[1]]); G, col = surf_color(VV[:, sl[0], sl[1]], gy, top)
        cont = (np.floor(G) != np.floor(np.roll(G, 1, 0))) | (np.floor(G) != np.floor(np.roll(G, 1, 1))); col[cont] *= 0.85
        im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((int((x1-x0)*k), int((z1-z0)*k)), Image.NEAREST)
        d = ImageDraw.Draw(im); d.text((6, 4), lab, fill='white', font=vis.FB, stroke_width=2, stroke_fill='black')
        step = 50 if (x1-x0) <= 400 else 100
        for x in range((x0//step+1)*step, x1, step):
            X = (x-x0)*k; d.line([X, 0, X, 8], fill='white', width=2); d.text((X+2, 8), str(x), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
        for z in range((z0//step+1)*step, z1, step):
            Z = (z-z0)*k; d.line([0, Z, 8, Z], fill='white', width=2); d.text((10, Z-7), str(z), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
        if mark:
            for (mx, mz, t) in mark:
                X, Z = (mx-x0)*k, (mz-z0)*k; d.ellipse([X-5, Z-5, X+5, Z+5], outline='red', width=2); d.text((X+7, Z-8), t, fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
        ims.append(im)
    W_, H_ = ims[0].size; out = Image.new('RGB', (W_*2+10, H_+34), 'white')
    out.paste(ims[0], (0, 34)); out.paste(ims[1], (W_+10, 34)); ImageDraw.Draw(out).text((6, 6), title, fill='black', font=vis.FS)
    return out
def eye_pair(V0, V, o, ex, ez, yaw, title, eh=1.7, far=160, fov=70, W=760, Hs=360, pitch=0.0):
    ims = []
    for VV, lab in ((V0, '전'), (V, '후')):
        gy, top = surface(VV); G, col = surf_color(VV, gy, top)
        im = vis.eye(G, col, o[0], o[1], ex, ez, eh, yaw, W=W, Hs=Hs, fov=fov, far=far, pitch=pitch)
        ImageDraw.Draw(im).text((6, 4), lab, fill='white', font=vis.FB, stroke_width=2, stroke_fill='black'); ims.append(im)
    out = Image.new('RGB', (W*2+10, Hs+34), 'white'); out.paste(ims[0], (0, 34)); out.paste(ims[1], (W+10, 34))
    ImageDraw.Draw(out).text((6, 6), title, fill='black', font=vis.FS); return out
def stack(imgs, path):
    Wm = max(i.width for i in imgs); Ht = sum(i.height+8 for i in imgs)
    out = Image.new('RGB', (Wm, Ht), 'white'); y = 0
    for i in imgs: out.paste(i, (0, y)); y += i.height+8
    out.save(path); return path
