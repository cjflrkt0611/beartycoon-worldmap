"""15-2 엘프 고리 정본 검토 15 (읽기만): 너그러운 시야(눈+1.6, 목표 아래 3칸까지)로 투어 자리 다시 — 북동 테 앞 들, 안부+못."""
import sys, json, math
from pathlib import Path
import numpy as np
H = Path(__file__).parent
exec(open(H/'c14_시야시험.py', encoding='utf8').read().split("# 점검")[0])
open_ = (SY1 == GA) & ~isw & ~isleaf
band = open_ & (RR > 150) & (RR < 250) & (np.abs((TH-322+180) % 360-180) < 30) & (GA <= 100)
zs, xs = np.nonzero(band); bb = []
for z_, x_ in zip(zs, xs):
    x, z = int(x_+BX0), int(z_+BZ0); y = int(GA[z_, x_])+1
    k = sum(vis2((x+.5, y, z+.5), (a+.5, b, c+.5), tol=3)[0] for a, b, c in NE)
    bb.append((k, x, y, z))
bb.sort(reverse=True); print('들(북동 테 앞) 후보 수', len(bb), bb[:6])
pw = isw & (SY1 >= 128) & (SY1 <= 135) & (XX >= 1271) & (XX <= 1350) & (ZZ >= 2791) & (ZZ <= 2854)
pz, px = np.nonzero(pw); sel = np.random.default_rng(1).choice(len(pz), 80, replace=False); PW = [(int(px[i]+BX0), int(SY1[pz[i], px[i]]), int(pz[i]+BZ0)) for i in sel]
cand = open_ & (np.hypot(XX-sad[0], ZZ-sad[2]) < 220) & (GA >= 120)
zs, xs = np.nonzero(cand); res = []
for i in np.random.default_rng(3).choice(len(zs), min(6000, len(zs)), replace=False):
    x, z = int(xs[i]+BX0), int(zs[i]+BZ0); y = int(GA[z-BZ0, x-BX0])+1
    s_ = vis2((x+.5, y, z+.5), (sad[0]+.5, sad[1], sad[2]+.5), tol=3)[0]
    k = sum(vis2((x+.5, y, z+.5), (a+.5, b+1, c+.5), tol=0)[0] for a, b, c in PW)
    res.append((int(s_)*1000+k, x, y, z))
res.sort(reverse=True); print('안부+못 후보', res[:8])
print('못 물 높이 분포', np.unique(SY1[pw], return_counts=True))
