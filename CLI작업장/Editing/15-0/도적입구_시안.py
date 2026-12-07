"""15-0 5번 다시(12/07 사용자 "사막지역으로 들어오는 입구에다가 검문소형 도적 건축물"): 북서 입구 검문소 배치 시안(그림만, 월드 쓰기 없음).
입구: 서쪽 긴 다리(x3936–4131, z2755–2766) → 다리 끝 돌 광장(Y66–68) → 모래 길이 남동쪽 분지로.
배치(설계도 크기는 Editing/08-0_설치팩/목록.json): 관문 b027을 다리 끝에 길을 가로질러(90° 돌림) → 망루 b028 두 채가 길 양옆 →
숙소 b026·약탈품 창고 b029·두목 천막 b025는 관문 뒤 모래 길 양옆(길 폭 비움). 옛 돌벽돌 유적(4162–4198, 2721–2739)과 사암 길 조각은 그대로.
결과: Preview/15-0/도적입구_시안.png, Editing/15-0/도적입구_배치.json"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[2]
F = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 15); FB = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 17)
d = np.load(WS/'Editing/15-0/입구_지도.npz'); G = d['G'].astype(float); T = d['T']; x0, z0 = [int(v) for v in d['origin']]
k = [s.split('[')[0].split(':')[-1] for s in d['keys']]; names = np.array(k, dtype=object)[T]
# (이름, 번호, x1, z1, 가로x, 세로z, 돌림)
P = [('목책 관문', 'b027', 4167, 2747, 11, 27, '90°: 길(동서)을 가로막음'),
     ('망루 북', 'b028', 4140, 2726, 13, 13, ''),
     ('망루 남', 'b028', 4150, 2782, 13, 13, ''),
     ('천막 숙소', 'b026', 4188, 2806, 26, 14, ''),
     ('약탈품 창고', 'b029', 4204, 2738, 22, 16, ''),
     ('두목 천막', 'b025', 4252, 2812, 24, 18, '')]
out = []
for n, b, x, z, w, l, r in P:
    sub = G[z - z0:z - z0 + l, x - x0:x - x0 + w]; art = d['ART'][z - z0:z - z0 + l, x - x0:x - x0 + w].sum(); wt = d['W'][z - z0:z - z0 + l, x - x0:x - x0 + w].sum()
    out.append(dict(이름=n, 설계도=b, x1=x, z1=z, x2=x + w - 1, z2=z + l - 1, 바닥높이_최저=int(sub.min()), 최고=int(sub.max()), 중앙값=int(np.median(sub)), 인공칸=int(art), 물칸=int(wt), 메모=r))
json.dump(out, open(WS/'Editing/15-0/도적입구_배치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
col = {'terracotta': (170, 95, 65), 'grass_block': (80, 150, 60), 'coarse_dirt': (90, 60, 40), 'gravel': (140, 140, 140), 'red_sand': (220, 120, 50), 'sand': (240, 225, 160), 'dirt': (120, 85, 60), 'sandstone': (215, 200, 140), 'stone': (120, 120, 120)}
img = np.full(G.shape + (3,), 200.0)
for n_, c in col.items(): img[names == n_] = c
ct = np.array([n_.endswith('terracotta') and n_ != 'terracotta' for n_ in k])[T]; img[ct] = (200, 170, 120)
gy, gx = np.gradient(G); img *= np.clip(0.8 - 0.2 * gx - 0.2 * gy, 0.3, 1.3)[..., None]; img[d['W']] = (40, 80, 180)
img[d['ART']] = img[d['ART']] * 0.5 + np.array([120, 120, 140]) * 0.5
cz, cx = slice(2690 - z0, 2860 - z0), slice(4060 - x0, 4310 - x0)
S = 4; im = Image.fromarray(img[cz, cx].clip(0, 255).astype(np.uint8)).resize(((4310 - 4060) * S, (2860 - 2690) * S), Image.NEAREST)
dr = ImageDraw.Draw(im)
X = lambda x: (x - 4060) * S; Z = lambda z: (z - 2690) * S
# 길(화살표)
road = [(4060, 2760), (4131, 2760), (4170, 2760), (4200, 2772), (4240, 2790), (4290, 2820)]
dr.line([(X(a), Z(b)) for a, b in road], fill=(255, 255, 255), width=5)
dr.polygon([(X(4300), Z(2826)), (X(4284), Z(2812)), (X(4280), Z(2826))], fill=(255, 255, 255))
cols = {'b027': (220, 40, 40), 'b028': (250, 150, 0), 'b026': (60, 120, 230), 'b029': (150, 60, 200), 'b025': (20, 150, 90)}
for o in out:
    c = cols[o['설계도']]
    dr.rectangle([X(o['x1']), Z(o['z1']), X(o['x2'] + 1), Z(o['z2'] + 1)], outline=c, width=4)
    dr.rectangle([X(o['x1']) + 2, Z(o['z1']) + 2, X(o['x1']) + 8 + 15 * len(o['이름']), Z(o['z1']) + 22], fill=(0, 0, 0))
    dr.text((X(o['x1']) + 5, Z(o['z1']) + 3), o['이름'], fill=c, font=F)
dr.text((X(4072), Z(2742)), '다리', fill=(255, 255, 255), font=FB)
dr.text((X(4250), Z(2835)), '→ 사막 분지', fill=(255, 255, 255), font=FB)
dr.text((X(4163), Z(2716)), '옛 유적(그대로)', fill=(30, 30, 30), font=F)
dr.rectangle([0, 0, 640, 30], fill=(0, 0, 0)); dr.text((8, 4), '검문소형: 다리 건너자마자 관문이 길을 막고, 망루 둘이 양옆에서 봄', fill=(255, 255, 255), font=FB)
for i in range(4075, 4310, 25): dr.text((X(i), im.size[1] - 18), str(i), fill=(0, 0, 0), font=F)
im.save(WS/'Preview/15-0/도적입구_시안.png')
for o in out: print(o)
