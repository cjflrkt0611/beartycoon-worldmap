"""04-1B 보존 마스크: 03-1 설산 핵심층·탐험 요소(3칸 확장)만 따로 만든다.
03-2A_진단.npz 의 core31 에는 03-1 단계가 '건드리지 않던' 보존 영역(pres['preserve'] = 바람 고원 몸체 등)까지 들어 있어,
04-1B '03-1 설산 핵심층·9차 열 변경 0' 판정에는 설산 쪽 요소(aux)만 쓴다. 9차 열(chg9)은 그대로.
출력: Editing/04-1B_설산핵심층.npy (packbits, 6000×6000)
실행: python -I Source/04-1B_보존마스크.py"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import load_edits
ED = WS/'Editing'
aux = np.load(ED/'03-1A_설계9_보조.npz')
core = np.zeros((6000, 6000), bool)
for k in ('range_zone', 'ne_shoulder', 'path', 'path_trail', 'path_s1', 'path_s2', 'ledges', 'lake', 'cave', 'cave_wall', 'icewall', 'ledge_face', 'ice'):
    core[:2048] |= aux[k]
core = ndi.binary_dilation(core, iterations=3)
np.save(ED/'04-1B_설산핵심층.npy', np.packbits(core))
C9 = np.load(ED/'03-2A_진단.npz')['chg9']
for p in ['E1', 'E3', 'E4', '동굴1', '동굴2', '다리5', '다리3', '다리6', 'C다리']:
    e, old, Z = load_edits(ED/f'04-1B_편집_{p}.npz')
    m = core[e[:, 2], e[:, 0]]; m9 = C9[e[:, 2], e[:, 0]]
    print(p, '설산핵심층', int(m.sum()), '9차', int(m9.sum()))
