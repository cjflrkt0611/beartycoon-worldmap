"""그림 공용: 위에서 본 그림(윗 블록 색 + 높이 음영), 눈높이 광선 그림(복셀 DDA). 읽기만."""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common import *
import b94_render as R
def FN(s): return ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)

def colors(keys):
    out = np.zeros((len(keys), 3), np.float32)
    for i, k in enumerate(keys):
        try: out[i] = R.color(k)[:3]
        except Exception: out[i] = (150, 150, 150)
    return out

def topview(H, TOP, keys, scale=1, light=(1, -1)):
    C = colors(keys)[TOP]
    gz, gx = np.gradient(H.astype(float))
    sh = np.clip(1.0 + 0.10*(-gx*light[0] - gz*light[1]), 0.55, 1.35)
    img = np.clip(C*sh[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(img)
    if scale != 1: im = im.resize((im.width*scale, im.height*scale), Image.NEAREST)
    return im

def label(im, text, size=18):
    d = ImageDraw.Draw(im); f = FN(size)
    w = d.textlength(text, font=f)
    d.rectangle([0, 0, w+10, size+10], fill=(0, 0, 0)); d.text((5, 3), text, fill=(255, 255, 255), font=f)
    return im

def hstack(ims, gap=6, bg=(255, 255, 255)):
    W = sum(i.width for i in ims)+gap*(len(ims)-1); H = max(i.height for i in ims)
    out = Image.new('RGB', (W, H), bg); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width+gap
    return out

def vstack(ims, gap=6, bg=(255, 255, 255)):
    W = max(i.width for i in ims); H = sum(i.height for i in ims)+gap*(len(ims)-1)
    out = Image.new('RGB', (W, H), bg); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height+gap
    return out

def render(V, origin, cam, yaw, pitch, W=960, H=540, fov=70, maxd=300, keys=None):
    """V[y+64,z,x], origin (X0,Z0). cam=(x,y,z) 세계 좌표. yaw: 마인크래프트 각도(0=남 +z, 90=서 -x, -90=동 +x). pitch: 아래가 +."""
    keys = keys or io.REG.keys
    C = colors(keys)
    trans = np.array([k.split('[')[0][10:] in ('air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'pink_petals', 'leaf_litter', 'bush', 'firefly_bush',
                                                'wildflowers', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'snow') for k in keys])
    water = np.array([k.split('[')[0][10:] in ('water', 'bubble_column') for k in keys])
    glow = np.array([k.split('[')[0][10:] in ('glowstone', 'lava', 'shroomlight', 'sea_lantern', 'magma_block') for k in keys])
    X0, Z0 = origin
    yr = np.radians(yaw); pr = np.radians(pitch)
    fwd = np.array([-np.sin(yr)*np.cos(pr), -np.sin(pr), np.cos(yr)*np.cos(pr)])
    right = np.array([-np.cos(yr), 0, -np.sin(yr)])
    up = np.cross(right, fwd)
    f = np.tan(np.radians(fov)/2)
    u = (np.arange(W)-W/2+0.5)/(W/2)*f; v = (np.arange(H)-H/2+0.5)/(W/2)*f
    uu, vv = np.meshgrid(u, v)
    d = fwd[None, None, :]+uu[..., None]*right[None, None, :]-vv[..., None]*up[None, None, :]
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    d = d.reshape(-1, 3)
    o = np.array([cam[0]-X0, cam[1]+64, cam[2]-Z0], float)    # 배열 좌표 (x, yidx, z)
    n = d.shape[0]
    pos = np.floor(o).astype(np.int64)[None, :].repeat(n, 0)
    step = np.where(d >= 0, 1, -1)
    with np.errstate(divide='ignore'):
        tdelta = np.abs(1.0/d)
        nb = np.where(d >= 0, np.floor(o)+1-o, o-np.floor(o))
        tmax = nb*tdelta
    tmax[~np.isfinite(tmax)] = 1e9; tdelta[~np.isfinite(tdelta)] = 1e9
    hit = np.full(n, -1, np.int64); face = np.zeros(n, np.int8); tt = np.zeros(n); wat = np.zeros(n)
    alive = np.ones(n, bool)
    SY, SZ, SX = V.shape
    for it in range(int(maxd*1.8)):
        idx = np.nonzero(alive)[0]
        if not len(idx): break
        tm = tmax[idx]; ax = np.argmin(tm, 1)
        t = tm[np.arange(len(idx)), ax]
        pos[idx, ax] += step[idx, ax]; tmax[idx, ax] += tdelta[idx, ax]
        p = pos[idx]
        inb = (p[:, 0] >= 0) & (p[:, 0] < SX) & (p[:, 1] >= 0) & (p[:, 1] < SY) & (p[:, 2] >= 0) & (p[:, 2] < SZ)
        out_ = ~inb | (t > maxd)
        alive[idx[out_]] = False; tt[idx[out_]] = t[out_]
        ii = idx[inb & ~out_]; pp = p[inb & ~out_]; t2 = t[inb & ~out_]; ax2 = ax[inb & ~out_]
        b = V[pp[:, 1], pp[:, 2], pp[:, 0]]
        w = water[b]; wat[ii[w]] += 1
        s = ~trans[b] & ~w
        hit[ii[s]] = b[s]; face[ii[s]] = ax2[s]; tt[ii[s]] = t2[s]; alive[ii[s]] = False
    sky = np.array([170, 205, 240], float)
    col = np.where(hit[:, None] >= 0, C[np.clip(hit, 0, None)], sky)
    shade = np.where(face == 1, 1.0, np.where(face == 0, 0.78, 0.88))
    shade = np.where(hit >= 0, shade, 1.0)
    col = col*shade[:, None]
    gl = (hit >= 0) & glow[np.clip(hit, 0, None)]
    col[gl] = np.clip(col[gl]*1.25, 0, 255)
    wa = np.clip(wat/6, 0, 0.75)
    col = col*(1-wa[:, None])+np.array([45, 85, 200])*wa[:, None]
    fog = np.clip((tt-maxd*0.45)/(maxd*0.55), 0, 1)*(hit >= 0)
    col = col*(1-fog[:, None]*0.7)+sky*fog[:, None]*0.7
    return Image.fromarray(np.clip(col, 0, 255).reshape(H, W, 3).astype(np.uint8))
