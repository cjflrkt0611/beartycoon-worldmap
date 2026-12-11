# 섬 배치 안별 지도: 바탕(정본 판독) 위에 섬을 옮긴 모습을 붙여 그린다(시안 그림, 세계 쓰기 0).
# 그림 1 (나) 서쪽 배치 전체 지도: 지금 / 안1 / 안2 / 안3 / 안4
# 그림 2 (나) ★안 확대(엘프 서쪽)
# 그림 3 (가) 쌍둥이 배치: 지금 / T1 / T2 / T3 (바다 섬 해역 확대, 멜레멜레·아칼라는 옮겨 간 뒤로 비움)
import sys, json, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source')); sys.path.insert(0, str(ROOT/'CLI작업장'/'Editing'/'12-2'))
from c12 import FN
import importlib; P = importlib.import_module('p0_공통')
OUT = ROOT/'CLI작업장'/'Preview'/'16-0'
BASE = np.array(Image.open(HERE/'_바탕_반.png')).astype(np.uint8)       # 1점 = 2칸, 원점 (−512, −512)
BX, BZ = -512, -512
IS = P.isl_masks(); FIN = json.load(open(HERE/'최종자리.json', encoding='utf8'))
D = P.data(); G = D['ground']; DX0, DZ0 = D['X0'], D['Z0']
SEA_COL = np.array([46, 118, 214], np.uint8)
def px(x, z): return (x-BX)//2, (z-BZ)//2
def move_mask(name):
    """옮김 마스크(몸통 6칸 넓힘 + 몸통 40칸 안 인공물)와 같은 꼴로 그림에 쓸 마스크"""
    isl = IS[name]; m = nd.binary_dilation(np.pad(isl['mask'], 8), iterations=6)
    return m, isl['x0']-8, isl['z0']-8
def fill_sea(img, hole):
    """빈 자리를 둘레 깊은 바다 색으로 부드럽게 메운다(그림용: 옮긴 뒤 해저를 둘레와 이어 메우는 모습)"""
    zz, xx = np.nonzero(hole)
    if not len(zz): return img
    a0, a1 = max(zz.min()-120, 0), min(zz.max()+121, img.shape[0]); b0, b1 = max(xx.min()-120, 0), min(xx.max()+121, img.shape[1])
    sub = img[a0:a1, b0:b1].astype(np.float32); h = hole[a0:a1, b0:b1]
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    w = (~h & (b > 150) & (r < 75) & (b > g+40)).astype(np.float32)
    if w.sum() < 50: w = (~h & (b > 150) & (r < 110)).astype(np.float32)
    den = nd.gaussian_filter(w, 30)+1e-6
    fill = np.stack([nd.gaussian_filter(sub[..., c]*w, 30)/den for c in range(3)], -1)
    fill[den < 1e-3] = (44, 112, 202)
    sub[h] = fill[h]; img[a0:a1, b0:b1] = np.clip(sub, 0, 255).astype(np.uint8); return img
def render(moves, carve=None, border=None, vac_names=()):
    img = BASE.copy(); hole = np.zeros(img.shape[:2], bool)
    # 1) 옮길 섬 자리를 먼저 바다로(둘레 바다와 이어 메움)
    for nm in [mv['섬'] for mv in moves]+list(vac_names):
        m, x0, z0 = move_mask(nm); zz, xx = np.nonzero(m)
        X, Z = px(xx+x0, zz+z0); hole[Z, X] = True
    # 1b) 새로 넓힌 경계 띠(지금 맵 밖)는 새로 만들 바다
    if border is not None and (border[0] < 0 or border[3] > 6000):
        zi, xi = np.mgrid[0:img.shape[0], 0:img.shape[1]]; WX, WZ = xi*2+BX, zi*2+BZ
        inb = (WX >= border[0]) & (WX < border[2]) & (WZ >= border[1]) & (WZ < border[3])
        hole |= inb & ((WX < 0) | (WZ >= 6000))
    img = fill_sea(img, hole)
    # 2) 깎을 해안
    if carve is not None:
        cz, cx = np.nonzero(carve['mask']); X, Z = px(cx+carve['x0'], cz+carve['z0']); ok = (X >= 0) & (Z >= 0)
        img[Z[ok], X[ok]] = (img[Z[ok], X[ok]]*0.35+np.array([230, 60, 50])*0.65).astype(np.uint8)
    # 3) 새 자리에 섬 붙이기
    for mv in moves:
        isl = IS[mv['섬']]; cx, cz = P.center(isl); k = mv['k']; tx, tz = P.solve_t(k, cx, cz, mv['dx'], mv['dz'])
        m, x0, z0 = move_mask(mv['섬']); zz, xx = np.nonzero(m); sx, sz = xx+x0, zz+z0
        sel = (sx % 2 == 0) & (sz % 2 == 0); sx, sz = sx[sel], sz[sel]
        X2, Z2 = P.fwd(k, tx, tz, sx, sz); X2 = np.asarray(X2); Z2 = np.asarray(Z2)
        a, b = px(sx, sz); c, d = px(X2, Z2); ok = (c >= 0) & (d >= 0) & (c < img.shape[1]) & (d < img.shape[0])
        img[d[ok], c[ok]] = BASE[b[ok], a[ok]]
        # 한 점 틈 메우기(회전 반올림)
    return img
