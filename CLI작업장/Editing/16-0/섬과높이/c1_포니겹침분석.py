# 포니 보기 검사 수치 풀이(정본 읽기만): apply_섬옮기기.py 의 격자를 그대로 만들어, 옮긴 버려진 섬과 포니 도착 자리의 겹침을 땅/받침/물속으로 나눠 센다.
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
sys.argv = [str(HERE/'apply_섬옮기기.py'), '보기', '포니', '0', '-92', '0']
import importlib.util
spec = importlib.util.spec_from_file_location('mv', HERE/'apply_섬옮기기.py'); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
GND, MV, MVd, KEEPD, ART, HAVE, HA = A.GND, A.MV, A.MVd, A.KEEPD, A.ART, A.HAVE, A.HA
GX0, GZ0 = A.GX0, A.GZ0
# 포니 출발 땅(지금 세계, 지반 ≥63) → 도착 자리
src_land = MV & (GND >= 63)
z, x = np.nonzero(src_land); X, Z = A.fwd(x+GX0, z+GZ0); X = np.asarray(X)-GX0; Z = np.asarray(Z)-GZ0
dst_land = np.zeros_like(MV); dst_land[Z, X] = True
# 도착 칸 중 포니가 아닌 지금 땅(= 옮긴 버려진 섬 등)
other = HAVE & ~MV
other_land = other & (GND >= 63)
out = {}
out['포니 도착 땅 ∩ 지금 다른 땅(Y63 위 겹침)'] = int((dst_land & other_land).sum())
out['포니 도착 칸(몸통+6) ∩ 지금 다른 땅'] = int((MVd & other_land).sum())
d_land = nd.distance_transform_edt(~other_land)
out['포니 도착 땅 ↔ 다른 땅 최소 거리'] = float(d_land[dst_land].min())
out['그 자리'] = [int(v) for v in np.argwhere(dst_land & (d_land == d_land[dst_land].min()))[0][::-1]+[GX0, GZ0]]
ov = MVd & other & (GND >= 50)
out['도착 칸 ∩ 다른 받침(Y50↑)'] = int(ov.sum())
out[' 그중 기존 기둥 남김(KEEPD)'] = int((ov & KEEPD).sum())
rest = ov & ~KEEPD
out[' 그중 포니 기둥으로 덮임'] = int(rest.sum())
hs = HA[rest]; out['  덮이는 칸 지금 지반 분포(최저/중앙/최고)'] = [int(GND[rest].min()), int(np.median(GND[rest])), int(GND[rest].max())] if rest.any() else None
out['  덮이는 칸 새 지반(포니 기둥) 최저/중앙/최고'] = [int(hs.min()), int(np.median(hs)), int(hs.max())] if rest.any() else None
out['  덮이는 칸 중 지금 Y63↑ 땅'] = int((rest & (GND >= 63)).sum())
out['  덮이는 칸 중 지금 인공 블록'] = int((rest & ART).sum())
out['도착 칸 ∩ 다른 인공 블록 기둥'] = int((MVd & other & ART).sum())
# 덮이는 칸에서 바닥이 낮아지는 칸(버려진 받침이 깎이는 곳)
dn = rest & (HA < GND); out['  덮여서 바닥이 낮아지는 칸 / 가장 많이 낮아짐'] = [int(dn.sum()), int((GND-HA)[dn].max()) if dn.any() else 0]
json.dump(out, open(HERE/'포니겹침분석.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, v)
