"""엘프에 심은 도감 나무 옆모습 모음(가늘기 순). python -I -X utf8 a3_가는나무그림.py"""
import numpy as np, json, os, collections
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
P = json.load(open(os.path.join(H, '심은나무.json'), encoding='utf8'))['엘프']
B = json.load(open(os.path.join(H, '도감_빛가늘기.json'), encoding='utf8'))
cnt = collections.Counter(p['t'] for p in P); hw = {p['t']: (p['h'], p['w']) for p in P}
ts = sorted(cnt, key=lambda t: -hw[t][0] / max(hw[t][1], 1))[:36]
def col(n):
    if 'leaves' in n: return (60, 140, 50) if 'dark' not in n else (30, 90, 30)
    if any(k in n for k in ('log', 'wood')): return (110, 80, 45)
    if 'glow' in n: return (255, 220, 90)
    if 'glass' in n: return (150, 120, 220)
    return (150, 150, 150)
S = 4; tiles = []
for t in ts:
    d = np.load(os.path.join(ROOT, 'review', 'claude', '나무분류', '나무', t + '.npz')); pal = [str(p).split('[')[0].replace('minecraft:', '') for p in d['pal']]; v = d['v']
    solid = np.isin(v, [i for i, n in enumerate(pal) if n not in ('air', 'cave_air') and 'sign' not in n])
    ys = np.nonzero(solid.any((1, 2)))[0]; y0, y1 = ys.min(), ys.max()
    img = Image.new('RGB', (v.shape[2] * S + v.shape[1] * S + 6, (y1 - y0 + 1) * S), (235, 238, 245)); dr = ImageDraw.Draw(img)
    for ax, off in ((1, 0), (2, v.shape[2] * S + 6)):   # 남에서(z축 눌러 x), 동에서(x축 눌러 z)
        m = solid.any(ax); idx = np.argmax(solid, axis=ax)
        for y in range(y0, y1 + 1):
            for u in range(m.shape[1]):
                if m[y, u]:
                    vv = v[y, idx[y, u], u] if ax == 1 else v[y, u, idx[y, u]]
                    dr.rectangle([off + u * S, (y1 - y) * S, off + u * S + S - 1, (y1 - y) * S + S - 1], fill=col(pal[vv]))
    tiles.append((t, img))
fnt = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
CW, CH = 330, 300; cols = 6; rows = (len(tiles) + cols - 1) // cols
out = Image.new('RGB', (CW * cols, CH * rows + 40), (255, 255, 255)); dr = ImageDraw.Draw(out)
dr.text((8, 8), '엘프에 심은 도감 나무 — 키/수관폭 큰 순(왼쪽 남에서, 오른쪽 동에서 본 옆모습)', fill=(0, 0, 0), font=fnt)
for i, (t, img) in enumerate(tiles):
    r, c = divmod(i, cols); x, y = c * CW, 40 + r * CH
    im = img.copy(); im.thumbnail((CW - 10, CH - 50)); out.paste(im, (x + 5, y + CH - 8 - im.height))
    h, w = hw[t]; dr.text((x + 5, y + 2), f'{t} {B[t]["모양"]}  키{h} 폭{w} ({h / w:.1f})  {cnt[t]}그루', fill=(0, 0, 0), font=fnt)
p = os.path.join(ROOT, 'CLI작업장', 'Preview', '15-2', '나무2_엘프_가는나무_후보.png'); out.save(p); print(p)