def outline(dr, name, mv, col, S=1.0, ox=0, oy=0, width=2):
    isl = IS[name]; cx, cz = P.center(isl)
    if mv: k = mv['k']; tx, tz = P.solve_t(k, cx, cz, mv['dx'], mv['dz'])
    else: k, tx, tz = 0, 0, 0
    m = isl['mask']; e = m & ~nd.binary_erosion(m); zz, xx = np.nonzero(e)
    X, Z = P.fwd(k, tx, tz, xx+isl['x0'], zz+isl['z0']); X = np.asarray(X); Z = np.asarray(Z)
    for x, z in zip(X[::3], Z[::3]):
        u, v = ((x-BX)/2-ox)*S, ((z-BZ)/2-oy)*S; dr.ellipse([u-width/2, v-width/2, u+width/2, v+width/2], fill=col)
def border_box(dr, x0, z0, x1, z1, col, S=1.0, ox=0, oy=0, width=3, dash=False):
    pts = [((x0-BX)/2, (z0-BZ)/2), ((x1-BX)/2, (z0-BZ)/2), ((x1-BX)/2, (z1-BZ)/2), ((x0-BX)/2, (z1-BZ)/2), ((x0-BX)/2, (z0-BZ)/2)]
    pts = [((u-ox)*S, (v-oy)*S) for u, v in pts]
    if not dash: dr.line(pts, fill=col, width=width); return
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        n = int(max(abs(c-a), abs(d-b))/12)+1
        for i in range(0, n, 2):
            t0, t1 = i/n, min((i+1)/n, 1); dr.line([(a+(c-a)*t0, b+(d-b)*t0), (a+(c-a)*t1, b+(d-b)*t1)], fill=col, width=width)
def carve_mask(moves, gap=64):
    """깎을 본토 받침(섬 몸통에서 gap 안의 본토 Y46↑, 맵 안)"""
    bx0, bz0, bx1, bz1 = -512, 1900, 2000, 5100
    g = G[bz0-DZ0:bz1-DZ0, bx0-DX0:bx1-DX0]; MB = g >= 46; MB[:, :512] = False
    F_ = np.zeros_like(MB)
    for mv in moves:
        isl = IS[mv['섬']]; cx, cz = P.center(isl); tx, tz = P.solve_t(mv['k'], cx, cz, mv['dx'], mv['dz'])
        zz, xx = np.nonzero(isl['mask']); X, Z = P.fwd(mv['k'], tx, tz, xx+isl['x0'], zz+isl['z0']); X = np.asarray(X)-bx0; Z = np.asarray(Z)-bz0
        ok = (X >= 0) & (X < MB.shape[1]) & (Z >= 0) & (Z < MB.shape[0]); F_[Z[ok], X[ok]] = True
    dF = nd.distance_transform_edt(~F_[::2, ::2])*2
    c = MB & (np.kron(dF, np.ones((2, 2)))[:MB.shape[0], :MB.shape[1]] < gap)
    return dict(mask=c & (g >= 63), x0=bx0, z0=bz0)
def mark(dr, x, z, txt, S=1.0, ox=0, oy=0, col=(255, 255, 255), size=16):
    u, v = ((x-BX)/2-ox)*S, ((z-BZ)/2-oy)*S
    dr.ellipse([u-5, v-5, u+5, v+5], fill=(230, 40, 40), outline=(255, 255, 255))
    f = FN(size, True); dr.text((u+8, v-10), txt, fill=col, font=f, stroke_width=3, stroke_fill=(0, 0, 0))
