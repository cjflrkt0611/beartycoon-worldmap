"""틈 중심선 몇 곳의 기둥(정본 → 구역칠·흔적 얹은 뒤) 찍기(읽기만). python -I -X utf8 t_진단3.py 판 구역판 틈번호"""
import sys, json, math
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent; sys.path.insert(0, str(OUT))
import t_공통 as TC
VER, ZV, CI = sys.argv[1], sys.argv[2], int(sys.argv[3])
AF = TC.After(VER, ZV); P = json.load(open(OUT / f'자리_{VER}.json', encoding='utf8')); ci = P['틈'][CI]
sx, sy, sz = ci['비탈시작']; rx, ry, rz = ci['방중심']; n = math.hypot(rx - sx, rz - sz); ux, uz = (rx - sx) / n, (rz - sz) / n
y0, y1 = ci['바닥최저'] - 2, sy + 6
for s in (0, 6, 14, 24, 34):
    x, z = int(round(sx + ux * s)), int(round(sz + uz * s))
    A0, A1, K = AF.crop(x, z, x, z, y0, y1)
    sh = lambda k: k.split('[')[0].split(':')[-1]
    print(f'중심선 {s}칸 ({x},{z})')
    for y in range(y1, y0 - 1, -1):
        a, b = sh(K[A0[y - y0, 0, 0]]), sh(K[A1[y - y0, 0, 0]])
        if a != 'air' or b != 'air': print(f'   Y{y}: 정본 {a:18s} → 뒤 {b}')
