"""12-21 가까이 본 전후(읽기만): tp.json 자리 가운데 5개 지역에서 메운 곳·깎은 곳 하나씩, 4칸 거리 눈높이 전/후.
→ Preview\\12-21\\가까이_전후.png"""
import sys, importlib.util, pathlib, json
sp = importlib.util.spec_from_file_location('k21', str(pathlib.Path(__file__).with_name('12-21_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
C, P, ED, PV = K.C, K.P, K.ED, K.PV
FONT = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
tp = json.load(open(ED / 'tp.json', encoding='utf8')); rows = []
for zn in K.ZONES5:
    for r in tp.get(zn, []):
        _, _, x, y, z = r['tp'].split(); x, y, z = int(x), int(y), int(z)
        x0, z0, y0, y1 = x - 30, z - 30, y - 20, y + 25
        V0 = C.load_box(K.BASE, x0, x + 30, z0, z + 30, y0, y1); V1 = C.load_box(K.DST, x0, x + 30, z0, z + 30, y0, y1)
        airt = C.tables()['air']; up = 0
        while up < 12 and (not airt[V0[int(y + 2 + up) - y0, z + 5 - z0, x - 4 - x0]] or not airt[V1[int(y + 2 + up) - y0, z + 5 - z0, x - 4 - x0]]): up += 1
        e = (x - 3.5, y + 2.6 + up, z + 5.5); look = (x + .5, y - 0.5, z + .5)
        a = C.eye_img(V0, (x0, y0, z0), e, look, size=(400, 260), fov=70, maxd=40); b = C.eye_img(V1, (x0, y0, z0), e, look, size=(400, 260), fov=70, maxd=40)
        row = Image.new('RGB', (810, 282), (255, 255, 255)); row.paste(a, (0, 22)); row.paste(b, (410, 22))
        ImageDraw.Draw(row).text((2, 3), f"{zn} {r['무엇']} ({x},{z}) 높이 {r['높이']} — 왼쪽 전 / 오른쪽 후, 가운데 아래가 그 칸" + (f' (시점 +{up})' if up else ''), fill=(0, 0, 0), font=FONT)
        rows.append(row)
im = Image.new('RGB', (810, 282 * len(rows)), (255, 255, 255))
for i, r in enumerate(rows): im.paste(r, (0, 282 * i))
im.save(PV / '가까이_전후.png'); P('가까이', len(rows))
