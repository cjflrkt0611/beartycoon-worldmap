# 맵 네 가장자리의 바다 여유(땅·받침이 가장자리에서 얼마나 떨어졌나) — 경계를 옮길 수 있는지 보기(읽기만)
import sys, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import importlib; P = importlib.import_module('p0_공통')
D = P.data(); X0, Z0 = D['X0'], D['Z0']; G = D['ground'][0-Z0:6000-Z0, 0-X0:6000-X0].astype(int)
for th, nm in ((63, '땅(Y63↑)'), (46, '받침(Y46↑)')):
    m = G >= th
    xs = np.nonzero(m.any(0))[0]; zs = np.nonzero(m.any(1))[0]
    print(nm, '서쪽 끝 x', xs.min(), '동쪽 끝 x', xs.max(), '→ 동쪽 여유', 5999-xs.max(), '| 북쪽 끝 z', zs.min(), '남쪽 끝 z', zs.max(), '→ 남쪽 여유', 5999-zs.max())
    # 가장자리 띠마다 몇 칸
    for w in (64, 128, 256):
        print('  가장자리', w, '칸 띠 안의 칸: 서', int(m[:, :w].sum()), '동', int(m[:, -w:].sum()), '북', int(m[:w].sum()), '남', int(m[-w:].sum()))
