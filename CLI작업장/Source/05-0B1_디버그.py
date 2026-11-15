"""05-0B1 디버그(읽기만): 설계 결과의 바이옴 칸을 좌표 범위로 찍어 봄. 실행: python -I Source/05-0B1_디버그.py X0 X1 Z0 Z1 [step]"""
import sys, json
from pathlib import Path
import numpy as np
ED = Path(__file__).resolve().parents[1]/'Editing'
Z = np.load(ED/'05-0B1_설계.npz'); d = json.loads((ED/'05-0B1_설계.json').read_text(encoding='utf8')); BN = d['BIONAMES']
w = d['창']; fin = Z['FIN']; cur = Z['CUR']; zm = Z['ZM'][2::4, 2::4]
x0, x1, z0, z1 = map(int, sys.argv[1:5]); st = int(sys.argv[5]) if len(sys.argv) > 5 else 4
AB = {'forest': 'F', 'dark_forest': 'D', 'swamp': 'S', 'meadow': 'M', 'stony_peaks': 'P', 'windswept_hills': 'W', 'plains': 'p', 'cherry_grove': 'C', 'flower_forest': 'f', 'sunflower_plains': 's'}
for z in range(z0, z1, st):
    cz = (z - w['z0'])//4
    row = ''
    for x in range(x0, x1, 4):
        cx = (x - w['x0'])//4
        c = AB.get(BN[fin[cz, cx]], '?')
        row += c if zm[cz, cx] else c.lower() if c.isupper() else '.'
    print(z, row)
