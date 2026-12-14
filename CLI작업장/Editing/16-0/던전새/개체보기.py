"""상자 안 개체 보기(읽기만): python -I -X utf8 개체보기.py x1 x2 y1 y2 z1 z2"""
import sys, os, struct; from pathlib import Path
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source')); import b31_io as io
OW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld'))
x1, x2, y1, y2, z1, z2 = map(int, sys.argv[1:7]); out = []
for cx in range(x1//16, x2//16+1):
    for cz in range(z1//16, z2//16+1):
        f = OW/f'entities/r.{cx>>5}.{cz>>5}.mca'
        if not f.exists(): continue
        p = io.payload(f.read_bytes(), (cz & 31)*32+(cx & 31))
        if not p: continue
        _, root = io.parse(p)
        if 'Entities' not in root: continue
        for e in root['Entities'][1][1]:
            pos = [struct.unpack('>d', b)[0] for b in [e['Pos'][1][1][i] for i in range(3)]] if False else None
            t, arr = e['Pos'][1]; pos = [struct.unpack('>d', v)[0] for v in arr]
            if x1 <= pos[0] <= x2+1 and y1 <= pos[1] <= y2+1 and z1 <= pos[2] <= z2+1: out.append((e['id'][1], [round(v, 1) for v in pos]))
print(len(out)); [print(*o) for o in out[:40]]
