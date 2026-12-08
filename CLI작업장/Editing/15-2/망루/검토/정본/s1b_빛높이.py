"""바뀐 14청크의 빛 배열·isLightOn·높이지도 키를 백업/정본에서 비교하고, 정본 WORLD_SURFACE 높이지도가 블록과 맞는지 잰다.
python -I -X utf8 s1b_빛높이.py"""
import sys, os, struct, json
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io
CUR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))/'dimensions/minecraft/overworld/region/r.3.4.mca'
BK = WS/'백업/15-2/망루_전/region/r.3.4.mca'
ch = json.load(open(Path(__file__).parent/'s1_차이.json', encoding='utf8'))['바뀐청크']['목록']
ra, rb = BK.read_bytes(), CUR.read_bytes()
def unpack_hm(b, bits=9):
    w = np.frombuffer(b, '>u8').astype(np.uint64); per = 64//bits; out = []
    for x in w:
        for k in range(per): out.append(int((int(x) >> (k*bits)) & ((1 << bits)-1)))
    return np.array(out[:256]).reshape(16, 16)
res = []
for cx, cz in ch:
    i = (cz % 32)*32+cx % 32
    _, A = io.parse(io.payload(ra, i)); _, B = io.parse(io.payload(rb, i))
    la = sum(1 for s in A['sections'][1][1] if 'SkyLight' in s or 'BlockLight' in s)
    lb = sum(1 for s in B['sections'][1][1] if 'SkyLight' in s or 'BlockLight' in s)
    v = io.chunk_volume(B)
    air = np.array([n in ('air', 'cave_air', 'void_air') for n in io.REG.names])
    na = ~air[v]; t = 384-np.argmax(na[::-1], axis=0); t[~na.any(0)] = 0
    hm = unpack_hm(B['Heightmaps'][1]['WORLD_SURFACE'][1])
    res.append(dict(청크=(cx, cz), 빛섹션_전=la, 빛섹션_후=lb, isLightOn_전=io.I(A['isLightOn'][1], 1) if 'isLightOn' in A else None,
                    isLightOn_후=io.I(B['isLightOn'][1], 1) if 'isLightOn' in B else None, 높이지도키_전=sorted(A['Heightmaps'][1]), 높이지도키_후=sorted(B['Heightmaps'][1]),
                    높이지도_블록불일치=int((hm != t).sum())))
for r in res: print(r)
