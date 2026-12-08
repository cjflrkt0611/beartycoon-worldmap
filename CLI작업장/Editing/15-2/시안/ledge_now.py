"""지금 정본 기준 새 턱 3칸↑ 다시 세기 → ledge_now.json"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-2/시안'
sys.path.insert(0, str(OUT))
import common as CM
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']
S = np.load(OUT/'scan.npz')
dout = nd.distance_transform_edt(~ROAD)
LED, LED2, L = CM.ledges(S['H'], S['HB'], S['CHG'], dout, OX, OZ, ROAD)
print('묶음', len(L), '칸', sum(e['칸'] for e in L), '2칸', int((LED2 & ~LED).sum()), '곧음', [(e['x'], e['y'], e['z'], e['칸']) for e in L if e['곧음']])
hd = collections.Counter(min(e['최대높이차'], 12) for e in L); print('최대높이차 분포', sorted(hd.items()))
print('길안칸 있는 묶음', sum(1 for e in L if e['길안칸']), '칸', sum(e['길안칸'] for e in L))
json.dump(L, open(OUT/'ledge_now.json', 'w', encoding='utf8'), ensure_ascii=False)
