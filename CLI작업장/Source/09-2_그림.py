"""09-2 전/후 그림(읽기만): 정리 전 백업과 지금 건축배치 세계를 같은 자리에서 그려 나란히 붙인다.
 - top: 위에서 본 지도(맨 위 블록 색 + 음영), 창 하나 또는 전체 축소
 - eye: 눈높이 그림(카메라 자리·방향에서 광선을 쏴 처음 닿는 블록 색, 거리 안개)
출력 Preview/09-2/*.png
실행: python -I Source/09-2_그림.py"""
import os, sys, zipfile, io as pyio
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
BR = WS/'백업/09-2/건축배치_정리전/overworld/region'
OUT = WS/'Preview/09-2'; OUT.mkdir(parents=True, exist_ok=True)
JAR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
z = zipfile.ZipFile(JAR); TEX = {}
for nmz in z.namelist():
    if nmz.startswith('assets/minecraft/textures/block/') and nmz.endswith('.png'):
        im = np.asarray(Image.open(pyio.BytesIO(z.read(nmz))).convert('RGBA'), np.float32)[:16]
        a = im[..., 3:]/255
        if a.sum() < 1: continue
        TEX[nmz.split('/')[-1][:-4]] = (im[..., :3]*a).sum((0, 1))/a.sum()
TINT = {'grass_block': (95, 159, 53), 'short_grass': (110, 175, 60), 'tall_grass': (110, 175, 60), 'fern': (80, 140, 50), 'large_fern': (80, 140, 50),
        'vine': (72, 140, 40), 'water': (50, 90, 200), 'lava': (220, 100, 20), 'lily_pad': (40, 130, 40), 'dirt_path': (150, 122, 65)}
SUF = ('_stairs', '_slab', '_wall', '_fence_gate', '_fence', '_pressure_plate', '_button', '_trapdoor', '_door', '_sign', '_carpet')
CC = {}
def color(n):
    if n in CC: return CC[n]
    c = None
    if n in TINT: c = TINT[n]
    elif n.endswith('_leaves'): c = (55, 110, 35) if n not in ('cherry_leaves', 'azalea_leaves', 'flowering_azalea_leaves', 'pale_oak_leaves') else TEX.get(n, (180, 120, 140))
    else:
        b = n.replace('waxed_', ''); cands = [b, b+'_top', b+'_side']
        for s in SUF:
            if b.endswith(s):
                base = b[:-len(s)]; cands += [base, base+'s', base+'_planks', base.replace('brick', 'bricks'), base.replace('tile', 'tiles'), base+'_block', base.replace('_wood', '_log')]
        cands += [b.replace('_wood', '_log'), b+'_block', b+'_planks']
        for k in cands:
            if k in TEX: c = TEX[k]; break
        if c is None:
            hit = [k for k in TEX if k.startswith(b)]; c = TEX[hit[0]] if hit else (150, 150, 150)
    CC[n] = np.asarray(c, np.float32); return CC[n]
