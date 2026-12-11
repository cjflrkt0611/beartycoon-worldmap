"""16-0 화산 그림 도우미: 겉면 지도(HT·CT)에 설계 목록을 얹어 위에서 본 그림·눈높이 그림을 그린다 (세계 읽기만)."""
import sys, json, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L, CAT
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14); FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18)
class Surf:
    def __init__(self):
        d = np.load(hc.HERE/'판독_겉.npz'); self.X0, self.Z0 = [int(v) for v in d['origin']]
        self.HT = d['HT'].astype(np.int32); self.CT = d['CT'].astype(np.int32)
        self.keys = json.load(open(hc.HERE/'판독_겉_열쇠.json', encoding='utf8')); self.ki = {k: i for i, k in enumerate(self.keys)}
    def copy(self):
        s = Surf.__new__(Surf); s.__dict__ = dict(self.__dict__); s.HT = self.HT.copy(); s.CT = self.CT.copy(); s.keys = list(self.keys); s.ki = dict(self.ki); return s
    def kid(self, k):
        if k not in self.ki: self.ki[k] = len(self.keys); self.keys.append(k)
        return self.ki[k]
    def apply(self, plans):
        """plans: [(X,Y,Z,after_key 목록)] → 바뀐 열의 맨 위를 다시 계산. 128칸 타일마다 읽는다."""
        cells = collections.defaultdict(list)
        for X, Y, Z, AK in plans:
            for x, y, z, a in zip(X, Y, Z, AK): cells[(x//128, z//128)].append((x, y, z, a))
        for (tx, tz), lst in cells.items():
            xs = [c[0] for c in lst]; zs = [c[2] for c in lst]
            x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
            V, (RX, RZ) = L.read_box(x0, z0, x1, z1)
            for x, y, z, a in lst:
                nm = a.split('[')[0]; pr = {}
                if '[' in a: pr = dict(p.split('=') for p in a[a.index('[')+1:-1].split(','))
                V[y+64, z-RZ, x-RX] = io.REG.get(nm, **pr)
            CAT.refresh()
            cols = {(x, z) for x, y, z, a in lst}
            for x, z in cols:
                c = V[:, z-RZ, x-RX]; vis = ~(CAT.air[c] | CAT.plant[c]); t = np.nonzero(vis)[0]
                if len(t) == 0: continue
                t = t.max(); self.HT[z-self.Z0, x-self.X0] = t-64; self.CT[z-self.Z0, x-self.X0] = self.kid(io.REG.keys[c[t]])
    def rgb(self):
        lut = np.array([hc.color_of(k.split('[')[0].replace('minecraft:', '')) for k in self.keys]+[(0, 0, 0)], np.float32)
        return lut[np.where(self.CT < 0, len(self.keys), self.CT)]
def top_img(S, box, k=2, marks=()):
    x0, z0, x1, z1 = box
    sl = (slice(z0-S.Z0, z1-S.Z0), slice(x0-S.X0, x1-S.X0))
    H = S.HT[sl].astype(float); C = S.rgb()[sl]
    gz, gx = np.gradient(H); lam = np.clip(1+(-gx*0.5-gz*0.5)*0.10, 0.45, 1.5)
    img = np.clip(C*lam[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(img).resize(((x1-x0)*k, (z1-z0)*k), Image.NEAREST)
    return im
def cam_for(S, tx, tz, yaw, D, up=7):
    """목표(tx,tz)를 yaw 방향으로 D칸 떨어져 바라보는 카메라: (ex, ez, ey, ty)"""
    ex = int(round(tx-np.cos(np.radians(yaw))*D)); ez = int(round(tz-np.sin(np.radians(yaw))*D))
    h = S.HT[ez-S.Z0-1:ez-S.Z0+2, ex-S.X0-1:ex-S.X0+2].max()
    return ex, ez, float(h+up), float(S.HT[tz-S.Z0, tx-S.X0])
def eye_img(S, ex, ez, eye_h, yaw, W=900, Hs=430, fov=75, far=500, pitch=0.0, ey=None, target=None):
    H = S.HT.astype(float); C = S.rgb()/255.0
    sky = np.array([0.80, 0.86, 0.93]); img = np.ones((Hs, W, 3))*sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; f = (W/2)/np.tan(np.radians(fov/2))
    hz = Hs*0.55+pitch*f
    SZ, SX = H.shape
    gz, gx = np.gradient(H); lam = np.clip(1+(-gx*0.5-gz*0.5)*0.10, 0.45, 1.4)
    Cs = C*lam[..., None]
    if ey is None: ey = H[int(ez-S.Z0), int(ex-S.X0)]+eye_h
    if target is not None:                                    # (거리, 높이): 목표가 화면 60% 높이에 오게
        Dt, ty = target; hz = Hs*0.6+(ty-ey)*f/Dt
    for dist in np.arange(1.5, far, 0.5 if far < 200 else 1.0):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        xi = (xs-S.X0).astype(int); zi = (zs-S.Z0).astype(int)
        inb = (xi >= 0) & (xi < SX) & (zi >= 0) & (zi < SZ)
        xi = np.clip(xi, 0, SX-1); zi = np.clip(zi, 0, SZ-1)
        h = H[zi, xi]+1.0; sy = (hz-(h-ey)*f/(dist*np.cos(rel))).astype(int)
        fog = min(dist/far, 1)*0.55
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            top = max(sy[i], 0); img[top:ybuf[i], i] = Cs[zi[i], xi[i]]*(1-fog)+sky*fog; ybuf[i] = top
    return Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8))
def load_plan(name):
    p = np.load(hc.HERE/f'{name}.npz'); kl = json.load(open(hc.HERE/f'{name}.json', encoding='utf8'))['열쇠']
    return p['X'], p['Y'], p['Z'], [kl[i] for i in p['A']], [kl[i] for i in p['B']]
def pair(a, b, t0, t1, note=''):
    W_, H_ = a.size
    im = Image.new('RGB', (W_*2+20, H_+60), 'white'); im.paste(a, (0, 34)); im.paste(b, (W_+20, 34)); d = ImageDraw.Draw(im)
    d.text((4, 6), t0, fill='black', font=FB); d.text((W_+24, 6), t1, fill='darkred', font=FB)
    if note: d.text((4, H_+38), note, fill='black', font=FS)
    return im
# ---------------------------------------------------------------- 텍스처(26.2 jar 읽기만)
import zipfile, os, io as _bio
_JAR = None; _TEX = {}
TINT = {'grass_block_top': (0.55, 0.74, 0.42), 'short_grass': (0.55, 0.74, 0.42), 'fern': (0.55, 0.74, 0.42), 'water_still': (0.25, 0.45, 0.9)}
TEXNAME = {'grass_block': 'grass_block_top', 'basalt': 'basalt_top', 'polished_basalt': 'polished_basalt_top', 'blackstone': 'blackstone_top', 'water': 'water_still',
           'lava': 'lava_still', 'magma_block': 'magma', 'dirt_path': 'dirt_path_top', 'snow': 'snow', 'podzol': 'podzol_top', 'bubble_column': 'water_still'}
def tex(name):
    if name in _TEX: return _TEX[name]
    global _JAR
    if _JAR is None: _JAR = zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
    base = name
    for suf in ('_slab', '_stairs', '_wall'):
        if base.endswith(suf): base = base[:-len(suf)]
    if base.endswith('brick'): base += 's'
    if base == 'stone_brick': base = 'stone_bricks'
    tn = TEXNAME.get(base, base)
    arr = None
    for cand in (tn, tn+'_top', base):
        p = f'assets/minecraft/textures/block/{cand}.png'
        if p in _JAR.namelist():
            im = Image.open(_bio.BytesIO(_JAR.read(p))).convert('RGB'); a = np.asarray(im, np.float32)[:16, :16]/255.0
            if cand in TINT: a = a*np.array(TINT[cand])
            arr = a; break
    if arr is None:
        c = np.array(hc.color_of(name), np.float32)/255.0; arr = np.ones((16, 16, 3), np.float32)*c
    _TEX[name] = arr; return arr
def eye_tex(S, ex, ez, ey, yaw, W=760, Hs=380, fov=70, far=260, target=None):
    """텍스처를 입힌 눈높이 그림(높이 지도 광선)."""
    H = S.HT.astype(float); SZ, SX = H.shape
    names = [k.split('[')[0].replace('minecraft:', '') for k in S.keys]
    T = np.stack([tex(n) for n in names]+[np.zeros((16, 16, 3), np.float32)])
    ROADM = ('polished_basalt', 'smooth_basalt', 'polished_blackstone', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'polished_andesite',
             'stone_bricks', 'cracked_stone_bricks', 'polished_blackstone_slab', 'polished_blackstone_stairs', 'polished_andesite_slab', 'polished_andesite_stairs')
    st_ = tex('stone')
    TS = np.stack([(st_ if n in ROADM else tex(n))*0.78 for n in names]+[np.zeros((16, 16, 3), np.float32)])
    CT = np.where(S.CT < 0, len(names), S.CT)
    sky = np.array([0.80, 0.86, 0.93]); img = np.ones((Hs, W, 3))*sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; f = (W/2)/np.tan(np.radians(fov/2))
    hz = Hs*0.55
    if target is not None: Dt, ty = target; hz = Hs*0.62+(ty-ey)*f/Dt
    gz, gx = np.gradient(H); lam = np.clip(1+(-gx*0.5-gz*0.5)*0.12, 0.5, 1.35)
    dists = np.concatenate([np.arange(0.6, 24, 0.06), np.arange(24, 80, 0.2), np.arange(80, far, 0.7)])
    for dist in dists:
        xs = ex+0.5+np.cos(ang)*dist; zs = ez+0.5+np.sin(ang)*dist
        xi = np.floor(xs-S.X0).astype(int); zi = np.floor(zs-S.Z0).astype(int)
        inb = (xi >= 0) & (xi < SX) & (zi >= 0) & (zi < SZ)
        xi = np.clip(xi, 0, SX-1); zi = np.clip(zi, 0, SZ-1)
        h = H[zi, xi]+1.0; sy = (hz-(h-ey)*f/(dist*np.cos(rel))).astype(int)
        sel = np.nonzero(inb & (sy < ybuf))[0]
        if not len(sel): continue
        u = ((xs[sel] % 1)*16).astype(int).clip(0, 15); v = ((zs[sel] % 1)*16).astype(int).clip(0, 15)
        cid = CT[zi[sel], xi[sel]]
        col = T[cid, v, u]*lam[zi[sel], xi[sel]][:, None]
        fog = min(dist/far, 1)*0.5; col = col*(1-fog)+sky*fog
        for k, i in enumerate(sel):
            top = max(sy[i], 0); n_ = ybuf[i]-top
            if n_ > 3:                                   # 세로면: 윗면 2줄만 윗면 무늬, 나머지는 옆면(길 재질 밑은 돌)
                rows_ = np.arange(top+2, ybuf[i]); vv = ((rows_-top) % 16)
                sc = TS[cid[k], vv, u[k]]*(1-fog)+sky*fog
                img[top+2:ybuf[i], i] = sc; img[top:top+2, i] = col[k]
            else: img[top:ybuf[i], i] = col[k]
            ybuf[i] = top
    return Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8))
