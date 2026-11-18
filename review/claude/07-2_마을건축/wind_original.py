"""바람 큰 수도원 = 사용자 세이브 「바람의 수도원」 원본 그대로(11/18 사용자 "원본 파일을 그대로 쓰는 걸로").

원본(입력 복사본)은 읽기만 한다. 블록을 속성(방향·반블록 위아래 등)까지 그대로 옮겨 설계도로 만든다.
- 범위: X −169…63, Y 89…199, Z −77…91(공중에 띄운 작은 바위 64조각까지 모두 포함)
- 높이 기준: 주 섬 윗면(Y124)을 y=−1(땅 윗면)로 → 고원 윗면 Y243에 붙이면 꼭대기 Y318(한계 Y319 안)
- 가로 기준: 주 섬 가운데를 원점 근처로(정확한 원점은 아래 ORIGIN)
- 원본에 있는 디스펜서 4개·산화 구리 2개는 그대로 둔다(기본값).
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'CLI작업장', 'Source'))
sys.path.insert(0, HERE)
import b31_io as io  # noqa: E402
from kit2 import Build  # noqa: E402

# 원본 세이브는 11/18 saves에서 휴지통으로 정리됨(커밋 cdd3435). 같은 내용인 프로젝트 입력 복사본을 읽는다.
SAVE = os.path.join(ROOT, 'CLI작업장', '입력', '건축세이브_20261117', '바람의 수도원', 'dimensions', 'minecraft', 'overworld', 'region')
X0, X1, Y0, Y1, Z0, Z1 = -169, 63, 89, 199, -77, 91
SURFACE_Y = 124
NAT_SKIP = ('air', 'cave_air', 'void_air')


def _read():
    cells = {}
    for f in os.listdir(SAVE):
        if not f.endswith('.mca'):
            continue
        rx, rz = map(int, f.split('.')[1:3])
        raw = open(os.path.join(SAVE, f), 'rb').read()
        for i in range(1024):
            cx, cz = rx * 32 + i % 32, rz * 32 + i // 32
            if cx * 16 + 15 < X0 or cx * 16 > X1 or cz * 16 + 15 < Z0 or cz * 16 > Z1:
                continue
            try:
                _, c = io.parse(io.payload(raw, i))
            except Exception:
                continue
            v = io.chunk_volume(c)
            nz = np.argwhere(v[Y0 + 64:Y1 + 65] != io.AIR)
            for (yy, z, x) in nz:
                gx, gy, gz = cx * 16 + int(x), Y0 + int(yy), cz * 16 + int(z)
                if X0 <= gx <= X1 and Z0 <= gz <= Z1:
                    k = io.REG.keys[int(v[gy + 64, z, x])]
                    nm = k.split('[')[0].split(':')[-1]
                    if nm in NAT_SKIP:
                        continue
                    cells[(gx, gy, gz)] = k.split(':', 1)[1]
    return cells


def wind_original(seed=0):
    b = Build('바람의 수도원(원본)', seed)
    cells = _read()
    # 주 섬 가운데(윗면 층의 가장 큰 덩어리 무게중심 근처) — 원본 좌표 그대로 두고 높이만 맞춘다
    top = [(x, z) for (x, y, z) in cells if y == SURFACE_Y]
    mx = int(round(np.median([p[0] for p in top]))); mz = int(round(np.median([p[1] for p in top])))
    for (x, y, z), s in cells.items():
        b.b[(x - mx, y - SURFACE_Y - 1, z - mz)] = s
    b.origin_note = dict(원본가운데=(mx, SURFACE_Y, mz))
    return b


DESIGNS = [
    ('wind_monastery', '바람 큰 수도원(원본 세이브 그대로)', wind_original),
]
