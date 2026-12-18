"""18-0: 고목 뿌리 밑 단면 그림(읽기만). 단면(투영 아님)마다 원목=갈색, 땅=초록·회색, 물=파랑, 공기=흰색, 원목 밑이 비고 땅·물까지 1–8칸인 칸 = 빨강.
python -I -X utf8 고목뿌리그림.py <out.png> "z|2890" "x|1020" ..."""
import sys; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151
from PIL import Image, ImageDraw, ImageFont
X0, X1, Z0, Z1, Y0, Y1 = 900, 1180, 2760, 3020, -24, 70
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1); T = scan151.tables(); NM = np.array(io.REG.names)
log = np.char.endswith(NM.astype(str), ('_log'))[V] | np.char.endswith(NM.astype(str), ('_wood'))[V]
emp = T['air'][V] | T['plant'][V]; wat = T['fluid'][V]; leaf = T['leaf'][V]
S = 3; rows = []; font = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 14)
for spec in sys.argv[2:]:
    ax, v = spec.split('|'); v = int(v)
    sl = (lambda a: a[:, v-oz, :]) if ax == 'z' else (lambda a: a[:, :, v-ox])
    lg, em, wt, lf = sl(log), sl(emp), sl(wat), sl(leaf)
    H, W = Y1-Y0+1, lg.shape[1]; img = Image.new('RGB', (W*S, H*S+18), 'white'); d = ImageDraw.Draw(img); nred = 0
    for j in range(W):
        for y in range(Y0, Y1+1):
            yy = y+64; c = (240, 244, 248)
            if lg[yy, j]:
                c = (110, 80, 50)
                if em[yy-1, j]:
                    g = 0
                    while g < 9 and em[yy-1-g, j]: g += 1
                    if g <= 8: c = (230, 30, 30); nred += 1
            elif lf[yy, j]: c = (60, 120, 50)
            elif wt[yy, j]: c = (120, 170, 230)
            elif not em[yy, j]: c = (140, 160, 110)
            d.rectangle([j*S, 18+(Y1-y)*S, j*S+S-1, 18+(Y1-y)*S+S-1], fill=c)
    d.text((2, 0), f'{ax}={v} 단면 (가로 {"x" if ax=="z" else "z"} {X0 if ax=="z" else Z0}→, 세로 Y{Y0}–{Y1})  뿌리 밑 빈칸 빨강 {nred}', fill='black', font=font)
    rows.append(img)
out = Image.new('RGB', (max(r.width for r in rows), sum(r.height+6 for r in rows)), 'white'); y = 0
for r in rows: out.paste(r, (0, y)); y += r.height+6
out.save(sys.argv[1]); print(out.size)