def load(base, x0, z0, w, h, y0=-64, y1=320):
    x0 -= x0 % 16; z0 -= z0 % 16; w += (-w) % 16; h += (-h) % 16
    V = np.full((y1-y0, h, w), io.AIR, np.int32); cache = {}
    for cz in range(h//16):
        for cx in range(w//16):
            X, Z = x0+cx*16, z0+cz*16; f = base/f'r.{X//512}.{Z//512}.mca'
            if f not in cache: cache[f] = f.read_bytes() if f.exists() else None
            if cache[f] is None: continue
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, cz*16:cz*16+16, cx*16:cx*16+16] = io.chunk_volume(io.parse(p)[1])[y0+64:y1+64]
    return V, x0, z0
def pal():
    N = io.REG.names
    col = np.array([color(n) for n in N], np.float32)
    air = np.array([n in ('air', 'cave_air', 'void_air') for n in N])
    return col, air
def top_img(V, scale=1):
    col, air = pal(); s = ~air[V]
    t = V.shape[0]-1-np.argmax(s[::-1], 0); t[~s.any(0)] = 0
    ids = np.take_along_axis(V, t[None], 0)[0]
    c = col[ids]
    gx = np.gradient(t.astype(np.float32), axis=1); gz = np.gradient(t.astype(np.float32), axis=0)
    sh = np.clip(1 + (-gx - gz)*0.08, 0.6, 1.3)
    img = np.clip(c*sh[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(img)
    if scale != 1: im = im.resize((im.width//scale, im.height//scale), Image.LANCZOS)
    return im
def eye_img(V, ox, oy, oz, cam, yaw, pitch, W=640, H=360, fov=70, far=220):
    """cam: 세계 좌표 (x,y,z), yaw: 0=남(+z), 90=서(-x), 180=북, 270=동 (마인크래프트 방향), pitch: 아래 +"""
    col, air = pal(); open_ = air.copy()
    N = io.REG.names
    for i, n in enumerate(N):
        if n in ('cave_air', 'void_air', 'structure_void', 'barrier', 'light'): open_[i] = True
    yr, pr = np.radians(yaw), np.radians(pitch)
    fwd = np.array([-np.sin(yr)*np.cos(pr), -np.sin(pr), np.cos(yr)*np.cos(pr)])
    right = np.array([-np.cos(yr), 0, -np.sin(yr)]); up = np.cross(right, fwd)
    f = np.tan(np.radians(fov/2)); u = (np.arange(W)-W/2+0.5)/(W/2)*f; v = -(np.arange(H)-H/2+0.5)/(W/2)*f
    U, Vv = np.meshgrid(u, v)
    d = fwd[None, None]+U[..., None]*right[None, None]+Vv[..., None]*up[None, None]; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    d = d.reshape(-1, 3); n = len(d)
    out = np.zeros((n, 3), np.float32); hit = np.zeros(n, bool); dist = np.full(n, far, np.float32); face = np.zeros(n, np.float32)
    p0 = np.array([cam[0]-ox, cam[1]-oy, cam[2]-oz], np.float32)
    step = 0.25; prev = np.floor(p0).astype(int)[None].repeat(n, 0)
    for k in range(int(far/step)):
        t = (k+1)*step; p = p0+d*t; q = np.floor(p).astype(int)
        live = ~hit
        if not live.any(): break
        qi = q[live]; ins = (qi[:, 0] >= 0) & (qi[:, 0] < V.shape[2]) & (qi[:, 1] >= 0) & (qi[:, 1] < V.shape[0]) & (qi[:, 2] >= 0) & (qi[:, 2] < V.shape[1])
        idx = np.nonzero(live)[0][ins]; qq = q[idx]
        b = V[qq[:, 1], qq[:, 2], qq[:, 0]]
        h = ~open_[b]
        hi = idx[h]
        if len(hi):
            out[hi] = col[b[h]]; hit[hi] = True; dist[hi] = t
            dd = q[hi]-prev[hi]; face[hi] = np.where(dd[:, 1] != 0, 1.0, np.where(dd[:, 0] != 0, 0.8, 0.65))
        prev = q
    sky = np.array([150, 190, 235], np.float32)
    shade = out*face[:, None]
    fog = np.clip(dist/far, 0, 1)[:, None]**2.2
    img = np.where(hit[:, None], shade*(1-fog)+sky*fog, sky)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8).reshape(H, W, 3))
def pair(a, b, title, fn):
    W = a.width+b.width+30; H = max(a.height, b.height)+50
    c = Image.new('RGB', (W, H), (250, 250, 250)); d = ImageDraw.Draw(c)
    try: ft = ImageFont.truetype('malgun.ttf', 18)
    except Exception: ft = None
    d.text((10, 8), title + '   (왼쪽: 정리 전 / 오른쪽: 정리 후)', fill=(0, 0, 0), font=ft)
    c.paste(a, (10, 40)); c.paste(b, (a.width+20, 40)); c.save(OUT/fn); print('그림', fn)
VIEWS = [  # 이름, 창(x0,z0,w,h), 눈높이 카메라 [(x,y,z,yaw,pitch)]
    ('엘프고목', (800, 2690, 440, 380), [(1180, 120, 2990, 150, 8), (900, 112, 2700, 315, 6)]),
    ('로비', (2960, 3110, 300, 240), [(3140, 200, 3330, 160, 14), (3000, 195, 3150, 300, 10)]),
    ('스팀섬', (2900, 4320, 480, 960), [(3200, 120, 5200, 160, 10), (3050, 115, 4560, 170, 12)]),
    ('바람수도원', (4820, 1640, 300, 230), [(4990, 270, 1880, 160, 12)]),
    ('화산마을', (1110, 1190, 170, 140), [(1200, 215, 1320, 160, 14)]),
]
if __name__ == '__main__':
    only = sys.argv[1:]
    for name, (x0, z0, w, h), cams in VIEWS:
        if only and name not in only and 'all' not in only: continue
        ims = []
        for base in (BR, AR):
            V, X0, Z0 = load(base, x0, z0, w, h)
            sc = 1 if max(w, h) <= 500 else 2
            ims.append((top_img(V, sc), [eye_img(V, X0, -64, Z0, (cx, cy, cz), yw, pt) for cx, cy, cz, yw, pt in cams]))
            del V
        pair(ims[0][0], ims[1][0], f'{name} 위에서 본 지도 ({x0},{z0}) {w}×{h}', f'{name}_위.png')
        for k, (cx, cy, cz, yw, pt) in enumerate(cams):
            pair(ims[0][1][k], ims[1][1][k], f'{name} 눈높이 {k+1}: 카메라 ({cx},{cy},{cz})', f'{name}_눈높이{k+1}.png')
    if not only or '전체' in only or 'all' in only:
        # 전체 축소: 8칸 = 1픽셀, 맨 위 블록 표본
        for base, tag in ((BR, '전'), (AR, '후')):
            img = np.full((6144//8, 6656//8, 3), 30, np.uint8)
            col, air = None, None
            for f in sorted(base.glob('r.*.mca')):
                rx, rz = map(int, f.name.split('.')[1:3]); raw = f.read_bytes()
                for i in range(1024):
                    p = io.payload(raw, i)
                    if p is None: continue
                    v = io.chunk_volume(io.parse(p)[1])[:, ::8, ::8]
                    col, air = pal(); s = ~air[v]; t = 383-np.argmax(s[::-1], 0)
                    ids = np.take_along_axis(v, t[None], 0)[0]
                    cz, cx = divmod(i, 32); X, Z = rx*512+cx*16+512, rz*512+cz*16
                    if 0 <= X//8 < img.shape[1]-1 and 0 <= Z//8 < img.shape[0]-1:
                        img[Z//8:Z//8+2, X//8:X//8+2] = col[ids].astype(np.uint8)
            Image.fromarray(img).save(OUT/f'전체_{tag}.png'); print('전체', tag)
