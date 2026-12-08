"""틈 자리의 구역(바이옴 칠)과 틈 바닥·방이 칠 범위(4×4 지면 최저 −8) 안인지(읽기만). python -I -X utf8 k7_틈바이옴.py"""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent; TT = HERE.parent; ZO = TT.parent / '구역칠'
R = np.load(HERE / 'k1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]; gy = R['gy']
bl = {(c['x'], c['z']): c['후'] for c in json.load(open(ZO / '바이옴_구역칠_8.json', encoding='utf8'))['칸']}
BN = [str(b).split(':')[-1] for b in R['bionames']]
for V in ('4', '5'):
    P = json.load(open(TT / f'자리_{V}.json', encoding='utf8'))
    for c in P['틈']:
        if '방중심' not in c: continue
        for nm_, (x, y, z) in (('비탈시작', c['비탈시작']), ('방', c['방중심'])):
            k = (x - (x - OX) % 4, z - (z - OZ) % 4); zi, xi = k[1] - OZ, k[0] - OX
            g4 = gy[zi:zi + 4, xi:xi + 4]; low = (int(g4.min()) + 64 - 8) // 4 * 4 - 64
            print(V, c['이름'], nm_, (x, y, z), '칠후바이옴', bl.get(k, '(칠 안 함) ' + BN[R['bsurf'][zi // 4, xi // 4]]), '칠범위 아래끝 y', low, '바닥최저', c['바닥최저'], '방바닥', c['방중심'][1] - 3)
