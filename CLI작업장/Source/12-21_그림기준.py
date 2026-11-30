"""12-21 기준 정하기용 표본 그림(읽기만): 지역마다 후보가 섞인 40×40 창을 위에서(명암+칸마다 상대 높이 숫자) 그리고
후보를 사유별 색 테두리로 표시. 사용: 12-21_그림기준.py <회차> [창 수/지역]"""
import sys, importlib.util, pathlib, json
sp = importlib.util.spec_from_file_location('k21', str(pathlib.Path(__file__).with_name('12-21_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
C, F, P, ED, PV, W = K.C, K.F, K.P, K.ED, K.PV, K.W
PASS = int(sys.argv[1]); NW = int(sys.argv[2]) if len(sys.argv) > 2 else 2
FONT = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13); FS = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 9)
d = np.load(ED / f'후보{PASS}.npz'); R = d['rows']
M = K.mosaic('전'); H = M['hg'].astype(np.int16) - 64; nm = M['names']
zmap, zn = K.zone_map()
COLR = {0: (255, 0, 0), 4: (40, 90, 255), 5: (255, 150, 0), 6: (255, 235, 0), 7: (220, 0, 220), 3: (120, 120, 120)}
NAME = {0: '통과(빨강)', 4: '계단 단 끝(파랑)', 5: '둘레 울퉁불퉁(주황)', 6: '가운데 덜 튐(노랑)', 7: '밀도(보라)', 3: '잠금(회색)'}
r_ = 20; sc = 14
rows_img = []
rng = np.random.default_rng(21)
for zname in K.ZONES5:
    zi = zn.index(zname)
    m = (R[:, 6] == zi) & np.isin(R[:, 12], [0, 4, 5, 6, 7])
    if not m.any(): continue
    pts = R[m]
    # 통과가 있고 다른 사유도 섞인 곳을 고름
    passed = pts[pts[:, 12] == (int(sys.argv[3]) if len(sys.argv) > 3 else 0)]
    cand = passed[rng.permutation(len(passed))[:400]] if len(passed) else pts[:400]
    best = []
    for p in cand:
        x, z = int(p[0]), int(p[1])
        nb = pts[(np.abs(pts[:, 0] - x) < r_ - 2) & (np.abs(pts[:, 1] - z) < r_ - 2)]
        score = len(set(nb[:, 12].astype(int).tolist())) * 10 + len(nb)
        best.append((score, x, z))
    best.sort(reverse=True); used = []
    for sc_, x, z in best:
        if len(used) >= NW: break
        if any(abs(x - a) < 300 and abs(z - b) < 300 for a, b in used): continue
        used.append((x, z))
    for x, z in used:
        hh = H[z - r_:z + r_, x - r_:x + r_].astype(np.float32); t = M['top'][z - r_:z + r_, x - r_:x + r_]
        CT = np.array([C.color_of(str(n)) for n in nm], np.float32); im = CT[t]
        hn = (hh - hh.min()) / max(1.0, hh.max() - hh.min()); im = im * (0.55 + 0.6 * hn[..., None])
        sh = np.clip(1 + 0.12 * (hh - np.roll(hh, 1, 0)) + 0.08 * (hh - np.roll(hh, 1, 1)), .55, 1.45)[..., None]
        im = np.clip(im * sh, 0, 255).astype(np.uint8); im = np.repeat(np.repeat(im, sc, 0), sc, 1)
        img = Image.fromarray(im); dr = ImageDraw.Draw(img); base = int(hh.min())
        for zz in range(2 * r_):
            for xx in range(2 * r_):
                dr.text((xx * sc + 2, zz * sc + 1), str(int(hh[zz, xx]) - base), fill=(0, 0, 0), font=FS)
        nb = R[(np.abs(R[:, 0] - x) < r_) & (np.abs(R[:, 1] - z) < r_)]
        for p in nb:
            rs = int(p[12])
            if rs not in COLR: continue
            px, pz = int(p[0]) - (x - r_), int(p[1]) - (z - r_)
            dr.rectangle([px * sc, pz * sc, px * sc + sc - 1, pz * sc + sc - 1], outline=COLR[rs], width=2 if rs else 3)
        cap = Image.new('RGB', (img.width, 20), (255, 255, 255)); ImageDraw.Draw(cap).text((2, 2), f'{zname} ({x},{z}) 40×40 · 숫자=상대 높이(최저 {base})', fill=(0, 0, 0), font=FONT)
        both = Image.new('RGB', (img.width, img.height + 20), (255, 255, 255)); both.paste(cap, (0, 0)); both.paste(img, (0, 20))
        rows_img.append((zname, x, z, both))
leg = '  '.join(NAME.values())
for i in range(0, len(rows_img), 2):
    pair = rows_img[i:i + 2]
    out = Image.new('RGB', (sum(p[3].width for p in pair) + 10, max(p[3].height for p in pair) + 22), (255, 255, 255))
    ImageDraw.Draw(out).text((2, 2), leg, fill=(0, 0, 0), font=FONT); xo = 0
    for p in pair: out.paste(p[3], (xo, 22)); xo += p[3].width + 10
    out.save(PV / (f'기준표본_{PASS}_{i // 2 + 1}_{pair[0][0]}' + (f'_사유{sys.argv[3]}' if len(sys.argv) > 3 else '') + '.png'))
json.dump([(a, b, c) for a, b, c, _ in rows_img], open(ED / f'기준표본_{PASS}.json', 'w', encoding='utf8'), ensure_ascii=False)
P('표본 창', [(a, b, c) for a, b, c, _ in rows_img])
