"""8차 보고용 요약 수치(읽기만). 출력: Editing/03-1B_8차요약.json
실행: python -I Source/03-1B_8차요약.py"""
import json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
z = np.load(ED/'03-1A_현황.npz'); g0 = z['ground'].astype(int); sea = z['sea']
h7 = np.load(ED/'03-1A_설계높이_7차.npy').astype(int); h8 = np.load(ED/'03-1A_설계높이_8차.npy').astype(int)
A8 = np.load(ED/'03-1A_설계8_보조.npz'); RANGE = A8['range']; ICE = A8['ice']
REC = json.loads((QA/'03-1B_적용_기록.json').read_text(encoding='utf8'))
TPL8 = json.loads((ED/'03-1B_가문비틀_8차.json').read_text(encoding='utf8'))['틀']
O = {}
O['리전'] = [[r, time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/r).stat().st_mtime)), v['바뀐청크']] for r, v in REC['리전'].items()]
low = (h7-h8)*RANGE
i = np.argmax(low); O['산계_낮춘최대'] = dict(X=int(i % 6000), Z=int(i//6000), 칠차=int(h7.flat[i]), 팔차=int(h8.flat[i]), 양=int(low.flat[i]))
O['산계_칠차_Y240초과칸'] = int(((h7 > 240) & RANGE).sum()); O['산계_팔차_Y240초과칸'] = int(((h8 > 240) & RANGE).sum())
O['산계_낮춘칸_올린칸'] = [int((RANGE & (h8 < h7)).sum()), int((RANGE & (h8 > h7)).sum())]
O['산계_올린최대'] = int(((h8-h7)*RANGE).max())
zz, xx = np.nonzero(RANGE); O['산계_바뀐범위'] = dict(X=[int(xx.min()), int(xx.max())], Z=[int(zz.min()), int(zz.max())], 칸=int(RANGE.sum()))
d = ndi.distance_transform_edt(~ICE)
O['칼날_얼음거리별_변화'] = {f'{a}-{b}': dict(칸=int(((d > a) & (d <= b) & RANGE).sum()), 낮춘최대=int(((h7-h8)*((d > a) & (d <= b))).max())) for a, b in ((0, 12), (12, 16), (16, 30), (30, 60))}
# 심은 툰드라 나무 크기
cnt = {'작음': 0, '중간': 0, '큼': 0}; ys = []
for p in ED.glob('03-1B_심은나무_r.*.json'):
    for x, y, zc, ti in json.loads(p.read_text(encoding='utf8')):
        if ti >= 4: cnt[TPL8[ti-4]['크기']] += 1; ys.append(y)
O['툰드라나무_심음_크기별'] = cnt; O['툰드라나무_심음_합'] = sum(cnt.values())
O['툰드라나무_지면Y_p10_50_90'] = [int(np.percentile(ys, q)) for q in (10, 50, 90)] if ys else None
O['툰드라나무_밀도_per1000칸'] = round(sum(cnt.values())/max(REC['재질']['툰드라재질칸'], 1)*1000, 2)
O['툰드라틀'] = [dict(크기=t['크기'], 위치=t['위치'], 줄기=t['줄기'], 높이=t['높이'], 반지름=t['반지름'], 잎=t['잎']) for t in TPL8]
O['산계지운나무성분'] = dict(수=len(REC['산계지운나무성분']), 통나무합=sum(r[3] for r in REC['산계지운나무성분']), 잎합=sum(r[4] for r in REC['산계지운나무성분']))
O['산계인공블록'] = len(REC['산계인공블록'])
O['새로백업'] = REC['새로백업한리전']
(ED/'03-1B_8차요약.json').write_text(json.dumps(O, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(O, ensure_ascii=False))
