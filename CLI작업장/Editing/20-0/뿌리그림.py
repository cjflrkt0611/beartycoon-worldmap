"""나무 밑동을 남쪽에서 본 옆모습(가까운 칸이 앞). 빨강 = 원목 바로 밑 1–4칸 틈. python 뿌리그림.py 출력.png x,z x,z ..."""
import sys, json; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151; from PIL import Image, ImageDraw
A = [a for a in sys.argv[2:] if ',' in a]; R = 20; S = 14; H = 24; I = []
J = {(r['x'], r['z']): r for r in json.load(open(WS/'QA/20-0/나무뿌리틈.json', encoding='utf8'))}
for a in A:
    x, z = map(int, a.split(',')); V, (ox, oz) = L.read_box(x-R, z-R, x+R, z+R); T = scan151.tables(); NM = np.array(io.REG.names).astype(str); r = J[(x, z)]; G = {}
    for X, Y, Z, d in r['칸']:
        for k in range(1, d+1): G[(X, Y-k, Z)] = 1
    ys = [q[1] for q in r['칸'] if abs(q[0]-x) < R and abs(q[2]-z) < R] or [r['칸'][0][1]]; y0 = int(np.median(ys))-6; im = Image.new('RGB', (2*R*S, H*S+18), (190, 215, 240)); d = ImageDraw.Draw(im)
    for zz in range(z-R, z+R):      # 뒤(북)에서 앞(남)으로
        f = .55+.45*(zz-z+R)/(2*R)
        for Y in range(y0, y0+H):
            for X in range(x-R, x+R):
                v = V[Y+64, zz-oz, X-ox]; n = NM[v]; px, py = (X-x+R)*S, (y0+H-1-Y)*S+18
                if (X, Y, Z := zz) in G: c = (235, 40, 40)
                elif T['air'][v] or T['plant'][v]: continue
                elif T['leaf'][v]: continue
                elif n.endswith(('_log', '_wood')): c = (120, 84, 50)
                elif T['fluid'][v]: c = (70, 120, 210)
                elif n in ('grass_block', 'podzol', 'moss_block', 'mycelium'): c = (100, 165, 75)
                else: c = (140, 130, 118)
                if zz > z+8 and c[0] < 120 or zz > z+8 and c == (140, 130, 118): continue      # 앞쪽 땅은 걷고 봄
                c = tuple(int(q*f) for q in c); d.rectangle([px, py, px+S-1, py+S-1], fill=c, outline=tuple(int(q*.85) for q in c))
    d.text((4, 3), f'{x},{z}  logs {r["원목"]} touch {r["닿음"]} gap {r["틈열"]}', fill=(0, 0, 0)); I.append(im)
w, h = I[0].size; n = 3; W = Image.new('RGB', (w*n, h*((len(I)+n-1)//n)), 'white')
for i, m in enumerate(I): W.paste(m, (i % n*w, i//n*h))
W.save(sys.argv[1])
