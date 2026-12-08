"""재검토7(읽기만): 7판 굴 입구·방 둘레 확대 높이 숫자 지도 + 축 따라 세로 단면 3줄(축 −2, 0, +2).
python -I -X utf8 m5_입구확대.py → 입구확대_틈{1,2,3}.png, m5.json"""
import sys, json, math, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; TT = HERE.parent.parent
sys.path.insert(0, str(TT))
import t_공통 as TC
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
m1 = (HERE / 'm1_틈재기.py').read_text(encoding='utf8'); NS = eval(m1.split('NONSOL = ')[1].split('\nRUB')[0])
RUB = {'cobblestone', 'mossy_cobblestone', 'andesite', 'gravel'}
nm = lambda s: s.split('[')[0].split(':')[-1]
AF = TC.After('7', '10'); PL = json.load(open(TT / '자리_7.json', encoding='utf8'))
res = {}
for k, ci in enumerate(PL['틈']):
    rcx, rcy, rcz = ci['방중심']; a = math.radians(ci['각']); ax = np.array([math.cos(a), math.sin(a)]); pe = np.array([-ax[1], ax[0]])
    R_ = 14; x0, x1, z0, z1 = rcx - R_ - 6, rcx + R_ + 6, rcz - R_ - 6, rcz + R_ + 6; y0, y1 = ci['바닥최저'] - 3, ci['비탈시작'][1] + 12
    _, A1, K1 = AF.crop(x0, z0, x1, z1, y0, y1, with_trace=False); _, A2, K2 = AF.crop(x0, z0, x1, z1, y0, y1)
    N1 = np.array([nm(q) for q in K1]); N2 = np.array([nm(q) for q in K2])
    s1 = ~np.isin(N1, list(NS))[A1]; s2 = ~np.isin(N2, list(NS))[A2]; Yn = s1.shape[0]
    top = lambda s: np.where(s.any(0), Yn - 1 - np.argmax(s[::-1], 0), 0) + y0
    t1, t2 = top(s1), top(s2); dug = s1 & ~s2; above = np.flip(np.cumsum(np.flip(s2, 0), 0), 0) - s2
    cov = (dug & (above > 0)).any(0); opn = (t2 < t1) & ~cov
    # 덮인 열 중 지면이 내려간 열(방 위 깎인 턱) 높이
    low_roof = [(int(t1[zz, xx] - t2[zz, xx]), int(t2[zz, xx])) for zz, xx in np.argwhere(cov & (t2 < t1))]
    # 방 위 깎인 판(지붕 위 열린 열로 덮인 열 둘레 3칸 안, 축 방향 방 쪽)
    roomside = []
    for zz, xx in np.argwhere(opn):
        X, Z = xx + x0, zz + z0; u = (X - rcx) * ax[0] + (Z - rcz) * ax[1]
        if u > -3: roomside.append((int(X), int(Z), int(t2[zz, xx]), int(t1[zz, xx])))
    hc = collections.Counter(q[2] for q in roomside)
    # 1칸 기둥: 열린 열/낮은 열에 양쪽(동서 또는 남북)이 3칸↑ 낮은 칸
    pil = []
    for zz in range(1, t2.shape[0] - 1):
        for xx in range(1, t2.shape[1] - 1):
            h = t2[zz, xx]
            if (h - t2[zz, xx - 1] >= 3 and h - t2[zz, xx + 1] >= 3) or (h - t2[zz - 1, xx] >= 3 and h - t2[zz + 1, xx] >= 3):
                if (opn | cov)[zz - 1:zz + 2, xx - 1:xx + 2].any():
                    pil.append((int(xx + x0), int(h + 1), int(zz + z0), int(min(h - t2[zz, xx - 1], h - t2[zz, xx + 1]) if h - t2[zz, xx - 1] >= 3 and h - t2[zz, xx + 1] >= 3 else min(h - t2[zz - 1, xx], h - t2[zz + 1, xx])), '덮인열' if cov[zz, xx] else '땅' if not opn[zz, xx] else '판'))
    res[ci['이름']] = dict(방쪽_열린판열_지면높이분포=dict(sorted(hc.items())), 방쪽_열린판열=len(roomside),
                         덮인열_깎여내려간={f"{a}칸깎여 Y{b}": n for (a, b), n in collections.Counter(low_roof).items()}, 한칸기둥_양쪽3칸이상=pil)
    # 그림: 숫자 지도(t2 - 바닥최저), 분홍 테두리 = 덮인 열
    S = 22; Hh, Ww = t2.shape; im = Image.new('RGB', (Ww * S, Hh * S + 30), (255, 255, 255)); d = ImageDraw.Draw(im)
    lo, hi = ci['바닥최저'], int(t1.max())
    for zz in range(Hh):
        for xx in range(Ww):
            v = (t2[zz, xx] - lo) / max(1, hi - lo); c = (int(40 + 200 * v), int(90 + 140 * v), int(200 - 120 * v))
            if not (opn[zz, xx] or cov[zz, xx]): c = tuple(int(q * 0.6 + 90) for q in c)
            d.rectangle((xx * S, 30 + zz * S, xx * S + S - 1, 30 + zz * S + S - 1), fill=c, outline=(255, 0, 255) if cov[zz, xx] else (200, 200, 200))
            d.text((xx * S + 2, 30 + zz * S + 4), str(int(t2[zz, xx]) % 100), fill=(0, 0, 0), font=F(10))
    for (X, Y, Z, dd_, w) in pil:
        xx, zz = X - x0, Z - z0; d.rectangle((xx * S + 1, 30 + zz * S + 1, xx * S + S - 2, 30 + zz * S + S - 2), outline=(255, 0, 0), width=3)
    d.text((4, 4), f"{ci['이름']} 7판 방·입구 둘레 지면 Y(끝 두 자리), 분홍 = 덮인 열(굴·방 위), 빨강 = 양쪽 3칸↑ 낮은 1칸 기둥, x{x0}–{x1} z{z0}–{z1}, 위=북", fill=(0, 0, 0), font=F(13))
    # 세로 단면(축 따라) 3줄
    secs = []
    for off in (-2, 0, 2):
        cols = []
        for s in range(-22, 10):
            q = np.array([rcx, rcz]) + ax * s + pe * off; cols.append((int(round(q[0])), int(round(q[1]))))
        img = np.zeros((Yn, len(cols), 3), np.uint8)
        for j, (X, Z) in enumerate(cols):
            zz, xx = Z - z0, X - x0
            for yy in range(Yn):
                n2 = N2[A2[yy, zz, xx]]; so1, so2 = s1[yy, zz, xx], s2[yy, zz, xx]
                c = (205, 228, 246) if not so1 and not so2 else (255, 200, 120) if so1 and not so2 else (220, 30, 30) if n2 in RUB and N1[A1[yy, zz, xx]] != n2 else (80, 160, 60) if n2 == 'grass_block' else (150, 105, 60) if n2 in ('dirt', 'coarse_dirt') else (125, 125, 125)
                if n2 == 'lantern': c = (255, 240, 0)
                img[Yn - 1 - yy, j] = c
        secs.append(Image.fromarray(img).resize((img.shape[1] * 8, img.shape[0] * 8), Image.NEAREST))
    sh = secs[0].height; cv = Image.new('RGB', (max(im.width, secs[0].width + 10), im.height + 3 * (sh + 24) + 10), (255, 255, 255)); cv.paste(im, (0, 0)); dc = ImageDraw.Draw(cv)
    for i, (off, sc) in enumerate(zip((-2, 0, 2), secs)):
        y = im.height + 6 + i * (sh + 24); dc.text((4, y), f'축 따라 세로 단면(축 옆 {off:+d}칸), 왼쪽 = 틈 쪽 22칸 → 오른쪽 = 방 너머 9칸, 1칸=8px, Y{y0}–{y1}. 살구=판 칸, 빨강=무너진 돌', fill=(0, 0, 0), font=F(12))
        cv.paste(sc, (0, y + 18))
    cv.save(HERE / f'입구확대_틈{k + 1}.png')
    print(ci['이름'], json.dumps(res[ci['이름']], ensure_ascii=False)[:1500], flush=True)
json.dump(res, open(HERE / 'm5.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
