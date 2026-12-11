"""16-0 늪 개선안: 정본 늪 둘레 판독(읽기만). 땅·물·나무·덮개 + 지면 바이옴(4칸 단위).
결과: 판독_늪개선.npz (hg, top, wy, tree, art, path, rgb, vy, soft, trunk, bio(4칸 격자, 지면 바로 위 Y), box)"""
import sys, subprocess, json, time
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
io = C.io; L = C.L
HERE = Path(__file__).resolve().parent
X0, Z0, X1, Z1 = 1088, 3968, 2480, 5264   # 16 맞춤
r = subprocess.run(['tasklist'], capture_output=True, text=True, errors='ignore').stdout.lower()
if 'javaw.exe' in r: print('게임 켜짐 - 멈춤'); sys.exit(1)
t0 = time.time()
d = C.read_area(X0, Z0, X1, Z1, T=256)
print('블록 판독', round(time.time()-t0))
# 지면 바이옴: 4칸 격자, 그 칸 가운데 땅 높이+1 의 바이옴
H, W = (Z1-Z0)//4, (X1-X0)//4
bio = np.full((H, W), -1, np.int32)
cache = {}
for cz in range(Z0//16, Z1//16):
    for cx in range(X0//16, X1//16):
        f = L.AR/f'r.{cx//32}.{cz//32}.mca'
        if f not in cache: cache = {f: f.read_bytes()}
        p = io.payload(cache[f], (cz % 32)*32+cx % 32)
        if not p: continue
        B = io.chunk_biomes(io.parse(p)[1])
        for qz in range(4):
            for qx in range(4):
                wx, wz = cx*16+qx*4+2, cz*16+qz*4+2
                y = int(d['hg'][wz-Z0, wx-X0]); y = max(y, int(d['wy'][wz-Z0, wx-X0])); y = 64 if y < -64 else y+1
                s = (y+64)//16; qy = (y+64) % 16//4
                bio[(wz-Z0)//4, (wx-X0)//4] = B[min(s, 23), (qy << 4) | (qz << 2) | qx]
print('바이옴', round(time.time()-t0))
np.savez_compressed(HERE/'판독_늪개선.npz', box=np.array([X0, Z0, X1, Z1]), bio=bio, **d)
json.dump(dict(blocks=list(io.REG.names), biomes=list(io.BIO.names), 시각=time.strftime('%m/%d %H:%M')), open(HERE/'판독_늪개선_이름.json', 'w', encoding='utf8'), ensure_ascii=False)
print('끝', round(time.time()-t0))
