"""03-1B 7차: 해안 암반 비율(설정집 2.7 '해변의 약 20–30%는 암반 해안·자갈톱' 대조). 월드는 열지 않는다.
입력: Editing/지도_ground·fluid·cls.npy (전체 월드 판독, 적용 전), 03-1A_현황.npz, 03-1A_설계7_보조.npz, 03-1A_설계수치_설계7.json, QA/03-1B_검수.json
출력: Editing/03-1B_7차해안비율.json"""
from pathlib import Path
import json
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
gr = np.load(ED/'지도_ground.npy'); fl = np.load(ED/'지도_fluid.npy'); cls = np.load(ED/'지도_cls.npy')
H, W = gr.shape
wet = (fl >= 58) & (fl <= 63) & (fl > gr)
lab, n = ndi.label(wet)
edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); edge = edge[edge > 0]
sea = np.isin(lab, edge)                                     # 월드 가장자리와 이어진 물 = 바다
land = (gr > -64) & ~wet
coast = land & ndi.binary_dilation(sea)
rock = np.isin(cls, (3, 6))                                  # 돌·안산암·응회암·현무암 계열(자갈은 모래와 같은 분류라 따로 못 셈)
OUT = {}
def stat(m):
    c = int((coast & m).sum()); r = int((coast & m & rock).sum())
    return dict(해안칸=c, 암반겉면=r, 비율=round(r/max(c, 1)*100, 1))
ZZ = np.arange(H)[:, None]
OUT['적용 전(판독), 월드 전체'] = stat(np.ones((H, W), bool))
OUT['적용 전(판독), 북부 Z<2048'] = stat(ZZ < 2048)
# 7차 후: 핵심층 대상 해안(X4850+, Z380–1475)의 절벽 해안칸을 암반으로 센다(조간대도 자갈·암반으로 덮었음)
A7 = np.load(ED/'03-1A_설계7_보조.npz'); D7 = json.loads((ED/'03-1A_설계수치_설계7.json').read_text(encoding='utf8'))
sea7 = np.load(ED/'03-1A_현황.npz')['sea']
face = A7['face_c']
fd = ndi.distance_transform_edt(~face)
coast7 = np.zeros((H, W), bool); coast7[:2048] = coast[:2048]
XX = np.arange(W)[None, :]
tz = np.zeros((H, W), bool); tz[380:1476, 4850:] = True
cliffc = np.zeros((H, W), bool); cliffc[:2048] = (fd <= 50)
rock7 = rock.copy(); rock7[:2048] |= (A7['beach_r'] & ~sea7)
rock7 |= coast & tz & cliffc
def stat7(m):
    c = int((coast & m).sum()); r = int((coast & m & rock7).sum())
    return dict(해안칸=c, 암반해안=r, 비율=round(r/max(c, 1)*100, 1))
OUT['7차 후, 핵심층 대상 해안(X≥4850, Z380–1475)'] = stat7(tz)
OUT['7차 후, 북부 Z<2048'] = stat7(ZZ < 2048)
OUT['7차 후, 월드 전체'] = stat7(np.ones((H, W), bool))
OUT['설계7 판정(해안 칸에서 50 안에 높이 15 이상 절벽 면)'] = D7['해안']
OUT['주의'] = '판독 분류에서 자갈은 모래와 같은 분류(5)라 적용 전 자갈톱은 따로 못 셌다. 적용 전 수치는 돌·현무암 계열 겉면만.'
(ED/'03-1B_7차해안비율.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(OUT, ensure_ascii=False))
