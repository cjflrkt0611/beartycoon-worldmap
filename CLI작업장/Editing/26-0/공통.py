"""26-0 공통: 정본 상자를 읽어 npz로 두고(읽기만) 다시 씀. 그림 도구."""
import sys, importlib.util, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; ROOT = WS.parent; ED = Path(__file__).resolve().parent; PV = WS/'Preview/26-0'; PV.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(WS/'Source'))
def mod(n, p): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
C = mod('C', WS/'Source/12-13_공통.py'); import b31_io as io, b94_lib as L
BOX = {'쌍둥이': (1440, 2080, 3440, 4176, -40, 210), '신전': (4752, 5392, 1552, 2032, 60, 300)}
R = lambda n, **k: io.REG.get(n, **k)
def ids(keys):
    o = []
    for k in keys:
        k = str(k); n = k.split('[')[0].split(':')[-1]; pr = dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {}; o.append(io.REG.get(n, **pr))
    return np.array(o, np.int32)
def snap(nm, fresh=False):
    f = ED/f'지금_{nm}.npz'
    if fresh or not f.exists():
        x0, x1, z0, z1, y0, y1 = BOX[nm]; V = C.load_box(Path(L.AR), x0, x1, z0, z1, y0, y1); u, i = np.unique(V, return_inverse=True)
        np.savez_compressed(f, v=i.reshape(V.shape).astype(np.uint16), keys=np.array([io.REG.keys[k] for k in u]))
    d = np.load(f); return ids(d['keys'])[d['v']]
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
def label(im, t, s=18): ImageDraw.Draw(im).text((8, 6), t, font=F(s), fill='black', stroke_width=3, stroke_fill='white'); return im
def ground(V, tree=True):
    T = C.tables(); s = ~(T['air'][V] | T['plant'][V] | T['fluid'][V] | (T['tree'][V] if tree else False)); return np.where(s.any(0), V.shape[0]-1-np.argmax(s[::-1], 0), 0)
def shade(V, k=.05):
    T = C.tables(); s = ~(T['air'][V] | T['plant'][V]); hg = np.where(s.any(0), V.shape[0]-1-np.argmax(s[::-1], 0), 0); h = hg.astype(float); gy, gx = np.gradient(h); sh = np.clip(.85+(gx+gy)*-k, .3, 1.35)
    top = V[hg, np.arange(V.shape[1])[:, None], np.arange(V.shape[2])[None]]; rgb = np.array([C.color_of(n) for n in io.REG.names]+[(0, 0, 0)], np.float32)[top]*sh[..., None]; return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
def grid_im(ims, cols=2, gap=8):
    w, h = ims[0].size; W = Image.new('RGB', (cols*(w+gap)-gap, ((len(ims)+cols-1)//cols)*(h+gap)-gap), 'white')
    for i, im in enumerate(ims): W.paste(im, ((i % cols)*(w+gap), (i//cols)*(h+gap)))
    return W
# ---- 질감 평균색으로 C.color_of 바꿈
import zipfile, glob, os, io as _io
def _tex():
    f = ED/'색.npz'
    if f.exists(): d = np.load(f); return dict(zip(d['n'].tolist(), d['c'].tolist()))
    jar = glob.glob(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))[0]; z = zipfile.ZipFile(jar); o = {}
    for n in z.namelist():
        if n.startswith('assets/minecraft/textures/block/') and n.endswith('.png'):
            a = np.asarray(Image.open(_io.BytesIO(z.read(n))).convert('RGBA'), float); m = a[..., 3] > 40
            if m.any(): o[n.split('/')[-1][:-4]] = a[m][:, :3].mean(0).tolist()
    np.savez(f, n=np.array(list(o)), c=np.array(list(o.values()))); return o
TX = _tex(); _old = C.color_of
def color_of(n):
    if n == 'grass_block': return (98, 142, 62)
    if n == 'campfire': return (232, 130, 40)
    if n in ('smooth_quartz', 'quartz_slab', 'quartz_stairs'): return tuple(TX['quartz_block_bottom'])
    if n.startswith('waxed_'): return color_of(n[6:])
    if n == 'water': return (52, 100, 190)
    if n.endswith('_leaves') and not n.startswith(('cherry', 'azalea', 'flowering')): return (62, 100, 42)
    if n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'vine'): return (92, 135, 60)
    b = n
    for s in ('_stairs', '_slab', '_wall', '_fence', '_wood'):
        if n.endswith(s): b = n[:-len(s)] + ('_log' if s == '_wood' else '')
    for c in (n+'_top', n, b, b+'s', b+'_planks', b+'_block', b+'_top', b+'_block_top', b+'_block_side'):
        if c in TX: return tuple(TX[c])
    return _old(n)
C.color_of = color_of
def load(nm): d = np.load(ED/f'새_{nm}.npz'); return ids(d['keys'])[d['v']], d
