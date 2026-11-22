"""09-1 검토 그림: 4면 정면도(남·동·북·서, 정사영) + 남동 45° 등각. 유리는 밝은 하늘색 테두리로 또렷하게.

elev_sheet(blocks, path, title, before=None): before 가 있으면 위(전)·아래(후) 두 줄.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
from PIL import Image, ImageDraw, ImageFont
from schemlib import color, name_of, shape, THIN
import kit2  # noqa: F401  (색 더하기)

FACES = {'남': (0, 1), '동': (1, 0), '북': (0, -1), '서': (-1, 0)}


def _font(n=15):
    try:
        return ImageFont.truetype('malgun.ttf', n)
    except OSError:
        return ImageFont.load_default()


def elevation(B, face, s=8):
    dx, dz = FACES[face]
    best = {}
    for (x, y, z), st in B.items():
        if y < 0 or not st:
            continue
        n = name_of(st)
        if n in ('air', 'light', 'barrier', 'structure_void'):
            continue
        # u: 보는 사람 기준 왼→오른
        if face == '남':
            u, d = x, z
        elif face == '북':
            u, d = -x, -z
        elif face == '동':
            u, d = -z, x
        else:
            u, d = z, -x
        k = (u, y)
        if k not in best or d > best[k][0]:
            best[k] = (d, st)
    if not best:
        return Image.new('RGB', (10, 10), (255, 255, 255))
    us = [k[0] for k in best]; ys = [k[1] for k in best]; ds = [v[0] for v in best.values()]
    U0, U1, Y0, Y1 = min(us), max(us), min(ys), max(ys)
    D0, D1 = min(ds), max(ds)
    im = Image.new('RGB', ((U1 - U0 + 3) * s, (Y1 - Y0 + 3) * s), (236, 240, 244))
    dr = ImageDraw.Draw(im)
    for (u, y), (d, st) in best.items():
        n = name_of(st)
        c = color(n)
        f = 0.62 + 0.38 * (d - D0) / max(1, D1 - D0)       # 앞에 나온 것 밝게
        cc = tuple(min(255, int(v * f)) for v in c)
        px, py = (u - U0 + 1) * s, (Y1 - y + 1) * s
        lo, hi = shape(st)
        if 'glass' in n:
            dr.rectangle([px, py, px + s - 1, py + s - 1], fill=(150, 214, 250), outline=(20, 90, 200))
            continue
        thin = any(t in n for t in THIN)
        x0 = px + (s * 0.3 if thin else 0); x1 = px + s - 1 - (s * 0.3 if thin else 0)
        ya = py + (1 - hi) * s; yb = max(ya, py + (1 - lo) * s - 1)
        dr.rectangle([x0, ya, max(x0, x1), yb], fill=cc, outline=tuple(int(v * 0.7) for v in cc))
    # 땅 줄
    gy = (Y1 - (-1) + 1) * s - 1 if Y0 <= 0 else None
    if gy:
        dr.line([0, gy, im.width, gy], fill=(120, 150, 90), width=2)
    return im


def iso(B, a=8):
    from kit import render as _r  # noqa
    from schemlib import render
    import tempfile
    p = os.path.join(tempfile.gettempdir(), '_bt_iso.png')
    render(B, p, '', a=a)
    im = Image.open(p)
    # 왼쪽(남동) 그림만 잘라 씀
    w = im.width
    return im.crop((0, 28, int(w * 0.40), im.height)).copy()


def sheet_row(B, s):
    ims = [elevation(B, f, s) for f in FACES]
    return ims


def elev_sheet(B, path, title='', before=None, s=None):
    xs = [p[0] for p in B]; zs = [p[2] for p in B]; ys = [p[1] for p in B]
    big = max(max(xs) - min(xs), max(zs) - min(zs), max(ys))
    if s is None:
        s = 12 if big <= 20 else 9 if big <= 32 else 6 if big <= 55 else 4 if big <= 90 else 2
    rows = []
    for lab, BB in ((('전', before), ('후', B)) if before is not None else (('', B),)):
        ims = sheet_row(BB, s)
        rows.append((lab, ims))
    f = _font(15)
    W = sum(max(r[1][i].width for r in rows) for i in range(4)) + 20 * 5
    H = sum(max(i.height for i in r[1]) + 24 for r in rows) + 34
    out = Image.new('RGB', (W, H), (252, 252, 252))
    d = ImageDraw.Draw(out)
    d.text((10, 6), title + '   (정면도: 남·동·북·서, 유리 = 하늘색)', fill=(20, 20, 20), font=f)
    y = 34
    colw = [max(r[1][i].width for r in rows) for i in range(4)]
    for lab, ims in rows:
        x = 10
        for i, (fname, im) in enumerate(zip(FACES, ims)):
            d.text((x, y), f'{lab} {fname}쪽 면'.strip(), fill=(60, 60, 60), font=_font(13))
            out.paste(im, (x, y + 18))
            x += colw[i] + 20
        y += max(i.height for i in ims) + 24
    out.save(path)
    return out.size
