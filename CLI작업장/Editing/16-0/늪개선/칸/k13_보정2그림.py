"""16-0 늪 보정2 눈높이 전/후(읽기만): 지느러미 남쪽 뭍 흙벽. 지금 정본 판독 + 보정2 칸을 얹은 높이·색."""
import sys, json, math, textwrap
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
import v0_눈높이 as V0
HERE = Path(__file__).resolve().parent
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
CELLS = json.load(open(HERE/'늪보정2_칸.json', encoding='utf8'))['칸']
COL = {'grass_block': (92, 150, 58), 'mud': (86, 72, 62), 'moss_block': (90, 112, 46), 'stone': (125, 125, 125), 'andesite': (136, 136, 136), 'tuff': (108, 109, 102)}
nm = lambda k: k.split('[')[0].replace('minecraft:', '')
SITES = [('뭍벽', (1180, 4320, 1480, 4620), (1334, 4447), 140, -14, '지느러미 남쪽 뭍 흙벽(x1320–1323, z4451–4471, 폭 1–2칸, 윗면 Y75) → 서쪽 마른 도랑(Y63–65)과 동쪽 땅 사이 굽은 비탈(Y65–71). 그림 눈 높이는 발밑+4칸', '늪보정2_눈높이_뭍벽.png')]
for name, (a, b, c, e), (cx, cz), yaw, pitch, title, fname in SITES:
    d = C.read_area(a, b, c, e, T=256, log=lambda *x: None)
    HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); RGB = d['rgb'].astype(np.float32)
    WT = np.where(WY > HG, WY, -999)
    H1 = HG.copy(); R1 = RGB.copy()
    cols = {}
    for q in CELLS:
        if not ('뭍벽' in q['부분']) or not (a <= q['x'] < c and b <= q['z'] < e): continue
        cols.setdefault((q['x'], q['z']), []).append(q)
    for (x, z), cl in cols.items():
        airs = [q['y'] for q in cl if nm(q['후']) == 'air']
        solid = [(q['y'], nm(q['후'])) for q in cl if nm(q['후']) != 'air']
        if not airs: continue
        nt = min(airs)-1
        if nt >= HG[z-b, x-a]: continue
        H1[z-b, x-a] = nt
        top = [s for s in solid if s[0] == nt]
        R1[z-b, x-a] = COL.get(top[0][1], (125, 125, 125)) if top else (86, 72, 62)   # 윗칸이 안 바뀐 열(진흙 그대로)
    y = H1[cz-b, cx-a]+1+1.62+4
    im0 = V0.render(HG, RGB, WT, (a, b), (cx+.5, y, cz+.5), yaw, pitch, None, size=(820, 460), R=150, fog=300)
    im1 = V0.render(H1, R1, WT, (a, b), (cx+.5, y, cz+.5), yaw, pitch, None, size=(820, 460), R=150, fog=300)
    can = Image.new('RGB', (1660, 540), 'white'); can.paste(im0, (0, 76)); can.paste(im1, (840, 76)); dr = ImageDraw.Draw(can)
    dr.text((6, 6), '지금(정본, 늪보정 쓴 뒤)', fill='black', font=FB); dr.text((846, 6), '보정 뒤', fill='darkred', font=FB)
    f3 = (yaw-90+180) % 360-180
    for i, l in enumerate(textwrap.wrap(f'/tp @s {cx} {int(HG[cz-b, cx-a])+1} {cz}, F3 {f3:.0f}. {title}. 나무·풀은 그리지 않음(땅 색만).', 150)):
        dr.text((6, 32+18*i), l, fill='black', font=FS)
    can.save(C.PV/fname); print('저장', fname, (cx, cz, int(HG[cz-b, cx-a])))
