"""16-0 마을길 공용(읽기만): 판독 불러오기, 설치 기록, 색, 그림 도구."""
import sys, json
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
HERE = Path(__file__).resolve().parent; PV = WS/'Preview'/'16-0'
sys.path.insert(0, str(WS/'Editing'/'12-2'))
from c12 import color_of, shade, eye_render, FN, ticks, label, hstack, vstack   # noqa: E402
from PIL import Image, ImageDraw   # noqa: E402

def load(vil):
    d = np.load(HERE/f'판독_{vil}.npz')
    D = {k: d[k] for k in d.files}
    D['names'] = [str(s) for s in D['names']]; D['keys'] = [str(s) for s in D['keys']]
    D['doors'] = json.load(open(HERE/f'판독_{vil}_문.json', encoding='utf8'))
    D['X0'], D['Z0'] = [int(v) for v in D['origin']]
    return D

def records():
    out = []
    for line in open(WS/'Editing/15-1/설치기록_목록.txt', encoding='utf8'):
        t = line.split()
        if len(t) < 8: continue
        i = int(t[0]); nums = [int(v) for v in t[-6:]]; code = t[-7]; name = ' '.join(t[1:-7])
        out.append(dict(i=i, 이름=name, 코드=code, x0=nums[0], z0=nums[1], x1=nums[2], z1=nums[3], y0=nums[4], y1=nums[5]))
    return out

def recs_in(D, pad=0):
    X0, Z0 = D['X0'], D['Z0']; SZ, SX = D['GN'].shape
    return [r for r in records() if r['x1'] >= X0-pad and r['x0'] < X0+SX+pad and r['z1'] >= Z0-pad and r['z0'] < Z0+SZ+pad]

COL2 = {'dirt_path': (160, 128, 70), 'end_stone_bricks': (218, 224, 162), 'end_stone_brick_slab': (218, 224, 162), 'packed_mud': (142, 107, 80), 'mud_bricks': (137, 104, 79), 'white_terracotta': (210, 178, 161), 'grass_block': (104, 150, 66), 'sand': (219, 207, 160), 'sandstone': (216, 203, 155), 'smooth_sandstone': (224, 214, 170),
        'cut_sandstone': (218, 206, 160), 'red_sand': (190, 103, 33), 'water': (50, 90, 200),
        'cut_red_sandstone': (186, 98, 32), 'red_sandstone': (182, 96, 30), 'smooth_red_sandstone': (186, 98, 32), 'cobblestone': (126, 126, 126),
        'mossy_cobblestone': (104, 120, 92), 'gravel': (134, 128, 126), 'moss_block': (89, 109, 45), 'andesite': (136, 136, 137), 'polished_andesite': (132, 135, 134),
        'stone_bricks': (122, 121, 122), 'cracked_stone_bricks': (118, 117, 118), 'mossy_stone_bricks': (115, 121, 105), 'rooted_dirt': (144, 104, 77),
        'coarse_dirt': (119, 85, 59), 'packed_mud': (142, 106, 79), 'stone': (125, 125, 125)}
def ground_rgb(D, which='GB'):
    names = D['names']
    lut = np.array([COL2.get(n) or color_of(n) for n in names]+[(0, 0, 0)], np.float32)
    return lut[D[which]]

def top_image(D, after=None, scale=1.0, show_trees=True, hl=None):
    """위에서 본 그림: 지면 색 + 음영, 나무 수관 어둡게, 물 파랑. after = {'GB':.., 'GN':..} 바꾼 판."""
    GN = D['GN'].astype(np.float32); GB = D['GB']
    if after is not None: GN = after['GN'].astype(np.float32); GB = after['GB']
    names = D['names']
    lut = np.array([COL2.get(n) or color_of(n) for n in names]+[(0, 0, 0)], np.float32)
    rgb = lut[GB]
    s = shade(GN)[..., None]; out = rgb*(0.50+0.70*s)
    ART = D['ART']
    if show_trees:
        SB = D['SB']; isleaf = np.array([n.endswith('_leaves') for n in names]+[False])[SB]
        tr = isleaf & (D['SY'] > D['GN']+2)
        out = np.where(tr[..., None], out*0.72+np.array([30, 70, 25], np.float32)*0.28, out)
    wet = D['FLV'] > D['GN']
    out = np.where(wet[..., None], np.array([55, 95, 205], np.float32)*(0.8+0.25*s), out)
    # 건물(인공) = 맨 위 블록 색
    lutS = np.array([color_of(n) for n in names]+[(0, 0, 0)], np.float32)
    bm = D['ART'] & ~wet
    out = np.where(bm[..., None], lutS[D['SB']]*0.85, out)
    if hl is not None:
        for m, c, a in hl: out = np.where(m[..., None], out*(1-a)+np.array(c, np.float32)*a, out)
    im = Image.fromarray(np.uint8(np.clip(out, 0, 255)))
    if scale != 1.0: im = im.resize((int(im.width*scale), int(im.height*scale)), Image.NEAREST)
    return im
