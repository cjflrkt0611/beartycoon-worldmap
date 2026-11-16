"""06-5 동굴 조사(읽기만): 백업/06-5 에서 두 동굴 상자를 읽어 사다리·덩굴 기둥, 정상 높이, 동굴 공기 단면을 요약.
실행: python -I Source/06-5_동굴조사.py 1|2"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41e import outside_air
part = sys.argv[1]
BOX = {'1': (4280, 1860, 4540, 2070, 60, 250), '2': (5280, 2060, 5640, 2320, 60, 250)}[part]
b = Box('c'+part, *BOX, src=WS/'백업/06-5')
np.save(WS/f'Editing/06-5_동굴{part}_V.npy', b.V)
P = props()
nm = np.array(REG.names)
climb = P['climb'][b.V]
lab, n = nd.label(climb, structure=np.ones((3, 3, 3), bool))
out = dict(상자=BOX, 오름기둥=[])
for i in range(1, n+1):
    yy, zz, xx = np.nonzero(lab == i)
    kinds = {}
    for y, z, x in zip(yy, zz, xx): kinds[nm[b.V[y, z, x]]] = kinds.get(nm[b.V[y, z, x]], 0)+1
    out['오름기둥'].append(dict(x=[int(xx.min()+b.x0), int(xx.max()+b.x0)], z=[int(zz.min()+b.z0), int(zz.max()+b.z0)], y=[int(yy.min()+b.y0), int(yy.max()+b.y0)], 칸=int(len(yy)), 종류=kinds))
out['오름기둥'].sort(key=lambda d: -d['칸'])
out['오름기둥'] = [d for d in out['오름기둥'] if d['칸'] >= 4]
# 지면(열의 맨 위 고체)
sol = P['solid'][b.V] & ~P['plant'][b.V]
top = np.where(sol.any(0), b.ny-1-np.argmax(sol[::-1], 0), -1)+b.y0
np.save(WS/f'Editing/06-5_동굴{part}_top.npy', top)
out['정상높이_분포'] = {str(k): int(v) for k, v in zip(*np.unique(top[top > 190], return_counts=True))}
# 동굴 공기(바깥과 이어지지 않은 쪽 포함): 정상 가까운 층 단면 면적
air = P['air'][b.V]
oa = outside_air(b)
for y in range(185, 235, 3):
    iy = y-b.y0
    cav = air[iy] & (top > y+2)     # 위에 바위가 있는 공기 = 동굴 안
    out.setdefault('동굴단면', {})[y] = int(cav.sum())
(WS/f'QA/06-5_동굴{part}_조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(out['오름기둥'], ensure_ascii=False))
print(out['정상높이_분포'])
print(out['동굴단면'])