def title(dr, txt, sub='', size=26):
    dr.rectangle([0, 0, 2000, 62 if sub else 40], fill=(255, 255, 255)); dr.text((10, 6), txt, fill=(0, 0, 0), font=FN(size, True))
    if sub: dr.text((10, 38), sub, fill=(70, 70, 70), font=FN(16))
PLAN_TXT = {'지금': ('지금', '네 섬이 바다 섬 해역에 2×2'),
            '안1': ('★ 안1 맵을 서·남쪽으로 512칸 넓힘', '해안 그대로(깎기 0), 섬 꼴·크기 그대로'),
            '안2': ('안2 맵 크기 그대로, 엘프 서쪽 해안을 깎음', '빨강 = 깎아 바다로 만들 땅'),
            '안3': ('안3 맵을 256칸 넓히고 해안 조금 깎음', '빨강 = 깎을 땅'),
            '안4': ('안4(참고) 맵·해안 그대로, 더 남쪽', '쌍둥이산·늪 서쪽 — 요청(엘프마을 서쪽)과 다름')}
BORDER = {'지금': (0, 0, 6000, 6000), '안1': (-512, 0, 6000, 6512), '안2': (0, 0, 6000, 6000), '안3': (-256, 0, 6000, 6256), '안4': (0, 0, 6000, 6000)}
def fig_west():
    S = 0.30; panels = []
    for key in ('지금', '안1', '안2', '안3', '안4'):
        moves = [] if key == '지금' else [m for m in FIN[key] if '섬' in m]
        carve = carve_mask(moves) if key in ('안2', '안3') else None
        img = render(moves, carve=carve, border=BORDER[key])
        im = Image.fromarray(img).resize((int(img.shape[1]*S), int(img.shape[0]*S)), Image.LANCZOS)
        canvas = Image.new('RGB', (im.width, im.height+66), 'white'); canvas.paste(im, (0, 66)); dr = ImageDraw.Draw(canvas)
        t, sub = PLAN_TXT[key]; dr.text((8, 4), t, fill=(0, 0, 0), font=FN(21, True)); dr.text((8, 36), sub, fill=(80, 80, 80), font=FN(15))
        dr2 = ImageDraw.Draw(canvas)
        def bb(x0, z0, x1, z1, col, dash=False):
            pts = [((x-BX)/2*S, (z-BZ)/2*S+66) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0))]
            if not dash: dr2.line(pts, fill=col, width=3)
            else:
                for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
                    n = int(max(abs(c-a), abs(d-b))/10)+1
                    for i in range(0, n, 2): t0, t1 = i/n, min((i+1)/n, 1); dr2.line([(a+(c-a)*t0, b+(d-b)*t0), (a+(c-a)*t1, b+(d-b)*t1)], fill=col, width=3)
        bb(0, 0, 6000, 6000, (255, 60, 60), dash=key != '지금')
        if BORDER[key] != (0, 0, 6000, 6000): bb(*BORDER[key], (255, 220, 40))
        for nm, x, z in (('엘프마을', 1020, 2870), ('쌍둥이산', 1790, 3785)):
            u, v = (x-BX)/2*S, (z-BZ)/2*S+66; dr2.ellipse([u-4, v-4, u+4, v+4], fill=(255, 40, 40)); dr2.text((u+6, v-9), nm, fill=(255, 255, 255), font=FN(13, True), stroke_width=2, stroke_fill=(0, 0, 0))
        for mv in moves:
            cx, cz = P.center(IS[mv['섬']]); u, v = (cx+mv['dx']-BX)/2*S, (cz+mv['dz']-BZ)/2*S+66
            dr2.text((u-30, v-9), mv['섬'], fill=(255, 255, 255), font=FN(14, True), stroke_width=2, stroke_fill=(0, 0, 0))
        if key == '지금':
            for nm in ('멜레멜레', '아칼라', '포니', '버려진'):
                cx, cz = P.center(IS[nm]); u, v = (cx-BX)/2*S, (cz-BZ)/2*S+66
                dr2.text((u-30, v-9), nm, fill=(255, 255, 255), font=FN(14, True), stroke_width=2, stroke_fill=(0, 0, 0))
        panels.append(canvas)
    W_ = sum(p.width for p in panels[:3])+20; H_ = panels[0].height*2+60
    sheet = Image.new('RGB', (W_, H_), 'white'); dr = ImageDraw.Draw(sheet)
    dr.text((10, 8), '(나) 멜레멜레·아칼라를 엘프 서쪽으로 — 안별 전체 지도 (빨강 점선 = 지금 경계 0–6000, 노랑 = 새 경계)', fill=(0, 0, 0), font=FN(24, True))
    for i, p in enumerate(panels):
        sheet.paste(p, ((i % 3)*(p.width+10), 50+(i//3)*(p.height+5)))
    # 남은 칸에 숫자 표
    tx0, ty0 = 2*(panels[0].width+10)+10, 50+panels[0].height+20
    rows = [('안', '경계', '깎을 땅', '맵 밖 섬 칸')]
    for key in ('안1', '안2', '안3', '안4'):
        mv = [m for m in FIN[key] if '섬' in m]; land = sum(m['깎을땅칸'] for m in mv); out = sum(m['맵밖칸'] for m in mv)
        b = BORDER[key]; rows.append((key, f'x{b[0]}..{b[2]}, z{b[1]}..{b[3]}', f'{land:,}', f'{out:,}'))
    for j, r in enumerate(rows):
        for c, t in enumerate(r): dr.text((tx0+[0, 60, 330, 450][c], ty0+j*30), t, fill=(0, 0, 0), font=FN(16, j == 0))
    sheet.save(OUT/'섬과높이_서쪽배치_전체지도.png'); return sheet
def fig_west_zoom(key='안1'):
    moves = [m for m in FIN[key] if '섬' in m]
    img = render(moves, border=BORDER[key])
    x0, z0, x1, z1 = -600, 2300, 1900, 4400
    a, b = px(x0, z0); c, d = px(x1, z1)
    crop = Image.fromarray(img[max(b, 0):d, max(a, 0):c]); S = 1.0
    canvas = Image.new('RGB', (crop.width, crop.height+70), 'white'); canvas.paste(crop, (0, 70)); dr = ImageDraw.Draw(canvas)
    t, sub = PLAN_TXT[key]; dr.text((8, 4), t+' — 엘프 서쪽 확대', fill=(0, 0, 0), font=FN(22, True)); dr.text((8, 38), sub+'  ·  1점 = 2칸, 격자 100칸', fill=(80, 80, 80), font=FN(15))
    ox, oy = max(a, 0), max(b, 0)
    def P2(x, z): return ((x-BX)/2-ox, (z-BZ)/2-oy+70)
    for x in range(-600, 1901, 100):
        u, _ = P2(x, 0); dr.line([(u, 70), (u, canvas.height)], fill=(255, 255, 255) if x % 500 == 0 else (150, 150, 150), width=1)
        if x % 500 == 0: dr.text((u+3, 72), f'x{x}', fill=(255, 255, 255), font=FN(13, True), stroke_width=2, stroke_fill=(0, 0, 0))
    for z in range(2300, 4401, 100):
        _, v = P2(0, z); dr.line([(0, v), (canvas.width, v)], fill=(255, 255, 255) if z % 500 == 0 else (150, 150, 150), width=1)
        if z % 500 == 0: dr.text((3, v+2), f'z{z}', fill=(255, 255, 255), font=FN(13, True), stroke_width=2, stroke_fill=(0, 0, 0))
    u, _ = P2(0, 0); dr.line([(u, 70), (u, canvas.height)], fill=(255, 60, 60), width=3); dr.text((u+4, 100), '지금 경계 x0', fill=(255, 80, 80), font=FN(15, True), stroke_width=2, stroke_fill=(0, 0, 0))
    if BORDER[key][0] < 0:
        u, _ = P2(BORDER[key][0], 0); dr.line([(u, 70), (u, canvas.height)], fill=(255, 220, 40), width=3); dr.text((u+4, 124), f'새 경계 x{BORDER[key][0]}', fill=(255, 220, 40), font=FN(15, True), stroke_width=2, stroke_fill=(0, 0, 0))
    for nm, x, z in (('엘프마을', 1020, 2870), ('쌍둥이산', 1790, 3785)):
        u, v = P2(x, z); dr.ellipse([u-5, v-5, u+5, v+5], fill=(255, 40, 40)); dr.text((u+7, v-10), nm, fill=(255, 255, 255), font=FN(16, True), stroke_width=3, stroke_fill=(0, 0, 0))
    for mv in moves:
        cx, cz = P.center(IS[mv['섬']]); u, v = P2(cx+mv['dx'], cz+mv['dz'])
        dr.text((u-40, v-12), f"{mv['섬']} ({mv['회전']}°)", fill=(255, 255, 255), font=FN(17, True), stroke_width=3, stroke_fill=(0, 0, 0))
    canvas.save(OUT/f'섬과높이_서쪽배치_{key}_확대.png'); return canvas
TW_TXT = {'지금': ('지금', '버려진(북)·포니(남) 땅 사이 212칸'), 'T1': ('★ T1 남북으로 모으기(방향 그대로)', ''), 'T2': ('T2 남북 모으기 + 버려진 섬 반시계 90°', ''), 'T3': ('T3 동서로 나란히(버려진 섬 → 포니 동쪽)', '멜레멜레가 떠난 자리')}
def fig_twin():
    x0, z0, x1, z1 = 2550, 3950, 4250, 5550
    panels = []
    for key in ('지금', 'T1', 'T2', 'T3'):
        moves = [] if key == '지금' else [m for m in FIN[key] if '섬' in m]
        img = render(moves, vac_names=() if key == '지금' else ('아칼라', '멜레멜레'))
        a, b = px(x0, z0); c, d = px(x1, z1); crop = Image.fromarray(img[b:d, a:c])
        canvas = Image.new('RGB', (crop.width, crop.height+66), 'white'); canvas.paste(crop, (0, 66)); dr = ImageDraw.Draw(canvas)
        t, sub = TW_TXT[key]
        if key != '지금':
            info = FIN[key][2]; sub = f"땅 사이 가장 좁은 곳 {info['땅사이최소']:.0f}칸 · 해협을 마주한 해안 {info['해협해안길이']}칸" + (' · ' + TW_TXT[key][1] if TW_TXT[key][1] else '')
        dr.text((8, 4), t, fill=(0, 0, 0), font=FN(21, True)); dr.text((8, 36), sub, fill=(80, 80, 80), font=FN(14))
        def P2(x, z): return ((x-BX)/2-a, (z-BZ)/2-b+66)
        if key != '지금':
            for nm in ('아칼라', '멜레멜레'): outline(dr, nm, None, (255, 255, 255), S=1.0, ox=a, oy=b-66, width=1.5)
            dr.text(P2(3600, 4180), '아칼라 떠난 자리', fill=(255, 255, 255), font=FN(13, True), stroke_width=2, stroke_fill=(0, 0, 0))
            if key != 'T3': dr.text(P2(3700, 4880), '멜레멜레 떠난 자리', fill=(255, 255, 255), font=FN(13, True), stroke_width=2, stroke_fill=(0, 0, 0))
        for nm in ('버려진', '포니'):
            mv = next((m for m in moves if m['섬'] == nm), None); cx, cz = P.center(IS[nm])
            u, v = P2(cx+(mv['dx'] if mv else 0), cz+(mv['dz'] if mv else 0))
            dr.text((u-25, v-10), nm, fill=(255, 255, 255), font=FN(16, True), stroke_width=3, stroke_fill=(0, 0, 0))
        u, v = P2(3437, 4754); dr.text((u-20, v+8), '부유 기지', fill=(255, 230, 120), font=FN(12, True), stroke_width=2, stroke_fill=(0, 0, 0))
        panels.append(canvas)
    W_ = panels[0].width*2+10; H_ = panels[0].height*2+60
    sheet = Image.new('RGB', (W_, H_), 'white'); dr = ImageDraw.Draw(sheet)
    dr.text((10, 8), '(가) 포니·버려진 섬 쌍둥이 배치 — 꼴·크기 그대로, 자리·방향만 (흰 테두리 = 옮겨 간 섬의 옛 자리)', fill=(0, 0, 0), font=FN(22, True))
    for i, p in enumerate(panels): sheet.paste(p, ((i % 2)*(p.width+10), 50+(i//2)*(p.height+5)))
    sheet.save(OUT/'섬과높이_쌍둥이배치.png'); return sheet
if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else '전부'
    if w in ('전부', '서쪽'): fig_west(); print('서쪽 전체')
    if w in ('전부', '확대'): fig_west_zoom('안1'); fig_west_zoom('안3'); print('확대')
    if w in ('전부', '쌍둥이'): fig_twin(); print('쌍둥이')
