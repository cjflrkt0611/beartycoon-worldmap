"""15-2 엘프 고리 정본 검토 16 (읽기만): 투어 자리 판독(발밑·머리 2칸·바이옴) 다섯 곳."""
import sys, json, math
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
P = {'봉우리235': (785, 223, 2630, 960, 2880), '봉우리290': (1078, 219, 2541, 960, 2880), '안부318(최저 322°)': (1223, 121, 2674, 1310, 2822),
     '안부110': (859, 144, 3157, 960, 2880), '들→북동 테': (1176, 75, 2786, 1223, 2674)}
out = {}
for k, (x, y, z, tx, tz) in P.items():
    V, (X0, Z0) = L.read_box(x, z, x, z); col = V[:, z-Z0, x-X0]; nm = io.REG.names
    raw = (L.AR/f'r.{x//512}.{z//512}.mca').read_bytes(); root = io.parse(io.payload(raw, (z % 512//16)*32+x % 512//16))[1]
    b = io.chunk_biomes(root); bio = io.BIO.names[b[(y+64)//16, ((y % 16)//4 << 4) | ((z % 16)//4 << 2) | ((x % 16)//4)]]
    yaw = round(math.degrees(math.atan2(-(tx-x), tz-z)), 1)
    out[k] = dict(발밑=nm[col[y-1+64]], 머리=[nm[col[y+64]], nm[col[y+65]]], 바이옴=bio, tp=f'/tp @s {x} {y} {z} {yaw} 0')
print(json.dumps(out, ensure_ascii=False, indent=1))
