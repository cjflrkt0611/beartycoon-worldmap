"""05-0A 그림: 시험 구역 위에서 본 전후(1블록=2픽셀, 왼쪽 전·오른쪽 후), 바이옴 지도 전후(전체, 설계), 인위적 무늬 목록 지도.
실행: python -I Source/05-0A_그림.py [구역|지도]"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
from b50_공통 import *
from b50_그림 import render, label, font
what = sys.argv[1] if len(sys.argv) > 1 else 'all'
J = json.loads((ED/'05-0A_지면설계.json').read_text(encoding='utf8'))
if what in ('all', '구역'):
    A, na, ba = load_read('05-0A_'); B, nb, bb = load_read('05-0A_적용후')
    for zn, zi in J['구역'].items():
        x, z, s = zi['상자']
        sl = (slice(z, z+s), slice(x, x+s)); ims = []
        for D, nn, bn, t in ((A, na, ba, '전'), (B, nb, bb, '후')):
            im = render(D['g'][sl], D['gid'][sl].astype(int), D['cov'][sl].astype(int), D['top'][sl], D['tid'][sl].astype(int), D['fl'][sl], D['bio'][sl].astype(int), nn, bn, scale=2)
            label(im, f'{zn} {t}  X{x}–{x+s} Z{z}–{z+s}', sz=18); ims.append(im)
        out = Image.new('RGB', (s*4+8, s*2), (0, 0, 0)); out.paste(ims[0], (0, 0)); out.paste(ims[1], (s*2+8, 0))
        out.save(PV/f'05-0A_전후_{zn}.png')
        # 수관 걷은 판(지면·지표 식물만)
        ims = []
        for D, nn, bn, t in ((A, na, ba, '전'), (B, nb, bb, '후')):
            im = render(D['g'][sl], D['gid'][sl].astype(int), D['cov'][sl].astype(int), D['top'][sl], D['tid'][sl].astype(int), D['fl'][sl], D['bio'][sl].astype(int), nn, bn, scale=2, canopy=0)
            label(im, f'{zn} {t} (수관 걷음)', sz=18); ims.append(im)
        out = Image.new('RGB', (s*4+8, s*2), (0, 0, 0)); out.paste(ims[0], (0, 0)); out.paste(ims[1], (s*2+8, 0))
        out.save(PV/f'05-0A_전후_{zn}_수관걷음.png')
    print('구역 그림 끝')
BCOL = {'ocean': (40, 70, 160), 'warm_ocean': (40, 120, 190), 'cold_ocean': (50, 80, 130), 'beach': (230, 220, 160), 'river': (60, 110, 200), 'frozen_river': (170, 200, 240),
        'plains': (140, 190, 90), 'sunflower_plains': (190, 200, 60), 'meadow': (110, 200, 140), 'forest': (60, 140, 60), 'dark_forest': (30, 80, 35), 'flower_forest': (200, 120, 170),
        'pale_garden': (170, 175, 165), 'badlands': (200, 110, 60), 'wooded_badlands': (170, 120, 70), 'desert': (235, 215, 140), 'savanna': (190, 180, 90),
        'taiga': (50, 110, 90), 'snowy_taiga': (150, 190, 180), 'snowy_plains': (240, 245, 250), 'snowy_slopes': (215, 220, 235), 'frozen_peaks': (180, 200, 240),
        'grove': (190, 215, 205), 'stony_shore': (130, 130, 130), 'stony_peaks': (150, 140, 130), 'windswept_hills': (120, 140, 120), 'swamp': (80, 100, 60),
        'cherry_grove': (250, 170, 200), 'sparse_jungle': (90, 170, 50), 'maple': (220, 70, 40), 'copper': (200, 110, 50), 'amber': (240, 170, 40),
        'russet': (160, 60, 50), 'olive': (150, 150, 60), 'old_lakebed': (170, 140, 110), '?': (0, 0, 0)}
if what in ('all', '지도'):
    Z = np.load(ED/'05-0A_바이옴설계.npz'); cur = Z['cur']; new = Z['new']; BN = list(Z['names'])
    lut = np.array([BCOL.get(n, (255, 0, 255)) for n in BN], np.uint8)
    S, _, _ = load_read(); g = S['g'][2::4, 2::4].astype(np.float32)
    gz, gx = np.gradient(g); sh = np.clip(1.0-0.025*gx-0.03*gz, 0.7, 1.2)[..., None]
    ims = []
    for a, t in ((cur, '지금'), (new, '설계')):
        im = Image.fromarray(np.uint8(np.clip(lut[a]*sh, 0, 255))); label(im, f'바이옴 {t} (1픽셀 = 4블록)', sz=28); ims.append(im)
    out = Image.new('RGB', (3000+20, 1500+260), (255, 255, 255)); out.paste(ims[0], (0, 0)); out.paste(ims[1], (1520, 0))
    d = ImageDraw.Draw(out); f = font(18); used = sorted(set(np.unique(cur).tolist()) | set(np.unique(new).tolist()), key=lambda i: BN[i])
    for k, i in enumerate(used):
        xx, yy = 10 + (k % 8)*375, 1510 + (k//8)*32
        d.rectangle([xx, yy, xx+24, yy+24], fill=tuple(int(c) for c in lut[i]), outline=(0, 0, 0)); d.text((xx+30, yy), BN[i], font=f, fill=(0, 0, 0))
    for zn, zi in J['구역'].items():
        x, z, s = zi['상자']
        for ox in (0, 1520): d.rectangle([ox+x//4, z//4, ox+(x+s)//4, (z+s)//4], outline=(255, 0, 255), width=3)
    out.save(PV/'05-0A_바이옴지도_전후.png')
    # 단풍 확대(황혼)
    sl = (slice(1500//4*0+350, 650), slice(500, 900))
    a = Image.fromarray(np.uint8(np.clip(lut[cur[sl]]*sh[sl], 0, 255))).resize((800, 600), Image.Resampling.NEAREST)
    b = Image.fromarray(np.uint8(np.clip(lut[new[sl]]*sh[sl], 0, 255))).resize((800, 600), Image.Resampling.NEAREST)
    label(a, '황혼 단풍 배치 지금 X2000–3600 Z1400–2600', sz=22); label(b, '설계(단풍 6종 유지, 배치만)', sz=22)
    o2 = Image.new('RGB', (1610, 600), (255, 255, 255)); o2.paste(a, (0, 0)); o2.paste(b, (810, 0)); o2.save(PV/'05-0A_바이옴지도_황혼확대.png')
    # 무늬 목록 지도
    M = json.loads((QA/'05-0A_무늬목록.json').read_text(encoding='utf8'))
    base = Image.fromarray(np.uint8(np.clip(lut[cur]*sh*0.55 + 115, 0, 255))); d = ImageDraw.Draw(base); f2 = font(14)
    for t in M['타일']:
        why = t.get('판정', [])
        if not why: continue
        x, z = t['x']//4, t['z']//4; w = 250//4
        col = (220, 0, 0) if len(why) >= 3 else (240, 140, 0) if len(why) == 2 else (240, 220, 0)
        d.rectangle([x, z, x+w-1, z+w-1], outline=col, width=3 if len(why) >= 3 else 2)
        for b_ in t.get('도형', []): d.ellipse([b_['x']//4-4, b_['z']//4-4, b_['x']//4+4, b_['z']//4+4], outline=(0, 0, 255), width=2)
        for b_ in t.get('띠', []): d.ellipse([b_['x']//4-3, b_['z']//4-3, b_['x']//4+3, b_['z']//4+3], fill=(150, 0, 150))
    for l in M['바이옴_직선목록']:
        d.line([l['x']//4, l['z']//4, l['x1']//4, l['z1']//4], fill=(0, 160, 255), width=3)
    named = [((1865, 2605, 1930, 2660), 'W4 반원 흙'), ((1560, 1460, 1640, 1640), '화산 대칭 도장'), ((1750, 1880, 1900, 1930), '계단 단 줄무늬'),
             ((2048, 1600, 3100, 2450), '황혼 단풍 체크무늬'), ((3080, 1700, 3300, 2300), '부채꼴 줄무늬'), ((2050, 2140, 2500, 2250), '부채꼴 줄무늬'),
             ((5300, 2650, 5900, 4100), '사막 외벽 등고선 띠')]
    for (x0, z0, x1, z1), t in named:
        d.rectangle([x0//4, z0//4, x1//4, z1//4], outline=(0, 0, 0), width=2); label(base, t, (x0//4+2, z0//4+2), sz=16)
    label(base, '인위적 무늬 후보(250블록 타일): 빨강 3가지↑ 주황 2 노랑 1 / 파랑 원 = 둥근 도형, 보라 점 = 등고선 띠, 하늘색 선 = 곧은 바이옴 경계 64↑', (8, 1470), sz=18)
    base.save(PV/'05-0A_무늬목록_지도.png')
    print('지도 끝')
