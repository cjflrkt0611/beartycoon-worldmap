"""무리를 뻗은 방향(주축)으로 ±3칸 두께만 잘라 본 단면. 빨강 = 메울 칸. python 무리단면.py 출력.png 오름하한 오름상한 [개수]"""
import sys, json; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151; from PIL import Image, ImageDraw
lo, hi = map(float, sys.argv[2:4]); N = int(sys.argv[4]) if len(sys.argv) > 4 else 20
DD = json.load(open(WS/'QA/20-0/메울무리_나눔.json', encoding='utf8')); M = [m for m in (DD[sys.argv[5]] if len(sys.argv) > 5 else DD['뺌']+DD['메움']) if lo <= m['오름'] < hi]; M = [M[i] for i in np.linspace(0, len(M)-1, min(N, len(M))).round().astype(int)]
R = 15; S = 10; H = 24; I = []
for m in M:
    P = np.array([(c[0], c[2]) for c in m['칸']], float); ce = P.mean(0); u = np.linalg.svd(P-ce)[2][0]; w = np.array([-u[1], u[0]]); x, z = map(int, ce.round())
    V, (ox, oz) = L.read_box(x-24, z-24, x+24, z+24); T = scan151.tables(); NM = np.array(io.REG.names).astype(str); F = {tuple(c[:3]) for c in m['칸']}; y0 = m['y']-8
    im = Image.new('RGB', (2*R*S, H*S+14), (190, 215, 240)); d = ImageDraw.Draw(im)
    for b in np.arange(-3, 3.1, .5):
        f = .7+.3*(b+3)/6
        for a in range(-R, R):
            X, Z = np.floor(ce+.5+u*a+w*b).astype(int)
            for Y in range(y0, y0+H):
                v = V[Y+64, Z-oz, X-ox]; n = NM[v]
                if (X, Y, Z) in F: c = (235, 40, 40)
                elif T['air'][v] or T['plant'][v] or T['leaf'][v]: continue
                elif n.endswith(('_log', '_wood')): c = (120, 84, 50)
                elif T['fluid'][v]: c = (70, 120, 210)
                else: c = (100, 165, 75)
                px, py = (a+R)*S, (y0+H-1-Y)*S+14; d.rectangle([px, py, px+S-1, py+S-1], fill=tuple(int(q*f) for q in c))
    d.text((3, 1), f'{x},{m["y"]},{z} up{m["오름"]} len{m["길이"]} n{len(m["칸"])}', fill=(0, 0, 0)); I.append(im)
w, h = I[0].size; n = 5; W = Image.new('RGB', ((w+4)*n, (h+4)*((len(I)+n-1)//n)), 'white')
for i, q in enumerate(I): W.paste(q, (i % n*(w+4), i//n*(h+4)))
W.save(sys.argv[1]); print(len(I))
