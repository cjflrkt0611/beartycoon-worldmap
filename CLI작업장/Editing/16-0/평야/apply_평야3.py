# -*- coding: utf-8 -*-
"""16-0 평야 13절(들 2 / 3·5·6 / 8·7·1) 쓰기. 정본 쓰기는 주 세션이 게임을 끈 뒤에만.
python -I -X utf8 apply_평야3.py 보기|쓰기 <들> [r.9.4 | 모두]
python -I -X utf8 apply_평야3.py 사본보기 <들> [리전|모두] --사본 <스냅샷 폴더(region, command_storage.dat)>   = 정본을 안 열고 사본으로 대조(쓰기 없음)
 - 칸3_<들>.npz 의 '전'은 12/12 22:22 사본에서 읽음. 정본이 그 뒤 바뀐 칸은 '지금≠전'으로 건너뛰고 셈(보기에서 건너뜀 0인지 먼저 볼 것).
 - 리전 경계를 넘는 나무가 있으므로 나눠 쓰더라도 같은 들 리전은 한 자리에서 모두 쓴다. 들 순서: 2 → 3 → 5 → 6 → 8 → 7 → 1(뒤 들은 앞 들의 땅높이에 이어 붙임).
 - tag = 16-0_평야3_<들>[_<리전>]. 쓰기 규칙은 _쓰기공용.py."""
import sys, json, gzip, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w); io, L = w.io, w.L
av = sys.argv[1:]; SNAP = None
if '--사본' in av: i = av.index('--사본'); SNAP = Path(av[i+1]); del av[i:i+2]
mode, F_ = av[0], av[1]; R = av[2] if len(av) > 2 else '모두'; assert mode in ('보기', '쓰기', '사본보기') and F_ in '2356871' and (mode == '사본보기') == (SNAP is not None)
if not SNAP and w.game_on(): sys.exit('게임이 켜져 있어 정본을 열지 않음')
d = np.load(HERE/f'칸3_{F_}.npz'); x, y, z = d['x'].astype(int), d['y'].astype(int), d['z'].astype(int); pal = [str(p) for p in d['pal']]; s = np.load(HERE/f'설계3_{F_}.npz'); ox, oz = [int(v) for v in s['origin']]
assert len(np.unique((x*8192+z)*512+y+64)) == len(x), '같은 칸 두 번'
assert not any('birch' in pal[i] for i in np.unique(d['후'])), '자작 금지'
assert y.min() >= 50 and y.max() <= 140, ('높이 밖', y.min(), y.max())
assert not s['PROT'][z-oz, x-ox].any(), '지킬 곳에 닿음'
assert not ((x >= 1271) & (x <= 1350) & (z >= 2791) & (z <= 2854)).any(), '엘프 폭포'
SPOT = np.load(HERE/'벼랑자리.npz')['SPOT']; assert not SPOT[z, x].any(), '소재·던전·동굴 입구·망루·폭포 자리에 닿음'
cs = SNAP/'command_storage.dat' if SNAP else L.AW/'data/bt_place/command_storage.dat'; _, root = io.parse(gzip.decompress(cs.read_bytes())); BX = [[io.gint(e['box'][1], k) for k in ('x1', 'z1', 'x2', 'z2')] for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]]
hit = sum(int(((x >= min(b[0], b[2])-8) & (x <= max(b[0], b[2])+8) & (z >= min(b[1], b[3])-8) & (z <= max(b[1], b[3])+8)).sum()) for b in BX); print('설치 상자(둘레 8) 칸', hit, '/ 상자', len(BX))
if hit: sys.exit('설치 건물 둘레에 닿는 칸이 있어 멈춤')
if SNAP: L.AR = SNAP/'region'
todo = sorted(set(zip((x >> 9).tolist(), (z >> 9).tolist())))
if R != '모두': a, b = [int(v) for v in R.replace('.mca', '').split('.')[1:]]; assert (a, b) in todo, '그 리전에 칸 없음'; todo = [(a, b)]
P = [w.parse_state(p) for p in pal]
for a, b in todo:                                      # 리전마다 따로(백업·기록·메모리)
    k = ((x >> 9) == a) & ((z >> 9) == b); cells = [dict(x=int(i), y=int(j), z=int(l), 전=pal[m], 후=pal[n]) for i, j, l, m, n in zip(x[k], y[k], z[k], d['전'][k], d['후'][k])]
    w.apply(cells, ('시험_' if SNAP else '')+f'16-0_평야3_{F_}_r.{a}.{b}', '쓰기' if mode == '쓰기' else '보기')
