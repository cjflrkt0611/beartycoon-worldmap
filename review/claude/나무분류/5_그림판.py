"""계열별 그림판(카드 모음)을 만든다. 크기 → 모양 → 번호 순."""
import os, json, collections
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(OUT, '그림판'), exist_ok=True)
F = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 26)
rows = json.load(open(os.path.join(OUT, '나무분류.json'), encoding='utf-8'))
SZ = {'덤불': 0, '소': 1, '중': 2, '대': 3, '거대': 4, '초대형': 5}
G = collections.defaultdict(list)
for r in rows: G[r['계열']].append(r)
order = ['참나무 잎 나무', '침엽수(가문비 잎)', '자작 잎 나무', '정글 잎 나무', '짙은참나무·아카시아 잎 나무', '분홍 꽃나무', '색 블록 나무(단풍·열매 등)', '고사목·가지 나무']
cw, ch, C = 320, 280, 6
for gi, g in enumerate(order, 1):
    rs = sorted(G[g], key=lambda r: (SZ[r['크기']], r['모양'], r['번호']))
    nrow = (len(rs) + C - 1) // C
    sheet = Image.new('RGB', (cw * C, ch * nrow + 50), 'white'); dr = ImageDraw.Draw(sheet)
    dr.text((10, 8), f"{gi}. {g} — {len(rs)}그루 (크기 → 모양 순)", fill=(0, 0, 0), font=F)
    for i, r in enumerate(rs):
        im = Image.open(os.path.join(OUT, '카드', r['번호'] + '.png')); im.thumbnail((cw - 8, ch - 8))
        sheet.paste(im, ((i % C) * cw + 4, 50 + (i // C) * ch + 4))
    sheet.save(os.path.join(OUT, '그림판', f'{gi}_{g}.png'))
    print(gi, g, len(rs), sheet.size)
