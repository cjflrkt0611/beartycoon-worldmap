"""15-0 길 시안 상세 그림(읽기만): 자리 다섯 곳을 위에서 크게 + 노선(실제 폭)·다리·랜턴.
입력: 판독_전체_20261207_삼각후, QA/15-0/길노선.json. 결과: Preview/15-0/길노선_상세.png"""
import sys, os, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Editing/12-2')); os.environ.setdefault('C12_REGION', '.')
import c12
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if b else 'C:/Windows/Fonts/malgun.ttf', s)
d = np.load(WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
J = json.load(open(WS/'QA/15-0/길노선.json', encoding='utf8'))
VIEWS = [('① D1 사막 가는 다리 둘 → 남쪽 돌다리 하나(북쪽 짙은 참나무 다리 걷기)', 3850, 2420, 4300, 2870),
         ('② 엘프 통나무 다리 5곳(하늘색) · R8 쌍둥이산 길', 1450, 3250, 1950, 4000),
         ('③ 엘프 마을 입구: 북동 고개 넘어 마을 가운데(노랑 = 마을 안 길, 흰 점 = 랜턴 기둥)', 1020, 2590, 1480, 2960),
         ('④ 화산 아랫마을: 남쪽에서 들어와 산길(기존)로 성문', 900, 1430, 1280, 1800),
         ('⑤ R11 다리 광장 → 도적 협곡 관문 → 사막 마을', 4100, 2700, 5250, 3200)]
WD = {'큰길': 4, '가지': 3, '마을': 3}
cards = []
for title, x0, z0, x1, z1 in VIEWS:
    GR = d['ground'][z0:z1, x0:x1].astype(int); FL = d['fluid'][z0:z1, x0:x1].astype(int); H = np.maximum(GR, FL)
    rgb = c12.surf_rgb(d['names'], d['gname'][z0:z1, x0:x1], d['above'][z0:z1, x0:x1], d['biomes'], d['biome'][z0:z1, x0:x1])
    im = c12.top_rgb(H, rgb).copy(); im[d['art'][z0:z1, x0:x1]] = (150, 60, 40)
    W_, H_ = x1 - x0, z1 - z0; sc = min(900 / W_, 620 / H_)
    I = Image.fromarray(im).resize((int(W_ * sc), int(H_ * sc)), Image.NEAREST); dr = ImageDraw.Draw(I)
    for r in J['노선']:
        col = (255, 235, 90) if r['종류'] == '마을' else ((245, 140, 50) if r['종류'] == '큰길' else (250, 225, 170))
        pts = [((x - x0) * sc, (z - z0) * sc) for x, z in r['점']]
        if len(pts) > 1: dr.line(pts, fill=col, width=max(2, int(WD[r['종류']] * sc)), joint='curve')
    for x, z in J['랜턴']:
        if x0 <= x < x1 and z0 <= z < z1: dr.ellipse([(x - x0) * sc - 3, (z - z0) * sc - 3, (x - x0) * sc + 3, (z - z0) * sc + 3], fill=(255, 255, 255), outline=(0, 0, 0))
    for b in J['엘프다리']:
        if x0 <= b['x'] < x1 and z0 <= b['z'] < z1:
            cx, cz = (b['x'] - x0) * sc, (b['z'] - z0) * sc; dr.rectangle([cx - 9, cz - 9, cx + 9, cz + 9], outline=(0, 255, 255), width=3)
            dr.text((cx + 12, cz - 9), b['이름'], fill=(255, 255, 255), font=F(14), stroke_width=2, stroke_fill=(0, 0, 0))
    if title.startswith('①'):
        for (bx0, bz0, bx1, bz1, t, c) in ((4020, 2530, 4112, 2550, '걷기(짙은 참나무)', (255, 0, 255)), (3960, 2752, 4140, 2768, '남김(돌벽돌)', (0, 255, 120))):
            dr.rectangle([(bx0 - x0) * sc, (bz0 - z0) * sc, (bx1 - x0) * sc, (bz1 - z0) * sc], outline=c, width=3)
            dr.text(((bx0 - x0) * sc, (bz0 - z0) * sc - 22), t, fill=c, font=F(16, True), stroke_width=2, stroke_fill=(0, 0, 0))
    for g in range((x0 // 100 + 1) * 100, x1, 100): dr.text(((g - x0) * sc + 2, 2), str(g), fill=(255, 255, 255), font=F(12), stroke_width=2, stroke_fill=(0, 0, 0))
    for g in range((z0 // 100 + 1) * 100, z1, 100): dr.text((2, (g - z0) * sc + 2), str(g), fill=(255, 255, 255), font=F(12), stroke_width=2, stroke_fill=(0, 0, 0))
    card = Image.new('RGB', (I.width, I.height + 30), (25, 25, 25)); card.paste(I, (0, 30))
    ImageDraw.Draw(card).text((6, 5), title, fill=(255, 255, 255), font=F(16, True)); cards.append(card)
Wt = max(c.width for c in cards)
out = Image.new('RGB', (Wt, sum(c.height + 8 for c in cards)), (0, 0, 0)); y = 0
for c in cards: out.paste(c, (0, y)); y += c.height + 8
out.save(WS/'Preview/15-0/길노선_상세.png')
print(out.size)
