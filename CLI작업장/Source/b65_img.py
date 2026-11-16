"""06-5 그림 도우미(PIL): 판 모으기, 글씨, 높이 음영."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
def font(sz=14):
    for f in ('C:/Windows/Fonts/malgun.ttf', 'C:/Windows/Fonts/gulim.ttc'):
        try: return ImageFont.truetype(f, sz)
        except Exception: pass
    return ImageFont.load_default()
F = font(14); FS = font(11)
def patch_colors():
    """b41_render 색표에 없는 계단·반블록·사막 블록 색(그림 전용, 원본 모듈은 고치지 않음)"""
    import b41_render as BR
    from b31_io import REG
    add = {'sand': (219, 207, 163), 'red_sand': (190, 102, 33), 'sandstone': (216, 203, 155), 'cactus': (85, 127, 43), 'grass_block': (95, 159, 53),
           'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'stone': (125, 125, 125), 'andesite': (136, 136, 138), 'mossy_cobblestone': (100, 118, 95),
           'cobblestone': (122, 122, 122), 'snow_block': (240, 245, 250), 'podzol': (91, 63, 24), 'gravel': (131, 127, 126), 'terracotta': (152, 94, 67)}
    for k, v in add.items(): BR.COL.setdefault(k, v)
    for n in set(REG.names):
        if n in BR.COL: continue
        for suf in ('_stairs', '_slab'):
            if n.endswith(suf):
                base = n[:-len(suf)]
                for cand in (base, base+'s', base.replace('_brick', '_bricks')):
                    if cand in BR.COL: BR.COL[n] = BR.COL[cand]; break
                else: BR.COL[n] = (125, 125, 125)
    BR._T.clear()
def shade(h, lo=None, hi=None, az=315, alt=45):
    h = h.astype(float)
    lo = np.percentile(h, 1) if lo is None else lo; hi = np.percentile(h, 99) if hi is None else hi
    gz, gx = np.gradient(h)
    a = np.radians(az); e = np.radians(alt)
    sl = np.arctan(np.hypot(gx, gz)); asp = np.arctan2(-gx, gz)
    hs = np.sin(e)*np.cos(sl)+np.cos(e)*np.sin(sl)*np.cos(a-asp)
    t = np.clip((h-lo)/max(hi-lo, 1), 0, 1)
    c = np.stack([0.25+0.6*t, 0.45+0.4*t, 0.25+0.55*t**0.7], -1)
    c = c*(0.45+0.55*np.clip(hs, 0, 1))[..., None]
    return (np.clip(c, 0, 1)*255).astype(np.uint8)
def panel(rgb, title, scale=1, ext=None, marks=(), grid=None):
    """rgb: (h,w,3) uint8. ext=(x0,z0) 월드 좌표 원점(격자 글씨). marks=[(x,z,'글',(r,g,b))] 월드 좌표"""
    im = Image.fromarray(rgb)
    if scale != 1: im = im.resize((int(im.width*scale), int(im.height*scale)), Image.NEAREST)
    W, H = im.size
    out = Image.new('RGB', (W, H+22), (255, 255, 255)); out.paste(im, (0, 22))
    d = ImageDraw.Draw(out); d.text((4, 3), title, fill=(0, 0, 0), font=F)
    if ext is not None and grid:
        x0, z0 = ext
        for gx in range((x0//grid+1)*grid, x0+int(W/scale), grid):
            px = (gx-x0)*scale; d.line([(px, 22), (px, H+22)], fill=(255, 255, 255), width=1); d.text((px+2, 24), str(gx), fill=(255, 255, 255), font=FS)
        for gz in range((z0//grid+1)*grid, z0+int(H/scale), grid):
            pz = (gz-z0)*scale+22; d.line([(0, pz), (W, pz)], fill=(255, 255, 255), width=1); d.text((2, pz+2), str(gz), fill=(255, 255, 255), font=FS)
    if ext is not None:
        for (x, z, t, col) in marks:
            px, pz = (x-ext[0]+0.5)*scale, (z-ext[1]+0.5)*scale+22
            d.ellipse([px-4, pz-4, px+4, pz+4], outline=col, width=2); d.text((px+6, pz-6), t, fill=col, font=FS)
    return out
def grid_of(panels, cols, pad=6, bg=(255, 255, 255)):
    w = max(p.width for p in panels); h = max(p.height for p in panels)
    rows = (len(panels)+cols-1)//cols
    out = Image.new('RGB', (cols*(w+pad)+pad, rows*(h+pad)+pad), bg)
    for i, p in enumerate(panels): out.paste(p, (pad+(i % cols)*(w+pad), pad+(i//cols)*(h+pad)))
    return out
